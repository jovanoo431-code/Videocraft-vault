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


LIGHTING_MOODS: Dict[str, Dict[str, Any]] = {
    "bright_day": {
        "sky_top": "#4A90E2",
        "sky_horizon": "#CFE7FF",
        "sun_energy": 4.2,
        "sun_color": "#FFF6E5",
        "sun_rot_deg": (48, 12, -32),
        "sun_elev_deg": 38.0,
        "fill_energy": 115.0,
        "fill_color": "#DCEBFF",
        "rim_energy": 160.0,
        "rim_color": "#FFFBEB",
        "world_strength": 0.90,
        "physical_sky": True,
    },
    "dramatic_lab": {
        "sky_top": "#0F1D3A",
        "sky_horizon": "#1E325C",
        "sun_energy": 2.6,
        "sun_color": "#E0F2FE",
        "sun_rot_deg": (54, -22, -45),
        "sun_elev_deg": 24.0,
        "fill_energy": 145.0,
        "fill_color": "#60A5FA",
        "rim_energy": 220.0,
        "rim_color": "#F97316",
        "world_strength": 0.72,
        "physical_sky": False,
    },
    "moody_overcast": {
        "sky_top": "#475569",
        "sky_horizon": "#94A3B8",
        "sun_energy": 2.2,
        "sun_color": "#E2E8F0",
        "sun_rot_deg": (60, 0, -20),
        "sun_elev_deg": 18.0,
        "fill_energy": 120.0,
        "fill_color": "#CBD5E1",
        "rim_energy": 130.0,
        "rim_color": "#FFFFFF",
        "world_strength": 0.80,
        "physical_sky": True,
    },
    "neon_hype": {
        "sky_top": "#1A0B2E",
        "sky_horizon": "#2E1065",
        "sun_energy": 2.6,
        "sun_color": "#F5D0FE",
        "sun_rot_deg": (44, 18, -38),
        "sun_elev_deg": 12.0,
        "fill_energy": 125.0,
        "fill_color": "#D946EF",
        "rim_energy": 240.0,
        "rim_color": "#22D3EE",
        "world_strength": 0.70,
        "physical_sky": False,
    },
    "cold_freeze": {
        "sky_top": "#0C2D48",
        "sky_horizon": "#7DD3FC",
        "sun_energy": 3.4,
        "sun_color": "#E0F7FF",
        "sun_rot_deg": (50, -15, -28),
        "sun_elev_deg": 28.0,
        "fill_energy": 130.0,
        "fill_color": "#7DD3FC",
        "rim_energy": 190.0,
        "rim_color": "#FFFFFF",
        "world_strength": 0.85,
        "physical_sky": True,
    },
}


# Guaranteed non-clipping Stage Anchors for 9:16 (1080x1920)
_DEFAULT_CAMS = {
    "hero_med": {"loc": [0.0, -3.75, 1.32], "target": [0.0, 0.25, 1.12], "lens": 36.0},
    "two_shot": {"loc": [0.0, -4.65, 1.48], "target": [0.0, 0.35, 1.18], "lens": 33.0},
    "wide_establish": {"loc": [0.22, -5.85, 1.72], "target": [0.0, 0.85, 1.28], "lens": 32.0},
    "over_shoulder": {"loc": [-1.25, -2.55, 1.48], "target": [0.55, 0.75, 1.28], "lens": 40.0},
    "screen_closeup": {"loc": [0.0, -1.25, 2.28], "target": [0.0, 2.85, 2.28], "lens": 34.0},
    "low_dramatic": {"loc": [0.42, -3.25, 0.56], "target": [0.0, 0.25, 1.38], "lens": 34.0},
    "drone_high": {"loc": [-2.2, -7.8, 4.9], "target": [0.0, 1.1, 1.35], "lens": 32.0},
}


ENV_CATALOG: Dict[str, Dict[str, Any]] = {
    "warehouse_giant": {
        "outdoor": False,
        "slots": {
            "center_hero": {"loc": [0.0, -0.25, 0.0], "rot_z_deg": 0.0},
            "left_actor": {"loc": [-0.82, -0.10, 0.0], "rot_z_deg": -22.0},
            "right_actor": {"loc": [0.82, -0.10, 0.0], "rot_z_deg": 22.0},
            "desk_chair": {"loc": [-0.95, 0.35, 0.0], "rot_z_deg": -15.0},
            "bg_screen": {"loc": [0.22, 2.85, 2.52], "rot_z_deg": 0.0, "scale": 2.30},
            "hero_prop": {"loc": [0.75, 1.35, 0.0], "rot_z_deg": 18.0},
        },
        "cam_views": {
            **_DEFAULT_CAMS,
            "hero_med": {"loc": [-0.15, -3.95, 1.32], "target": [0.12, 0.45, 1.24], "lens": 35.0},
            "wide_establish": {"loc": [0.15, -5.85, 1.75], "target": [0.0, 0.9, 1.35], "lens": 31.0},
        },
    },
    "bedroom_desk": {
        "outdoor": False,
        "slots": {
            "desk_chair": {"loc": [-0.36, 0.42, 0.0], "rot_z_deg": 135.0},
            "center_hero": {"loc": [-0.45, -0.35, 0.0], "rot_z_deg": 10.0},
            "window_peek": {"loc": [1.02, 1.50, 0.0], "rot_z_deg": 25.0},
            "left_actor": {"loc": [-0.88, -0.15, 0.0], "rot_z_deg": -22.0},
            "right_actor": {"loc": [0.88, -0.15, 0.0], "rot_z_deg": 22.0},
            "bg_screen": {"loc": [0.18, 1.32, 1.22], "rot_z_deg": 0.0, "scale": 1.05},
            "hero_prop": {"loc": [-0.65, 1.16, 0.78], "rot_z_deg": 12.0},
        },
        "cam_views": {
            **_DEFAULT_CAMS,
            "hero_med": {"loc": [0.88, -2.55, 1.46], "target": [0.02, 0.85, 1.12], "lens": 34.0},
            "two_shot": {"loc": [1.05, -3.15, 1.52], "target": [0.12, 0.92, 1.16], "lens": 31.0},
            "over_shoulder": {"loc": [-1.25, -2.45, 1.48], "target": [0.15, 1.05, 1.16], "lens": 36.0},
            "screen_closeup": {"loc": [0.18, -0.95, 1.22], "target": [0.18, 1.32, 1.22], "lens": 32.0},
        },
    },
    "tech_lab_vault": {
        "outdoor": False,
        "slots": {
            "center_hero": {"loc": [0.0, -0.35, 0.0], "rot_z_deg": 0.0},
            "left_actor": {"loc": [-0.78, -0.35, 0.0], "rot_z_deg": -22.0},
            "right_actor": {"loc": [0.78, -0.35, 0.0], "rot_z_deg": 22.0},
            "desk_chair": {"loc": [-0.85, 0.40, 0.0], "rot_z_deg": -18.0},
            "bg_screen": {"loc": [0.0, 2.75, 2.68], "rot_z_deg": 0.0, "scale": 1.98},
            "hero_prop": {"loc": [0.0, 1.40, 0.0], "rot_z_deg": 0.0},
        },
        "cam_views": {
            **_DEFAULT_CAMS,
            "hero_med": {"loc": [0.0, -4.15, 1.36], "target": [0.0, 0.55, 1.32], "lens": 35.0},
            "screen_closeup": {"loc": [0.0, -1.25, 2.58], "target": [0.0, 2.75, 2.68], "lens": 34.0},
        },
    },
    "suburban_street": {
        "outdoor": True,
        "slots": {
            "center_hero": {"loc": [0.0, -0.35, 0.0], "rot_z_deg": 0.0},
            "left_actor": {"loc": [-0.82, -0.25, 0.0], "rot_z_deg": -22.0},
            "right_actor": {"loc": [0.82, -0.25, 0.0], "rot_z_deg": 22.0},
            "curb_seat": {"loc": [0.0, 0.72, 0.0], "rot_z_deg": 0.0},
            "bg_screen": {"loc": [0.58, 2.55, 1.85], "rot_z_deg": 8.0, "scale": 1.58},
            "hero_prop": {"loc": [-0.45, 1.85, 0.0], "rot_z_deg": -8.0},
        },
        "cam_views": _DEFAULT_CAMS,
    },
    "retail_store": {
        "outdoor": False,
        "slots": {
            "center_hero": {"loc": [0.0, -0.35, 0.0], "rot_z_deg": 0.0},
            "desk_chair": {"loc": [-0.35, 0.65, 0.0], "rot_z_deg": 0.0},
            "left_actor": {"loc": [-0.78, -0.25, 0.0], "rot_z_deg": -20.0},
            "right_actor": {"loc": [0.78, -0.25, 0.0], "rot_z_deg": 20.0},
            "bg_screen": {"loc": [0.55, 1.95, 1.62], "rot_z_deg": 8.0, "scale": 1.32},
            "hero_prop": {"loc": [0.55, 0.85, 0.92], "rot_z_deg": 0.0},
        },
        "cam_views": {
            **_DEFAULT_CAMS,
            "screen_closeup": {"loc": [0.55, -0.35, 1.62], "target": [0.55, 1.95, 1.62], "lens": 33.0},
        },
    },
    "city_skyline": {
        "outdoor": True,
        "slots": {
            "center_hero": {"loc": [0.0, 0.0, 0.0], "rot_z_deg": 0.0},
            "left_actor": {"loc": [-0.85, 0.0, 0.0], "rot_z_deg": -20.0},
            "right_actor": {"loc": [0.85, 0.0, 0.0], "rot_z_deg": 20.0},
            "rooftop_hang": {"loc": [0.58, 1.85, 2.82], "rot_z_deg": 12.0, "scale": 1.44},
            "bg_screen": {"loc": [0.58, 1.85, 2.82], "rot_z_deg": 12.0, "scale": 1.44},
            "hero_prop": {"loc": [-0.15, 0.85, 0.2], "rot_z_deg": 0.0},
        },
        "cam_views": {
            **_DEFAULT_CAMS,
            "drone_high": {"loc": [-1.85, -6.2, 3.85], "target": [0.05, 1.15, 1.55], "lens": 31.0},
        },
    },
    "factory_exterior": {
        "outdoor": True,
        "slots": {
            "center_hero": {"loc": [0.0, -0.45, 0.0], "rot_z_deg": 0.0},
            "left_actor": {"loc": [-0.85, -0.35, 0.0], "rot_z_deg": -22.0},
            "right_actor": {"loc": [0.85, -0.35, 0.0], "rot_z_deg": 22.0},
            "bg_screen": {"loc": [0.0, 3.35, 3.15], "rot_z_deg": 0.0, "scale": 2.65},
            "hero_prop": {"loc": [0.85, 1.45, 0.0], "rot_z_deg": -15.0},
        },
        "cam_views": _DEFAULT_CAMS,
    },
}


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


def _add_tree(col: Any, name: str, loc: Tuple[float, float, float], render_style: str) -> None:
    trunk_m = make_material(f"{name}_trunk", "#78350F", render_style, "wood", 0.8)
    leaf_m = make_material(f"{name}_leaf", "#16A34A", render_style, "matte", 0.72)
    _add_cyl(col, f"{name}_t", (loc[0], loc[1], 0.55), 0.14, 1.1, trunk_m, segments=10)
    for idx, (dx, dy, dz, r) in enumerate([(0.0, 0.0, 1.55, 0.65), (-0.28, 0.15, 1.32, 0.48), (0.28, -0.10, 1.36, 0.46)]):
        mesh = bpy.data.meshes.new(f"{name}_c_{idx}_m")
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=10, radius=r)
        bm.to_mesh(mesh)
        bm.free()
        for p in mesh.polygons:
            p.use_smooth = True
        ob = bpy.data.objects.new(f"{name}_c_{idx}", mesh)
        ob.location = (loc[0] + dx, loc[1] + dy, dz)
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
            sky.air_density = 1.2
        if hasattr(sky, "ozone_density"):
            sky.ozone_density = 1.2
        bg.inputs["Strength"].default_value = 0.60
        nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    else:
        bg.inputs["Strength"].default_value = float(mood["world_strength"])
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.35
        cr.color_ramp.elements[0].color = hex_to_linear_rgba(mood["sky_horizon"], 1.0)
        cr.color_ramp.elements[1].position = 0.78
        cr.color_ramp.elements[1].color = hex_to_linear_rgba(mood["sky_top"], 1.0)
        nt.links.new(sep.outputs["Z"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # 3-Point Cinema Lighting: Key Sun + Warm/Cool Fill + Rim separation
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
    fill_d.size = 4.8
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
    rim.location = (2.2, 2.8, 3.0)
    rim.rotation_euler = (math.radians(-62), 0.0, math.radians(145))
    col.objects.link(rim)


def _mount_screen(
    col: Any,
    name: str,
    screen_asset: Dict[str, Any],
    slot_tf: Dict[str, Any],
    render_style: str,
) -> None:
    aspect = float(screen_asset.get("aspect", 16.0 / 9.0))
    scale = float(slot_tf.get("scale", 1.8))
    w = scale
    h = scale / aspect
    loc = tuple(slot_tf.get("loc", [0.0, 2.5, 2.0]))
    rot_z = float(slot_tf.get("rot_z_deg", 0.0))

    frame_m = make_material(f"{name}_bezel", "#0F172A", render_style, "brushed_metal", 0.35, 0.7)
    _add_box(col, f"{name}_bezel", (loc[0], loc[1] + 0.04, loc[2]), (w + 0.12, 0.07, h + 0.12), frame_m, (0, 0, rot_z), outline=(render_style == "cel_comic"))

    scr_m = make_image_sequence_material(
        f"{name}_mat",
        screen_asset["first_frame"],
        frame_count=int(screen_asset["frame_count"]),
        emission_strength=1.22,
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
        sky_w = make_material("bd_win_sky", "#7DD3FC", render_style, "neon_emission", emission_strength=2.2)
        curtain_m = make_material("bd_curtain", "#1E40AF", render_style, "matte", 0.85)

        _add_box(col, "bd_floor", (0, 0.5, -0.05), (8, 8, 0.1), fl)
        _add_box(col, "bd_back_wall", (0, 2.45, 2.0), (8, 0.2, 4.2), wall)
        _add_box(col, "bd_baseboard", (0, 2.34, 0.08), (8, 0.05, 0.16), trim)
        _add_box(col, "bd_left_wall", (-2.4, 0.5, 2.0), (0.2, 7, 4.2), wall)

        # Real framed window with sky light & curtains
        _add_box(col, "bd_win_outer", (1.42, 2.34, 1.80), (1.36, 0.10, 1.40), trim, outline=cel_out)
        _add_box(col, "bd_win_sky", (1.42, 2.31, 1.80), (1.16, 0.04, 1.20), sky_w)
        _add_box(col, "bd_win_bar_v", (1.42, 2.28, 1.80), (0.05, 0.06, 1.24), trim)
        _add_box(col, "bd_win_bar_h", (1.42, 2.28, 1.80), (1.20, 0.06, 0.05), trim)
        _add_box(col, "bd_curt_l", (0.76, 2.24, 1.82), (0.24, 0.12, 1.65), curtain_m)
        _add_box(col, "bd_curt_r", (2.08, 2.24, 1.82), (0.24, 0.12, 1.65), curtain_m)

        # Framed posters & bookshelf on left side
        for idx, (px, pz, pcol) in enumerate([(-1.05, 2.05, "#D946EF"), (-0.35, 2.20, "#FACC15")]):
            _add_box(col, f"bd_pf_{idx}", (px, 2.34, pz), (0.56, 0.04, 0.72), trim)
            _add_box(col, f"bd_pi_{idx}", (px, 2.31, pz), (0.46, 0.03, 0.62), make_material(f"bd_pcol_{idx}", pcol, render_style, "neon_emission", emission_strength=1.2))
        _add_box(col, "bd_shelf", (-1.85, 2.15, 0.95), (0.85, 0.36, 1.90), make_material("bd_sh_w", "#78350F", render_style, "wood", 0.55))
        for bz, bcol in ((0.68, "#EF4444"), (1.12, "#38BDF8"), (1.56, "#22C55E")):
            _add_box(col, f"bd_books_{bz}", (-1.85, 2.10, bz), (0.55, 0.24, 0.28), make_material(f"bd_bk_{bz}", bcol, render_style, "matte"))

        # Real 4-legged Studio Desk + Monitor Stand + Mat + Keyboard + Mouse + Gaming RGB PC
        _add_box(col, "bd_desk_top", (0.0, 1.24, 0.74), (1.92, 0.76, 0.06), desk_m, outline=cel_out)
        for lx, ly in ((-0.88, 0.92), (0.88, 0.92), (-0.88, 1.56), (0.88, 1.56)):
            _add_box(col, f"bd_dleg_{lx}_{ly}", (lx, ly, 0.36), (0.055, 0.055, 0.72), metal_m)
        _add_box(col, "bd_desk_mat", (0.05, 1.12, 0.775), (0.92, 0.42, 0.01), make_material("bd_mat", "#0F172A", render_style, "matte"))
        _add_box(col, "bd_kb", (0.02, 1.05, 0.79), (0.44, 0.16, 0.025), rgb_m)
        _add_box(col, "bd_mouse", (0.36, 1.05, 0.79), (0.075, 0.11, 0.03), cyan_m)
        _add_box(col, "bd_mon_stand", (0.05, 1.38, 0.88), (0.12, 0.08, 0.24), metal_m)
        # Glass Gaming PC tower with glowing RGB fans
        _add_box(col, "bd_pc_case", (-0.68, 1.22, 1.02), (0.28, 0.48, 0.50), make_material("bd_pc", "#090D16", render_style, "brushed_metal", 0.3, 0.8), outline=cel_out)
        _add_box(col, "bd_pc_fan1", (-0.68, 0.97, 1.12), (0.16, 0.02, 0.16), rgb_m)
        _add_box(col, "bd_pc_fan2", (-0.68, 0.97, 0.92), (0.16, 0.02, 0.16), cyan_m)

    elif env_name == "tech_lab_vault":
        fl = make_material("lv_floor", "#0F172A", render_style, "brushed_metal", 0.22, 0.75)
        wall = make_material("lv_wall", "#1E293B", render_style, "brushed_metal", 0.40, 0.65)
        rack_m = make_material("lv_rack", "#090D16", render_style, "brushed_metal", 0.35, 0.70)
        steel = make_material("lv_steel", "#94A3B8", render_style, "brushed_metal", 0.25, 0.88)
        gold = make_material("lv_gold", "#F59E0B", render_style, "gold_coin", 0.25, 0.85)
        led_b = make_material("lv_led_b", "#38BDF8", render_style, "neon_emission", emission_strength=2.6)
        led_g = make_material("lv_led_g", "#22C55E", render_style, "neon_emission", emission_strength=2.4)

        _add_box(col, "lv_floor", (0, 1.0, -0.05), (14, 14, 0.1), fl)
        _add_box(col, "lv_wall", (0, 3.65, 2.6), (14, 0.3, 5.6), wall)

        # True 3D Recessed Vault Door Frame & Radial Bolts (clean behind low props)
        _add_cyl(col, "lv_vault_outer", (0, 3.44, 1.48), 1.38, 0.26, steel, (90, 0, 0), 28, outline=cel_out)
        _add_cyl(col, "lv_vault_inner", (0, 3.36, 1.48), 1.12, 0.22, wall, (90, 0, 0), 28)
        for bi in range(12):
            ang = bi * (math.tau / 12.0)
            _add_cyl(col, f"lv_bolt_{bi}", (1.24 * math.cos(ang), 3.30, 1.48 + 1.24 * math.sin(ang)), 0.055, 0.12, gold, (90, 0, 0), 10)
        for ang in range(0, 360, 60):
            _add_box(col, f"lv_spoke_{ang}", (0, 3.22, 1.48), (0.88, 0.06, 0.06), gold, (0, ang, 0))
        _add_cyl(col, "lv_hub", (0, 3.20, 1.48), 0.18, 0.12, steel, (90, 0, 0), 16)

        # 4 Server Racks with Glowing Status LEDs on Left & Right Wings
        for rx in (-2.25, -1.45, 1.45, 2.25):
            _add_box(col, f"lv_sr_{rx}", (rx, 2.75, 1.35), (0.68, 0.68, 2.70), rack_m, outline=cel_out)
            for row_i in range(7):
                lz = 0.45 + row_i * 0.32
                _add_box(col, f"lv_led_{rx}_{row_i}", (rx, 2.40, lz), (0.50, 0.02, 0.045), led_b if row_i % 2 == 0 else led_g)

    elif env_name == "suburban_street":
        asph = make_material("st_road", "#334155", render_style, "asphalt", 0.9)
        stripe = make_material("st_stripe", "#FACC15", render_style, "matte", 0.7)
        curb = make_material("st_curb", "#CBD5E1", render_style, "concrete", 0.85)
        grass = make_material("st_grass", "#4ADE80", render_style, "grass", 0.85)
        house_a = make_material("st_house_a", "#FEF3C7", render_style, "painted_plaster")
        house_b = make_material("st_house_b", "#E0F2FE", render_style, "painted_plaster")
        roof_o = make_material("st_roof_o", "#EA580C", render_style, "roof_tile")
        roof_g = make_material("st_roof_g", "#0F766E", render_style, "roof_tile")
        win_m = make_material("st_win", "#38BDF8", render_style, "neon_emission", emission_strength=1.5)
        door_m = make_material("st_door", "#78350F", render_style, "wood")

        _add_box(col, "st_road", (0, -0.5, -0.06), (24, 3.6, 0.12), asph)
        for sx in range(-6, 8, 2):
            _add_box(col, f"st_dash_{sx}", (sx, -0.45, 0.005), (0.85, 0.12, 0.01), stripe)
        # Raised curb right at y=0.95..1.55 (top Z=0.24 matching curb_seat!)
        _add_box(col, "st_sidewalk", (0, 1.25, 0.12), (24, 1.4, 0.24), curb, outline=cel_out)
        _add_box(col, "st_lawn", (0, 5.5, 0.05), (24, 7.5, 0.1), grass)

        for idx, (hx, hc, rc) in enumerate([(-2.8, house_a, roof_o), (2.5, house_b, roof_g)]):
            _add_box(col, f"st_house_{idx}", (hx, 5.2, 1.25), (3.1, 2.6, 2.5), hc, outline=cel_out)
            _add_box(col, f"st_roof_{idx}", (hx, 5.2, 2.75), (3.45, 2.95, 0.65), rc, outline=cel_out)
            _add_box(col, f"st_door_{idx}", (hx, 3.88, 0.72), (0.55, 0.06, 1.25), door_m)
            for wx in (-0.85, 0.85):
                _add_box(col, f"st_win_{idx}_{wx}", (hx + wx, 3.88, 1.55), (0.62, 0.06, 0.62), win_m)
        _add_tree(col, "st_tree_L", (-4.8, 3.8, 0.0), render_style)
        _add_tree(col, "st_tree_R", (4.6, 3.8, 0.0), render_style)

    elif env_name == "retail_store":
        fl = make_material("rs_floor", "#E2E8F0", render_style, "concrete", 0.42)
        wall = make_material("rs_wall", "#334155", render_style, "painted_plaster", 0.72)
        cnt = make_material("rs_counter", "#0F172A", render_style, "matte", 0.42)
        shelf_m = make_material("rs_shelf", "#1E293B", render_style, "brushed_metal", 0.35, 0.7)
        neon = make_material("rs_neon", "#38BDF8", render_style, "neon_emission", emission_strength=2.5)
        _add_box(col, "rs_floor", (0, 1.0, -0.05), (10, 10, 0.1), fl)
        _add_box(col, "rs_wall", (0, 2.85, 2.2), (10, 0.25, 4.6), wall)
        # Clean Matte Checkout Counter + POS Monitor
        _add_box(col, "rs_counter", (0.0, 0.85, 0.46), (2.4, 0.65, 0.92), cnt, outline=cel_out)
        _add_box(col, "rs_pos", (-0.65, 0.82, 1.06), (0.34, 0.05, 0.24), neon)
        # Stocked Retail Product Shelving Units with Colorful GPU/RAM Boxes
        box_cols = ("#EF4444", "#22C55E", "#FACC15", "#38BDF8", "#D946EF")
        for sx in (-1.65, 1.85):
            _add_box(col, f"rs_rack_{sx}", (sx, 2.50, 1.35), (1.45, 0.42, 2.70), shelf_m)
            for row_i, rz in enumerate((0.65, 1.25, 1.85)):
                _add_box(col, f"rs_pl_{sx}_{row_i}", (sx, 2.38, rz), (1.35, 0.40, 0.04), shelf_m)
                for ci in range(4):
                    bx = sx - 0.46 + ci * 0.31
                    bm_c = make_material(f"rs_bx_{sx}_{row_i}_{ci}", box_cols[(row_i + ci) % len(box_cols)], render_style, "matte")
                    _add_box(col, f"rs_prod_{sx}_{row_i}_{ci}", (bx, 2.36, rz + 0.16), (0.24, 0.26, 0.26), bm_c)
        # Glowing store aisle header sign
        _add_box(col, "rs_aisle_sign", (-0.95, 2.65, 2.52), (1.35, 0.08, 0.32), neon)

    elif env_name == "city_skyline":
        roof_m = make_material("cs_roof", "#475569", render_style, "concrete", 0.85)
        b1 = make_material("cs_b1", "#1E293B", render_style, "concrete", 0.72)
        b2 = make_material("cs_b2", "#334155", render_style, "concrete", 0.72)
        win_c = make_material("cs_win_c", "#38BDF8", render_style, "neon_emission", emission_strength=2.0)
        win_w = make_material("cs_win_w", "#FDE047", render_style, "neon_emission", emission_strength=1.8)
        _add_box(col, "cs_rooftop", (0, 0.6, -0.15), (4.8, 4.2, 0.3), roof_m, outline=cel_out)
        _add_box(col, "cs_parapet", (0, 2.62, 0.15), (4.8, 0.16, 0.35), roof_m)
        for i, (bx, by, bh, bm) in enumerate([
            (-3.6, 5.2, 8.5, b1),
            (-1.2, 6.8, 11.2, b2),
            (1.6, 6.2, 9.6, b1),
            (3.8, 5.5, 7.8, b2),
            (0.2, 9.2, 13.0, b1),
        ]):
            _add_box(col, f"cs_tower_{i}", (bx, by, bh * 0.5 - 3.5), (1.75, 1.75, bh), bm, outline=cel_out)
            # Individual illuminated window grid instead of single flat blue stripe
            for wz_i in range(6):
                wz = -0.4 + wz_i * 0.82
                for wx in (-0.36, 0.36):
                    _add_box(col, f"cs_w_{i}_{wz_i}_{wx}", (bx + wx, by - 0.89, wz), (0.42, 0.04, 0.42), win_c if (wz_i + i) % 3 else win_w)

    elif env_name == "factory_exterior":
        asph = make_material("fe_yard", "#334155", render_style, "asphalt", 0.9)
        fac = make_material("fe_fac", "#475569", render_style, "concrete", 0.85)
        roof_m = make_material("fe_roof", "#1E293B", render_style, "brushed_metal", 0.4, 0.7)
        tank = make_material("fe_tank", "#CBD5E1", render_style, "brushed_metal", 0.28, 0.82)
        door_m = make_material("fe_door", "#F59E0B", render_style, "matte", 0.5)
        win_m = make_material("fe_win", "#7DD3FC", render_style, "neon_emission", emission_strength=1.5)
        _add_box(col, "fe_yard", (0, 1.5, -0.05), (18, 16, 0.1), asph)
        _add_box(col, "fe_building", (0, 4.8, 2.2), (9.5, 3.2, 4.4), fac, outline=cel_out)
        _add_box(col, "fe_roof", (0, 4.8, 4.52), (10.0, 3.6, 0.26), roof_m)
        _add_box(col, "fe_bay_door", (0, 3.18, 0.95), (1.6, 0.08, 1.9), door_m)
        for wx in (-2.6, 2.6):
            _add_box(col, f"fe_win_{wx}", (wx, 3.18, 2.65), (1.2, 0.08, 0.72), win_m)
        for tx in (-3.4, -2.1, 2.2, 3.5):
            _add_cyl(col, f"fe_tank_{tx}", (tx, 3.05, 1.65), 0.52, 3.3, tank, (0, 0, 0), 18, outline=cel_out)

    # Mount all screens onto calibrated slots
    default_slot = cfg["slots"].get("bg_screen", {"loc": [0.0, 2.6, 2.1], "rot_z_deg": 0.0, "scale": 2.0})
    for idx, sc_asset in enumerate(screens_assets):
        sl_name = sc_asset.get("slot") or "bg_screen"
        slot_tf = dict(cfg["slots"].get(sl_name, default_slot))
        if idx > 0 and sl_name == "bg_screen":
            slot_tf["loc"] = [slot_tf["loc"][0] + idx * 1.4, slot_tf["loc"][1], slot_tf["loc"][2]]
        _mount_screen(col, f"VC_Screen_{idx}", sc_asset, slot_tf, render_style)

    return cfg
