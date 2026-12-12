#!/usr/bin/env python3
"""
100% Numeric Post-Render QC Gate (zero screenshots saved by default).
Validates CFR, 1080x1920, BT.709, av_delta < 0.005s, ebur128 loudness/peak/LRA,
zero black frames, max frozen stretch <= 2.5s, and campaign duration rules.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

ENGINE_DIR = Path(__file__).resolve().parent
REPO_ROOT = ENGINE_DIR.parent


def parse_frac(raw: Optional[str]) -> float:
    if not raw or "/" not in raw:
        return float(raw or 0.0)
    n, d = raw.split("/", 1)
    return float(n) / float(d) if float(d) else 0.0


def run_ffprobe(video_path: Path) -> Dict[str, Any]:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(video_path)],
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode != 0:
        raise RuntimeError(f"ffprobe failed: {res.stderr.strip()}")
    return json.loads(res.stdout)


def measure_loudness(video_path: Path) -> Dict[str, Optional[float]]:
    res = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(video_path), "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True,
        text=True,
        check=False,
    )
    stderr = res.stderr or ""
    tail = stderr[stderr.rfind("Summary:") :] if "Summary:" in stderr else stderr[-1500:]

    def grab(pat: str) -> Optional[float]:
        m = re.search(pat, tail)
        return round(float(m.group(1)), 2) if m else None

    return {
        "lufs": grab(r"I:\s*(-?[0-9]+(?:\.[0-9]+)?)\s*LUFS"),
        "lra_lu": grab(r"LRA:\s*(-?[0-9]+(?:\.[0-9]+)?)\s*LU"),
        "true_peak_dbfs": grab(r"Peak:\s*(-?[0-9]+(?:\.[0-9]+)?)\s*dBFS"),
    }


def measure_black_segments(video_path: Path) -> List[Dict[str, float]]:
    res = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(video_path), "-vf", "blackdetect=d=0.25:pix_th=0.10", "-an", "-f", "null", "-"],
        capture_output=True,
        text=True,
        check=False,
    )
    out = []
    for m in re.finditer(r"black_start:([0-9.]+)\s+black_end:([0-9.]+)\s+black_duration:([0-9.]+)", res.stderr or ""):
        out.append({"start_s": round(float(m.group(1)), 3), "end_s": round(float(m.group(2)), 3), "duration_s": round(float(m.group(3)), 3)})
    return out


def measure_max_frozen(video_path: Path, threshold: float = 0.35) -> float:
    res = subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "info",
            "-i",
            str(video_path),
            "-vf",
            "tblend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG",
            "-an",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    cur_t = 0.0
    frozen_st: Optional[float] = None
    last_t: Optional[float] = None
    max_streak = 0.0
    for line in (res.stderr or "").splitlines():
        tm = re.search(r"pts_time:([0-9]+(?:\.[0-9]+)?)", line)
        if tm:
            cur_t = float(tm.group(1))
        ym = re.search(r"lavfi\.signalstats\.YAVG=([0-9]+(?:\.[0-9]+)?)", line)
        if ym:
            if float(ym.group(1)) < threshold:
                if frozen_st is None:
                    frozen_st = cur_t
                last_t = cur_t
            else:
                if frozen_st is not None and last_t is not None:
                    max_streak = max(max_streak, last_t - frozen_st)
                frozen_st = None
                last_t = None
    if frozen_st is not None and last_t is not None:
        max_streak = max(max_streak, last_t - frozen_st)
    return round(max_streak, 3)


def update_tracker(clip_id: str, campaign_id: str, status: str, score: int, dur_s: float, lufs: Optional[float], lesson: str) -> None:
    tracker = REPO_ROOT / "05_PROJECTS" / "TRACKER.md"
    if not tracker.exists():
        return
    txt = tracker.read_text(encoding="utf-8")
    lufs_str = f"{lufs:.1f}" if lufs is not None else "—"
    new_row = f"| `{clip_id}` | `{campaign_id}` | `{status}` | `{score}` | `{dur_s:.2f}` | `{lufs_str}` | `—` | `—` | `—` | `—` | {lesson} |"
    lines = txt.splitlines()
    replaced = False
    for idx, line in enumerate(lines):
        if line.strip().startswith(f"| `{clip_id}` "):
            lines[idx] = new_row
            replaced = True
            break
    if not replaced:
        lines.append(new_row)
    tracker.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_qc(
    video_path: Path,
    campaign_path: Optional[Path] = None,
    allow_short: bool = False,
    clip_id: Optional[str] = None,
    should_update_tracker: bool = False,
    profile: str = "whop_podcast",
) -> Dict[str, Any]:
    meta = run_ffprobe(video_path)
    v = next((s for s in meta.get("streams", []) if s.get("codec_type") == "video"), None)
    a = next((s for s in meta.get("streams", []) if s.get("codec_type") == "audio"), None)
    if not v:
        return {"verdict": "FAIL", "fixes": ["Missing video stream"]}

    campaign = json.loads(campaign_path.read_text(encoding="utf-8-sig")) if campaign_path and campaign_path.exists() else None

    w, h = int(v.get("width", 0)), int(v.get("height", 0))
    r_fps = parse_frac(v.get("r_frame_rate"))
    avg_fps = parse_frac(v.get("avg_frame_rate"))
    cfr_ok = abs(r_fps - avg_fps) < 0.05
    color_sp = (v.get("color_space") or "unspecified").lower()
    bt709_ok = color_sp in ("bt709", "unspecified")
    v_dur = float(v.get("duration") or meta.get("format", {}).get("duration") or 0.0)
    a_dur = float(a.get("duration") or v_dur) if a else v_dur
    av_delta = round(abs(v_dur - a_dur), 4)

    audio = measure_loudness(video_path) if a else {"lufs": None, "lra_lu": None, "true_peak_dbfs": None}
    black_segs = measure_black_segments(video_path)
    max_frozen = measure_max_frozen(video_path)

    is_yt_3d = profile == "youtube_shorts_3d"
    is_yt_cartoon = profile == "youtube_shorts_cartoon"
    is_yt = is_yt_3d or is_yt_cartoon
    target_lufs = float(campaign["audio"]["target_lufs"]) if campaign else -14.0
    lufs_tol = float(campaign["audio"].get("lufs_tolerance", 1.0)) if campaign else 1.0
    max_tp = float(campaign["audio"].get("max_true_peak_dbtp", -1.0)) if campaign else -1.0
    lra_min = float(campaign["audio"].get("lra_min", 1.0 if is_yt else 3.5)) if campaign else (1.0 if is_yt else 3.5)
    lra_max = float(campaign["audio"].get("lra_max", 10.0 if is_yt else 9.0)) if campaign else (10.0 if is_yt else 9.0)

    fixes: List[str] = []
    if (w, h) != (1080, 1920):
        fixes.append(f"Resolution must be 1080x1920 (got {w}x{h})")
    if not cfr_ok:
        fixes.append(f"VFR detected: r={v.get('r_frame_rate')} avg={v.get('avg_frame_rate')}")
    if not bt709_ok:
        fixes.append(f"Color space must be bt709 (got {color_sp})")
    if av_delta >= 0.005:
        fixes.append(f"A/V duration delta={av_delta}s >= 0.005s threshold; trim/pad audio to exact video length")
    if audio["lufs"] is None or not (target_lufs - lufs_tol <= audio["lufs"] <= target_lufs + lufs_tol):
        fixes.append(f"Integrated loudness {audio['lufs']} LUFS outside [{target_lufs - lufs_tol}, {target_lufs + lufs_tol}] LUFS")
    if audio["true_peak_dbfs"] is None or audio["true_peak_dbfs"] > max_tp:
        fixes.append(f"True peak {audio['true_peak_dbfs']} dBFS exceeds {max_tp} dBTP limit")
    if not allow_short and audio["lra_lu"] is not None and not (lra_min <= audio["lra_lu"] <= lra_max):
        fixes.append(f"LRA {audio['lra_lu']} LU outside [{lra_min}, {lra_max}] LU")
    if black_segs:
        fixes.append(f"Detected {len(black_segs)} black segment(s) >= 0.25s: {black_segs}")
    if max_frozen > 2.5:
        fixes.append(f"Max frozen stretch {max_frozen}s > 2.5s")
    if not allow_short:
        if campaign:
            dmin, dmax = float(campaign["duration_s"]["min"]), float(campaign["duration_s"]["max"])
            if not (dmin <= v_dur <= dmax):
                fixes.append(f"Duration {v_dur:.2f}s outside campaign [{dmin}, {dmax}]s")
        elif is_yt_cartoon:
            if not (45.0 <= v_dur <= 178.0):
                fixes.append(f"Duration {v_dur:.2f}s outside YouTube Shorts Cartoon [45.0, 178.0]s")
        elif is_yt_3d:
            if not (42.0 <= v_dur <= 78.0):
                fixes.append(f"Duration {v_dur:.2f}s outside YouTube Shorts 3D [42.0, 78.0]s")

    pass_verdict = "READY_FOR_YOUTUBE" if is_yt else "READY_FOR_WHOP"
    score = 100
    if fixes:
        score = max(0, 95 - 15 * len(fixes))
    verdict = pass_verdict if not fixes else "FAIL"

    if should_update_tracker and verdict == pass_verdict:
        cid = clip_id or video_path.stem.replace("final_", "")
        camp_name = campaign["campaign_id"] if campaign else ("yt_shorts_cartoon" if is_yt_cartoon else ("yt_shorts_3d" if is_yt_3d else "unknown"))
        update_tracker(cid, camp_name, "READY", score, v_dur, audio["lufs"], "Auto-promoted via qc_gate.py")

    return {
        "verdict": verdict,
        "score_numeric": score,
        "video": str(video_path),
        "stream": {
            "width": w,
            "height": h,
            "cfr_ok": cfr_ok,
            "r_frame_rate": v.get("r_frame_rate"),
            "avg_frame_rate": v.get("avg_frame_rate"),
            "bt709_ok": bt709_ok,
            "color_space": color_sp,
            "video_duration_s": round(v_dur, 4),
            "audio_duration_s": round(a_dur, 4),
            "av_delta_s": av_delta,
        },
        "audio": audio,
        "black_frames": len(black_segs),
        "max_frozen_s": max_frozen,
        "fixes": fixes,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="100% Numeric QC Gate (zero screenshot bloat).")
    parser.add_argument("video", help="Final MP4 video to verify")
    parser.add_argument("--campaign", help="Path to campaign.json")
    parser.add_argument("--clip-id", help="Clip ID for TRACKER.md update")
    parser.add_argument("--allow-short", action="store_true", help="Skip duration/LRA bounds for synthetic smoke tests")
    parser.add_argument("--update-tracker", action="store_true", help="Write READY status to 05_PROJECTS/TRACKER.md")
    parser.add_argument(
        "--profile",
        choices=["whop_podcast", "youtube_shorts_3d", "youtube_shorts_cartoon"],
        default="whop_podcast",
        help="QC profile",
    )
    args = parser.parse_args()

    res = run_qc(
        Path(args.video),
        campaign_path=Path(args.campaign) if args.campaign else None,
        allow_short=args.allow_short,
        clip_id=args.clip_id,
        should_update_tracker=args.update_tracker,
        profile=args.profile,
    )
    print(json.dumps(res, indent=2))
    return 0 if res["verdict"] in ("READY_FOR_WHOP", "READY_FOR_YOUTUBE") else 1


if __name__ == "__main__":
    sys.exit(main())
