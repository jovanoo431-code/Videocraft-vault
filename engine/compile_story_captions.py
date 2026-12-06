#!/usr/bin/env python3
"""
0-Token Caption Compiler for VideoCraft-Vault v5.0.
Compiles ALL Remotion `viral-3d-pop` caption cues directly from `words.tsv` + `storyboard.json`:
- Chunks 2-4 words cleanly at natural punctuation, pauses > 0.25s, and shot boundaries
- ALL CAPS, <= 2 lines, active per-word highlight timing, max cue <= 2.0s, strictly 0 overlap!
"""
import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional


def load_words_tsv(path: Path) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    for ln in path.read_text(encoding="utf-8").splitlines()[1:]:
        parts = ln.split("\t")
        if len(parts) < 4:
            continue
        st = float(parts[0])
        en = max(st + 0.04, float(parts[1]))
        emph = float(parts[2])
        word = parts[3].strip()
        if word:
            rows.append({"start_s": st, "end_s": en, "emph": emph, "word": word})
    return rows


def _shot_for_time(t: float, shots: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    for s in shots:
        if float(s["start_s"]) - 1e-4 <= t < float(s["end_s"]):
            return s
    return None


def _split_lines(tokens: List[str], max_chars_per_line: int = 16) -> List[str]:
    joined = " ".join(tokens)
    if len(tokens) <= 2 and len(joined) <= max_chars_per_line:
        return [joined]
    if len(joined) <= max_chars_per_line:
        return [joined]
    mid = max(1, len(tokens) // 2)
    best_idx = mid
    best_diff = 999
    for i in range(1, len(tokens)):
        l1 = " ".join(tokens[:i])
        l2 = " ".join(tokens[i:])
        diff = abs(len(l1) - len(l2))
        if diff < best_diff:
            best_diff = diff
            best_idx = i
    return [" ".join(tokens[:best_idx]), " ".join(tokens[best_idx:])]


def compile_captions(
    words_tsv_path: Path,
    storyboard: Dict[str, Any],
    accent_color: Optional[str] = None,
) -> List[Dict[str, Any]]:
    words = load_words_tsv(words_tsv_path)
    shots = storyboard.get("shots") or []
    accent = accent_color or storyboard.get("meta", {}).get("caption_accent_color", "#FACC15")

    visible_words: List[Dict[str, Any]] = []
    for w in words:
        mid_t = 0.5 * (w["start_s"] + w["end_s"])
        sh = _shot_for_time(mid_t, shots)
        if sh and sh.get("hide_captions"):
            continue
        w_copy = dict(w)
        w_copy["shot_id"] = sh["id"] if sh else None
        visible_words.append(w_copy)

    if not visible_words:
        return []

    chunks: List[List[Dict[str, Any]]] = []
    cur: List[Dict[str, Any]] = []

    for idx, w in enumerate(visible_words):
        if cur:
            prev = cur[-1]
            pause = w["start_s"] - prev["end_s"]
            chunk_dur = w["end_s"] - cur[0]["start_s"]
            prev_punct = bool(re.search(r"[.!?,:;—]$", prev["word"]))
            shot_changed = w.get("shot_id") != prev.get("shot_id")
            cur_chars = sum(len(x["word"]) for x in cur) + len(cur) + len(w["word"])

            should_flush = (
                len(cur) >= 4
                or (len(cur) >= 2 and prev_punct)
                or pause > 0.25
                or shot_changed
                or chunk_dur > 1.85
                or (len(cur) >= 2 and cur_chars > 26)
            )
            if should_flush:
                chunks.append(cur)
                cur = []
        cur.append(w)

    if cur:
        # Merge single trailing orphan word into previous chunk if same shot, < 5 words, and < 1.95s
        if (
            len(cur) == 1
            and chunks
            and len(chunks[-1]) < 4
            and chunks[-1][-1].get("shot_id") == cur[0].get("shot_id")
            and (cur[0]["end_s"] - chunks[-1][0]["start_s"]) <= 1.95
        ):
            chunks[-1].append(cur[0])
        else:
            chunks.append(cur)

    cues: List[Dict[str, Any]] = []
    for cid, ch in enumerate(chunks, start=1):
        st = round(ch[0]["start_s"], 3)
        en = round(min(ch[-1]["end_s"] + 0.08, st + 1.98), 3)
        if en <= st + 0.08:
            en = round(st + 0.12, 3)

        tokens_upper = [x["word"].upper() for x in ch]
        lines = _split_lines(tokens_upper)

        best_w = max(ch, key=lambda x: (x["emph"], len(re.sub(r"[^A-Z0-9]", "", x["word"].upper()))))
        emph_clean = re.sub(r"[^A-Z0-9']", "", best_w["word"].upper())
        has_num = any(ch_c.isdigit() for ch_c in best_w["word"])
        emph_accent = bool(best_w["emph"] >= 1.10 or has_num or len(ch) <= 2)

        w_timings = [
            {
                "word": x["word"].upper(),
                "start_s": round(x["start_s"], 3),
                "end_s": round(x["end_s"], 3),
                "emph": round(x["emph"], 2),
            }
            for x in ch
        ]

        cues.append({
            "id": cid,
            "start_s": st,
            "end_s": en,
            "speaker": "narrator",
            "color": "#FFFFFF",
            "mode": "viral-3d-pop",
            "lines": lines,
            "emphasis_word": emph_clean or None,
            "emphasis_accent": emph_accent,
            "words": w_timings,
            "_accent_hint": accent,
        })

    # Strictly enforce 0 overlap and <= 2.0s max duration
    for i in range(len(cues) - 1):
        nxt_st = cues[i + 1]["start_s"]
        if cues[i]["end_s"] > nxt_st:
            cues[i]["end_s"] = round(max(cues[i]["start_s"] + 0.05, nxt_st), 3)
        if cues[i]["end_s"] - cues[i]["start_s"] > 2.0:
            cues[i]["end_s"] = round(cues[i]["start_s"] + 1.98, 3)
    if cues and cues[-1]["end_s"] - cues[-1]["start_s"] > 2.0:
        cues[-1]["end_s"] = round(cues[-1]["start_s"] + 1.98, 3)

    return cues


def main() -> int:
    parser = argparse.ArgumentParser(description="0-Token Word-Synchronized Caption Compiler (viral-3d-pop)")
    parser.add_argument("--words", required=True, help="words.tsv path")
    parser.add_argument("--storyboard", required=True, help="storyboard.json path")
    parser.add_argument("--out", help="Optional output JSON path (prints JSON summary if omitted)")
    args = parser.parse_args()

    sb = json.loads(Path(args.storyboard).read_text(encoding="utf-8-sig"))
    cues = compile_captions(Path(args.words), sb)
    max_dur = max((c["end_s"] - c["start_s"] for c in cues), default=0.0)
    overlaps = sum(1 for i in range(len(cues) - 1) if cues[i]["end_s"] > cues[i + 1]["start_s"] + 1e-4)

    if args.out:
        Path(args.out).write_text(json.dumps(cues, indent=2), encoding="utf-8")
    print(json.dumps({"cue_count": len(cues), "max_cue_s": round(max_dur, 3), "overlaps": overlaps}))
    return 0 if overlaps == 0 and max_dur <= 2.0 else 1


if __name__ == "__main__":
    sys.exit(main())
