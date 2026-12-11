#!/usr/bin/env python3
"""
Blocking Pre-Render Sanitizer for VideoCraft-Vault v5.3 3D Storyboards.
Validates storyboard.json against storyboard.schema.json + live Python stage catalogs,
timeline contiguity, v5.3 Hyper-Retention pacing (S01<=1.8s, dynamic hook cam, 0-15s<=2.5s,
rest<=3.0s, rehook 42-62%), mobile screen readability >=32%, and SFX coverage.
"""
import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

import jsonschema

ENGINE_DIR = Path(__file__).resolve().parent
REPO_ROOT = ENGINE_DIR.parent
if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

from blender_studio.camera_director import CAM_MOVES  # noqa: E402
from blender_studio.character_rig import ACCESSORIES, EXPRESSIONS, HAIR_STYLES, OUTFIT_STYLES, POSES  # noqa: E402
from blender_studio.environments import ENV_CATALOG, LIGHTING_MOODS, estimate_screen_bounds  # noqa: E402
from blender_studio.props_and_fx import FX_CATALOG, PROP_CATALOG  # noqa: E402
from blender_studio.screen_animator import SCREEN_TEMPLATES  # noqa: E402
from sfx_bootstrap import SFX_KEYS  # noqa: E402

HOOK_DYNAMIC_CAM_MOVES = (
    "push_in",
    "dutch_punch",
    "crane_up",
    "orbit_left",
    "orbit_right",
    "impact_shake",
)

_NEG_MOOD_WORDS = {
    "break", "breaks", "broken", "wiped", "wipe", "erased", "erase", "erasing",
    "lose", "loses", "lost", "crash", "crashed", "slop", "deleted", "delete",
    "gone", "vanish", "vanished", "worst", "dead", "bankrupt", "destroyed",
    "collapse", "fail", "failed", "panic", "disaster",
}
_DMG_SCREEN_WORDS = ("WIPED", "BROKEN", "ERASED", "LOST", "DELETED", "CRASH", "BURNED")
_NUM_WORD_MAP = {
    "zero": "0", "one": "1", "two": "2", "three": "3", "four": "4", "five": "5",
    "six": "6", "seven": "7", "eight": "8", "nine": "9", "ten": "10",
    "twenty": "20", "thirty": "30", "forty": "40", "fifty": "50",
    "sixty": "60", "seventy": "70", "eighty": "80", "ninety": "90",
    "hundred": "100", "half": "50",
}


def _load_story_words(story_dir: Path) -> List[Tuple[float, float, str]]:
    tsv = story_dir / "words.tsv"
    if not tsv.exists():
        return []
    out: List[Tuple[float, float, str]] = []
    for ln in tsv.read_text(encoding="utf-8-sig").splitlines()[1:]:
        parts = ln.split("\t")
        if len(parts) < 4:
            continue
        try:
            st, en = float(parts[0]), float(parts[1])
            w = parts[3].strip()
            if w:
                out.append((st, en, w))
        except ValueError:
            continue
    return out


def _words_in_window(words: List[Tuple[float, float, str]], st: float, en: float, pad: float = 0.0) -> List[str]:
    res: List[str] = []
    for wst, wen, w in words:
        mid = 0.5 * (wst + wen)
        if (st - pad) <= mid <= (en + pad):
            res.append(w)
    return res


def sanitize_storyboard(story_target: Path) -> Dict[str, Any]:
    sb_path = story_target / "storyboard.json" if story_target.is_dir() else story_target
    if not sb_path.exists():
        return {"status": "fail", "errors": [f"storyboard.json not found: {sb_path}"], "warnings": []}

    sb = json.loads(sb_path.read_text(encoding="utf-8-sig"))
    schema = json.loads((ENGINE_DIR / "schemas" / "storyboard.schema.json").read_text(encoding="utf-8"))

    errors: List[str] = []
    warnings: List[str] = []

    try:
        jsonschema.validate(instance=sb, schema=schema)
    except jsonschema.ValidationError as exc:
        errors.append(f"SCHEMA_ERROR: {exc.message} (at {'/'.join(str(p) for p in exc.path)})")
        return {"status": "fail", "errors": errors, "warnings": warnings}

    cast = sb.get("cast", {})
    for cid, cspec in cast.items():
        if cspec["hair_style"] not in HAIR_STYLES:
            errors.append(f"CAST_UNKNOWN_HAIR: {cid}.{cspec['hair_style']}")
        if cspec["outfit_style"] not in OUTFIT_STYLES:
            errors.append(f"CAST_UNKNOWN_OUTFIT: {cid}.{cspec['outfit_style']}")
        for acc in cspec.get("accessories") or []:
            if acc not in ACCESSORIES:
                errors.append(f"CAST_UNKNOWN_ACC: {cid}.{acc}")

    shots = sb.get("shots", [])
    if not shots:
        errors.append("EMPTY_SHOTS: storyboard must define at least 1 shot")
        return {"status": "fail", "errors": errors, "warnings": warnings}

    if float(shots[0]["start_s"]) > 0.05:
        errors.append(f"TIMELINE_GAP_START: first shot starts at {shots[0]['start_s']}s (must start at 0.0s)")

    first_hook_ok = any(
        float(s["start_s"]) < 3.0
        and (s.get("kind") == "comic_2d" or bool(s.get("actors")) or bool(s.get("screens")) or bool(s.get("props")))
        for s in shots
    )
    if not first_hook_ok:
        errors.append("MISSING_OPENING_HOOK: first 3.0s must contain an actor, screen, prop, or comic_2d card")

    comic_count = sum(1 for s in shots if s.get("kind") == "comic_2d")
    if comic_count > 1:
        errors.append(f"MAX_ONE_COMIC_CUTAWAY: found {comic_count} comic_2d cutaways (max 1 per Short)")

    env_counts: Dict[str, int] = {}
    consec_env = 0
    consec_env_cam = 0
    prev_env_key = None
    prev_env_cam_key = None
    rehook_s = sb.get("meta", {}).get("rehook_drop_s")

    prev_end = None
    prev_screens = set()
    total_dur = float(shots[-1]["end_s"])
    story_words = _load_story_words(sb_path.parent)

    if rehook_s is not None and total_dur > 0:
        pct = float(rehook_s) / total_dur
        if pct > 0.62:
            errors.append(
                f"REHOOK_TOO_LATE: meta.rehook_drop_s={rehook_s}s is at {pct * 100:.1f}% of {total_dur:.2f}s "
                "(must be 42-62%, never > 65%)"
            )
        elif pct < 0.42:
            warnings.append(
                f"REHOOK_TOO_EARLY: meta.rehook_drop_s={rehook_s}s is at {pct * 100:.1f}% of {total_dur:.2f}s "
                "(target 48-58%)"
            )

    for idx, s in enumerate(shots):
        sid = s["id"]
        st, en = float(s["start_s"]), float(s["end_s"])
        dur = en - st
        if dur <= 0:
            errors.append(f"NON_POSITIVE_SHOT: {sid} duration={dur:.2f}s")
        elif dur < 0.8:
            errors.append(f"FLASH_SHOT_TOO_SHORT: {sid} duration={dur:.2f}s (< 0.8s)")
        elif idx == 0:
            if dur > 2.0:
                errors.append(f"HOOK_SHOT_TOO_LONG: {sid} duration={dur:.2f}s (S01 must be <= 1.8s, hard max 2.0s)")
            elif dur > 1.8:
                warnings.append(f"HOOK_SHOT_WARN: {sid} duration={dur:.2f}s (> 1.8s hyper-retention target)")
        elif st < 15.0 and dur > 2.5:
            errors.append(f"EARLY_PACING_DRAG: {sid} starts at {st:.2f}s (< 15s) with duration={dur:.2f}s (max 2.5s)")
        elif dur > 3.0:
            errors.append(f"SHOT_TOO_LONG: {sid} duration={dur:.2f}s (hard max 3.0s)")
        elif dur > 2.6:
            warnings.append(f"SHOT_PACING_WARN: {sid} duration={dur:.2f}s (> 2.6s target)")

        if idx == 0 and s.get("kind") == "3d":
            cm = s.get("cam_move")
            if cm not in HOOK_DYNAMIC_CAM_MOVES:
                errors.append(
                    f"HOOK_STATIC_CAMERA: {sid} uses cam_move='{cm}'; S01 must use dynamic {HOOK_DYNAMIC_CAM_MOVES}"
                )

        if prev_end is not None:
            gap = st - prev_end
            if abs(gap) > 0.02:
                errors.append(f"TIMELINE_NON_CONTIGUOUS: before {sid} prev_end={prev_end:.3f}s != start={st:.3f}s")
        prev_end = en

        kind = s["kind"]
        if rehook_s is not None and (st - 0.05) <= float(rehook_s) < en and kind == "3d":
            if s.get("cam_view") not in ("closeup_reaction", "hero_med", "two_shot"):
                errors.append(
                    f"REHOOK_NOT_FRONTAL: {sid} covers rehook_drop_s={rehook_s}s using '{s.get('cam_view')}'; "
                    "use frontal 'closeup_reaction', 'hero_med', or 'two_shot'"
                )

        if kind == "3d":
            env = s.get("env")
            if env not in ENV_CATALOG:
                errors.append(f"UNKNOWN_ENV: {sid}.{env}")
                continue
            env_counts[env] = env_counts.get(env, 0) + 1
            consec_env = consec_env + 1 if env == prev_env_key else 1
            prev_env_key = env
            env_cam = (env, s.get("cam_view"))
            consec_env_cam = consec_env_cam + 1 if env_cam == prev_env_cam_key else 1
            prev_env_cam_key = env_cam
            if consec_env > 3:
                errors.append(f"ENV_STAGNATION: {sid} exceeds 3 consecutive shots in '{env}'")
            elif consec_env_cam > 2:
                errors.append(f"ENV_STAGNATION: {sid} repeats ({env}, {s.get('cam_view')}) > 2 consecutive shots")
            env_cfg = ENV_CATALOG[env]
            if s.get("cam_view") not in env_cfg["cam_views"]:
                errors.append(f"UNKNOWN_CAM_VIEW: {sid}.{s.get('cam_view')} in {env}")
            if s.get("cam_move") not in CAM_MOVES:
                errors.append(f"UNKNOWN_CAM_MOVE: {sid}.{s.get('cam_move')}")
            if s.get("lighting_mood") not in LIGHTING_MOODS:
                errors.append(f"UNKNOWN_LIGHTING: {sid}.{s.get('lighting_mood')}")

            for a in s.get("actors") or []:
                aid = a["id"]
                if aid not in cast:
                    errors.append(f"UNKNOWN_CAST_ID: {sid} references '{aid}' not in cast")
                if a["slot"] not in env_cfg["slots"]:
                    errors.append(f"UNKNOWN_SLOT: {sid} actor '{aid}' uses slot '{a['slot']}' not in {env} {list(env_cfg['slots'].keys())}")
                if a["pose"] not in POSES:
                    errors.append(f"UNKNOWN_POSE: {sid}.{a['pose']}")
                if a["expr"] not in EXPRESSIONS:
                    errors.append(f"UNKNOWN_EXPR: {sid}.{a['expr']}")

            if len(s.get("actors") or []) >= 2 and s.get("cam_view") == "hero_med":
                errors.append(
                    f"DIALOGUE_TIGHT_CROP: {sid} has {len(s['actors'])} actors using 'hero_med'; use 'two_shot', 'wide_establish', or 'over_shoulder'"
                )

            cur_screens = set()
            for sc in s.get("screens") or []:
                sig = (sc["template"], str(sc["title"]).strip().upper(), sc.get("start_val"), sc.get("end_val"))
                cur_screens.add(sig)
                if sc["template"] not in SCREEN_TEMPLATES:
                    errors.append(f"UNKNOWN_SCREEN_TPL: {sid}.{sc['template']}")
                if sc["template"] == "price_sign" and sc.get("start_val") == sc.get("end_val"):
                    errors.append(f"PRICE_SIGN_NO_CHANGE: {sid} price_sign has start_val == end_val ({sc.get('start_val')})")
                scr_blob = f"{sc.get('title', '')} {sc.get('subtitle', '')}".upper()
                if any(dw in scr_blob for dw in _DMG_SCREEN_WORDS):
                    if sc.get("start_val") is not None and sc.get("end_val") is not None:
                        if float(sc["end_val"]) < float(sc["start_val"]):
                            errors.append(
                                f"SCREEN_DIRECTION_BUG: {sid} '{sc['title']}' implies damage/loss "
                                f"but animates downward ({sc['start_val']} -> {sc['end_val']}); animate upward (e.g. 0 -> 80) or rename to remaining count"
                            )
                sl = sc.get("slot", "bg_screen")
                if sl not in env_cfg["slots"]:
                    errors.append(f"UNKNOWN_SCREEN_SLOT: {sid}.{sl} not in {env}")
            dups = cur_screens & prev_screens
            if dups:
                errors.append(f"DUPLICATE_CONSECUTIVE_SCREEN: {sid} repeats identical consecutive screen {sorted(dups)[0]}")
            prev_screens = cur_screens

            if s.get("screens") and s.get("cam_view") in ("hero_med", "screen_closeup"):
                for a in s.get("actors") or []:
                    off = a.get("offset") or [0.0, 0.0, 0.0]
                    if a.get("slot") == "center_hero" and abs(float(off[0])) < 0.2:
                        warnings.append(f"ACTOR_SCREEN_BLOCK: {sid} un-offset center_hero '{a['id']}' may block bg_screen")

            if s.get("screens"):
                bounds_l = [
                    estimate_screen_bounds(env, str(s.get("cam_view")), sc.get("slot", "bg_screen"), sc["template"])
                    for sc in s.get("screens") or []
                ]
                max_ratio = max((b["width_ratio"] for b in bounds_l), default=1.0)
                if max_ratio < 0.32:
                    warnings.append(
                        f"SCREEN_TOO_SMALL: {sid} max screen width coverage={max_ratio * 100:.1f}% (< 32%); "
                        "render_shot will auto-tighten camera"
                    )
                if any(b["clipped"] and b["left_u"] < 0.98 and b["right_u"] > 0.02 for b in bounds_l):
                    warnings.append(
                        f"SCREEN_EDGE_CLIP: {sid} screen bezel exceeds [4%..96%]; render_shot will auto-pullback"
                    )

            if story_words:
                win_toks = {re.sub(r"[^a-z]", "", w.lower()) for w in _words_in_window(story_words, st, en, pad=0.15)}
                neg_hits = sorted(win_toks & _NEG_MOOD_WORDS)
                if neg_hits:
                    for a in s.get("actors") or []:
                        if a.get("pose") == "arms_raised_celebrate" or a.get("expr") == "happy":
                            errors.append(
                                f"MOOD_MISMATCH: {sid} actor '{a['id']}' uses positive pose/expr ({a.get('pose')}/{a.get('expr')}) "
                                f"on negative narration ({', '.join(neg_hits)})"
                            )

            for p in s.get("props") or []:
                if p["type"] not in PROP_CATALOG:
                    errors.append(f"UNKNOWN_PROP: {sid}.{p['type']}")
                sl = p.get("slot", "hero_prop")
                if sl not in env_cfg["slots"]:
                    errors.append(f"UNKNOWN_PROP_SLOT: {sid}.{sl} not in {env}")

            for f in s.get("fx") or []:
                if f["type"] not in FX_CATALOG:
                    errors.append(f"UNKNOWN_FX: {sid}.{f['type']}")
                sl = f.get("slot", "center_hero")
                if sl not in env_cfg["slots"]:
                    errors.append(f"UNKNOWN_FX_SLOT: {sid}.{sl} not in {env}")

        else:
            if kind == "comic_2d" and story_words:
                headline = str((s.get("comic_card") or {}).get("headline", ""))
                win_raw = _words_in_window(story_words, st, en, pad=0.35)
                win_norm = set()
                for wt in win_raw:
                    cl = re.sub(r"[^a-z0-9]", "", wt.lower())
                    if cl:
                        win_norm.add(cl)
                        if cl in _NUM_WORD_MAP:
                            win_norm.add(_NUM_WORD_MAP[cl])
                h_nums = re.findall(r"\d+", headline)
                h_words = [w for w in re.findall(r"[a-z]{4,}", headline.lower())]
                num_ok = all(n in win_norm for n in h_nums)
                word_ok = any(any(hw[:4] in wn or wn[:4] in hw for wn in win_norm if len(wn) >= 4) for hw in h_words)
                if (h_nums and not num_ok) or (not h_nums and h_words and not word_ok):
                    errors.append(
                        f"COMIC_TEXT_DESYNC: {sid} headline '{headline}' does not match narration in [{st:.2f}..{en:.2f}s] ({' '.join(win_raw)})"
                    )
            prev_screens = set()
            prev_env_key = None
            prev_env_cam_key = None
            consec_env = 0
            consec_env_cam = 0

        for sfx_item in s.get("sfx") or []:
            skey = sfx_item if isinstance(sfx_item, str) else sfx_item.get("key")
            if skey not in SFX_KEYS:
                errors.append(f"UNKNOWN_SFX: {sid}.{skey}")

        high_impact = (
            kind == "comic_2d"
            or s.get("cam_move") == "impact_shake"
            or any(fx.get("type") in ("shockwave_ring", "freeze_beam", "electric_arcs") for fx in (s.get("fx") or []))
        )
        if high_impact and not (s.get("sfx")):
            warnings.append(f"MISSING_IMPACT_SFX: {sid} has high-impact motion/cutaway without explicit sfx[]")

    if len(shots) >= 8:
        for env_k, cnt in env_counts.items():
            if cnt > 4:
                errors.append(f"ENV_OVERUSE: '{env_k}' used {cnt}x (max 4x per Short)")

    return {
        "status": "pass" if not errors else "fail",
        "slug": sb["meta"]["slug"],
        "shot_count": len(shots),
        "total_duration_s": round(float(shots[-1]["end_s"]), 3),
        "errors": errors,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Pre-Render Storyboard Gate v5.0")
    parser.add_argument("target", help="Story directory or storyboard.json")
    args = parser.parse_args()

    res = sanitize_storyboard(Path(args.target))
    print(f"SanitizeStory [{res.get('slug', '?')}]: {res['status'].upper()} ({len(res['errors'])} error(s), {len(res['warnings'])} warning(s))")
    for w in res["warnings"]:
        print(f"  WARN: {w}")
    for e in res["errors"]:
        print(f"  ERR:  {e}")
    return 0 if res["status"] == "pass" else 1


if __name__ == "__main__":
    sys.exit(main())
