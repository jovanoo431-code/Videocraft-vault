#!/usr/bin/env python3
"""
VideoCraft-Vault v2.0 — Deterministic Media Conform & Inspection
Non-destructive VFR / HDR -> CFR BT.709 SDR normalization.
Preserves exact rational broadcast rates (TB-2: e.g. 30000/1001, 24000/1001, 60000/1001)
without approximate float truncation (adapted from remotion-ffmpeg-skill ADR-0004).
"""
import argparse
import json
import subprocess
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, Optional

STANDARD_RATIONAL_RATES = [
    (24000, 1001),
    (24, 1),
    (25, 1),
    (30000, 1001),
    (30, 1),
    (50, 1),
    (60000, 1001),
    (60, 1),
    (120, 1),
]


def parse_fraction(raw: Optional[str]) -> Optional[Fraction]:
    if not raw or raw in ("0/0", "N/A"):
        return None
    try:
        if "/" in raw:
            n, d = raw.split("/", 1)
            dn = int(d)
            if dn == 0:
                return None
            return Fraction(int(n), dn)
        return Fraction(float(raw)).limit_denominator(100000)
    except Exception:
        return None


def exact_target_rate(r_rate: Optional[Fraction], avg_rate: Optional[Fraction]) -> str:
    """Compute exact rational CFR target preserving NTSC TB-2 fractions cleanly."""
    candidate = avg_rate or r_rate or Fraction(30, 1)
    # Reject crazy high VFR timebases (e.g. 90000/1) if avg_frame_rate is sane
    if r_rate and float(r_rate) <= 240.0 and avg_rate:
        if abs(float(r_rate) - float(avg_rate)) < 0.05:
            return f"{r_rate.numerator}/{r_rate.denominator}"

    c_float = float(candidate)
    best = None
    best_diff = 999.0
    for num, den in STANDARD_RATIONAL_RATES:
        val = num / den
        diff = abs(val - c_float)
        if diff < best_diff:
            best_diff = diff
            best = (num, den)

    if best and best_diff <= 0.15:
        return f"{best[0]}/{best[1]}"
    rounded = max(1, min(120, round(c_float)))
    return f"{rounded}/1"


def run_ffprobe(video_path: Path) -> Dict[str, Any]:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_format",
        "-show_streams",
        "-of",
        "json",
        str(video_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0:
        raise RuntimeError(f"ffprobe failed ({res.returncode}): {res.stderr.strip()}")
    return json.loads(res.stdout)


def analyze_media(video_path: Path) -> Dict[str, Any]:
    meta = run_ffprobe(video_path)
    streams = meta.get("streams", [])
    v = next((s for s in streams if s.get("codec_type") == "video"), None)
    a = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if not v:
        raise RuntimeError("No video stream found in media file.")

    r_frac = parse_fraction(v.get("r_frame_rate"))
    avg_frac = parse_fraction(v.get("avg_frame_rate"))
    r_val = float(r_frac) if r_frac else 0.0
    avg_val = float(avg_frac) if avg_frac else 0.0
    is_vfr = (r_frac is None or avg_frac is None or abs(r_val - avg_val) > 0.05 or r_val > 240.0)

    pix_fmt = v.get("pix_fmt", "unknown")
    color_trc = (v.get("color_trc") or "unknown").lower()
    color_primaries = (v.get("color_primaries") or "unknown").lower()
    color_space = (v.get("color_space") or "unknown").lower()

    is_hdr = (
        color_trc in ("smpte2084", "arib-std-b67")
        or "bt2020" in color_primaries
        or "bt2020" in color_space
        or "10le" in pix_fmt
        or "12le" in pix_fmt
    )
    needs_colorspace_tag = color_space not in ("bt709", "unknown") and not is_hdr

    duration = float(v.get("duration") or meta.get("format", {}).get("duration") or 0.0)
    a_duration = float(a.get("duration") or duration) if a else None
    target_rate = exact_target_rate(r_frac, avg_frac)

    return {
        "input": str(video_path),
        "width": v.get("width"),
        "height": v.get("height"),
        "codec": v.get("codec_name"),
        "pix_fmt": pix_fmt,
        "r_frame_rate": v.get("r_frame_rate"),
        "avg_frame_rate": v.get("avg_frame_rate"),
        "is_vfr": is_vfr,
        "target_cfr_exact": target_rate,
        "color_space": color_space,
        "color_primaries": color_primaries,
        "color_trc": color_trc,
        "is_hdr": is_hdr,
        "duration_s": round(duration, 4),
        "has_audio": a is not None,
        "audio_sample_rate": int(a["sample_rate"]) if a and a.get("sample_rate") else None,
        "audio_duration_s": round(a_duration, 4) if a_duration is not None else None,
        "needs_conform": bool(is_vfr or is_hdr or needs_colorspace_tag or pix_fmt != "yuv420p"),
    }


def has_ffmpeg_filter(filter_name: str) -> bool:
    res = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True, check=False)
    return filter_name in (res.stdout or "")


def conform_video(src: Path, dst: Path, analysis: Dict[str, Any], overwrite: bool = False) -> Dict[str, Any]:
    if src.resolve() == dst.resolve():
        raise RuntimeError("Refusing destructive in-place conform; specify a separate output path.")
    if dst.exists() and not overwrite:
        raise FileExistsError(f"Output already exists: {dst} (pass --overwrite to replace)")

    dst.parent.mkdir(parents=True, exist_ok=True)
    target_fps = analysis["target_cfr_exact"]

    vf_parts = [f"fps={target_fps}"]
    if analysis["is_hdr"]:
        if has_ffmpeg_filter("zscale") and has_ffmpeg_filter("tonemap"):
            vf_parts.append(
                "zscale=t=linear:npl=100,format=gbrpf32le,"
                "zscale=p=bt709,tonemap=tonemap=hable:desat=0,"
                "zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
            )
        else:
            vf_parts.append("format=yuv420p")
    else:
        vf_parts.append("format=yuv420p")

    cmd = [
        "ffmpeg",
        "-y" if overwrite else "-n",
        "-i",
        str(src),
        "-vf",
        ",".join(vf_parts),
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "16",
        "-pix_fmt",
        "yuv420p",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
    ]

    if analysis["has_audio"]:
        cmd.extend(["-c:a", "aac", "-b:a", "192k", "-ar", "48000"])
    else:
        cmd.append("-an")

    cmd.extend(["-movflags", "+faststart", str(dst)])

    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg conform failed ({res.returncode}): {res.stderr[-500:]}")

    post = analyze_media(dst)
    if post["is_vfr"]:
        raise RuntimeError(
            f"Post-conform CFR verification failed: r_frame_rate={post['r_frame_rate']} avg_frame_rate={post['avg_frame_rate']}"
        )

    return {
        "status": "conformed",
        "command": " ".join(cmd),
        "before": analysis,
        "after": post,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect and non-destructively conform media to CFR BT.709 SDR.")
    parser.add_argument("input", help="Source video path")
    parser.add_argument("--output", "-o", help="Output conformed video path (default: <stem>_conformed_cfr_bt709.mp4)")
    parser.add_argument("--analyze-only", action="store_true", help="Inspect only; do not transcode")
    parser.add_argument("--overwrite", action="store_true", help="Allow overwriting target output")
    parser.add_argument("--json", action="store_true", help="Print JSON output")
    args = parser.parse_args()

    src = Path(args.input)
    if not src.exists():
        print(json.dumps({"status": "error", "message": f"File not found: {src}"}) if args.json else f"Error: file not found: {src}", file=sys.stderr)
        return 2

    try:
        analysis = analyze_media(src)
        if args.analyze_only:
            payload = {"status": "analyzed", **analysis}
            if args.json:
                print(json.dumps(payload, indent=2))
            else:
                print(f"Input      : {src}")
                print(f"Stream     : {analysis['width']}x{analysis['height']} {analysis['pix_fmt']} (HDR={analysis['is_hdr']})")
                print(f"Frame Rate : r={analysis['r_frame_rate']} avg={analysis['avg_frame_rate']} (VFR={analysis['is_vfr']}, exact_target={analysis['target_cfr_exact']})")
                print(f"Color      : space={analysis['color_space']} primaries={analysis['color_primaries']} trc={analysis['color_trc']}")
                print(f"Conform?   : {'REQUIRED' if analysis['needs_conform'] else 'CLEAN (already CFR BT.709)'}")
            return 0

        dst = Path(args.output) if args.output else src.with_name(f"{src.stem}_conformed_cfr_bt709.mp4")
        result = conform_video(src, dst, analysis, overwrite=args.overwrite)
        if args.json:
            print(json.dumps(result, indent=2))
        else:
            after = result["after"]
            print(f"Conformed OK -> {dst}")
            print(f"Verified   : {after['width']}x{after['height']} r={after['r_frame_rate']} avg={after['avg_frame_rate']} bt709={after['color_space']} VFR={after['is_vfr']}")
        return 0
    except Exception as exc:
        if args.json:
            print(json.dumps({"status": "error", "message": str(exc)}, indent=2))
        else:
            print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
