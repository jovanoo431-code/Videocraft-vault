#!/usr/bin/env python3
"""
VideoCraft-Vault v7.0 — Living Cartoon World Modular Diorama Sets.
4 bright daytime cartoon diorama environments with baked-mesh uniform ink outlines:
1. `town_diorama`: Colorful stylized village with `faction_theme`, `town_state` (thriving/chaotic/burning),
   optional `iron_gate`, and diegetic `▶ FailState SUBSCRIBE` sign.
2. `multi_town_aerial`: 4 colorful mini-villages side-by-side for aerial 0:00-0:06 hooks.
3. `lab_chalkboard`: Bright researcher laboratory with green wood-framed chalkboard + counters + flasks.
4. `stage_pitch`: Wooden stage with pleated red theatrical curtain, standing mic, lectern & audience chairs.

Pure-Python `DIORAMA_ENV_CATALOG`, `FACTION_PALETTES`, `TOWN_STATES` are importable without `bpy`.
"""
import math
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
    from mathutils import Euler, Matrix, Vector  # type: ignore
    HAS_BPY = True
except ImportError:
    HAS_BPY = False

if HAS_BPY:
    from .blender_env import ensure_node_tree, set_keyframe_interpolation
    from .materials import add_ink_outline, hex_to_linear_rgba, make_image_sequence_material, make_material


TOWN_STATES = ("thriving", "chaotic", "burning")

FACTION_PALETTES: Dict[str, Dict[str, Any]] = {
    "red": {
        "primary": "#EF4444",
        "secondary": "#FCA5A5",
        "roofs": ("#EF4444", "#DC2626", "#F87171", "#B91C1C"),
        "walls": ("#FFF7F7", "#FFE4E6", "#FEF2F2", "#FCE7F3"),
        "banner": "#EF4444",
    },
    "green": {
        "primary": "#22C55E",
        "secondary": "#86EFAC",
        "roofs": ("#22C55E", "#16A34A", "#4ADE80", "#15803D"),
        "walls": ("#F0FDF4", "#ECFDF5", "#FEFCE8", "#E0F2FE"),
        "banner": "#22C55E",
    },
    "orange": {
        "primary": "#F97316",
        "secondary": "#FDBA74",
        "roofs": ("#F97316", "#EA580C", "#FB923C", "#D97706"),
        "walls": ("#FFF7ED", "#FEF3C7", "#FFEDD5", "#FEFCE8"),
        "banner": "#F97316",
    },
    "cream": {
        "primary": "#F59E0B",
        "secondary": "#FEF3C7",
        "roofs": ("#D97706", "#F59E0B", "#B45309", "#92400E"),
        "walls": ("#FEF3C7", "#FFFBEB", "#FEF9C3", "#FDE68A"),
        "banner": "#F59E0B",
    },
    "blue": {
        "primary": "#3B82F6",
        "secondary": "#93C5FD",
        "roofs": ("#3B82F6", "#2563EB", "#60A5FA", "#1D4ED8"),
        "walls": ("#EFF6FF", "#E0F2FE", "#F0F9FF", "#EEF2FF"),
        "banner": "#3B82F6",
    },
    "mixed": {
        "primary": "#3B82F6",
        "secondary": "#FACC15",
        "roofs": ("#EF4444", "#3B82F6", "#22C55E", "#F97316"),
        "walls": ("#FFFBEB", "#EFF6FF", "#F0FDF4", "#FFF1F2"),
        "banner": "#EF4444",
    },
}

DIORAMA_ENV_CATALOG: Dict[str, Dict[str, Any]] = {
    "town_diorama": {
        "outdoor": True,
        "slots": {
            "center_hero": {"loc": [0.0, -0.45, 0.0], "rot_z_deg": 0.0},
            "left_actor": {"loc": [-0.84, -0.35, 0.0], "rot_z_deg": -18.0},
            "right_actor": {"loc": [0.84, -0.35, 0.0], "rot_z_deg": 18.0},
            "plaza_center": {"loc": [0.0, 1.15, 0.0], "rot_z_deg": 0.0},
            "brawl_left": {"loc": [-0.52, 1.65, 0.0], "rot_z_deg": -78.0},
            "brawl_right": {"loc": [0.46, 1.65, 0.0], "rot_z_deg": 78.0},
            "hero_prop": {"loc": [1.05, 0.35, 0.0], "rot_z_deg": -14.0},
            "sign_left": {"loc": [-1.22, 0.45, 0.0], "rot_z_deg": 14.0},
            "sign_right": {"loc": [1.22, 0.55, 0.0], "rot_z_deg": -16.0},
            "roof_fire_0": {"loc": [-2.95, 4.35, 2.72], "rot_z_deg": 0.0},
            "roof_fire_1": {"loc": [2.95, 4.45, 2.68], "rot_z_deg": 0.0},
            "gate_slot": {"loc": [0.0, 2.75, 0.0], "rot_z_deg": 0.0},
            "bg_screen": {"loc": [0.0, 3.20, 2.55], "rot_z_deg": 0.0, "scale": 2.1},
        },
        "roof_fire_anchors": [[-2.95, 4.35, 2.72], [2.95, 4.45, 2.68]],
        "cam_views": {
            "wide_establishing": {"loc": [0.10, -6.40, 2.35], "target": [0.0, 2.20, 1.35], "lens": 29.0},
            "wide_establish": {"loc": [0.10, -6.40, 2.35], "target": [0.0, 2.20, 1.35], "lens": 29.0},
            "street_level": {"loc": [0.0, -5.25, 1.42], "target": [0.0, 1.55, 1.18], "lens": 29.0},
            "hero_med": {"loc": [0.0, -3.75, 1.24], "target": [0.0, 0.35, 1.10], "lens": 33.0},
            "two_shot": {"loc": [0.0, -4.85, 1.38], "target": [0.0, 0.45, 1.05], "lens": 30.0},
            "closeup_reaction": {"loc": [0.30, -2.20, 1.26], "target": [0.0, -0.35, 1.15], "lens": 42.0},
            "aerial_overview": {"loc": [-1.60, -7.10, 5.25], "target": [0.0, 2.40, 1.20], "lens": 30.0},
            "drone_high": {"loc": [-1.60, -7.10, 5.25], "target": [0.0, 2.40, 1.20], "lens": 30.0},
            "over_shoulder": {"loc": [-1.25, -2.55, 1.35], "target": [0.55, 0.75, 1.15], "lens": 38.0},
            "low_dramatic": {"loc": [0.35, -3.35, 0.55], "target": [0.0, 0.45, 1.25], "lens": 34.0},
            "screen_closeup": {"loc": [0.0, -1.65, 2.55], "target": [0.0, 3.20, 2.55], "lens": 32.0},
        },
    },
    "multi_town_aerial": {
        "outdoor": True,
        "slots": {
            "center_hero": {"loc": [0.0, 0.0, 0.0], "rot_z_deg": 0.0},
            "hero_prop": {"loc": [0.0, 0.0, 0.0], "rot_z_deg": 0.0},
            "bg_screen": {"loc": [0.0, 4.5, 3.0], "rot_z_deg": 0.0, "scale": 2.4},
        },
        "cam_views": {
            "aerial_overview": {"loc": [0.0, -9.80, 7.20], "target": [0.0, 1.85, 1.25], "lens": 29.0},
            "wide_establishing": {"loc": [0.0, -9.80, 7.20], "target": [0.0, 1.85, 1.25], "lens": 29.0},
            "wide_establish": {"loc": [0.0, -9.80, 7.20], "target": [0.0, 1.85, 1.25], "lens": 29.0},
            "drone_high": {"loc": [-2.0, -9.20, 7.20], "target": [0.0, 1.85, 1.25], "lens": 29.0},
            "hero_med": {"loc": [0.0, -8.40, 7.40], "target": [0.0, 1.15, 0.65], "lens": 32.0},
            "two_shot": {"loc": [0.0, -8.40, 7.40], "target": [0.0, 1.15, 0.65], "lens": 32.0},
            "street_level": {"loc": [0.0, -7.20, 3.80], "target": [0.0, 1.20, 0.70], "lens": 30.0},
            "closeup_reaction": {"loc": [0.80, -6.20, 5.20], "target": [0.0, 0.80, 0.65], "lens": 36.0},
            "screen_closeup": {"loc": [0.0, -1.80, 3.00], "target": [0.0, 4.50, 3.00], "lens": 32.0},
        },
    },
    "lab_chalkboard": {
        "outdoor": False,
        "slots": {
            "center_hero": {"loc": [0.0, -0.25, 0.0], "rot_z_deg": 0.0},
            "left_actor": {"loc": [-0.88, -0.25, 0.0], "rot_z_deg": -14.0},
            "right_actor": {"loc": [0.88, -0.25, 0.0], "rot_z_deg": 24.0},
            "hero_prop": {"loc": [0.16, -0.52, 0.0], "rot_z_deg": 0.0},
            "chalkboard": {"loc": [0.0, 2.02, 2.28], "rot_z_deg": 0.0, "scale": 2.68},
            "bg_screen": {"loc": [0.0, 2.02, 2.28], "rot_z_deg": 0.0, "scale": 2.55},
        },
        "cam_views": {
            "two_shot": {"loc": [0.0, -4.95, 1.44], "target": [0.0, 0.90, 1.56], "lens": 30.0},
            "wide_establishing": {"loc": [0.10, -5.30, 1.58], "target": [0.0, 1.00, 1.62], "lens": 30.0},
            "wide_establish": {"loc": [0.10, -5.30, 1.58], "target": [0.0, 1.00, 1.62], "lens": 30.0},
            "hero_med": {"loc": [0.0, -3.95, 1.36], "target": [0.0, 0.75, 1.48], "lens": 33.0},
            "board_closeup": {"loc": [0.0, -1.55, 2.28], "target": [0.0, 2.02, 2.28], "lens": 34.0},
            "screen_closeup": {"loc": [0.0, -1.55, 2.28], "target": [0.0, 2.02, 2.28], "lens": 34.0},
            "closeup_reaction": {"loc": [0.30, -2.20, 1.28], "target": [0.0, -0.25, 1.18], "lens": 42.0},
            "street_level": {"loc": [0.0, -4.95, 1.44], "target": [0.0, 0.90, 1.56], "lens": 30.0},
            "over_shoulder": {"loc": [-1.25, -2.55, 1.42], "target": [0.35, 1.20, 1.55], "lens": 36.0},
        },
    },
    "stage_pitch": {
        "outdoor": False,
        "slots": {
            "center_hero": {"loc": [0.0, 0.15, 0.35], "rot_z_deg": 0.0},
            "left_actor": {"loc": [-0.82, 0.25, 0.35], "rot_z_deg": -15.0},
            "right_actor": {"loc": [0.82, 0.25, 0.35], "rot_z_deg": 15.0},
            "hero_prop": {"loc": [0.75, 0.65, 0.35], "rot_z_deg": -15.0},
            "chalkboard": {"loc": [0.95, 1.35, 1.75], "rot_z_deg": -12.0, "scale": 1.65},
            "bg_screen": {"loc": [0.0, 2.10, 2.15], "rot_z_deg": 0.0, "scale": 2.2},
        },
        "cam_views": {
            "hero_med": {"loc": [0.0, -3.55, 1.48], "target": [0.0, 0.55, 1.35], "lens": 35.0},
            "two_shot": {"loc": [0.0, -4.15, 1.52], "target": [0.0, 0.55, 1.35], "lens": 33.0},
            "wide_establishing": {"loc": [0.15, -5.20, 1.75], "target": [0.0, 0.55, 1.25], "lens": 31.0},
            "wide_establish": {"loc": [0.15, -5.20, 1.75], "target": [0.0, 0.55, 1.25], "lens": 31.0},
            "closeup_reaction": {"loc": [0.32, -1.95, 1.56], "target": [0.0, 0.15, 1.46], "lens": 42.0},
            "street_level": {"loc": [0.0, -4.35, 1.35], "target": [0.0, 0.55, 1.28], "lens": 33.0},
            "board_closeup": {"loc": [0.95, -0.95, 1.75], "target": [0.95, 1.35, 1.75], "lens": 36.0},
            "screen_closeup": {"loc": [0.0, -1.55, 2.15], "target": [0.0, 2.10, 2.15], "lens": 32.0},
        },
    },
}


# ---------------------- Host-Python Pillow Sign Generators ---------------------- #

def _load_font(size: int, bold: bool = True) -> Any:
    cands = (
        [r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\impact.ttf", r"C:\Windows\Fonts\segoeuib.ttf"]
        if bold
        else [r"C:\Windows\Fonts\arial.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
    )
    for fp in cands:
        if Path(fp).exists():
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                pass
    return ImageFont.load_default()


def _hex_rgb(h: str, default: Tuple[int, int, int] = (239, 68, 68)) -> Tuple[int, int, int]:
    s = (h or "").strip().lstrip("#")
    if len(s) != 6:
        return default
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def generate_brand_sign_png(out_path: Path) -> str:
    """Crisp 1024x256 diegetic signboard: YouTube play badge + FailState + SUBSCRIBE."""
    if not HAS_PIL:
        raise RuntimeError("Pillow is required for generate_brand_sign_png")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    w, h = 1024, 256
    img = Image.new("RGB", (w, h), (255, 255, 255))
    d = ImageDraw.Draw(img)

    # Outer crisp dark cartoon border + light clean card background
    d.rounded_rectangle([8, 8, w - 8, h - 8], radius=34, fill=(248, 250, 252), outline=(15, 23, 42), width=12)

    # Red YouTube play badge on left
    bx0, by0, bx1, by1 = 36, 46, 212, 210
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=36, fill=(220, 38, 38), outline=(15, 23, 42), width=8)
    cx, cy = (bx0 + bx1) // 2 + 6, (by0 + by1) // 2
    d.polygon([(cx - 34, cy - 38), (cx - 34, cy + 38), (cx + 40, cy)], fill=(255, 255, 255))

    # Bold "FailState" channel name
    f_title = _load_font(78, bold=True)
    d.text((242, 82), "FailState", font=f_title, fill=(15, 23, 42))

    # Red "SUBSCRIBE" pill on right
    sx0, sy0, sx1, sy1 = 626, 62, 974, 194
    d.rounded_rectangle([sx0, sy0, sx1, sy1], radius=64, fill=(220, 38, 38), outline=(15, 23, 42), width=8)
    f_sub = _load_font(52, bold=True)
    bbox = d.textbbox((0, 0), "SUBSCRIBE", font=f_sub)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d.text(((sx0 + sx1 - tw) // 2, (sy0 + sy1 - th) // 2 - 8), "SUBSCRIBE", font=f_sub, fill=(255, 255, 255))

    img.save(out_path, format="PNG", optimize=False)
    return str(out_path.resolve())


def generate_district_sign_png(label: str, color_hex: str, out_path: Path) -> str:
    """Crisp 512x192 neighborhood quarter sign for multi_town_aerial."""
    if not HAS_PIL:
        raise RuntimeError("Pillow is required for generate_district_sign_png")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    w, h = 512, 192
    bg_rgb = _hex_rgb(color_hex, (59, 130, 246))
    img = Image.new("RGB", (w, h), bg_rgb)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([6, 6, w - 6, h - 6], radius=26, fill=bg_rgb, outline=(15, 23, 42), width=12)
    d.rounded_rectangle([22, 22, w - 22, h - 22], radius=18, fill=(255, 255, 255), outline=(15, 23, 42), width=6)

    txt = str(label or "TOWN").strip().upper()[:12]
    f_sz = 64 if len(txt) <= 6 else (50 if len(txt) <= 9 else 40)
    font = _load_font(f_sz, bold=True)
    bbox = d.textbbox((0, 0), txt, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d.text(((w - tw) // 2, (h - th) // 2 - 8), txt, font=font, fill=(15, 23, 42))
    img.save(out_path, format="PNG", optimize=False)
    return str(out_path.resolve())


def generate_chalkboard_default_png(out_path: Path) -> str:
    """Clean 1280x720 dark-green chalkboard default texture."""
    if not HAS_PIL:
        raise RuntimeError("Pillow is required for generate_chalkboard_default_png")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    w, h = 1280, 720
    img = Image.new("RGB", (w, h), (22, 78, 52))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w - 1, h - 1], outline=(16, 56, 38), width=14)
    f_big = _load_font(78, bold=True)
    d.text((120, 120), "SIMULATION RULES", font=f_big, fill=(236, 253, 245))
    d.line([120, 224, 1140, 224], fill=(167, 243, 208), width=8)
    f_sub = _load_font(48, bold=False)
    d.text((140, 285), "1. BUILD THE TOWN", font=f_sub, fill=(220, 252, 231))
    d.text((140, 385), "2. SURVIVE 7 DAYS", font=f_sub, fill=(220, 252, 231))
    d.text((140, 485), "3. NO CHEATING", font=f_sub, fill=(254, 240, 138))
    img.save(out_path, format="PNG", optimize=False)
    return str(out_path.resolve())


# ---------------------- Blender Baked-Dimension Helpers ---------------------- #

def _add_baked_box(
    col: Any,
    name: str,
    loc: Tuple[float, float, float],
    dims: Tuple[float, float, float],
    mat: Any,
    rot_deg: Tuple[float, float, float] = (0.0, 0.0, 0.0),
    outline: float = 0.0,
    parent: Optional[Any] = None,
) -> Any:
    """Box with exact dimensions baked into vertices (scale=1,1,1) for uniform Solidify outlines."""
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


def _add_baked_cyl(
    col: Any,
    name: str,
    loc: Tuple[float, float, float],
    radius: float,
    depth: float,
    mat: Any,
    rot_deg: Tuple[float, float, float] = (0.0, 0.0, 0.0),
    segments: int = 16,
    outline: float = 0.0,
    parent: Optional[Any] = None,
) -> Any:
    mesh = bpy.data.meshes.new(name + "_m")
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segments, radius1=radius, radius2=radius, depth=depth)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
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


def _add_baked_sphere(
    col: Any,
    name: str,
    loc: Tuple[float, float, float],
    radius: float,
    mat: Any,
    scale_dims: Tuple[float, float, float] = (1.0, 1.0, 1.0),
    u_seg: int = 18,
    v_seg: int = 12,
    outline: float = 0.0,
    parent: Optional[Any] = None,
) -> Any:
    mesh = bpy.data.meshes.new(name + "_m")
    bm = bmesh.new()
    res = bmesh.ops.create_uvsphere(bm, u_segments=u_seg, v_segments=v_seg, radius=radius)
    sx, sy, sz = scale_dims
    for v in res["verts"]:
        v.co.x *= sx
        v.co.y *= sy
        v.co.z *= sz
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.data.materials.append(mat)
    col.objects.link(obj)
    if parent is not None:
        obj.parent = parent
    if outline > 0.0:
        add_ink_outline(obj, thickness=outline)
    return obj


def _add_baked_gable_roof(
    col: Any,
    name: str,
    loc: Tuple[float, float, float],
    width: float,
    depth: float,
    peak_h: float,
    mat: Any,
    rot_z_deg: float = 0.0,
    outline: float = 0.020,
    parent: Optional[Any] = None,
) -> Any:
    mesh = bpy.data.meshes.new(name + "_m")
    bm = bmesh.new()
    hw, hd = width * 0.5, depth * 0.5
    v0 = bm.verts.new((-hw, -hd, 0.0))
    v1 = bm.verts.new((hw, -hd, 0.0))
    v2 = bm.verts.new((hw, hd, 0.0))
    v3 = bm.verts.new((-hw, hd, 0.0))
    vp_f = bm.verts.new((0.0, -hd, peak_h))
    vp_b = bm.verts.new((0.0, hd, peak_h))
    bm.faces.new((v0, v1, vp_f))
    bm.faces.new((v2, v3, vp_b))
    bm.faces.new((v0, vp_f, vp_b, v3))
    bm.faces.new((v1, v2, vp_b, vp_f))
    bm.faces.new((v3, v2, v1, v0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.rotation_euler = (0.0, 0.0, math.radians(rot_z_deg))
    obj.data.materials.append(mat)
    col.objects.link(obj)
    if parent is not None:
        obj.parent = parent
    if outline > 0.0:
        add_ink_outline(obj, thickness=outline)
    return obj


def _add_image_sign_board(
    col: Any,
    name: str,
    loc: Tuple[float, float, float],
    width: float,
    height: float,
    image_path: str,
    rot_deg: Tuple[float, float, float] = (0.0, 0.0, 0.0),
    backing_hex: str = "#1E293B",
    outline: float = 0.012,
    parent: Optional[Any] = None,
) -> Any:
    """Create crisp outlined signboard with front-facing -Y UV image plane."""
    piv = bpy.data.objects.new(name + "_piv", None)
    piv.location = loc
    piv.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    col.objects.link(piv)
    if parent is not None:
        piv.parent = parent

    back_m = make_material(f"{name}_bk", backing_hex, "cartoon_diorama", "matte")
    _add_baked_box(col, f"{name}_frame", (0.0, 0.02, 0.0), (width + 0.06, 0.05, height + 0.06), back_m, outline=outline, parent=piv)

    img_m = make_image_sequence_material(f"{name}_img", image_path, frame_count=1, emission_strength=1.0, alpha_blend=False)
    mesh = bpy.data.meshes.new(name + "_plane")
    bm = bmesh.new()
    hw, hh = width * 0.5, height * 0.5
    v0 = bm.verts.new((-hw, -0.010, -hh))
    v1 = bm.verts.new((hw, -0.010, -hh))
    v2 = bm.verts.new((hw, -0.010, hh))
    v3 = bm.verts.new((-hw, -0.010, hh))
    f = bm.faces.new((v0, v1, v2, v3))
    uv_l = bm.loops.layers.uv.new("UVMap")
    for lp, uv in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        lp[uv_l].uv = uv
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    pl = bpy.data.objects.new(name, mesh)
    pl.data.materials.append(img_m)
    col.objects.link(pl)
    pl.parent = piv
    return piv


def _add_cartoon_tree(
    col: Any,
    name: str,
    loc: Tuple[float, float, float],
    scale: float = 1.0,
    leaf_hex: str = "#22C55E",
    outline_thick: float = 0.018,
    parent: Optional[Any] = None,
) -> None:
    trunk_m = make_material(f"{name}_tr", "#92400E", "cartoon_diorama", "matte")
    leaf_m = make_material(f"{name}_lf", leaf_hex, "cartoon_diorama", "matte")
    piv = bpy.data.objects.new(name, None)
    piv.location = loc
    col.objects.link(piv)
    if parent is not None:
        piv.parent = parent
    _add_baked_cyl(col, f"{name}_trunk", (0.0, 0.0, 0.52 * scale), 0.13 * scale, 1.04 * scale, trunk_m, segments=10, outline=outline_thick * 0.75, parent=piv)
    blobs = [
        ((0.0, 0.0, 1.38 * scale), 0.60 * scale, (1.06, 1.0, 0.96)),
        ((-0.26 * scale, 0.12 * scale, 1.18 * scale), 0.44 * scale, (1.0, 1.0, 0.95)),
        ((0.26 * scale, -0.10 * scale, 1.22 * scale), 0.42 * scale, (1.0, 1.0, 0.95)),
    ]
    for bi, (bl, br, bsc) in enumerate(blobs):
        _add_baked_sphere(col, f"{name}_can_{bi}", bl, br, leaf_m, scale_dims=bsc, u_seg=14, v_seg=10, outline=outline_thick, parent=piv)


# ---------------------- Daytime Sky, Lights & 3D Clouds ---------------------- #

def setup_diorama_world_and_lights(
    scene: Any,
    col: Any,
    is_outdoor: bool = True,
    env_name: str = "town_diorama",
    num_frames: int = 60,
) -> None:
    """Clean bright daytime sky gradient (#7DD3FC -> #E0F2FE), warm sun, soft fill, and drifting 3D clouds."""
    world = bpy.data.worlds.new("VC_CartoonWorld")
    scene.world = world
    nt = ensure_node_tree(world)
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.0 if is_outdoor else 0.72

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.05
    cr.color_ramp.elements[0].color = hex_to_linear_rgba("#BAE6FD", 1.0)
    mid = cr.color_ramp.elements.new(0.45)
    mid.color = hex_to_linear_rgba("#7DD3FC", 1.0)
    cr.color_ramp.elements[2].position = 0.75
    cr.color_ramp.elements[2].color = hex_to_linear_rgba("#38BDF8", 1.0)
    nt.links.new(sep.outputs["Z"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Warm daytime Sun (soft shadows, never harsh black thriller shadows)
    sun_d = bpy.data.lights.new("VC_KeySun", type="SUN")
    sun_d.energy = 3.2 if is_outdoor else 2.2
    sun_d.color = hex_to_linear_rgba("#FFF9EB")[:3]
    sun_d.angle = math.radians(6.5)
    sun = bpy.data.objects.new("VC_KeySun", sun_d)
    sun.rotation_euler = tuple(math.radians(a) for a in (42.0, 14.0, -30.0))
    col.objects.link(sun)

    # Soft shadowless sky fill (keeps shaded sides clean pastel, never muddy)
    fill_d = bpy.data.lights.new("VC_FillArea", type="AREA")
    fill_d.energy = 80.0 if is_outdoor else 115.0
    fill_d.color = hex_to_linear_rgba("#BAE6FD" if is_outdoor else "#FFFDF7")[:3]
    fill_d.size = 8.0
    if hasattr(fill_d, "use_shadow"):
        fill_d.use_shadow = False
    fill = bpy.data.objects.new("VC_FillArea", fill_d)
    fill.location = (-3.0, -4.5, 3.2)
    fill.rotation_euler = (math.radians(68), 0.0, math.radians(-30))
    col.objects.link(fill)

    # Warm bounce / back-separation light
    rim_d = bpy.data.lights.new("VC_RimArea", type="AREA")
    rim_d.energy = 75.0 if is_outdoor else 100.0
    rim_d.color = hex_to_linear_rgba("#FEF3C7")[:3]
    rim_d.size = 6.0
    if hasattr(rim_d, "use_shadow"):
        rim_d.use_shadow = False
    rim = bpy.data.objects.new("VC_RimArea", rim_d)
    rim.location = (2.4, 2.2, 4.0)
    rim.rotation_euler = (math.radians(-48), 0.0, math.radians(150))
    col.objects.link(rim)

    if is_outdoor:
        cloud_m = make_material("vc_cloud_w", "#FFFFFF", "cartoon_diorama", "cloud_white")
        cloud_specs = [
            (-5.4, 14.5, 5.6, 1.05, 0.35),
            (-1.2, 15.8, 6.4, 1.25, -0.28),
            (3.2, 14.8, 5.9, 1.10, 0.30),
            (6.2, 16.5, 6.2, 1.15, -0.32),
            (-3.4, 18.0, 7.6, 1.35, 0.25),
            (1.4, 18.5, 7.8, 1.40, -0.22),
            (4.8, 17.5, 7.2, 1.25, 0.28),
            (-6.8, 17.0, 6.8, 1.20, 0.22),
        ]
        n_f = max(2, int(num_frames))
        for ci, (cx, cy, cz, csc, drift) in enumerate(cloud_specs):
            cpiv = bpy.data.objects.new(f"vc_cloud_{ci}", None)
            cpiv.location = (cx, cy, cz)
            col.objects.link(cpiv)
            puffs = [
                ((0.0, 0.0, 0.12 * csc), 0.85 * csc, (1.35, 0.85, 0.82)),
                ((-0.78 * csc, 0.08 * csc, -0.05 * csc), 0.62 * csc, (1.10, 0.82, 0.78)),
                ((0.80 * csc, -0.05 * csc, -0.02 * csc), 0.66 * csc, (1.12, 0.82, 0.80)),
                ((0.25 * csc, 0.12 * csc, 0.36 * csc), 0.56 * csc, (1.05, 0.80, 0.80)),
            ]
            for pi, (pl, pr, psc) in enumerate(puffs):
                _add_baked_sphere(col, f"vc_cld_{ci}_{pi}", pl, pr, cloud_m, scale_dims=psc, u_seg=14, v_seg=10, outline=0.014 if pi == 0 else 0.0, parent=cpiv)
            cpiv.keyframe_insert("location", frame=1)
            cpiv.location = (cx + drift, cy, cz)
            cpiv.keyframe_insert("location", frame=n_f)
            set_keyframe_interpolation(cpiv, "BEZIER", "AUTO_CLAMPED")


# ---------------------- Environment 1: town_diorama ---------------------- #

def _build_stylized_house(
    col: Any,
    name: str,
    loc: Tuple[float, float, float],
    width: float,
    depth: float,
    wall_h: float,
    roof_h: float,
    wall_hex: str,
    roof_hex: str,
    rot_z_deg: float = 0.0,
    is_shop: bool = False,
    is_broken: bool = False,
    is_townhall: bool = False,
    parent: Optional[Any] = None,
) -> Any:
    piv = bpy.data.objects.new(name, None)
    piv.location = loc
    piv.rotation_euler = (0.0, 0.0, math.radians(rot_z_deg))
    col.objects.link(piv)
    if parent is not None:
        piv.parent = parent

    wall_m = make_material(f"{name}_wall", wall_hex, "cartoon_diorama", "matte")
    roof_m = make_material(f"{name}_roof", roof_hex, "cartoon_diorama", "matte")
    trim_m = make_material(f"{name}_trim", "#FFFFFF", "cartoon_diorama", "matte")
    door_m = make_material(f"{name}_door", "#78350F", "cartoon_diorama", "matte")
    win_m = make_material(f"{name}_win", "#1E293B" if is_broken else "#93C5FD", "cartoon_diorama", "matte")
    chim_m = make_material(f"{name}_chim", "#B91C1C", "cartoon_diorama", "matte")
    gold_m = make_material(f"{name}_gold", "#FACC15", "cartoon_diorama", "gold_coin")

    _add_baked_box(col, f"{name}_body", (0.0, 0.0, wall_h * 0.5), (width, depth, wall_h), wall_m, outline=0.020, parent=piv)
    _add_baked_gable_roof(col, f"{name}_roof", (0.0, 0.0, wall_h - 0.02), width + 0.34, depth + 0.32, roof_h, roof_m, outline=0.022, parent=piv)
    _add_baked_box(col, f"{name}_chim", (width * 0.28, depth * 0.15, wall_h + roof_h * 0.55), (0.34, 0.34, 0.72), chim_m, outline=0.016, parent=piv)

    fy = -depth * 0.5
    # Door + knob
    _add_baked_box(col, f"{name}_door", (0.0, fy - 0.03, 0.58), (0.56, 0.07, 1.14), door_m, outline=0.012, parent=piv)
    _add_baked_sphere(col, f"{name}_knob", (0.18, fy - 0.08, 0.56), 0.045, gold_m, u_seg=10, v_seg=8, parent=piv)

    # Framed windows
    wx_off = width * 0.30
    win_z = wall_h * 0.62 if wall_h >= 2.2 else wall_h * 0.58
    for wi, wx in enumerate((-wx_off, wx_off)):
        _add_baked_box(col, f"{name}_wfr_{wi}", (wx, fy - 0.025, win_z), (0.54, 0.06, 0.54), trim_m, outline=0.010, parent=piv)
        _add_baked_box(col, f"{name}_wgl_{wi}", (wx, fy - 0.055, win_z), (0.42, 0.04, 0.42), win_m, rot_deg=(0.0, 12.0 if (is_broken and wi == 1) else 0.0, 0.0), parent=piv)
        if not is_broken:
            _add_baked_box(col, f"{name}_wv_{wi}", (wx, fy - 0.075, win_z), (0.04, 0.03, 0.44), trim_m, parent=piv)
            _add_baked_box(col, f"{name}_wh_{wi}", (wx, fy - 0.075, win_z), (0.44, 0.03, 0.04), trim_m, parent=piv)
        else:
            # Jagged broken shard inside dark window
            _add_baked_box(col, f"{name}_wbrk_{wi}", (wx - 0.06, fy - 0.075, win_z - 0.04), (0.08, 0.04, 0.34), trim_m, rot_deg=(0, 32, 0), parent=piv)

    if is_shop:
        awn_a = make_material(f"{name}_awn_a", roof_hex, "cartoon_diorama", "matte")
        awn_b = make_material(f"{name}_awn_b", "#FFFFFF", "cartoon_diorama", "matte")
        for si in range(5):
            sx = -width * 0.36 + si * (width * 0.18)
            _add_baked_box(col, f"{name}_awn_{si}", (sx, fy - 0.30, 1.38), (width * 0.18, 0.58, 0.10), awn_a if si % 2 == 0 else awn_b, rot_deg=(-22.0, 0.0, 0.0), outline=0.010, parent=piv)

    if is_townhall:
        _add_baked_box(col, f"{name}_tower", (0.0, 0.0, wall_h + roof_h + 0.30), (0.92, 0.92, 0.90), wall_m, outline=0.018, parent=piv)
        _add_baked_gable_roof(col, f"{name}_troof", (0.0, 0.0, wall_h + roof_h + 0.72), 1.12, 1.12, 0.65, roof_m, outline=0.018, parent=piv)
        _add_baked_cyl(col, f"{name}_clk", (0.0, -0.48, wall_h + roof_h + 0.36), 0.28, 0.06, trim_m, rot_deg=(90, 0, 0), segments=18, outline=0.010, parent=piv)
        _add_baked_box(col, f"{name}_hand1", (0.0, -0.52, wall_h + roof_h + 0.43), (0.035, 0.03, 0.16), door_m, parent=piv)
        _add_baked_box(col, f"{name}_hand2", (0.08, -0.52, wall_h + roof_h + 0.36), (0.14, 0.03, 0.035), door_m, parent=piv)

    return piv


def _build_town_diorama(
    col: Any,
    faction_theme: str,
    town_state: str,
    iron_gate: bool,
    diorama_assets: Dict[str, Any],
    num_frames: int,
) -> None:
    pal = FACTION_PALETTES.get(faction_theme or "mixed", FACTION_PALETTES["mixed"])
    roofs = pal["roofs"]
    walls = pal["walls"]
    is_chaotic = town_state in ("chaotic", "burning")

    # Ground: bright cartoon green meadow + cobblestone/light-asphalt plaza & street + rolling background hills
    grass_m = make_material("td_grass", "#4ADE80" if not is_chaotic else "#84CC16", "cartoon_diorama", "matte")
    hill_m = make_material("td_hill", "#22C55E" if not is_chaotic else "#65A30D", "cartoon_diorama", "matte")
    road_m = make_material("td_road", "#CBD5E1", "cartoon_diorama", "matte")
    curb_m = make_material("td_curb", "#F1F5F9", "cartoon_diorama", "matte")
    stone_m = make_material("td_stone", "#94A3B8", "cartoon_diorama", "matte")
    fence_m = make_material("td_fence", "#FFFFFF", "cartoon_diorama", "matte")
    wood_m = make_material("td_wood", "#B45309", "cartoon_diorama", "matte")
    lamp_post_m = make_material("td_lamp_p", "#1E293B", "cartoon_diorama", "matte")
    lamp_bulb_m = make_material("td_lamp_b", "#FEF08A", "cartoon_diorama", "cartoon_fire", emission_strength=2.2)

    _add_baked_box(col, "td_meadow", (0.0, 4.0, -0.08), (40.0, 32.0, 0.16), grass_m)
    _add_baked_box(col, "td_street", (0.0, 0.9, -0.01), (3.4, 15.0, 0.04), road_m, outline=0.012)
    _add_baked_box(col, "td_plaza", (0.0, 1.4, -0.005), (6.4, 3.8, 0.05), curb_m, outline=0.014)
    _add_baked_box(col, "td_sw_l", (-2.6, 1.0, 0.04), (1.8, 14.0, 0.08), curb_m, outline=0.014)
    _add_baked_box(col, "td_sw_r", (2.6, 1.0, 0.04), (1.8, 14.0, 0.08), curb_m, outline=0.014)

    # Cobblestone paving accents in central plaza
    for ci, (cx, cy) in enumerate([(-1.2, 0.6), (1.1, 0.8), (-0.7, 2.0), (0.8, 2.2), (0.0, 1.4)]):
        _add_baked_box(col, f"td_cob_{ci}", (cx, cy, 0.025), (0.48, 0.34, 0.02), stone_m, outline=0.008)

    # Rolling pastel cartoon hills at far horizon
    for hi, (hx, hy, rx, rz) in enumerate([(-8.0, 18.0, 8.5, 4.2), (0.2, 20.5, 11.0, 5.0), (8.5, 18.5, 8.5, 4.0)]):
        _add_baked_sphere(col, f"td_hill_{hi}", (hx, hy, -0.6), 1.0, hill_m, scale_dims=(rx, 4.5, rz), u_seg=18, v_seg=10, outline=0.024)

    # 7 colorful stylized village buildings framing the plaza cleanly (keeping center view open!)
    houses = [
        ("td_h1", (-3.15, 4.35, 0.0), 2.35, 2.05, 2.05, 0.95, walls[0], roofs[0], -16.0, True, is_chaotic, False),
        ("td_h2", (3.15, 4.45, 0.0), 2.35, 2.05, 2.00, 0.92, walls[1], roofs[1], 16.0, True, False, False),
        ("td_hall", (0.0, 7.60, 0.0), 3.10, 2.30, 2.35, 1.05, walls[2], roofs[2], 0.0, False, False, True),
        ("td_h3", (-4.35, 1.25, 0.0), 2.05, 2.15, 1.95, 0.88, walls[3], roofs[3], -78.0, False, False, False),
        ("td_h4", (4.35, 1.25, 0.0), 2.05, 2.15, 1.95, 0.88, walls[0], roofs[0], 78.0, False, is_chaotic, False),
        ("td_h5", (-3.85, 7.20, 0.0), 2.20, 2.00, 1.90, 0.86, walls[1], roofs[1], -28.0, False, False, False),
        ("td_h6", (3.85, 7.20, 0.0), 2.20, 2.00, 1.90, 0.86, walls[3], roofs[2], 28.0, False, False, False),
    ]
    for h_args in houses:
        _build_stylized_house(col, *h_args)

    # Diegetic `▶ FailState SUBSCRIBE` sign discretely mounted on central Town Hall facade (below roof eaves, above door)
    brand_png = diorama_assets.get("brand_sign")
    if brand_png:
        _add_image_sign_board(
            col,
            "td_brand_sign",
            (0.0, 6.40, 1.88),
            width=1.55,
            height=0.39,
            image_path=brand_png,
            rot_deg=(0.0, 0.0, 0.0),
            backing_hex="#1E293B",
            outline=0.012,
        )

    # Trees, picket fences, benches, lamp posts, and flower beds / chaos crates
    for ti, (tx, ty, ts) in enumerate([(-2.05, 3.05, 0.92), (2.05, 3.15, 0.90), (-5.2, 4.6, 1.15), (5.2, 4.6, 1.15), (-2.3, 8.8, 1.10), (2.3, 8.8, 1.10)]):
        _add_cartoon_tree(col, f"td_tree_{ti}", (tx, ty, 0.0), scale=ts, leaf_hex="#22C55E" if not is_chaotic else "#84CC16")

    # Picket fences on side lawns
    for side_x in (-2.55, 2.55):
        _add_baked_box(col, f"td_frail_{side_x}", (side_x, 3.15, 0.42), (1.30, 0.05, 0.07), fence_m, outline=0.008)
        for pi in range(5):
            px = side_x - 0.54 + pi * 0.27
            _add_baked_box(col, f"td_fpk_{side_x}_{pi}", (px, 3.15, 0.28), (0.09, 0.05, 0.56), fence_m, outline=0.008)

    # Street lamps & benches flanking plaza
    for li, (lx, ly) in enumerate([(-1.95, 0.40), (1.95, 0.40)]):
        tilt_y = 12.0 if (is_chaotic and li == 1) else 0.0
        _add_baked_cyl(col, f"td_lp_{li}", (lx, ly, 1.05), 0.055, 2.10, lamp_post_m, rot_deg=(0.0, tilt_y, 0.0), segments=10, outline=0.010)
        _add_baked_sphere(col, f"td_lb_{li}", (lx + (0.22 if tilt_y else 0.0), ly, 2.12), 0.14, lamp_bulb_m, u_seg=10, v_seg=8, outline=0.010)

    # Park bench on left plaza edge
    _add_baked_box(col, "td_bench_seat", (-1.85, 1.85, 0.36), (0.45, 1.05, 0.08), wood_m, outline=0.010)
    _add_baked_box(col, "td_bench_back", (-2.04, 1.85, 0.62), (0.08, 1.05, 0.42), wood_m, outline=0.010)

    if town_state == "thriving":
        flw_cols = ("#F43F5E", "#FACC15", "#EC4899", "#38BDF8")
        for fi, (fx, fy) in enumerate([(-1.75, 2.65), (-1.45, 2.75), (1.55, 2.70), (1.85, 2.60)]):
            fm = make_material(f"td_flw_{fi}", flw_cols[fi % len(flw_cols)], "cartoon_diorama", "matte")
            _add_baked_box(col, f"td_fbed_{fi}", (fx, fy, 0.10), (0.44, 0.32, 0.20), wood_m, outline=0.009)
            _add_baked_sphere(col, f"td_fblm_{fi}", (fx, fy, 0.26), 0.14, fm, u_seg=10, v_seg=8, outline=0.009)
    else:
        # Chaotic / burning props: overturned crates + scattered barrel
        crate_m = make_material("td_crate", "#D97706", "cartoon_diorama", "matte")
        _add_baked_box(col, "td_crate1", (-1.55, 2.45, 0.22), (0.44, 0.44, 0.44), crate_m, rot_deg=(14, 22, 35), outline=0.012)
        _add_baked_box(col, "td_crate2", (1.65, 2.55, 0.18), (0.38, 0.38, 0.38), crate_m, rot_deg=(-25, 12, -20), outline=0.012)

    if town_state == "burning":
        # Cartoon rooftop flames & rising smoke spheres on background left & right houses (instant render, zero volumetrics!)
        f_org = make_material("td_fire_o", "#F97316", "cartoon_diorama", "cartoon_fire", emission_strength=2.5)
        f_yel = make_material("td_fire_y", "#FACC15", "cartoon_diorama", "cartoon_fire", emission_strength=2.9)
        smk_m = make_material("td_smoke", "#94A3B8", "cartoon_diorama", "matte")
        n_f = max(2, int(num_frames))
        for ri, (rx, ry, rz) in enumerate(((-3.05, 4.35, 3.05), (3.05, 4.45, 2.98))):
            for fi in range(5):
                ang = fi * (math.tau / 5.0)
                fx = rx + 0.24 * math.cos(ang)
                fy = ry + 0.18 * math.sin(ang)
                fz = rz + (0.18 if fi % 2 == 0 else 0.08)
                fl = _add_baked_sphere(col, f"td_flm_{ri}_{fi}", (fx, fy, fz), 0.24, f_org if fi % 2 == 0 else f_yel, scale_dims=(0.75, 0.75, 1.55), u_seg=10, v_seg=8, outline=0.012)
                fl.keyframe_insert("scale", frame=1)
                fl.scale = (1.12, 1.12, 1.24 if fi % 2 == 0 else 0.84)
                fl.keyframe_insert("scale", frame=max(2, n_f // 2))
                fl.scale = (1.0, 1.0, 1.0)
                fl.keyframe_insert("scale", frame=n_f)
                set_keyframe_interpolation(fl, "BEZIER", "AUTO_CLAMPED")
            for si in range(4):
                sm = _add_baked_sphere(col, f"td_smk_{ri}_{si}", (rx + (si - 1.5) * 0.16, ry, rz + 0.72 + si * 0.36), 0.28 + si * 0.06, smk_m, u_seg=10, v_seg=8, outline=0.012)
                sm.keyframe_insert("location", frame=1)
                sm.location = (sm.location[0] + 0.15, sm.location[1], sm.location[2] + 0.45)
                sm.keyframe_insert("location", frame=n_f)
                set_keyframe_interpolation(sm, "BEZIER", "AUTO_CLAMPED")

    if iron_gate:
        # Optional wrought-iron boundary arch (static closed/framed; animated opening handled by `iron_gate_open` gag)
        gate_m = make_material("td_gate", "#1E293B", "cartoon_diorama", "matte")
        _add_baked_box(col, "td_gpost_l", (-1.15, 2.75, 0.90), (0.28, 0.28, 1.80), stone_m, outline=0.016)
        _add_baked_box(col, "td_gpost_r", (1.15, 2.75, 0.90), (0.28, 0.28, 1.80), stone_m, outline=0.016)
        _add_baked_box(col, "td_garch", (0.0, 2.75, 1.86), (2.56, 0.20, 0.18), gate_m, outline=0.014)


# ---------------------- Environment 2: multi_town_aerial ---------------------- #

def _build_multi_town_aerial(col: Any, diorama_assets: Dict[str, Any]) -> None:
    """Isometric/aerial 2x2 grid of 4 colorful mini-villages separated by roads and picket fences."""
    grass_m = make_material("mt_grass", "#4ADE80", "cartoon_diorama", "matte")
    hill_m = make_material("mt_hill", "#22C55E", "cartoon_diorama", "matte")
    road_m = make_material("mt_road", "#CBD5E1", "cartoon_diorama", "matte")
    line_m = make_material("mt_line", "#FFFFFF", "cartoon_diorama", "matte")
    fence_m = make_material("mt_fence", "#FFFFFF", "cartoon_diorama", "matte")

    _add_baked_box(col, "mt_base", (0.0, 1.6, -0.08), (38.0, 17.5, 0.16), grass_m)
    # Cross roads separating the 4 villages
    _add_baked_box(col, "mt_road_v", (0.0, 1.4, -0.005), (0.72, 12.0, 0.04), road_m, outline=0.012)
    _add_baked_box(col, "mt_road_h", (0.0, 1.4, -0.004), (12.0, 0.72, 0.04), road_m, outline=0.012)
    for d in range(-4, 5):
        _add_baked_box(col, f"mt_dv_{d}", (0.0, 1.4 + d * 1.1, 0.018), (0.08, 0.55, 0.01), line_m)
        _add_baked_box(col, f"mt_dh_{d}", (d * 1.1, 1.4, 0.018), (0.55, 0.08, 0.01), line_m)

    # Low rolling perimeter hills so sky + fluffy clouds remain visible in top 25-30% of aerial frame
    for hi, (hx, hy, rx, rz) in enumerate([(-6.5, 9.8, 6.2, 1.6), (0.0, 10.6, 8.2, 1.8), (6.5, 9.8, 6.2, 1.6)]):
        _add_baked_sphere(col, f"mt_hill_{hi}", (hx, hy, -0.35), 1.0, hill_m, scale_dims=(rx, 2.6, rz), u_seg=16, v_seg=10, outline=0.022)

    quadrants = [
        ("red", (-2.15, -0.65), "#EF4444", "#FFF1F2"),
        ("green", (2.15, -0.65), "#22C55E", "#F0FDF4"),
        ("orange", (-2.15, 3.45), "#F97316", "#FFF7ED"),
        ("blue", (2.15, 3.45), "#3B82F6", "#EFF6FF"),
    ]
    district_signs = diorama_assets.get("district_signs") or {}

    for qk, (qx, qy), roof_hex, wall_hex in quadrants:
        plaza_m = make_material(f"mt_plz_{qk}", "#E2E8F0", "cartoon_diorama", "matte")
        _add_baked_box(col, f"mt_plz_{qk}", (qx, qy, 0.01), (2.4, 2.2, 0.03), plaza_m, outline=0.010)
        # 4 mini-houses around quadrant plaza
        offsets = [(-0.85, 0.72, 0.0), (0.85, 0.72, 0.0), (-0.95, -0.68, -24.0), (0.95, -0.68, 24.0)]
        for hi, (dx, dy, rz) in enumerate(offsets):
            _build_stylized_house(
                col,
                f"mt_{qk}_h_{hi}",
                (qx + dx, qy + dy, 0.0),
                width=0.98,
                depth=0.86,
                wall_h=0.82,
                roof_h=0.42,
                wall_hex=wall_hex,
                roof_hex=roof_hex,
                rot_z_deg=rz,
            )
        # Mini trees
        for ti, (tx, ty) in enumerate([(-1.42, 0.05), (1.42, 0.05), (0.0, 1.32)]):
            _add_cartoon_tree(col, f"mt_{qk}_t_{ti}", (qx + tx, qy + ty, 0.0), scale=0.48, leaf_hex="#22C55E", outline_thick=0.012)

        # Quadrant district signboard tilted slightly up toward aerial camera
        ds_png = district_signs.get(qk)
        if ds_png:
            _add_image_sign_board(
                col,
                f"mt_dsign_{qk}",
                (qx * 0.92, qy - 1.32, 0.72),
                width=1.18,
                height=0.44,
                image_path=ds_png,
                rot_deg=(-36.0, 0.0, 0.0),
                backing_hex="#0F172A",
                outline=0.012,
            )
        # Low border fence posts
        _add_baked_box(col, f"mt_f_{qk}", (qx, qy + 1.52, 0.14), (2.8, 0.05, 0.24), fence_m, outline=0.008)

    brand_png = diorama_assets.get("brand_sign")
    if brand_png:
        _add_image_sign_board(
            col,
            "mt_brand_sign",
            (0.0, 5.75, 1.65),
            width=2.25,
            height=0.56,
            image_path=brand_png,
            rot_deg=(-30.0, 0.0, 0.0),
            backing_hex="#0F172A",
            outline=0.014,
        )


# ---------------------- Environment 3: lab_chalkboard ---------------------- #

def _build_lab_chalkboard(col: Any, diorama_assets: Dict[str, Any]) -> None:
    """Bright daytime researcher laboratory with wood-framed green chalkboard + colorful flasks."""
    tile_a = make_material("lc_tile_a", "#F8FAFC", "cartoon_diorama", "matte")
    tile_b = make_material("lc_tile_b", "#E2E8F0", "cartoon_diorama", "matte")
    wall_m = make_material("lc_wall", "#FEF9EE", "cartoon_diorama", "matte")
    wain_m = make_material("lc_wain", "#BFDBFE", "cartoon_diorama", "matte")
    wood_m = make_material("lc_wood", "#B45309", "cartoon_diorama", "matte")
    desk_m = make_material("lc_desk", "#FFFFFF", "cartoon_diorama", "matte")
    board_m = make_material("lc_board", "#164E34", "cartoon_diorama", "matte")
    win_sky = make_material("lc_wsky", "#7DD3FC", "cartoon_diorama", "cartoon_fire", emission_strength=1.2)

    # Checkered bright floor
    _add_baked_box(col, "lc_floor_base", (0.0, 1.0, -0.05), (12.0, 10.0, 0.10), tile_a)
    for ix in range(-4, 5):
        for iy in range(-2, 4):
            if (ix + iy) % 2 == 0:
                _add_baked_box(col, f"lc_fl_{ix}_{iy}", (ix * 0.9, iy * 0.9, 0.005), (0.88, 0.88, 0.01), tile_b)

    # Back & side walls
    _add_baked_box(col, "lc_wall_b", (0.0, 2.25, 2.4), (11.0, 0.25, 5.2), wall_m)
    _add_baked_box(col, "lc_wain_b", (0.0, 2.11, 0.45), (11.0, 0.06, 0.90), wain_m, outline=0.012)
    _add_baked_box(col, "lc_wall_l", (-3.8, 0.5, 2.4), (0.25, 9.0, 5.2), wall_m)
    _add_baked_box(col, "lc_wall_r", (3.8, 0.5, 2.4), (0.25, 9.0, 5.2), wall_m)

    # Daytime laboratory window on left wall
    _add_baked_box(col, "lc_win_fr", (-3.65, 0.4, 2.10), (0.10, 1.50, 1.40), desk_m, outline=0.014)
    _add_baked_box(col, "lc_win_gl", (-3.59, 0.4, 2.10), (0.04, 1.30, 1.20), win_sky)

    # Large green wood-framed chalkboard centered at chalkboard slot (0.0, 2.02, 2.28)
    cb_x, cb_y, cb_z = 0.0, 2.06, 2.28
    cb_w, cb_h = 2.74, 1.54
    _add_baked_box(col, "lc_cb_frame", (cb_x, cb_y + 0.03, cb_z), (cb_w + 0.18, 0.08, cb_h + 0.18), wood_m, outline=0.016)
    _add_baked_box(col, "lc_cb_ledge", (cb_x, cb_y - 0.05, cb_z - cb_h * 0.5 - 0.05), (cb_w + 0.22, 0.16, 0.06), wood_m, outline=0.012)

    chalk_default = diorama_assets.get("chalkboard_default")
    if chalk_default:
        _add_image_sign_board(col, "lc_cb_surface", (cb_x, cb_y, cb_z), cb_w, cb_h, chalk_default, backing_hex="#164E34", outline=0.0)
    else:
        _add_baked_box(col, "lc_cb_surface", (cb_x, cb_y, cb_z), (cb_w, 0.03, cb_h), board_m)

    # Diegetic `▶ FailState SUBSCRIBE` sign neatly above chalkboard
    brand_png = diorama_assets.get("brand_sign")
    if brand_png:
        _add_image_sign_board(
            col,
            "lc_brand_sign",
            (0.0, 2.04, 3.34),
            width=1.42,
            height=0.35,
            image_path=brand_png,
            backing_hex="#0F172A",
            outline=0.012,
        )

    # Flanking Lab Counters with colorful cartoon flasks & test-tube racks
    flask_cols = ("#EF4444", "#22C55E", "#3B82F6", "#FACC15")
    for side_i, cx in enumerate((-1.95, 1.95)):
        _add_baked_box(col, f"lc_cnt_{side_i}", (cx, 1.60, 0.45), (1.15, 0.72, 0.90), desk_m, outline=0.014)
        _add_baked_box(col, f"lc_ctop_{side_i}", (cx, 1.60, 0.92), (1.22, 0.78, 0.06), wain_m, outline=0.012)
        for fi in range(3):
            fx = cx - 0.30 + fi * 0.30
            fm = make_material(f"lc_flk_{side_i}_{fi}", flask_cols[(side_i * 2 + fi) % len(flask_cols)], "cartoon_diorama", "matte")
            _add_baked_sphere(col, f"lc_flkb_{side_i}_{fi}", (fx, 1.56, 1.07), 0.11, fm, u_seg=12, v_seg=10, outline=0.009)
            _add_baked_cyl(col, f"lc_flkn_{side_i}_{fi}", (fx, 1.56, 1.22), 0.04, 0.16, desk_m, segments=10, outline=0.007)


# ---------------------- Environment 4: stage_pitch ---------------------- #

def _build_stage_pitch(col: Any, diorama_assets: Dict[str, Any]) -> None:
    """Bright cartoon wooden stage with pleated red theatrical curtain, mic stand, lectern & audience chairs."""
    floor_m = make_material("sp_aud_fl", "#E2E8F0", "cartoon_diorama", "matte")
    stage_m = make_material("sp_stage", "#D97706", "cartoon_diorama", "matte")
    trim_m = make_material("sp_strim", "#92400E", "cartoon_diorama", "matte")
    curt_a = make_material("sp_curt_a", "#DC2626", "cartoon_diorama", "matte")
    curt_b = make_material("sp_curt_b", "#B91C1C", "cartoon_diorama", "matte")
    gold_m = make_material("sp_gold", "#FACC15", "cartoon_diorama", "gold_coin")
    dark_m = make_material("sp_dark", "#1E293B", "cartoon_diorama", "matte")
    seat_m = make_material("sp_seat", "#3B82F6", "cartoon_diorama", "matte")

    _add_baked_box(col, "sp_aud_floor", (0.0, -1.0, -0.05), (12.0, 12.0, 0.10), floor_m)
    _add_baked_box(col, "sp_stage_deck", (0.0, 0.85, 0.175), (4.8, 3.2, 0.35), stage_m, outline=0.016)
    _add_baked_box(col, "sp_stage_rim", (0.0, -0.76, 0.33), (4.86, 0.08, 0.06), trim_m, outline=0.010)

    # Pleated Red Theatrical Curtain Backdrop
    for pi in range(13):
        px = -2.28 + pi * 0.38
        _add_baked_cyl(col, f"sp_curt_{pi}", (px, 2.38, 2.05), 0.22, 3.45, curt_a if pi % 2 == 0 else curt_b, segments=12, outline=0.012)
    _add_baked_box(col, "sp_valance", (0.0, 2.22, 3.68), (5.0, 0.28, 0.36), curt_b, outline=0.014)

    # Standing Microphone on stage front-left
    _add_baked_cyl(col, "sp_mic_base", (-0.52, -0.22, 0.37), 0.14, 0.04, dark_m, segments=14, outline=0.008)
    _add_baked_cyl(col, "sp_mic_pole", (-0.52, -0.22, 0.92), 0.022, 1.10, dark_m, segments=10, outline=0.006)
    _add_baked_sphere(col, "sp_mic_head", (-0.52, -0.22, 1.50), 0.065, gold_m, u_seg=12, v_seg=10, outline=0.008)

    # Wooden Lectern on stage right
    _add_baked_box(col, "sp_lec_body", (0.75, 0.65, 0.85), (0.58, 0.44, 1.00), trim_m, outline=0.012)
    _add_baked_box(col, "sp_lec_top", (0.75, 0.65, 1.38), (0.68, 0.52, 0.08), stage_m, rot_deg=(16, 0, 0), outline=0.012)

    # Audience Chairs in front row
    for ci, cx in enumerate((-1.25, -0.45, 0.45, 1.25)):
        _add_baked_box(col, f"sp_ch_s_{ci}", (cx, -1.65, 0.26), (0.48, 0.46, 0.08), seat_m, outline=0.010)
        _add_baked_box(col, f"sp_ch_b_{ci}", (cx, -1.44, 0.52), (0.48, 0.08, 0.48), seat_m, outline=0.010)

    brand_png = diorama_assets.get("brand_sign")
    if brand_png:
        _add_image_sign_board(
            col,
            "sp_brand_sign",
            (0.0, 2.08, 3.12),
            width=1.42,
            height=0.35,
            image_path=brand_png,
            backing_hex="#0F172A",
            outline=0.012,
        )


# ---------------------- Main Entry Point ---------------------- #

def build_diorama_environment(
    env_name: str,
    render_style: str = "cartoon_diorama",
    lighting_mood: str = "bright_day",
    scene: Optional[Any] = None,
    col: Optional[Any] = None,
    diorama_assets: Optional[Dict[str, Any]] = None,
    faction_theme: str = "mixed",
    town_state: str = "thriving",
    iron_gate: bool = False,
    num_frames: int = 60,
) -> Dict[str, Any]:
    if not HAS_BPY:
        raise RuntimeError("build_diorama_environment must run inside Blender")
    sc = scene or bpy.context.scene
    target_col = col or sc.collection
    cfg = DIORAMA_ENV_CATALOG[env_name]
    assets = diorama_assets or {}

    setup_diorama_world_and_lights(
        sc,
        target_col,
        is_outdoor=bool(cfg.get("outdoor", True)),
        env_name=env_name,
        num_frames=num_frames,
    )

    if env_name == "town_diorama":
        _build_town_diorama(
            target_col,
            faction_theme=str(faction_theme or "mixed"),
            town_state=str(town_state or "thriving"),
            iron_gate=bool(iron_gate),
            diorama_assets=assets,
            num_frames=num_frames,
        )
    elif env_name == "multi_town_aerial":
        _build_multi_town_aerial(target_col, diorama_assets=assets)
    elif env_name == "lab_chalkboard":
        _build_lab_chalkboard(target_col, diorama_assets=assets)
    elif env_name == "stage_pitch":
        _build_stage_pitch(target_col, diorama_assets=assets)

    return cfg
