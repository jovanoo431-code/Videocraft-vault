#!/usr/bin/env python3
"""
VideoCraft-Vault v7.0 — Egg-Mascot Character Rig, 1024px HD Cartoon Faces & Live Crowd System.
- Big white egg head (~42% height) with bold 60%-coverage 2D cartoon face decal + crisp ink outline.
- Egg/pill body in faction-colored hoodie or researcher lab coat with crisp chest badge/emblem.
- Continuous thin black stickman limbs (zero shoulder/sleeve clipping, natural elbows/knees).
- 10 mandatory ultra-expressive faces + 13 comedic/narrative poses + automatic live background crowd.
"""
import math
import random
import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:
    from PIL import Image, ImageDraw, ImageFont  # type: ignore
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

try:
    import bpy  # type: ignore
    import bmesh  # type: ignore
    from mathutils import Vector  # type: ignore
    HAS_BPY = True
except ImportError:
    HAS_BPY = False

if HAS_BPY:
    from .blender_env import set_keyframe_interpolation
    from .materials import add_ink_outline, make_image_sequence_material, make_material


CARTOON_EXPRESSIONS = (
    "happy",
    "excited",
    "smug",
    "angry_rage",
    "shocked",
    "sweating_nervous",
    "dead_xx",
    "gangster_shades",
    "sad_broken",
    "villain_glare",
)

CARTOON_POSES = (
    "idle_alive",
    "walk_cycle",
    "talk_gesturing",
    "cheer_jump",
    "hammer_work",
    "brawl_punch",
    "slouch_chair",
    "dead_flop",
    "sneak_hide",
    "press_button",
    "carry_item",
    "water_flowers",
    "hold_torch",
)

CARTOON_OUTFITS = ("hoodie", "lab_coat", "tshirt")

_EXPR_ALIASES = {
    "neutral": "happy",
    "angry": "angry_rage",
    "worried": "sweating_nervous",
    "deadpan": "smug",
    "manic_grin": "excited",
    "sad_curb": "sad_broken",
    "confused": "sweating_nervous",
    "intense": "villain_glare",
    "tired": "sad_broken",
}


def _hex_rgb(h: str, default: Tuple[int, int, int] = (239, 68, 68)) -> Tuple[int, int, int]:
    s = (h or "").strip().lstrip("#")
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    if len(s) != 6:
        return default
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def _clamp_rgb(rgb: Tuple[int, int, int], mult: float) -> Tuple[int, int, int]:
    return tuple(max(0, min(255, int(c * mult))) for c in rgb)  # type: ignore


def _load_font(size: int) -> Any:
    for fp in (r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\impact.ttf", r"C:\Windows\Fonts\segoeuib.ttf"):
        if Path(fp).exists():
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                pass
    return ImageFont.load_default()


# ---------------------- 2D HD Cartoon Face Engine (Host Python) ---------------------- #

def render_cartoon_face_sprite(
    expr: str = "happy",
    mouth_state: str = "closed",
    blink: bool = False,
    gaze_xy: Tuple[float, float] = (0.0, 0.0),
) -> "Image.Image":
    """Render bold 1024x1024 transparent RGBA face sprite occupying ~60% of the egg head."""
    if not HAS_PIL:
        raise RuntimeError("Pillow is required to render cartoon face sprites")

    ex = _EXPR_ALIASES.get(expr, expr)
    sz = 2048
    img = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    ink = (14, 16, 22, 255)
    white = (255, 255, 255, 255)
    tongue = (244, 114, 182, 255)
    mouth_dark = (36, 14, 22, 255)
    blush = (254, 165, 165, 190)

    gx = max(-44, min(44, int(gaze_xy[0] * 44)))
    gy = max(-30, min(30, int(gaze_xy[1] * 30)))

    lx, rx, ey = 650, 1398, 790
    mx, my = 1024, 1365

    # Special case 1: dead_xx (giant X X eyes + tongue sticking out)
    if ex == "dead_xx":
        for cx in (lx, rx):
            r = 148
            d.line([cx - r, ey - r, cx + r, ey + r], fill=ink, width=78)
            d.line([cx - r, ey + r, cx + r, ey - r], fill=ink, width=78)
        # Wavy dead mouth + pink tongue sticking out on right
        d.arc([mx - 230, my - 55, mx - 20, my + 75], start=0, end=180, fill=ink, width=54)
        d.arc([mx - 20, my - 55, mx + 230, my + 75], start=180, end=360, fill=ink, width=54)
        d.chord([mx + 20, my + 12, mx + 210, my + 245], start=0, end=180, fill=tongue, outline=ink, width=38)
        d.line([mx + 115, my + 22, mx + 115, my + 175], fill=ink, width=26)
        return img.resize((1024, 1024), Image.Resampling.LANCZOS)

    # Special case 2: gangster_shades (sleek black cartoon sunglasses + white shine streaks + cool smirk)
    if ex == "gangster_shades":
        # Sunglasses bridge & temples
        d.rectangle([lx - 260, ey - 105, rx + 260, ey - 45], fill=ink)
        for cx in (lx, rx):
            d.polygon([
                (cx - 235, ey - 95),
                (cx + 225, ey - 95),
                (cx + 195, ey + 150),
                (cx - 195, ey + 150),
            ], fill=ink)
            # Crisp white diagonal reflection streaks
            d.line([cx - 140, ey - 65, cx - 45, ey + 110], fill=white, width=32)
            d.line([cx - 65, ey - 65, cx + 10, ey + 65], fill=white, width=18)
        # Confident smirk (with open variation when speaking)
        if mouth_state == "open":
            d.rounded_rectangle([mx - 190, my - 60, mx + 190, my + 115], radius=64, fill=mouth_dark, outline=ink, width=42)
            d.rectangle([mx - 150, my - 42, mx + 150, my + 4], fill=white)
        else:
            d.arc([mx - 195, my - 72, mx + 220, my + 84], start=10, end=158, fill=ink, width=58)
        return img.resize((1024, 1024), Image.Resampling.LANCZOS)

    # Eyes for remaining expressions
    eye_rx = 165
    eye_ry = 195 if ex in ("shocked", "excited", "sweating_nervous") else (140 if ex in ("smug", "villain_glare") else 168)

    if ex == "excited":
        d.ellipse([lx - 210, ey + 185, lx - 30, ey + 275], fill=blush)
        d.ellipse([rx + 30, ey + 185, rx + 210, ey + 275], fill=blush)

    for idx_e, cx in enumerate((lx, rx)):
        if blink:
            d.line([cx - 150, ey + 16, cx + 150, ey + 16], fill=ink, width=54)
        elif ex == "happy" and mouth_state == "closed":
            d.arc([cx - 145, ey - 90, cx + 145, ey + 100], start=195, end=345, fill=ink, width=56)
        elif ex == "sad_broken":
            d.ellipse([cx - eye_rx, ey - 140, cx + eye_rx, ey + 140], fill=white, outline=ink, width=38)
            d.ellipse([cx - 66, ey - 45, cx + 66, ey + 87], fill=ink)
            d.ellipse([cx - 32, ey - 28, cx + 16, ey + 20], fill=white)
            # Light-blue teardrop
            tx = cx - 90 if idx_e == 0 else cx + 90
            d.ellipse([tx - 36, ey + 120, tx + 36, ey + 230], fill=(56, 189, 248, 255), outline=ink, width=20)
        else:
            d.ellipse([cx - eye_rx, ey - eye_ry, cx + eye_rx, ey + eye_ry], fill=white, outline=ink, width=40)
            if ex in ("smug", "villain_glare"):
                # Angled top eyelid
                y_cut = ey - 25
                d.rectangle([cx - eye_rx - 14, ey - eye_ry - 20, cx + eye_rx + 14, y_cut], fill=(0, 0, 0, 0))
                d.line([cx - eye_rx - 6, y_cut, cx + eye_rx + 6, y_cut], fill=ink, width=44)
            p_r = 46 if ex == "shocked" else (82 if ex == "excited" else 68)
            d.ellipse([cx + gx - p_r, ey + gy - p_r + 12, cx + gx + p_r, ey + gy + p_r + 12], fill=ink)
            # Bright catchlights
            d.ellipse([cx + gx - 28, ey + gy - 32, cx + gx + 24, ey + gy + 20], fill=white)
            if ex == "excited":
                d.ellipse([cx + gx + 20, ey + gy + 24, cx + gx + 48, ey + gy + 52], fill=white)

    # Bold expressive eyebrows
    if ex in ("angry_rage", "villain_glare"):
        d.line([lx - 175, ey - 295, lx + 155, ey - 155], fill=ink, width=74)
        d.line([rx - 155, ey - 155, rx + 175, ey - 295], fill=ink, width=74)
        if ex == "angry_rage":
            # Comic anger cross-vein on upper-right forehead
            vx, vy = 1660, 460
            d.arc([vx - 90, vy - 90, vx - 10, vy - 10], start=350, end=100, fill=(220, 38, 38, 255), width=28)
            d.arc([vx + 10, vy - 90, vx + 90, vy - 10], start=80, end=190, fill=(220, 38, 38, 255), width=28)
            d.arc([vx - 90, vy + 10, vx - 10, vy + 90], start=260, end=10, fill=(220, 38, 38, 255), width=28)
            d.arc([vx + 10, vy + 10, vx + 90, vy + 90], start=170, end=280, fill=(220, 38, 38, 255), width=28)
    elif ex in ("sweating_nervous", "sad_broken"):
        d.line([lx - 170, ey - 165, lx + 145, ey - 285], fill=ink, width=66)
        d.line([rx - 145, ey - 285, rx + 170, ey - 165], fill=ink, width=66)
    elif ex == "smug":
        d.arc([lx - 155, ey - 310, lx + 145, ey - 150], start=195, end=340, fill=ink, width=64)
        d.line([rx - 140, ey - 205, rx + 155, ey - 220], fill=ink, width=64)
    elif ex in ("shocked", "excited"):
        d.arc([lx - 170, ey - 385, lx + 170, ey - 190], start=190, end=350, fill=ink, width=68)
        d.arc([rx - 170, ey - 385, rx + 170, ey - 190], start=190, end=350, fill=ink, width=68)

    # Bold cartoon mouth
    if ex == "shocked" and mouth_state == "closed":
        d.ellipse([mx - 125, my - 115, mx + 125, my + 145], fill=mouth_dark, outline=ink, width=48)
    elif mouth_state == "open" or ex in ("excited", "angry_rage"):
        mw = 265 if ex in ("excited", "angry_rage", "shocked") else 210
        mh = 195 if ex in ("excited", "shocked") else 155
        if ex == "angry_rage" and mouth_state == "closed":
            # Clenched grit teeth box
            d.rounded_rectangle([mx - 235, my - 68, mx + 235, my + 78], radius=42, fill=white, outline=ink, width=44)
            d.line([mx - 225, my + 5, mx + 225, my + 5], fill=ink, width=32)
            for tx in (-120, -40, 40, 120):
                d.line([mx + tx, my - 60, mx + tx, my + 70], fill=ink, width=26)
        else:
            d.rounded_rectangle([mx - mw, my - mh // 2, mx + mw, my + mh], radius=80, fill=mouth_dark, outline=ink, width=42)
            d.pieslice([mx - mw // 2, my + 12, mx + mw // 2, my + mh], start=180, end=360, fill=tongue)
            if ex in ("happy", "excited", "angry_rage", "villain_glare"):
                d.rectangle([mx - mw + 44, my - mh // 2 + 24, mx + mw - 44, my - mh // 2 + 76], fill=white)
    elif mouth_state == "half":
        mw, mh = 188, 96
        d.rounded_rectangle([mx - mw, my - mh // 2, mx + mw, my + mh], radius=48, fill=mouth_dark, outline=ink, width=38)
        if ex in ("happy", "excited", "smug", "villain_glare"):
            d.rectangle([mx - mw + 30, my - mh // 2 + 18, mx + mw - 30, my - mh // 2 + 52], fill=white)
    else:
        if ex == "happy":
            d.chord([mx - 240, my - 90, mx + 240, my + 155], start=0, end=180, fill=white, outline=ink, width=46)
        elif ex == "smug":
            d.arc([mx - 185, my - 72, mx + 210, my + 72], start=10, end=158, fill=ink, width=54)
        elif ex == "villain_glare":
            d.chord([mx - 255, my - 115, mx + 255, my + 145], start=0, end=180, fill=white, outline=ink, width=44)
            for tx in (-130, 0, 130):
                d.line([mx + tx, my - 10, mx + tx, my + 120], fill=ink, width=24)
        elif ex == "sweating_nervous":
            d.arc([mx - 190, my - 25, mx + 10, my + 60], start=10, end=170, fill=ink, width=50)
            d.arc([mx - 10, my - 25, mx + 190, my + 60], start=190, end=350, fill=ink, width=50)
        elif ex == "sad_broken":
            d.arc([mx - 205, my - 15, mx + 205, my + 175], start=195, end=345, fill=ink, width=54)
        else:
            d.line([mx - 165, my + 15, mx + 165, my + 15], fill=ink, width=50)

    # Big blue/cyan sweat drop on sweating_nervous (placed on camera-facing temple when turned in 3/4)
    if ex == "sweating_nervous":
        sdx, sdy = (460, 495) if gaze_xy[0] > 0.0 else (1585, 495)
        d.polygon([(sdx, sdy - 195), (sdx - 118, sdy + 35), (sdx + 118, sdy + 35)], fill=(56, 189, 248, 255))
        d.ellipse([sdx - 118, sdy - 35, sdx + 118, sdy + 168], fill=(56, 189, 248, 255))
        d.arc([sdx - 118, sdy - 42, sdx + 118, sdy + 168], start=0, end=180, fill=ink, width=32)
        d.line([(sdx, sdy - 195), (sdx - 118, sdy + 35)], fill=ink, width=32)
        d.line([(sdx, sdy - 195), (sdx + 118, sdy + 35)], fill=ink, width=32)
        d.ellipse([sdx - 52, sdy + 22, sdx - 10, sdy + 78], fill=(224, 242, 254, 255))

    return img.resize((1024, 1024), Image.Resampling.LANCZOS)


def generate_cartoon_face_sequence(
    actor_spec: Dict[str, Any],
    cast_spec: Dict[str, Any],
    envelope_slice: List[float],
    num_frames: int,
    out_dir: Path,
    seed: int,
    precheck_only: bool = False,
    dead_at_frame: Optional[int] = None,
) -> Dict[str, Any]:
    """Generate cached 1024x1024 RGBA PNG sequence for cartoon egg-mascot lip-flap, blinking & death switch."""
    if not HAS_PIL:
        raise RuntimeError("Pillow required in host Python for generate_cartoon_face_sequence")
    out_dir.mkdir(parents=True, exist_ok=True)
    expr = str(actor_spec.get("expr", "happy"))
    speaking = bool(actor_spec.get("speaking", False))
    look_at = str(actor_spec.get("look_at", "camera"))
    gaze = (0.35, 0.0) if "right" in look_at else ((-0.35, 0.0) if "left" in look_at else (0.0, 0.0))
    if gaze == (0.0, 0.0) and actor_spec.get("slot") == "left_actor":
        gaze = (0.35, 0.0)
    if actor_spec.get("sweat_drop") and expr not in ("sweating_nervous", "dead_xx", "gangster_shades"):
        expr = "sweating_nervous"

    if precheck_only:
        mid_f = max(1, num_frames // 2)
        use_ex = "dead_xx" if (dead_at_frame is not None and mid_f >= dead_at_frame) else expr
        ms = "open" if (speaking and use_ex != "dead_xx") else "closed"
        img = render_cartoon_face_sprite(use_ex, ms, False, gaze)
        p = out_dir / "face_0001.png"
        img.save(p, format="PNG", optimize=False)
        return {"first_frame": str(p.resolve()), "frame_count": 1}

    rng = random.Random(seed)
    blink_frames = set()
    next_blink = rng.randint(24, 65)
    while next_blink < num_frames:
        blink_frames.update({next_blink, next_blink + 1})
        next_blink += rng.randint(70, 110)

    variant_cache: Dict[Tuple[str, str, bool], Path] = {}
    for f_idx in range(1, num_frames + 1):
        is_dead = dead_at_frame is not None and f_idx >= dead_at_frame
        use_ex = "dead_xx" if is_dead else expr
        env_val = envelope_slice[min(f_idx - 1, len(envelope_slice) - 1)] if envelope_slice else 0.0
        if speaking and not is_dead:
            ms = "open" if env_val >= 0.40 else ("half" if env_val >= 0.14 else "closed")
        else:
            ms = "closed"
        is_blink = (f_idx in blink_frames) and (use_ex not in ("dead_xx", "gangster_shades"))
        key = (use_ex, ms, is_blink)
        out_p = out_dir / f"face_{f_idx:04d}.png"
        if key not in variant_cache:
            spr = render_cartoon_face_sprite(use_ex, ms, is_blink, gaze)
            spr.save(out_p, format="PNG", optimize=False)
            variant_cache[key] = out_p
        else:
            shutil.copyfile(variant_cache[key], out_p)

    return {"first_frame": str((out_dir / "face_0001.png").resolve()), "frame_count": int(num_frames)}


def generate_egg_outfit_texture(cast_spec: Dict[str, Any], out_path: Path) -> str:
    """Generate crisp 512x512 faction hoodie or researcher lab coat texture with chest badge/emblem."""
    if not HAS_PIL:
        raise RuntimeError("Pillow required for generate_egg_outfit_texture")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    style = str(cast_spec.get("outfit_style", "hoodie"))
    base_hex = cast_spec.get("faction_color") or cast_spec.get("outfit_color") or "#EF4444"
    base = _hex_rgb(base_hex, (239, 68, 68))
    acc = _hex_rgb(cast_spec.get("accent_color", "#FACC15"), (250, 204, 21))
    badge = str(cast_spec.get("badge_text", "")).strip().upper()[:3]
    dark = _clamp_rgb(base, 0.72)
    ink = (15, 23, 42)

    if style == "lab_coat":
        img = Image.new("RGB", (512, 512), (248, 250, 252))
        d = ImageDraw.Draw(img)
        # Inner shirt V-neck + colorful tie
        d.polygon([(185, 0), (327, 0), (256, 225)], fill=(219, 234, 254), outline=ink, width=5)
        d.polygon([(242, 48), (270, 48), (276, 175), (256, 205), (236, 175)], fill=base, outline=ink, width=4)
        # Lab coat lapels + center buttons
        d.line([256, 225, 256, 512], fill=(148, 163, 184), width=5)
        for by in (270, 345, 420):
            d.ellipse([246, by - 10, 266, by + 10], fill=ink)
        # Chest pocket with pens + badge
        d.rounded_rectangle([298, 215, 378, 295], radius=10, fill=(241, 245, 249), outline=ink, width=5)
        d.rectangle([314, 182, 326, 218], fill=(239, 68, 68), outline=ink, width=2)
        d.rectangle([336, 178, 348, 218], fill=(59, 130, 246), outline=ink, width=2)
        if badge:
            f_b = _load_font(34)
            d.rounded_rectangle([140, 215, 222, 275], radius=12, fill=base, outline=ink, width=4)
            bb = d.textbbox((0, 0), badge, font=f_b)
            d.text((181 - (bb[2] - bb[0]) // 2, 245 - (bb[3] - bb[1]) // 2 - 4), badge, font=f_b, fill=(255, 255, 255))
    else:
        img = Image.new("RGB", (512, 512), base)
        d = ImageDraw.Draw(img)
        if style == "hoodie":
            # Kangaroo pocket & hoodie strings
            d.rounded_rectangle([156, 338, 356, 452], radius=26, fill=dark, outline=ink, width=5)
            d.line([228, 30, 222, 165], fill=(255, 255, 255), width=10)
            d.line([284, 30, 290, 165], fill=(255, 255, 255), width=10)
            d.ellipse([214, 160, 232, 180], fill=ink)
            d.ellipse([280, 160, 298, 180], fill=ink)
        # Bold circular chest emblem / badge
        d.ellipse([196, 180, 316, 300], fill=(255, 255, 255), outline=ink, width=7)
        if badge:
            f_b = _load_font(54 if len(badge) <= 2 else 40)
            bb = d.textbbox((0, 0), badge, font=f_b)
            d.text((256 - (bb[2] - bb[0]) // 2, 240 - (bb[3] - bb[1]) // 2 - 5), badge, font=f_b, fill=ink)
        else:
            d.polygon([(256, 198), (296, 240), (256, 282), (216, 240)], fill=acc, outline=ink, width=5)

    img.save(out_path, format="PNG", optimize=False)
    return str(out_path.resolve())


def generate_crowd_face_pngs(out_dir: Path) -> List[str]:
    """Generate 3 lightweight 512x512 crowd NPC face decals."""
    if not HAS_PIL:
        raise RuntimeError("Pillow required for generate_crowd_face_pngs")
    out_dir.mkdir(parents=True, exist_ok=True)
    paths: List[str] = []
    for ex in ("happy", "excited", "smug"):
        p = out_dir / f"crowd_{ex}.png"
        spr = render_cartoon_face_sprite(ex, "closed", False, (0.0, 0.0)).resize((512, 512), Image.Resampling.LANCZOS)
        spr.save(p, format="PNG", optimize=False)
        paths.append(str(p.resolve()))
    return paths


# ---------------------- Blender Baked-Dimension Geometry ---------------------- #

def _make_baked_ovoid(
    name: str,
    rx: float,
    ry: float,
    rz: float,
    mat: Any,
    taper_top: float = 1.0,
    outline: float = 0.010,
) -> Any:
    """Create UV-mapped smooth ovoid with dimensions baked into vertices (scale=1,1,1)."""
    mesh = bpy.data.meshes.new(name + "_m")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=22, v_segments=16, radius=1.0)
    for v in bm.verts:
        z_norm = v.co.z  # [-1..1]
        taper = 1.0 + (taper_top - 1.0) * max(0.0, z_norm)
        v.co.x *= rx * taper
        v.co.y *= ry * taper
        v.co.z *= rz
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    uv_layer = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        for li in poly.loop_indices:
            co = mesh.vertices[mesh.loops[li].vertex_index].co
            ang = math.atan2(co.x, -co.y)
            u = 0.5 + (ang / math.pi) * 0.5
            v = (co.z / (2.0 * max(0.01, rz))) + 0.5
            uv_layer.data[li].uv = (u, v)
        poly.use_smooth = True

    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    if outline > 0.0:
        add_ink_outline(obj, thickness=outline)
    return obj


def _make_face_patch(name: str, mat: Any, rx: float = 0.285, ry: float = 0.265, rz: float = 0.335) -> Any:
    """Curved spherical front decal patch hugging egg head cleanly without z-fighting."""
    mesh = bpy.data.meshes.new(name + "_m")
    bm = bmesh.new()
    nx, nz = 12, 10
    max_az = math.radians(50.0)
    max_el = math.radians(42.0)
    grid: List[List[Any]] = []
    for j in range(nz + 1):
        row = []
        el = -max_el + 2.0 * max_el * (j / nz)
        for i in range(nx + 1):
            az = -max_az + 2.0 * max_az * (i / nx)
            x = rx * math.cos(el) * math.sin(az)
            y = -ry * math.cos(el) * math.cos(az)
            z = rz * math.sin(el)
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    uv_l = bm.loops.layers.uv.new("UVMap")
    for j in range(nz):
        for i in range(nx):
            f = bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
            f.smooth = True
            for lp, uv in zip(f.loops, [(i / nx, j / nz), ((i + 1) / nx, j / nz), ((i + 1) / nx, (j + 1) / nz), (i / nx, (j + 1) / nz)]):
                lp[uv_l].uv = uv
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    return obj


def _make_stick_limb(
    name: str,
    pts: List[Tuple[float, float, float]],
    radius: float,
    mat: Any,
    segs: int = 12,
) -> Any:
    """Continuous curved black stickman tube with domed end caps (zero detached joints)."""
    vs = [Vector(p) for p in pts]
    if len(vs) >= 3:
        p0, p1, p2 = vs[0], vs[1], vs[2]
        curve_pts: List[Vector] = []
        subs = 8
        for i in range(subs + 1):
            t = i / float(subs)
            p_lin = p0.lerp(p1, t * 2.0) if t <= 0.5 else p1.lerp(p2, (t - 0.5) * 2.0)
            p_bez = ((1 - t) ** 2) * p0 + 2 * (1 - t) * t * p1 + (t ** 2) * p2
            curve_pts.append(p_lin.lerp(p_bez, 0.45))
    else:
        curve_pts = vs

    mesh = bpy.data.meshes.new(name + "_m")
    bm = bmesh.new()
    rings: List[List[Any]] = []
    prev_up = Vector((0.0, 0.0, 1.0))
    for idx, p in enumerate(curve_pts):
        if idx == 0:
            tan = (curve_pts[1] - curve_pts[0]).normalized()
        elif idx == len(curve_pts) - 1:
            tan = (curve_pts[-1] - curve_pts[-2]).normalized()
        else:
            tan = (curve_pts[idx + 1] - curve_pts[idx - 1]).normalized()
        if tan.length < 1e-6:
            tan = Vector((0.0, 0.0, -1.0))
        ref = Vector((1.0, 0.0, 0.0)) if abs(tan.dot(prev_up)) > 0.92 else prev_up
        side = tan.cross(ref).normalized()
        up = side.cross(tan).normalized()
        prev_up = up
        ring = [bm.verts.new(p + (side * math.cos(s * math.tau / segs) + up * math.sin(s * math.tau / segs)) * radius) for s in range(segs)]
        rings.append(ring)

    for ri in range(len(rings) - 1):
        r0, r1 = rings[ri], rings[ri + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s])).smooth = True

    v_cap0 = bm.verts.new(curve_pts[0] + (curve_pts[0] - curve_pts[1]).normalized() * (radius * 0.7))
    v_cap1 = bm.verts.new(curve_pts[-1] + (curve_pts[-1] - curve_pts[-2]).normalized() * (radius * 0.7))
    for s in range(segs):
        sn = (s + 1) % segs
        bm.faces.new((rings[0][sn], rings[0][s], v_cap0)).smooth = True
        bm.faces.new((rings[-1][s], rings[-1][sn], v_cap1)).smooth = True

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    return obj


def _build_lawn_chair(col: Any, root: Any, name: str) -> None:
    """Grounded striped cartoon garden deck chair behind slouch_chair actor."""
    frame_m = make_material(f"{name}_lc_fr", "#FFFFFF", "cartoon_diorama", "matte")
    fab_a = make_material(f"{name}_lc_fa", "#3B82F6", "cartoon_diorama", "matte")
    fab_b = make_material(f"{name}_lc_fb", "#FEF08A", "cartoon_diorama", "matte")
    piv = bpy.data.objects.new(name + "_chair", None)
    piv.location = (0.0, 0.08, 0.0)
    col.objects.link(piv)
    piv.parent = root

    for sx in (-0.28, 0.28):
        leg = _make_stick_limb(f"{name}_lcl_{sx}", [(sx, -0.24, 0.02), (sx, 0.0, 0.34), (sx, 0.24, 0.02)], 0.024, frame_m)
        col.objects.link(leg)
        leg.parent = piv
        back_p = _make_stick_limb(f"{name}_lcb_{sx}", [(sx, 0.06, 0.30), (sx, 0.24, 0.60), (sx, 0.36, 0.88)], 0.024, frame_m)
        col.objects.link(back_p)
        back_p.parent = piv

    # Striped seat & backrest
    for si, (cx, w) in enumerate(((-0.14, 0.17), (0.0, 0.17), (0.14, 0.17))):
        m_use = fab_a if si % 2 == 0 else fab_b
        seat = _make_baked_box(col, f"{name}_lcs_{si}", (cx, -0.02, 0.33), (w, 0.44, 0.05), m_use, rot_deg=(-12, 0, 0), outline=0.008, parent=piv)
        back = _make_baked_box(col, f"{name}_lcbk_{si}", (cx, 0.22, 0.62), (w, 0.05, 0.56), m_use, rot_deg=(28, 0, 0), outline=0.008, parent=piv)


def _make_baked_box(
    col: Any,
    name: str,
    loc: Tuple[float, float, float],
    dims: Tuple[float, float, float],
    mat: Any,
    rot_deg: Tuple[float, float, float] = (0.0, 0.0, 0.0),
    outline: float = 0.008,
    parent: Optional[Any] = None,
) -> Any:
    mesh = bpy.data.meshes.new(name + "_m")
    bm = bmesh.new()
    res = bmesh.ops.create_cube(bm, size=1.0)
    hx, hy, hz = dims
    for v in res["verts"]:
        v.co.x *= hx
        v.co.y *= hy
        v.co.z *= hz
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    obj.data.materials.append(mat)
    col.objects.link(obj)
    if parent is not None:
        obj.parent = parent
    if outline > 0.0:
        add_ink_outline(obj, thickness=outline)
    return obj


# Local pose kinematics for 13 cartoon poses (relative to shoulder/body)
CARTOON_POSE_KINEMATICS: Dict[str, Dict[str, Any]] = {
    "idle_alive": {
        "arm_L": [(0.0, 0.0, 0.0), (-0.07, -0.04, -0.18), (-0.06, -0.10, -0.34)],
        "arm_R": [(0.0, 0.0, 0.0), (0.07, -0.04, -0.18), (0.06, -0.10, -0.34)],
        "body_tilt": (0.0, 0.0, 0.0),
    },
    "walk_cycle": {
        "arm_L": [(0.0, 0.0, 0.0), (-0.06, -0.12, -0.16), (-0.05, -0.24, -0.26)],
        "arm_R": [(0.0, 0.0, 0.0), (0.06, 0.10, -0.16), (0.05, 0.22, -0.26)],
        "body_tilt": (6.0, 0.0, 0.0),
    },
    "talk_gesturing": {
        "arm_L": [(0.0, 0.0, 0.0), (-0.08, -0.12, -0.14), (-0.04, -0.28, -0.04)],
        "arm_R": [(0.0, 0.0, 0.0), (0.10, -0.14, -0.10), (0.06, -0.32, 0.04)],
        "body_tilt": (2.0, 0.0, 0.0),
    },
    "cheer_jump": {
        "arm_L": [(0.0, 0.0, 0.0), (-0.18, -0.06, 0.14), (-0.26, -0.08, 0.34)],
        "arm_R": [(0.0, 0.0, 0.0), (0.18, -0.06, 0.14), (0.26, -0.08, 0.34)],
        "body_tilt": (-5.0, 0.0, 0.0),
    },
    "hammer_work": {
        "arm_L": [(0.0, 0.0, 0.0), (-0.08, -0.08, -0.16), (-0.04, -0.20, -0.24)],
        "arm_R": [(0.0, 0.0, 0.0), (0.12, -0.14, 0.10), (0.08, -0.28, 0.24)],
        "body_tilt": (8.0, 0.0, -8.0),
    },
    "brawl_punch": {
        "arm_L": [(0.0, 0.0, 0.0), (-0.06, -0.18, -0.06), (-0.02, -0.36, 0.04)],
        "arm_R": [(0.0, 0.0, 0.0), (0.08, -0.20, -0.04), (0.02, -0.44, 0.06)],
        "body_tilt": (12.0, 0.0, -6.0),
    },
    "slouch_chair": {
        "arm_L": [(0.0, 0.0, 0.0), (-0.10, -0.14, -0.14), (-0.06, -0.26, -0.20)],
        "arm_R": [(0.0, 0.0, 0.0), (0.10, -0.14, -0.14), (0.06, -0.26, -0.20)],
        "body_tilt": (-18.0, 0.0, 0.0),
    },
    "dead_flop": {
        "arm_L": [(0.0, 0.0, 0.0), (-0.18, -0.05, -0.12), (-0.30, -0.08, -0.26)],
        "arm_R": [(0.0, 0.0, 0.0), (0.18, -0.05, -0.12), (0.30, -0.08, -0.26)],
        "body_tilt": (0.0, 0.0, 0.0),
    },
    "sneak_hide": {
        "arm_L": [(0.0, 0.0, 0.0), (-0.08, 0.14, -0.14), (0.04, 0.22, -0.20)],
        "arm_R": [(0.0, 0.0, 0.0), (0.08, 0.14, -0.14), (-0.04, 0.22, -0.20)],
        "body_tilt": (7.0, 0.0, 0.0),
    },
    "press_button": {
        "arm_L": [(0.0, 0.0, 0.0), (-0.08, -0.05, -0.18), (-0.08, -0.12, -0.32)],
        "arm_R": [(0.0, 0.0, 0.0), (0.04, -0.22, -0.04), (-0.04, -0.44, 0.02)],
        "body_tilt": (10.0, 0.0, 12.0),
    },
    "carry_item": {
        "arm_L": [(0.0, 0.0, 0.0), (-0.06, -0.18, -0.12), (-0.02, -0.34, -0.04)],
        "arm_R": [(0.0, 0.0, 0.0), (0.08, -0.18, -0.12), (0.02, -0.34, -0.04)],
        "body_tilt": (4.0, 0.0, 0.0),
    },
    "water_flowers": {
        "arm_L": [(0.0, 0.0, 0.0), (-0.08, -0.06, -0.18), (-0.06, -0.12, -0.32)],
        "arm_R": [(0.0, 0.0, 0.0), (0.08, -0.18, -0.10), (0.04, -0.38, -0.14)],
        "body_tilt": (12.0, 0.0, 0.0),
    },
    "hold_torch": {
        "arm_L": [(0.0, 0.0, 0.0), (-0.08, -0.05, -0.18), (-0.06, -0.12, -0.32)],
        "arm_R": [(0.0, 0.0, 0.0), (0.14, -0.16, 0.08), (0.10, -0.26, 0.28)],
        "body_tilt": (-3.0, 0.0, 0.0),
    },
}


def build_cartoon_character(
    actor_spec: Dict[str, Any],
    cast_spec: Dict[str, Any],
    slot_tf: Dict[str, Any],
    asset_paths: Dict[str, Any],
    envelope_slice: List[float],
    num_frames: int,
    render_style: str = "cartoon_diorama",
    look_target_loc: Optional[Tuple[float, float, float]] = None,
    col: Optional[Any] = None,
    cam_loc: Optional[Tuple[float, float, float]] = None,
    cam_view: str = "hero_med",
    dead_at_frame: Optional[int] = None,
) -> Dict[str, Any]:
    """Build Egg-Mascot character with big white head, faction body, thin black stick limbs & 2D HD face."""
    if not HAS_BPY:
        raise RuntimeError("build_cartoon_character must run inside Blender")
    scene = bpy.context.scene
    target_col = col or scene.collection
    aid = str(actor_spec["id"])
    pose_name = str(actor_spec.get("pose", "idle_alive"))
    kpose = CARTOON_POSE_KINEMATICS.get(pose_name, CARTOON_POSE_KINEMATICS["idle_alive"])
    speaking = bool(actor_spec.get("speaking", False))

    base_loc = list(slot_tf.get("loc", [0.0, 0.0, 0.0]))
    off = actor_spec.get("offset") or [0.0, 0.0, 0.0]
    loc = (base_loc[0] + float(off[0]), base_loc[1] + float(off[1]), base_loc[2] + float(off[2]))
    yaw_deg = float(slot_tf.get("rot_z_deg", 0.0))

    if look_target_loc is not None:
        dx = look_target_loc[0] - loc[0]
        dy = look_target_loc[1] - loc[1]
        if abs(dx) > 1e-3 or abs(dy) > 1e-3:
            target_yaw = math.degrees(math.atan2(dx, -dy))
            if cam_view == "two_shot" and cam_loc is not None and pose_name != "brawl_punch":
                cam_yaw = math.degrees(math.atan2(cam_loc[0] - loc[0], -(cam_loc[1] - loc[1])))
                diff = ((cam_yaw - target_yaw + 180.0) % 360.0) - 180.0
                yaw_deg = target_yaw + max(-28.0, min(28.0, diff * 0.40))
            else:
                yaw_deg = target_yaw
    if pose_name == "dead_flop":
        # Keep fallen actor oriented toward camera so dead_xx face & body remain fully visible inside frame
        yaw_deg = max(-22.0, min(22.0, yaw_deg * 0.25))

    root = bpy.data.objects.new(f"CartoonActor_{aid}", None)
    root.location = loc
    root.rotation_euler = (0.0, 0.0, math.radians(yaw_deg))
    target_col.objects.link(root)

    # Whole-body fall pivot for dead_flop (grounded at Z = 0.0)
    fall_piv = bpy.data.objects.new(f"{aid}_fall_piv", None)
    fall_piv.location = (0.0, 0.0, 0.0)
    target_col.objects.link(fall_piv)
    fall_piv.parent = root

    is_slouch = pose_name == "slouch_chair"
    if is_slouch:
        _build_lawn_chair(target_col, root, aid)

    head_m = make_material(f"{aid}_egg_head", "#FFFFFF", render_style, "matte")
    outfit_hex = str(cast_spec.get("faction_color") or cast_spec.get("outfit_color") or "#EF4444")
    outfit_tex = asset_paths.get("outfit_tex")
    body_m = make_material(f"{aid}_egg_body", outfit_hex, render_style, "matte", texture_path=outfit_tex)
    ink_m = make_material(f"{aid}_egg_ink", "#111318", render_style, "ink_black")

    hip_z = 0.34 if is_slouch else 0.44
    hips = bpy.data.objects.new(f"{aid}_hips", None)
    hips.location = (0.0, 0.0, hip_z)
    target_col.objects.link(hips)
    hips.parent = fall_piv

    # Egg/Pill Body (height 0.56, rx=0.23, ry=0.20) with baked dimensions + crisp ink outline
    body = _make_baked_ovoid(f"{aid}_body", rx=0.23, ry=0.20, rz=0.28, mat=body_m, taper_top=0.84, outline=0.010)
    body.location = (0.0, 0.0, 0.28)
    bt = kpose["body_tilt"]
    body.rotation_euler = (math.radians(bt[0]), math.radians(bt[1]), math.radians(bt[2]))
    target_col.objects.link(body)
    body.parent = hips

    # Big White Egg Head (~42% of total 1.58m height -> rz=0.33, height=0.66m!)
    head_piv = bpy.data.objects.new(f"{aid}_head_piv", None)
    head_piv.location = (0.0, 0.0, 0.24)
    target_col.objects.link(head_piv)
    head_piv.parent = body

    head = _make_baked_ovoid(f"{aid}_head", rx=0.285, ry=0.265, rz=0.335, mat=head_m, taper_top=0.92, outline=0.011)
    head.location = (0.0, 0.0, 0.31)
    target_col.objects.link(head)
    head.parent = head_piv

    face_info = asset_paths["face_seq"]
    face_mat = make_image_sequence_material(
        f"{aid}_cface_m",
        face_info["first_frame"],
        frame_count=int(face_info["frame_count"]),
        emission_strength=1.0,
        alpha_blend=True,
    )
    face_patch = _make_face_patch(f"{aid}_cface", face_mat, rx=0.292, ry=0.273, rz=0.340)
    target_col.objects.link(face_patch)
    face_patch.parent = head

    # Optional AI Antenna on top of egg head
    if cast_spec.get("antenna") or cast_spec.get("antenna_color"):
        ant_hex = str(cast_spec.get("antenna_color") or outfit_hex)
        ant_m = make_material(f"{aid}_ant_b", ant_hex, render_style, "matte")
        stem = _make_stick_limb(f"{aid}_ant_stem", [(0.0, 0.0, 0.31), (0.0, 0.0, 0.40), (0.0, 0.0, 0.48)], 0.016, ink_m)
        target_col.objects.link(stem)
        stem.parent = head
        bulb = _make_baked_ovoid(f"{aid}_ant_bulb", rx=0.055, ry=0.055, rz=0.055, mat=ant_m, outline=0.007)
        bulb.location = (0.0, 0.0, 0.50)
        target_col.objects.link(bulb)
        bulb.parent = head

    # Continuous thin black stickman legs + oval grounded feet (Z = 0.000)
    leg_objs: Dict[str, Any] = {}
    for side, hx in (("L", -0.105), ("R", 0.105)):
        leg_piv = bpy.data.objects.new(f"{aid}_leg_piv_{side}", None)
        leg_piv.location = (hx, 0.0, hip_z + 0.05)
        target_col.objects.link(leg_piv)
        leg_piv.parent = fall_piv
        leg_objs[side] = leg_piv

        if is_slouch:
            lpts = [(0.0, 0.0, 0.0), (0.0, -0.26, -0.02), (0.0, -0.34, -0.34)]
            foot_loc = (0.0, -0.39, -0.35)
        else:
            lpts = [(0.0, 0.0, 0.0), (0.0, -0.055, -0.22), (0.0, 0.0, -0.45)]
            foot_loc = (0.0, -0.045, -0.46)

        leg_t = _make_stick_limb(f"{aid}_leg_{side}", lpts, 0.027, ink_m)
        target_col.objects.link(leg_t)
        leg_t.parent = leg_piv
        foot = _make_baked_ovoid(f"{aid}_foot_{side}", rx=0.052, ry=0.088, rz=0.036, mat=ink_m, outline=0.0)
        foot.location = foot_loc
        target_col.objects.link(foot)
        foot.parent = leg_piv

    # Continuous thin black stickman arms + oval hands
    arm_pivs: Dict[str, Any] = {}
    hands: Dict[str, Any] = {}
    for side, sx, akey in (("L", -0.205, "arm_L"), ("R", 0.205, "arm_R")):
        arm_piv = bpy.data.objects.new(f"{aid}_arm_piv_{side}", None)
        arm_piv.location = (sx, 0.0, 0.10)
        target_col.objects.link(arm_piv)
        arm_piv.parent = body
        arm_pivs[side] = arm_piv

        pts = kpose[akey]
        arm_t = _make_stick_limb(f"{aid}_arm_{side}", pts, 0.025, ink_m)
        target_col.objects.link(arm_t)
        arm_t.parent = arm_piv

        hand = _make_baked_ovoid(f"{aid}_hand_{side}", rx=0.046, ry=0.046, rz=0.046, mat=ink_m, outline=0.0)
        hand.location = pts[-1]
        target_col.objects.link(hand)
        hand.parent = arm_piv
        hands[side] = hand

    # Procedural cartoon animation across num_frames
    n_f = max(2, int(num_frames))
    seed_off = sum(ord(c) for c in aid) * 0.41
    step = max(2, min(4, max(2, n_f // 14)))
    frames = list(range(1, n_f + 1, step))
    if n_f not in frames:
        frames.append(n_f)

    # Handle dead_flop (either immediate or triggered at dead_at_frame)
    if pose_name == "dead_flop":
        flop_loc = (0.0, 0.0, 0.24)
        flop_rot = (math.radians(-64.0), math.radians(16.0), math.radians(-24.0))
        if dead_at_frame is None:
            fall_piv.location = flop_loc
            fall_piv.rotation_euler = flop_rot
            head_piv.rotation_euler = (math.radians(34.0), 0.0, 0.0)
        else:
            f_hit = max(4, min(n_f - 2, int(dead_at_frame)))
            fall_piv.location = (0.0, 0.0, 0.0)
            fall_piv.rotation_euler = (0.0, 0.0, 0.0)
            fall_piv.keyframe_insert("location", frame=1)
            fall_piv.keyframe_insert("rotation_euler", frame=1)
            fall_piv.keyframe_insert("location", frame=max(2, f_hit - 3))
            fall_piv.keyframe_insert("rotation_euler", frame=max(2, f_hit - 3))
            fall_piv.location = flop_loc
            fall_piv.rotation_euler = flop_rot
            fall_piv.keyframe_insert("location", frame=f_hit + 3)
            fall_piv.keyframe_insert("rotation_euler", frame=f_hit + 3)
            fall_piv.keyframe_insert("location", frame=n_f)
            fall_piv.keyframe_insert("rotation_euler", frame=n_f)
            set_keyframe_interpolation(fall_piv, "BEZIER", "AUTO_CLAMPED")

            head_piv.rotation_euler = (0.0, 0.0, 0.0)
            head_piv.keyframe_insert("rotation_euler", frame=max(2, f_hit - 3))
            head_piv.rotation_euler = (math.radians(34.0), 0.0, 0.0)
            head_piv.keyframe_insert("rotation_euler", frame=f_hit + 3)
            head_piv.keyframe_insert("rotation_euler", frame=n_f)

    for fr in frames:
        t = (fr - 1) / 30.0
        is_dead_now = (pose_name == "dead_flop" and (dead_at_frame is None or fr >= dead_at_frame))
        if is_dead_now:
            continue
        env_v = envelope_slice[min(fr - 1, len(envelope_slice) - 1)] if envelope_slice else 0.0
        bob = math.sin(t * 3.2 + seed_off)

        # Jump / Walk vertical bounce
        if pose_name == "cheer_jump":
            jump_z = abs(math.sin(t * 6.5 + seed_off)) * 0.26
            hips.location = (0.0, 0.0, hip_z + jump_z)
            hips.keyframe_insert("location", frame=fr)
        elif pose_name == "walk_cycle":
            hips.location = (0.0, 0.0, hip_z + abs(math.sin(t * 9.0 + seed_off)) * 0.05)
            hips.keyframe_insert("location", frame=fr)
            swing = math.sin(t * 9.0 + seed_off) * 0.42
            leg_objs["L"].rotation_euler = (swing, 0.0, 0.0)
            leg_objs["R"].rotation_euler = (-swing, 0.0, 0.0)
            leg_objs["L"].keyframe_insert("rotation_euler", frame=fr)
            leg_objs["R"].keyframe_insert("rotation_euler", frame=fr)

        # Head expressive bob & tilt
        if speaking:
            h_rx = -math.radians(4.5) * env_v + math.radians(2.0) * math.sin(t * 4.5 + seed_off)
            h_ry = math.radians(4.2) * math.sin(t * 3.1 + seed_off)
        else:
            h_rx = math.radians(2.2) * bob
            h_ry = math.radians(2.4) * math.sin(t * 1.8 + seed_off)
        head_piv.rotation_euler = (h_rx, h_ry, math.radians(2.0) * math.sin(t * 1.5 + seed_off))
        head_piv.keyframe_insert("rotation_euler", frame=fr)

        # Pose-specific arm animation
        if pose_name == "brawl_punch":
            jab = math.sin(t * 16.0 + seed_off)
            arm_pivs["R"].rotation_euler = (jab * 0.48, 0.0, jab * 0.20)
            arm_pivs["L"].rotation_euler = (-jab * 0.48, 0.0, -jab * 0.20)
        elif pose_name == "hammer_work":
            hw = math.sin(t * 10.0 + seed_off)
            arm_pivs["R"].rotation_euler = (hw * 0.55 - 0.15, 0.0, 0.0)
            arm_pivs["L"].rotation_euler = (0.05 * bob, 0.0, 0.0)
        elif pose_name == "walk_cycle":
            sw = math.sin(t * 9.0 + seed_off) * 0.45
            arm_pivs["R"].rotation_euler = (sw, 0.0, 0.0)
            arm_pivs["L"].rotation_euler = (-sw, 0.0, 0.0)
        elif pose_name == "press_button":
            press_p = max(0.0, math.sin(min(1.0, t * 1.8) * math.pi)) * 0.22
            arm_pivs["R"].rotation_euler = (-press_p, 0.0, 0.0)
            arm_pivs["L"].rotation_euler = (0.04 * bob, 0.0, 0.0)
        elif speaking and pose_name in ("talk_gesturing", "idle_alive", "cheer_jump"):
            g = math.sin(t * 8.5 + seed_off) * (0.14 + 0.22 * env_v)
            arm_pivs["R"].rotation_euler = (-g, 0.0, 0.04 * bob)
            arm_pivs["L"].rotation_euler = (g * 0.7, 0.0, -0.04 * bob)
        else:
            sw = math.radians(3.0) * bob
            arm_pivs["R"].rotation_euler = (sw, 0.0, 0.0)
            arm_pivs["L"].rotation_euler = (-sw * 0.8, 0.0, 0.0)
        arm_pivs["R"].keyframe_insert("rotation_euler", frame=fr)
        arm_pivs["L"].keyframe_insert("rotation_euler", frame=fr)

    for ob in (hips, fall_piv, head_piv, arm_pivs["R"], arm_pivs["L"], leg_objs["L"], leg_objs["R"]):
        set_keyframe_interpolation(ob, "BEZIER", "AUTO_CLAMPED")

    return {
        "id": aid,
        "root": root,
        "fall_piv": fall_piv,
        "hips": hips,
        "body": body,
        "head_piv": head_piv,
        "head": head,
        "hand_L": hands["L"],
        "hand_R": hands["R"],
        "arm_piv_L": arm_pivs["L"],
        "arm_piv_R": arm_pivs["R"],
        "loc": loc,
        "yaw_deg": yaw_deg,
        "head_top_z": loc[2] + 1.58,
    }


# ---------------------- Live Background Crowd System ---------------------- #

def _dist_point_to_segment_2d(p: Tuple[float, float], a: Tuple[float, float], b: Tuple[float, float]) -> float:
    vx, vy = b[0] - a[0], b[1] - a[1]
    wx, wy = p[0] - a[0], p[1] - a[1]
    len2 = vx * vx + vy * vy
    if len2 < 1e-6:
        return math.hypot(wx, wy)
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / len2))
    proj_x, proj_y = a[0] + t * vx, a[1] + t * vy
    return math.hypot(p[0] - proj_x, p[1] - proj_y)


def _spawn_crowd_npc(
    col: Any,
    name: str,
    loc: Tuple[float, float, float],
    yaw_deg: float,
    scale: float,
    color_hex: str,
    face_path: str,
    num_frames: int,
    walk_dx: float = 0.0,
    phase: float = 0.0,
) -> Any:
    piv = bpy.data.objects.new(name, None)
    piv.location = loc
    piv.rotation_euler = (0.0, 0.0, math.radians(yaw_deg))
    piv.scale = (scale, scale, scale)
    col.objects.link(piv)

    head_m = make_material(f"{name}_hm", "#FFFFFF", "cartoon_diorama", "matte")
    body_m = make_material(f"{name}_bm", color_hex, "cartoon_diorama", "matte")
    ink_m = make_material(f"{name}_im", "#111318", "cartoon_diorama", "ink_black")

    body = _make_baked_ovoid(f"{name}_bd", rx=0.22, ry=0.19, rz=0.27, mat=body_m, taper_top=0.85, outline=0.010)
    body.location = (0.0, 0.0, 0.68)
    col.objects.link(body)
    body.parent = piv

    head = _make_baked_ovoid(f"{name}_hd", rx=0.27, ry=0.25, rz=0.31, mat=head_m, taper_top=0.92, outline=0.011)
    head.location = (0.0, 0.0, 1.18)
    col.objects.link(head)
    head.parent = piv

    f_mat = make_image_sequence_material(f"{name}_fm", face_path, frame_count=1, emission_strength=1.0, alpha_blend=True)
    fp = _make_face_patch(f"{name}_fp", f_mat, rx=0.277, ry=0.258, rz=0.315)
    col.objects.link(fp)
    fp.parent = head

    for sgn in (-1.0, 1.0):
        leg = _make_stick_limb(f"{name}_lg_{sgn}", [(sgn * 0.095, 0.0, 0.44), (sgn * 0.095, -0.04, 0.22), (sgn * 0.095, 0.0, 0.02)], 0.026, ink_m)
        col.objects.link(leg)
        leg.parent = piv
        arm = _make_stick_limb(f"{name}_ar_{sgn}", [(sgn * 0.20, 0.0, 0.78), (sgn * 0.26, -0.04, 0.62), (sgn * 0.25, -0.08, 0.46)], 0.024, ink_m)
        col.objects.link(arm)
        arm.parent = piv

    n_f = max(2, int(num_frames))
    for fr in (1, max(2, n_f // 2), n_f):
        frac = (fr - 1) / float(max(1, n_f - 1))
        bob_z = abs(math.sin(frac * math.pi * 4.0 + phase)) * (0.045 * scale)
        piv.location = (loc[0] + walk_dx * frac, loc[1], loc[2] + bob_z)
        piv.keyframe_insert("location", frame=fr)
    set_keyframe_interpolation(piv, "BEZIER", "AUTO_CLAMPED")
    return piv


def spawn_crowd(
    scene: Any,
    col: Any,
    env_name: str,
    crowd_count: int,
    faction_theme: str,
    hero_locs: List[Tuple[float, float, float]],
    cam_loc: Tuple[float, float, float],
    num_frames: int,
    seed: int = 707,
    crowd_face_paths: Optional[List[str]] = None,
) -> List[Any]:
    """Spawn live background cartoon egg-villagers clear of camera-to-hero sightlines."""
    if not HAS_BPY or not crowd_face_paths:
        return []
    rng = random.Random(seed)
    spawned: List[Any] = []

    theme_colors = {
        "red": ["#EF4444", "#F87171", "#DC2626"],
        "green": ["#22C55E", "#4ADE80", "#16A34A"],
        "orange": ["#F97316", "#FB923C", "#EA580C"],
        "cream": ["#F59E0B", "#FBBF24", "#D97706"],
        "blue": ["#3B82F6", "#60A5FA", "#2563EB"],
        "mixed": ["#EF4444", "#22C55E", "#3B82F6", "#F97316", "#FACC15"],
    }.get(faction_theme or "mixed", ["#EF4444", "#22C55E", "#3B82F6", "#F97316"])

    if env_name == "multi_town_aerial":
        quads = [
            ("red", (-2.15, -0.65), "#EF4444"),
            ("green", (2.15, -0.65), "#22C55E"),
            ("orange", (-2.15, 3.45), "#F97316"),
            ("blue", (2.15, 3.45), "#3B82F6"),
        ]
        idx = 0
        for qk, (qx, qy), qcol in quads:
            for ci, (dx, dy, yaw, wdx) in enumerate([(-0.14, -0.08, -12.0, 0.28), (0.18, 0.16, 18.0, -0.24), (0.0, -0.50, 0.0, 0.22)]):
                if idx >= max(4, crowd_count):
                    break
                npc = _spawn_crowd_npc(
                    col,
                    f"Crowd_mt_{qk}_{ci}",
                    (qx + dx, qy + dy, 0.02),
                    yaw,
                    scale=0.46,
                    color_hex=qcol,
                    face_path=crowd_face_paths[idx % len(crowd_face_paths)],
                    num_frames=num_frames,
                    walk_dx=wdx,
                    phase=idx * 0.9,
                )
                spawned.append(npc)
                idx += 1
        return spawned

    if crowd_count <= 0:
        return []

    if env_name == "stage_pitch":
        cands = [
            (-1.25, -1.65, 0.0, 180.0, 0.0),
            (-0.45, -1.65, 0.0, 180.0, 0.0),
            (0.45, -1.65, 0.0, 180.0, 0.0),
            (1.25, -1.65, 0.0, 180.0, 0.0),
        ]
    else:
        # Calibrated town_diorama sidewalk & background plaza spots (away from foreground heroes)
        cands = [
            (-1.85, 1.35, 0.04, -24.0, 0.28),
            (1.90, 1.45, 0.04, 24.0, -0.28),
            (-1.75, 2.75, 0.04, -15.0, 0.22),
            (1.75, 2.85, 0.04, 15.0, -0.22),
            (-0.95, 3.65, 0.0, -10.0, 0.35),
            (0.95, 3.85, 0.0, 12.0, -0.35),
            (-2.35, 0.45, 0.04, -35.0, 0.18),
            (2.35, 0.45, 0.04, 35.0, -0.18),
            (0.0, 4.45, 0.0, 5.0, 0.30),
            (-1.35, 4.95, 0.0, -20.0, 0.25),
        ]

    placed: List[Tuple[float, float]] = []
    cam_2d = (cam_loc[0], cam_loc[1])
    for cx, cy, cz, yaw, wdx in cands:
        if len(spawned) >= min(10, int(crowd_count)):
            break
        pt = (cx, cy)
        # Keep clear of hero actors and camera-to-hero sightlines
        if any(math.hypot(cx - h[0], cy - h[1]) < 1.30 for h in hero_locs):
            continue
        if any(_dist_point_to_segment_2d(pt, cam_2d, (h[0], h[1])) < 0.85 for h in hero_locs):
            continue
        if any(math.hypot(cx - px, cy - py) < 0.82 for px, py in placed):
            continue

        placed.append(pt)
        i = len(spawned)
        npc = _spawn_crowd_npc(
            col,
            f"Crowd_{i}",
            (cx, cy, cz),
            yaw + rng.uniform(-8.0, 8.0),
            scale=0.84,
            color_hex=theme_colors[i % len(theme_colors)],
            face_path=crowd_face_paths[i % len(crowd_face_paths)],
            num_frames=num_frames,
            walk_dx=wdx,
            phase=i * 1.1,
        )
        spawned.append(npc)

    return spawned
