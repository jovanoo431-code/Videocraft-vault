#!/usr/bin/env python3
"""
VideoCraft-Vault v5.1 Procedural Pill-Stickman Character Rig & 1024px HD Face Engine.
- Pure-Python catalogs + Host-Python Pillow sprite (1024x1024) & outfit generators (no bpy required).
- Blender-side continuous swept limbs (zero detached sausages!), smooth warm skin,
  multi-tuft hair, clear wireframe glasses, real ergonomic desk chair, and mathematical floor grounding (Z=0).
"""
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
    from mathutils import Vector, Matrix  # type: ignore
    HAS_BPY = True
except ImportError:
    HAS_BPY = False

if HAS_BPY:
    from .materials import add_ink_outline, make_image_sequence_material, make_material
    from .blender_env import set_keyframe_interpolation
    from .props_and_fx import try_import_glb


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
    "confused",
    "intense",
    "tired",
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
    """Render crisp 1024x1024 RGBA transparent 2D cartoon face decal (supersampled from 2048x2048)."""
    if not HAS_PIL:
        raise RuntimeError("Pillow is required to render face sprites")
    sz = 2048
    img = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    if hood_shadow:
        d.ellipse([480, 400, 1568, 1640], fill=(12, 14, 20, 235))
        if expr in ("shocked", "manic_grin"):
            d.ellipse([720, 840, 860, 940], fill=(248, 250, 252, 240))
            d.ellipse([1188, 840, 1328, 940], fill=(248, 250, 252, 240))
        return img.resize((1024, 1024), Image.Resampling.LANCZOS)

    ink = (18, 20, 26, 255)
    white = (255, 255, 255, 255)
    tongue = (232, 92, 108, 255)
    mouth_fill = (38, 16, 24, 255)

    gx = max(-42, min(42, int(gaze_xy[0] * 42)))
    gy = max(-32, min(32, int(gaze_xy[1] * 32)))

    # Well-spaced expressive eyes (centered symmetrically at x=664, x=1384, y=820)
    lx, rx, ey = 664, 1384, 820
    eye_rx = 152
    eye_ry = 176 if expr in ("shocked", "worried", "intense", "confused") else (136 if expr == "smug" else 154)

    for cx in (lx, rx):
        if blink or expr == "happy":
            arc_y = ey + 28
            if expr == "happy" and not blink:
                d.arc([cx - 134, arc_y - 96, cx + 134, arc_y + 72], start=195, end=345, fill=ink, width=46)
            else:
                d.line([cx - 134, arc_y, cx + 134, arc_y + 4], fill=ink, width=44)
        elif expr == "sad_curb":
            d.arc([cx - 124, ey - 26, cx + 124, ey + 92], start=15, end=165, fill=ink, width=42)
        else:
            d.ellipse([cx - eye_rx, ey - eye_ry, cx + eye_rx, ey + eye_ry], fill=white, outline=ink, width=32)
            # Half-lidded sleepy eyes ONLY for explicit deadpan/tired (never on shocked/worried/confused/intense!)
            if expr in ("deadpan", "tired"):
                d.rectangle([cx - eye_rx - 12, ey - eye_ry - 16, cx + eye_rx + 12, ey - 24], fill=(0, 0, 0, 0))
                d.line([cx - eye_rx - 4, ey - 24, cx + eye_rx + 4, ey - 24], fill=ink, width=38)
            p_r = 46 if expr == "shocked" else (58 if expr == "intense" else 68)
            d.ellipse([cx + gx - p_r, ey + gy - p_r + 10, cx + gx + p_r, ey + gy + p_r + 10], fill=ink)
            # Crisp catchlights so eyes always read alive on mobile
            d.ellipse([cx + gx - 26, ey + gy - 30, cx + gx + 22, ey + gy + 18], fill=white)
            d.ellipse([cx + gx + 18, ey + gy + 22, cx + gx + 38, ey + gy + 42], fill=white)

    # Thick expressive eyebrows (readable even in 2-shot on phone)
    if expr in ("angry", "intense"):
        d.line([lx - 156, ey - 262, lx + 136, ey - 166], fill=ink, width=62)
        d.line([rx - 136, ey - 166, rx + 156, ey - 262], fill=ink, width=62)
    elif expr in ("worried", "sad_curb"):
        d.line([lx - 154, ey - 162, lx + 136, ey - 266], fill=ink, width=58)
        d.line([rx - 136, ey - 266, rx + 154, ey - 162], fill=ink, width=58)
    elif expr == "confused":
        d.arc([lx - 150, ey - 320, lx + 140, ey - 170], start=195, end=345, fill=ink, width=58)
        d.line([rx - 136, ey - 196, rx + 148, ey - 172], fill=ink, width=58)
    elif expr == "smug":
        d.arc([lx - 144, ey - 292, lx + 136, ey - 144], start=195, end=340, fill=ink, width=56)
        d.line([rx - 132, ey - 196, rx + 144, ey - 210], fill=ink, width=56)
    elif expr == "shocked":
        d.arc([lx - 156, ey - 356, lx + 156, ey - 180], start=190, end=350, fill=ink, width=60)
        d.arc([rx - 156, ey - 356, rx + 156, ey - 180], start=190, end=350, fill=ink, width=60)
    elif expr != "happy":
        d.line([lx - 138, ey - 224, lx + 132, ey - 224], fill=ink, width=52)
        d.line([rx - 132, ey - 224, rx + 138, ey - 224], fill=ink, width=52)

    # Bold cartoon mouth centered at x=1024, y=1360
    mx, my = 1024, 1360
    if mouth_state == "open":
        mw = 248 if expr in ("shocked", "angry", "manic_grin", "intense") else 196
        mh = 186 if expr == "shocked" else 138
        d.rounded_rectangle([mx - mw, my - mh // 2, mx + mw, my + mh], radius=74, fill=mouth_fill, outline=ink, width=36)
        d.pieslice([mx - mw // 2, my + 16, mx + mw // 2, my + mh], start=180, end=360, fill=tongue)
        if expr in ("happy", "manic_grin", "angry", "intense"):
            d.rectangle([mx - mw + 38, my - mh // 2 + 24, mx + mw - 38, my - mh // 2 + 68], fill=white)
    elif mouth_state == "half":
        mw, mh = 178, 86
        d.rounded_rectangle([mx - mw, my - mh // 2, mx + mw, my + mh], radius=44, fill=mouth_fill, outline=ink, width=32)
        if expr in ("happy", "smug", "manic_grin"):
            d.rectangle([mx - mw + 28, my - mh // 2 + 16, mx + mw - 28, my - mh // 2 + 44], fill=white)
    else:
        if expr in ("happy", "smug", "manic_grin"):
            if expr == "manic_grin":
                d.chord([mx - 268, my - 148, mx + 268, my + 148], start=0, end=180, fill=white, outline=ink, width=40)
            elif expr == "smug":
                d.arc([mx - 172, my - 68, mx + 196, my + 68], start=10, end=155, fill=ink, width=48)
            else:
                d.arc([mx - 204, my - 92, mx + 204, my + 92], start=12, end=168, fill=ink, width=48)
        elif expr in ("worried", "sad_curb", "angry", "intense"):
            d.arc([mx - 192, my - 24, mx + 192, my + 156], start=195, end=345, fill=ink, width=48)
        elif expr == "confused":
            d.arc([mx - 140, my - 20, mx + 60, my + 56], start=10, end=170, fill=ink, width=44)
            d.arc([mx + 20, my - 12, mx + 160, my + 64], start=190, end=350, fill=ink, width=44)
        elif expr == "shocked":
            d.ellipse([mx - 96, my - 84, mx + 96, my + 104], fill=mouth_fill, outline=ink, width=40)
        else:
            d.line([mx - 154, my + 12, mx + 154, my + 12], fill=ink, width=44)

    if sweat_drop:
        sdx, sdy = 1660, 540
        d.polygon([(sdx, sdy - 168), (sdx - 102, sdy + 36), (sdx + 102, sdy + 36)], fill=(56, 189, 248, 255))
        d.ellipse([sdx - 102, sdy - 28, sdx + 102, sdy + 150], fill=(56, 189, 248, 255))
        d.arc([sdx - 102, sdy - 36, sdx + 102, sdy + 150], start=0, end=180, fill=ink, width=28)
        d.line([(sdx, sdy - 168), (sdx - 102, sdy + 36)], fill=ink, width=28)
        d.line([(sdx, sdy - 168), (sdx + 102, sdy + 36)], fill=ink, width=28)
        d.ellipse([sdx - 44, sdy + 24, sdx - 8, sdy + 72], fill=(224, 242, 254, 255))

    return img.resize((1024, 1024), Image.Resampling.LANCZOS)


def generate_actor_face_sequence(
    actor_spec: Dict[str, Any],
    cast_spec: Dict[str, Any],
    envelope_slice: List[float],
    num_frames: int,
    out_dir: Path,
    seed: int,
    precheck_only: bool = False,
) -> Dict[str, Any]:
    """Generate cached 1024x1024 RGBA PNG sequence for lip-flap + seeded blinking."""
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
        for y in range(0, 512, 22):
            for x in range(0, 512, 28):
                d.arc([x, y, x + 22, y + 16], 0, 180, fill=dark, width=3)
        d.rectangle([0, 0, 512, 62], fill=dark)
    elif style == "hoodie":
        d.rounded_rectangle([168, 310, 344, 430], radius=24, fill=dark, outline=_clamp_rgb(base, 0.45), width=4)
        d.line([232, 40, 224, 210], fill=(244, 244, 245), width=9)
        d.line([280, 40, 288, 210], fill=(244, 244, 245), width=9)
        d.ellipse([216, 206, 232, 224], fill=acc)
        d.ellipse([280, 206, 296, 224], fill=acc)
    elif style == "shirt_tie":
        d.polygon([(190, 0), (256, 86), (322, 0)], fill=(248, 250, 252))
        d.polygon([(242, 72), (270, 72), (278, 330), (256, 370), (234, 330)], fill=acc, outline=(18, 20, 24), width=4)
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
        d.arc([190, -25, 322, 55], 0, 180, fill=light, width=10)

    img.save(out_path, format="PNG", optimize=False)
    return str(out_path.resolve())


# ---------------------- Continuous Blender Geometry Builders ---------------------- #

def _link_obj(col: Any, obj: Any, parent: Optional[Any] = None) -> Any:
    col.objects.link(obj)
    if parent is not None:
        obj.parent = parent
    return obj


def _make_capsule_mesh(
    name: str,
    radius: float,
    height: float,
    mat: Any,
    outline: bool = True,
    outline_thickness: float = 0.008,
) -> Any:
    mesh = bpy.data.meshes.new(name + "_mesh")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=14, radius=radius)
    half_cyl = max(0.01, (height - 2.0 * radius) * 0.5)
    for v in bm.verts:
        if v.co.z > 0.0:
            v.co.z += half_cyl
        else:
            v.co.z -= half_cyl
    bm.to_mesh(mesh)
    bm.free()
    uv_layer = mesh.uv_layers.new(name="UVMap")
    min_z = min((v.co.z for v in mesh.vertices), default=-0.3)
    max_z = max((v.co.z for v in mesh.vertices), default=0.3)
    span_z = max(0.01, max_z - min_z)
    for poly in mesh.polygons:
        for li in poly.loop_indices:
            co = mesh.vertices[mesh.loops[li].vertex_index].co
            ang = math.atan2(co.x, -co.y)
            u = 0.5 + (ang / math.pi) * 0.5
            v = (co.z - min_z) / span_z
            uv_layer.data[li].uv = (u, v)
        poly.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    if outline:
        add_ink_outline(obj, thickness=outline_thickness)
    return obj


def _catmull_chain(pts: List[Tuple[float, float, float]], subdivisions: int = 8) -> List[Any]:
    """Subdivide a 3-point shoulder->elbow->wrist limb gently so elbows/knees bend smoothly."""
    vs = [Vector(p) for p in pts]
    if len(vs) < 3:
        return vs
    p0, p1, p2 = vs[0], vs[1], vs[2]
    out: List[Vector] = []
    # Smooth quadratic Bezier around elbow/knee (p1 as control weight)
    for i in range(subdivisions + 1):
        t = i / float(subdivisions)
        # Blend linear segments slightly with quadratic Bezier so elbows hold bend without sagging
        if t <= 0.5:
            p_lin = p0.lerp(p1, t * 2.0)
        else:
            p_lin = p1.lerp(p2, (t - 0.5) * 2.0)
        p_bez = ((1 - t) ** 2) * p0 + 2 * (1 - t) * t * p1 + (t ** 2) * p2
        out.append(p_lin.lerp(p_bez, 0.45))
    return out


def _make_continuous_limb(
    name: str,
    pts: List[Tuple[float, float, float]],
    radius: float,
    mat: Any,
    outline: bool = True,
    outline_thickness: float = 0.0055,
) -> Any:
    """Build ONE single unbroken smooth tube with domed caps across shoulder->elbow->wrist or hip->knee->ankle."""
    curve_pts = _catmull_chain(pts, subdivisions=10)
    mesh = bpy.data.meshes.new(name + "_mesh")
    bm = bmesh.new()
    segs = 14

    rings: List[List[Any]] = []
    prev_up = Vector((0.0, 0.0, 1.0))
    for idx, p in enumerate(curve_pts):
        if idx == 0:
            tangent = (curve_pts[1] - curve_pts[0]).normalized()
        elif idx == len(curve_pts) - 1:
            tangent = (curve_pts[-1] - curve_pts[-2]).normalized()
        else:
            tangent = (curve_pts[idx + 1] - curve_pts[idx - 1]).normalized()
        if tangent.length < 1e-6:
            tangent = Vector((0.0, 0.0, -1.0))

        ref = Vector((1.0, 0.0, 0.0)) if abs(tangent.dot(prev_up)) > 0.92 else prev_up
        side = tangent.cross(ref).normalized()
        up = side.cross(tangent).normalized()
        prev_up = up

        ring = []
        for s in range(segs):
            ang = s * (math.tau / segs)
            offset = (side * math.cos(ang) + up * math.sin(ang)) * radius
            ring.append(bm.verts.new(p + offset))
        rings.append(ring)

    for ri in range(len(rings) - 1):
        r0 = rings[ri]
        r1 = rings[ri + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            f = bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
            f.smooth = True

    # Domed end caps (zero inverted normals for clean Solidify ink outline)
    t_start = (curve_pts[0] - curve_pts[1]).normalized()
    v_cap0 = bm.verts.new(curve_pts[0] + t_start * (radius * 0.72))
    for s in range(segs):
        sn = (s + 1) % segs
        f = bm.faces.new((rings[0][sn], rings[0][s], v_cap0))
        f.smooth = True

    t_end = (curve_pts[-1] - curve_pts[-2]).normalized()
    v_cap1 = bm.verts.new(curve_pts[-1] + t_end * (radius * 0.72))
    for s in range(segs):
        sn = (s + 1) % segs
        f = bm.faces.new((rings[-1][s], rings[-1][sn], v_cap1))
        f.smooth = True

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    if outline:
        add_ink_outline(obj, thickness=outline_thickness)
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


def _add_hair(col: Any, head_obj: Any, hair_style: str, hair_mat: Any) -> None:
    """Sculpted multi-tuft stylized hair replacing flat swim-cap blobs."""
    if hair_style in ("bald", "hooded_none"):
        return

    if hair_style == "short_neat":
        # Swept crown + layered side locks + sculpted front fringe tuft
        tufts = [
            ((0.0, 0.04, 0.16), (0.245, 0.44), (1.03, 0.95, 0.48), (0.10, 0.0, 0.0)),
            ((-0.11, -0.06, 0.22), (0.10, 0.22), (1.0, 0.9, 0.55), (-0.25, 0.0, -0.25)),
            ((0.02, -0.08, 0.24), (0.11, 0.24), (1.0, 0.9, 0.55), (-0.30, 0.0, 0.15)),
            ((0.12, -0.05, 0.21), (0.095, 0.20), (1.0, 0.9, 0.52), (-0.22, 0.0, 0.30)),
        ]
        for idx, (loc, (r, h), sc, rot) in enumerate(tufts):
            t = _make_capsule_mesh(f"{head_obj.name}_hn{idx}", r, h, hair_mat, outline_thickness=0.007)
            t.scale = sc
            t.location = loc
            t.rotation_euler = rot
            _link_obj(col, t, head_obj)

    elif hair_style == "side_part":
        tufts = [
            ((-0.02, 0.04, 0.16), (0.25, 0.44), (1.04, 0.96, 0.48), (0.12, 0.14, 0.0)),
            ((0.08, -0.10, 0.23), (0.11, 0.28), (1.2, 0.85, 0.45), (-0.24, -0.25, 0.15)),
            ((-0.16, 0.0, 0.16), (0.085, 0.22), (0.7, 0.9, 0.8), (0.0, 0.18, 0.0)),
        ]
        for idx, (loc, (r, h), sc, rot) in enumerate(tufts):
            t = _make_capsule_mesh(f"{head_obj.name}_hs{idx}", r, h, hair_mat, outline_thickness=0.007)
            t.scale = sc
            t.location = loc
            t.rotation_euler = rot
            _link_obj(col, t, head_obj)

    elif hair_style == "spiky":
        base = _make_capsule_mesh(f"{head_obj.name}_hb", 0.235, 0.34, hair_mat, outline_thickness=0.007)
        base.scale = (1.02, 0.95, 0.48)
        base.location = (0.0, 0.04, 0.14)
        _link_obj(col, base, head_obj)
        for idx, (px, py, pz, rx, ry) in enumerate([
            (-0.12, -0.05, 0.27, -0.35, -0.38),
            (0.0, -0.07, 0.31, -0.45, 0.0),
            (0.12, -0.04, 0.27, -0.35, 0.38),
            (-0.08, 0.07, 0.28, 0.25, -0.22),
            (0.08, 0.07, 0.28, 0.25, 0.22),
        ]):
            sp = _make_continuous_limb(f"{head_obj.name}_spk{idx}", [(px, py, pz - 0.06), (px, py, pz + 0.02), (px + ry * 0.14, py + rx * 0.10, pz + 0.12)], 0.048, hair_mat, outline_thickness=0.006)
            _link_obj(col, sp, head_obj)

    elif hair_style == "curly_top":
        for idx, (px, py, pz, r) in enumerate([
            (-0.14, -0.04, 0.21, 0.105),
            (0.0, -0.07, 0.24, 0.125),
            (0.14, -0.04, 0.21, 0.105),
            (-0.12, 0.09, 0.20, 0.11),
            (0.12, 0.09, 0.20, 0.11),
            (0.0, 0.15, 0.19, 0.115),
            (-0.18, 0.02, 0.14, 0.085),
            (0.18, 0.02, 0.14, 0.085),
        ]):
            pu = _make_capsule_mesh(f"{head_obj.name}_curl{idx}", r, r * 2.0, hair_mat, outline_thickness=0.007)
            pu.location = (px, py, pz)
            _link_obj(col, pu, head_obj)

    elif hair_style == "bob":
        # Rounded back + thick side curtains + bangs framing face cleanly
        for idx, (loc, (r, h), sc, rot) in enumerate([
            ((0.0, 0.07, 0.08), (0.265, 0.42), (1.06, 0.90, 0.78), (0.05, 0.0, 0.0)),
            ((-0.20, -0.04, 0.04), (0.095, 0.34), (0.85, 0.95, 1.0), (0.0, 0.08, 0.0)),
            ((0.20, -0.04, 0.04), (0.095, 0.34), (0.85, 0.95, 1.0), (0.0, -0.08, 0.0)),
            ((0.0, -0.09, 0.20), (0.14, 0.32), (1.45, 0.75, 0.42), (-0.22, 0.0, 0.0)),
        ]):
            t = _make_capsule_mesh(f"{head_obj.name}_bob{idx}", r, h, hair_mat, outline_thickness=0.007)
            t.scale = sc
            t.location = loc
            t.rotation_euler = rot
            _link_obj(col, t, head_obj)


def _add_wireframe_glasses(col: Any, root_name: str, head: Any, dark_m: Any, render_style: str) -> None:
    """Pure open dark wireframe frames centered strictly over the eyes (ZERO lens mesh -> 100% crisp pupils!)."""
    # Thin curved nose bridge centered between eye sockets
    br = _make_continuous_limb(
        f"{root_name}_gl_bridge",
        [(-0.020, -0.256, 0.036), (0.0, -0.264, 0.042), (0.020, -0.256, 0.036)],
        0.0055,
        dark_m,
        outline=False,
    )
    _link_obj(col, br, head)

    for side, cx, sign in (("L", -0.075, -1.0), ("R", 0.075, 1.0)):
        # Slim 16-segment dark loop hugging face curvature cleanly around pupil & eyebrow
        pts = []
        rx, rz = 0.056, 0.041
        n_seg = 16
        for k in range(n_seg + 1):
            a = k * (math.tau / n_seg)
            px = cx + rx * math.cos(a)
            x_rel = px - cx
            py = -0.256 + 0.012 * ((x_rel / rx) ** 2)
            pz = 0.031 + rz * math.sin(a)
            pts.append((px, py, pz))
        for idx in range(len(pts) - 1):
            p0, p1 = pts[idx], pts[idx + 1]
            pmid = ((p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5, (p0[2] + p1[2]) * 0.5)
            seg = _make_continuous_limb(f"{root_name}_gl_{side}_{idx}", [p0, pmid, p1], 0.0055, dark_m, outline=False)
            _link_obj(col, seg, head)
        # Sleek temple arm reaching toward ear
        arm = _make_continuous_limb(
            f"{root_name}_gl_arm_{side}",
            [(cx + sign * rx, -0.244, 0.035), (sign * 0.215, -0.135, 0.036), (sign * 0.242, -0.02, 0.034)],
            0.0050,
            dark_m,
            outline=False,
        )
        _link_obj(col, arm, head)


def _add_accessories(
    col: Any,
    root: Any,
    head: Any,
    r_hand: Any,
    accessories: List[str],
    render_style: str,
    accent_hex: str,
) -> None:
    dark_m = make_material(f"{root.name}_acc_dark", "#1E293B", render_style, "brushed_metal", 0.35, 0.4)
    acc_m = make_material(f"{root.name}_acc_pop", accent_hex or "#FACC15", render_style, "matte", 0.45)

    for acc in accessories:
        if acc == "headphones":
            # Sleek matte graphite/black studio headphones (NO yellow cheek balls!)
            cup_dark = make_material(f"{root.name}_hp_shell", "#111827", render_style, "brushed_metal", 0.28, 0.55)
            pad_dark = make_material(f"{root.name}_hp_pad", "#090D16", render_style, "matte", 0.85)
            ring_acc = make_material(f"{root.name}_hp_ring", accent_hex or "#38BDF8", render_style, "neon_emission", emission_strength=1.4)
            for side_lbl, sx_sign in (("L", -1.0), ("R", 1.0)):
                # Outer matte black ear cup flattened neatly against ear
                cup = _make_capsule_mesh(f"{root.name}_hp_{side_lbl}", 0.068, 0.136, cup_dark, outline_thickness=0.005)
                cup.scale = (0.36, 0.86, 0.96)
                cup.location = (sx_sign * 0.258, 0.0, 0.005)
                _link_obj(col, cup, head)
                # Inner soft dark ear cushion
                pad = _make_capsule_mesh(f"{root.name}_hpp_{side_lbl}", 0.064, 0.128, pad_dark, outline=False)
                pad.scale = (0.28, 0.82, 0.92)
                pad.location = (sx_sign * 0.246, 0.0, 0.005)
                _link_obj(col, pad, head)
                # Thin outer LED accent ring
                ring = _make_capsule_mesh(f"{root.name}_hpr_{side_lbl}", 0.046, 0.092, ring_acc, outline=False)
                ring.scale = (0.18, 0.72, 0.80)
                ring.location = (sx_sign * 0.278, 0.0, 0.005)
                _link_obj(col, ring, head)
            # Slim graphite headband arching cleanly OVER hair crown (z=0.365)
            arc = _make_continuous_limb(
                f"{root.name}_hp_arc",
                [(-0.260, 0.0, 0.05), (-0.19, 0.0, 0.30), (0.0, 0.0, 0.375), (0.19, 0.0, 0.30), (0.260, 0.0, 0.05)],
                0.018,
                cup_dark,
                outline_thickness=0.004,
            )
            _link_obj(col, arc, head)

        elif acc == "hard_hat":
            hat_m = make_material(f"{root.name}_hardhat_m", "#F59E0B", render_style, "matte", 0.3)
            dome = _make_capsule_mesh(f"{root.name}_hat_dome", 0.272, 0.36, hat_m, outline_thickness=0.007)
            dome.scale = (1.06, 1.04, 0.60)
            dome.location = (0.0, 0.0, 0.15)
            _link_obj(col, dome, head)
            brim = _make_capsule_mesh(f"{root.name}_hat_brim", 0.26, 0.54, hat_m, outline_thickness=0.006)
            brim.scale = (1.08, 1.25, 0.08)
            brim.location = (0.0, -0.06, 0.10)
            _link_obj(col, brim, head)

        elif acc == "beanie":
            bean_m = make_material(f"{root.name}_beanie_m", accent_hex or "#EF4444", render_style, "matte", 0.85)
            cap = _make_capsule_mesh(f"{root.name}_beanie", 0.266, 0.34, bean_m, outline_thickness=0.007)
            cap.scale = (1.04, 1.02, 0.65)
            cap.location = (0.0, 0.01, 0.15)
            _link_obj(col, cap, head)

        elif acc == "glasses":
            _add_wireframe_glasses(col, root.name, head, dark_m, render_style)

        elif acc == "megaphone":
            mega_m = make_material(f"{root.name}_mega_m", "#F97316", render_style, "matte", 0.32)
            dark_grip = make_material(f"{root.name}_mega_g", "#1E293B", render_style, "matte", 0.45)
            mesh = bpy.data.meshes.new(f"{root.name}_mega_mesh")
            bm = bmesh.new()
            # Cone angled slightly outward (-26 deg Z) so megaphone cone silhouette is always readable from front/wide cams
            bmesh.ops.create_cone(bm, cap_ends=True, segments=18, radius1=0.040, radius2=0.135, depth=0.32)
            bm.to_mesh(mesh)
            bm.free()
            mg = bpy.data.objects.new(f"{root.name}_megaphone", mesh)
            mg.data.materials.append(mega_m)
            add_ink_outline(mg, 0.0065)
            mg.location = (0.06, -0.16, 0.035)
            mg.rotation_euler = (math.radians(84), 0.0, math.radians(-26))
            _link_obj(col, mg, r_hand)
            _add_chair_box(col, r_hand, f"{root.name}_mega_grip", (0.0, -0.05, -0.02), (0.036, 0.045, 0.11), dark_grip, outline=False)

        elif acc == "smartphone":
            ph_m = make_material(f"{root.name}_phone_m", "#0F172A", render_style, "brushed_metal", 0.25)
            mesh = bpy.data.meshes.new(f"{root.name}_phone_mesh")
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1.0)
            bm.to_mesh(mesh)
            bm.free()
            ph = bpy.data.objects.new(f"{root.name}_phone", mesh)
            ph.data.materials.append(ph_m)
            add_ink_outline(ph, 0.006)
            ph.scale = (0.09, 0.018, 0.17)
            ph.location = (0.0, -0.06, -0.03)
            _link_obj(col, ph, r_hand)

        elif acc == "hood_shadow":
            hood_m = make_material(f"{root.name}_hood_m", "#111827", render_style, "matte", 0.85)
            hood = _make_capsule_mesh(f"{root.name}_hood", 0.30, 0.56, hood_m, outline_thickness=0.008)
            hood.scale = (1.06, 1.06, 0.96)
            hood.location = (0.0, 0.04, 0.02)
            _link_obj(col, hood, head)


def _add_chair_box(col: Any, parent: Any, name: str, loc: Tuple[float, float, float], dims: Tuple[float, float, float], mat: Any, rot_deg=(0, 0, 0), outline=True) -> Any:
    mesh = bpy.data.meshes.new(name + "_m")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.scale = dims
    obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    obj.data.materials.append(mat)
    _link_obj(col, obj, parent)
    if outline:
        add_ink_outline(obj, 0.007)
    return obj


def _build_desk_chair(col: Any, root: Any, render_style: str, accent_hex: str) -> None:
    """Build real ergonomic office/gaming chair grounded on Z=0 directly beneath sitting actor."""
    glb = try_import_glb("office_chair", col, loc=(0.0, 0.0, 0.0), scale=1.0, target_height=1.18)
    if glb is not None:
        glb.parent = root
        return
    chr_m = make_material(f"{root.name}_chair_blk", "#1E293B", render_style, "matte", 0.45)
    acc_m = make_material(f"{root.name}_chair_acc", accent_hex or "#7C3AED", render_style, "matte", 0.48)
    metal_m = make_material(f"{root.name}_chair_mtl", "#94A3B8", render_style, "brushed_metal", 0.25, 0.85)

    chair = bpy.data.objects.new(f"{root.name}_OfficeChair", None)
    _link_obj(col, chair, root)

    # 5-star caster legs grounded cleanly on Z=0
    for i in range(5):
        ang = i * (math.tau / 5.0)
        leg = _make_continuous_limb(
            f"{root.name}_cleg_{i}",
            [(0.0, 0.0, 0.11), (0.14 * math.cos(ang), 0.14 * math.sin(ang), 0.06), (0.28 * math.cos(ang), 0.28 * math.sin(ang), 0.045)],
            0.022,
            metal_m,
            outline=False,
        )
        _link_obj(col, leg, chair)
        wheel = _make_capsule_mesh(f"{root.name}_cwhl_{i}", 0.025, 0.05, chr_m, outline=False)
        wheel.location = (0.28 * math.cos(ang), 0.28 * math.sin(ang), 0.025)
        _link_obj(col, wheel, chair)

    # Chrome gas stem
    stem = _make_continuous_limb(f"{root.name}_cstem", [(0.0, 0.0, 0.10), (0.0, 0.0, 0.26), (0.0, 0.0, 0.42)], 0.028, metal_m, outline=False)
    _link_obj(col, stem, chair)

    # Seat cushion (centered under actor hips at Z=0.45)
    _add_chair_box(col, chair, f"{root.name}_cseat", (0.0, -0.04, 0.44), (0.50, 0.50, 0.09), chr_m)
    # Sleek low-profile backrest (+Y behind sitting actor — never sticks up like a paddle in closeup_reaction!)
    _add_chair_box(col, chair, f"{root.name}_cback", (0.0, 0.22, 0.72), (0.44, 0.08, 0.48), chr_m, rot_deg=(-8, 0, 0))
    _add_chair_box(col, chair, f"{root.name}_cstripe", (0.0, 0.18, 0.74), (0.16, 0.04, 0.34), acc_m, rot_deg=(-8, 0, 0), outline=False)
    # Armrests
    for side, ax in (("L", -0.27), ("R", 0.27)):
        _add_chair_box(col, chair, f"{root.name}_carm_v_{side}", (ax, 0.02, 0.54), (0.04, 0.06, 0.18), metal_m, outline=False)
        _add_chair_box(col, chair, f"{root.name}_carm_t_{side}", (ax, -0.02, 0.64), (0.07, 0.28, 0.04), chr_m, outline=False)


def _build_curb_seat_step(col: Any, root: Any, render_style: str) -> None:
    """Build solid concrete raised 3D curb step right beneath sitting actor (prevents mid-air squats!)."""
    curb_m = make_material(f"{root.name}_curb_step", "#CBD5E1", render_style, "concrete", 0.85)
    trim_m = make_material(f"{root.name}_curb_trim", "#94A3B8", render_style, "concrete", 0.85)
    _add_chair_box(col, root, f"{root.name}_curb_blk", (0.0, 0.10, 0.14), (1.45, 0.56, 0.28), curb_m, outline=True)
    _add_chair_box(col, root, f"{root.name}_curb_cap", (0.0, 0.10, 0.285), (1.48, 0.58, 0.035), trim_m, outline=False)


# Local-space pose kinematics: torso tilt/yaw, head tilt/yaw, L/R continuous arm points relative to shoulder
POSE_KINEMATICS: Dict[str, Dict[str, Any]] = {
    "stand_idle": {
        "torso_deg": (1, 0, 0),
        "head_deg": (0, 0, 0),
        "arm_L": [(0.0, 0.0, 0.0), (-0.07, -0.04, -0.22), (-0.08, -0.14, -0.43)],
        "arm_R": [(0.0, 0.0, 0.0), (0.07, -0.04, -0.22), (0.08, -0.14, -0.43)],
    },
    "talk_gesturing": {
        "torso_deg": (3, 0, 0),
        "head_deg": (-4, 0, 4),
        "arm_L": [(0.0, 0.0, 0.0), (-0.06, -0.10, -0.20), (-0.03, -0.27, -0.14)],
        "arm_R": [(0.0, 0.0, 0.0), (0.07, -0.12, -0.18), (0.04, -0.31, -0.08)],
    },
    "point_up": {
        "torso_deg": (2, 0, -6),
        "head_deg": (-6, 0, 4),
        "arm_L": [(0.0, 0.0, 0.0), (-0.09, -0.05, -0.22), (-0.10, -0.14, -0.43)],
        "arm_R": [(0.0, 0.0, 0.0), (0.24, -0.14, 0.14), (0.28, -0.20, 0.42)],
    },
    "arms_raised_celebrate": {
        "torso_deg": (-5, 0, 0),
        "head_deg": (-10, 0, 0),
        "arm_L": [(0.0, 0.0, 0.0), (-0.26, -0.10, 0.18), (-0.32, -0.14, 0.44)],
        "arm_R": [(0.0, 0.0, 0.0), (0.26, -0.10, 0.18), (0.32, -0.14, 0.44)],
    },
    "sit_desk_lean": {
        "torso_deg": (10, 0, 0),
        "head_deg": (-8, 0, 0),
        "arm_L": [(0.0, 0.0, 0.0), (-0.06, -0.18, -0.18), (-0.02, -0.40, -0.15)],
        "arm_R": [(0.0, 0.0, 0.0), (0.06, -0.18, -0.18), (0.02, -0.40, -0.15)],
    },
    "sit_curb_sad": {
        "torso_deg": (18, 0, 0),
        "head_deg": (14, 0, 0),
        "arm_L": [(0.0, 0.0, 0.0), (-0.08, -0.16, -0.18), (-0.02, -0.26, -0.32)],
        "arm_R": [(0.0, 0.0, 0.0), (0.08, -0.16, -0.18), (0.02, -0.26, -0.32)],
    },
    "hands_on_head_panic": {
        "torso_deg": (-6, 0, 0),
        "head_deg": (-10, 0, 0),
        "arm_L": [(0.0, 0.0, 0.0), (-0.27, -0.10, 0.18), (-0.095, -0.04, 0.36)],
        "arm_R": [(0.0, 0.0, 0.0), (0.27, -0.10, 0.18), (0.095, -0.04, 0.36)],
    },
    "window_peek": {
        "torso_deg": (6, 0, -8),
        "head_deg": (-3, 0, 10),
        "arm_L": [(0.0, 0.0, 0.0), (-0.08, -0.12, -0.18), (-0.04, -0.24, -0.08)],
        "arm_R": [(0.0, 0.0, 0.0), (0.07, -0.05, -0.22), (0.08, -0.13, -0.42)],
    },
    "pull_lever": {
        "torso_deg": (12, 0, -14),
        "head_deg": (-4, 0, 10),
        "arm_L": [(0.0, 0.0, 0.0), (-0.08, -0.06, -0.24), (-0.08, -0.12, -0.44)],
        "arm_R": [(0.0, 0.0, 0.0), (0.10, -0.24, -0.08), (0.12, -0.44, 0.04)],
    },
    "hold_megaphone": {
        "torso_deg": (4, 0, 0),
        "head_deg": (-4, 0, 0),
        "arm_L": [(0.0, 0.0, 0.0), (-0.07, -0.04, -0.22), (-0.08, -0.12, -0.43)],
        "arm_R": [(0.0, 0.0, 0.0), (0.14, -0.16, -0.02), (0.11, -0.28, 0.16)],
    },
}


def _deg(t: Tuple[float, float, float]) -> Tuple[float, float, float]:
    return (math.radians(t[0]), math.radians(t[1]), math.radians(t[2]))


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
    lighting_mood: str = "bright_day",
    cam_loc: Optional[Tuple[float, float, float]] = None,
    cam_view: str = "hero_med",
) -> Any:
    """Build articulated Pill-Stickman with continuous swept limbs & floor/chair grounding."""
    if not HAS_BPY:
        raise RuntimeError("build_character must run inside Blender")
    scene = bpy.context.scene
    target_col = col or scene.collection
    aid = str(actor_spec["id"])
    pose_name = str(actor_spec.get("pose", "stand_idle"))
    kpose = POSE_KINEMATICS.get(pose_name, POSE_KINEMATICS["stand_idle"])
    speaking = bool(actor_spec.get("speaking", False))

    base_loc = list(slot_tf.get("loc", [0.0, 0.0, 0.0]))
    off = actor_spec.get("offset") or [0.0, 0.0, 0.0]
    loc = (base_loc[0] + float(off[0]), base_loc[1] + float(off[1]), base_loc[2] + float(off[2]))
    yaw_deg = float(slot_tf.get("rot_z_deg", 0.0))
    is_desk_sit = pose_name == "sit_desk_lean"
    is_curb_sit = pose_name == "sit_curb_sad"
    head_look_yaw_deg = 0.0

    if look_target_loc is not None:
        dx = look_target_loc[0] - loc[0]
        dy = look_target_loc[1] - loc[1]
        if abs(dx) > 1e-3 or abs(dy) > 1e-3:
            target_yaw = math.degrees(math.atan2(dx, -dy))
            if is_desk_sit:
                # Keep OfficeChair anchored facing desk; turn seated actor's head toward friend/camera!
                rel = ((target_yaw - yaw_deg + 180.0) % 360.0) - 180.0
                if cam_view == "two_shot" and cam_loc is not None:
                    cam_yaw = math.degrees(math.atan2(cam_loc[0] - loc[0], -(cam_loc[1] - loc[1])))
                    cam_rel = ((cam_yaw - yaw_deg + 180.0) % 360.0) - 180.0
                    rel = rel * 0.65 + cam_rel * 0.35
                head_look_yaw_deg = max(-42.0, min(42.0, rel))
            elif cam_view == "two_shot" and cam_loc is not None:
                # Open 3/4 theatrical framing: rotate body ~30 deg toward camera so never rigid 90-deg profile
                cam_yaw = math.degrees(math.atan2(cam_loc[0] - loc[0], -(cam_loc[1] - loc[1])))
                diff_cam = ((cam_yaw - target_yaw + 180.0) % 360.0) - 180.0
                shift = max(-32.0, min(32.0, diff_cam * 0.42))
                yaw_deg = target_yaw + shift
                head_look_yaw_deg = max(-22.0, min(22.0, -shift * 0.45))
            else:
                yaw_deg = target_yaw

    root = bpy.data.objects.new(f"Actor_{aid}", None)
    root.location = loc
    root.rotation_euler = (0.0, 0.0, math.radians(yaw_deg))
    _link_obj(target_col, root)

    skin_hex = cast_spec.get("skin", "#F4C8A8")
    hair_hex = cast_spec.get("hair_color", "#2B2118")
    out_hex = cast_spec.get("outfit_color", "#4B5563")
    acc_hex = cast_spec.get("accent_color", "#FACC15")

    skin_m = make_material(f"{aid}_skin", skin_hex, render_style, "smooth_skin", 0.54, emission_strength=0.14)
    hair_m = make_material(f"{aid}_hair", hair_hex, render_style, "matte", 0.72)
    outfit_tex = asset_paths.get("outfit_tex")
    torso_m = make_material(f"{aid}_torso_m", out_hex, render_style, "matte", 0.75, texture_path=outfit_tex)
    sleeve_m = make_material(f"{aid}_sleeve_m", out_hex, render_style, "matte", 0.75)
    pants_m = make_material(f"{aid}_pants_m", "#3B4A62", render_style, "matte", 0.78)
    shoe_m = make_material(f"{aid}_shoe_m", "#1E293B", render_style, "matte", 0.45)

    if is_desk_sit:
        _build_desk_chair(target_col, root, render_style, acc_hex)
    elif is_curb_sit:
        _build_curb_seat_step(target_col, root, render_style)

    # Vertical hip coordinate so shoes ALWAYS ground at Z = 0.000
    hip_z = 0.50 if is_desk_sit else (0.32 if is_curb_sit else 0.70)
    hips = bpy.data.objects.new(f"{aid}_hips", None)
    hips.location = (0.0, 0.0, hip_z)
    _link_obj(target_col, hips, root)

    # Torso pill (centered at +0.29 above hips) calibrated with 720p crisp ink outline
    torso = _make_capsule_mesh(f"{aid}_torso", 0.188, 0.58, torso_m, outline_thickness=0.009)
    torso.scale = (1.0, 0.78, 1.0)
    torso.location = (0.0, 0.0, 0.29)
    torso.rotation_euler = _deg(kpose["torso_deg"])
    _link_obj(target_col, torso, hips)

    # Visible smooth neck connecting torso & head seamlessly
    neck = _make_continuous_limb(f"{aid}_neck", [(0.0, 0.0, 0.24), (0.0, 0.0, 0.32), (0.0, 0.0, 0.40)], 0.062, skin_m, outline=False)
    _link_obj(target_col, neck, torso)

    # Head pivot (+12% expressive head scale)
    head_piv = bpy.data.objects.new(f"{aid}_head_piv", None)
    head_piv.location = (0.0, 0.0, 0.37)
    head_piv.scale = (1.12, 1.12, 1.12)
    base_hdeg = kpose["head_deg"]
    eff_head_deg = (base_hdeg[0], base_hdeg[1], base_hdeg[2] + head_look_yaw_deg)
    head_piv.rotation_euler = _deg(eff_head_deg)
    _link_obj(target_col, head_piv, torso)

    head = _make_capsule_mesh(f"{aid}_head", 0.240, 0.480, skin_m, outline_thickness=0.009)
    head.scale = (1.06, 0.96, 1.02)
    head.location = (0.0, 0.0, 0.16)
    _link_obj(target_col, head, head_piv)

    face_info = asset_paths["face_seq"]
    face_mat = make_image_sequence_material(
        f"{aid}_face_m",
        face_info["first_frame"],
        frame_count=int(face_info["frame_count"]),
        emission_strength=1.0,
        alpha_blend=True,
    )
    face_patch = _make_curved_face_patch(f"{aid}_face", face_mat, rx=0.262, rz=0.244)
    face_patch.location = (0.0, -0.004, 0.0)
    _link_obj(target_col, face_patch, head)

    _add_hair(target_col, head, str(cast_spec.get("hair_style", "short_neat")), hair_m)

    # Continuous Legs with subtle athletic bend + Grounded Shoes (Z = 0.000!)
    for side, hx in (("L", -0.105), ("R", 0.105)):
        if is_desk_sit:
            leg_pts = [(hx, 0.0, hip_z + 0.01), (hx, -0.32, 0.47), (hx, -0.34, 0.055)]
            shoe_loc = (hx, -0.39, 0.035)
        elif is_curb_sit:
            leg_pts = [(hx, -0.02, hip_z + 0.01), (hx, -0.29, 0.28), (hx, -0.32, 0.055)]
            shoe_loc = (hx, -0.37, 0.035)
        else:
            leg_pts = [(hx, 0.0, hip_z + 0.02), (hx * 1.06, -0.052, 0.36), (hx * 1.08, 0.0, 0.055)]
            shoe_loc = (hx * 1.08, -0.05, 0.035)

        leg = _make_continuous_limb(f"{aid}_leg_{side}", leg_pts, 0.054, pants_m, outline_thickness=0.0065)
        _link_obj(target_col, leg, root)

        shoe = _make_capsule_mesh(f"{aid}_shoe_{side}", 0.058, 0.18, shoe_m, outline_thickness=0.0065)
        shoe.rotation_euler = (math.radians(90), 0.0, 0.0)
        shoe.scale = (0.88, 0.62, 1.0)
        shoe.location = shoe_loc
        _link_obj(target_col, shoe, root)

    # Continuous Arms seamlessly rooted inside torso shoulders (untextured solid sleeves — no hoodie strings on arms!)
    arm_mat = skin_m if cast_spec.get("outfit_style") in ("tshirt", "hivis_vest") else sleeve_m
    arm_pivs: Dict[str, Any] = {}
    hands: Dict[str, Any] = {}
    for side, sx, arm_key in (("L", -0.182, "arm_L"), ("R", 0.182, "arm_R")):
        arm_piv = bpy.data.objects.new(f"{aid}_arm_piv_{side}", None)
        arm_piv.location = (sx, 0.0, 0.21)
        _link_obj(target_col, arm_piv, torso)
        arm_pivs[side] = arm_piv

        # Smooth spherical shoulder cap bridging torso & sleeve seamlessly (eliminates shoulder pinch/step)
        sh_cap = _make_capsule_mesh(f"{aid}_sh_cap_{side}", 0.064, 0.128, arm_mat, outline_thickness=0.0065)
        sh_cap.location = (sx * 0.88, 0.0, 0.205)
        _link_obj(target_col, sh_cap, torso)

        pts = kpose[arm_key]
        arm_tube = _make_continuous_limb(f"{aid}_arm_{side}", pts, 0.044, arm_mat, outline_thickness=0.0065)
        _link_obj(target_col, arm_tube, arm_piv)

        hand = _make_capsule_mesh(f"{aid}_hand_{side}", 0.058, 0.116, skin_m, outline_thickness=0.0065)
        hand.location = pts[-1]
        _link_obj(target_col, hand, arm_piv)
        hands[side] = hand

    accs = list(cast_spec.get("accessories") or [])
    if pose_name == "hold_megaphone" and "megaphone" not in accs:
        accs.append("megaphone")
    _add_accessories(target_col, root, head, hands["R"], accs, render_style, acc_hex)

    # Dedicated Rim Light per actor (warm amber or electric cyan) for sharp background separation
    rim_hex = "#38BDF8" if lighting_mood in ("dramatic_lab", "neon_hype", "cold_freeze") else "#FBBF24"
    rim_s = rim_hex.lstrip("#")
    rim_rgb = tuple(int(rim_s[i : i + 2], 16) / 255.0 for i in (0, 2, 4))
    rim_d = bpy.data.lights.new(f"{aid}_RimLight", type="AREA")
    rim_d.energy = 90.0
    rim_d.color = rim_rgb
    rim_d.size = 1.15
    if hasattr(rim_d, "use_shadow"):
        rim_d.use_shadow = False
    rim_obj = bpy.data.objects.new(f"{aid}_RimLight", rim_d)
    rim_obj.location = (0.58, 1.15, 2.28)
    rim_obj.rotation_euler = (math.radians(-48), 0.0, math.radians(156))
    _link_obj(target_col, rim_obj, root)

    # Procedural Auto-Acting Animation: Continuous head_bob/head_tilt + shoulder/torso emphasis (BEZIER)
    seed_off = sum(ord(c) for c in aid) * 0.37
    base_torso_rx, base_torso_ry, base_torso_rz = _deg(kpose["torso_deg"])
    base_head_rx, base_head_ry, base_head_rz = _deg(eff_head_deg)

    step = max(2, min(4, max(2, num_frames // 16)))
    sample_frames = list(range(1, num_frames + 1, step))
    if num_frames not in sample_frames:
        sample_frames.append(num_frames)

    for fr in sample_frames:
        t = (fr - 1) / 30.0
        breath = math.sin(t * 2.6 + seed_off)
        env_v = envelope_slice[min(fr - 1, len(envelope_slice) - 1)] if envelope_slice else 0.0

        torso.location = (0.0, 0.0, 0.29 + 0.012 * breath + (0.010 * env_v if speaking else 0.0))
        torso.keyframe_insert("location", frame=fr)

        if speaking:
            head_bob = -math.radians(4.2) * env_v + math.radians(1.6) * math.sin(t * 4.2 + seed_off)
            head_tilt = math.radians(3.8) * math.sin(t * 2.8 + seed_off) * (0.45 + 0.55 * env_v)
            head_yaw = math.radians(3.2) * math.sin(t * 2.1 + seed_off)
            torso_pitch = base_torso_rx + math.radians(2.8) * env_v
            torso_roll = base_torso_ry + math.radians(1.8) * math.sin(t * 2.5 + seed_off) * (0.4 + 0.6 * env_v)
            torso_yaw = base_torso_rz + math.radians(2.2) * math.sin(t * 3.6 + seed_off)
        else:
            head_bob = math.radians(1.8) * breath
            head_tilt = math.radians(2.0) * math.sin(t * 1.7 + seed_off)
            head_yaw = math.radians(2.2) * math.sin(t * 1.4 + seed_off)
            torso_pitch = base_torso_rx + math.radians(1.2) * breath
            torso_roll = base_torso_ry + math.radians(1.0) * math.sin(t * 1.5 + seed_off)
            torso_yaw = base_torso_rz

        head_piv.rotation_euler = (base_head_rx + head_bob, base_head_ry + head_tilt, base_head_rz + head_yaw)
        head_piv.keyframe_insert("rotation_euler", frame=fr)

        torso.rotation_euler = (torso_pitch, torso_roll, torso_yaw)
        torso.keyframe_insert("rotation_euler", frame=fr)

        if speaking and pose_name in ("talk_gesturing", "stand_idle", "sit_desk_lean", "point_up"):
            gest = math.sin(t * 8.5 + seed_off) * (0.11 + 0.22 * env_v)
            arm_pivs["R"].rotation_euler = (-gest, 0.0, 0.03 * math.sin(t * 4.5 + seed_off))
            arm_pivs["L"].rotation_euler = (gest * 0.72, 0.0, -0.03 * math.sin(t * 4.5 + seed_off))
        elif pose_name == "hands_on_head_panic":
            tremor = math.radians(1.2) * math.sin(t * 14.0 + seed_off)
            arm_pivs["R"].rotation_euler = (tremor, 0.0, 0.0)
            arm_pivs["L"].rotation_euler = (-tremor, 0.0, 0.0)
        else:
            sway = math.radians(2.2) * math.sin(t * 2.2 + seed_off)
            arm_pivs["R"].rotation_euler = (sway, 0.0, 0.0)
            arm_pivs["L"].rotation_euler = (-sway * 0.8, 0.0, 0.0)
        arm_pivs["R"].keyframe_insert("rotation_euler", frame=fr)
        arm_pivs["L"].keyframe_insert("rotation_euler", frame=fr)

    for obj_anim in (torso, head_piv, arm_pivs["R"], arm_pivs["L"]):
        set_keyframe_interpolation(obj_anim, "BEZIER", "AUTO_CLAMPED")

    return root
