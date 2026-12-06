#!/usr/bin/env python3
"""
Ultra-compact Clip Scout & Slicer:
- Mode 1 (default): caches full Whisper transcription once in tmp/<stem>_cache.json and outputs compact tmp/<stem>_scout.tsv
- Mode 2 (--slice start end --campaign id --slug slug): extracts slice (+2s pad), conforms CFR 30/1 BT.709, generates compact words.tsv
"""
import argparse
import json
import subprocess
import sys
import wave
from pathlib import Path
from typing import Any, Dict, List

import numpy as np

ENGINE_DIR = Path(__file__).resolve().parent
REPO_ROOT = ENGINE_DIR.parent
if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

from analyze_audio_words import compute_words_with_emphasis, write_words_tsv  # noqa: E402
from valley_snap import load_mono_16k  # noqa: E402


def fmt_ts(sec: float) -> str:
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60
    return f"{h:02d}:{m:02d}:{s:05.2f}" if h > 0 else f"{m:02d}:{s:05.2f}"


def parse_ts(raw: str) -> float:
    parts = [float(p) for p in raw.strip().split(":")]
    if len(parts) == 3:
        return parts[0] * 3600 + parts[1] * 60 + parts[2]
    if len(parts) == 2:
        return parts[0] * 60 + parts[1]
    return parts[0]


def scout_video(video_path: Path, model_name: str = "small") -> Path:
    tmp_dir = REPO_ROOT / "tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    stem = video_path.stem
    cache_json = tmp_dir / f"{stem}_cache.json"
    scout_tsv = tmp_dir / f"{stem}_scout.tsv"

    if cache_json.exists():
        data = json.loads(cache_json.read_text(encoding="utf-8"))
        segments = data.get("segments", data) if isinstance(data, dict) else data
    else:
        y, _ = load_mono_16k(video_path)
        from faster_whisper import WhisperModel  # type: ignore

        model = WhisperModel(model_name, device="cpu", compute_type="int8")
        segs_iter, _ = model.transcribe(y, word_timestamps=True, vad_filter=False, language="en")
        segments = []
        for s in segs_iter:
            segments.append({
                "start": round(float(s.start), 2),
                "end": round(float(s.end), 2),
                "text": s.text.strip(),
                "words": [{"word": w.word, "start": round(float(w.start), 3), "end": round(float(w.end), 3)} for w in (s.words or [])],
            })
        cache_json.write_text(json.dumps({"segments": segments}, indent=2), encoding="utf-8")

    # Group into ~12s readable rows so a 1-hour episode stays compact (~15-30KB)
    rows = ["start\tend\ttext"]
    buf_st = None
    buf_en = 0.0
    buf_txt: List[str] = []
    for s in segments:
        st, en, tx = float(s["start"]), float(s["end"]), s["text"].strip().replace("\t", " ")
        if not tx:
            continue
        if buf_st is None:
            buf_st = st
        buf_en = en
        buf_txt.append(tx)
        if buf_en - buf_st >= 12.0:
            rows.append(f"{fmt_ts(buf_st)}\t{fmt_ts(buf_en)}\t{' '.join(buf_txt)}")
            buf_st = None
            buf_txt = []
    if buf_st is not None and buf_txt:
        rows.append(f"{fmt_ts(buf_st)}\t{fmt_ts(buf_en)}\t{' '.join(buf_txt)}")

    scout_tsv.write_text("\n".join(rows) + "\n", encoding="utf-8")
    print(f"SCOUT_OK: {scout_tsv} ({len(rows)-1} rows, {scout_tsv.stat().st_size} B)")
    return scout_tsv


def slice_and_conform(video_path: Path, start_raw: str, end_raw: str, campaign_id: str, slug: str, pad_s: float = 2.0, model_name: str = "small") -> Path:
    st = max(0.0, parse_ts(start_raw) - pad_s)
    en = parse_ts(end_raw) + pad_s

    clip_dir = REPO_ROOT / "05_PROJECTS" / campaign_id / slug
    clip_dir.mkdir(parents=True, exist_ok=True)
    raw_slice = clip_dir / "_raw_slice_tmp.mp4"
    conformed = clip_dir / "conformed.mp4"

    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-ss", f"{st:.2f}", "-to", f"{en:.2f}", "-i", str(video_path),
        "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-c:a", "aac", "-b:a", "192k",
        str(raw_slice),
    ], check=True)

    subprocess.run([
        sys.executable, str(REPO_ROOT / "scripts" / "conform_media.py"),
        str(raw_slice), "--output", str(conformed), "--overwrite",
    ], check=True)
    raw_slice.unlink(missing_ok=True)

    # Use existing audio analysis pipeline -> words.tsv (< 3KB)
    y, sr = load_mono_16k(conformed)
    from faster_whisper import WhisperModel  # type: ignore

    model = WhisperModel(model_name, device="cpu", compute_type="int8")
    segs_iter, _ = model.transcribe(y, word_timestamps=True, vad_filter=False, language="en")
    raw_words = [{"start": float(w.start), "end": float(w.end), "word": w.word} for s in segs_iter for w in (s.words or [])]
    scored = compute_words_with_emphasis(raw_words, y, sr)
    tsv_path = clip_dir / "words.tsv"
    write_words_tsv(scored, tsv_path)
    print(f"SLICE_OK: conformed={conformed} words={tsv_path} ({tsv_path.stat().st_size} B)")
    return clip_dir


def main() -> int:
    parser = argparse.ArgumentParser(description="Scout long videos to TSV and extract conformed slices + words.tsv.")
    parser.add_argument("video", help="Source long video path")
    parser.add_argument("--slice", nargs=2, metavar=("START", "END"), help="Extract and conform clip range (HH:MM:SS or sec)")
    parser.add_argument("--campaign", help="Target campaign ID for --slice")
    parser.add_argument("--slug", help="Target clip folder slug for --slice")
    parser.add_argument("--model", default="small", help="Whisper model name (default small)")
    args = parser.parse_args()

    vp = Path(args.video)
    if not vp.exists():
        print(f"Error: video not found: {vp}", file=sys.stderr)
        return 2

    if args.slice:
        if not args.campaign or not args.slug:
            print("Error: --slice requires --campaign and --slug", file=sys.stderr)
            return 2
        slice_and_conform(vp, args.slice[0], args.slice[1], args.campaign, args.slug, model_name=args.model)
    else:
        scout_video(vp, model_name=args.model)
    return 0


if __name__ == "__main__":
    sys.exit(main())
