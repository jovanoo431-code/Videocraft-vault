#!/usr/bin/env python3
"""
7 Rich Modular 3D Environments with Calibrated Semantic Stage Anchors (`slots` + `cam_views`)
and 5 `lighting_mood` presets (v5.1 Real Studio Rescue).
- Physical Nishita/Multiple-Scattering Sky on exteriors (zero cube clouds!)
- Real architectural details: windows with glass & curtains, stocked retail shelves,
  4-legged desks, RGB PC cases, LED server racks, 3D bolted vault doors, crossroads & trees.
- Pure-Python `ENV_CATALOG` importable without bpy.
"""
import math
from typing import Any, Dict, List, Optional, Tuple

try:
    import bpy  # type: ignore
    import bmesh  # type: ignore
    HAS_BPY = True
except ImportError:
    HAS_BPY = False

if HAS_BPY:
    from .blender_env import ensure_node_tree
    from .materials import add_ink_outline, hex_to_linear_rgba, make_image_sequence_material, make_material
    from .props_and_fx import try_import_glb


LIGHTING_MOODS: Dict[str, Dict[str, Any]] = {
    "bright_day": {
        "sky_top": "#1D4ED8",
        "sky_horizon": "#93C5FD",
        "sun_energy": 4.1,
        "sun_color": "#FFF6E5",
        "sun_rot_deg": (46, 12, -32),
        "sun_elev_deg": 30.0,
        "fill_energy": 95.0,
        "fill_color": "#DBEAFE",
        "rim_energy": 250.0,
        "rim_color": "#FCD34D",
        "world_strength": 0.56,
        "physical_sky": True,
    },
    "dramatic_lab": {
        "sky_top": "#091326",
        "sky_horizon": "#172B52",
        "sun_energy": 3.0,
        "sun_color": "#F0F9FF",
        "sun_rot_deg": (50, -18, -32),
        "sun_elev_deg": 24.0,
        "fill_energy": 155.0,
        "fill_color": "#93C5FD",
        "rim_energy": 280.0,
        "rim_color": "#38BDF8",
        "world_strength": 0.62,
        "physical_sky": False,
    },
    "moody_overcast": {
        "sky_top": "#1E293B",
        "sky_horizon": "#64748B",
        "sun_energy": 2.4,
        "sun_color": "#FDE68A",
        "sun_rot_deg": (54, 8, -24),
        "sun_elev_deg": 18.0,
        "fill_energy": 95.0,
        "fill_color": "#BAE6FD",
        "rim_energy": 240.0,
        "rim_color": "#FBBF24",
        "world_strength": 0.54,
        "physical_sky": False,
    },
    "neon_hype": {
        "sky_top": "#130724",
        "sky_horizon": "#2E1065",
        "sun_energy": 2.8,
        "sun_color": "#F5D0FE",
        "sun_rot_deg": (44, 18, -38),
        "sun_elev_deg": 12.0,
        "fill_energy": 115.0,
        "fill_color": "#D946EF",
        "rim_energy": 285.0,
        "rim_color": "#22D3EE",
        "world_strength": 0.58,
        "physical_sky": False,
    },
    "cold_freeze": {
        "sky_top": "#082036",
        "sky_horizon": "#60A5FA",
        "sun_energy": 3.4,
        "sun_color": "#E0F7FF",
        "sun_rot_deg": (50, -15, -28),
        "sun_elev_deg": 28.0,
        "fill_energy": 115.0,
        "fill_color": "#7DD3FC",
        "rim_energy": 260.0,
        "rim_color": "#38BDF8",
        "world_strength": 0.64,
        "physical_sky": True,
    },
}


# Guaranteed non-clipping Stage Anchors for 9:16 (1080x1920)
_DEFAULT_CAMS = {
    "hero_med": {"loc": [0.0, -3.65, 1.32], "target": [0.0, 0.25, 1.15], "lens": 36.0},
    "closeup_reaction": {"loc": [0.38, -2.05, 1.50], "target": [0.0, -0.25, 1.38], "lens": 44.0},
    "two_shot": {"loc": [0.0, -4.45, 1.48], "target": [0.0, 0.35, 1.22], "lens": 33.0},
    "wide_establish": {"loc": [0.20, -5.20, 1.72], "target": [0.0, 0.85, 1.38], "lens": 33.0},
    "over_shoulder": {"loc": [-1.25, -2.55, 1.48], "target": [0.55, 0.75, 1.28], "lens": 40.0},
    "screen_closeup": {"loc": [0.0, -1.55, 2.28], "target": [0.0, 2.65, 2.28], "lens": 32.0},
    "low_dramatic": {"loc": [0.42, -3.25, 0.56], "target": [0.0, 0.25, 1.38], "lens": 34.0},
    "drone_high": {"loc": [-1.8, -6.5, 4.2], "target": [0.0, 1.1, 1.55], "lens": 33.0},
}


ENV_CATALOG: Dict[str, Dict[str, Any]] = {
    "warehouse_giant": {
        "outdoor": False,
        "slots": {
            "center_hero": {"loc": [0.0, -0.25, 0.0], "rot_z_deg": 0.0},
            "left_actor": {"loc": [-0.82, -0.10, 0.0], "rot_z_deg": -22.0},
            "right_actor": {"loc": [0.82, -0.10, 0.0], "rot_z_deg": 22.0},
            "desk_chair": {"loc": [-0.95, 0.35, 0.0], "rot_z_deg": -15.0},
            "bg_screen": {"loc": [0.0, 2.65, 2.42], "rot_z_deg": 0.0, "scale": 2.60},
            "hero_prop": {"loc": [0.75, 1.35, 0.0], "rot_z_deg": 18.0},
        },
        "cam_views": {
            **_DEFAULT_CAMS,
            "hero_med": {"loc": [-0.12, -3.95, 1.32], "target": [0.0, 0.45, 1.38], "lens": 34.0},
            "two_shot": {"loc": [0.05, -4.35, 1.48], "target": [0.04, 0.55, 1.38], "lens": 33.0},
            "wide_establish": {"loc": [0.10, -5.20, 1.70], "target": [0.05, 0.90, 1.50], "lens": 33.0},
            "screen_closeup": {"loc": [0.0, -2.35, 2.42], "target": [0.0, 2.65, 2.42], "lens": 30.0},
        },
    },
    "bedroom_desk": {
        "outdoor": False,
        "slots": {
            "desk_chair": {"loc": [-0.36, 0.42, 0.0], "rot_z_deg": 135.0},
            "center_hero": {"loc": [-0.45, -0.35, 0.0], "rot_z_deg": 10.0},
            "window_peek": {"loc": [1.14, 0.62, 0.0], "rot_z_deg": 52.0},
            "left_actor": {"loc": [-0.88, -0.15, 0.0], "rot_z_deg": -22.0},
            "right_actor": {"loc": [0.42, -0.22, 0.0], "rot_z_deg": 162.0},
            "bg_screen": {"loc": [0.18, 1.32, 1.24], "rot_z_deg": 0.0, "scale": 1.24},
            "hero_prop": {"loc": [-0.65, 1.16, 0.78], "rot_z_deg": 12.0},
        },
        "cam_views": {
            **_DEFAULT_CAMS,
            "hero_med": {"loc": [0.85, -2.45, 1.46], "target": [0.04, 0.85, 1.16], "lens": 34.0},
            "closeup_reaction": {"loc": [1.18, 1.48, 1.38], "target": [-0.36, 0.42, 1.24], "lens": 34.0},
            "two_shot": {"loc": [2.25, 1.92, 1.50], "target": [0.02, 0.12, 1.14], "lens": 27.0},
            "over_shoulder": {"loc": [-1.25, -2.45, 1.48], "target": [0.15, 1.05, 1.16], "lens": 36.0},
            "screen_closeup": {"loc": [0.18, -1.20, 1.24], "target": [0.18, 1.32, 1.24], "lens": 30.0},
        },
    },
    "tech_lab_vault": {
        "outdoor": False,
        "slots": {
            "center_hero": {"loc": [0.0, -0.35, 0.0], "rot_z_deg": 0.0},
            "left_actor": {"loc": [-0.78, -0.35, 0.0], "rot_z_deg": -22.0},
            "right_actor": {"loc": [0.78, -0.35, 0.0], "rot_z_deg": 22.0},
            "desk_chair": {"loc": [-0.85, 0.40, 0.0], "rot_z_deg": -18.0},
            "bg_screen": {"loc": [0.0, 2.38, 2.62], "rot_z_deg": 0.0, "scale": 2.32},
            "hero_prop": {"loc": [0.0, 1.40, 0.0], "rot_z_deg": 0.0},
        },
        "cam_views": {
            **_DEFAULT_CAMS,
            "hero_med": {"loc": [0.0, -4.05, 1.38], "target": [0.0, 0.50, 1.50], "lens": 34.0},
            "wide_establish": {"loc": [0.15, -5.05, 1.65], "target": [0.0, 0.85, 1.54], "lens": 33.0},
            "screen_closeup": {"loc": [0.0, -2.05, 2.62], "target": [0.0, 2.38, 2.62], "lens": 30.0},
        },
    },
    "suburban_street": {
        "outdoor": True,
        "slots": {
            "center_hero": {"loc": [0.0, -0.35, 0.0], "rot_z_deg": 0.0},
            "left_actor": {"loc": [-0.82, -0.25, 0.0], "rot_z_deg": -22.0},
            "right_actor": {"loc": [0.82, -0.25, 0.0], "rot_z_deg": 22.0},
            "curb_seat": {"loc": [0.0, 0.55, 0.0], "rot_z_deg": 0.0},
            "bg_screen": {"loc": [0.42, 2.45, 2.02], "rot_z_deg": 6.0, "scale": 1.98},
            "hero_prop": {"loc": [-0.45, 1.85, 0.0], "rot_z_deg": -8.0},
        },
        "cam_views": {
            **_DEFAULT_CAMS,
            "closeup_reaction": {"loc": [0.42, -1.35, 1.24], "target": [0.0, 0.35, 1.08], "lens": 42.0},
            "screen_closeup": {"loc": [0.42, -1.40, 2.02], "target": [0.42, 2.45, 2.02], "lens": 30.0},
        },
    },
    "retail_store": {
        "outdoor": False,
        "slots": {
            "center_hero": {"loc": [0.0, -0.35, 0.0], "rot_z_deg": 0.0},
            "desk_chair": {"loc": [-0.35, 0.65, 0.0], "rot_z_deg": 0.0},
            "left_actor": {"loc": [-0.78, -0.25, 0.0], "rot_z_deg": -20.0},
            "right_actor": {"loc": [0.78, -0.25, 0.0], "rot_z_deg": 20.0},
            "bg_screen": {"loc": [0.35, 1.85, 1.82], "rot_z_deg": 4.0, "scale": 1.65},
            "hero_prop": {"loc": [0.55, 0.85, 0.92], "rot_z_deg": 0.0},
        },
        "cam_views": {
            **_DEFAULT_CAMS,
            "hero_med": {"loc": [-0.08, -3.55, 1.32], "target": [0.08, 0.45, 1.25], "lens": 35.0},
            "screen_closeup": {"loc": [0.35, -1.40, 1.82], "target": [0.35, 1.85, 1.82], "lens": 30.0},
        },
    },
    "city_skyline": {
        "outdoor": True,
        "slots": {
            "center_hero": {"loc": [0.0, 0.0, 0.0], "rot_z_deg": 0.0},
            "left_actor": {"loc": [-0.85, 0.0, 0.0], "rot_z_deg": -20.0},
            "right_actor": {"loc": [0.85, 0.0, 0.0], "rot_z_deg": 20.0},
            "rooftop_hang": {"loc": [0.0, 2.35, 2.65], "rot_z_deg": 2.0, "scale": 2.55},
            "bg_screen": {"loc": [0.0, 2.35, 2.65], "rot_z_deg": 2.0, "scale": 2.55},
            "hero_prop": {"loc": [-0.15, 0.85, 0.2], "rot_z_deg": 0.0},
        },
        "cam_views": {
            **_DEFAULT_CAMS,
            "hero_med": {"loc": [0.0, -4.15, 1.38], "target": [0.0, 0.45, 1.56], "lens": 33.0},
            "wide_establish": {"loc": [0.15, -4.75, 1.72], "target": [0.0, 1.05, 1.82], "lens": 33.0},
            "drone_high": {"loc": [-1.10, -4.80, 3.10], "target": [0.0, 1.45, 2.08], "lens": 34.0},
            "screen_closeup": {"loc": [0.0, -2.50, 2.65], "target": [0.0, 2.35, 2.65], "lens": 30.0},
        },
    },
    "factory_exterior": {
        "outdoor": True,
        "slots": {
            "center_hero": {"loc": [0.0, -0.45, 0.0], "rot_z_deg": 0.0},
            "left_actor": {"loc": [-0.85, -0.35, 0.0], "rot_z_deg": -22.0},
            "right_actor": {"loc": [0.85, -0.35, 0.0], "rot_z_deg": 22.0},
            "bg_screen": {"loc": [0.0, 3.05, 2.85], "rot_z_deg": 0.0, "scale": 3.10},
            "hero_prop": {"loc": [0.85, 1.45, 0.0], "rot_z_deg": -15.0},
        },
        "cam_views": {
            **_DEFAULT_CAMS,
            "hero_med": {"loc": [0.0, -3.95, 1.35], "target": [0.0, 0.45, 1.42], "lens": 34.0},
            "wide_establish": {"loc": [0.15, -5.25, 1.72], "target": [0.0, 0.90, 1.62], "lens": 33.0},
            "drone_high": {"loc": [-1.45, -5.80, 3.85], "target": [0.0, 1.25, 2.05], "lens": 33.0},
            "screen_closeup": {"loc": [0.0, -2.80, 2.85], "target": [0.0, 3.05, 2.85], "lens": 30.0},
        },
    },
}


def compute_screen_world_dims(slot_tf: Dict[str, Any], template: str = "counter_hero") -> Tuple[float, float]:
    """Return world (width, height) in meters for a screen template mounted at slot_tf."""
    is_portrait = template in ("hang_tag", "price_sign")
    aspect = 0.75 if is_portrait else (16.0 / 9.0)
    scale = float(slot_tf.get("scale", 1.8))
    w = scale * 0.72 if is_portrait else scale
    h = w / aspect
    return (w, h)


def estimate_screen_bounds(
    env_name: str,
    cam_view: str,
    slot_name: str = "bg_screen",
    template: str = "counter_hero",
    view_override: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Pure-Python geometric bounds of full screen bezel in 9:16 portrait frame ([0..1] X range)."""
    cfg = ENV_CATALOG.get(env_name)
    if not cfg:
        return {"left_u": 0.1, "right_u": 0.9, "width_ratio": 0.8, "clipped": False}
    slots = cfg.get("slots", {})
    slot_tf = slots.get(slot_name, slots.get("bg_screen"))
    if not slot_tf:
        return {"left_u": 0.1, "right_u": 0.9, "width_ratio": 0.8, "clipped": False}
    view = view_override or cfg["cam_views"].get(cam_view, cfg["cam_views"].get("hero_med"))
    if not view:
        return {"left_u": 0.1, "right_u": 0.9, "width_ratio": 0.8, "clipped": False}

    w, _h = compute_screen_world_dims(slot_tf, template)
    bezel_w = w + 0.14
    sc = [float(x) for x in slot_tf.get("loc", [0.0, 2.5, 2.0])]
    rot_rad = math.radians(float(slot_tf.get("rot_z_deg", 0.0)))
    rx, ry = math.cos(rot_rad) * (bezel_w * 0.5), math.sin(rot_rad) * (bezel_w * 0.5)
    p_left = (sc[0] - rx, sc[1] - ry, sc[2])
    p_right = (sc[0] + rx, sc[1] + ry, sc[2])

    cam_loc = [float(x) for x in view["loc"]]
    tgt = [float(x) for x in view["target"]]
    lens = float(view.get("lens", 36.0))
    fwd = [tgt[i] - cam_loc[i] for i in range(3)]
    flen = math.sqrt(sum(c * c for c in fwd)) or 1.0
    fwd = [c / flen for c in fwd]
    world_up = (0.0, 0.0, 1.0)
    right = [
        fwd[1] * world_up[2] - fwd[2] * world_up[1],
        fwd[2] * world_up[0] - fwd[0] * world_up[2],
        fwd[0] * world_up[1] - fwd[1] * world_up[0],
    ]
    rlen = math.sqrt(sum(c * c for c in right)) or 1.0
    right = [c / rlen for c in right]

    half_tan_x = 10.125 / max(10.0, lens)

    def proj_ndc(pt: Tuple[float, float, float]) -> float:
        d = [pt[i] - cam_loc[i] for i in range(3)]
        z_cam = sum(d[i] * fwd[i] for i in range(3))
        if z_cam <= 0.1:
            return 0.0
        x_cam = sum(d[i] * right[i] for i in range(3))
        return x_cam / (z_cam * half_tan_x)

    ndc_l = proj_ndc(p_left)
    ndc_r = proj_ndc(p_right)
    u_a = 0.5 * (ndc_l + 1.0)
    u_b = 0.5 * (ndc_r + 1.0)
    left_u = round(min(u_a, u_b), 4)
    right_u = round(max(u_a, u_b), 4)
    vis_l = max(0.0, min(1.0, left_u))
    vis_r = max(0.0, min(1.0, right_u))
    return {
        "left_u": left_u,
        "right_u": right_u,
        "width_ratio": round(abs(vis_r - vis_l), 4),
        "clipped": bool(left_u < 0.04 or right_u > 0.96),
    }


def estimate_screen_width_ratio(
    env_name: str,
    cam_view: str,
    slot_name: str = "bg_screen",
    template: str = "counter_hero",
    view_override: Optional[Dict[str, Any]] = None,
) -> float:
    """Pure-Python geometric estimate of screen width fraction [0..1] in 9:16 portrait frame."""
    return float(estimate_screen_bounds(env_name, cam_view, slot_name, template, view_override=view_override)["width_ratio"])


# ---------------------- Architectural Primitives ---------------------- #

def _add_box(
    col: Any,
    name: str,
    loc: Tuple[float, float, float],
    dims: Tuple[float, float, float],
    mat: Any,
    rot_deg: Tuple[float, float, float] = (0.0, 0.0, 0.0),
    outline: bool = False,
) -> Any:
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
    col.objects.link(obj)
    if outline:
        add_ink_outline(obj, 0.008)
    return obj


def _add_cyl(
    col: Any,
    name: str,
    loc: Tuple[float, float, float],
    radius: float,
    depth: float,
    mat: Any,
    rot_deg: Tuple[float, float, float] = (0.0, 0.0, 0.0),
    segments: int = 20,
    outline: bool = False,
) -> Any:
    mesh = bpy.data.meshes.new(name + "_m")
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segments, radius1=radius, radius2=radius, depth=depth)
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    obj.data.materials.append(mat)
    col.objects.link(obj)
    if outline:
        add_ink_outline(obj, 0.008)
    return obj


def _add_gable_roof(
    col: Any,
    name: str,
    loc: Tuple[float, float, float],
    width: float,
    depth: float,
    peak_h: float,
    mat: Any,
    outline: bool = False,
) -> Any:
    """Create a true triangular pitched gable roof prism (never a flat box)."""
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
    obj.data.materials.append(mat)
    col.objects.link(obj)
    if outline:
        add_ink_outline(obj, 0.008)
    return obj


def _add_tree(col: Any, name: str, loc: Tuple[float, float, float], render_style: str, scale: float = 1.0) -> None:
    trunk_m = make_material(f"{name}_trunk", "#78350F", render_style, "wood", 0.8)
    leaf_m = make_material(f"{name}_leaf", "#16A34A", render_style, "matte", 0.72)
    _add_cyl(col, f"{name}_t", (loc[0], loc[1], 0.55 * scale), 0.14 * scale, 1.1 * scale, trunk_m, segments=10)
    for idx, (dx, dy, dz, r) in enumerate([(0.0, 0.0, 1.55, 0.65), (-0.28, 0.15, 1.32, 0.48), (0.28, -0.10, 1.36, 0.46)]):
        mesh = bpy.data.meshes.new(f"{name}_c_{idx}_m")
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=10, radius=r * scale)
        bm.to_mesh(mesh)
        bm.free()
        for p in mesh.polygons:
            p.use_smooth = True
        ob = bpy.data.objects.new(f"{name}_c_{idx}", mesh)
        ob.location = (loc[0] + dx * scale, loc[1] + dy * scale, dz * scale)
        ob.data.materials.append(leaf_m)
        col.objects.link(ob)


def _setup_world_and_lights(scene: Any, col: Any, mood_name: str, render_style: str, is_outdoor: bool) -> None:
    mood = LIGHTING_MOODS.get(mood_name, LIGHTING_MOODS["bright_day"])
    world = bpy.data.worlds.new("VC_World")
    scene.world = world
    nt = ensure_node_tree(world)
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")

    if is_outdoor and mood.get("physical_sky"):
        sky = nt.nodes.new("ShaderNodeTexSky")
        sky_types = [e.identifier for e in sky.bl_rna.properties["sky_type"].enum_items]
        for cand in ("MULTIPLE_SCATTERING", "NISHITA", "SINGLE_SCATTERING"):
            if cand in sky_types:
                sky.sky_type = cand
                break
        if hasattr(sky, "sun_elevation"):
            sky.sun_elevation = math.radians(float(mood.get("sun_elev_deg", 32.0)))
        if hasattr(sky, "sun_rotation"):
            sky.sun_rotation = math.radians(28.0)
        if hasattr(sky, "air_density"):
            sky.air_density = 1.6
        if hasattr(sky, "ozone_density"):
            sky.ozone_density = 1.6
        bg.inputs["Strength"].default_value = 0.36
        nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    else:
        bg.inputs["Strength"].default_value = float(mood["world_strength"])
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.25
        cr.color_ramp.elements[0].color = hex_to_linear_rgba(mood["sky_horizon"], 1.0)
        cr.color_ramp.elements[1].position = 0.72
        cr.color_ramp.elements[1].color = hex_to_linear_rgba(mood["sky_top"], 1.0)
        nt.links.new(sep.outputs["Z"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # 3-Point Cinema Lighting: Key Sun + Warm/Cool Fill + Balanced Rim separation
    sun_d = bpy.data.lights.new("VC_KeySun", type="SUN")
    sun_d.energy = float(mood["sun_energy"]) * (1.12 if render_style == "cel_comic" else 1.0)
    sun_d.color = hex_to_linear_rgba(mood["sun_color"])[:3]
    sun_d.angle = math.radians(2.2 if render_style == "cel_comic" else 3.2)
    sun = bpy.data.objects.new("VC_KeySun", sun_d)
    sun.rotation_euler = tuple(math.radians(a) for a in mood["sun_rot_deg"])
    col.objects.link(sun)

    fill_d = bpy.data.lights.new("VC_FillArea", type="AREA")
    fill_d.energy = float(mood["fill_energy"])
    fill_d.color = hex_to_linear_rgba(mood["fill_color"])[:3]
    fill_d.size = 5.2
    if hasattr(fill_d, "use_shadow"):
        fill_d.use_shadow = False
    fill = bpy.data.objects.new("VC_FillArea", fill_d)
    fill.location = (-2.6, -3.5, 2.4)
    fill.rotation_euler = (math.radians(65), 0.0, math.radians(-35))
    col.objects.link(fill)

    rim_d = bpy.data.lights.new("VC_RimArea", type="AREA")
    rim_d.energy = float(mood["rim_energy"])
    rim_d.color = hex_to_linear_rgba(mood["rim_color"])[:3]
    rim_d.size = 3.2
    if hasattr(rim_d, "use_shadow"):
        rim_d.use_shadow = False
    rim = bpy.data.objects.new("VC_RimArea", rim_d)
    rim.location = (1.4, 1.5, 3.2)
    rim.rotation_euler = (math.radians(-52), 0.0, math.radians(155))
    col.objects.link(rim)


def _mount_screen(
    col: Any,
    name: str,
    screen_asset: Dict[str, Any],
    slot_tf: Dict[str, Any],
    render_style: str,
) -> None:
    tpl = str(screen_asset.get("template", "counter_hero"))
    w, h = compute_screen_world_dims(slot_tf, tpl)
    loc = tuple(slot_tf.get("loc", [0.0, 2.5, 2.0]))
    rot_z = float(slot_tf.get("rot_z_deg", 0.0))

    frame_m = make_material(f"{name}_bezel", "#0F172A", render_style, "brushed_metal", 0.35, 0.7)
    _add_box(col, f"{name}_bezel", (loc[0], loc[1] + 0.04, loc[2]), (w + 0.12, 0.07, h + 0.12), frame_m, (0, 0, rot_z), outline=(render_style == "cel_comic"))
    glow_m = make_material(f"{name}_rim_glow", "#38BDF8", render_style, "neon_emission", emission_strength=1.55)
    _add_box(col, f"{name}_rim_glow", (loc[0], loc[1] + 0.015, loc[2]), (w + 0.07, 0.02, h + 0.07), glow_m, (0, 0, rot_z))

    scr_m = make_image_sequence_material(
        f"{name}_mat",
        screen_asset["first_frame"],
        frame_count=int(screen_asset["frame_count"]),
        emission_strength=1.16,
        alpha_blend=False,
    )
    mesh = bpy.data.meshes.new(name + "_plane")
    bm = bmesh.new()
    hw, hh = w * 0.5, h * 0.5
    v0 = bm.verts.new((-hw, 0.0, -hh))
    v1 = bm.verts.new((hw, 0.0, -hh))
    v2 = bm.verts.new((hw, 0.0, hh))
    v3 = bm.verts.new((-hw, 0.0, hh))
    f = bm.faces.new((v0, v1, v2, v3))
    uv_l = bm.loops.layers.uv.new("UVMap")
    for lp, uv in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        lp[uv_l].uv = uv
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = (loc[0], loc[1] - 0.006, loc[2])
    obj.rotation_euler = (0.0, 0.0, math.radians(rot_z))
    obj.data.materials.append(scr_m)
    col.objects.link(obj)


def build_environment(
    env_name: str,
    render_style: str,
    lighting_mood: str,
    screens_assets: List[Dict[str, Any]],
    scene: Optional[Any] = None,
) -> Dict[str, Any]:
    if not HAS_BPY:
        raise RuntimeError("build_environment must run inside Blender")
    sc = scene or bpy.context.scene
    col = sc.collection
    cfg = ENV_CATALOG[env_name]
    _setup_world_and_lights(sc, col, lighting_mood, render_style, is_outdoor=bool(cfg.get("outdoor", False)))

    cel_out = (render_style == "cel_comic")

    if env_name == "warehouse_giant":
        fl = make_material("wh_floor", "#64748B", render_style, "concrete", 0.85)
        wall = make_material("wh_wall", "#334155", render_style, "concrete", 0.82)
        beam = make_material("wh_beam", "#1E293B", render_style, "brushed_metal", 0.4, 0.7)
        rack_o = make_material("wh_rack_o", "#EA580C", render_style, "matte", 0.45)
        lamp_m = make_material("wh_lamp", "#FEF9C3", render_style, "neon_emission", emission_strength=2.8)
        _add_box(col, "wh_floor", (0, 1.5, -0.05), (16, 16, 0.1), fl)
        _add_box(col, "wh_back_wall", (0, 4.2, 2.8), (16, 0.3, 6.0), wall)
        for bx in (-3.2, -1.6, 1.6, 3.2):
            _add_box(col, f"wh_col_{bx}", (bx, 3.7, 2.8), (0.28, 0.28, 5.8), beam)
        for bz in (3.8, 4.6):
            _add_box(col, f"wh_truss_{bz}", (0, 2.2, bz), (14.0, 0.22, 0.22), beam)
        for lx in (-1.5, 1.5):
            _add_box(col, f"wh_lamp_{lx}", (lx, 1.6, 3.65), (0.65, 0.32, 0.08), lamp_m)
        # Side heavy industrial shelving rack
        for sz in (0.65, 1.55, 2.45):
            _add_box(col, f"wh_sh_b_{sz}", (-2.2, 2.3, sz), (1.35, 0.75, 0.07), rack_o)
            _add_box(col, f"wh_sh_box_{sz}", (-2.2, 2.3, sz + 0.28), (0.9, 0.55, 0.46), make_material(f"wh_bx_{sz}", "#B45309", render_style, "wood", 0.7))

    elif env_name == "bedroom_desk":
        fl = make_material("bd_floor", "#9A6B3F", render_style, "wood", 0.55)
        wall = make_material("bd_wall", "#334155", render_style, "painted_plaster", 0.78)
        trim = make_material("bd_trim", "#E2E8F0", render_style, "matte", 0.55)
        desk_m = make_material("bd_desk", "#1E293B", render_style, "wood", 0.42)
        metal_m = make_material("bd_metal", "#475569", render_style, "brushed_metal", 0.3, 0.8)
        rgb_m = make_material("bd_pc_rgb", "#D946EF", render_style, "neon_emission", emission_strength=3.0)
        cyan_m = make_material("bd_pc_cyan", "#38BDF8", render_style, "neon_emission", emission_strength=2.6)
        lamp_glow = make_material("bd_lamp_g", "#FDE68A", render_style, "neon_emission", emission_strength=2.8)
        sky_w = make_material("bd_win_sky", "#60A5FA", render_style, "neon_emission", emission_strength=1.9)
        curtain_m = make_material("bd_curtain", "#1E40AF", render_style, "matte", 0.85)

        _add_box(col, "bd_floor", (0, 0.5, -0.05), (9, 9, 0.1), fl)
        _add_box(col, "bd_back_wall", (0, 2.45, 2.0), (9, 0.2, 4.2), wall)
        _add_box(col, "bd_right_wall", (3.2, 0.5, 2.0), (0.2, 8, 4.2), wall)
        _add_box(col, "bd_baseboard", (0, 2.34, 0.08), (9, 0.05, 0.16), trim)
        _add_box(col, "bd_left_wall", (-2.4, 0.5, 2.0), (0.2, 8, 4.2), wall)

        # Framed window with sky light & curtains
        _add_box(col, "bd_win_outer", (1.42, 2.34, 1.80), (1.36, 0.10, 1.40), trim, outline=cel_out)
        _add_box(col, "bd_win_sky", (1.42, 2.31, 1.80), (1.16, 0.04, 1.20), sky_w)
        _add_box(col, "bd_win_bar_v", (1.42, 2.28, 1.80), (0.05, 0.06, 1.24), trim)
        _add_box(col, "bd_win_bar_h", (1.42, 2.28, 1.80), (1.20, 0.06, 0.05), trim)
        _add_box(col, "bd_curt_l", (0.76, 2.24, 1.82), (0.24, 0.12, 1.65), curtain_m)
        _add_box(col, "bd_curt_r", (2.08, 2.24, 1.82), (0.24, 0.12, 1.65), curtain_m)

        # Multi-layered Graphic Art Posters (zero flat monochrome squares!)
        poster_specs = [
            (-1.05, 2.05, "#1E1B4B", "#D946EF", "#38BDF8"),
            (-0.35, 2.18, "#0F172A", "#FACC15", "#EF4444"),
        ]
        for idx, (px, pz, pbg, pa1, pa2) in enumerate(poster_specs):
            _add_box(col, f"bd_pf_{idx}", (px, 2.34, pz), (0.58, 0.04, 0.74), trim)
            _add_box(col, f"bd_pbg_{idx}", (px, 2.31, pz), (0.48, 0.03, 0.64), make_material(f"bd_pbg_{idx}", pbg, render_style, "matte"))
            _add_cyl(col, f"bd_psun_{idx}", (px, 2.29, pz + 0.06), 0.14, 0.02, make_material(f"bd_pa1_{idx}", pa1, render_style, "neon_emission", emission_strength=1.5), (90, 0, 0), 18)
            _add_box(col, f"bd_pbar_{idx}", (px, 2.28, pz - 0.16), (0.36, 0.02, 0.09), make_material(f"bd_pa2_{idx}", pa2, render_style, "neon_emission", emission_strength=1.3))

        # Packed Bookcase (frames behind desk & closeup_reaction!)
        _add_box(col, "bd_shelf", (-1.85, 2.15, 0.95), (0.95, 0.36, 1.90), make_material("bd_sh_w", "#78350F", render_style, "wood", 0.55))
        book_palette = ("#EF4444", "#38BDF8", "#22C55E", "#FACC15", "#D946EF", "#F97316")
        for r_i, bz in enumerate((0.46, 0.94, 1.42)):
            for b_i in range(5):
                bm_k = make_material(f"bd_bk_{r_i}_{b_i}", book_palette[(r_i + b_i) % len(book_palette)], render_style, "matte")
                _add_box(col, f"bd_book_{r_i}_{b_i}", (-2.12 + b_i * 0.13, 2.08, bz + 0.13), (0.095, 0.22, 0.26), bm_k, (0, 6 if b_i == 4 else 0, 0))

        # Optional GLB desk setup override or rich procedural 4-legged desk + lamp + mug + RGB PC
        if try_import_glb("desk_setup", col, loc=(0.0, 1.24, 0.0), scale=1.0, target_height=1.15) is None:
            _add_box(col, "bd_desk_top", (0.0, 1.24, 0.74), (1.92, 0.76, 0.06), desk_m, outline=cel_out)
            for lx, ly in ((-0.88, 0.92), (0.88, 0.92), (-0.88, 1.56), (0.88, 1.56)):
                _add_box(col, f"bd_dleg_{lx}_{ly}", (lx, ly, 0.36), (0.055, 0.055, 0.72), metal_m)
            _add_box(col, "bd_desk_mat", (0.05, 1.12, 0.775), (0.92, 0.42, 0.01), make_material("bd_mat", "#0F172A", render_style, "matte"))
            _add_box(col, "bd_kb", (0.02, 1.05, 0.79), (0.44, 0.16, 0.025), rgb_m)
            _add_box(col, "bd_mouse", (0.36, 1.05, 0.79), (0.075, 0.11, 0.03), cyan_m)
            _add_box(col, "bd_mon_stand", (0.05, 1.38, 0.88), (0.12, 0.08, 0.24), metal_m)
            # Warm desk lamp placed at far outer-left desk edge (never blocks monitor or standing actor!) + coffee mug
            _add_cyl(col, "bd_lamp_base", (-0.92, 1.48, 0.79), 0.08, 0.03, metal_m, segments=14)
            _add_cyl(col, "bd_lamp_stem", (-0.92, 1.48, 0.94), 0.018, 0.28, metal_m, (8, 8, 0), segments=10)
            _add_cyl(col, "bd_lamp_shade", (-0.88, 1.44, 1.08), 0.10, 0.13, lamp_glow, (14, 10, 0), segments=14)
            _add_cyl(col, "bd_mug", (-0.42, 1.02, 0.83), 0.045, 0.11, make_material("bd_mug_m", "#F8FAFC", render_style, "matte"), segments=14)
            # Gaming PC tower cleanly on floor beside left desk leg (never collides with monitor or lamp)
            _add_box(col, "bd_pc_case", (-0.78, 1.25, 0.25), (0.26, 0.46, 0.50), make_material("bd_pc", "#090D16", render_style, "brushed_metal", 0.3, 0.8), outline=cel_out)
            _add_box(col, "bd_pc_fan1", (-0.78, 1.01, 0.34), (0.15, 0.02, 0.15), rgb_m)
            _add_box(col, "bd_pc_fan2", (-0.78, 1.01, 0.15), (0.15, 0.02, 0.15), cyan_m)

        # Dedicated soft warm front-key fill on seated/dialogue actor faces in bedroom_desk
        face_fill_d = bpy.data.lights.new("bd_face_fill", type="AREA")
        face_fill_d.energy = 95.0
        face_fill_d.color = hex_to_linear_rgba("#FFF1DF")[:3]
        face_fill_d.size = 1.6
        if hasattr(face_fill_d, "use_shadow"):
            face_fill_d.use_shadow = False
        face_fill = bpy.data.objects.new("bd_face_fill", face_fill_d)
        face_fill.location = (0.80, 1.28, 1.48)
        face_fill.rotation_euler = (math.radians(78), 0.0, math.radians(128))
        col.objects.link(face_fill)

    elif env_name == "tech_lab_vault":
        fl = make_material("lv_floor", "#1E293B", render_style, "concrete", 0.72, 0.05)
        wall = make_material("lv_wall", "#1E293B", render_style, "brushed_metal", 0.40, 0.65)
        rack_m = make_material("lv_rack", "#090D16", render_style, "brushed_metal", 0.35, 0.70)
        steel = make_material("lv_steel", "#94A3B8", render_style, "brushed_metal", 0.25, 0.88)
        gold = make_material("lv_gold", "#F59E0B", render_style, "gold_coin", 0.25, 0.85)
        led_b = make_material("lv_led_b", "#38BDF8", render_style, "neon_emission", emission_strength=2.6)
        led_g = make_material("lv_led_g", "#22C55E", render_style, "neon_emission", emission_strength=2.4)

        _add_box(col, "lv_floor", (0, 1.0, -0.05), (14, 14, 0.1), fl)
        _add_box(col, "lv_wall", (0, 3.65, 2.6), (14, 0.3, 5.6), wall)
        # Enclosing side walls & ceiling slab eliminate stray oblique light-leak triangles
        _add_box(col, "lv_side_l", (-4.2, 0.8, 2.6), (0.3, 10, 5.6), wall)
        _add_box(col, "lv_side_r", (4.2, 0.8, 2.6), (0.3, 10, 5.6), wall)
        _add_box(col, "lv_ceil", (0, 1.0, 5.15), (14, 12, 0.3), wall)

        # True 3D Recessed Vault Door Frame & Radial Bolts
        _add_cyl(col, "lv_vault_outer", (0, 3.44, 1.48), 1.38, 0.26, steel, (90, 0, 0), 28, outline=cel_out)
        _add_cyl(col, "lv_vault_inner", (0, 3.36, 1.48), 1.12, 0.22, wall, (90, 0, 0), 28)
        for bi in range(12):
            ang = bi * (math.tau / 12.0)
            _add_cyl(col, f"lv_bolt_{bi}", (1.24 * math.cos(ang), 3.30, 1.48 + 1.24 * math.sin(ang)), 0.055, 0.12, gold, (90, 0, 0), 10)
        for ang in range(0, 360, 60):
            _add_box(col, f"lv_spoke_{ang}", (0, 3.22, 1.48), (0.88, 0.06, 0.06), gold, (0, ang, 0))
        _add_cyl(col, "lv_hub", (0, 3.20, 1.48), 0.18, 0.12, steel, (90, 0, 0), 16)

        # 4 Server Racks (widened gap so central bg_screen is 100% unobstructed) with Glowing Status LEDs
        for rx in (-2.58, -1.80, 1.80, 2.58):
            if try_import_glb("server_rack", col, loc=(rx, 2.85, 0.0), scale=1.0, target_height=2.70) is None:
                _add_box(col, f"lv_sr_{rx}", (rx, 2.85, 1.35), (0.68, 0.68, 2.70), rack_m, outline=cel_out)
                for row_i in range(7):
                    lz = 0.45 + row_i * 0.32
                    _add_box(col, f"lv_led_{rx}_{row_i}", (rx, 2.50, lz), (0.50, 0.02, 0.045), led_b if row_i % 2 == 0 else led_g)

    elif env_name == "suburban_street":
        asph = make_material("st_road", "#334155", render_style, "asphalt", 0.9)
        stripe = make_material("st_stripe", "#FACC15", render_style, "matte", 0.7)
        curb = make_material("st_curb", "#CBD5E1", render_style, "concrete", 0.85)
        grass = make_material("st_grass", "#22C55E", render_style, "grass", 0.85)
        hill_m = make_material("st_hill", "#15803D", render_style, "grass", 0.90)
        fence_m = make_material("st_fence", "#F8FAFC", render_style, "wood", 0.65)
        house_a = make_material("st_house_a", "#FEF3C7", render_style, "painted_plaster")
        house_b = make_material("st_house_b", "#E0F2FE", render_style, "painted_plaster")
        house_c = make_material("st_house_c", "#FCE7F3", render_style, "painted_plaster")
        roof_o = make_material("st_roof_o", "#EA580C", render_style, "roof_tile")
        roof_g = make_material("st_roof_g", "#0F766E", render_style, "roof_tile")
        roof_s = make_material("st_roof_s", "#475569", render_style, "roof_tile")
        win_m = make_material("st_win", "#38BDF8", render_style, "neon_emission", emission_strength=1.4)
        trim_w = make_material("st_wtrim", "#FFFFFF", render_style, "matte")
        door_m = make_material("st_door", "#78350F", render_style, "wood")

        _add_box(col, "st_road", (0, -0.55, -0.06), (34, 3.8, 0.12), asph)
        for sx in range(-10, 12, 2):
            _add_box(col, f"st_dash_{sx}", (sx, -0.45, 0.005), (0.85, 0.12, 0.01), stripe)
        # Sidewalk + Lawn extending cleanly into distant rolling hills (zero white horizon void!)
        _add_box(col, "st_sidewalk", (0, 1.35, 0.12), (34, 1.5, 0.24), curb, outline=cel_out)
        _add_box(col, "st_lawn", (0, 9.5, 0.05), (42, 16.0, 0.10), grass)

        # Rolling green hills + background treeline across horizon y=15..20
        for hi, (hx, hy, rx, rz) in enumerate([(-6.5, 16.5, 7.5, 3.2), (0.5, 18.0, 9.0, 3.8), (7.0, 16.2, 7.2, 3.0)]):
            mesh = bpy.data.meshes.new(f"st_hill_{hi}_m")
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=1.0)
            bm.to_mesh(mesh)
            bm.free()
            for p in mesh.polygons:
                p.use_smooth = True
            hob = bpy.data.objects.new(f"st_hill_{hi}", mesh)
            hob.location = (hx, hy, -0.6)
            hob.scale = (rx, 3.8, rz)
            hob.data.materials.append(hill_m)
            col.objects.link(hob)

        # White picket fence along front yard edge
        _add_box(col, "st_f_rail_t", (0, 2.35, 0.72), (18, 0.04, 0.06), fence_m)
        _add_box(col, "st_f_rail_b", (0, 2.35, 0.36), (18, 0.04, 0.06), fence_m)
        for px in [x * 0.45 for x in range(-16, 17)]:
            _add_box(col, f"st_fpick_{px:.2f}", (px, 2.35, 0.56), (0.11, 0.04, 0.75), fence_m)

        # 3 Houses with TRUE triangular gable roofs, recessed framed windows, and front doors
        house_specs = [
            (-3.4, 5.4, house_a, roof_o),
            (0.1, 6.2, house_c, roof_s),
            (3.6, 5.4, house_b, roof_g),
        ]
        for idx, (hx, hy, hc, rc) in enumerate(house_specs):
            if try_import_glb("house_suburban", col, loc=(hx, hy, 0.0), scale=1.0, target_height=3.6) is None:
                _add_box(col, f"st_house_{idx}", (hx, hy, 1.30), (2.95, 2.55, 2.40), hc, outline=cel_out)
                _add_gable_roof(col, f"st_roof_{idx}", (hx, hy, 2.48), 3.35, 2.90, 1.15, rc, outline=cel_out)
                _add_box(col, f"st_door_{idx}", (hx, hy - 1.29, 0.74), (0.58, 0.06, 1.26), door_m)
                _add_box(col, f"st_knob_{idx}", (hx + 0.18, hy - 1.33, 0.72), (0.06, 0.04, 0.06), stripe)
                for wx in (-0.82, 0.82):
                    _add_box(col, f"st_wfr_{idx}_{wx}", (hx + wx, hy - 1.28, 1.56), (0.68, 0.05, 0.68), trim_w)
                    _add_box(col, f"st_win_{idx}_{wx}", (hx + wx, hy - 1.31, 1.56), (0.56, 0.04, 0.56), win_m)
        for ti, (tx, ty, ts) in enumerate([(-5.2, 4.0, 1.05), (-1.6, 4.6, 0.95), (1.9, 4.6, 0.95), (5.2, 4.0, 1.05), (-4.2, 10.5, 1.4), (4.4, 10.5, 1.4)]):
            _add_tree(col, f"st_tree_{ti}", (tx, ty, 0.0), render_style, scale=ts)

    elif env_name == "retail_store":
        fl = make_material("rs_floor", "#CBD5E1", render_style, "concrete", 0.36)
        wall = make_material("rs_wall", "#1E293B", render_style, "painted_plaster", 0.72)
        cnt = make_material("rs_counter", "#0F172A", render_style, "matte", 0.42)
        shelf_m = make_material("rs_shelf", "#334155", render_style, "brushed_metal", 0.32, 0.75)
        banner_bg = make_material("rs_ban_bg", "#0F172A", render_style, "matte", 0.5)
        neon = make_material("rs_neon", "#38BDF8", render_style, "neon_emission", emission_strength=2.4)
        warm_ceil = make_material("rs_ceil_l", "#FEF3C7", render_style, "neon_emission", emission_strength=2.2)

        _add_box(col, "rs_floor", (0, 1.0, -0.05), (12, 12, 0.1), fl)
        _add_box(col, "rs_wall", (0, 2.85, 2.4), (12, 0.25, 5.0), wall)
        _add_box(col, "rs_side_l", (-3.8, 1.0, 2.4), (0.25, 10, 5.0), wall)
        _add_box(col, "rs_side_r", (3.8, 1.0, 2.4), (0.25, 10, 5.0), wall)
        # Warm interior light panels on ceiling
        for lx in (-1.4, 1.4):
            _add_box(col, f"rs_ceil_lamp_{lx}", (lx, 1.4, 3.65), (0.95, 0.45, 0.06), warm_ceil)

        # Clean Checkout Counter + POS Monitor + Scanner
        _add_box(col, "rs_counter", (0.0, 0.85, 0.46), (2.4, 0.65, 0.92), cnt, outline=cel_out)
        _add_box(col, "rs_pos_stand", (-0.65, 0.82, 0.96), (0.10, 0.10, 0.10), shelf_m)
        _add_box(col, "rs_pos", (-0.65, 0.82, 1.12), (0.38, 0.05, 0.26), neon)

        # Multi-tier 3D Hardware Shelving Units with Detailed GPU/RAM Product Boxes
        box_cols = ("#EF4444", "#22C55E", "#FACC15", "#38BDF8", "#8B5CF6")
        badge_m = make_material("rs_bx_badge", "#090D16", render_style, "matte", 0.35)
        stripe_m = make_material("rs_bx_stripe", "#FFFFFF", render_style, "matte", 0.5)
        for sx in (-1.65, 1.85):
            _add_box(col, f"rs_rack_{sx}", (sx, 2.50, 1.35), (1.55, 0.44, 2.70), shelf_m)
            for row_i, rz in enumerate((0.58, 1.18, 1.78, 2.34)):
                _add_box(col, f"rs_pl_{sx}_{row_i}", (sx, 2.36, rz), (1.45, 0.42, 0.04), shelf_m)
                for ci in range(4):
                    bx = sx - 0.48 + ci * 0.32
                    bm_c = make_material(f"rs_bx_{sx}_{row_i}_{ci}", box_cols[(row_i + ci) % len(box_cols)], render_style, "matte")
                    _add_box(col, f"rs_prod_{sx}_{row_i}_{ci}", (bx, 2.34, rz + 0.16), (0.24, 0.26, 0.26), bm_c, outline=cel_out)
                    _add_box(col, f"rs_pbdg_{sx}_{row_i}_{ci}", (bx, 2.20, rz + 0.18), (0.16, 0.02, 0.12), badge_m)
                    _add_box(col, f"rs_pstr_{sx}_{row_i}_{ci}", (bx, 2.20, rz + 0.08), (0.18, 0.02, 0.03), stripe_m)

        # Glowing Ceiling Aisle Header Sign Frames
        for ax, ac in ((-1.65, "#38BDF8"), (1.85, "#D946EF")):
            _add_box(col, f"rs_aisle_fr_{ax}", (ax, 2.45, 2.86), (1.45, 0.10, 0.34), banner_bg)
            _add_box(col, f"rs_aisle_ln_{ax}", (ax, 2.39, 2.86), (1.30, 0.03, 0.22), make_material(f"rs_an_{ax}", ac, render_style, "neon_emission", emission_strength=2.2))

    elif env_name == "city_skyline":
        roof_m = make_material("cs_roof", "#475569", render_style, "concrete", 0.85)
        b1 = make_material("cs_b1", "#1E293B", render_style, "concrete", 0.72)
        b2 = make_material("cs_b2", "#334155", render_style, "concrete", 0.72)
        b3 = make_material("cs_b3", "#0F172A", render_style, "concrete", 0.78)
        win_c = make_material("cs_win_c", "#38BDF8", render_style, "neon_emission", emission_strength=2.0)
        win_w = make_material("cs_win_w", "#FDE047", render_style, "neon_emission", emission_strength=1.8)
        _add_box(col, "cs_rooftop", (0, 0.6, -0.15), (5.2, 4.4, 0.3), roof_m, outline=cel_out)
        _add_box(col, "cs_parapet", (0, 2.72, 0.15), (5.2, 0.16, 0.35), roof_m)
        _add_box(col, "cs_ground_deck", (0, 10.0, -3.5), (36, 22, 0.4), b3)

        # 16 buildings across 3 depth tiers with varied heights, rooftop AC units & spire antennas
        towers = [
            # Tier 1 foreground/mid
            (-4.2, 5.2, 8.8, 1.75, b1, True),
            (-1.9, 6.2, 11.4, 1.80, b2, True),
            (1.6, 5.8, 9.6, 1.70, b1, True),
            (3.9, 5.1, 8.2, 1.75, b2, True),
            # Tier 2 midground
            (-5.8, 8.8, 12.2, 2.1, b3, True),
            (-3.0, 9.4, 14.5, 2.0, b1, True),
            (0.0, 9.0, 13.8, 2.2, b3, True),
            (2.8, 9.6, 12.8, 1.9, b2, True),
            (5.6, 8.6, 11.0, 2.1, b1, True),
            # Tier 3 horizon skyline silhouettes
            (-7.5, 13.5, 16.0, 2.6, b3, False),
            (-4.5, 14.2, 18.5, 2.5, b2, False),
            (-1.5, 14.8, 20.0, 2.6, b3, False),
            (1.4, 14.4, 17.5, 2.4, b2, False),
            (4.3, 14.0, 19.0, 2.5, b3, False),
            (7.2, 13.6, 15.5, 2.6, b2, False),
            (9.8, 13.8, 14.0, 2.4, b3, False),
        ]
        for i, (bx, by, bh, bw, bm, draw_wins) in enumerate(towers):
            top_z = bh - 3.5
            _add_box(col, f"cs_tower_{i}", (bx, by, bh * 0.5 - 3.5), (bw, bw, bh), bm, outline=(cel_out and i < 6))
            _add_box(col, f"cs_ac_{i}", (bx + 0.25, by, top_z + 0.22), (bw * 0.35, bw * 0.35, 0.44), roof_m)
            if i % 2 == 0:
                _add_cyl(col, f"cs_ant_{i}", (bx - 0.2, by, top_z + 0.75), 0.04, 1.5, roof_m, segments=8)
            if draw_wins:
                for wz_i in range(6):
                    wz = -0.3 + wz_i * 0.85
                    for wx in (-0.38, 0.0, 0.38):
                        _add_box(col, f"cs_w_{i}_{wz_i}_{wx}", (bx + wx, by - bw * 0.5 - 0.02, wz), (0.26, 0.04, 0.40), win_c if (wz_i + i + int(wx * 10)) % 3 else win_w)

    elif env_name == "factory_exterior":
        asph = make_material("fe_yard", "#334155", render_style, "asphalt", 0.9)
        fac = make_material("fe_fac", "#475569", render_style, "concrete", 0.85)
        roof_m = make_material("fe_roof", "#1E293B", render_style, "brushed_metal", 0.4, 0.7)
        tank = make_material("fe_tank", "#94A3B8", render_style, "brushed_metal", 0.28, 0.82)
        door_m = make_material("fe_door", "#F59E0B", render_style, "matte", 0.5)
        pipe_m = make_material("fe_pipe", "#64748B", render_style, "brushed_metal", 0.35, 0.85)
        win_m = make_material("fe_win", "#7DD3FC", render_style, "neon_emission", emission_strength=1.4)
        hill_m = make_material("fe_hill", "#1E293B", render_style, "concrete", 0.90)

        _add_box(col, "fe_yard", (0, 2.5, -0.05), (26, 22, 0.1), asph)
        # Articulated factory facade + 3 sawtooth industrial roof bays
        _add_box(col, "fe_building", (0, 4.9, 2.1), (10.5, 3.2, 4.2), fac, outline=cel_out)
        for s_i, sx in enumerate((-3.2, 0.0, 3.2)):
            _add_gable_roof(col, f"fe_saw_{s_i}", (sx, 4.9, 4.18), 3.4, 3.3, 1.05, roof_m, outline=cel_out)
        # Dual roller bay doors with yellow safety frame + rooftop truss
        for dx in (-1.35, 1.35):
            _add_box(col, f"fe_bay_fr_{dx}", (dx, 3.26, 1.05), (1.75, 0.10, 2.05), roof_m)
            _add_box(col, f"fe_bay_dr_{dx}", (dx, 3.22, 0.98), (1.50, 0.08, 1.85), door_m)
        _add_box(col, "fe_truss", (0, 3.45, 5.45), (5.2, 0.16, 0.18), roof_m)
        # Horizontal industrial pipe run + silos + twin smokestacks + horizon wall
        _add_cyl(col, "fe_pipe_main", (0, 3.05, 3.45), 0.14, 9.6, pipe_m, (0, 90, 0), segments=12)
        for wx in (-3.6, 3.6):
            _add_box(col, f"fe_win_{wx}", (wx, 3.26, 2.75), (1.3, 0.08, 0.72), win_m)
        for tx in (-4.4, 4.4):
            _add_cyl(col, f"fe_tank_{tx}", (tx, 2.95, 1.75), 0.56, 3.5, tank, (0, 0, 0), 18, outline=cel_out)
        for sx in (-2.4, 2.4):
            _add_cyl(col, f"fe_stack_{sx}", (sx, 5.9, 5.2), 0.34, 4.2, roof_m, segments=14)
        # Background skyline barrier so no void appears at horizon
        _add_box(col, "fe_horizon", (0, 13.5, 1.4), (30, 1.0, 2.8), hill_m)

    # Mount all screens onto calibrated slots
    default_slot = cfg["slots"].get("bg_screen", {"loc": [0.0, 2.6, 2.1], "rot_z_deg": 0.0, "scale": 2.0})
    for idx, sc_asset in enumerate(screens_assets):
        sl_name = sc_asset.get("slot") or "bg_screen"
        slot_tf = dict(cfg["slots"].get(sl_name, default_slot))
        if idx > 0 and sl_name == "bg_screen":
            slot_tf["loc"] = [slot_tf["loc"][0] + idx * 1.4, slot_tf["loc"][1], slot_tf["loc"][2]]
        _mount_screen(col, f"VC_Screen_{idx}", sc_asset, slot_tf, render_style)

    return cfg
