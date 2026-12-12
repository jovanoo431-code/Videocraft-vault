#!/usr/bin/env python3
"""
Blocking Pre-Render Sanitizer for VideoCraft-Vault v6.0 (True Cinema & Viral Retention Engine).
Validates storyboard.json against storyboard.schema.json + live Python stage catalogs,
timeline contiguity, v6.0 Hyper-Retention pacing, AND 5 new anti-monotony / cinema guardrails:
- BILLBOARD_MONOTONY (max 2 consecutive actor+screen shots; max 45% of total shots)
- HOOK_MUST_BE_CINEMATIC (S01 must use cinema set / macro_device / blackout_wave / comic_2d / pure action)
- BINARY_EVENT_PERCENT_BUG (binary events require status_alert / phone_screen_ui / system_grid_offline)
- WRONG_ENV_FOR_TOPIC (blocks factory_exterior on flights/banks, warehouse_giant on markets/cards)
- MAX_SCREEN_TEMPLATE_REUSE (max 2x per screen template across a Short)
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
from blender_studio.cartoon_actor_rig import CARTOON_EXPRESSIONS, CARTOON_OUTFITS, CARTOON_POSES  # noqa: E402
from blender_studio.cartoon_gags import CARRY_ITEMS, GAG_CATALOG  # noqa: E402
from blender_studio.character_rig import ACCESSORIES, EXPRESSIONS, HAIR_STYLES, OUTFIT_STYLES, POSES  # noqa: E402
from blender_studio.diorama_world import DIORAMA_ENV_CATALOG  # noqa: E402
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
    "aerial_descend",
    "snap_zoom_in",
    "snap_zoom_out",
    "diorama_orbit",
    "whip_pan_entry",
)

CARTOON_FORBIDDEN_DASHBOARD_SCREENS = (
    "progress_upgrade",
    "error_404_wall",
    "task_manager",
    "breaking_ticker",
)

_CINEMATIC_HOOK_ENVS = ("space_orbit", "macro_device", "street_traffic", "multi_town_aerial", "town_diorama")

_NEG_MOOD_WORDS = {
    "break", "breaks", "broken", "wiped", "wipe", "erased", "erase", "erasing",
    "lose", "loses", "lost", "crash", "crashed", "slop", "deleted", "delete",
    "gone", "vanish", "vanished", "worst", "dead", "bankrupt", "destroyed",
    "collapse", "fail", "failed", "panic", "disaster",
}
_SHOCK_WORDS = {"terrifying", "secret", "halted", "crash", "failure", "blackout", "shocked", "tripping"}
_DMG_SCREEN_WORDS = ("WIPED", "BROKEN", "ERASED", "LOST", "DELETED", "CRASH", "BURNED")
_BINARY_EVENT_WORDS = (
    "DECLINED", "OFFLINE", "LOCKED", "DEAD", "NO CASH", "NO SIGNAL",
    "OUT OF SERVICE", "FROZEN", "DISCONNECTED", "NO CARRIER",
)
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

    world_style = str(sb.get("meta", {}).get("world_render_style", "hybrid_textured"))
    is_cartoon_world = (world_style == "cartoon_diorama")
    valid_outfits = set(OUTFIT_STYLES) | (set(CARTOON_OUTFITS) if is_cartoon_world else set())
    valid_poses = set(POSES) | (set(CARTOON_POSES) if is_cartoon_world else set())
    valid_exprs = set(EXPRESSIONS) | (set(CARTOON_EXPRESSIONS) if is_cartoon_world else set())

    cast = sb.get("cast", {})
    for cid, cspec in cast.items():
        if not is_cartoon_world:
            for req_k in ("skin", "hair_style", "hair_color", "outfit_style", "outfit_color"):
                if req_k not in cspec:
                    errors.append(f"CAST_MISSING_FIELD: {cid}.{req_k}")
        if "hair_style" in cspec and cspec["hair_style"] not in HAIR_STYLES:
            errors.append(f"CAST_UNKNOWN_HAIR: {cid}.{cspec['hair_style']}")
        if "outfit_style" in cspec and cspec["outfit_style"] not in valid_outfits:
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
        and (
            s.get("kind") == "comic_2d"
            or s.get("env") in _CINEMATIC_HOOK_ENVS
            or bool(s.get("actors"))
            or bool(s.get("screens"))
            or bool(s.get("props"))
            or bool(s.get("gags"))
        )
        for s in shots
    )
    if not first_hook_ok:
        errors.append("MISSING_OPENING_HOOK: first 3.0s must contain a cinema set, actor, screen, prop, or comic_2d card")

    comic_count = sum(1 for s in shots if s.get("kind") == "comic_2d")
    if comic_count > 1:
        errors.append(f"MAX_ONE_COMIC_CUTAWAY: found {comic_count} comic_2d cutaways (max 1 per Short)")

    env_counts: Dict[str, int] = {}
    tpl_counts: Dict[str, int] = {}
    billboard_shots = 0
    consec_billboards = 0
    consec_env = 0
    consec_env_cam = 0
    prev_env_key = None
    prev_env_cam_key = None
    rehook_s = sb.get("meta", {}).get("rehook_drop_s")
    twist_s = sb.get("meta", {}).get("twist_drop_s")
    music_acts = sb.get("meta", {}).get("music_acts")

    if is_cartoon_world:
        if not isinstance(music_acts, list) or len(music_acts) < 2:
            errors.append(
                "THREE_ACT_MUSIC_REQUIRED: cartoon_diorama requires meta.music_acts with >= 2 acts "
                "(recommended 3: curious -> chaos -> emotional)"
            )
        else:
            if len(music_acts) == 2:
                warnings.append("THREE_ACT_MUSIC_RECOMMENDED: only 2 music_acts defined (3 recommended: curious -> chaos -> emotional)")
            prev_act_st = -0.01
            for ai, act in enumerate(music_acts):
                ast, aen = float(act["start_s"]), float(act["end_s"])
                if aen <= ast:
                    errors.append(f"THREE_ACT_MUSIC_INVALID: music_acts[{ai}] has end_s={aen} <= start_s={ast}")
                if ast < prev_act_st - 0.05:
                    errors.append(f"THREE_ACT_MUSIC_ORDER: music_acts[{ai}] start_s={ast} < previous start_s={prev_act_st}")
                prev_act_st = ast

    prev_end = None
    prev_screens = set()
    total_dur = float(shots[-1]["end_s"])
    story_words = _load_story_words(sb_path.parent)
    cartoon_3d_shots = 0
    cartoon_gag_crowd_shots = 0

    if rehook_s is not None and total_dur > 0:
        pct = float(rehook_s) / total_dur
        min_rh, max_rh = (0.20, 0.75) if is_cartoon_world else (0.42, 0.62)
        if pct > max_rh:
            errors.append(
                f"REHOOK_TOO_LATE: meta.rehook_drop_s={rehook_s}s is at {pct * 100:.1f}% of {total_dur:.2f}s "
                f"(must be {int(min_rh*100)}-{int(max_rh*100)}%)"
            )
        elif pct < min_rh:
            warnings.append(
                f"REHOOK_TOO_EARLY: meta.rehook_drop_s={rehook_s}s is at {pct * 100:.1f}% of {total_dur:.2f}s "
                f"(target {int(min_rh*100)}-{int(max_rh*100)}%)"
            )

    if twist_s is not None and total_dur > 0 and is_cartoon_world:
        tpct = float(twist_s) / total_dur
        if tpct < 0.45 or tpct > 0.85:
            warnings.append(
                f"TWIST_DROP_TIMING: meta.twist_drop_s={twist_s}s is at {tpct * 100:.1f}% of {total_dur:.2f}s (target 45-85%)"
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
        elif dur > (3.5 if is_cartoon_world else 3.0):
            errors.append(f"SHOT_TOO_LONG: {sid} duration={dur:.2f}s (hard max {3.5 if is_cartoon_world else 3.0}s)")
        elif dur > (3.0 if is_cartoon_world else 2.6):
            warnings.append(f"SHOT_PACING_WARN: {sid} duration={dur:.2f}s (> {3.0 if is_cartoon_world else 2.6}s target)")

        if idx == 0 and s.get("kind") == "3d":
            cm = s.get("cam_move")
            if cm not in HOOK_DYNAMIC_CAM_MOVES:
                errors.append(
                    f"HOOK_STATIC_CAMERA: {sid} uses cam_move='{cm}'; S01 must use dynamic {HOOK_DYNAMIC_CAM_MOVES}"
                )
            # v6.0 Guardrail: HOOK_MUST_BE_CINEMATIC
            h_env = s.get("env")
            h_fx = s.get("env_fx")
            has_pct_billboard = any(
                sc.get("template") in ("breaking_ticker", "progress_upgrade", "counter_hero", "error_404_wall")
                for sc in (s.get("screens") or [])
            )
            is_cinema_hook = (
                h_env in _CINEMATIC_HOOK_ENVS
                or (h_env == "city_skyline" and h_fx == "blackout_wave")
                or (bool(s.get("actors")) and not has_pct_billboard)
            )
            if not is_cinema_hook:
                errors.append(
                    f"HOOK_MUST_BE_CINEMATIC: {sid} uses static room+billboard ({h_env}); "
                    "use space_orbit, macro_device, street_traffic, city_skyline+blackout_wave, comic_2d, or pure high-impact action"
                )

        if prev_end is not None:
            gap = st - prev_end
            if abs(gap) > 0.02:
                errors.append(f"TIMELINE_NON_CONTIGUOUS: before {sid} prev_end={prev_end:.3f}s != start={st:.3f}s")
        prev_end = en

        kind = s["kind"]
        if rehook_s is not None and (st - 0.05) <= float(rehook_s) < en and kind == "3d":
            allowed_rh_views = (
                ("closeup_reaction", "hero_med", "two_shot", "street_level", "wide_establishing")
                if is_cartoon_world
                else ("closeup_reaction", "hero_med", "two_shot")
            )
            if s.get("cam_view") not in allowed_rh_views:
                errors.append(
                    f"REHOOK_NOT_FRONTAL: {sid} covers rehook_drop_s={rehook_s}s using '{s.get('cam_view')}'; "
                    f"use {allowed_rh_views}"
                )

        if kind == "3d":
            env = s.get("env")
            if env not in ENV_CATALOG:
                errors.append(f"UNKNOWN_ENV: {sid}.{env}")
                continue
            env_fx = s.get("env_fx")
            if env_fx == "satellites_fail" and env != "space_orbit":
                errors.append(f"INVALID_ENV_FX: {sid} env_fx='satellites_fail' requires env='space_orbit'")
            if env_fx == "blackout_wave" and env != "city_skyline":
                errors.append(f"INVALID_ENV_FX: {sid} env_fx='blackout_wave' requires env='city_skyline'")

            env_counts[env] = env_counts.get(env, 0) + 1
            env_state_key = (env, s.get("faction_theme"), s.get("town_state")) if (is_cartoon_world and env == "town_diorama") else env
            consec_env = consec_env + 1 if env_state_key == prev_env_key else 1
            prev_env_key = env_state_key
            env_cam = (env_state_key, s.get("cam_view"))
            consec_env_cam = consec_env_cam + 1 if env_cam == prev_env_cam_key else 1
            prev_env_cam_key = env_cam
            if consec_env > 3:
                errors.append(f"ENV_STAGNATION: {sid} exceeds 3 consecutive shots in '{env}'")
            elif consec_env_cam > 2:
                errors.append(f"ENV_STAGNATION: {sid} repeats ({env}, {s.get('cam_view')}) > 2 consecutive shots")

            if is_cartoon_world:
                cartoon_3d_shots += 1
                if bool(s.get("gags")) or int(s.get("crowd_count") or 0) >= 3:
                    cartoon_gag_crowd_shots += 1

            # v6.0 Guardrail: BILLBOARD_MONOTONY
            is_billboard = bool(s.get("screens")) and bool(s.get("actors")) and env != "macro_device"
            if is_billboard:
                billboard_shots += 1
                consec_billboards += 1
                if consec_billboards > 2:
                    errors.append(
                        f"BILLBOARD_MONOTONY: {sid} exceeds 2 consecutive actor+floating-screen shots; "
                        "alternate with space_orbit, street_traffic, macro_device, or pure reaction shots"
                    )
            else:
                consec_billboards = 0

            env_cfg = ENV_CATALOG[env]
            if s.get("cam_view") not in env_cfg["cam_views"]:
                errors.append(f"UNKNOWN_CAM_VIEW: {sid}.{s.get('cam_view')} in {env}")
            if s.get("cam_move") not in CAM_MOVES:
                errors.append(f"UNKNOWN_CAM_MOVE: {sid}.{s.get('cam_move')}")
            if s.get("lighting_mood") not in LIGHTING_MOODS:
                errors.append(f"UNKNOWN_LIGHTING: {sid}.{s.get('lighting_mood')}")

            eff_style = str(s.get("render_style_override") or world_style)
            eff_poses = valid_poses | (set(CARTOON_POSES) if eff_style == "cartoon_diorama" else set())
            eff_exprs = valid_exprs | (set(CARTOON_EXPRESSIONS) if eff_style == "cartoon_diorama" else set())

            for a in s.get("actors") or []:
                aid = a["id"]
                if aid not in cast:
                    errors.append(f"UNKNOWN_CAST_ID: {sid} references '{aid}' not in cast")
                if a["slot"] not in env_cfg["slots"]:
                    errors.append(f"UNKNOWN_SLOT: {sid} actor '{aid}' uses slot '{a['slot']}' not in {env} {list(env_cfg['slots'].keys())}")
                if a["pose"] not in eff_poses:
                    errors.append(f"UNKNOWN_POSE: {sid}.{a['pose']}")
                if a["expr"] not in eff_exprs:
                    errors.append(f"UNKNOWN_EXPR: {sid}.{a['expr']}")

            for gi, g in enumerate(s.get("gags") or []):
                gt = g.get("type")
                if gt not in GAG_CATALOG:
                    errors.append(f"UNKNOWN_GAG: {sid}.{gt}")
                for ak in ("actor_id", "actor_a", "actor_b"):
                    if g.get(ak) and g[ak] not in cast:
                        errors.append(f"UNKNOWN_GAG_ACTOR: {sid}.gags[{gi}].{ak}='{g[ak]}' not in cast")
                if g.get("slot") and g["slot"] not in env_cfg["slots"]:
                    errors.append(f"UNKNOWN_GAG_SLOT: {sid}.gags[{gi}].slot='{g['slot']}' not in {env}")
                if gt == "carry_prop" and g.get("item") and g["item"] not in CARRY_ITEMS:
                    errors.append(f"UNKNOWN_CARRY_ITEM: {sid}.gags[{gi}].item='{g['item']}'")
                if gt == "street_sign_minimal":
                    sign_words = len(str(g.get("title", "")).split())
                    if is_cartoon_world and sign_words > 3:
                        errors.append(
                            f"SIGN_WORD_LIMIT: {sid}.gags[{gi}] street_sign_minimal title '{g.get('title')}' has {sign_words} words (max 3 in cartoon_diorama)"
                        )
                    elif sign_words > 4:
                        warnings.append(f"SIGN_TOO_WORDY: {sid}.gags[{gi}] title '{g.get('title')}' exceeds 4 words")

            if len(s.get("actors") or []) >= 2 and s.get("cam_view") == "hero_med":
                errors.append(
                    f"DIALOGUE_TIGHT_CROP: {sid} has {len(s['actors'])} actors using 'hero_med'; use 'two_shot', 'wide_establish', or 'over_shoulder'"
                )

            cur_screens = set()
            for sc in s.get("screens") or []:
                tpl = sc["template"]
                if is_cartoon_world and tpl in CARTOON_FORBIDDEN_DASHBOARD_SCREENS:
                    errors.append(
                        f"CARTOON_NO_DASHBOARD_SLOP: {sid} uses forbidden dashboard screen '{tpl}' in cartoon_diorama; "
                        "use the 12 physical gags or street_sign_minimal (max 3 words)"
                    )
                tpl_counts[tpl] = tpl_counts.get(tpl, 0) + 1
                sig = (tpl, str(sc["title"]).strip().upper(), sc.get("start_val"), sc.get("end_val"))
                cur_screens.add(sig)
                if tpl not in SCREEN_TEMPLATES:
                    errors.append(f"UNKNOWN_SCREEN_TPL: {sid}.{tpl}")
                if tpl == "price_sign" and sc.get("start_val") == sc.get("end_val"):
                    errors.append(f"PRICE_SIGN_NO_CHANGE: {sid} price_sign has start_val == end_val ({sc.get('start_val')})")
                scr_blob = f"{sc.get('title', '')} {sc.get('subtitle', '')}".upper()
                if any(dw in scr_blob for dw in _DMG_SCREEN_WORDS):
                    if sc.get("start_val") is not None and sc.get("end_val") is not None:
                        if float(sc["end_val"]) < float(sc["start_val"]):
                            errors.append(
                                f"SCREEN_DIRECTION_BUG: {sid} '{sc['title']}' implies damage/loss "
                                f"but animates downward ({sc['start_val']} -> {sc['end_val']}); animate upward (e.g. 0 -> 80) or rename to remaining count"
                            )
                # v6.0 Guardrail: BINARY_EVENT_PERCENT_BUG
                is_pct_tpl = tpl in ("progress_upgrade", "error_404_wall") or (
                    tpl in ("breaking_ticker", "counter_hero") and str(sc.get("suffix", "")).strip() == "%"
                )
                if is_pct_tpl and any(bw in scr_blob for bw in _BINARY_EVENT_WORDS):
                    errors.append(
                        f"BINARY_EVENT_PERCENT_BUG: {sid} uses percentage template '{tpl}' for binary event '{sc['title']}'; "
                        "use 'status_alert', 'phone_screen_ui', or 'system_grid_offline'"
                    )
                sl = sc.get("slot", "bg_screen")
                if sl not in env_cfg["slots"]:
                    errors.append(f"UNKNOWN_SCREEN_SLOT: {sid}.{sl} not in {env}")
            dups = cur_screens & prev_screens
            if dups:
                errors.append(f"DUPLICATE_CONSECUTIVE_SCREEN: {sid} repeats identical consecutive screen {sorted(dups)[0]}")
            prev_screens = cur_screens

            if s.get("screens") and s.get("cam_view") in ("hero_med", "screen_closeup") and env != "macro_device":
                for a in s.get("actors") or []:
                    off = a.get("offset") or [0.0, 0.0, 0.0]
                    if a.get("slot") == "center_hero" and abs(float(off[0])) < 0.2:
                        warnings.append(f"ACTOR_SCREEN_BLOCK: {sid} un-offset center_hero '{a['id']}' may block bg_screen")

            if s.get("screens"):
                bounds_l = [
                    estimate_screen_bounds(
                        env, str(s.get("cam_view")), sc.get("slot", "bg_screen"), sc["template"],
                        device_type=s.get("device_type"),
                    )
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

            # v6.0 Guardrail: WRONG_ENV_FOR_TOPIC (check narration + screen titles in shot)
            win_raw_words = _words_in_window(story_words, st, en, pad=0.15) if story_words else []
            topic_blob = " ".join(
                win_raw_words + [f"{sc.get('title', '')} {sc.get('subtitle', '')}" for sc in (s.get("screens") or [])]
            ).lower()
            if env == "factory_exterior" and any(k in topic_blob for k in ("flight", "flights", "plane", "planes", "runway", "bank", "banks", "atm", "stock")):
                errors.append(f"WRONG_ENV_FOR_TOPIC: {sid} uses 'factory_exterior' for aviation/banking topic")
            if env == "warehouse_giant" and any(k in topic_blob for k in ("stock", "stocks", "market", "markets", "exchange", "exchanges", "card", "coffee")):
                errors.append(f"WRONG_ENV_FOR_TOPIC: {sid} uses 'warehouse_giant' for financial markets/retail card topic")

            if story_words:
                win_toks = {re.sub(r"[^a-z]", "", w.lower()) for w in win_raw_words}
                neg_hits = sorted(win_toks & _NEG_MOOD_WORDS)
                if neg_hits:
                    for a in s.get("actors") or []:
                        if a.get("pose") == "arms_raised_celebrate" or a.get("expr") == "happy":
                            errors.append(
                                f"MOOD_MISMATCH: {sid} actor '{a['id']}' uses positive pose/expr ({a.get('pose')}/{a.get('expr')}) "
                                f"on negative narration ({', '.join(neg_hits)})"
                            )
                shock_hits = sorted(win_toks & _SHOCK_WORDS)
                is_final_question = (idx == len(shots) - 1) and any("?" in w for w in win_raw_words)
                if shock_hits or is_final_question:
                    for a in s.get("actors") or []:
                        if a.get("expr") == "deadpan":
                            errors.append(
                                f"MOOD_MISMATCH: {sid} actor '{a['id']}' uses sleepy 'deadpan' on shock/question narration; "
                                "use 'shocked', 'worried', 'confused', or 'intense'"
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
            consec_billboards = 0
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
            max_env_use = max(6, int(len(shots) * 0.65)) if (is_cartoon_world and env_k == "town_diorama") else 4
            if cnt > max_env_use:
                errors.append(f"ENV_OVERUSE: '{env_k}' used {cnt}x (max {max_env_use}x per Short)")

    if is_cartoon_world and cartoon_3d_shots > 0:
        gag_density = cartoon_gag_crowd_shots / float(cartoon_3d_shots)
        if gag_density < 0.65:
            errors.append(
                f"GAG_AND_CROWD_DENSITY: {cartoon_gag_crowd_shots}/{cartoon_3d_shots} ({gag_density * 100:.0f}%) "
                "3D shots have gags[] or crowd_count >= 3 (min 65% required in cartoon_diorama)"
            )

    # v6.0 Guardrail: BILLBOARD_MONOTONY total ratio <= 45%
    if len(shots) >= 6:
        bb_ratio = billboard_shots / float(len(shots))
        if bb_ratio > 0.45:
            errors.append(
                f"BILLBOARD_MONOTONY: {billboard_shots}/{len(shots)} ({bb_ratio * 100:.0f}%) shots are actor+floating-screen (max 45%)"
            )

    # v6.0 Guardrail: MAX_SCREEN_TEMPLATE_REUSE (max 2x per Short)
    for tpl_k, t_cnt in tpl_counts.items():
        if t_cnt > 2:
            errors.append(f"MAX_SCREEN_TEMPLATE_REUSE: template '{tpl_k}' used {t_cnt}x (max 2x per Short)")

    return {
        "status": "pass" if not errors else "fail",
        "slug": sb["meta"]["slug"],
        "shot_count": len(shots),
        "total_duration_s": round(float(shots[-1]["end_s"]), 3),
        "errors": errors,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Pre-Render Storyboard Gate v6.0")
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
