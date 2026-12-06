#!/usr/bin/env python3
"""
7 Modular 3D Environments with Semantic Stage Anchors (`slots` + `cam_views`)
and 5 `lighting_mood` presets. Pure-Python `ENV_CATALOG` can be imported without bpy.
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
        "fill_energy": 95.0,
        "fill_color": "#DCEBFF",
        "rim_energy": 140.0,
        "rim_color": "#FFFBEB",
        "world_strength": 0.95,
    },
    "dramatic_lab": {
        "sky_top": "#162447",
        "sky_horizon": "#253B6E",
        "sun_energy": 2.8,
        "sun_color": "#E0F2FE",
        "sun_rot_deg": (54, -22, -45),
        "fill_energy": 145.0,
        "fill_color": "#60A5FA",
        "rim_energy": 220.0,
        "rim_color": "#F97316",
        "world_strength": 0.82,
    },
    "moody_overcast": {
        "sky_top": "#475569",
        "sky_horizon": "#94A3B8",
        "sun_energy": 2.1,
        "sun_color": "#E2E8F0",
        "sun_rot_deg": (60, 0, -20),
        "fill_energy": 110.0,
        "fill_color": "#CBD5E1",
        "rim_energy": 110.0,
        "rim_color": "#FFFFFF",
        "world_strength": 0.80,
    },
    "neon_hype": {
        "sky_top": "#1A0B2E",
        "sky_horizon": "#2E1065",
        "sun_energy": 2.6,
        "sun_color": "#F5D0FE",
        "sun_rot_deg": (44, 18, -38),
        "fill_energy": 100.0,
        "fill_color": "#D946EF",
        "rim_energy": 240.0,
        "rim_color": "#22D3EE",
        "world_strength": 0.72,
    },
    "cold_freeze": {
        "sky_top": "#0C2D48",
        "sky_horizon": "#7DD3FC",
        "sun_energy": 3.4,
        "sun_color": "#E0F7FF",
        "sun_rot_deg": (50, -15, -28),
        "fill_energy": 120.0,
        "fill_color": "#7DD3FC",
        "rim_energy": 180.0,
        "rim_color": "#FFFFFF",
        "world_strength": 0.88,
    },
}


# Guaranteed non-clipping Stage Anchors for 9:16 (1080x1920)
_DEFAULT_CAMS = {
    "hero_med": {"loc": [0.0, -3.75, 1.32], "target": [0.0, 0.25, 1.12], "lens": 38.0},
    "wide_establish": {"loc": [0.25, -5.85, 1.72], "target": [0.0, 0.85, 1.28], "lens": 33.0},
    "over_shoulder": {"loc": [-1.25, -2.55, 1.48], "target": [0.55, 0.75, 1.28], "lens": 42.0},
    "screen_closeup": {"loc": [0.0, -0.65, 2.22], "target": [0.0, 2.85, 2.15], "lens": 42.0},
    "low_dramatic": {"loc": [0.42, -3.25, 0.56], "target": [0.0, 0.25, 1.38], "lens": 35.0},
    "drone_high": {"loc": [-2.2, -7.8, 4.9], "target": [0.0, 1.1, 1.35], "lens": 32.0},
}


ENV_CATALOG: Dict[str, Dict[str, Any]] = {
    "warehouse_giant": {
        "slots": {
            "center_hero": {"loc": [0.0, -0.25, 0.0], "rot_z_deg": 0.0},
            "left_actor": {"loc": [-0.88, 0.15, 0.0], "rot_z_deg": -24.0},
            "right_actor": {"loc": [0.88, 0.15, 0.0], "rot_z_deg": 24.0},
            "desk_chair": {"loc": [-0.95, 0.35, 0.0], "rot_z_deg": -15.0},
            "bg_screen": {"loc": [0.22, 2.85, 2.52], "rot_z_deg": 0.0, "scale": 2.35},
            "hero_prop": {"loc": [0.75, 1.35, 0.0], "rot_z_deg": 18.0},
        },
        "cam_views": {
            **_DEFAULT_CAMS,
            "hero_med": {"loc": [-0.15, -3.95, 1.32], "target": [0.12, 0.45, 1.24], "lens": 36.0},
            "wide_establish": {"loc": [0.15, -5.85, 1.75], "target": [0.0, 0.9, 1.35], "lens": 32.0},
        },
    },
    "bedroom_desk": {
        "slots": {
            "desk_chair": {"loc": [0.0, 0.30, 0.0], "rot_z_deg": 18.0},
            "center_hero": {"loc": [-0.45, -0.30, 0.0], "rot_z_deg": 10.0},
            "window_peek": {"loc": [1.35, 1.65, 0.0], "rot_z_deg": 32.0},
            "left_actor": {"loc": [-0.95, 0.10, 0.0], "rot_z_deg": -20.0},
            "bg_screen": {"loc": [0.15, 1.25, 1.18], "rot_z_deg": -10.0, "scale": 1.05},
            "hero_prop": {"loc": [-0.62, 1.18, 0.78], "rot_z_deg": 12.0},
        },
        "cam_views": {
            **_DEFAULT_CAMS,
            "hero_med": {"loc": [-0.45, -3.25, 1.36], "target": [0.08, 0.55, 1.08], "lens": 38.0},
            "screen_closeup": {"loc": [0.05, -0.65, 1.22], "target": [0.15, 1.25, 1.18], "lens": 44.0},
        },
    },
    "tech_lab_vault": {
        "slots": {
            "center_hero": {"loc": [0.0, -0.35, 0.0], "rot_z_deg": 0.0},
            "left_actor": {"loc": [-0.82, -0.35, 0.0], "rot_z_deg": -22.0},
            "right_actor": {"loc": [0.82, -0.35, 0.0], "rot_z_deg": 22.0},
            "desk_chair": {"loc": [-0.85, 0.40, 0.0], "rot_z_deg": -18.0},
            "bg_screen": {"loc": [0.0, 2.75, 2.68], "rot_z_deg": 0.0, "scale": 2.05},
            "hero_prop": {"loc": [0.0, 1.35, 0.0], "rot_z_deg": 0.0},
        },
        "cam_views": {
            **_DEFAULT_CAMS,
            "hero_med": {"loc": [0.0, -4.15, 1.36], "target": [0.0, 0.55, 1.28], "lens": 36.0},
            "screen_closeup": {"loc": [0.0, -0.55, 2.28], "target": [0.0, 2.75, 2.38], "lens": 44.0},
        },
    },
    "suburban_street": {
        "slots": {
            "center_hero": {"loc": [0.0, -0.35, 0.0], "rot_z_deg": 0.0},
            "left_actor": {"loc": [-0.85, -0.25, 0.0], "rot_z_deg": -22.0},
            "right_actor": {"loc": [0.85, -0.25, 0.0], "rot_z_deg": 22.0},
            "curb_seat": {"loc": [0.0, 0.35, 0.0], "rot_z_deg": 0.0},
            "bg_screen": {"loc": [0.65, 2.65, 1.78], "rot_z_deg": 10.0, "scale": 1.65},
            "hero_prop": {"loc": [-0.35, 1.85, 0.0], "rot_z_deg": -8.0},
        },
        "cam_views": _DEFAULT_CAMS,
    },
    "retail_store": {
        "slots": {
            "center_hero": {"loc": [0.0, -0.35, 0.0], "rot_z_deg": 0.0},
            "desk_chair": {"loc": [-0.35, 0.65, 0.0], "rot_z_deg": 0.0},
            "left_actor": {"loc": [-0.85, -0.15, 0.0], "rot_z_deg": -24.0},
            "right_actor": {"loc": [0.85, -0.15, 0.0], "rot_z_deg": 24.0},
            "bg_screen": {"loc": [0.55, 1.95, 1.55], "rot_z_deg": 8.0, "scale": 1.35},
            "hero_prop": {"loc": [0.55, 0.85, 0.92], "rot_z_deg": 0.0},
        },
        "cam_views": _DEFAULT_CAMS,
    },
    "city_skyline": {
        "slots": {
            "center_hero": {"loc": [0.0, 0.0, 0.0], "rot_z_deg": 0.0},
            "left_actor": {"loc": [-0.90, 0.0, 0.0], "rot_z_deg": -20.0},
            "right_actor": {"loc": [0.90, 0.0, 0.0], "rot_z_deg": 20.0},
            "rooftop_hang": {"loc": [0.58, 1.85, 2.82], "rot_z_deg": 12.0, "scale": 1.48},
            "bg_screen": {"loc": [0.58, 1.85, 2.82], "rot_z_deg": 12.0, "scale": 1.48},
            "hero_prop": {"loc": [-0.15, 0.85, 0.2], "rot_z_deg": 0.0},
        },
        "cam_views": {
            **_DEFAULT_CAMS,
            "drone_high": {"loc": [-1.85, -6.2, 3.85], "target": [0.05, 1.15, 1.55], "lens": 32.0},
        },
    },
    "factory_exterior": {
        "slots": {
            "center_hero": {"loc": [0.0, -0.45, 0.0], "rot_z_deg": 0.0},
            "left_actor": {"loc": [-0.90, -0.35, 0.0], "rot_z_deg": -22.0},
            "right_actor": {"loc": [0.90, -0.35, 0.0], "rot_z_deg": 22.0},
            "bg_screen": {"loc": [0.0, 3.35, 3.15], "rot_z_deg": 0.0, "scale": 2.75},
            "hero_prop": {"loc": [0.85, 1.45, 0.0], "rot_z_deg": -15.0},
        },
        "cam_views": _DEFAULT_CAMS,
    },
}


# ---------------------- Blender Scene Architecture Builders ---------------------- #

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
        add_ink_outline(obj, 0.014)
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
        add_ink_outline(obj, 0.014)
    return obj


def _setup_world_and_lights(scene: Any, col: Any, mood_name: str, render_style: str) -> None:
    mood = LIGHTING_MOODS.get(mood_name, LIGHTING_MOODS["bright_day"])
    world = bpy.data.worlds.new("VC_World")
    scene.world = world
    nt = ensure_node_tree(world)
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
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

    # 1. Key Sun Light
    sun_d = bpy.data.lights.new("VC_KeySun", type="SUN")
    sun_d.energy = float(mood["sun_energy"]) * (1.15 if render_style == "cel_comic" else 1.0)
    sun_d.color = hex_to_linear_rgba(mood["sun_color"])[:3]
    sun_d.angle = math.radians(2.5 if render_style == "cel_comic" else 6.0)
    sun = bpy.data.objects.new("VC_KeySun", sun_d)
    sun.rotation_euler = tuple(math.radians(a) for a in mood["sun_rot_deg"])
    col.objects.link(sun)

    # 2. Soft Front Fill Area Light (keeps faces & decals bright for 9:16 mobile!)
    fill_d = bpy.data.lights.new("VC_FillArea", type="AREA")
    fill_d.energy = float(mood["fill_energy"])
    fill_d.color = hex_to_linear_rgba(mood["fill_color"])[:3]
    fill_d.size = 4.5
    fill = bpy.data.objects.new("VC_FillArea", fill_d)
    fill.location = (-2.6, -3.5, 2.4)
    fill.rotation_euler = (math.radians(65), 0.0, math.radians(-35))
    col.objects.link(fill)

    # 3. Rim Light separating characters from walls
    rim_d = bpy.data.lights.new("VC_RimArea", type="AREA")
    rim_d.energy = float(mood["rim_energy"])
    rim_d.color = hex_to_linear_rgba(mood["rim_color"])[:3]
    rim_d.size = 3.2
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

    frame_m = make_material(f"{name}_bezel", "#111827", render_style, "brushed_metal", 0.35, 0.7)
    _add_box(col, f"{name}_bezel", (loc[0], loc[1] + 0.04, loc[2]), (w + 0.14, 0.08, h + 0.14), frame_m, (0, 0, rot_z), outline=(render_style == "cel_comic"))

    # Display Plane facing -Y cleanly with explicit UVs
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
    _setup_world_and_lights(sc, col, lighting_mood, render_style)

    cfg = ENV_CATALOG[env_name]
    cel_out = (render_style == "cel_comic")

    if env_name == "warehouse_giant":
        fl = make_material("wh_floor", "#6B7280", render_style, "concrete", 0.85)
        wall = make_material("wh_wall", "#334155", render_style, "concrete", 0.82)
        beam = make_material("wh_beam", "#1E293B", render_style, "brushed_metal", 0.4, 0.7)
        desk_m = make_material("wh_desk", "#92400E", render_style, "wood", 0.5)
        _add_box(col, "wh_floor", (0, 1.5, -0.05), (16, 16, 0.1), fl)
        _add_box(col, "wh_back_wall", (0, 4.2, 2.8), (16, 0.3, 6.0), wall)
        for bx in (-3.2, -1.6, 1.6, 3.2):
            _add_box(col, f"wh_col_{bx}", (bx, 3.7, 2.8), (0.28, 0.28, 5.8), beam, outline=cel_out)
        for bz in (3.8, 4.6):
            _add_box(col, f"wh_truss_{bz}", (0, 2.2, bz), (14.0, 0.24, 0.24), beam, outline=cel_out)
        # Operator desk at left
        _add_box(col, "wh_desk_top", (-1.05, 0.85, 0.75), (1.1, 0.58, 0.06), desk_m, (0, 0, -14), outline=cel_out)
        _add_box(col, "wh_desk_leg", (-1.05, 0.85, 0.37), (0.95, 0.48, 0.72), beam, (0, 0, -14))

    elif env_name == "bedroom_desk":
        fl = make_material("bd_floor", "#8B5E34", render_style, "wood", 0.55)
        wall = make_material("bd_wall", "#E2D5C1", render_style, "painted_plaster", 0.8)
        desk_m = make_material("bd_desk", "#374151", render_style, "wood", 0.45)
        rgb_m = make_material("bd_pc_rgb", "#D946EF", render_style, "neon_emission", emission_strength=2.8)
        glass_m = make_material("bd_glass", "#B8E6FF", render_style, "glass_pc")
        _add_box(col, "bd_floor", (0, 0.5, -0.05), (8, 8, 0.1), fl)
        _add_box(col, "bd_back_wall", (0, 2.4, 2.0), (8, 0.2, 4.2), wall)
        # Left wall + Window right side
        _add_box(col, "bd_left_wall", (-2.4, 0.5, 2.0), (0.2, 7, 4.2), wall)
        _add_box(col, "bd_win_frame", (1.35, 2.28, 1.75), (1.3, 0.12, 1.35), make_material("bd_wf", "#1F2937", render_style, "painted_plaster"), outline=cel_out)
        _add_box(col, "bd_win_glass", (1.35, 2.25, 1.75), (1.14, 0.04, 1.18), glass_m)
        # Desk + RGB PC tower + headphone stand
        _add_box(col, "bd_desk", (0.0, 1.18, 0.74), (1.85, 0.72, 0.06), desk_m, outline=cel_out)
        _add_box(col, "bd_pc_case", (-0.65, 1.18, 1.02), (0.28, 0.48, 0.50), make_material("bd_pc", "#111827", render_style, "brushed_metal"), outline=cel_out)
        _add_box(col, "bd_pc_strip", (-0.65, 0.93, 1.02), (0.04, 0.02, 0.42), rgb_m)

    elif env_name == "tech_lab_vault":
        fl = make_material("lv_floor", "#1E293B", render_style, "brushed_metal", 0.35, 0.7)
        wall = make_material("lv_wall", "#334155", render_style, "brushed_metal", 0.45, 0.65)
        gold = make_material("lv_gold", "#F59E0B", render_style, "brushed_metal", 0.3, 0.85)
        neon = make_material("lv_neon", "#38BDF8", render_style, "neon_emission", emission_strength=2.5)
        _add_box(col, "lv_floor", (0, 1.0, -0.05), (14, 14, 0.1), fl)
        _add_box(col, "lv_wall", (0, 3.6, 2.6), (14, 0.3, 5.6), wall)
        # Giant circular vault door centerpiece with wheel spoke
        _add_cyl(col, "lv_vault_ring", (0, 3.35, 1.7), 1.45, 0.24, wall, (90, 0, 0), 28, outline=cel_out)
        _add_cyl(col, "lv_vault_rim", (0, 3.22, 1.7), 1.18, 0.12, gold, (90, 0, 0), 24, outline=cel_out)
        _add_cyl(col, "lv_neon_arc", (0, 3.18, 1.7), 1.52, 0.05, neon, (90, 0, 0), 28)
        for ang in range(0, 360, 60):
            _add_box(col, f"lv_spoke_{ang}", (0, 3.12, 1.7), (0.95, 0.08, 0.08), gold, (0, ang, 0))

    elif env_name == "suburban_street":
        asph = make_material("st_road", "#334155", render_style, "asphalt", 0.9)
        curb = make_material("st_curb", "#94A3B8", render_style, "concrete", 0.85)
        grass = make_material("st_grass", "#4ADE80", render_style, "grass", 0.85)
        house_a = make_material("st_house_a", "#FDE68A", render_style, "painted_plaster")
        roof_o = make_material("st_roof_o", "#EA580C", render_style, "roof_tile")
        roof_g = make_material("st_roof_g", "#16A34A", render_style, "roof_tile")
        _add_box(col, "st_road", (0, -0.5, -0.06), (22, 3.4, 0.12), asph)
        _add_box(col, "st_sidewalk", (0, 1.5, 0.06), (22, 1.2, 0.14), curb, outline=cel_out)
        _add_box(col, "st_lawn", (0, 5.5, 0.02), (22, 7.5, 0.1), grass)
        for idx, (hx, hc, rc) in enumerate([(-2.8, house_a, roof_o), (2.4, house_a, roof_g)]):
            _add_box(col, f"st_house_{idx}", (hx, 5.2, 1.1), (3.1, 2.6, 2.2), hc, outline=cel_out)
            _add_box(col, f"st_roof_{idx}", (hx, 5.2, 2.55), (3.4, 2.9, 0.9), rc, (0, 0, 0), outline=cel_out)
        # Low-poly clouds
        cl_m = make_material("st_cloud", "#FFFFFF", render_style, "matte", 0.9, emission_strength=0.15)
        for cx, cz in ((-2.4, 4.8), (1.8, 5.2)):
            _add_box(col, f"st_cl_{cx}", (cx, 8.5, cz), (1.8, 0.6, 0.55), cl_m, outline=cel_out)

    elif env_name == "retail_store":
        fl = make_material("rs_floor", "#E5E7EB", render_style, "concrete", 0.45)
        wall = make_material("rs_wall", "#F8FAFC", render_style, "painted_plaster")
        cnt = make_material("rs_counter", "#1E293B", render_style, "wood", 0.4)
        glow = make_material("rs_glow", "#38BDF8", render_style, "neon_emission", emission_strength=2.2)
        _add_box(col, "rs_floor", (0, 1.0, -0.05), (10, 10, 0.1), fl)
        _add_box(col, "rs_wall", (0, 2.8, 2.2), (10, 0.25, 4.6), wall)
        _add_box(col, "rs_counter", (0.0, 0.85, 0.46), (2.4, 0.65, 0.92), cnt, outline=cel_out)
        for px in (-1.4, -0.7, 0.7, 1.4):
            _add_box(col, f"rs_phone_{px}", (px, 2.62, 1.55), (0.32, 0.05, 0.58), glow, outline=cel_out)

    elif env_name == "city_skyline":
        roof_m = make_material("cs_roof", "#475569", render_style, "concrete", 0.85)
        b1 = make_material("cs_b1", "#1E293B", render_style, "concrete", 0.7)
        b2 = make_material("cs_b2", "#334155", render_style, "concrete", 0.7)
        win_m = make_material("cs_win", "#38BDF8", render_style, "neon_emission", emission_strength=1.8)
        _add_box(col, "cs_rooftop", (0, 0.6, -0.15), (4.8, 4.2, 0.3), roof_m, outline=cel_out)
        for i, (bx, by, bh, bm) in enumerate([
            (-3.6, 5.2, 8.5, b1),
            (-1.2, 6.8, 11.2, b2),
            (1.6, 6.2, 9.6, b1),
            (3.8, 5.5, 7.8, b2),
            (0.2, 9.2, 13.0, b1),
        ]):
            _add_box(col, f"cs_tower_{i}", (bx, by, bh * 0.5 - 3.5), (1.7, 1.7, bh), bm, outline=cel_out)
            _add_box(col, f"cs_win_{i}", (bx, by - 0.86, bh * 0.5 - 2.6), (1.1, 0.04, bh * 0.65), win_m)

    elif env_name == "factory_exterior":
        asph = make_material("fe_yard", "#334155", render_style, "asphalt", 0.9)
        fac = make_material("fe_fac", "#64748B", render_style, "concrete", 0.85)
        tank = make_material("fe_tank", "#CBD5E1", render_style, "brushed_metal", 0.3, 0.8)
        _add_box(col, "fe_yard", (0, 1.5, -0.05), (18, 16, 0.1), asph)
        _add_box(col, "fe_building", (0, 4.8, 2.2), (9.5, 3.2, 4.4), fac, outline=cel_out)
        for tx in (-3.2, -2.0, 2.2, 3.4):
            _add_cyl(col, f"fe_tank_{tx}", (tx, 3.1, 1.65), 0.52, 3.3, tank, (0, 0, 0), 18, outline=cel_out)

    # Mount all screens requested by this shot onto calibrated slots
    default_slot = cfg["slots"].get("bg_screen", {"loc": [0.0, 2.6, 2.1], "rot_z_deg": 0.0, "scale": 2.0})
    for idx, sc_asset in enumerate(screens_assets):
        sl_name = sc_asset.get("slot") or "bg_screen"
        slot_tf = dict(cfg["slots"].get(sl_name, default_slot))
        if idx > 0 and sl_name == "bg_screen":
            slot_tf["loc"] = [slot_tf["loc"][0] + idx * 1.4, slot_tf["loc"][1], slot_tf["loc"][2]]
        _mount_screen(col, f"VC_Screen_{idx}", sc_asset, slot_tf, render_style)

    return cfg
