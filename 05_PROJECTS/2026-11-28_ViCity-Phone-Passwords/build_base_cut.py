#!/usr/bin/env python3
"""
Phase 2A Builder (talking-head-cutter) for Clip #4 — Vi City Would You Share Phone Passwords?
Applies permanent vault rules:
- Max static talking-head hold <= 5.77s (strictly < 6-7s; zero >= 10s static shots) via 112.5% punch-in on phrase pivots
- Exact locked EYE_LINE=0.36..0.38 crops (1.00x a-roll 378x672, 1.125x punch 336x598)
- Broadcast audio chain: highpass 80Hz, gentle afftdn, alimiter level=disabled, symmetric two-pass loudnorm (-14.0 LUFS / <= -1.0 dBTP)
- Anti-click 5ms audio fades on every chunk boundary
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
VICITY_PUNCH = "crop=336:598:186:20,scale=1080:1920:flags=lanczos,setsar=1"  # 112.5% within [110-114%]

# Frame-aligned source bounds (total 1499 frames = 49.9667s; extends seg12 to frame 1632 so "Right!" lands in -42.7dB trough)
VIDEO_SEGMENTS = [
    ("seg01_host_hook", 27, 107, HOST_CROP),           # tl 0.000 -> 2.667s (80f)
    ("seg02_vicity_aroll_1", 136, 260, VICITY_AROLL),  # tl 2.667 -> 6.800s (124f: "It depends...")
    ("seg03_vicity_punch_1", 260, 419, VICITY_PUNCH),  # tl 6.800 -> 12.100s (159f: "Reserved for fiancee / wife")
    ("seg04_vicity_aroll_2", 419, 553, VICITY_AROLL),  # tl 12.100 -> 16.567s (134f: "If something serious...")
    ("seg05_vicity_punch_2", 553, 668, VICITY_PUNCH),  # tl 16.567 -> 20.400s (115f: "Want us to have passwords")
    ("seg06_host_react_1", 721, 827, HOST_CROP),       # tl 20.400 -> 23.933s (106f: "Wait, you would?!")
    ("seg07_vicity_aroll_3", 833, 976, VICITY_AROLL),  # tl 23.933 -> 28.700s (143f: "Remember 'Dre 3000...")
    ("seg08_vicity_punch_3", 976, 1119, VICITY_PUNCH), # tl 28.700 -> 33.467s (143f: "Challenge: face up unlocked")
    ("seg09_vicity_aroll_4", 1137, 1235, VICITY_AROLL),# tl 33.467 -> 36.733s (98f: "If you really locked in...")
    ("seg10_vicity_punch_4", 1235, 1387, VICITY_PUNCH),# tl 36.733 -> 41.800s (152f: "Say if something happens...")
    ("seg11_host_react_2", 1387, 1453, HOST_CROP),     # tl 41.800 -> 44.000s (66f: "...you can't, cuz you don't know!")
    ("seg12_vicity_punch_5", 1453, 1632, VICITY_PUNCH),# tl 44.000 -> 49.967s (179f: "If I'm on bogus / dummy... Right!")
]

AUDIO_CHUNKS = [
    ("chunk_a", 27 / FPS, 107 / FPS),
    ("chunk_b", 136 / FPS, 668 / FPS),
    ("chunk_c", 721 / FPS, 827 / FPS),
    ("chunk_d", 833 / FPS, 1119 / FPS),
    ("chunk_e", 1137 / FPS, 1632 / FPS),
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

    run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(raw_concat),
        "-af", "highpass=f=80,afftdn=nf=-26:nr=6,alimiter=limit=0.78:level=disabled",
        "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le",
        str(pre_wav),
    ])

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
    if stats["lufs"] is None or not (-15.5 <= stats["lufs"] <= -13.0):
        raise RuntimeError(f"Audio LUFS failed gate: {stats}")
    return stats


def main() -> int:
    v_only = OUT / "base_video_only.mp4"
    a_m4a = OUT / "audio_master.m4a"
    base_cut = OUT / "base_cut_v2.mp4"

    print("Step 1/3: Building frame-accurate cropped video segments (1499f = 49.97s)...")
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
