#!/usr/bin/env python3
"""
Single Source of Truth Timeline Projector:
- Quantizes segment bounds to integer frames
- Auto-merges contiguous audio chunks (f_out == f_in) so a-roll -> punch has 0 audio splice
- Projects optional source_start_s -> timeline_s with 0ms drift
- Resolves hook variants (--variant) cleanly
"""
import argparse
import copy
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ENGINE_DIR = Path(__file__).resolve().parent
REPO_ROOT = ENGINE_DIR.parent
if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

from valley_snap import load_mono_16k, snap_array_to_valley  # noqa: E402


def resolve_campaign_dir(clip: Dict[str, Any], clip_path: Path, campaign_dir_arg: Optional[str]) -> Path:
    if campaign_dir_arg:
        return Path(campaign_dir_arg).resolve()
    cid = clip["campaign_id"]
    cand = REPO_ROOT / "campaigns" / cid
    if cand.exists():
        return cand.resolve()
    # Allow relative sibling campaign folder inside scratch/test setups
    local_cand = clip_path.parent.parent / cid
    if (local_cand / "campaign.json").exists():
        return local_cand.resolve()
    if (clip_path.parent / "campaign.json").exists():
        return clip_path.parent.resolve()
    raise FileNotFoundError(f"Campaign folder not found for campaign_id='{cid}' at {cand}")


def resolve_media_path(raw_ref: str, clip_dir: Path) -> Path:
    p = Path(raw_ref)
    if p.is_absolute():
        return p
    if (clip_dir / p).exists():
        return (clip_dir / p).resolve()
    return (REPO_ROOT / p).resolve()


def resolve_asset_path_by_id(asset_id: Optional[str]) -> Optional[Path]:
    if not asset_id:
        return None
    idx_path = REPO_ROOT / "03_CURATED_ASSETS" / "assets_index.json"
    if not idx_path.exists():
        return None
    idx_data = json.loads(idx_path.read_text(encoding="utf-8-sig"))
    for section in ("overlays", "music", "sfx", "luts"):
        for item in idx_data.get(section) or []:
            if item.get("id") == asset_id and item.get("path"):
                return (REPO_ROOT / item["path"]).resolve()
    return None


def _map_timed_entries(entries: List[Dict[str, Any]], map_src_time: Any, max_dur_s: float) -> List[Dict[str, Any]]:
    mapped: List[Dict[str, Any]] = []
    for raw in entries:
        item = copy.deepcopy(raw)
        if "source_start_s" in item and "source_end_s" in item:
            st = map_src_time(float(item["source_start_s"]))
            en = map_src_time(float(item["source_end_s"]))
            if st is None or en is None or en <= st:
                continue
        else:
            st = round(max(0.0, float(item.get("start_s", 0.0))), 3)
            en = round(min(max_dur_s, float(item.get("end_s", 0.0))), 3)
        en = min(max_dur_s, en)
        if en <= st:
            continue
        item["start_s"] = st
        item["end_s"] = en
        if isinstance(item.get("source_line_triggers_s"), list):
            item["line_triggers_s"] = [
                round(min(en, max(st, map_src_time(float(t)) if map_src_time(float(t)) is not None else st)), 3)
                for t in item["source_line_triggers_s"]
            ]
        elif isinstance(item.get("line_triggers_s"), list):
            item["line_triggers_s"] = [round(min(en, max(st, float(t))), 3) for t in item["line_triggers_s"]]
        if isinstance(item.get("word_timings"), list):
            wt_mapped = []
            for wt in item["word_timings"]:
                w_entry = copy.deepcopy(wt)
                if "source_start_s" in w_entry:
                    wst = map_src_time(float(w_entry["source_start_s"]))
                    wen = map_src_time(float(w_entry.get("source_end_s", w_entry["source_start_s"])))
                    if wst is None:
                        continue
                    w_entry["start_s"] = min(en, max(st, wst))
                    if wen is not None:
                        w_entry["end_s"] = min(en, max(w_entry["start_s"], wen))
                else:
                    w_entry["start_s"] = round(min(en, max(st, float(w_entry["start_s"]))), 3)
                    if "end_s" in w_entry and w_entry["end_s"] is not None:
                        w_entry["end_s"] = round(min(en, max(w_entry["start_s"], float(w_entry["end_s"]))), 3)
                wt_mapped.append(w_entry)
            item["word_timings"] = wt_mapped
        if isinstance(item.get("items"), list):
            for sub in item["items"]:
                if "source_trigger_s" in sub:
                    tr = map_src_time(float(sub["source_trigger_s"]))
                    if tr is not None:
                        sub["trigger_s"] = min(en, max(st, tr))
                elif "trigger_s" in sub:
                    sub["trigger_s"] = round(min(en, max(st, float(sub["trigger_s"]))), 3)
        mapped.append(item)
    return mapped


def _resolve_brand_spec(clip: Dict[str, Any], campaign: Dict[str, Any], clip_dir: Path, content_dur_s: float, fps: int) -> Dict[str, Any]:
    req_cfg = campaign.get("brand_requirement") or {}
    clip_cfg = clip.get("brand") or {}
    merged = {**req_cfg, **clip_cfg}

    mode = str(merged.get("mode", "none"))
    enabled = mode != "none" and bool(merged or req_cfg.get("required"))

    logo_path: Optional[Path] = None
    if merged.get("logo_src"):
        logo_path = resolve_media_path(str(merged["logo_src"]), clip_dir)
    elif merged.get("logo_asset_id"):
        logo_path = resolve_asset_path_by_id(str(merged["logo_asset_id"]))

    outro_path: Optional[Path] = None
    if merged.get("outro_src"):
        outro_path = resolve_media_path(str(merged["outro_src"]), clip_dir)
    elif merged.get("outro_asset_id"):
        outro_path = resolve_asset_path_by_id(str(merged["outro_asset_id"]))

    cid = clip["campaign_id"]
    logo_public = f"brand/{cid}/{logo_path.name}" if (logo_path and logo_path.exists()) else None
    outro_public = f"brand/{cid}/{outro_path.name}" if (outro_path and outro_path.exists()) else None

    has_outro = mode in ("outro", "both") and outro_path is not None and outro_path.exists()
    outro_dur_s = float(merged.get("outro_duration_s", 2.0)) if has_outro else 0.0
    outro_frames = max(1, int(round(outro_dur_s * fps))) if has_outro else 0
    outro_dur_s = round(outro_frames / fps, 4) if has_outro else 0.0

    return {
        "enabled": enabled,
        "mode": mode,
        "has_watermark": mode in ("watermark", "both") and logo_path is not None and logo_path.exists(),
        "has_outro": has_outro,
        "logo_asset_id": merged.get("logo_asset_id"),
        "outro_asset_id": merged.get("outro_asset_id"),
        "logo_path": str(logo_path) if logo_path else None,
        "outro_path": str(outro_path) if outro_path else None,
        "logo_public_path": logo_public,
        "outro_public_path": outro_public,
        "outro_duration_s": outro_dur_s,
        "outro_frames": outro_frames,
        "outro_start_s": content_dur_s,
        "outro_bg_color": str(merged.get("outro_bg_color", "#002838")),
        "watermark_position": str(merged.get("watermark_position", "top-left")),
        "watermark_opacity": float(merged.get("watermark_opacity", 0.9)),
        "watermark_max_width_px": int(merged.get("watermark_max_width_px", 175)),
        "safe_top_y_px": float(merged.get("safe_top_y_px", 185)),
    }


def resolve_clip(
    clip_path: Path,
    campaign_dir_arg: Optional[str] = None,
    variant: Optional[str] = None,
    apply_valley_snap: bool = False,
) -> Dict[str, Any]:
    clip = json.loads(clip_path.read_text(encoding="utf-8-sig"))
    camp_dir = resolve_campaign_dir(clip, clip_path, campaign_dir_arg)

    campaign = json.loads((camp_dir / "campaign.json").read_text(encoding="utf-8-sig"))
    style = json.loads((camp_dir / "style.json").read_text(encoding="utf-8-sig"))
    cameras = json.loads((camp_dir / "cameras.json").read_text(encoding="utf-8-sig"))

    if isinstance(clip.get("style_overrides"), dict):
        for k, v in clip["style_overrides"].items():
            if isinstance(v, dict) and isinstance(style.get(k), dict):
                style[k] = {**style[k], **v}
            else:
                style[k] = v

    fps = int(round(float(clip.get("fps") or campaign["format"]["fps"])))
    width = int(campaign["format"]["width"])
    height = int(campaign["format"]["height"])

    source_video = resolve_media_path(clip["source_video"], clip_path.parent)
    y_wav: Optional[Any] = None
    sr = 16000

    segs_in = copy.deepcopy(clip["segments"])
    if apply_valley_snap and any(s.get("snap_valley") for s in segs_in) and source_video.exists():
        y_wav, sr = load_mono_16k(source_video)

    presets = cameras.get("presets", {})
    video_segments: List[Dict[str, Any]] = []
    audio_chunks: List[Dict[str, Any]] = []

    tl_frame = 0
    for idx, seg in enumerate(segs_in):
        s_in = float(seg["start_s"])
        s_out = float(seg["end_s"])
        if y_wav is not None and seg.get("snap_valley"):
            # Only snap non-adjacent cut boundaries so contiguous punches stay lock-stepped
            prev_same = idx > 0 and abs(float(segs_in[idx - 1]["end_s"]) - s_in) < 0.02
            next_same = idx + 1 < len(segs_in) and abs(float(segs_in[idx + 1]["start_s"]) - s_out) < 0.02
            if not prev_same:
                s_in, _ = snap_array_to_valley(y_wav, sr, s_in, window_s=0.25)
            if not next_same:
                s_out, _ = snap_array_to_valley(y_wav, sr, s_out, window_s=0.25)

        f_in = int(round(s_in * fps))
        f_out = int(round(s_out * fps))
        # Enforce contiguous frame lock if source segments match within 1ms
        if video_segments and abs((segs_in[idx - 1]["end_s"]) - float(seg["start_s"])) < 0.002:
            f_in = video_segments[-1]["src_out_frame"]

        dur_f = max(1, f_out - f_in)
        tl_start_f = tl_frame
        tl_end_f = tl_frame + dur_f
        cam_name = seg["camera"]
        cam_info = presets.get(cam_name, {})
        cam_mode = cam_info.get("mode", "split_50_50" if ("top_crop" in cam_info and "bottom_crop" in cam_info) else "single")
        seg_dur_s = round(dur_f / fps, 6)
        top_in_s = float(seg["top_start_s"]) if seg.get("top_start_s") is not None else round(f_in / fps, 6)
        bot_in_s = float(seg["bottom_start_s"]) if seg.get("bottom_start_s") is not None else round(f_in / fps, 6)

        vseg = {
            "id": seg["id"],
            "camera": cam_name,
            "mode": cam_mode,
            "speaker": cam_info.get("speaker", clip.get("speaker_default", "guest")),
            "crop": cam_info.get("crop", ""),
            "top_crop": cam_info.get("top_crop", ""),
            "bottom_crop": cam_info.get("bottom_crop", ""),
            "top_in_s": round(top_in_s, 6),
            "top_out_s": round(top_in_s + seg_dur_s, 6),
            "bottom_in_s": round(bot_in_s, 6),
            "bottom_out_s": round(bot_in_s + seg_dur_s, 6),
            "scale": cam_info.get("scale", 1.0),
            "src_in_frame": f_in,
            "src_out_frame": f_out,
            "src_in_s": round(f_in / fps, 6),
            "src_out_s": round(f_out / fps, 6),
            "tl_start_frame": tl_start_f,
            "tl_end_frame": tl_end_f,
            "tl_start_s": round(tl_start_f / fps, 4),
            "tl_end_s": round(tl_end_f / fps, 4),
            "duration_frames": dur_f,
            "duration_s": round(dur_f / fps, 4),
            "allow_short_reaction": bool(seg.get("allow_short_reaction", False)),
        }
        video_segments.append(vseg)

        # AUTO-MERGE CONTIGUOUS AUDIO CHUNKS (f_out == f_in)
        if audio_chunks and audio_chunks[-1]["src_out_frame"] == f_in:
            audio_chunks[-1]["src_out_frame"] = f_out
            audio_chunks[-1]["src_out_s"] = round(f_out / fps, 6)
            audio_chunks[-1]["tl_end_frame"] = tl_end_f
            audio_chunks[-1]["tl_end_s"] = round(tl_end_f / fps, 4)
            audio_chunks[-1]["merged_segments"].append(seg["id"])
        else:
            audio_chunks.append(
                {
                    "id": f"chunk_{len(audio_chunks) + 1}",
                    "src_in_frame": f_in,
                    "src_out_frame": f_out,
                    "src_in_s": round(f_in / fps, 6),
                    "src_out_s": round(f_out / fps, 6),
                    "tl_start_frame": tl_start_f,
                    "tl_end_frame": tl_end_f,
                    "tl_start_s": round(tl_start_f / fps, 4),
                    "tl_end_s": round(tl_end_f / fps, 4),
                    "merged_segments": [seg["id"]],
                }
            )
        tl_frame = tl_end_f

    content_frames = tl_frame
    content_dur_s = round(content_frames / fps, 4)

    brand = _resolve_brand_spec(clip, campaign, clip_path.parent, content_dur_s, fps)
    total_frames = content_frames + int(brand["outro_frames"])
    total_dur_s = round(total_frames / fps, 4)

    def map_src_time(src_t: float) -> Optional[float]:
        for vs in video_segments:
            if vs["src_in_s"] - 0.002 <= src_t <= vs["src_out_s"] + 0.002:
                clamped = min(vs["src_out_s"], max(vs["src_in_s"], src_t))
                return round(vs["tl_start_s"] + (clamped - vs["src_in_s"]), 3)
        return None

    banner = copy.deepcopy(clip.get("banner") or {"enabled": False})
    captions_raw = copy.deepcopy(clip.get("captions") or [])
    cards = _map_timed_entries(clip.get("cards") or [], map_src_time, content_dur_s)
    lower_thirds = _map_timed_entries(clip.get("lower_thirds") or [], map_src_time, content_dur_s)
    interstitials = _map_timed_entries(clip.get("interstitials") or [], map_src_time, content_dur_s)
    chevron_lists = _map_timed_entries(clip.get("chevron_lists") or [], map_src_time, content_dur_s)

    # Apply variant override if specified
    if variant:
        hv_map = clip.get("hook_variants") or {}
        if variant not in hv_map:
            raise KeyError(f"Hook variant '{variant}' not found in clip.json (available: {list(hv_map.keys())})")
        hv = hv_map[variant]
        if "banner" in hv:
            banner = {**banner, **hv["banner"]}
        if "captions_override" in hv:
            by_id = {int(c["id"]): c for c in captions_raw}
            for ov in hv["captions_override"]:
                cid = int(ov["id"])
                if cid in by_id:
                    by_id[cid].update(ov)
            captions_raw = list(by_id.values())

    speaker_colors = style.get("colors", {}).get("speakers", {})
    default_color = speaker_colors.get("guest", "#FFFFFF")

    resolved_captions: List[Dict[str, Any]] = []
    for c in sorted(captions_raw, key=lambda x: (float(x.get("start_s", x.get("source_start_s", 0))), int(x["id"]))):
        if "source_start_s" in c and "source_end_s" in c:
            st = map_src_time(float(c["source_start_s"]))
            en = map_src_time(float(c["source_end_s"]))
            if st is None or en is None or en <= st:
                continue
        else:
            st = round(float(c["start_s"]), 3)
            en = round(float(c["end_s"]), 3)
        en = min(content_dur_s, en)
        if en <= st:
            continue

        words_mapped = []
        for w in c.get("words") or []:
            if "source_start_s" in w and "source_end_s" in w:
                wst = map_src_time(float(w["source_start_s"]))
                wen = map_src_time(float(w["source_end_s"]))
                if wst is None or wen is None:
                    continue
            else:
                wst = round(float(w["start_s"]), 3)
                wen = round(float(w["end_s"]), 3)
            words_mapped.append({**w, "start_s": wst, "end_s": min(en, wen)})

        spk = c["speaker"]
        resolved_captions.append(
            {
                "id": int(c["id"]),
                "start_s": st,
                "end_s": en,
                "speaker": spk,
                "color": c.get("color") or speaker_colors.get(spk, default_color),
                "mode": c.get("mode") or style.get("caption_mode", "clean-block"),
                "placement": c.get("placement") or "default",
                "lines": list(c["lines"]),
                "emphasis_word": c.get("emphasis_word"),
                "emphasis_accent": bool(c.get("emphasis_accent", False)),
                "emphasis_secondary": bool(c.get("emphasis_secondary", False)),
                "emoji": c.get("emoji"),
                "words": words_mapped,
            }
        )

    # Auto-snap 1-2 frame interstitial residuals before split_50_50, and flag larger slivers
    interstitial_seam_glitches = []
    split_segs = [vs for vs in video_segments if vs.get("mode") == "split_50_50"]
    for it in interstitials:
        for vs in split_segs:
            gap = round(float(vs["tl_start_s"]) - float(it["end_s"]), 4)
            if 0.0 < gap <= 0.08:
                it["end_s"] = round(float(vs["tl_start_s"]), 3)
            elif 0.08 < gap < 0.60:
                interstitial_seam_glitches.append({
                    "interstitial_type": it.get("type"),
                    "end_s": it["end_s"],
                    "split_start_s": vs["tl_start_s"],
                    "gap_s": gap,
                })

    # Check caption overlaps & gaps > 0.50s (excluding active color-block interstitials)
    overlaps = []
    caption_gaps = []
    color_blocks = [it for it in interstitials if it.get("type") == "color-block"]
    for a, b in zip(resolved_captions, resolved_captions[1:]):
        if a["end_s"] > b["start_s"] + 1e-4:
            overlaps.append({"prev_id": a["id"], "next_id": b["id"], "overlap_s": round(a["end_s"] - b["start_s"], 4)})
        else:
            gap_s = round(b["start_s"] - a["end_s"], 4)
            if gap_s > 0.50 + 1e-4:
                covered = any(
                    min(b["start_s"], float(cb["end_s"])) - max(a["end_s"], float(cb["start_s"])) >= gap_s - 0.15
                    for cb in color_blocks
                )
                if not covered:
                    caption_gaps.append({
                        "prev_id": a["id"],
                        "next_id": b["id"],
                        "start_s": a["end_s"],
                        "end_s": b["start_s"],
                        "gap_s": gap_s,
                    })

    return {
        "schema_version": "4.0.0",
        "clip_id": clip["clip_id"],
        "campaign_id": clip["campaign_id"],
        "variant": variant,
        "campaign_dir": str(camp_dir),
        "source_video": str(source_video),
        "width": width,
        "height": height,
        "fps": fps,
        "content_frames": content_frames,
        "content_duration_s": content_dur_s,
        "duration_frames": total_frames,
        "duration_s": total_dur_s,
        "campaign": campaign,
        "style": style,
        "cameras": cameras,
        "video_segments": video_segments,
        "audio_chunks": audio_chunks,
        "banner": banner,
        "captions": resolved_captions,
        "cards": cards,
        "lower_thirds": lower_thirds,
        "interstitials": interstitials,
        "chevron_lists": chevron_lists,
        "brand": brand,
        "sfx": clip.get("sfx") or [],
        "music": clip.get("music") or style.get("audio_defaults", {}),
        "stats": {
            "segment_count": len(video_segments),
            "audio_chunk_count": len(audio_chunks),
            "caption_count": len(resolved_captions),
            "caption_overlaps": overlaps,
            "caption_gaps": caption_gaps,
            "interstitial_seam_glitches": interstitial_seam_glitches,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Project source segments & captions into frame-exact timeline.")
    parser.add_argument("--clip", required=True, help="Path to clip.json or clip directory")
    parser.add_argument("--campaign-dir", help="Override campaigns/<id> directory")
    parser.add_argument("--variant", help="Hook variant ID")
    parser.add_argument("--snap-valley", action="store_true", help="Apply +-250ms RMS valley snap")
    parser.add_argument("--dry-run", action="store_true", help="Print timeline summary JSON to stdout")
    parser.add_argument("--out", help="Write resolved JSON file")
    args = parser.parse_args()

    p = Path(args.clip)
    clip_json = p / "clip.json" if p.is_dir() else p
    if not clip_json.exists():
        print(f"Error: clip.json not found: {clip_json}", file=sys.stderr)
        return 2

    resolved = resolve_clip(clip_json, campaign_dir_arg=args.campaign_dir, variant=args.variant, apply_valley_snap=args.snap_valley)

    if args.out:
        out_p = Path(args.out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(resolved, indent=2), encoding="utf-8")

    if args.dry_run or not args.out:
        summary = {
            "clip_id": resolved["clip_id"],
            "campaign_id": resolved["campaign_id"],
            "duration_s": resolved["duration_s"],
            "duration_frames": resolved["duration_frames"],
            "video_segments": len(resolved["video_segments"]),
            "audio_chunks": [
                {"id": c["id"], "src": [c["src_in_s"], c["src_out_s"]], "tl": [c["tl_start_s"], c["tl_end_s"]], "merged": c["merged_segments"]}
                for c in resolved["audio_chunks"]
            ],
            "captions": resolved["stats"]["caption_count"],
            "caption_overlaps": resolved["stats"]["caption_overlaps"],
        }
        print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
