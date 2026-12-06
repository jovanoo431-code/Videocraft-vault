#!/usr/bin/env python3
"""Generate ultra-compact words.tsv (start\tend\temph\tword) using real audio RMS & syllable stretch."""
import argparse
import json
import sys
from pathlib import Path
from typing import Dict, List

import numpy as np

ENGINE_DIR = Path(__file__).resolve().parent
if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

from valley_snap import load_mono_16k  # noqa: E402


def compute_words_with_emphasis(words: List[Dict], y: np.ndarray, sr: int) -> List[Dict]:
    durs = [max(0.0, float(w["end"]) - float(w["start"])) for w in words if (float(w["end"]) - float(w["start"])) > 0.02]
    med_dur = float(np.median(durs)) if durs else 0.22

    rms_vals = []
    for w in words:
        s0 = max(0, int(float(w["start"]) * sr))
        s1 = min(len(y), int(float(w["end"]) * sr))
        e = float(np.sqrt(np.mean(y[s0:s1] ** 2) + 1e-12)) if s1 > s0 else 0.0
        rms_vals.append(e)
    med_e = float(np.median(rms_vals)) if rms_vals else 0.05
    med_e = max(med_e, 1e-4)

    out = []
    for w, e in zip(words, rms_vals):
        st = round(float(w["start"]), 3)
        en = round(float(w["end"]), 3)
        d = en - st
        dur_ratio = d / max(0.05, med_dur)
        e_ratio = e / med_e
        emph_score = round(max(dur_ratio if d >= 0.35 else 0.0, e_ratio if e >= 0.05 else 0.0, 0.5 * dur_ratio + 0.5 * e_ratio), 2)
        text = str(w["word"]).strip().replace("\t", " ")
        if text:
            out.append({"start": st, "end": en, "emph": emph_score, "word": text})
    return out


def transcribe_words_numpy(y: np.ndarray, sr: int, model_name: str = "small", language: str = "en") -> List[Dict]:
    from faster_whisper import WhisperModel  # type: ignore

    model = WhisperModel(model_name, device="cpu", compute_type="int8")
    segs, _ = model.transcribe(y, word_timestamps=True, vad_filter=False, language=language)
    words = []
    for s in segs:
        for w in s.words or []:
            words.append({"start": float(w.start), "end": float(w.end), "word": w.word})
    return words


def write_words_tsv(rows: List[Dict], out_path: Path) -> None:
    lines = ["start\tend\temph\tword"]
    for r in rows:
        lines.append(f"{r['start']:.3f}\t{r['end']:.3f}\t{r['emph']:.2f}\t{r['word']}")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Analyze word timestamps & acoustic emphasis -> words.tsv")
    parser.add_argument("--media", required=True, help="Input WAV or MP4 video")
    parser.add_argument("--words-json", help="Optional existing words.json to score without re-transcribing")
    parser.add_argument("--out", help="Output words.tsv path (default: <media_dir>/words.tsv)")
    parser.add_argument("--model", default="small", help="Whisper model size if transcribing")
    parser.add_argument("--language", default="en", help="Language code")
    args = parser.parse_args()

    media_path = Path(args.media)
    if not media_path.exists():
        print(f"Error: media not found: {media_path}", file=sys.stderr)
        return 2

    y, sr = load_mono_16k(media_path)
    if args.words_json and Path(args.words_json).exists():
        wj = json.loads(Path(args.words_json).read_text(encoding="utf-8"))
        raw_words = wj.get("words", [])
        if not raw_words and "segments" in wj:
            raw_words = [w for seg in wj["segments"] for w in seg.get("words", [])]
    else:
        raw_words = transcribe_words_numpy(y, sr, model_name=args.model, language=args.language)

    scored = compute_words_with_emphasis(raw_words, y, sr)
    out_path = Path(args.out) if args.out else media_path.parent / "words.tsv"
    write_words_tsv(scored, out_path)
    print(f"WROTE {out_path} ({len(scored)} words, {out_path.stat().st_size} B)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
