#!/usr/bin/env python3
"""
High-Impact 3D Props & Visual FX System (v5.1 Real Studio Rescue).
- Multi-material recognizable RAM Stick (`pcb + 8 DRAM chips + gold pins + heatspreader`)
- Gleaming rimmed Gold Coins (`gold_coin` metallic+glow)
- Optional `.glb`/`.gltf` curated asset importer from `03_CURATED_ASSETS/models_3d/`
- Fixed FX: external cryo-nozzle `freeze_beam`, jagged lightning `electric_arcs`, ground `shockwave_ring`
Pure-Python PROP_CATALOG / FX_CATALOG importable without bpy.
"""
import math
import random
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:
    import bpy  # type: ignore
    import bmesh  # type: ignore
    HAS_BPY = True
except ImportError:
    HAS_BPY = False

if HAS_BPY:
    from .blender_env import REPO_ROOT, set_keyframe_interpolation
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
    "money_burn_down",
    "electric_arcs",
    "shockwave_ring",
    "freeze_beam",
)


def try_import_glb(
    asset_name: str,
    col: Any,
    loc: Tuple[float, float, float] = (0.0, 0.0, 0.0),
    scale: float = 1.0,
    target_height: Optional[float] = None,
) -> Optional[Any]:
    """Optionally import curated .glb/.gltf model from 03_CURATED_ASSETS/models_3d/ with automatic height normalization."""
    if not HAS_BPY:
        return None
    models_dir = REPO_ROOT / "03_CURATED_ASSETS" / "models_3d"
    if not models_dir.exists():
        return None
    for ext in (".glb", ".gltf"):
        cand = models_dir / f"{asset_name}{ext}"
        if cand.exists():
            bpy.ops.import_scene.gltf(filepath=str(cand))
            imported = list(bpy.context.selected_objects)
            if imported:
                root = bpy.data.objects.new(f"GLB_{asset_name}", None)
                root.location = loc
                norm_s = scale
                if target_height is not None and target_height > 0.05:
                    z_vals = []
                    for ob in imported:
                        if ob.type == "MESH" and getattr(ob, "bound_box", None):
                            for corner in ob.bound_box:
                                z_vals.append((ob.matrix_world @ corner)[2] if hasattr(ob, "matrix_world") else corner[2])
                    if z_vals:
                        cur_h = max(0.05, max(z_vals) - min(z_vals))
                        norm_s = scale * (target_height / cur_h)
                root.scale = (norm_s, norm_s, norm_s)
                col.objects.link(root)
                for ob in imported:
                    if ob.parent is None:
                        ob.parent = root
                return root
    return None


def _slot_loc(env_cfg: Dict[str, Any], spec: Dict[str, Any], default_slot: str = "hero_prop") -> Tuple[float, float, float]:
    sl = spec.get("slot") or default_slot
    base = list(env_cfg["slots"].get(sl, env_cfg["slots"].get("hero_prop", {"loc": [0.0, 1.2, 0.0]}))["loc"])
    off = spec.get("offset") or [0.0, 0.0, 0.0]
    return (base[0] + float(off[0]), base[1] + float(off[1]), base[2] + float(off[2]))


def _bm_add_box(bm: Any, center: Tuple[float, float, float], dims: Tuple[float, float, float], mat_idx: int) -> None:
    res = bmesh.ops.create_cube(bm, size=1.0)
    verts = res["verts"]
    hx, hy, hz = dims
    cx, cy, cz = center
    for v in verts:
        v.co.x = v.co.x * hx + cx
        v.co.y = v.co.y * hy + cy
        v.co.z = v.co.z * hz + cz
    vset = set(verts)
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_idx


def _make_ram_stick_proto(col: Any, name: str, render_style: str) -> Any:
    """Build authentic hardware RAM DIMM stick (dark PCB #14261C + matte black ICs + gold pins #EAB308 + slate/crimson heatspreader)."""
    m_pcb = make_material(f"{name}_pcb", "#14261C", render_style, "matte", 0.45)
    m_chip = make_material(f"{name}_chip", "#111318", render_style, "matte", 0.25)
    m_gold = make_material(f"{name}_gold", "#EAB308", render_style, "gold_coin", 0.22, 0.80)
    m_heat = make_material(f"{name}_heat", "#1E293B", render_style, "brushed_metal", 0.26, 0.88)
    m_acc = make_material(f"{name}_acc", "#991B1B", render_style, "brushed_metal", 0.30, 0.65)

    bm = bmesh.new()
    # 0: PCB board (0.28 x 0.008 x 0.072)
    _bm_add_box(bm, (0.0, 0.0, 0.0), (0.28, 0.008, 0.070), 0)
    # 1: Gold edge connector pins along bottom Z = -0.036
    _bm_add_box(bm, (-0.068, 0.0, -0.036), (0.115, 0.010, 0.012), 2)
    _bm_add_box(bm, (0.068, 0.0, -0.036), (0.115, 0.010, 0.012), 2)
    # 2: Top aluminum heatspreader + red gaming stripe
    _bm_add_box(bm, (0.0, 0.0, 0.025), (0.284, 0.015, 0.026), 3)
    _bm_add_box(bm, (0.0, 0.0, 0.039), (0.278, 0.016, 0.007), 4)
    # 3: 8 glossy black DRAM IC chips (4 front + 4 back)
    for cx in (-0.095, -0.032, 0.032, 0.095):
        _bm_add_box(bm, (cx, -0.006, -0.004), (0.042, 0.006, 0.028), 1)
        _bm_add_box(bm, (cx, 0.006, -0.004), (0.042, 0.006, 0.028), 1)

    mesh = bpy.data.meshes.new(name + "_mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    for m in (m_pcb, m_chip, m_gold, m_heat, m_acc):
        obj.data.materials.append(m)
    obj.location = (0.0, 0.0, -50.0)
    col.objects.link(obj)
    return obj


def _make_prototype_obj(col: Any, name: str, variant: str, render_style: str) -> Any:
    if variant not in ("coins", "coin", "boxes", "box", "cash", "bills"):
        return _make_ram_stick_proto(col, name, render_style)

    mesh = bpy.data.meshes.new(name + "_mesh")
    bm = bmesh.new()
    if variant in ("coins", "coin"):
        bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.075, radius2=0.075, depth=0.022)
        mat = make_material(f"{name}_mat", "#FFD43B", render_style, "gold_coin", 0.22, 0.65)
    elif variant in ("boxes", "box"):
        bmesh.ops.create_cube(bm, size=0.18)
        mat = make_material(f"{name}_mat", "#D97706", render_style, "wood", 0.72)
    else:
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co.x *= 0.16
            v.co.y *= 0.08
            v.co.z *= 0.04
        mat = make_material(f"{name}_mat", "#22C55E", render_style, "matte", 0.65)

    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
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
    # Cap RAM stick count cleanly so individual PCB/chips/gold pins read distinctly without turning into green mush
    default_cap = 520 if variant in ("ram", "ram_stick", "") else 900
    n_pts = max(120, min(default_cap if "ram" in variant or not variant else 1800, int(count or default_cap)))
    pts = []
    mound_r = 1.10 * scale
    mound_h = 0.78 * scale
    for _ in range(n_pts):
        u = rng.random() ** 0.65
        ang = rng.uniform(0.0, math.tau)
        r = u * mound_r
        max_z = mound_h * max(0.02, 1.0 - (r / mound_r) ** 1.45)
        z = rng.uniform(0.035, max(0.055, max_z))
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
    n_rnd_rot.inputs["Min"].default_value = (-1.1, -0.7, -3.14)
    n_rnd_rot.inputs["Max"].default_value = (1.1, 0.7, 3.14)
    n_rnd_sc = gn.nodes.new("FunctionNodeRandomValue")
    n_rnd_sc.data_type = "FLOAT"
    n_rnd_sc.inputs["Min"].default_value = 0.92 * scale
    n_rnd_sc.inputs["Max"].default_value = 1.26 * scale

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
        add_ink_outline(obj, 0.008)
    return obj


def _build_giant_padlock(col: Any, name: str, loc: Tuple[float, float, float], scale: float, render_style: str, num_frames: int) -> None:
    gold = make_material(f"{name}_gold", "#FFD43B", render_style, "gold_coin", 0.22, 0.75)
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

    snap_f = max(4, min(num_frames, 18))
    shackle.location = (0.0, 0.0, 0.96)
    shackle.keyframe_insert("location", frame=1)
    shackle.location = (0.0, 0.0, 0.72)
    shackle.keyframe_insert("location", frame=snap_f)
    set_keyframe_interpolation(shackle, "BEZIER", "AUTO_CLAMPED")


def _make_lightning_bolt(col: Any, name: str, base_loc: Tuple[float, float, float], angle: float, mat: Any) -> Any:
    """Thin jagged emissive lightning polyline with bevel curve (never chunky vertical bars)."""
    crv = bpy.data.curves.new(name + "_crv", type="CURVE")
    crv.dimensions = "3D"
    crv.bevel_depth = 0.016
    crv.bevel_resolution = 2
    sp = crv.splines.new("POLY")
    pts = [
        (0.0, 0.0, 0.0),
        (0.14, 0.05, 0.22),
        (-0.10, -0.06, 0.45),
        (0.16, 0.04, 0.70),
        (-0.08, -0.04, 0.95),
    ]
    sp.points.add(len(pts) - 1)
    for i, (x, y, z) in enumerate(pts):
        sp.points[i].co = (x, y, z, 1.0)
    obj = bpy.data.objects.new(name, crv)
    obj.location = (base_loc[0] + 0.58 * math.cos(angle), base_loc[1] + 0.48 * math.sin(angle), 0.35)
    obj.rotation_euler = (0.0, 0.0, angle)
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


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

        # Check optional curated GLB model override first
        glb = try_import_glb(ptype, col, loc=loc, scale=scale)
        if glb is not None:
            continue

        if ptype == "object_pile":
            _build_object_pile(col, f"Prop_{idx}_pile", loc, str(p.get("variant", "ram")), int(p.get("count", 520)), scale, render_style)
        elif ptype == "giant_padlock":
            _build_giant_padlock(col, f"Prop_{idx}_padlock", loc, scale, render_style, num_frames)
        elif ptype == "quantum_chandelier":
            gold = make_material(f"Prop_{idx}_gold", "#FFD43B", render_style, "gold_coin", 0.22, 0.85)
            glow = make_material(f"Prop_{idx}_glow", "#38BDF8", render_style, "neon_emission", emission_strength=2.4)
            root = bpy.data.objects.new(f"Prop_{idx}_chandelier", None)
            root.location = (loc[0], loc[1], 3.35)
            col.objects.link(root)
            for ring_i, r in enumerate((0.90, 0.60, 0.32)):
                _add_mesh_box(col, f"Prop_{idx}_ring_{ring_i}", (0, 0, -ring_i * 0.32), (r * 1.35, r * 1.35, 0.06), gold if ring_i % 2 == 0 else glow, (0, 0, ring_i * 22), parent=root)
        elif ptype == "truck_stage":
            bed = make_material(f"Prop_{idx}_bed", "#475569", render_style, "brushed_metal", 0.5, 0.6)
            cab = make_material(f"Prop_{idx}_cab", "#EF4444", render_style, "matte", 0.4)
            _add_mesh_box(col, f"Prop_{idx}_bed_b", (loc[0], loc[1], 0.42), (2.4, 1.3, 0.45), bed)
            _add_mesh_box(col, f"Prop_{idx}_cab_b", (loc[0] - 1.45, loc[1], 0.72), (0.85, 1.25, 1.05), cab)
        elif ptype == "freeze_console":
            con = make_material(f"Prop_{idx}_con", "#1E293B", render_style, "brushed_metal", 0.35, 0.75)
            btn = make_material(f"Prop_{idx}_btn", "#38BDF8", render_style, "neon_emission", emission_strength=2.6)
            _add_mesh_box(col, f"Prop_{idx}_base", (loc[0], loc[1], 0.55), (0.68, 0.48, 1.1), con)
            _add_mesh_box(col, f"Prop_{idx}_screen", (loc[0], loc[1] - 0.25, 0.90), (0.46, 0.04, 0.28), btn, outline=False)
            _add_mesh_box(col, f"Prop_{idx}_lever", (loc[0], loc[1] - 0.14, 1.16), (0.08, 0.08, 0.36), btn, (-28, 0, 0))
        elif ptype == "pallet_stacks":
            wood = make_material(f"Prop_{idx}_wood", "#A16207", render_style, "wood", 0.7)
            box = make_material(f"Prop_{idx}_box", "#D97706", render_style, "wood", 0.7)
            _add_mesh_box(col, f"Prop_{idx}_pal", (loc[0], loc[1], 0.08), (1.3, 1.1, 0.16), wood)
            for bx, bz in ((-0.32, 0.42), (0.32, 0.42), (0.0, 0.92)):
                _add_mesh_box(col, f"Prop_{idx}_bx_{bx}_{bz}", (loc[0] + bx, loc[1], bz), (0.55, 0.55, 0.50), box)

    for idx, fx in enumerate(fx_list or []):
        ftype = fx["type"]
        default_fx_slot = "hero_prop" if ftype in ("electric_arcs", "freeze_beam") else "center_hero"
        loc = _slot_loc(env_cfg, fx, default_fx_slot)
        inten = float(fx.get("intensity", 1.0))
        col_hex = str(fx.get("color") or ("#FFD43B" if ftype == "coin_river_rain" else "#38BDF8"))

        if ftype == "coin_river_rain":
            coin_m = make_material(f"FX_{idx}_coin", col_hex or "#FFD43B", render_style, "gold_coin", 0.20, 0.65)
            rim_m = make_material(f"FX_{idx}_coin_rim", "#F59E0B", render_style, "gold_coin", 0.24, 0.75)
            rng = random.Random(101 + idx)
            for ci in range(38):
                mesh = bpy.data.meshes.new(f"FX_{idx}_c_{ci}")
                bm = bmesh.new()
                bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.085, radius2=0.085, depth=0.022)
                bm.to_mesh(mesh)
                bm.free()
                cobj = bpy.data.objects.new(f"FX_{idx}_c_{ci}", mesh)
                cobj.data.materials.append(coin_m if ci % 3 != 0 else rim_m)
                add_ink_outline(cobj, 0.005)
                rx = loc[0] + rng.uniform(-1.30, 1.30)
                ry = loc[1] + rng.uniform(-0.80, 0.80)
                z_start = rng.uniform(1.8, 4.6)
                z_end = max(0.05, z_start - rng.uniform(2.0, 3.4))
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

        elif ftype == "money_burn_down":
            # Thin 3D crimson downward chevron arrows + subtle red/amber micro-sparks flanking actor (zero pink Post-it boxes!)
            down_m = make_material(f"{idx}_burn_red", col_hex if col_hex != "#38BDF8" else "#EF4444", render_style, "neon_emission", emission_strength=2.4 * inten)
            ember_m = make_material(f"{idx}_ember", "#F97316", render_style, "neon_emission", emission_strength=2.8 * inten)
            pt_mb = bpy.data.lights.new(f"FX_{idx}_mb_light", type="POINT")
            pt_mb.energy = 70.0 * inten
            pt_mb.color = (1.0, 0.22, 0.16)
            if hasattr(pt_mb, "use_shadow"):
                pt_mb.use_shadow = False
            pt_mb_ob = bpy.data.objects.new(f"FX_{idx}_mb_light", pt_mb)
            pt_mb_ob.location = (loc[0], loc[1] + 0.55, 1.45)
            col.objects.link(pt_mb_ob)

            rng = random.Random(404 + idx)
            for bi in range(12):
                side_x = rng.choice((-1.0, 1.0)) * rng.uniform(0.75, 1.45)
                ry = loc[1] + rng.uniform(0.45, 1.15)
                z0 = rng.uniform(2.1, 3.2)
                z1 = max(0.25, z0 - rng.uniform(1.1, 2.0))
                # Downward chevron arrow (two angled legs meeting at bottom tip)
                ar_piv = bpy.data.objects.new(f"FX_{idx}_arr_{bi}", None)
                ar_piv.location = (loc[0] + side_x, ry, z0)
                col.objects.link(ar_piv)
                mat_use = down_m if bi % 3 != 0 else ember_m
                _add_mesh_box(col, f"FX_{idx}_arl_{bi}", (-0.055, 0.0, 0.045), (0.022, 0.022, 0.15), mat_use, (0, 38, 0), parent=ar_piv, outline=False)
                _add_mesh_box(col, f"FX_{idx}_arr_{bi}", (0.055, 0.0, 0.045), (0.022, 0.022, 0.15), mat_use, (0, -38, 0), parent=ar_piv, outline=False)
                _add_mesh_box(col, f"FX_{idx}_ars_{bi}", (0.0, 0.0, 0.14), (0.022, 0.022, 0.18), mat_use, (0, 0, 0), parent=ar_piv, outline=False)
                ar_piv.keyframe_insert("location", frame=1)
                ar_piv.location = (loc[0] + side_x, ry, z1)
                ar_piv.keyframe_insert("location", frame=num_frames)
                set_keyframe_interpolation(ar_piv, "BEZIER", "AUTO_CLAMPED")

            for si in range(14):
                side_x = rng.choice((-1.0, 1.0)) * rng.uniform(0.65, 1.55)
                ry = loc[1] + rng.uniform(0.35, 1.15)
                z0 = rng.uniform(1.7, 3.1)
                z1 = max(0.18, z0 - rng.uniform(1.0, 1.8))
                sp = _add_mesh_box(
                    col,
                    f"FX_{idx}_mb_sp_{si}",
                    (loc[0] + side_x, ry, z0),
                    (0.022, 0.022, 0.022),
                    ember_m,
                    (rng.uniform(0, 60), rng.uniform(0, 60), 0),
                    outline=False,
                )
                sp.keyframe_insert("location", frame=1)
                sp.location = (loc[0] + side_x, ry, z1)
                sp.keyframe_insert("location", frame=num_frames)
                set_keyframe_interpolation(sp, "BEZIER", "AUTO_CLAMPED")

        elif ftype == "electric_arcs":
            # Subtle micro-sparks + soft point light anchored strictly on prop/hardware (never in front of actor faces!)
            spark_m = make_material(f"FX_{idx}_spark", col_hex or "#38BDF8", render_style, "neon_emission", emission_strength=4.2 * inten)
            pt_l = bpy.data.lights.new(f"FX_{idx}_el_light", type="POINT")
            pt_l.energy = 85.0 * inten
            pt_l.shadow_soft_size = 0.25
            if hasattr(pt_l, "use_shadow"):
                pt_l.use_shadow = False
            pt_ob = bpy.data.objects.new(f"FX_{idx}_el_light", pt_l)
            pt_ob.location = (loc[0], loc[1] - 0.15, loc[2] + 0.65)
            col.objects.link(pt_ob)

            rng = random.Random(303 + idx)
            for si in range(18):
                sp = _add_mesh_box(
                    col,
                    f"FX_{idx}_sp_{si}",
                    (loc[0] + rng.uniform(-0.55, 0.55), loc[1] + rng.uniform(-0.35, 0.35), loc[2] + rng.uniform(0.18, 1.05)),
                    (rng.uniform(0.016, 0.030), rng.uniform(0.016, 0.030), rng.uniform(0.025, 0.065)),
                    spark_m,
                    (rng.uniform(0, 180), rng.uniform(0, 180), rng.uniform(0, 180)),
                    outline=False,
                )
                sp.keyframe_insert("location", frame=1)
                sp.location = (sp.location[0] + rng.uniform(-0.18, 0.18), sp.location[1], sp.location[2] + rng.uniform(0.15, 0.45))
                sp.keyframe_insert("location", frame=num_frames)
                set_keyframe_interpolation(sp, "BEZIER", "AUTO_CLAMPED")

        elif ftype == "shockwave_ring":
            # Clean low radial ground light disc (Z = 0.025) + subtle rising spark motes (no pink hula-hoop!)
            ring_m = make_material(f"FX_{idx}_sw", col_hex or "#38BDF8", render_style, "neon_emission", emission_strength=2.2 * inten)
            mesh = bpy.data.meshes.new(f"FX_{idx}_sw_m")
            bm = bmesh.new()
            bmesh.ops.create_cone(bm, cap_ends=False, segments=48, radius1=0.82, radius2=0.85, depth=0.014)
            bm.to_mesh(mesh)
            bm.free()
            sw = bpy.data.objects.new(f"FX_{idx}_sw", mesh)
            sw.data.materials.append(ring_m)
            sw.location = (loc[0], loc[1], 0.025)
            sw.scale = (0.30, 0.30, 1.0)
            col.objects.link(sw)
            sw.keyframe_insert("scale", frame=1)
            sw.scale = (2.1 * inten, 2.1 * inten, 1.0)
            sw.keyframe_insert("scale", frame=min(num_frames, 20))
            set_keyframe_interpolation(sw, "BEZIER", "AUTO_CLAMPED")

            pt_sw = bpy.data.lights.new(f"FX_{idx}_sw_light", type="POINT")
            pt_sw.energy = 75.0 * inten
            if hasattr(pt_sw, "use_shadow"):
                pt_sw.use_shadow = False
            pt_sw_ob = bpy.data.objects.new(f"FX_{idx}_sw_light", pt_sw)
            pt_sw_ob.location = (loc[0], loc[1], 0.35)
            col.objects.link(pt_sw_ob)

        elif ftype == "freeze_beam":
            # Environmental Frost Aura on hero_prop (zero white floor cones! Rising frost motes + cold cyan glow + thin ice ground ring)
            mote_m = make_material(f"FX_{idx}_frost_mote", col_hex or "#7DD3FC", render_style, "neon_emission", emission_strength=2.8 * inten)
            pt_fr = bpy.data.lights.new(f"FX_{idx}_fr_light", type="POINT")
            pt_fr.energy = 95.0 * inten
            pt_fr.color = (0.45, 0.85, 1.0)
            if hasattr(pt_fr, "use_shadow"):
                pt_fr.use_shadow = False
            pt_fr_ob = bpy.data.objects.new(f"FX_{idx}_fr_light", pt_fr)
            pt_fr_ob.location = (loc[0], loc[1] - 0.20, loc[2] + 0.70)
            col.objects.link(pt_fr_ob)

            ring_mesh = bpy.data.meshes.new(f"FX_{idx}_fr_ring_m")
            bm = bmesh.new()
            bmesh.ops.create_cone(bm, cap_ends=False, segments=36, radius1=0.72, radius2=0.74, depth=0.012)
            bm.to_mesh(ring_mesh)
            bm.free()
            fr_ring = bpy.data.objects.new(f"FX_{idx}_fr_ring", ring_mesh)
            fr_ring.data.materials.append(mote_m)
            fr_ring.location = (loc[0], loc[1], 0.02)
            col.objects.link(fr_ring)

            rng = random.Random(202 + idx)
            for si in range(18):
                mt = _add_mesh_box(
                    col,
                    f"FX_{idx}_mote_{si}",
                    (loc[0] + rng.uniform(-0.60, 0.60), loc[1] + rng.uniform(-0.45, 0.45), loc[2] + rng.uniform(0.15, 1.25)),
                    (0.022, 0.022, 0.022),
                    mote_m,
                    (rng.uniform(0, 60), rng.uniform(0, 60), rng.uniform(0, 60)),
                    outline=False,
                )
                mt.keyframe_insert("location", frame=1)
                mt.location = (mt.location[0], mt.location[1], mt.location[2] + rng.uniform(0.30, 0.65))
                mt.keyframe_insert("location", frame=num_frames)
                set_keyframe_interpolation(mt, "BEZIER", "AUTO_CLAMPED")
