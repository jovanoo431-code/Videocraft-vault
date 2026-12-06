#!/usr/bin/env python3
"""
One-command campaign onboarding:
1) Analyzes reference clip (FPS, res, cuts/ASL, LUFS/LRA) + renders 1 temp inspection strip in tmp/
2) Analyzes long podcast/source (OpenCV Haar face detection + fallback geometric layout) + renders 1 temp grid with EYE_LINE=0.38 guides
3) Generates plug-and-play campaigns/<id>/{campaign.json, style.json, cameras.json}
4) Auto-removes temp preview strips unless --keep-preview is passed
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

import cv2  # type: ignore
from PIL import Image, ImageDraw  # type: ignore

ENGINE_DIR = Path(__file__).resolve().parent
REPO_ROOT = ENGINE_DIR.parent


def probe_stream(video_path: Path) -> Dict[str, Any]:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(video_path)],
        capture_output=True,
        text=True,
        check=True,
    )
    meta = json.loads(res.stdout)
    v = next((s for s in meta["streams"] if s["codec_type"] == "video"), {})
    r_str = v.get("r_frame_rate", "30/1")
    n, d = r_str.split("/") if "/" in r_str else (r_str, "1")
    fps = round(float(n) / float(d), 2) if float(d) else 30.0
    dur = float(v.get("duration") or meta.get("format", {}).get("duration") or 0.0)
    return {
        "width": int(v.get("width", 1280)),
        "height": int(v.get("height", 720)),
        "fps": int(round(fps)),
        "duration_s": round(dur, 2),
        "color_space": v.get("color_space") or "bt709",
    }


def analyze_reference_metrics(ref_path: Path) -> Dict[str, Any]:
    info = probe_stream(ref_path)
    sc = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(ref_path), "-vf", "select=gt(scene\\,0.28),showinfo", "-f", "null", "-"],
        capture_output=True,
        text=True,
        check=False,
    )
    cuts = [float(m.group(1)) for m in re.finditer(r"pts_time:\s*([0-9.]+)", sc.stderr or "")]
    asl = round(info["duration_s"] / max(1, len(cuts) + 1), 2)

    eb = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(ref_path), "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True,
        text=True,
        check=False,
    )
    tail = (eb.stderr or "")[-1200:]
    lufs_m = re.search(r"I:\s*(-?[0-9.]+)\s*LUFS", tail)
    lra_m = re.search(r"LRA:\s*(-?[0-9.]+)\s*LU", tail)
    return {
        **info,
        "cuts_detected": len(cuts),
        "asl_sec": asl,
        "lufs": float(lufs_m.group(1)) if lufs_m else -14.0,
        "lra": float(lra_m.group(1)) if lra_m else 6.5,
    }


def build_ref_strip(ref_path: Path, dur_s: float, dst_jpg: Path) -> None:
    stamps = [0.2, 0.9, min(dur_s * 0.25, 4.0), dur_s * 0.50, dur_s * 0.78, max(0.2, dur_s - 0.5)]
    thumbs = []
    for i, t in enumerate(stamps):
        tmp_f = dst_jpg.with_name(f"_tmp_ref_{i}.jpg")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(ref_path), "-frames:v", "1", "-q:v", "3", str(tmp_f)], check=True)
        with Image.open(tmp_f) as im:
            im = im.convert("RGB")
            r = 280.0 / im.width
            imr = im.resize((280, max(1, int(im.height * r))))
            d = ImageDraw.Draw(imr)
            d.rectangle([4, 4, 82, 24], fill=(10, 12, 16))
            d.text((8, 7), f"{t:.1f}s", fill=(255, 255, 255))
            thumbs.append(imr)
        tmp_f.unlink(missing_ok=True)
    w, h = thumbs[0].size
    strip = Image.new("RGB", (w * len(thumbs), h), (12, 14, 18))
    for i, th in enumerate(thumbs):
        strip.paste(th, (i * w, 0))
    dst_jpg.parent.mkdir(parents=True, exist_ok=True)
    strip.save(dst_jpg, quality=88)


def detect_cameras(source_path: Path, src_info: Dict[str, Any], grid_out: Path) -> Dict[str, Any]:
    w, h = src_info["width"], src_info["height"]
    dur = src_info["duration_s"]
    cascade_root = getattr(getattr(cv2, "data", None), "haarcascades", None)
    cascade_cls = getattr(cv2, "CascadeClassifier", None)
    face_cas = cascade_cls(str(Path(cascade_root) / "haarcascade_frontalface_default.xml")) if (cascade_root and cascade_cls) else None

    sample_ts = [round(max(1.0, dur * frac), 2) for frac in (0.05, 0.25, 0.50, 0.75)]
    left_xs: List[float] = []
    right_xs: List[float] = []
    eye_ys: List[float] = []
    thumbs = []

    for i, t in enumerate(sample_ts):
        tmp_f = grid_out.with_name(f"_tmp_cam_{i}.jpg")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(source_path), "-frames:v", "1", "-q:v", "2", str(tmp_f)], check=True)
        img = cv2.imread(str(tmp_f))
        if img is not None and face_cas is not None:
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            faces = face_cas.detectMultiScale(gray, scaleFactor=1.15, minNeighbors=5, minSize=(40, 40))
            for (fx, fy, fw, fh) in faces:
                cx = fx + fw / 2.0
                cy_eye = fy + fh * 0.38
                eye_ys.append(cy_eye)
                if cx < w * 0.5:
                    left_xs.append(cx)
                else:
                    right_xs.append(cx)
        with Image.open(tmp_f) as im:
            im = im.convert("RGB")
            draw = ImageDraw.Draw(im)
            ey_px = int(round(h * 0.38))
            draw.line([(0, ey_px), (w, ey_px)], fill=(56, 189, 248), width=2)
            draw.rectangle([8, 8, 120, 32], fill=(10, 12, 16))
            draw.text((14, 13), f"{t:.0f}s", fill=(255, 255, 255))
            thumbs.append(im.resize((640, max(1, int(640 * h / w)))))
        tmp_f.unlink(missing_ok=True)

    tw, th = thumbs[0].size
    grid = Image.new("RGB", (tw * 2, th * 2), (10, 12, 16))
    for i, item in enumerate(thumbs):
        grid.paste(item, ((i % 2) * tw, (i // 2) * th))
    grid_out.parent.mkdir(parents=True, exist_ok=True)
    grid.save(grid_out, quality=88)

    crop_h = int(round(h * 0.9333))
    crop_h -= crop_h % 2
    crop_w = int(round(crop_h * 9.0 / 16.0))
    crop_w -= crop_w % 2

    punch_h = int(round(crop_h / 1.125))
    punch_h -= punch_h % 2
    punch_w = int(round(punch_h * 9.0 / 16.0))
    punch_w -= punch_w % 2

    split_h = int(round(h))
    split_h -= split_h % 2
    split_w = int(round(split_h * 9.0 / 8.0))
    split_w = min(w - (w % 2), split_w - (split_w % 2))

    def clamp_x(cx: float, cw: int) -> int:
        return max(0, min(w - cw, int(round(cx - cw / 2.0))))

    guest_cx = (sum(left_xs) / len(left_xs)) if left_xs else (w * 0.28)
    host_cx = (sum(right_xs) / len(right_xs)) if right_xs else (w * 0.75)
    is_two_shot = bool(left_xs and right_xs) or w >= 1200

    if is_two_shot:
        gx = clamp_x(guest_cx, crop_w)
        gpx = clamp_x(guest_cx, punch_w)
        hx = clamp_x(host_cx, crop_w)
        stx = clamp_x(guest_cx, split_w)
        sbx = clamp_x(host_cx, split_w)
        return {
            "schema_version": "4.0.0",
            "source_resolution": {"width": w, "height": h},
            "layout_type": "2-shot-fixed",
            "eye_line_target": 0.37,
            "presets": {
                "host": {"speaker": "host", "scale": 1.0, "crop": f"crop={crop_w}:{crop_h}:{hx}:0,scale=1080:1920:flags=lanczos,setsar=1", "eye_line": 0.37},
                "guest_aroll": {"speaker": "guest", "scale": 1.0, "crop": f"crop={crop_w}:{crop_h}:{gx}:0,scale=1080:1920:flags=lanczos,setsar=1", "eye_line": 0.37},
                "guest_punch": {"speaker": "guest", "scale": 1.125, "crop": f"crop={punch_w}:{punch_h}:{gpx}:20,scale=1080:1920:flags=lanczos,setsar=1", "eye_line": 0.37},
                "split_50_50": {
                    "mode": "split_50_50",
                    "speaker": "both",
                    "scale": 1.0,
                    "top_crop": f"crop={split_w}:{split_h}:{stx}:0,scale=1080:960:flags=lanczos,setsar=1",
                    "bottom_crop": f"crop={split_w}:{split_h}:{sbx}:0,scale=1080:960:flags=lanczos,setsar=1",
                    "eye_line": 0.37,
                },
            },
        }
    cx = (sum(left_xs + right_xs) / len(left_xs + right_xs)) if (left_xs or right_xs) else (w * 0.5)
    ax = clamp_x(cx, crop_w)
    px = clamp_x(cx, punch_w)
    sx = clamp_x(cx, split_w)
    return {
        "schema_version": "4.0.0",
        "source_resolution": {"width": w, "height": h},
        "layout_type": "1-shot-fixed",
        "eye_line_target": 0.37,
        "presets": {
            "host": {"speaker": "host", "scale": 1.0, "crop": f"crop={crop_w}:{crop_h}:{ax}:0,scale=1080:1920:flags=lanczos,setsar=1", "eye_line": 0.37},
            "guest_aroll": {"speaker": "guest", "scale": 1.0, "crop": f"crop={crop_w}:{crop_h}:{ax}:0,scale=1080:1920:flags=lanczos,setsar=1", "eye_line": 0.37},
            "guest_punch": {"speaker": "guest", "scale": 1.125, "crop": f"crop={punch_w}:{punch_h}:{px}:20,scale=1080:1920:flags=lanczos,setsar=1", "eye_line": 0.37},
            "split_50_50": {
                "mode": "split_50_50",
                "speaker": "both",
                "scale": 1.0,
                "top_crop": f"crop={split_w}:{split_h}:{sx}:0,scale=1080:960:flags=lanczos,setsar=1",
                "bottom_crop": f"crop={split_w}:{split_h}:{sx}:0,scale=1080:960:flags=lanczos,setsar=1",
                "eye_line": 0.37,
            },
        },
    }


def prepare_brand_assets(assets_dir: Path, campaign_id: str) -> Dict[str, Any]:
    """Convert static .webp assets to lossless .png and register in assets_index.json."""
    converted: List[str] = []
    registered: Dict[str, str] = {}
    if not assets_dir.exists():
        return {"converted": converted, "registered": registered}

    for wp in sorted(assets_dir.glob("*.webp")):
        with Image.open(wp) as im:
            n_frames = getattr(im, "n_frames", 1)
            if n_frames == 1:
                out_png = wp.with_suffix(".png")
                im.save(out_png, "PNG")
                converted.append(str(out_png.relative_to(REPO_ROOT)).replace("\\", "/"))

    index_path = REPO_ROOT / "03_CURATED_ASSETS" / "assets_index.json"
    if index_path.exists():
        idx_data = json.loads(index_path.read_text(encoding="utf-8-sig"))
        overlays = idx_data.setdefault("overlays", [])
        existing_ids = {item.get("id") for item in overlays}
        for png in sorted(assets_dir.glob("*.png")):
            stem = png.stem.lower()
            asset_id = f"ovl_{campaign_id}_{stem}"
            rel = str(png.relative_to(REPO_ROOT)).replace("\\", "/")
            with Image.open(png) as im:
                res_str = f"{im.width}x{im.height}"
            if asset_id not in existing_ids:
                overlays.append({
                    "id": asset_id,
                    "path": rel,
                    "resolution": res_str,
                    "blend_mode": "normal",
                    "recommended_opacity": 0.9 if "logo" in stem else 1.0,
                    "max_opacity": 1.0,
                    "loopable": False,
                    "license": "brand-owned",
                    "source_origin": f"client-brand-kit-{campaign_id}",
                    "status": "ready",
                })
                existing_ids.add(asset_id)
            if "logo" in stem:
                registered["logo_asset_id"] = asset_id
            elif "outro" in stem:
                registered["outro_asset_id"] = asset_id
        index_path.write_text(json.dumps(idx_data, indent=2) + "\n", encoding="utf-8")

    return {"converted": converted, "registered": registered}


def main() -> int:
    parser = argparse.ArgumentParser(description="Onboard a new campaign (reference style + podcast camera layout) in one command.")
    parser.add_argument("--id", required=True, help="Campaign ID slug (e.g. myshow)")
    parser.add_argument("--reference", required=True, help="Path to benchmark viral reference clip")
    parser.add_argument("--source", required=True, help="Path to source podcast/live footage")
    parser.add_argument("--name", help="Human-readable campaign name")
    parser.add_argument("--tags", nargs="+", default=["@creatorhandle"], help="Required social tags in post-caption.txt")
    parser.add_argument("--accent", default="#EF4444", help="Primary single accent color hex")
    parser.add_argument("--banner-mode", default="bicolor-2line", choices=["bicolor-2line", "pill-tag", "headline-box", "none"])
    parser.add_argument("--caption-mode", default="clean-block", choices=["clean-block", "active-word", "editorial-minimal", "dim-highlight", "pill-box"])
    parser.add_argument("--assets-dir", help="Optional brand assets folder containing logo/outro (.webp/.png)")
    parser.add_argument("--keep-preview", action="store_true", help="Keep 2 temporary preview strips in tmp/ for visual inspection")
    args = parser.parse_args()

    ref_p = Path(args.reference)
    src_p = Path(args.source)
    if not ref_p.exists() or not src_p.exists():
        print("Error: --reference or --source not found.", file=sys.stderr)
        return 2

    ref_metrics = analyze_reference_metrics(ref_p)
    src_info = probe_stream(src_p)
    tmp_dir = REPO_ROOT / "tmp"
    ref_strip = tmp_dir / f"onboard_{args.id}_ref_strip.jpg"
    cam_grid = tmp_dir / f"onboard_{args.id}_cam_grid.jpg"

    build_ref_strip(ref_p, ref_metrics["duration_s"], ref_strip)
    cameras = detect_cameras(src_p, src_info, cam_grid)

    camp_dir = REPO_ROOT / "campaigns" / args.id
    camp_dir.mkdir(parents=True, exist_ok=True)

    campaign_cfg = {
        "schema_version": "4.0.0",
        "campaign_id": args.id,
        "name": args.name or f"{args.id.title()} Whop Clipping Campaign",
        "platforms": ["tiktok", "reels", "shorts"],
        "format": {"width": 1080, "height": 1920, "fps": 30, "color_space": "bt709"},
        "duration_s": {"min": 25, "max": 58},
        "hook_max_sec": 2.0,
        "required_tags": args.tags,
        "require_any_tag": True,
        "caption_variants": 3,
        "content_rules": {"preserve_meaning": True, "min_speaker_visibility_pct": 80, "max_fullscreen_broll_s": 2.5, "allow_music": True, "music_max_relative_db": -20},
        "audio": {"target_lufs": -14.0, "lufs_tolerance": 1.0, "max_true_peak_dbtp": -1.0, "lra_min": 3.5, "lra_max": 9.0, "cut_fade_ms": 5, "music_duck_db": -8.0, "duck_attack_s": 0.3, "duck_release_s": 0.5},
    }

    brand_info: Dict[str, Any] = {"converted": [], "registered": {}}
    if args.assets_dir:
        brand_info = prepare_brand_assets(Path(args.assets_dir).resolve(), args.id)
        reg = brand_info["registered"]
        if reg:
            mode = "both" if ("logo_asset_id" in reg and "outro_asset_id" in reg) else ("watermark" if "logo_asset_id" in reg else "outro")
            campaign_cfg["brand_requirement"] = {
                "required": True,
                "mode": mode,
                **reg,
                "outro_duration_s": 2.0,
                "outro_bg_color": "#0B0D10",
                "watermark_position": "top-left",
                "watermark_opacity": 0.9,
                "watermark_max_width_px": 175,
                "safe_top_y_px": 185,
            }

    tpl_style = json.loads((REPO_ROOT / "campaigns" / "_TEMPLATE_campaign" / "style.json").read_text(encoding="utf-8"))
    tpl_style["style_id"] = f"{args.id}-style"
    tpl_style["reference_source"] = str(ref_p)
    tpl_style["colors"]["accent"] = args.accent
    tpl_style["banner_mode"] = args.banner_mode
    tpl_style["caption_mode"] = args.caption_mode

    (camp_dir / "campaign.json").write_text(json.dumps(campaign_cfg, indent=2), encoding="utf-8")
    (camp_dir / "style.json").write_text(json.dumps(tpl_style, indent=2), encoding="utf-8")
    (camp_dir / "cameras.json").write_text(json.dumps(cameras, indent=2), encoding="utf-8")

    previews = [str(ref_strip), str(cam_grid)]
    if not args.keep_preview:
        ref_strip.unlink(missing_ok=True)
        cam_grid.unlink(missing_ok=True)
        previews = []

    print(json.dumps({"status": "onboarded", "campaign_dir": str(camp_dir), "reference_metrics": ref_metrics, "layout_type": cameras["layout_type"], "brand_assets": brand_info, "temp_previews": previews}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
