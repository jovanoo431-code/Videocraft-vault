#!/usr/bin/env python3
"""Pre-render blocking gate on clip.json, campaign/style configs, and post-caption.txt."""
import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List

import jsonschema

ENGINE_DIR = Path(__file__).resolve().parent
SCHEMAS_DIR = ENGINE_DIR / "schemas"
if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

from map_timeline import resolve_campaign_dir, resolve_clip  # noqa: E402


def validate_json_schema(instance: Dict[str, Any], schema_name: str, label: str, errors: List[str]) -> None:
    schema = json.loads((SCHEMAS_DIR / schema_name).read_text(encoding="utf-8"))
    try:
        jsonschema.validate(instance=instance, schema=schema)
    except jsonschema.ValidationError as exc:
        loc = ".".join(str(x) for x in exc.absolute_path) or "<root>"
        errors.append(f"SCHEMA_ERROR [{label}:{loc}]: {exc.message}")


def parse_post_caption_variants(txt: str) -> List[str]:
    blocks = re.split(r"^---\s*VARIANTE\s*\d+.*?---\s*$", txt, flags=re.IGNORECASE | re.MULTILINE)
    variants = [b.strip() for b in blocks if b.strip()]
    if not variants:
        variants = [ln.strip() for ln in txt.splitlines() if ln.strip() and not ln.strip().startswith("---")]
    return variants


def run_sanitize(
    clip_target: Path,
    campaign_dir_arg: str | None = None,
    variant: str | None = None,
    allow_short: bool = False,
) -> Dict[str, Any]:
    clip_json_path = clip_target / "clip.json" if clip_target.is_dir() else clip_target
    clip_dir = clip_json_path.parent
    errors: List[str] = []
    warnings: List[str] = []

    if not clip_json_path.exists():
        return {"status": "fail", "errors": [f"CLIP_NOT_FOUND: {clip_json_path}"], "warnings": []}

    clip_raw = json.loads(clip_json_path.read_text(encoding="utf-8-sig"))
    validate_json_schema(clip_raw, "clip.schema.json", "clip.json", errors)

    # Check suspicious style overrides in clip.json itself
    ov = clip_raw.get("style_overrides") or {}
    if isinstance(ov.get("colors"), dict) and len(ov["colors"].get("accents") or []) > 2:
        errors.append("TOO_MANY_ACCENTS: style_overrides.colors.accents has > 2 accent colors")
    if isinstance(ov.get("craft_guards"), dict):
        cg = ov["craft_guards"]
        if cg.get("max_accent_colors", 1) > 2:
            errors.append("GUARD_ACCENT: craft_guards.max_accent_colors must be <= 2")
        if cg.get("allow_glow_halo") is True:
            errors.append("GUARD_GLOW_HALO: allow_glow_halo must be false")
        if cg.get("allow_gradient_text") is True:
            errors.append("GUARD_GRADIENT_TEXT: allow_gradient_text must be false")
        if cg.get("allow_linear_easing") is True:
            errors.append("GUARD_LINEAR_EASING: allow_linear_easing must be false")

    try:
        camp_dir = resolve_campaign_dir(clip_raw, clip_json_path, campaign_dir_arg)
        campaign = json.loads((camp_dir / "campaign.json").read_text(encoding="utf-8-sig"))
        style = json.loads((camp_dir / "style.json").read_text(encoding="utf-8-sig"))
        cameras = json.loads((camp_dir / "cameras.json").read_text(encoding="utf-8-sig"))
        validate_json_schema(campaign, "campaign.schema.json", "campaign.json", errors)
        validate_json_schema(style, "style.schema.json", "style.json", errors)
    except Exception as exc:
        errors.append(f"CAMPAIGN_CONFIG_ERROR: {exc}")
        return {"status": "fail", "errors": errors, "warnings": warnings}

    resolved = resolve_clip(clip_json_path, campaign_dir_arg=str(camp_dir), variant=variant, apply_valley_snap=False)
    style = resolved["style"]
    campaign = resolved["campaign"]
    presets = cameras.get("presets", {})

    # 1. Craft guards on merged style
    cg = style.get("craft_guards", {})
    max_acc = int(cg.get("max_accent_colors", 1))
    if max_acc > 2:
        errors.append("GUARD_ACCENT: max_accent_colors must be <= 2")
    if len(style.get("colors", {}).get("accents") or []) > max_acc:
        errors.append(f"TOO_MANY_ACCENTS: accents exceed craft_guards.max_accent_colors={max_acc}")
    if cg.get("allow_glow_halo") is not False:
        errors.append("GUARD_GLOW_HALO: must be false")
    if cg.get("allow_gradient_text") is not False:
        errors.append("GUARD_GRADIENT_TEXT: must be false")
    if cg.get("allow_linear_easing") is not False:
        errors.append("GUARD_LINEAR_EASING: must be false")

    # 2. Safe zones
    sz = style.get("safe_zone", {})
    if sz.get("caption_max_y_px", 1480) > 1480 or sz.get("caption_y_px", 1220) > 1480:
        errors.append("UNSAFE_CAPTION_Y: caption Y must stay <= 1480px")
    if sz.get("symmetric_x_padding_px", 164) < 160:
        errors.append("UNSAFE_RIGHT_RAIL: symmetric_x_padding_px must be >= 160px to clear Right Rail >= 920px")

    # 3. Video segments: preset check, flash-cut check (>=0.8s), static hold check, first camera change
    pacing_cfg = style.get("pacing", {})
    warn_static = float(pacing_cfg.get("max_static_shot_sec", 4.8))
    hard_static = float(pacing_cfg.get("hard_max_static_shot_sec", max(warn_static, 6.5)))
    visual_breaks = (
        list(resolved.get("cards") or [])
        + list(resolved.get("interstitials") or [])
        + list(resolved.get("chevron_lists") or [])
    )

    def has_card_coverage(t0: float, t1: float) -> bool:
        for cd in visual_breaks:
            ov_len = min(t1, float(cd["end_s"])) - max(t0, float(cd["start_s"]))
            if ov_len >= 1.5:
                return True
        return False

    def evaluate_hold(cam_name: str, t0: float, t1: float) -> None:
        hold_d = t1 - t0
        if has_card_coverage(t0, t1):
            return
        if hold_d >= 10.0 or hold_d > hard_static + 0.05:
            errors.append(
                f"STATIC_HOLD: hold {t0:.2f}->{t1:.2f}s ({hold_d:.2f}s > {hard_static}s limit) on '{cam_name}' without punch-in/card"
            )
        elif hold_d > warn_static + 0.05:
            warnings.append(
                f"STATIC_HOLD_WARN: hold {t0:.2f}->{t1:.2f}s ({hold_d:.2f}s > {warn_static}s target) on '{cam_name}'"
            )

    vsegs = resolved["video_segments"]
    cur_hold_cam = None
    cur_hold_start = 0.0
    cur_hold_end = 0.0

    for vs in vsegs:
        cam = vs["camera"]
        if cam not in presets:
            errors.append(f"UNKNOWN_CAMERA: preset '{cam}' not found in cameras.json")
        elif presets[cam].get("mode") == "split_50_50":
            if not presets[cam].get("top_crop") or not presets[cam].get("bottom_crop"):
                errors.append(f"INVALID_SPLIT_CAMERA: preset '{cam}' requires top_crop and bottom_crop")
        if vs["src_out_frame"] <= vs["src_in_frame"]:
            errors.append(f"INVALID_SEGMENT_BOUNDS: segment '{vs['id']}' has non-positive length")
        if vs["duration_s"] < 0.80 - 1e-4 and not vs.get("allow_short_reaction"):
            errors.append(
                f"FLASH_CUT_SEGMENT: segment '{vs['id']}' duration {vs['duration_s']:.3f}s < 0.80s (set allow_short_reaction=true if intentional)"
            )

        if cam == cur_hold_cam:
            cur_hold_end = vs["tl_end_s"]
        else:
            if cur_hold_cam is not None:
                evaluate_hold(cur_hold_cam, cur_hold_start, cur_hold_end)
            cur_hold_cam = cam
            cur_hold_start = vs["tl_start_s"]
            cur_hold_end = vs["tl_end_s"]

    if cur_hold_cam is not None:
        evaluate_hold(cur_hold_cam, cur_hold_start, cur_hold_end)

    first_cam_max = pacing_cfg.get("first_camera_change_max_sec")
    if first_cam_max is not None and float(resolved.get("content_duration_s", resolved["duration_s"])) > 6.0 and vsegs:
        first_switch = next((vs["tl_start_s"] for vs in vsegs[1:] if vs["camera"] != vsegs[0]["camera"]), vsegs[0]["tl_end_s"])
        first_int = min([float(it["start_s"]) for it in (resolved.get("interstitials") or [])], default=first_switch)
        first_shift = min(first_switch, first_int)
        if first_shift > float(first_cam_max) + 0.05:
            errors.append(f"FIRST_CUT_TOO_LATE: first camera/visual switch at {first_shift:.2f}s (> {first_cam_max}s)")

    # 3b. Interstitial bounds, seam glitches & lower-third active-speech minimum
    for idx_it, it in enumerate(resolved.get("interstitials") or []):
        d_it = float(it["end_s"]) - float(it["start_s"])
        if it.get("type") == "color-block" and d_it > 2.40 + 1e-4:
            errors.append(f"INTERSTITIAL_TOO_LONG: color-block #{idx_it+1} ({it['start_s']}->{it['end_s']}s = {d_it:.2f}s > 2.40s)")
        elif it.get("type") == "editorial-pip":
            if d_it > 4.50 + 1e-4:
                errors.append(f"INTERSTITIAL_TOO_LONG: editorial-pip #{idx_it+1} ({d_it:.2f}s > 4.50s)")
            elif d_it > 3.80 + 1e-4:
                warnings.append(f"INTERSTITIAL_LONG: editorial-pip #{idx_it+1} ({d_it:.2f}s > 3.80s recommended)")

    for sg in resolved["stats"].get("interstitial_seam_glitches") or []:
        errors.append(
            f"INTERSTITIAL_SEAM_GLITCH: {sg['interstitial_type']} leaves {sg['gap_s']}s sliver before split_50_50 at {sg['split_start_s']}s"
        )

    for lt in resolved.get("lower_thirds") or []:
        lt_d = float(lt["end_s"]) - float(lt["start_s"])
        if lt_d < 2.00 - 1e-4:
            errors.append(f"LOWER_THIRD_SHORT_SPEAKER: '{lt.get('name')}' lasts {lt_d:.2f}s (< 2.00s active speech required)")

    # 4. Duration vs campaign range
    dur_s = resolved["duration_s"]
    d_min = float(campaign["duration_s"]["min"])
    d_max = float(campaign["duration_s"]["max"])
    if not allow_short and (dur_s < d_min or dur_s > d_max):
        errors.append(f"DURATION_OUT_OF_RANGE: {dur_s:.2f}s not in [{d_min}, {d_max}]s")

    # 5. Captions: zero overlaps, no gaps >0.50s, no frozen cues >2.20s, style consistency, <=2 lines, width
    for ov_item in resolved["stats"]["caption_overlaps"]:
        errors.append(f"CAPTION_OVERLAP: cues {ov_item['prev_id']} & {ov_item['next_id']} overlap by {ov_item['overlap_s']}s")
    for gp in resolved["stats"].get("caption_gaps") or []:
        errors.append(f"CAPTION_GAP: empty gap {gp['gap_s']}s (> 0.50s) between cues #{gp['prev_id']} and #{gp['next_id']}")

    for cap in resolved["captions"]:
        cdur = float(cap["end_s"]) - float(cap["start_s"])
        if cdur > 2.20 + 1e-4:
            errors.append(f"CAPTION_FROZEN: cue #{cap['id']} held {cdur:.2f}s (> 2.20s max)")
        if style.get("caption_mode") == "dim-highlight" and cap.get("mode") == "pill-box" and cap.get("placement") != "split-seam":
            errors.append(f"CAPTION_STYLE_DRIFT: cue #{cap['id']} uses pill-box outside split-seam placement")
        if len(cap["lines"]) > 2:
            errors.append(f"CAPTION_TOO_MANY_LINES: cue #{cap['id']} has {len(cap['lines'])} lines (max 2)")
        for ln in cap["lines"]:
            if len(ln) > 26:
                errors.append(f"CAPTION_LINE_TOO_WIDE: cue #{cap['id']} line '{ln}' ({len(ln)} chars > 26)")
            elif len(ln) > 22:
                warnings.append(f"CAPTION_LINE_LONG: cue #{cap['id']} line '{ln}' ({len(ln)} chars > 22 recommended)")

    # 6. Banner timing check & optional required hook banner
    banner = resolved.get("banner", {})
    if campaign.get("hook_banner_required"):
        max_b_end = float(campaign.get("hook_banner_max_end_s", 3.2))
        if not banner.get("enabled") or not banner.get("line1"):
            errors.append("HOOK_BANNER_REQUIRED: campaign requires an opening HookBanner at 0.00s")
        else:
            if float(banner.get("start_s", 0.0)) > 0.15:
                errors.append(f"HOOK_BANNER_REQUIRED: banner must start cleanly at 0.00s (got {banner.get('start_s')}s)")
            if float(banner.get("end_s", 2.8)) > max_b_end + 0.05:
                errors.append(f"HOOK_BANNER_TOO_LONG: banner ends at {banner.get('end_s')}s (> {max_b_end}s)")
    elif banner.get("enabled"):
        b_start = float(banner.get("start_s", 0.0))
        if b_start > float(campaign.get("hook_max_sec", 2.0)):
            errors.append(f"HOOK_TOO_LATE: banner enters at {b_start}s (> hook_max_sec={campaign.get('hook_max_sec')}s)")

    # 7. Brand requirement check (watermark & outro)
    req_brand = campaign.get("brand_requirement") or {}
    if req_brand.get("required"):
        res_brand = resolved.get("brand") or {}
        req_mode = str(req_brand.get("mode", "both"))
        actual_mode = str(res_brand.get("mode", "none"))
        need_wm = req_mode in ("watermark", "both")
        need_out = req_mode in ("outro", "both")
        if actual_mode == "none" or (need_wm and not res_brand.get("has_watermark")) or (need_out and not res_brand.get("has_outro")):
            errors.append(
                f"MISSING_BRAND_PRESENCE: campaign requires brand mode='{req_mode}' with valid logo/outro assets "
                f"(got mode='{actual_mode}', has_watermark={res_brand.get('has_watermark')}, has_outro={res_brand.get('has_outro')})"
            )

    # 8. post-caption.txt & required campaign tags / phrases / hashtags
    pc_path = clip_dir / "post-caption.txt"
    req_tags = [t.lower() for t in campaign.get("required_tags", [])]
    req_any = bool(campaign.get("require_any_tag", True))
    req_phrase = str(campaign.get("required_caption_phrase") or "").strip()
    min_hashtags = int(campaign.get("required_hashtags_min", 0) or 0)
    max_hashtags = int(campaign.get("required_hashtags_max", 0) or 0)
    req_variants = int(campaign.get("caption_variants", 3))
    if not pc_path.exists():
        errors.append(f"MISSING_POST_CAPTION: expected {pc_path}")
    else:
        variants = parse_post_caption_variants(pc_path.read_text(encoding="utf-8"))
        if len(variants) < req_variants:
            errors.append(f"POST_CAPTION_COUNT: found {len(variants)} variant(s), expected >= {req_variants}")
        for i, var_txt in enumerate(variants, start=1):
            low = var_txt.lower()
            if req_tags:
                ok_tag = any(t in low for t in req_tags) if req_any else all(t in low for t in req_tags)
                if not ok_tag:
                    errors.append(f"MISSING_CAMPAIGN_TAG: post-caption.txt variant #{i} missing required tag {req_tags}")
            if req_phrase and req_phrase.lower() not in low:
                errors.append(f"MISSING_REQUIRED_CAPTION_PHRASE: post-caption.txt variant #{i} missing required phrase '{req_phrase}'")
            if min_hashtags > 0 or max_hashtags > 0:
                htags = re.findall(r"#\w+", var_txt)
                if min_hashtags > 0 and len(htags) < min_hashtags:
                    errors.append(f"INSUFFICIENT_HASHTAGS: post-caption.txt variant #{i} has {len(htags)} hashtags (< {min_hashtags})")
                if max_hashtags > 0 and len(htags) > max_hashtags:
                    errors.append(f"TOO_MANY_HASHTAGS: post-caption.txt variant #{i} has {len(htags)} hashtags (> {max_hashtags})")

    return {
        "status": "pass" if not errors else "fail",
        "clip_id": resolved["clip_id"],
        "campaign_id": resolved["campaign_id"],
        "duration_s": dur_s,
        "error_count": len(errors),
        "warning_count": len(warnings),
        "errors": errors,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Pre-render guardrail gate on clip.json + post-caption.txt.")
    parser.add_argument("target", help="Clip directory or clip.json path")
    parser.add_argument("--campaign-dir", help="Explicit campaign directory override")
    parser.add_argument("--variant", help="Hook variant ID")
    parser.add_argument("--allow-short", action="store_true", help="Allow shorter clips for synthetic smoke tests")
    parser.add_argument("--json", action="store_true", help="Output JSON verdict")
    args = parser.parse_args()

    report = run_sanitize(Path(args.target), campaign_dir_arg=args.campaign_dir, variant=args.variant, allow_short=args.allow_short)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"Sanitize [{report.get('clip_id', args.target)}]: {report['status'].upper()} ({report.get('error_count', len(report['errors']))} error(s), {len(report.get('warnings', []))} warning(s))")
        for e in report["errors"]:
            print(f"  ERROR: {e}")
        for w in report.get("warnings", []):
            print(f"  WARN : {w}")
    return 0 if report["status"] == "pass" else 1


if __name__ == "__main__":
    sys.exit(main())
