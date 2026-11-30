#!/usr/bin/env python3
"""
VideoCraft-Vault v2.0 — Independent Phase 3 QC Evidence Builder (builder != judge support)
Generates:
  - qc_report.json (stream CFR/BT.709, A/V sync delta, ebur128 LUFS/True Peak/LRA, tblend YAVG frozen detection)
  - opening.jpg (0.0s .. 3.0s Mute-Test grid)
  - contact_sheet.jpg (full video grid)
  - cuts.jpg (before/after pairs at detected cut points)
  - transition-frames.jpg (junction/seam frame samples)
  - loudness_profile.svg (momentary/short-term LUFS curve vs target)
"""
import argparse
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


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


def parse_frac(fr: Optional[str]) -> float:
    if not fr or "/" not in fr:
        return float(fr or 0)
    n, d = fr.split("/", 1)
    return float(n) / float(d) if float(d) else 0.0


def measure_loudness_series(video_path: Path) -> Dict[str, Any]:
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-nostats",
        "-i",
        str(video_path),
        "-af",
        "ebur128=peak=true",
        "-f",
        "null",
        "-",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    stderr = res.stderr or ""
    series: List[Tuple[float, float]] = []
    for m in re.finditer(r"t:\s*([0-9]+(?:\.[0-9]+)?)\s+TARGET:[^\n]*?\bM:\s*(-?[0-9]+(?:\.[0-9]+)?)", stderr):
        t_val = float(m.group(1))
        m_val = max(-70.0, float(m.group(2)))
        if not series or t_val - series[-1][0] >= 0.45:
            series.append((round(t_val, 2), round(m_val, 2)))

    idx = stderr.rfind("Summary:")
    tail = stderr[idx:] if idx != -1 else stderr[-1500:]

    def grab(pattern: str) -> Optional[float]:
        m = re.search(pattern, tail)
        return round(float(m.group(1)), 2) if m else None

    return {
        "lufs_integrated": grab(r"I:\s*(-?[0-9]+(?:\.[0-9]+)?)\s*LUFS"),
        "lra_lu": grab(r"LRA:\s*(-?[0-9]+(?:\.[0-9]+)?)\s*LU"),
        "true_peak_dbtp": grab(r"Peak:\s*(-?[0-9]+(?:\.[0-9]+)?)\s*dBFS"),
        "momentary_series": [{"t": t, "lufs_m": v} for t, v in series],
    }


def measure_frozen_time(video_path: Path, threshold: float = 0.35) -> Dict[str, Any]:
    """Use FFmpeg tblend difference + signalstats YAVG (< 0.35 == frozen)."""
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "info",
        "-i",
        str(video_path),
        "-vf",
        "tblend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG",
        "-f",
        "null",
        "-",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    lines = (res.stderr or "").splitlines()

    cur_t = 0.0
    frozen_start: Optional[float] = None
    last_frozen_t: Optional[float] = None
    streaks: List[Dict[str, float]] = []

    for line in lines:
        tm = re.search(r"pts_time:([0-9]+(?:\.[0-9]+)?)", line)
        if tm:
            cur_t = float(tm.group(1))
        ym = re.search(r"lavfi\.signalstats\.YAVG=([0-9]+(?:\.[0-9]+)?)", line)
        if ym:
            yavg = float(ym.group(1))
            if yavg < threshold:
                if frozen_start is None:
                    frozen_start = cur_t
                last_frozen_t = cur_t
            else:
                if frozen_start is not None and last_frozen_t is not None:
                    dur = round(last_frozen_t - frozen_start, 3)
                    if dur >= 0.4:
                        streaks.append({"start_s": round(frozen_start, 2), "end_s": round(last_frozen_t, 2), "duration_s": dur})
                frozen_start = None
                last_frozen_t = None

    if frozen_start is not None and last_frozen_t is not None:
        dur = round(last_frozen_t - frozen_start, 3)
        if dur >= 0.4:
            streaks.append({"start_s": round(frozen_start, 2), "end_s": round(last_frozen_t, 2), "duration_s": dur})

    max_streak = max((s["duration_s"] for s in streaks), default=0.0)
    return {
        "yavg_threshold": threshold,
        "max_frozen_streak_s": round(max_streak, 3),
        "streaks_over_0p4s": streaks,
    }


def detect_cuts(video_path: Path, duration: float) -> List[float]:
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-i",
        str(video_path),
        "-vf",
        "select=gt(scene\\,0.30),showinfo",
        "-f",
        "null",
        "-",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    cuts: List[float] = []
    for m in re.finditer(r"pts_time:\s*([0-9]+(?:\.[0-9]+)?)", res.stderr):
        t = round(float(m.group(1)), 3)
        if 0.05 < t < max(0.1, duration - 0.05):
            if not cuts or (t - cuts[-1]) >= 0.15:
                cuts.append(t)
    return cuts


def extract_frame(video_path: Path, sec: float, dst: Path) -> bool:
    cmd = [
        "ffmpeg",
        "-y",
        "-loglevel",
        "error",
        "-ss",
        f"{max(0.0, sec):.3f}",
        "-i",
        str(video_path),
        "-frames:v",
        "1",
        "-q:v",
        "3",
        str(dst),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    return res.returncode == 0 and dst.exists() and dst.stat().st_size > 0


def build_grid(frames: List[Tuple[str, Path]], cols: int, out_path: Path) -> str:
    valid = [(lbl, p) for lbl, p in frames if p.exists() and p.stat().st_size > 0]
    if not valid:
        raise RuntimeError(f"No valid frames for {out_path}")

    try:
        from PIL import Image, ImageDraw  # type: ignore

        thumbs = []
        tw = 300
        for lbl, p in valid:
            with Image.open(p) as im:
                im = im.convert("RGB")
                r = tw / float(im.width)
                imr = im.resize((tw, max(1, int(im.height * r))))
                draw = ImageDraw.Draw(imr)
                draw.rectangle([4, 4, 130, 26], fill=(10, 12, 16))
                draw.text((8, 9), lbl, fill=(248, 250, 252))
                thumbs.append(imr)
        w, h = thumbs[0].size
        rows = math.ceil(len(thumbs) / cols)
        sheet = Image.new("RGB", (cols * w, rows * h), (12, 14, 18))
        for i, th in enumerate(thumbs):
            sheet.paste(th, ((i % cols) * w, (i // cols) * h))
        out_path.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(out_path, quality=88)
        return "pillow"
    except ImportError:
        pass

    tmp_seq = out_path.parent / f".seq_{out_path.stem}"
    if tmp_seq.exists():
        shutil.rmtree(tmp_seq)
    tmp_seq.mkdir(parents=True, exist_ok=True)
    for i, (_, p) in enumerate(valid, start=1):
        shutil.copy2(p, tmp_seq / f"img_{i:03d}.jpg")
    rows = math.ceil(len(valid) / cols)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg",
        "-y",
        "-loglevel",
        "error",
        "-framerate",
        "1",
        "-i",
        str(tmp_seq / "img_%03d.jpg"),
        "-vf",
        f"scale=300:-2,tile={cols}x{rows}:margin=4:padding=4:color=0x0B0E14",
        "-frames:v",
        "1",
        "-q:v",
        "3",
        str(out_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    shutil.rmtree(tmp_seq, ignore_errors=True)
    if res.returncode != 0 or not out_path.exists():
        raise RuntimeError(f"FFmpeg tile failed for {out_path}: {res.stderr}")
    return "ffmpeg_tile_fallback"


def write_loudness_svg(series: List[Dict[str, float]], target_lufs: float, out_svg: Path) -> None:
    w, h = 840, 240
    pad_l, pad_r, pad_t, pad_b = 50, 20, 20, 32
    pw, ph = w - pad_l - pad_r, h - pad_t - pad_b

    def y_for_lufs(val: float) -> float:
        clamped = max(-45.0, min(0.0, val))
        return pad_t + ((-clamped) / 45.0) * ph

    target_y = y_for_lufs(target_lufs)
    pts_str = ""
    if series:
        max_t = max(series[-1]["t"], 0.5)
        coords = []
        for s in series:
            x = pad_l + (s["t"] / max_t) * pw
            y = y_for_lufs(s["lufs_m"])
            coords.append(f"{x:.1f},{y:.1f}")
        pts_str = " ".join(coords)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <rect width="{w}" height="{h}" fill="#0B0E14" rx="8"/>
  <text x="{pad_l}" y="16" fill="#94A3B8" font-family="monospace" font-size="11">Momentary LUFS Profile (Target {target_lufs:.1f} LUFS)</text>
  <line x1="{pad_l}" y1="{target_y:.1f}" x2="{w - pad_r}" y2="{target_y:.1f}" stroke="#10B981" stroke-dasharray="5,4" stroke-width="1.5"/>
  <text x="8" y="{target_y + 4:.1f}" fill="#10B981" font-family="monospace" font-size="10">{target_lufs:.0f}</text>
  <line x1="{pad_l}" y1="{pad_t}" x2="{pad_l}" y2="{h - pad_b}" stroke="#334155" stroke-width="1"/>
  <line x1="{pad_l}" y1="{h - pad_b}" x2="{w - pad_r}" y2="{h - pad_b}" stroke="#334155" stroke-width="1"/>
  {"<polyline fill='none' stroke='#F59E0B' stroke-width='2' points='" + pts_str + "'/>" if pts_str else "<text x='120' y='130' fill='#94A3B8' font-family='monospace' font-size='12'>No audio track or momentary samples</text>"}
</svg>
"""
    out_svg.write_text(svg, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build full Critic Gauntlet visual + audio QC package.")
    parser.add_argument("video", help="Candidate render MP4/MOV")
    parser.add_argument("--out-dir", help="QC output directory (default: <video_dir>/qc)")
    parser.add_argument("--target-lufs", type=float, default=-14.0, help="Target integrated LUFS (default -14.0)")
    parser.add_argument("--json", action="store_true", help="Print JSON summary to stdout")
    args = parser.parse_args()

    src = Path(args.video)
    if not src.exists():
        print(f"Error: video not found: {src}", file=sys.stderr)
        return 2

    out_dir = Path(args.out_dir) if args.out_dir else src.parent / "qc"
    out_dir.mkdir(parents=True, exist_ok=True)

    meta = run_ffprobe(src)
    v = next((s for s in meta.get("streams", []) if s.get("codec_type") == "video"), None)
    a = next((s for s in meta.get("streams", []) if s.get("codec_type") == "audio"), None)
    if not v:
        print("Error: no video stream found.", file=sys.stderr)
        return 1

    v_dur = float(v.get("duration") or meta.get("format", {}).get("duration") or 0.0)
    a_dur = float(a.get("duration") or v_dur) if a else v_dur
    av_delta = round(abs(v_dur - a_dur), 4)
    r_fps = parse_frac(v.get("r_frame_rate"))
    avg_fps = parse_frac(v.get("avg_frame_rate"))
    cfr_ok = abs(r_fps - avg_fps) < 0.05
    color_sp = v.get("color_space") or "unspecified"
    bt709_ok = color_sp in ("bt709", "unspecified")

    audio = measure_loudness_series(src) if a else {"lufs_integrated": None, "lra_lu": None, "true_peak_dbtp": None, "momentary_series": []}
    frozen = measure_frozen_time(src)
    cuts = detect_cuts(src, v_dur)

    with tempfile.TemporaryDirectory() as tmpd:
        tmp = Path(tmpd)
        max_safe = max(0.0, v_dur - 0.12)

        # 1. opening.jpg (0..3s Mute-Test)
        open_stamps = [round(min(t, max_safe), 3) for t in [0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0] if t <= v_dur + 0.05] or [0.0]
        open_frames = []
        for idx, t in enumerate(open_stamps):
            p = tmp / f"op_{idx}.jpg"
            if extract_frame(src, t, p):
                open_frames.append((f"{t:.2f}s", p))
        build_grid(open_frames, cols=min(7, len(open_frames)), out_path=out_dir / "opening.jpg")

        # 2. contact_sheet.jpg (overview)
        sheet_frames = []
        for idx in range(12):
            t = round(min(max_safe, (max_safe / 11.0) * idx), 3) if max_safe > 0 else 0.0
            p = tmp / f"cs_{idx}.jpg"
            if extract_frame(src, t, p):
                sheet_frames.append((f"{t:.2f}s", p))
        build_grid(sheet_frames, cols=4, out_path=out_dir / "contact_sheet.jpg")

        # 3. cuts.jpg & transition-frames.jpg
        sample_cuts = cuts[:4] if cuts else [round(v_dur * 0.25, 2), round(v_dur * 0.50, 2), round(v_dur * 0.75, 2)]
        cut_frames = []
        trans_frames = []
        for idx, ct in enumerate(sample_cuts):
            pre_t = max(0.0, ct - 0.10)
            post_t = min(max_safe, ct + 0.05)
            mid_t = min(max_safe, ct)
            p_pre = tmp / f"cut_pre_{idx}.jpg"
            p_post = tmp / f"cut_post_{idx}.jpg"
            p_mid = tmp / f"tr_mid_{idx}.jpg"
            if extract_frame(src, pre_t, p_pre):
                cut_frames.append((f"-0.1 {pre_t:.2f}s", p_pre))
                trans_frames.append((f"pre {pre_t:.2f}s", p_pre))
            if extract_frame(src, mid_t, p_mid):
                trans_frames.append((f"cut {mid_t:.2f}s", p_mid))
            if extract_frame(src, post_t, p_post):
                cut_frames.append((f"+0.05 {post_t:.2f}s", p_post))
                trans_frames.append((f"post {post_t:.2f}s", p_post))

        build_grid(cut_frames, cols=2, out_path=out_dir / "cuts.jpg")
        build_grid(trans_frames, cols=3, out_path=out_dir / "transition-frames.jpg")

    svg_path = out_dir / "loudness_profile.svg"
    write_loudness_svg(audio["momentary_series"], args.target_lufs, svg_path)

    # Evaluate Hard-Fail flags per Human-Feel-Scorecard
    hard_fails: List[str] = []
    if not cfr_ok:
        hard_fails.append(f"VFR detected: r_frame_rate={v.get('r_frame_rate')} != avg_frame_rate={v.get('avg_frame_rate')}")
    if not bt709_ok:
        hard_fails.append(f"Non-BT.709 color_space={color_sp}")
    if av_delta >= 0.05:
        hard_fails.append(f"A/V duration delta={av_delta}s >= 0.05s")
    if a and audio["true_peak_dbtp"] is not None and audio["true_peak_dbtp"] > -0.8:
        hard_fails.append(f"True Peak {audio['true_peak_dbtp']} dBFS > -0.8 dBTP limit")
    if a and audio["lufs_integrated"] is not None and (audio["lufs_integrated"] < -16.5 or audio["lufs_integrated"] > -12.5):
        hard_fails.append(f"Integrated loudness {audio['lufs_integrated']} LUFS outside [-16.5, -12.5]")
    if frozen["max_frozen_streak_s"] > 2.5:
        hard_fails.append(f"Frozen visual stretch {frozen['max_frozen_streak_s']}s > 2.5s limit (tblend YAVG < 0.35)")

    report = {
        "status": "generated",
        "video": str(src),
        "stream": {
            "width": v.get("width"),
            "height": v.get("height"),
            "r_frame_rate": v.get("r_frame_rate"),
            "avg_frame_rate": v.get("avg_frame_rate"),
            "cfr_ok": cfr_ok,
            "color_space": color_sp,
            "bt709_ok": bt709_ok,
            "video_duration_s": round(v_dur, 4),
            "audio_duration_s": round(a_dur, 4) if a else None,
            "av_delta_s": av_delta,
        },
        "audio": {k: val for k, val in audio.items() if k != "momentary_series"},
        "frozen_time": frozen,
        "cuts_detected_s": cuts,
        "hard_fails": hard_fails,
        "files": {
            "qc_report": str(out_dir / "qc_report.json"),
            "opening": str(out_dir / "opening.jpg"),
            "contact_sheet": str(out_dir / "contact_sheet.jpg"),
            "cuts": str(out_dir / "cuts.jpg"),
            "transition_frames": str(out_dir / "transition-frames.jpg"),
            "loudness_svg": str(svg_path),
        },
    }

    (out_dir / "qc_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"QC Package generated -> {out_dir}")
        print(f"Stream   : {v.get('width')}x{v.get('height')} CFR={cfr_ok} BT709={bt709_ok} AV_delta={av_delta}s")
        print(f"Audio    : {audio['lufs_integrated']} LUFS | Peak={audio['true_peak_dbtp']} dBFS | LRA={audio['lra_lu']} LU")
        print(f"Motion   : {len(cuts)} cut(s) | max_frozen={frozen['max_frozen_streak_s']}s")
        print(f"HardFail : {len(hard_fails)} -> {hard_fails if hard_fails else 'NONE'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
