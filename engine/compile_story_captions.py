#!/usr/bin/env python3
"""
0-Token Caption Compiler for VideoCraft-Vault v5.1 (Real Studio Rescue).
Compiles ALL Remotion `viral-3d-pop` caption cues from `words.tsv` + `script.md` + `storyboard.json`:
- Forced alignment via `difflib.SequenceMatcher` against `script.md` guarantees 0-error exact wording
  (`AI`, `RAM`, `1-bit`, `Task Manager`, `64GB`, `99%`, zero Whisper misspellings!)
- Chunks 2-4 words cleanly at natural punctuation, pauses > 0.25s, and shot boundaries
- ALL CAPS, <= 2 lines, active per-word highlight timing, max cue <= 2.0s, strictly 0 overlap!
"""
import argparse
import difflib
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional


_NUM_WORDS = {
    "zero": "0", "one": "1", "two": "2", "three": "3", "four": "4", "five": "5",
    "six": "6", "seven": "7", "eight": "8", "nine": "9", "ten": "10",
    "eleven": "11", "twelve": "12", "thirteen": "13", "fourteen": "14", "fifteen": "15",
    "sixteen": "16", "seventeen": "17", "eighteen": "18", "nineteen": "19",
    "twenty": "20", "thirty": "30", "forty": "40", "fifty": "50",
    "sixty": "60", "seventy": "70", "eighty": "80", "ninety": "90",
    "hundred": "100",
}

_NORM_ALIASES = {
    **_NUM_WORDS,
    "sixtyfour": "64",
    "twohundred": "200",
    "ninetynine": "99",
    "percent": "%",
    "bucks": "bucks",
    "dollars": "bucks",
    "gigabyte": "gb",
    "gigabytes": "gb",
}


def _norm_key(token: str) -> str:
    s = re.sub(r"[^a-z0-9%]", "", token.lower())
    return _NORM_ALIASES.get(s, s)


def _normalize_display_tokens(tokens: List[str]) -> List[str]:
    """Collapse spoken `<number> percent` / `<number> %` -> `<N>%` and `$ <num>` -> `$<num>`."""
    out: List[str] = []
    i = 0
    while i < len(tokens):
        cur = tokens[i]
        if i + 1 < len(tokens):
            nxt = tokens[i + 1]
            c_clean = re.sub(r"[^a-z0-9]", "", cur.lower())
            n_m = re.match(r"^(percent|%)([.,!?;:]*)$", nxt.lower())
            if n_m and (c_clean.isdigit() or c_clean in _NUM_WORDS):
                num_str = c_clean if c_clean.isdigit() else _NUM_WORDS[c_clean]
                out.append(f"{num_str}%{n_m.group(2)}")
                i += 2
                continue
            if cur == "$" and re.match(r"^\d+", nxt):
                out.append(f"${nxt}")
                i += 2
                continue
        out.append(cur)
        i += 1
    return out


def _merge_whisper_symbols(rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Merge split Whisper tokens like ('80', '%') -> '80%' and ('$', '5') -> '$5'."""
    out: List[Dict[str, Any]] = []
    i = 0
    while i < len(rows):
        cur = dict(rows[i])
        if i + 1 < len(rows):
            nxt = rows[i + 1]
            cw = cur["word"].strip()
            nw = nxt["word"].strip()
            if (re.match(r"^\d+(?:\.\d+)?$", cw) and nw.startswith("%")) or (cw == "$" and re.match(r"^\d+", nw)):
                cur["word"] = f"{cw}{nw}"
                cur["end_s"] = float(nxt["end_s"])
                cur["emph"] = max(float(cur["emph"]), float(nxt["emph"]))
                out.append(cur)
                i += 2
                continue
        out.append(cur)
        i += 1
    return out


def _extract_script_words(script_path: Path) -> List[str]:
    txt = script_path.read_text(encoding="utf-8-sig")
    if txt.lstrip().startswith("---"):
        parts = txt.split("---", 2)
        if len(parts) >= 3:
            txt = parts[2]
    tokens: List[str] = []
    for ln in txt.splitlines():
        s = ln.strip()
        if not s or s.startswith("#") or s.startswith(">"):
            continue
        clean = re.sub(r"\[[^\]]+\]", " ", s)
        clean = re.sub(r"\([^)]*\b(?:beat|cue|sfx|shot)\b[^)]*\)", " ", clean, flags=re.IGNORECASE)
        clean = re.sub(r"^\*\*[A-Za-z0-9 _-]+:\*\*", " ", clean)
        clean = re.sub(r"^[A-Za-z][A-Za-z0-9 _-]{0,16}:\s+", " ", clean)
        clean = clean.replace('"', "").replace("—", " ")
        for tok in clean.split():
            tok_c = tok.strip()
            if tok_c and re.search(r"[A-Za-z0-9$%]", tok_c):
                tokens.append(tok_c)
    return _normalize_display_tokens(tokens)


def _force_align_words(whisper_words: List[Dict[str, Any]], script_words: List[str]) -> List[Dict[str, Any]]:
    """Map exact `script.md` tokens onto real `words.tsv` acoustic timestamps via SequenceMatcher."""
    if not whisper_words or not script_words:
        return whisper_words

    w_keys = [_norm_key(w["word"]) for w in whisper_words]
    s_keys = [_norm_key(sw) for sw in script_words]
    sm = difflib.SequenceMatcher(None, w_keys, s_keys, autojunk=False)
    aligned: List[Dict[str, Any]] = []

    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for wi, si in zip(range(i1, i2), range(j1, j2)):
                row = dict(whisper_words[wi])
                row["word"] = script_words[si]
                aligned.append(row)
        elif tag == "replace":
            span_start = float(whisper_words[i1]["start_s"])
            span_end = float(whisper_words[i2 - 1]["end_s"])
            total_span = max(0.08, span_end - span_start)
            avg_emph = sum(float(whisper_words[k]["emph"]) for k in range(i1, i2)) / max(1, i2 - i1)
            slice_toks = script_words[j1:j2]
            weights = [max(2, len(re.sub(r"[^A-Za-z0-9]", "", t))) for t in slice_toks]
            w_sum = max(1, sum(weights))
            cur_t = span_start
            for tok, wt in zip(slice_toks, weights):
                dt = total_span * (wt / w_sum)
                aligned.append({
                    "start_s": round(cur_t, 3),
                    "end_s": round(max(cur_t + 0.04, cur_t + dt), 3),
                    "emph": round(avg_emph, 2),
                    "word": tok,
                })
                cur_t += dt
        elif tag == "insert":
            prev_t = aligned[-1]["end_s"] if aligned else float(whisper_words[min(i1, len(whisper_words) - 1)]["start_s"])
            nxt_t = float(whisper_words[i1]["start_s"]) if i1 < len(whisper_words) else prev_t + 0.22 * (j2 - j1)
            gap = max(0.06 * (j2 - j1), nxt_t - prev_t)
            step = min(0.24, gap / max(1, j2 - j1))
            cur_t = prev_t
            for tok in script_words[j1:j2]:
                aligned.append({
                    "start_s": round(cur_t, 3),
                    "end_s": round(cur_t + max(0.05, step), 3),
                    "emph": 1.0,
                    "word": tok,
                })
                cur_t += max(0.05, step)
        # tag == "delete": drop stray Whisper extra tokens not present in script.md

    return aligned or whisper_words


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


def _finalize_cue_fields(cue: Dict[str, Any], accent: str) -> None:
    tokens_upper = [x["word"].upper() for x in cue["words"]]
    cue["lines"] = _split_lines(tokens_upper)
    best_w = max(cue["words"], key=lambda x: (x["emph"], len(re.sub(r"[^A-Z0-9]", "", x["word"].upper()))))
    emph_clean = re.sub(r"[^A-Z0-9'%]", "", best_w["word"].upper())
    has_num = any(ch_c.isdigit() for ch_c in best_w["word"])
    cue["emphasis_word"] = emph_clean or None
    cue["emphasis_accent"] = bool(best_w["emph"] >= 1.10 or has_num or len(cue["words"]) <= 2)
    cue["_accent_hint"] = accent


def verify_caption_integrity(
    cues: List[Dict[str, Any]],
    expected_tokens: List[str],
    min_cue_limit_s: float = 0.25,
) -> Dict[str, Any]:
    """Verify >=98% script word coverage, min cue >= 0.25s, max cue <= 2.0s, and 0 overlaps."""
    cue_tokens = [w["word"].upper() for c in cues for w in (c.get("words") or [])]
    exp_norm = [_norm_key(t) for t in expected_tokens if _norm_key(t)]
    got_norm = [_norm_key(t) for t in cue_tokens if _norm_key(t)]
    sm = difflib.SequenceMatcher(None, exp_norm, got_norm, autojunk=False)
    matched = sum(b.size for b in sm.get_matching_blocks())
    coverage = round(matched / max(1, len(exp_norm)), 4) if exp_norm else 1.0
    durs = [round(float(c["end_s"]) - float(c["start_s"]), 4) for c in cues]
    min_d = min(durs, default=0.0)
    max_d = max(durs, default=0.0)
    overlaps = sum(1 for i in range(len(cues) - 1) if cues[i]["end_s"] > cues[i + 1]["start_s"] + 1e-4)
    return {
        "cue_count": len(cues),
        "word_coverage": coverage,
        "min_cue_s": round(min_d, 3),
        "max_cue_s": round(max_d, 3),
        "overlaps": overlaps,
        "ok": bool(coverage >= 0.98 and (not cues or min_d >= min_cue_limit_s) and max_d <= 2.0 and overlaps == 0),
    }


def compile_captions(
    words_tsv_path: Path,
    storyboard: Dict[str, Any],
    accent_color: Optional[str] = None,
    script_path: Optional[Path] = None,
) -> List[Dict[str, Any]]:
    words = _merge_whisper_symbols(load_words_tsv(words_tsv_path))
    resolved_script = script_path if script_path is not None else (words_tsv_path.parent / "script.md")
    sc_words: List[str] = []
    if resolved_script.exists():
        sc_words = _extract_script_words(resolved_script)
        if sc_words:
            words = _force_align_words(words, sc_words)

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

    for i in range(len(cues) - 1):
        nxt_st = cues[i + 1]["start_s"]
        if cues[i]["end_s"] > nxt_st:
            cues[i]["end_s"] = round(max(cues[i]["start_s"] + 0.05, nxt_st), 3)
        if cues[i]["end_s"] - cues[i]["start_s"] > 2.0:
            cues[i]["end_s"] = round(cues[i]["start_s"] + 1.98, 3)
    if cues and cues[-1]["end_s"] - cues[-1]["start_s"] > 2.0:
        cues[-1]["end_s"] = round(cues[-1]["start_s"] + 1.98, 3)

    # Enforce minimum cue duration >= 0.25s so fast words are never skipped/flashed
    idx = 0
    while idx < len(cues):
        dur = cues[idx]["end_s"] - cues[idx]["start_s"]
        if dur < 0.25:
            max_end = cues[idx + 1]["start_s"] if idx + 1 < len(cues) else (cues[idx]["start_s"] + 0.40)
            if max_end - cues[idx]["start_s"] >= 0.25:
                cues[idx]["end_s"] = round(min(cues[idx]["start_s"] + 0.30, max_end), 3)
            elif idx + 1 < len(cues) and (cues[idx + 1]["end_s"] - cues[idx]["start_s"]) <= 2.0:
                cues[idx + 1]["start_s"] = cues[idx]["start_s"]
                cues[idx + 1]["words"] = cues[idx]["words"] + cues[idx + 1]["words"]
                _finalize_cue_fields(cues[idx + 1], accent)
                cues.pop(idx)
                continue
            elif idx > 0 and (cues[idx]["end_s"] - cues[idx - 1]["start_s"]) <= 2.0:
                cues[idx - 1]["end_s"] = cues[idx]["end_s"]
                cues[idx - 1]["words"] = cues[idx - 1]["words"] + cues[idx]["words"]
                _finalize_cue_fields(cues[idx - 1], accent)
                cues.pop(idx)
                continue
        idx += 1

    for cid, c in enumerate(cues, start=1):
        c["id"] = cid

    return cues


def main() -> int:
    parser = argparse.ArgumentParser(description="0-Token Word-Synchronized Caption Compiler (viral-3d-pop + script forced alignment)")
    parser.add_argument("--words", required=True, help="words.tsv path")
    parser.add_argument("--storyboard", required=True, help="storyboard.json path")
    parser.add_argument("--script", help="Optional script.md for forced alignment (defaults to <words_dir>/script.md)")
    parser.add_argument("--out", help="Optional output JSON path (prints JSON summary if omitted)")
    args = parser.parse_args()

    sb = json.loads(Path(args.storyboard).read_text(encoding="utf-8-sig"))
    sc_path = Path(args.script) if args.script else (Path(args.words).parent / "script.md")
    cues = compile_captions(
        Path(args.words),
        sb,
        script_path=sc_path if sc_path.exists() else None,
    )
    exp = _extract_script_words(sc_path) if sc_path.exists() else [r["word"] for r in load_words_tsv(Path(args.words))]
    stats = verify_caption_integrity(cues, exp)

    if args.out:
        Path(args.out).write_text(json.dumps(cues, indent=2), encoding="utf-8")
    print(json.dumps(stats))
    return 0 if stats["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
