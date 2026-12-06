#!/usr/bin/env python3
"""
High-Impact 3D Props & Visual FX System (Geometry Nodes Instancing + Animated FX).
Pure-Python catalogs PROP_CATALOG / FX_CATALOG importable without bpy.
"""
import math
import random
from typing import Any, Dict, List, Optional, Tuple

try:
    import bpy  # type: ignore
    import bmesh  # type: ignore
    HAS_BPY = True
except ImportError:
    HAS_BPY = False

if HAS_BPY:
    from .blender_env import set_keyframe_interpolation
    from .materials import add_ink_outline, make_material


PROP_CATALOG = (
    "object_pile",
    "giant_padlock",
    "quantum_chandelier",
    "truck_stage",
    "freeze_console",
    "pallet_stacks",
)

FX_CATALOG = (
    "coin_river_rain",
    "electric_arcs",
    "shockwave_ring",
    "freeze_beam",
)


def _slot_loc(env_cfg: Dict[str, Any], spec: Dict[str, Any], default_slot: str = "hero_prop") -> Tuple[float, float, float]:
    sl = spec.get("slot") or default_slot
    base = list(env_cfg["slots"].get(sl, env_cfg["slots"].get("hero_prop", {"loc": [0.0, 1.2, 0.0]}))["loc"])
    off = spec.get("offset") or [0.0, 0.0, 0.0]
    return (base[0] + float(off[0]), base[1] + float(off[1]), base[2] + float(off[2]))


def _make_prototype_obj(col: Any, name: str, variant: str, render_style: str) -> Any:
    mesh = bpy.data.meshes.new(name + "_mesh")
    bm = bmesh.new()
    if variant in ("coins", "coin"):
        bmesh.ops.create_cone(bm, cap_ends=True, segments=14, radius1=0.07, radius2=0.07, depth=0.022)
        mat = make_material(f"{name}_mat", "#FACC15", render_style, "brushed_metal", 0.25, 0.85)
    elif variant in ("boxes", "box"):
        bmesh.ops.create_cube(bm, size=0.18)
        mat = make_material(f"{name}_mat", "#C28B53", render_style, "wood", 0.72)
    elif variant in ("cash", "bills"):
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co.x *= 0.16
            v.co.y *= 0.08
            v.co.z *= 0.04
        mat = make_material(f"{name}_mat", "#22C55E", render_style, "matte", 0.65)
    else:
        # Default: green PCB RAM stick with metallic notch look
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co.x *= 0.22
            v.co.y *= 0.055
            v.co.z *= 0.016
        mat = make_material(f"{name}_mat", "#16A34A", render_style, "matte", 0.45)

    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    # Hide prototype far below stage so only GN instances appear cleanly
    obj.location = (0.0, 0.0, -50.0)
    col.objects.link(obj)
    return obj


def _build_object_pile(
    col: Any,
    name: str,
    loc: Tuple[float, float, float],
    variant: str,
    count: int,
    scale: float,
    render_style: str,
) -> None:
    proto = _make_prototype_obj(col, f"{name}_proto", variant, render_style)
    rng = random.Random(42 + sum(ord(c) for c in name))
    n_pts = max(120, min(2500, int(count or 900)))
    pts = []
    mound_r = 1.15 * scale
    mound_h = 0.82 * scale
    for _ in range(n_pts):
        u = rng.random() ** 0.65
        ang = rng.uniform(0.0, math.tau)
        r = u * mound_r
        max_z = mound_h * max(0.02, 1.0 - (r / mound_r) ** 1.45)
        z = rng.uniform(0.03, max(0.05, max_z))
        pts.append((r * math.cos(ang), r * math.sin(ang), z))

    pc_mesh = bpy.data.meshes.new(name + "_pts")
    pc_mesh.from_pydata(pts, [], [])
    pile_obj = bpy.data.objects.new(name, pc_mesh)
    pile_obj.location = loc
    col.objects.link(pile_obj)

    gn = bpy.data.node_groups.new(name + "_GN", "GeometryNodeTree")
    gn.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    gn.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")

    n_in = gn.nodes.new("NodeGroupInput")
    n_out = gn.nodes.new("NodeGroupOutput")
    n_oi = gn.nodes.new("GeometryNodeObjectInfo")
    n_oi.inputs["Object"].default_value = proto
    n_inst = gn.nodes.new("GeometryNodeInstanceOnPoints")
    n_rnd_rot = gn.nodes.new("FunctionNodeRandomValue")
    n_rnd_rot.data_type = "FLOAT_VECTOR"
    n_rnd_rot.inputs["Min"].default_value = (-1.4, -1.4, -3.14)
    n_rnd_rot.inputs["Max"].default_value = (1.4, 1.4, 3.14)
    n_rnd_sc = gn.nodes.new("FunctionNodeRandomValue")
    n_rnd_sc.data_type = "FLOAT"
    n_rnd_sc.inputs["Min"].default_value = 0.82 * scale
    n_rnd_sc.inputs["Max"].default_value = 1.24 * scale

    gn.links.new(n_in.outputs["Geometry"], n_inst.inputs["Points"])
    gn.links.new(n_oi.outputs["Geometry"], n_inst.inputs["Instance"])
    gn.links.new(n_rnd_rot.outputs["Value"], n_inst.inputs["Rotation"])
    gn.links.new(n_rnd_sc.outputs["Value"], n_inst.inputs["Scale"])
    gn.links.new(n_inst.outputs["Instances"], n_out.inputs["Geometry"])

    mod = pile_obj.modifiers.new(name="PileInstances", type="NODES")
    mod.node_group = gn


def _add_mesh_box(col: Any, name: str, loc: Tuple[float, float, float], dims: Tuple[float, float, float], mat: Any, rot_deg=(0, 0, 0), parent=None, outline=True) -> Any:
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
    if parent is not None:
        obj.parent = parent
    if outline:
        add_ink_outline(obj, 0.014)
    return obj


def _build_giant_padlock(col: Any, name: str, loc: Tuple[float, float, float], scale: float, render_style: str, num_frames: int) -> None:
    gold = make_material(f"{name}_gold", "#F59E0B", render_style, "brushed_metal", 0.25, 0.88)
    steel = make_material(f"{name}_steel", "#CBD5E1", render_style, "brushed_metal", 0.28, 0.90)
    dark = make_material(f"{name}_dark", "#0F172A", render_style, "matte", 0.5)

    root = bpy.data.objects.new(name, None)
    root.location = loc
    root.scale = (scale, scale, scale)
    col.objects.link(root)

    _add_mesh_box(col, f"{name}_body", (0.0, 0.0, 0.42), (0.76, 0.34, 0.68), gold, parent=root)
    _add_mesh_box(col, f"{name}_keyhole", (0.0, -0.175, 0.42), (0.12, 0.04, 0.24), dark, parent=root, outline=False)

    shackle = bpy.data.objects.new(f"{name}_shackle", None)
    shackle.location = (0.0, 0.0, 0.76)
    col.objects.link(shackle)
    shackle.parent = root
    _add_mesh_box(col, f"{name}_sh_l", (-0.23, 0.0, 0.24), (0.11, 0.11, 0.48), steel, parent=shackle)
    _add_mesh_box(col, f"{name}_sh_r", (0.23, 0.0, 0.24), (0.11, 0.11, 0.48), steel, parent=shackle)
    _add_mesh_box(col, f"{name}_sh_top", (0.0, 0.0, 0.48), (0.57, 0.11, 0.11), steel, parent=shackle)

    # Animate padlock shackle snapping locked
    snap_f = max(4, min(num_frames, 18))
    shackle.location = (0.0, 0.0, 0.96)
    shackle.keyframe_insert("location", frame=1)
    shackle.location = (0.0, 0.0, 0.72)
    shackle.keyframe_insert("location", frame=snap_f)
    set_keyframe_interpolation(shackle, "BEZIER", "AUTO_CLAMPED")


def build_props_and_fx(
    env_cfg: Dict[str, Any],
    props: List[Dict[str, Any]],
    fx_list: List[Dict[str, Any]],
    render_style: str,
    num_frames: int,
    scene: Optional[Any] = None,
) -> None:
    if not HAS_BPY:
        raise RuntimeError("build_props_and_fx must run inside Blender")
    sc = scene or bpy.context.scene
    col = sc.collection

    for idx, p in enumerate(props or []):
        ptype = p["type"]
        loc = _slot_loc(env_cfg, p, "hero_prop")
        scale = float(p.get("scale", 1.0))
        if ptype == "object_pile":
            _build_object_pile(col, f"Prop_{idx}_pile", loc, str(p.get("variant", "ram")), int(p.get("count", 900)), scale, render_style)
        elif ptype == "giant_padlock":
            _build_giant_padlock(col, f"Prop_{idx}_padlock", loc, scale, render_style, num_frames)
        elif ptype == "quantum_chandelier":
            gold = make_material(f"Prop_{idx}_gold", "#F59E0B", render_style, "brushed_metal", 0.25, 0.88)
            glow = make_material(f"Prop_{idx}_glow", "#38BDF8", render_style, "neon_emission", emission_strength=2.5)
            root = bpy.data.objects.new(f"Prop_{idx}_chandelier", None)
            root.location = (loc[0], loc[1], 3.15)
            col.objects.link(root)
            for ring_i, r in enumerate((0.95, 0.65, 0.35)):
                _add_mesh_box(col, f"Prop_{idx}_ring_{ring_i}", (0, 0, -ring_i * 0.35), (r * 1.4, r * 1.4, 0.07), gold if ring_i % 2 == 0 else glow, (0, 0, ring_i * 22), parent=root)
        elif ptype == "truck_stage":
            bed = make_material(f"Prop_{idx}_bed", "#475569", render_style, "brushed_metal", 0.5, 0.6)
            cab = make_material(f"Prop_{idx}_cab", "#EF4444", render_style, "matte", 0.4)
            _add_mesh_box(col, f"Prop_{idx}_bed_b", (loc[0], loc[1], 0.42), (2.4, 1.3, 0.45), bed)
            _add_mesh_box(col, f"Prop_{idx}_cab_b", (loc[0] - 1.45, loc[1], 0.72), (0.85, 1.25, 1.05), cab)
        elif ptype == "freeze_console":
            con = make_material(f"Prop_{idx}_con", "#334155", render_style, "brushed_metal", 0.4, 0.7)
            btn = make_material(f"Prop_{idx}_btn", "#38BDF8", render_style, "neon_emission", emission_strength=2.4)
            _add_mesh_box(col, f"Prop_{idx}_base", (loc[0], loc[1], 0.55), (0.7, 0.5, 1.1), con)
            _add_mesh_box(col, f"Prop_{idx}_lever", (loc[0], loc[1] - 0.15, 1.16), (0.10, 0.10, 0.38), btn, (-28, 0, 0))
        elif ptype == "pallet_stacks":
            wood = make_material(f"Prop_{idx}_wood", "#A16207", render_style, "wood", 0.7)
            box = make_material(f"Prop_{idx}_box", "#D97706", render_style, "wood", 0.7)
            _add_mesh_box(col, f"Prop_{idx}_pal", (loc[0], loc[1], 0.08), (1.3, 1.1, 0.16), wood)
            for bx, bz in ((-0.32, 0.42), (0.32, 0.42), (0.0, 0.92)):
                _add_mesh_box(col, f"Prop_{idx}_bx_{bx}_{bz}", (loc[0] + bx, loc[1], bz), (0.55, 0.55, 0.50), box)

    for idx, fx in enumerate(fx_list or []):
        ftype = fx["type"]
        loc = _slot_loc(env_cfg, fx, "center_hero")
        inten = float(fx.get("intensity", 1.0))
        col_hex = str(fx.get("color") or ("#FACC15" if ftype == "coin_river_rain" else "#38BDF8"))

        if ftype == "coin_river_rain":
            coin_m = make_material(f"FX_{idx}_coin", col_hex, render_style, "brushed_metal", 0.22, 0.9)
            rng = random.Random(101 + idx)
            for ci in range(42):
                mesh = bpy.data.meshes.new(f"FX_{idx}_c_{ci}")
                bm = bmesh.new()
                bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.075, radius2=0.075, depth=0.02)
                bm.to_mesh(mesh)
                bm.free()
                cobj = bpy.data.objects.new(f"FX_{idx}_c_{ci}", mesh)
                cobj.data.materials.append(coin_m)
                add_ink_outline(cobj, 0.008)
                rx = loc[0] + rng.uniform(-1.35, 1.35)
                ry = loc[1] + rng.uniform(-0.85, 0.85)
                z_start = rng.uniform(1.8, 4.6)
                z_end = max(0.05, z_start - rng.uniform(2.1, 3.6))
                cobj.location = (rx, ry, z_start)
                cobj.rotation_euler = (rng.uniform(0, 3), rng.uniform(0, 3), 0)
                col.objects.link(cobj)
                cobj.keyframe_insert("location", frame=1)
                cobj.keyframe_insert("rotation_euler", frame=1)
                cobj.location = (rx, ry, z_end)
                cobj.rotation_euler = (rng.uniform(4, 9), rng.uniform(4, 9), 2.5)
                cobj.keyframe_insert("location", frame=num_frames)
                cobj.keyframe_insert("rotation_euler", frame=num_frames)
                set_keyframe_interpolation(cobj, "BEZIER", "AUTO_CLAMPED")

        elif ftype == "electric_arcs":
            arc_m = make_material(f"FX_{idx}_arc", col_hex, render_style, "neon_emission", emission_strength=3.2 * inten)
            for ai in range(6):
                ang = ai * (math.tau / 6.0)
                bx = loc[0] + 0.55 * math.cos(ang)
                by = loc[1] + 0.45 * math.sin(ang)
                arc = _add_mesh_box(col, f"FX_{idx}_a_{ai}", (bx, by, 1.15), (0.04, 0.04, 0.85), arc_m, (15, 22, math.degrees(ang)), outline=False)
                arc.keyframe_insert("rotation_euler", frame=1)
                arc.rotation_euler = (math.radians(-18), math.radians(24), ang + 1.8)
                arc.keyframe_insert("rotation_euler", frame=num_frames)
                set_keyframe_interpolation(arc, "BEZIER", "AUTO_CLAMPED")

        elif ftype == "shockwave_ring":
            ring_m = make_material(f"FX_{idx}_sw", col_hex or "#FFFFFF", render_style, "neon_emission", emission_strength=2.6 * inten)
            mesh = bpy.data.meshes.new(f"FX_{idx}_sw_m")
            bm = bmesh.new()
            bmesh.ops.create_cone(bm, cap_ends=False, segments=24, radius1=0.6, radius2=0.72, depth=0.08)
            bm.to_mesh(mesh)
            bm.free()
            sw = bpy.data.objects.new(f"FX_{idx}_sw", mesh)
            sw.data.materials.append(ring_m)
            sw.location = (loc[0], loc[1], 0.95)
            sw.scale = (0.25, 0.25, 0.25)
            col.objects.link(sw)
            sw.keyframe_insert("scale", frame=1)
            sw.scale = (2.4 * inten, 2.4 * inten, 1.0)
            sw.keyframe_insert("scale", frame=min(num_frames, 24))
            set_keyframe_interpolation(sw, "BEZIER", "AUTO_CLAMPED")

        elif ftype == "freeze_beam":
            ice_m = make_material(f"FX_{idx}_ice", "#7DD3FC", render_style, "neon_emission", emission_strength=2.2 * inten)
            mesh = bpy.data.meshes.new(f"FX_{idx}_ice_m")
            bm = bmesh.new()
            bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.06, radius2=0.58, depth=2.4)
            bm.to_mesh(mesh)
            bm.free()
            beam = bpy.data.objects.new(f"FX_{idx}_beam", mesh)
            beam.data.materials.append(ice_m)
            beam.location = (loc[0], loc[1] - 0.6, 1.1)
            beam.rotation_euler = (math.radians(-78), 0.0, 0.0)
            col.objects.link(beam)
