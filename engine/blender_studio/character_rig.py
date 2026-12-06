#!/usr/bin/env python3
"""
Procedural Pill-Stickman Character Rig & 2D Expressive Face Engine (v5.0).
- Pure-Python catalogs + Host-Python Pillow sprite/outfit generators (no bpy required).
- Blender-side articulated Pill-Stickman builder + speech-reactive acting & idle breathing.
"""
import hashlib
import math
import random
import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:
    from PIL import Image, ImageDraw  # type: ignore
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

try:
    import bpy  # type: ignore
    import bmesh  # type: ignore
    from mathutils import Euler, Vector  # type: ignore
    HAS_BPY = True
except ImportError:
    HAS_BPY = False

if HAS_BPY:
    from .materials import add_ink_outline, make_image_sequence_material, make_material
    from .blender_env import set_keyframe_interpolation


POSES = (
    "stand_idle",
    "talk_gesturing",
    "point_up",
    "arms_raised_celebrate",
    "sit_desk_lean",
    "sit_curb_sad",
    "hands_on_head_panic",
    "window_peek",
    "pull_lever",
    "hold_megaphone",
)

EXPRESSIONS = (
    "neutral",
    "smug",
    "shocked",
    "angry",
    "happy",
    "worried",
    "deadpan",
    "manic_grin",
    "sad_curb",
)

HAIR_STYLES = (
    "short_neat",
    "spiky",
    "side_part",
    "curly_top",
    "hooded_none",
    "bald",
    "bob",
)

OUTFIT_STYLES = (
    "knit_sweater",
    "hoodie",
    "shirt_tie",
    "hivis_vest",
    "flannel",
    "mystery_hood",
    "tshirt",
)

ACCESSORIES = (
    "headphones",
    "hard_hat",
    "beanie",
    "glasses",
    "megaphone",
    "lanyard_badge",
    "hood_shadow",
    "smartphone",
)


def _hex_rgb(h: str, default: Tuple[int, int, int] = (80, 120, 200)) -> Tuple[int, int, int]:
    s = (h or "").strip().lstrip("#")
    if len(s) != 6:
        return default
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def _clamp_rgb(rgb: Tuple[int, int, int], mult: float) -> Tuple[int, int, int]:
    return tuple(max(0, min(255, int(c * mult))) for c in rgb)  # type: ignore


def render_face_sprite(
    expr: str = "neutral",
    mouth_state: str = "closed",
    blink: bool = False,
    sweat_drop: bool = False,
    gaze_xy: Tuple[float, float] = (0.0, 0.0),
    hood_shadow: bool = False,
) -> "Image.Image":
    """Render 512x512 RGBA transparent 2D cartoon face decal (supersampled 2x)."""
    if not HAS_PIL:
        raise RuntimeError("Pillow is required to render face sprites")
    sz = 1024
    img = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    if hood_shadow:
        # Mysterious shadowed face with faint glowing/blank eyes option
        d.ellipse([240, 200, 784, 820], fill=(12, 14, 20, 235))
        if expr == "shocked" or expr == "manic_grin":
            d.ellipse([360, 420, 430, 470], fill=(248, 250, 252, 240))
            d.ellipse([594, 420, 664, 470], fill=(248, 250, 252, 240))
        return img.resize((512, 512), Image.Resampling.LANCZOS)

    ink = (18, 20, 24, 255)
    white = (255, 255, 255, 255)
    tongue = (225, 85, 95, 255)
    mouth_fill = (35, 16, 22, 255)

    gx = max(-20, min(20, int(gaze_xy[0] * 20)))
    gy = max(-16, min(16, int(gaze_xy[1] * 16)))

    # Bold, expressive top-channel cartoon eye/mouth proportions
    lx, rx, ey = 342, 682, 418
    eye_rx = 72
    eye_ry = 82 if expr in ("shocked", "worried") else (62 if expr == "smug" else 72)

    for cx in (lx, rx):
        if blink or expr == "happy":
            arc_y = ey + 14
            if expr == "happy" and not blink:
                d.arc([cx - 66, arc_y - 46, cx + 66, arc_y + 34], start=195, end=345, fill=ink, width=24)
            else:
                d.line([cx - 66, arc_y, cx + 66, arc_y + 2], fill=ink, width=22)
        elif expr == "sad_curb":
            d.arc([cx - 60, ey - 14, cx + 60, ey + 44], start=15, end=165, fill=ink, width=20)
        else:
            d.ellipse([cx - eye_rx, ey - eye_ry, cx + eye_rx, ey + eye_ry], fill=white, outline=ink, width=16)
            if expr == "smug" or expr == "deadpan":
                d.rectangle([cx - eye_rx - 6, ey - eye_ry - 8, cx + eye_rx + 6, ey - 12], fill=(0, 0, 0, 0))
                d.line([cx - eye_rx - 2, ey - 12, cx + eye_rx + 2, ey - 12], fill=ink, width=20)
            p_r = 22 if expr == "shocked" else 31
            d.ellipse([cx + gx - p_r, ey + gy - p_r + 6, cx + gx + p_r, ey + gy + p_r + 6], fill=ink)
            d.ellipse([cx + gx - 8, ey + gy - 10, cx + gx + 10, ey + gy + 8], fill=white)

    # Bold eyebrows
    if expr == "angry":
        d.line([lx - 74, ey - 124, lx + 64, ey - 82], fill=ink, width=26)
        d.line([rx - 64, ey - 82, rx + 74, ey - 124], fill=ink, width=26)
    elif expr in ("worried", "sad_curb"):
        d.line([lx - 72, ey - 80, lx + 64, ey - 122], fill=ink, width=24)
        d.line([rx - 64, ey - 122, rx + 72, ey - 80], fill=ink, width=24)
    elif expr == "smug":
        d.arc([lx - 70, ey - 142, lx + 66, ey - 74], start=195, end=340, fill=ink, width=24)
        d.line([rx - 64, ey - 96, rx + 70, ey - 104], fill=ink, width=24)
    elif expr == "shocked":
        d.arc([lx - 72, ey - 165, lx + 72, ey - 86], start=190, end=350, fill=ink, width=24)
        d.arc([rx - 72, ey - 165, rx + 72, ey - 86], start=190, end=350, fill=ink, width=24)
    elif expr != "happy":
        d.line([lx - 66, ey - 110, lx + 62, ey - 110], fill=ink, width=22)
        d.line([rx - 62, ey - 110, rx + 66, ey - 110], fill=ink, width=22)

    # Expressive oversized comic mouth centered at x=512, y=675
    mx, my = 512, 678
    if mouth_state == "open":
        mw = 124 if expr in ("shocked", "angry", "manic_grin") else 98
        mh = 90 if expr == "shocked" else 68
        d.rounded_rectangle([mx - mw, my - mh // 2, mx + mw, my + mh], radius=36, fill=mouth_fill, outline=ink, width=18)
        d.pieslice([mx - mw // 2, my + 8, mx + mw // 2, my + mh], start=180, end=360, fill=tongue)
        if expr in ("happy", "manic_grin", "angry"):
            d.rectangle([mx - mw + 18, my - mh // 2 + 12, mx + mw - 18, my - mh // 2 + 34], fill=white)
    elif mouth_state == "half":
        mw = 88
        mh = 42
        d.rounded_rectangle([mx - mw, my - mh // 2, mx + mw, my + mh], radius=22, fill=mouth_fill, outline=ink, width=16)
        if expr in ("happy", "smug", "manic_grin"):
            d.rectangle([mx - mw + 14, my - mh // 2 + 8, mx + mw - 14, my - mh // 2 + 22], fill=white)
    else:
        if expr in ("happy", "smug", "manic_grin"):
            if expr == "manic_grin":
                d.chord([mx - 134, my - 74, mx + 134, my + 74], start=0, end=180, fill=white, outline=ink, width=20)
            elif expr == "smug":
                d.arc([mx - 86, my - 34, mx + 98, my + 34], start=10, end=155, fill=ink, width=24)
            else:
                d.arc([mx - 102, my - 46, mx + 102, my + 46], start=12, end=168, fill=ink, width=24)
        elif expr in ("worried", "sad_curb", "angry"):
            d.arc([mx - 96, my - 12, mx + 96, my + 78], start=195, end=345, fill=ink, width=24)
        elif expr == "shocked":
            d.ellipse([mx - 48, my - 42, mx + 48, my + 52], fill=mouth_fill, outline=ink, width=20)
        else:
            d.line([mx - 76, my + 6, mx + 76, my + 6], fill=ink, width=22)

    if sweat_drop:
        sdx, sdy = 824, 275
        d.polygon([(sdx, sdy - 82), (sdx - 50, sdy + 18), (sdx + 50, sdy + 18)], fill=(56, 189, 248, 255))
        d.ellipse([sdx - 50, sdy - 14, sdx + 50, sdy + 74], fill=(56, 189, 248, 255))
        d.arc([sdx - 50, sdy - 18, sdx + 50, sdy + 74], start=0, end=180, fill=ink, width=14)
        d.line([(sdx, sdy - 82), (sdx - 50, sdy + 18)], fill=ink, width=14)
        d.line([(sdx, sdy - 82), (sdx + 50, sdy + 18)], fill=ink, width=14)
        d.ellipse([sdx - 22, sdy + 12, sdx - 4, sdy + 36], fill=(224, 242, 254, 255))

    return img.resize((512, 512), Image.Resampling.LANCZOS)


def generate_actor_face_sequence(
    actor_spec: Dict[str, Any],
    cast_spec: Dict[str, Any],
    envelope_slice: List[float],
    num_frames: int,
    out_dir: Path,
    seed: int,
    precheck_only: bool = False,
) -> Dict[str, Any]:
    """Generate cached 512x512 RGBA PNG sequence for lip-flap + seeded blinking."""
    if not HAS_PIL:
        raise RuntimeError("Pillow required in host Python for generate_actor_face_sequence")
    out_dir.mkdir(parents=True, exist_ok=True)
    expr = str(actor_spec.get("expr", "neutral"))
    sweat = bool(actor_spec.get("sweat_drop", False))
    speaking = bool(actor_spec.get("speaking", False))
    hood_shadow = "hood_shadow" in (cast_spec.get("accessories") or []) or cast_spec.get("outfit_style") == "mystery_hood"
    look_at = str(actor_spec.get("look_at", "camera"))
    gaze = (0.4, 0.0) if "right" in look_at else ((-0.4, 0.0) if "left" in look_at else (0.0, 0.0))

    if precheck_only:
        ms = "open" if speaking else "closed"
        img = render_face_sprite(expr, ms, False, sweat, gaze, hood_shadow=hood_shadow)
        p = out_dir / "face_0001.png"
        img.save(p, format="PNG", optimize=False)
        return {"first_frame": str(p.resolve()), "frame_count": 1}

    rng = random.Random(seed)
    blink_frames = set()
    next_blink = rng.randint(25, 70)
    while next_blink < num_frames:
        blink_frames.update({next_blink, next_blink + 1, next_blink + 2})
        next_blink += rng.randint(75, 118)

    variant_cache: Dict[Tuple[str, bool], Path] = {}
    for f_idx in range(1, num_frames + 1):
        env_val = envelope_slice[min(f_idx - 1, len(envelope_slice) - 1)] if envelope_slice else 0.0
        if speaking:
            if env_val >= 0.42:
                ms = "open"
            elif env_val >= 0.14:
                ms = "half"
            else:
                ms = "closed"
        else:
            ms = "closed"
        is_blink = f_idx in blink_frames
        key = (ms, is_blink)
        out_p = out_dir / f"face_{f_idx:04d}.png"
        if key not in variant_cache:
            spr = render_face_sprite(expr, ms, is_blink, sweat, gaze, hood_shadow=hood_shadow)
            spr.save(out_p, format="PNG", optimize=False)
            variant_cache[key] = out_p
        else:
            shutil.copyfile(variant_cache[key], out_p)

    return {"first_frame": str((out_dir / "face_0001.png").resolve()), "frame_count": int(num_frames)}


def generate_outfit_texture(cast_spec: Dict[str, Any], out_path: Path) -> str:
    """Generate clean procedural 512x512 clothing texture matching top channel pill-stickman style."""
    if not HAS_PIL:
        raise RuntimeError("Pillow required for generate_outfit_texture")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    style = str(cast_spec.get("outfit_style", "hoodie"))
    base = _hex_rgb(cast_spec.get("outfit_color", "#4B5563"))
    acc = _hex_rgb(cast_spec.get("accent_color", "#FACC15"))
    dark = _clamp_rgb(base, 0.72)
    light = _clamp_rgb(base, 1.22)

    img = Image.new("RGB", (512, 512), base)
    d = ImageDraw.Draw(img)

    if style == "knit_sweater":
        for y in range(0, 512, 18):
            for x in range(0, 512, 24):
                d.arc([x, y, x + 20, y + 14], 0, 180, fill=dark, width=3)
        # Collar rib at top
        d.rectangle([0, 0, 512, 58], fill=dark)
    elif style == "hoodie":
        # Center kangaroo pocket + crisp white drawstrings (front UV around x=256)
        d.rounded_rectangle([168, 310, 344, 430], radius=24, fill=dark, outline=_clamp_rgb(base, 0.45), width=4)
        d.line([232, 40, 224, 210], fill=(244, 244, 245), width=9)
        d.line([280, 40, 288, 210], fill=(244, 244, 245), width=9)
        d.ellipse([216, 206, 232, 224], fill=acc)
        d.ellipse([280, 206, 296, 224], fill=acc)
    elif style == "shirt_tie":
        # White/light shirt collar + bold tie + ID badge
        d.polygon([(190, 0), (256, 86), (322, 0)], fill=(248, 250, 252))
        d.polygon([(242, 72), (270, 72), (278, 330), (256, 370), (234, 330)], fill=acc, outline=(18, 20, 24), width=4)
        # Pocket badge
        d.rounded_rectangle([305, 160, 360, 232], radius=8, fill=(248, 250, 252), outline=(18, 20, 24), width=3)
        d.rectangle([315, 174, 350, 196], fill=acc)
    elif style == "hivis_vest":
        img = Image.new("RGB", (512, 512), (234, 179, 8))
        d = ImageDraw.Draw(img)
        d.rectangle([0, 145, 512, 188], fill=(226, 232, 240))
        d.rectangle([0, 310, 512, 354], fill=(226, 232, 240))
        d.line([256, 0, 256, 512], fill=(30, 41, 59), width=6)
    elif style == "flannel":
        for x in range(0, 512, 48):
            d.rectangle([x, 0, x + 22, 512], fill=dark)
        for y in range(0, 512, 48):
            d.rectangle([0, y, 512, y + 18], fill=acc)
        d.line([256, 0, 256, 512], fill=(24, 24, 27), width=4)
    elif style == "mystery_hood":
        img = Image.new("RGB", (512, 512), (24, 24, 30))
        d = ImageDraw.Draw(img)
        d.line([256, 40, 256, 480], fill=(12, 12, 16), width=8)
    else:
        # Clean tshirt collar trim
        d.arc([190, -25, 322, 55], 0, 180, fill=light, width=10)

    img.save(out_path, format="PNG", optimize=False)
    return str(out_path.resolve())


# ---------------------- Blender 3D Character Builder ---------------------- #

POSE_PRESETS: Dict[str, Dict[str, Tuple[float, float, float]]] = {
    # Rotations in degrees (Euler XYZ) for shoulders, elbows, hips, torso, head
    "stand_idle": {
        "torso": (0, 0, 0),
        "head": (0, 0, 0),
        "l_sh": (10, 0, 16),
        "l_el": (-18, 0, 0),
        "r_sh": (10, 0, -16),
        "r_el": (-18, 0, 0),
        "l_hip": (0, 0, 4),
        "r_hip": (0, 0, -4),
    },
    "talk_gesturing": {
        "torso": (3, 0, 0),
        "head": (-3, 0, 4),
        "l_sh": (22, 0, 24),
        "l_el": (-68, 0, -12),
        "r_sh": (34, 0, -26),
        "r_el": (-82, 0, 14),
        "l_hip": (0, 0, 5),
        "r_hip": (0, 0, -5),
    },
    "point_up": {
        "torso": (2, 0, -6),
        "head": (-6, 0, 4),
        "l_sh": (12, 0, 18),
        "l_el": (-25, 0, 0),
        "r_sh": (118, -14, -10),
        "r_el": (-35, 0, 0),
        "l_hip": (0, 0, 4),
        "r_hip": (0, 0, -4),
    },
    "arms_raised_celebrate": {
        "torso": (-5, 0, 0),
        "head": (-10, 0, 0),
        "l_sh": (138, 12, 26),
        "l_el": (-32, 0, 0),
        "r_sh": (138, -12, -26),
        "r_el": (-32, 0, 0),
        "l_hip": (-6, 0, 6),
        "r_hip": (-6, 0, -6),
    },
    "sit_desk_lean": {
        "torso": (14, 0, 0),
        "head": (-10, 0, 0),
        "l_sh": (52, 0, 18),
        "l_el": (-68, 0, -16),
        "r_sh": (52, 0, -18),
        "r_el": (-68, 0, 16),
        "l_hip": (82, 0, 8),
        "r_hip": (82, 0, -8),
    },
    "sit_curb_sad": {
        "torso": (22, 0, 0),
        "head": (18, 0, 0),
        "l_sh": (44, 0, 10),
        "l_el": (-78, 0, -18),
        "r_sh": (44, 0, -10),
        "r_el": (-78, 0, 18),
        "l_hip": (82, 0, 10),
        "r_hip": (82, 0, -10),
    },
    "hands_on_head_panic": {
        "torso": (-4, 0, 0),
        "head": (-8, 0, 0),
        "l_sh": (132, -32, -8),
        "l_el": (-118, 0, 26),
        "r_sh": (132, 32, 8),
        "r_el": (-118, 0, -26),
        "l_hip": (0, 0, 6),
        "r_hip": (0, 0, -6),
    },
    "window_peek": {
        "torso": (12, 0, -14),
        "head": (-4, 0, 16),
        "l_sh": (46, 0, 24),
        "l_el": (-65, 0, 0),
        "r_sh": (14, 0, -18),
        "r_el": (-25, 0, 0),
        "l_hip": (0, 0, 4),
        "r_hip": (0, 0, -4),
    },
    "pull_lever": {
        "torso": (14, 0, -16),
        "head": (-4, 0, 12),
        "l_sh": (20, 0, 24),
        "l_el": (-30, 0, 0),
        "r_sh": (78, -12, -14),
        "r_el": (-42, 0, 0),
        "l_hip": (8, 0, 8),
        "r_hip": (-12, 0, -8),
    },
    "hold_megaphone": {
        "torso": (6, 0, 0),
        "head": (-6, 0, 0),
        "l_sh": (12, 0, 18),
        "l_el": (-22, 0, 0),
        "r_sh": (76, -18, -16),
        "r_el": (-102, 0, 18),
        "l_hip": (0, 0, 5),
        "r_hip": (0, 0, -5),
    },
}


def _deg(t: Tuple[float, float, float]) -> Tuple[float, float, float]:
    return (math.radians(t[0]), math.radians(t[1]), math.radians(t[2]))


def _link_obj(col: Any, obj: Any, parent: Optional[Any] = None) -> Any:
    col.objects.link(obj)
    if parent is not None:
        obj.parent = parent
    return obj


def _make_capsule_mesh(name: str, radius: float, height: float, mat: Any, outline: bool = True) -> Any:
    mesh = bpy.data.meshes.new(name + "_mesh")
    bm = bmesh.new()
    # Build smooth capsule centered around local Z=[0..height] or centered
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=14, radius=radius)
    half_cyl = max(0.02, (height - 2 * radius) * 0.5)
    for v in bm.verts:
        if v.co.z > 0.0:
            v.co.z += half_cyl
        else:
            v.co.z -= half_cyl
    bm.to_mesh(mesh)
    bm.free()
    # Add clean cylindrical front-facing UVs so outfit textures map clearly onto -Y front
    uv_layer = mesh.uv_layers.new(name="UVMap")
    min_z = min((v.co.z for v in mesh.vertices), default=-0.3)
    max_z = max((v.co.z for v in mesh.vertices), default=0.3)
    span_z = max(0.01, max_z - min_z)
    for poly in mesh.polygons:
        for li in poly.loop_indices:
            co = mesh.vertices[mesh.loops[li].vertex_index].co
            ang = math.atan2(co.x, -co.y)  # 0 straight front (-Y)
            u = 0.5 + (ang / math.pi) * 0.5
            v = (co.z - min_z) / span_z
            uv_layer.data[li].uv = (u, v)
    for poly in mesh.polygons:
        poly.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    if outline:
        add_ink_outline(obj, thickness=0.014)
    return obj


def _make_limb_tube(name: str, length: float, radius: float, mat: Any, outline: bool = True) -> Any:
    """Smooth rounded capsule limb extending along -Z from pivot (0,0,0) to (0,0,-length)."""
    mesh = bpy.data.meshes.new(name + "_mesh")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=10, radius=radius)
    half_c = max(0.02, (length - 2.0 * radius) * 0.5)
    for v in bm.verts:
        if v.co.z > 0.0:
            v.co.z += half_c
        else:
            v.co.z -= half_c
        v.co.z -= length * 0.5
    bm.to_mesh(mesh)
    bm.free()
    for poly in mesh.polygons:
        poly.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    if outline:
        add_ink_outline(obj, thickness=0.008)
    return obj


def _make_curved_face_patch(name: str, mat: Any, rx: float = 0.264, rz: float = 0.246) -> Any:
    """Curved spherical front decal patch facing -Y, zero z-fighting with oval head."""
    mesh = bpy.data.meshes.new(name + "_mesh")
    bm = bmesh.new()
    nx, nz = 12, 10
    verts_grid: List[List[Any]] = []
    max_az = math.radians(46.0)
    max_el = math.radians(42.0)
    for j in range(nz + 1):
        row = []
        v_frac = j / nz
        el = -max_el + 2.0 * max_el * v_frac
        for i in range(nx + 1):
            u_frac = i / nx
            az = -max_az + 2.0 * max_az * u_frac
            x = rx * math.cos(el) * math.sin(az)
            y = -rx * 0.94 * math.cos(el) * math.cos(az)
            z = rz * math.sin(el)
            row.append(bm.verts.new((x, y, z)))
        verts_grid.append(row)
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for j in range(nz):
        for i in range(nx):
            f = bm.faces.new((
                verts_grid[j][i],
                verts_grid[j][i + 1],
                verts_grid[j + 1][i + 1],
                verts_grid[j + 1][i],
            ))
            f.smooth = True
            uvs = [
                (i / nx, j / nz),
                ((i + 1) / nx, j / nz),
                ((i + 1) / nx, (j + 1) / nz),
                (i / nx, (j + 1) / nz),
            ]
            for loop, uv in zip(f.loops, uvs):
                loop[uv_layer].uv = uv
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    return obj


def _add_hair(col: Any, head_obj: Any, hair_style: str, hair_mat: Any, render_style: str) -> None:
    if hair_style in ("bald", "hooded_none"):
        return
    if hair_style == "short_neat":
        cap = _make_capsule_mesh(head_obj.name + "_hair", 0.258, 0.30, hair_mat)
        cap.scale = (1.03, 0.98, 0.56)
        cap.location = (0.0, 0.04, 0.13)
        _link_obj(col, cap, head_obj)
    elif hair_style == "side_part":
        cap = _make_capsule_mesh(head_obj.name + "_hair", 0.26, 0.32, hair_mat)
        cap.scale = (1.05, 1.0, 0.58)
        cap.location = (-0.02, 0.03, 0.13)
        cap.rotation_euler = (0.12, 0.14, 0.0)
        _link_obj(col, cap, head_obj)
    elif hair_style == "spiky":
        cap = _make_capsule_mesh(head_obj.name + "_hair_base", 0.24, 0.28, hair_mat)
        cap.scale = (1.0, 0.95, 0.52)
        cap.location = (0.0, 0.03, 0.13)
        _link_obj(col, cap, head_obj)
        for idx, (px, py, pz, rx, ry) in enumerate([
            (-0.11, -0.02, 0.27, -0.25, -0.35),
            (0.0, -0.04, 0.30, -0.35, 0.0),
            (0.11, -0.01, 0.27, -0.25, 0.35),
            (-0.07, 0.08, 0.26, 0.25, -0.2),
            (0.08, 0.08, 0.26, 0.25, 0.2),
        ]):
            mesh = bpy.data.meshes.new(f"{head_obj.name}_spk{idx}")
            bm = bmesh.new()
            bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.075, radius2=0.008, depth=0.18)
            bm.to_mesh(mesh)
            bm.free()
            sp = bpy.data.objects.new(f"{head_obj.name}_spk{idx}", mesh)
            sp.data.materials.append(hair_mat)
            add_ink_outline(sp, 0.011)
            sp.location = (px, py, pz)
            sp.rotation_euler = (rx, ry, 0.0)
            _link_obj(col, sp, head_obj)
    elif hair_style == "curly_top":
        for idx, (px, py, pz, r) in enumerate([
            (-0.12, -0.02, 0.20, 0.11),
            (0.0, -0.04, 0.23, 0.13),
            (0.12, -0.02, 0.20, 0.11),
            (-0.10, 0.10, 0.19, 0.11),
            (0.10, 0.10, 0.19, 0.11),
            (0.0, 0.14, 0.18, 0.12),
        ]):
            pu = _make_capsule_mesh(f"{head_obj.name}_curl{idx}", r, r * 2.0, hair_mat)
            pu.location = (px, py, pz)
            _link_obj(col, pu, head_obj)
    elif hair_style == "bob":
        cap = _make_capsule_mesh(head_obj.name + "_hair_bob", 0.275, 0.42, hair_mat)
        cap.scale = (1.06, 0.96, 0.85)
        cap.location = (0.0, 0.06, 0.04)
        _link_obj(col, cap, head_obj)


def _add_accessories(
    col: Any,
    root: Any,
    head: Any,
    torso: Any,
    r_hand: Any,
    accessories: List[str],
    render_style: str,
    accent_hex: str,
) -> None:
    dark_m = make_material(f"{root.name}_acc_dark", "#1E293B", render_style, "brushed_metal", 0.35, 0.4)
    acc_m = make_material(f"{root.name}_acc_pop", accent_hex or "#FACC15", render_style, "matte", 0.45)

    for acc in accessories:
        if acc == "headphones":
            band = bpy.data.objects.new(f"{root.name}_hp_band", bpy.data.meshes.new(f"{root.name}_hp_band_m"))
            bm = bmesh.new()
            for i in range(13):
                t = i / 12.0
                ang = math.radians(-82 + 164 * t)
                v = bm.verts.new((0.275 * math.sin(ang), 0.0, 0.275 * math.cos(ang) + 0.02))
                if i > 0:
                    bm.edges.new((bm.verts[-2], v))
            bm.to_mesh(band.data)
            bm.free()
            # Use clean curve/cylinder cups + headband
            cup_l = _make_capsule_mesh(f"{root.name}_hp_L", 0.075, 0.15, acc_m)
            cup_l.scale = (0.55, 1.0, 1.0)
            cup_l.location = (-0.27, 0.0, 0.0)
            _link_obj(col, cup_l, head)
            cup_r = _make_capsule_mesh(f"{root.name}_hp_R", 0.075, 0.15, acc_m)
            cup_r.scale = (0.55, 1.0, 1.0)
            cup_r.location = (0.27, 0.0, 0.0)
            _link_obj(col, cup_r, head)
            arc = _make_capsule_mesh(f"{root.name}_hp_arc", 0.27, 0.56, dark_m)
            arc.scale = (1.02, 0.18, 0.55)
            arc.location = (0.0, 0.0, 0.14)
            _link_obj(col, arc, head)

        elif acc == "hard_hat":
            hat_m = make_material(f"{root.name}_hardhat_m", "#F59E0B", render_style, "matte", 0.3)
            dome = _make_capsule_mesh(f"{root.name}_hat_dome", 0.275, 0.36, hat_m)
            dome.scale = (1.06, 1.04, 0.60)
            dome.location = (0.0, 0.0, 0.15)
            _link_obj(col, dome, head)
            brim = _make_capsule_mesh(f"{root.name}_hat_brim", 0.26, 0.54, hat_m)
            brim.scale = (1.08, 1.25, 0.08)
            brim.location = (0.0, -0.06, 0.10)
            _link_obj(col, brim, head)

        elif acc == "beanie":
            bean_m = make_material(f"{root.name}_beanie_m", accent_hex or "#EF4444", render_style, "matte", 0.85)
            cap = _make_capsule_mesh(f"{root.name}_beanie", 0.268, 0.34, bean_m)
            cap.scale = (1.04, 1.02, 0.65)
            cap.location = (0.0, 0.01, 0.15)
            _link_obj(col, cap, head)

        elif acc == "glasses":
            # Slim transparent-look wire frames + bridge so expressive eyes remain 100% visible
            glass_lens = make_material(f"{root.name}_gl_clear", "#E0F2FE", render_style, "glass_pc")
            for side, gx in (("L", -0.095), ("R", 0.095)):
                lens_f = _make_capsule_mesh(f"{root.name}_gl_{side}", 0.068, 0.136, glass_lens, outline=False)
                lens_f.scale = (1.05, 0.12, 0.78)
                lens_f.location = (gx, -0.268, 0.035)
                _link_obj(col, lens_f, head)
                # Top brow bar rim only
                bar = _make_capsule_mesh(f"{root.name}_gl_bar_{side}", 0.012, 0.145, dark_m, outline=False)
                bar.rotation_euler = (0.0, math.radians(90), 0.0)
                bar.location = (gx, -0.272, 0.082)
                _link_obj(col, bar, head)

        elif acc == "megaphone":
            mega_m = make_material(f"{root.name}_mega_m", "#F97316", render_style, "matte", 0.35)
            mesh = bpy.data.meshes.new(f"{root.name}_mega_mesh")
            bm = bmesh.new()
            bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.045, radius2=0.14, depth=0.34)
            bm.to_mesh(mesh)
            bm.free()
            mg = bpy.data.objects.new(f"{root.name}_megaphone", mesh)
            mg.data.materials.append(mega_m)
            add_ink_outline(mg, 0.011)
            mg.location = (0.0, -0.15, -0.03)
            mg.rotation_euler = (math.radians(-85), 0.0, 0.0)
            _link_obj(col, mg, r_hand)

        elif acc == "smartphone":
            ph_m = make_material(f"{root.name}_phone_m", "#0F172A", render_style, "brushed_metal", 0.25)
            mesh = bpy.data.meshes.new(f"{root.name}_phone_mesh")
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1.0)
            bm.to_mesh(mesh)
            bm.free()
            ph = bpy.data.objects.new(f"{root.name}_phone", mesh)
            ph.data.materials.append(ph_m)
            add_ink_outline(ph, 0.009)
            ph.scale = (0.09, 0.018, 0.17)
            ph.location = (0.0, -0.06, -0.03)
            _link_obj(col, ph, r_hand)

        elif acc == "hood_shadow":
            hood_m = make_material(f"{root.name}_hood_m", "#111827", render_style, "matte", 0.85)
            hood = _make_capsule_mesh(f"{root.name}_hood", 0.30, 0.56, hood_m)
            hood.scale = (1.06, 1.06, 0.96)
            hood.location = (0.0, 0.04, 0.02)
            _link_obj(col, hood, head)


def build_character(
    actor_spec: Dict[str, Any],
    cast_spec: Dict[str, Any],
    slot_tf: Dict[str, Any],
    asset_paths: Dict[str, Any],
    envelope_slice: List[float],
    num_frames: int,
    render_style: str = "hybrid_textured",
    look_target_loc: Optional[Tuple[float, float, float]] = None,
    col: Optional[Any] = None,
) -> Any:
    """Build articulated Pill-Stickman in Blender and animate idle + speech acting."""
    if not HAS_BPY:
        raise RuntimeError("build_character must run inside Blender")
    scene = bpy.context.scene
    target_col = col or scene.collection
    aid = str(actor_spec["id"])
    pose_name = str(actor_spec.get("pose", "stand_idle"))
    pose = POSE_PRESETS.get(pose_name, POSE_PRESETS["stand_idle"])
    speaking = bool(actor_spec.get("speaking", False))

    base_loc = list(slot_tf.get("loc", [0.0, 0.0, 0.0]))
    off = actor_spec.get("offset") or [0.0, 0.0, 0.0]
    loc = (base_loc[0] + float(off[0]), base_loc[1] + float(off[1]), base_loc[2] + float(off[2]))
    yaw_deg = float(slot_tf.get("rot_z_deg", 0.0))

    if look_target_loc is not None:
        dx = look_target_loc[0] - loc[0]
        dy = look_target_loc[1] - loc[1]
        if abs(dx) > 1e-3 or abs(dy) > 1e-3:
            # Actor front faces -Y; yaw=0 -> -Y
            yaw_deg = math.degrees(math.atan2(dx, -dy))

    root = bpy.data.objects.new(f"Actor_{aid}", None)
    root.location = loc
    root.rotation_euler = (0.0, 0.0, math.radians(yaw_deg))
    _link_obj(target_col, root)

    skin_hex = cast_spec.get("skin", "#FAD6B8")
    hair_hex = cast_spec.get("hair_color", "#2B2118")
    out_hex = cast_spec.get("outfit_color", "#4B5563")
    acc_hex = cast_spec.get("accent_color", "#FACC15")

    skin_m = make_material(f"{aid}_skin", skin_hex, render_style, "matte", 0.65, emission_strength=0.07)
    hair_m = make_material(f"{aid}_hair", hair_hex, render_style, "matte", 0.72)
    outfit_tex = asset_paths.get("outfit_tex")
    torso_m = make_material(f"{aid}_torso_m", out_hex, render_style, "matte", 0.75, texture_path=outfit_tex)
    pants_m = make_material(f"{aid}_pants_m", "#3B4A62", render_style, "matte", 0.78)
    shoe_m = make_material(f"{aid}_shoe_m", "#111827", render_style, "matte", 0.45)

    # Hip / Sit vertical offset
    is_sitting = pose_name in ("sit_desk_lean", "sit_curb_sad")
    hip_z = 0.46 if is_sitting else 0.72
    hips = bpy.data.objects.new(f"{aid}_hips", None)
    hips.location = (0.0, 0.0, hip_z)
    _link_obj(target_col, hips, root)

    # Torso (centered at +0.29 above hips -> 0.72 + 0.29 = 1.01m)
    torso = _make_capsule_mesh(f"{aid}_torso", 0.195, 0.60, torso_m)
    torso.scale = (1.0, 0.78, 1.0)
    torso.location = (0.0, 0.0, 0.29)
    torso.rotation_euler = _deg(pose["torso"])
    _link_obj(target_col, torso, hips)

    # Head pivot on top of torso
    head_piv = bpy.data.objects.new(f"{aid}_head_piv", None)
    head_piv.location = (0.0, 0.0, 0.34)
    head_piv.rotation_euler = _deg(pose["head"])
    _link_obj(target_col, head_piv, torso)

    head = _make_capsule_mesh(f"{aid}_head", 0.242, 0.484, skin_m)
    head.scale = (1.06, 0.96, 1.02)
    head.location = (0.0, 0.0, 0.16)
    _link_obj(target_col, head, head_piv)

    # Animated 2D Expressive Face Patch on Head Front (-Y)
    face_info = asset_paths["face_seq"]
    face_mat = make_image_sequence_material(
        f"{aid}_face_m",
        face_info["first_frame"],
        frame_count=int(face_info["frame_count"]),
        emission_strength=1.0,
        alpha_blend=True,
    )
    face_patch = _make_curved_face_patch(f"{aid}_face", face_mat, rx=0.264, rz=0.246)
    face_patch.location = (0.0, -0.004, 0.0)
    _link_obj(target_col, face_patch, head)

    _add_hair(target_col, head, str(cast_spec.get("hair_style", "short_neat")), hair_m, render_style)

    # Legs + Shoes
    for side, hx, hip_rot_key in (("L", -0.105, "l_hip"), ("R", 0.105, "r_hip")):
        hip_piv = bpy.data.objects.new(f"{aid}_hip_{side}", None)
        hip_piv.location = (hx, 0.0, -0.02)
        hip_piv.rotation_euler = _deg(pose[hip_rot_key])
        _link_obj(target_col, hip_piv, hips)

        thigh_len = 0.35 if is_sitting else 0.34
        thigh = _make_limb_tube(f"{aid}_thigh_{side}", thigh_len, 0.068, pants_m)
        _link_obj(target_col, thigh, hip_piv)

        knee_piv = bpy.data.objects.new(f"{aid}_knee_{side}", None)
        knee_piv.location = (0.0, 0.0, -thigh_len)
        knee_piv.rotation_euler = _deg((-78, 0, 0)) if is_sitting else (0.0, 0.0, 0.0)
        _link_obj(target_col, knee_piv, hip_piv)

        shin_len = 0.34
        shin = _make_limb_tube(f"{aid}_shin_{side}", shin_len, 0.056, pants_m)
        _link_obj(target_col, shin, knee_piv)

        shoe = _make_capsule_mesh(f"{aid}_shoe_{side}", 0.065, 0.19, shoe_m)
        shoe.rotation_euler = (math.radians(90), 0.0, 0.0)
        shoe.scale = (0.85, 0.68, 1.0)
        shoe.location = (0.0, -0.05, -shin_len - 0.015)
        _link_obj(target_col, shoe, knee_piv)

    # Arms + Hands
    hands: Dict[str, Any] = {}
    shoulder_pivs: Dict[str, Any] = {}
    elbow_pivs: Dict[str, Any] = {}
    for side, sx, sh_key, el_key in (("L", -0.235, "l_sh", "l_el"), ("R", 0.235, "r_sh", "r_el")):
        sh_piv = bpy.data.objects.new(f"{aid}_sh_{side}", None)
        sh_piv.location = (sx, 0.0, 0.21)
        sh_piv.rotation_euler = _deg(pose[sh_key])
        _link_obj(target_col, sh_piv, torso)
        shoulder_pivs[side] = sh_piv

        upper = _make_limb_tube(f"{aid}_uarm_{side}", 0.26, 0.052, torso_m)
        _link_obj(target_col, upper, sh_piv)

        el_piv = bpy.data.objects.new(f"{aid}_el_{side}", None)
        el_piv.location = (0.0, 0.0, -0.25)
        el_piv.rotation_euler = _deg(pose[el_key])
        _link_obj(target_col, el_piv, sh_piv)
        elbow_pivs[side] = el_piv

        fore = _make_limb_tube(f"{aid}_farm_{side}", 0.24, 0.044, skin_m)
        _link_obj(target_col, fore, el_piv)

        hand = _make_capsule_mesh(f"{aid}_hand_{side}", 0.058, 0.116, skin_m)
        hand.location = (0.0, 0.0, -0.25)
        _link_obj(target_col, hand, el_piv)
        hands[side] = hand

    accs = list(cast_spec.get("accessories") or [])
    if pose_name == "hold_megaphone" and "megaphone" not in accs:
        accs.append("megaphone")
    _add_accessories(target_col, root, head, torso, hands["R"], accs, render_style, acc_hex)

    # Procedural Auto-Acting Animation: Idle breathing + speech-driven gestures!
    seed_off = sum(ord(c) for c in aid) * 0.37
    base_torso_rx, base_torso_ry, base_torso_rz = _deg(pose["torso"])
    base_head_rx, base_head_ry, base_head_rz = _deg(pose["head"])
    base_rel_x, base_rel_y, base_rel_z = _deg(pose["r_el"])
    base_lel_x, base_lel_y, base_lel_z = _deg(pose["l_el"])

    step = max(2, num_frames // 14)
    sample_frames = list(range(1, num_frames + 1, step))
    if num_frames not in sample_frames:
        sample_frames.append(num_frames)

    for fr in sample_frames:
        t = (fr - 1) / 30.0
        breath = math.sin(t * 2.6 + seed_off)
        torso.location = (0.0, 0.0, 0.29 + 0.012 * breath)
        torso.keyframe_insert("location", frame=fr)

        env_v = envelope_slice[min(fr - 1, len(envelope_slice) - 1)] if envelope_slice else 0.0
        nod = (-0.09 * env_v) if speaking else (0.025 * breath)
        head_piv.rotation_euler = (base_head_rx + nod, base_head_ry, base_head_rz + 0.04 * math.sin(t * 1.9 + seed_off))
        head_piv.keyframe_insert("rotation_euler", frame=fr)

        if speaking and pose_name in ("talk_gesturing", "stand_idle", "sit_desk_lean", "point_up"):
            gest = math.sin(t * 9.5 + seed_off) * (0.14 + 0.26 * env_v)
            elbow_pivs["R"].rotation_euler = (base_rel_x - gest, base_rel_y, base_rel_z)
            elbow_pivs["L"].rotation_euler = (base_lel_x + gest * 0.75, base_lel_y, base_lel_z)
            elbow_pivs["R"].keyframe_insert("rotation_euler", frame=fr)
            elbow_pivs["L"].keyframe_insert("rotation_euler", frame=fr)
            torso.rotation_euler = (base_torso_rx + 0.03 * env_v, base_torso_ry, base_torso_rz + 0.03 * math.sin(t * 4.2))
            torso.keyframe_insert("rotation_euler", frame=fr)

    for obj_anim in (torso, head_piv, elbow_pivs["R"], elbow_pivs["L"]):
        set_keyframe_interpolation(obj_anim, "BEZIER", "AUTO_CLAMPED")

    return root
