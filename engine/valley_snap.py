#!/usr/bin/env python3
"""Snap target timestamps to local minimum RMS acoustic valleys (+-250ms)."""
import argparse
import json
import subprocess
import sys
import tempfile
import wave
from pathlib import Path
from typing import Tuple

import numpy as np


def load_mono_16k(media_path: Path) -> Tuple[np.ndarray, int]:
    """Load wav directly or extract temporary mono 16kHz PCM wav via FFmpeg."""
    if media_path.suffix.lower() == ".wav":
        with wave.open(str(media_path), "rb") as wf:
            if wf.getnchannels() == 1 and wf.getframerate() == 16000:
                pcm = wf.readframes(wf.getnframes())
                return np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768.0, 16000

    with tempfile.TemporaryDirectory() as td:
        tmp_wav = Path(td) / "mono16k.wav"
        res = subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", str(media_path), "-vn", "-ac", "1", "-ar", "16000", str(tmp_wav)],
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode != 0:
            raise RuntimeError(f"FFmpeg WAV extraction failed: {res.stderr.strip()}")
        with wave.open(str(tmp_wav), "rb") as wf:
            pcm = wf.readframes(wf.getnframes())
            return np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768.0, 16000


def snap_array_to_valley(y: np.ndarray, sr: int, target_s: float, window_s: float = 0.25, frame_ms: float = 20.0) -> Tuple[float, float]:
    """Return (snapped_time_s, valley_rms_db) within +-window_s of target_s."""
    dur_s = len(y) / float(sr)
    if dur_s <= 0.04:
        return round(max(0.0, target_s), 3), -60.0

    t_min = max(0.0, target_s - window_s)
    t_max = min(dur_s, target_s + window_s)
    hop = max(1, int((frame_ms / 1000.0) * sr))
    i0 = int(t_min * sr)
    i1 = max(i0 + hop, int(t_max * sr))

    best_t = target_s
    best_rms = 1e9
    for idx in range(i0, min(len(y) - hop + 1, i1), hop // 2 or 1):
        chunk = y[idx : idx + hop]
        rms = float(np.sqrt(np.mean(chunk * chunk) + 1e-12))
        t_center = (idx + hop / 2.0) / float(sr)
        if rms < best_rms - 1e-6 or (abs(rms - best_rms) <= 1e-6 and abs(t_center - target_s) < abs(best_t - target_s)):
            best_rms = rms
            best_t = t_center

    db = 20.0 * float(np.log10(max(best_rms, 1e-6)))
    return round(best_t, 3), round(db, 1)


def main() -> int:
    parser = argparse.ArgumentParser(description="Find quietest acoustic valley near target timestamps.")
    parser.add_argument("--input", required=True, help="Media or WAV file path")
    parser.add_argument("--t", type=float, nargs="+", required=True, help="Target timestamp(s) in seconds")
    parser.add_argument("--window", type=float, default=0.25, help="Search half-window in seconds (default 0.25)")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    args = parser.parse_args()

    src = Path(args.input)
    if not src.exists():
        print(f"Error: file not found: {src}", file=sys.stderr)
        return 2

    y, sr = load_mono_16k(src)
    results = []
    for t in args.t:
        snapped, db = snap_array_to_valley(y, sr, t, window_s=args.window)
        results.append({"target_s": t, "snapped_s": snapped, "delta_ms": round((snapped - t) * 1000.0, 1), "valley_db": db})

    if args.json:
        print(json.dumps(results, indent=2))
    else:
        for r in results:
            print(f"{r['target_s']:.3f}s -> {r['snapped_s']:.3f}s (delta {r['delta_ms']:+.1f}ms, {r['valley_db']} dBFS)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
