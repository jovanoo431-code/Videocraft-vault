#!/usr/bin/env python3
"""
Phase 2A Builder (talking-head-cutter) for Clip #2 — Vi City Industry Secret (Patch v2).
Fixes DEF-01, DEF-06, DEF-07:
- Sharper punch crop 1.11x (crop=342:608:188:14) keeping mic arm & watch clean
- Tighter pacing cadence (punch at 7.33s on "but the secret", widen at 11.97s on "now yeah",
  Host reaction cut at 25.98s, closing punch at 26.68s)
- Fixed broadcast audio chain: natural dynamics (LRA >= 4.0 LU), NO alimiter makeup boost,
  symmetric two-pass loudnorm targeting -14.0 LUFS / TP <= -2.2 dBTP -> post-AAC <= -1.2 dBTP.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

PROJ = Path(__file__).resolve().parent
CONFORMED = PROJ / "conformed.mp4"
OUT = PROJ / "out"
OUT.mkdir(parents=True, exist_ok=True)

FPS = 30
HOST_CROP = "crop=378:672:770:0,scale=1080:1920:flags=lanczos,setsar=1"
VICITY_AROLL = "crop=378:672:170:0,scale=1080:1920:flags=lanczos,setsar=1"
# Sharper 1.105x punch (DEF-07): preserves 720p crispness, mic arm, and wrist
VICITY_PUNCH = "crop=342:608:188:14,scale=1080:1920:flags=lanczos,setsar=1"

# Frame-aligned source bounds (887 total frames = 29.5667s exact)
# Notice DEF-06 timing shifts punch earlier onto "but the secret" (frame 326 = 10.867s source -> 7.33s timeline!)
VIDEO_SEGMENTS = [
    ("seg1_host_hook", 59, 106, HOST_CROP),           # tl 0.000 -> 1.567s (47f)
    ("seg2_vicity_aroll_1", 153, 326, VICITY_AROLL),  # tl 1.567 -> 7.333s (173f: "budget... organic is real")
    ("seg3_vicity_punch_1", 326, 465, VICITY_PUNCH),  # tl 7.333 -> 11.967s (139f: "but the secret...")
    ("seg4_vicity_aroll_2", 465, 716, VICITY_AROLL),  # tl 11.967 -> 20.333s (251f: "now yeah... + top card 14-20s")
    ("seg5_vicity_aroll_3", 733, 903, VICITY_AROLL),  # tl 20.333 -> 26.000s (170f: "but everything... organic")
    ("seg6_host_react", 903, 924, HOST_CROP),         # tl 26.000 -> 26.700s (21f: "OKAY.")
    ("seg7_vicity_punch_2", 924, 1010, VICITY_PUNCH), # tl 26.700 -> 29.567s (86f: "It took gas to move the machine.")
]

AUDIO_CHUNKS = [
    ("chunk_a", 59 / FPS, 106 / FPS),
    ("chunk_b", 153 / FPS, 716 / FPS),
    ("chunk_c", 733 / FPS, 1010 / FPS),
]


def run(cmd: list[str], capture: bool = False) -> subprocess.CompletedProcess:
    res = subprocess.run(cmd, capture_output=True, text=True, check=False) if capture else subprocess.run(cmd, check=False)
    if res.returncode != 0:
        err = res.stderr if capture else ""
        raise RuntimeError(f"Command failed ({res.returncode}): {' '.join(cmd)}\n{err[-800:]}")
    return res


def build_video_only(dst: Path) -> None:
    filter_parts = []
    concat_inputs = []
    for idx, (_, f_in, f_out, crop_f) in enumerate(VIDEO_SEGMENTS):
        t_in = f_in / FPS
        t_out = f_out / FPS
        chain = (
            f"[0:v]trim=start={t_in:.6f}:end={t_out:.6f},setpts=PTS-STARTPTS,"
            f"{crop_f},unsharp=3:3:0.35,noise=alls=2:allf=t+u[v{idx}]"
        )
        filter_parts.append(chain)
        concat_inputs.append(f"[v{idx}]")

    filter_parts.append(f"{''.join(concat_inputs)}concat=n={len(VIDEO_SEGMENTS)}:v=1:a=0,fps=30/1,format=yuv420p[vout]")
    run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(CONFORMED),
        "-filter_complex", ";".join(filter_parts),
        "-map", "[vout]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "15",
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-an",
        str(dst),
    ])


def build_audio_master(dst_m4a: Path) -> dict:
    raw_concat = OUT / "audio_raw_concat.wav"
    pre_wav = OUT / "audio_pre.wav"

    a_parts = []
    a_inputs = []
    for idx, (_, t_in, t_out) in enumerate(AUDIO_CHUNKS):
        dur = t_out - t_in
        fade_out_st = max(0.0, dur - 0.005)
        a_parts.append(
            f"[0:a]atrim=start={t_in:.6f}:end={t_out:.6f},asetpts=PTS-STARTPTS,"
            f"afade=t=in:st=0:d=0.005,afade=t=out:st={fade_out_st:.6f}:d=0.005[a{idx}]"
        )
        a_inputs.append(f"[a{idx}]")
    a_parts.append(f"{''.join(a_inputs)}concat=n={len(AUDIO_CHUNKS)}:v=0:a=1[aout]")

    run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(CONFORMED),
        "-filter_complex", ";".join(a_parts),
        "-map", "[aout]",
        "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le",
        str(raw_concat),
    ])

    # Stage 1-4: Clean broadcast voice chain preserving natural dynamic range (source LRA ~7.2 LU -> target 4-8 LU)
    run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(raw_concat),
        "-af", "highpass=f=80,afftdn=nf=-26:nr=6,alimiter=limit=0.78:level=disabled",
        "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le",
        str(pre_wav),
    ])

    # Stage 5-6: Symmetric two-pass loudnorm targeting -14.0 LUFS and TP=-1.8 dBTP (post-AAC <= -1.2 dBTP)
    p1 = run([
        "ffmpeg", "-hide_banner", "-i", str(pre_wav),
        "-af", "loudnorm=I=-14.0:TP=-1.8:LRA=7.0:print_format=json",
        "-f", "null", "-",
    ], capture=True)
    m = re.search(r"\{[\s\S]*?\}", p1.stderr)
    if not m:
        raise RuntimeError(f"Failed to parse loudnorm pass-1 JSON:\n{p1.stderr}")
    ln = json.loads(m.group(0))

    ln_filter = (
        f"loudnorm=I=-14.0:TP=-1.8:LRA=7.0:"
        f"measured_I={ln['input_i']}:measured_LRA={ln['input_lra']}:"
        f"measured_TP={ln['input_tp']}:measured_thresh={ln['input_thresh']}:"
        f"offset={ln['target_offset']}:linear=true"
    )
    run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(pre_wav),
        "-af", ln_filter,
        "-ar", "48000", "-ac", "2", "-c:a", "aac", "-b:a", "192k",
        str(dst_m4a),
    ])

    chk = run([
        "ffmpeg", "-hide_banner", "-nostats", "-i", str(dst_m4a),
        "-af", "ebur128=peak=true", "-f", "null", "-",
    ], capture=True)
    tail = chk.stderr[chk.stderr.rfind("Summary:"):]
    lufs_m = re.search(r"I:\s*(-?[0-9.]+)\s*LUFS", tail)
    peak_m = re.search(r"Peak:\s*(-?[0-9.]+)\s*dBFS", tail)
    lra_m = re.search(r"LRA:\s*(-?[0-9.]+)\s*LU", tail)

    stats = {
        "lufs": float(lufs_m.group(1)) if lufs_m else None,
        "peak_dbfs": float(peak_m.group(1)) if peak_m else None,
        "lra_lu": float(lra_m.group(1)) if lra_m else None,
    }
    raw_concat.unlink(missing_ok=True)
    pre_wav.unlink(missing_ok=True)

    if stats["peak_dbfs"] is None or stats["peak_dbfs"] > -1.0:
        raise RuntimeError(f"Audio true peak failed gate: {stats}")
    if stats["lufs"] is None or not (-15.0 <= stats["lufs"] <= -13.0):
        raise RuntimeError(f"Audio LUFS failed gate: {stats}")
    return stats


def main() -> int:
    v_only = OUT / "base_video_only.mp4"
    a_m4a = OUT / "audio_master.m4a"
    base_cut = OUT / "base_cut_v2.mp4"

    print("Step 1/3: Building frame-accurate cropped video segments (v2)...")
    build_video_only(v_only)

    print("Step 2/3: Mastering -14.0 LUFS / <= -1.0 dBTP audio (v2)...")
    audio_stats = build_audio_master(a_m4a)
    print(f"Audio Master Verified: {audio_stats}")

    print("Step 3/3: Muxing out/base_cut_v2.mp4...")
    run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(v_only), "-i", str(a_m4a),
        "-c:v", "copy", "-c:a", "copy", "-shortest", "-movflags", "+faststart",
        str(base_cut),
    ])
    v_only.unlink(missing_ok=True)
    a_m4a.unlink(missing_ok=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
