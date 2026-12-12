#!/usr/bin/env python3
"""
VideoCraft-Vault v7.0 — 12 Reusable Physical 3D Cartoon Gags (`cartoon_gags.py`).
Replaces floating PowerPoint dashboards with tangible, outlined 3D cartoon comedy props:
1. overhead_energy_bar    7. start_button_pedestal
2. street_sign_minimal    8. todo_board
3. cartoon_fire_smoke     9. brand_board_4
4. comic_punch_burst     10. scoreboard_ranking
5. pinocchio_nose        11. coin_pile_hide
6. carry_prop            12. iron_gate_open
"""
import math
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
    HAS_BPY = True
except ImportError:
    HAS_BPY = False

if HAS_BPY:
    from .blender_env import ensure_node_tree, set_keyframe_interpolation
    from .materials import add_ink_outline, hex_to_linear_rgba, make_image_sequence_material, make_material


GAG_CATALOG = (
    "overhead_energy_bar",
    "street_sign_minimal",
    "cartoon_fire_smoke",
    "comic_punch_burst",
    "pinocchio_nose",
    "carry_prop",
    "start_button_pedestal",
    "todo_board",
    "brand_board_4",
    "scoreboard_ranking",
    "coin_pile_hide",
    "iron_gate_open",
)

CARRY_ITEMS = (
    "money_bag",
    "stolen_tv",
    "hammer",
    "torch",
    "watering_can",
    "red_rules_book",
    "megaphone",
)


def _load_font(size: int, bold: bool = True) -> Any:
    cands = (
        [r"C:\Windows\Fonts\impact.ttf", r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\segoeuib.ttf"]
        if bold
        else [r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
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
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    if len(s) != 6:
        return default
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


# ---------------------- Host-Python Pillow Gag Asset Generators ---------------------- #

def _render_street_sign_png(gag: Dict[str, Any], out_path: Path) -> str:
    w, h = 1024, 600
    broken = bool(gag.get("broken_tilt", False))
    bg_hex = gag.get("bg_color") or ("#FEF08A" if broken else "#FFFFFF")
    bg = _hex_rgb(bg_hex, (254, 240, 138))
    ink = (15, 23, 42)
    red = (220, 38, 38)

    img = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([12, 12, w - 12, h - 12], radius=38, fill=bg, outline=ink, width=18)
    d.rounded_rectangle([32, 32, w - 32, h - 32], radius=24, outline=red if broken else ink, width=8)

    title = str(gag.get("title") or "DAY 1").strip().upper()
    sub = str(gag.get("subtitle") or "").strip().upper()

    words = title.split()
    if len(words) == 2 and len(title) > 8:
        line1, line2 = words[0], words[1]
        f1 = _load_font(155 if len(line1) <= 5 else 115)
        f2 = _load_font(135 if len(line2) <= 7 else 102)
        b1 = d.textbbox((0, 0), line1, font=f1)
        b2 = d.textbbox((0, 0), line2, font=f2)
        d.text(((w - (b1[2] - b1[0])) // 2, 74), line1, font=f1, fill=red if line1.isdigit() else ink)
        d.text(((w - (b2[2] - b2[0])) // 2, 265), line2, font=f2, fill=ink)
    else:
        f_sz = 158 if len(title) <= 6 else (118 if len(title) <= 10 else 86)
        f1 = _load_font(f_sz)
        b1 = d.textbbox((0, 0), title, font=f1)
        ty = (h - (b1[3] - b1[1])) // 2 - (46 if sub else 16)
        d.text(((w - (b1[2] - b1[0])) // 2, ty), title, font=f1, fill=red if broken else ink)
        if sub:
            f_sub = _load_font(62)
            bs = d.textbbox((0, 0), sub, font=f_sub)
            d.text(((w - (bs[2] - bs[0])) // 2, ty + (b1[3] - b1[1]) + 34), sub, font=f_sub, fill=ink)

    if broken:
        # Bold cartoon fracture cracks on top-right & bottom-left
        d.line([(w - 190, 18), (w - 235, 118), (w - 175, 175), (w - 220, 265)], fill=ink, width=14)
        d.line([(160, h - 18), (205, h - 105), (155, h - 160)], fill=ink, width=12)

    img.save(out_path, format="PNG", optimize=False)
    return str(out_path.resolve())


def _render_start_button_png(gag: Dict[str, Any], out_path: Path) -> str:
    w, h = 512, 512
    label = str(gag.get("label") or "START").strip().upper()[:8]
    img = Image.new("RGB", (w, h), (220, 38, 38))
    d = ImageDraw.Draw(img)
    d.ellipse([18, 18, w - 18, h - 18], fill=(239, 68, 68), outline=(15, 23, 42), width=18)
    d.arc([48, 48, w - 48, h - 48], start=200, end=330, fill=(254, 202, 202), width=18)
    f = _load_font(104 if len(label) <= 5 else 78)
    bb = d.textbbox((0, 0), label, font=f)
    d.text(((w - (bb[2] - bb[0])) // 2, (h - (bb[3] - bb[1])) // 2 - 14), label, font=f, fill=(255, 255, 255))
    img.save(out_path, format="PNG", optimize=False)
    return str(out_path.resolve())


def _render_todo_board_png(gag: Dict[str, Any], out_path: Path) -> str:
    w, h = 768, 1024
    title = str(gag.get("title") or "TO DO:").strip().upper()
    items = list(gag.get("items") or ["WORK", "PITCH", "EAT"])[:4]
    ink = (15, 23, 42)
    img = Image.new("RGB", (w, h), (255, 255, 255))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([14, 14, w - 14, h - 14], radius=30, fill=(255, 255, 255), outline=ink, width=16)
    f_t = _load_font(108)
    bt = d.textbbox((0, 0), title, font=f_t)
    d.text(((w - (bt[2] - bt[0])) // 2, 65), title, font=f_t, fill=(220, 38, 38))
    d.line([70, 205, w - 70, 205], fill=ink, width=10)

    f_it = _load_font(84)
    for idx, it in enumerate(items):
        y = 285 + idx * 175
        d.rounded_rectangle([76, y, 166, y + 90], radius=14, fill=(248, 250, 252), outline=ink, width=10)
        if idx == 0 and gag.get("check_first", False):
            d.line([(92, y + 48), (118, y + 72), (154, y + 20)], fill=(22, 163, 74), width=14)
        d.text((205, y - 4), str(it).upper()[:12], font=f_it, fill=ink)

    img.save(out_path, format="PNG", optimize=False)
    return str(out_path.resolve())


def _render_brand_board_4_frame(gag: Dict[str, Any], active_idx: int) -> "Image.Image":
    w, h = 1280, 720
    img = Image.new("RGB", (w, h), (20, 74, 48))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w - 1, h - 1], outline=(14, 52, 34), width=16)

    title = str(gag.get("title") or "4 AI CONTENDERS").strip().upper()
    f_hdr = _load_font(62)
    bh = d.textbbox((0, 0), title, font=f_hdr)
    d.text(((w - (bh[2] - bh[0])) // 2, 34), title, font=f_hdr, fill=(240, 253, 244))

    default_cards = [
        {"label": "RED", "color": "#EF4444"},
        {"label": "GREEN", "color": "#22C55E"},
        {"label": "ORANGE", "color": "#F97316"},
        {"label": "BLUE", "color": "#3B82F6"},
    ]
    cards = list(gag.get("cards") or default_cards)[:4]
    while len(cards) < 4:
        cards.append(default_cards[len(cards)])

    ink = (15, 23, 42)
    card_w, card_h = 264, 480
    gap = 34
    x0 = (w - (4 * card_w + 3 * gap)) // 2
    y0 = 148
    f_lbl = _load_font(52)

    for i, c in enumerate(cards):
        cx0 = x0 + i * (card_w + gap)
        is_lit = i <= active_idx
        col_rgb = _hex_rgb(str(c.get("color", "#3B82F6")))
        fill_c = col_rgb if is_lit else (38, 92, 66)
        border_c = (254, 240, 138) if i == active_idx else ink
        bw = 14 if i == active_idx else 8
        d.rounded_rectangle([cx0, y0, cx0 + card_w, y0 + card_h], radius=28, fill=fill_c, outline=border_c, width=bw)

        # Clean geometric emblem inside card
        icx, icy = cx0 + card_w // 2, y0 + 185
        r = 76
        if i == 0:
            d.ellipse([icx - r, icy - r, icx + r, icy + r], fill=(255, 255, 255), outline=ink, width=8)
            d.polygon([(icx, icy - 44), (icx + 44, icy + 36), (icx - 44, icy + 36)], fill=col_rgb, outline=ink, width=6)
        elif i == 1:
            d.rounded_rectangle([icx - r, icy - r, icx + r, icy + r], radius=26, fill=(255, 255, 255), outline=ink, width=8)
            d.ellipse([icx - 36, icy - 36, icx + 36, icy + 36], fill=col_rgb, outline=ink, width=6)
        elif i == 2:
            d.polygon([(icx, icy - r), (icx + r, icy), (icx, icy + r), (icx - r, icy)], fill=(255, 255, 255), outline=ink, width=8)
            d.rectangle([icx - 28, icy - 28, icx + 28, icy + 28], fill=col_rgb, outline=ink, width=6)
        else:
            d.ellipse([icx - r, icy - r, icx + r, icy + r], fill=(255, 255, 255), outline=ink, width=8)
            d.line([icx - 42, icy - 42, icx + 42, icy + 42], fill=col_rgb, width=18)
            d.line([icx - 42, icy + 42, icx + 42, icy - 42], fill=col_rgb, width=18)

        lbl = str(c.get("label", "")).strip().upper()[:8]
        d.rounded_rectangle([cx0 + 22, y0 + 330, cx0 + card_w - 22, y0 + 432], radius=18, fill=(255, 255, 255), outline=ink, width=6)
        bl = d.textbbox((0, 0), lbl, font=f_lbl)
        d.text((icx - (bl[2] - bl[0]) // 2, y0 + 381 - (bl[3] - bl[1]) // 2 - 4), lbl, font=f_lbl, fill=ink)

    return img


def _render_scoreboard_frame(gag: Dict[str, Any], progress: float) -> "Image.Image":
    w, h = 1280, 720
    img = Image.new("RGB", (w, h), (20, 74, 48))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w - 1, h - 1], outline=(14, 52, 34), width=16)

    title = str(gag.get("title") or "WHO WINS?").strip().upper()
    f_hdr = _load_font(86)
    bh = d.textbbox((0, 0), title, font=f_hdr)
    d.text(((w - (bh[2] - bh[0])) // 2, 36), title, font=f_hdr, fill=(254, 240, 138))

    rows = list(gag.get("rows") or [
        {"rank": "#1", "label": "RED", "color": "#EF4444", "pct": 92},
        {"rank": "#2", "label": "GREEN", "color": "#22C55E", "pct": 74},
        {"rank": "#3", "label": "BLUE", "color": "#3B82F6", "pct": 58},
        {"rank": "#4", "label": "ORANGE", "color": "#F97316", "pct": 35},
    ])[:4]
    f_row = _load_font(52)
    ink = (15, 23, 42)
    for idx, r in enumerate(rows):
        y = 175 + idx * 124
        rank = str(r.get("rank", f"#{idx + 1}")).upper()
        lbl = str(r.get("label", "")).upper()[:10]
        col_rgb = _hex_rgb(str(r.get("color", "#3B82F6")))
        pct = max(12.0, min(100.0, float(r.get("pct", 80 - idx * 18)))) * max(0.18, min(1.0, progress))
        d.text((84, y + 12), rank, font=f_row, fill=(254, 240, 138))
        d.text((195, y + 12), lbl, font=f_row, fill=(255, 255, 255))
        bx0, bx1 = 470, 1190
        d.rounded_rectangle([bx0, y + 8, bx1, y + 84], radius=22, fill=(15, 52, 34), outline=(255, 255, 255), width=5)
        fill_x1 = bx0 + int((bx1 - bx0) * (pct / 100.0))
        d.rounded_rectangle([bx0 + 4, y + 12, max(bx0 + 44, fill_x1 - 4), y + 80], radius=18, fill=col_rgb, outline=ink, width=5)
    return img


def _render_decal_png(text: str, bg_hex: str, fg_hex: str, out_path: Path) -> str:
    w, h = 512, 512
    bg = _hex_rgb(bg_hex, (180, 120, 60))
    fg = _hex_rgb(fg_hex, (22, 163, 74))
    img = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([18, 18, w - 18, h - 18], radius=36, fill=bg, outline=(15, 23, 42), width=14)
    f = _load_font(220 if len(text) <= 2 else 112)
    bb = d.textbbox((0, 0), text, font=f)
    d.text(((w - (bb[2] - bb[0])) // 2, (h - (bb[3] - bb[1])) // 2 - 16), text, font=f, fill=fg)
    img.save(out_path, format="PNG", optimize=False)
    return str(out_path.resolve())


def prepare_gag_assets(
    shot: Dict[str, Any],
    out_dir: Path,
    num_frames: int,
    fps: int = 30,
    precheck_only: bool = False,
) -> List[Dict[str, Any]]:
    """Generate host-Python Pillow PNGs / sequences for all text-bearing gags in shot.gags[]."""
    if not HAS_PIL:
        raise RuntimeError("Pillow is required for prepare_gag_assets")
    out_dir.mkdir(parents=True, exist_ok=True)
    resolved: List[Dict[str, Any]] = []

    for idx, g in enumerate(shot.get("gags") or []):
        gtype = str(g["type"])
        info: Dict[str, Any] = {"index": idx, "type": gtype}

        if gtype == "street_sign_minimal":
            p = out_dir / f"gag_{idx}_sign.png"
            info["image_path"] = _render_street_sign_png(g, p)
        elif gtype == "start_button_pedestal":
            p = out_dir / f"gag_{idx}_start.png"
            info["image_path"] = _render_start_button_png(g, p)
        elif gtype == "todo_board":
            p = out_dir / f"gag_{idx}_todo.png"
            info["image_path"] = _render_todo_board_png(g, p)
        elif gtype == "carry_prop":
            item = str(g.get("item", "money_bag"))
            if item == "money_bag":
                info["image_path"] = _render_decal_png("$", "#C28B4E", "#15803D", out_dir / f"gag_{idx}_dollar.png")
            elif item == "red_rules_book":
                info["image_path"] = _render_decal_png("RULES", "#DC2626", "#FFFFFF", out_dir / f"gag_{idx}_rules.png")
        elif gtype == "brand_board_4":
            seq_dir = out_dir / f"gag_{idx}_bb4"
            seq_dir.mkdir(parents=True, exist_ok=True)
            if precheck_only:
                im = _render_brand_board_4_frame(g, active_idx=2)
                p = seq_dir / "f_0001.png"
                im.save(p, format="PNG", optimize=False)
                info["first_frame"] = str(p.resolve())
                info["frame_count"] = 1
            else:
                cache: Dict[int, Path] = {}
                for fr in range(1, num_frames + 1):
                    active_idx = min(3, int(((fr - 1) / max(1, num_frames - 1)) * 4.0))
                    out_p = seq_dir / f"f_{fr:04d}.png"
                    if active_idx not in cache:
                        _render_brand_board_4_frame(g, active_idx).save(out_p, format="PNG", optimize=False)
                        cache[active_idx] = out_p
                    else:
                        shutil.copyfile(cache[active_idx], out_p)
                info["first_frame"] = str((seq_dir / "f_0001.png").resolve())
                info["frame_count"] = int(num_frames)
        elif gtype == "scoreboard_ranking":
            seq_dir = out_dir / f"gag_{idx}_sb"
            seq_dir.mkdir(parents=True, exist_ok=True)
            if precheck_only:
                im = _render_scoreboard_frame(g, progress=0.92)
                p = seq_dir / "f_0001.png"
                im.save(p, format="PNG", optimize=False)
                info["first_frame"] = str(p.resolve())
                info["frame_count"] = 1
            else:
                for fr in range(1, num_frames + 1):
                    prog = min(1.0, (fr / max(1, int(num_frames * 0.7))))
                    out_p = seq_dir / f"f_{fr:04d}.png"
                    _render_scoreboard_frame(g, prog).save(out_p, format="PNG", optimize=False)
                info["first_frame"] = str((seq_dir / "f_0001.png").resolve())
                info["frame_count"] = int(num_frames)

        resolved.append(info)
    return resolved


# ---------------------- Blender Baked-Dimension Helpers ---------------------- #

def _add_box(col: Any, name: str, loc: Tuple[float, float, float], dims: Tuple[float, float, float], mat: Any, rot_deg=(0.0, 0.0, 0.0), outline: float = 0.0, parent: Optional[Any] = None) -> Any:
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


def _add_cyl(col: Any, name: str, loc: Tuple[float, float, float], r1: float, r2: float, depth: float, mat: Any, rot_deg=(0.0, 0.0, 0.0), segs: int = 16, outline: float = 0.0, parent: Optional[Any] = None) -> Any:
    mesh = bpy.data.meshes.new(name + "_m")
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r1, radius2=r2, depth=depth)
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


def _add_sphere(col: Any, name: str, loc: Tuple[float, float, float], radius: float, mat: Any, scale_dims=(1.0, 1.0, 1.0), segs: int = 14, outline: float = 0.0, parent: Optional[Any] = None) -> Any:
    mesh = bpy.data.meshes.new(name + "_m")
    bm = bmesh.new()
    res = bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=max(8, segs - 4), radius=radius)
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


def _add_uv_plane(col: Any, name: str, loc: Tuple[float, float, float], width: float, height: float, mat: Any, rot_deg=(0.0, 0.0, 0.0), parent: Optional[Any] = None) -> Any:
    mesh = bpy.data.meshes.new(name + "_pl")
    bm = bmesh.new()
    hw, hh = width * 0.5, height * 0.5
    v0 = bm.verts.new((-hw, 0.0, -hh))
    v1 = bm.verts.new((hw, 0.0, -hh))
    v2 = bm.verts.new((hw, 0.0, hh))
    v3 = bm.verts.new((-hw, 0.0, hh))
    f = bm.faces.new((v0, v1, v2, v3))
    uv_l = bm.loops.layers.uv.new("UVMap")
    for lp, uv in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        lp[uv_l].uv = uv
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
    return obj


def _resolve_gag_loc(gag: Dict[str, Any], env_cfg: Dict[str, Any], default_slot: str = "hero_prop") -> Tuple[Tuple[float, float, float], float]:
    if gag.get("loc"):
        l = gag["loc"]
        return (float(l[0]), float(l[1]), float(l[2])), float(gag.get("rot_z_deg", 0.0))
    sl = gag.get("slot") or default_slot
    tf = env_cfg["slots"].get(sl, env_cfg["slots"].get("hero_prop", {"loc": [0.0, 0.5, 0.0], "rot_z_deg": 0.0}))
    base = tf["loc"]
    off = gag.get("offset") or [0.0, 0.0, 0.0]
    return (float(base[0]) + float(off[0]), float(base[1]) + float(off[1]), float(base[2]) + float(off[2])), float(gag.get("rot_z_deg", tf.get("rot_z_deg", 0.0)))


def _face_camera_yaw(loc: Tuple[float, float, float], cam_loc: Optional[Tuple[float, float, float]]) -> float:
    if cam_loc is None:
        return 0.0
    dx = cam_loc[0] - loc[0]
    dy = cam_loc[1] - loc[1]
    return math.degrees(math.atan2(dx, -dy))


# ---------------------- 12 Physical 3D Cartoon Gag Builders ---------------------- #

def _gag_overhead_energy_bar(col: Any, idx: int, gag: Dict[str, Any], actor_handles: Dict[str, Any], num_frames: int, cam_loc: Optional[Tuple[float, float, float]]) -> None:
    aid = gag.get("actor_id")
    ah = actor_handles.get(aid) if aid else (next(iter(actor_handles.values())) if actor_handles else None)
    if ah is None:
        return
    aloc = ah["loc"]
    bar_z = float(ah.get("head_top_z", 1.58)) + 0.34
    if float(gag.get("end_pct", 100.0)) <= 0.0:
        bar_z -= 0.45
    bar_loc = (aloc[0], aloc[1], bar_z)
    yaw_deg = _face_camera_yaw(bar_loc, cam_loc)

    piv = bpy.data.objects.new(f"Gag_{idx}_hpbar", None)
    piv.location = bar_loc
    piv.rotation_euler = (0.0, 0.0, math.radians(yaw_deg))
    col.objects.link(piv)

    bg_m = make_material(f"Gag_{idx}_hpbg", "#1E293B", "cartoon_diorama", "matte")
    _add_box(col, f"Gag_{idx}_hpframe", (0.0, 0.02, 0.0), (0.70, 0.04, 0.14), bg_m, outline=0.011, parent=piv)

    # Animated fill material (green -> yellow -> red)
    fill_mat = bpy.data.materials.new(f"Gag_{idx}_hpfill_m")
    nt = ensure_node_tree(fill_mat)
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.15
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])

    # Fill bar anchored at left inside edge (-0.31)
    fill_piv = bpy.data.objects.new(f"Gag_{idx}_hpfill_piv", None)
    fill_piv.location = (-0.31, -0.008, 0.0)
    col.objects.link(fill_piv)
    fill_piv.parent = piv
    _add_box(col, f"Gag_{idx}_hpfill", (0.31, 0.0, 0.0), (0.62, 0.03, 0.095), fill_mat, outline=0.0, parent=fill_piv)

    start_pct = max(0.0, min(100.0, float(gag.get("start_pct", 100.0))))
    end_pct = max(0.0, min(100.0, float(gag.get("end_pct", 0.0))))
    n_f = max(4, int(num_frames))
    # Reach end_pct by ~42% of shot if draining to 0 so dead_flop plays visibly!
    f_end = max(3, int(round(n_f * (0.42 if end_pct <= 0 else 0.78))))

    def _pct_rgba(p: float) -> Tuple[float, float, float, float]:
        if p >= 60.0:
            return hex_to_linear_rgba("#22C55E", 1.0)
        if p >= 28.0:
            return hex_to_linear_rgba("#FACC15", 1.0)
        return hex_to_linear_rgba("#EF4444", 1.0)

    steps = 6
    for si in range(steps + 1):
        frac = si / float(steps)
        fr = 1 + int(round(frac * (f_end - 1)))
        pct = start_pct + (end_pct - start_pct) * frac
        fill_piv.scale = (max(0.06, pct / 100.0), 1.0, 1.0)
        fill_piv.keyframe_insert("scale", frame=fr)
        em.inputs["Color"].default_value = _pct_rgba(pct)
        em.inputs["Color"].keyframe_insert("default_value", frame=fr)
    if f_end < n_f:
        fill_piv.scale = (max(0.06, end_pct / 100.0), 1.0, 1.0)
        fill_piv.keyframe_insert("scale", frame=n_f)
        em.inputs["Color"].default_value = _pct_rgba(end_pct)
        em.inputs["Color"].keyframe_insert("default_value", frame=n_f)
    set_keyframe_interpolation(fill_piv, "BEZIER", "AUTO_CLAMPED")


def _gag_street_sign(col: Any, idx: int, gag: Dict[str, Any], asset: Dict[str, Any], env_cfg: Dict[str, Any], cam_loc: Optional[Tuple[float, float, float]]) -> None:
    loc, yaw = _resolve_gag_loc(gag, env_cfg, "sign_left")
    if gag.get("rot_z_deg") is None and cam_loc is not None:
        yaw = _face_camera_yaw(loc, cam_loc)
    broken = bool(gag.get("broken_tilt", False))
    tilt_y = 16.0 if broken else 0.0

    piv = bpy.data.objects.new(f"Gag_{idx}_sign", None)
    piv.location = loc
    piv.rotation_euler = (0.0, math.radians(tilt_y), math.radians(yaw))
    col.objects.link(piv)

    post_m = make_material(f"Gag_{idx}_post_m", "#92400E", "cartoon_diorama", "matte")
    back_m = make_material(f"Gag_{idx}_back_m", "#1E293B", "cartoon_diorama", "matte")
    _add_cyl(col, f"Gag_{idx}_post", (0.0, 0.055, 0.53), 0.052, 0.052, 1.06, post_m, segs=10, outline=0.011, parent=piv)

    bw, bh = 1.15, 0.68
    _add_box(col, f"Gag_{idx}_board", (0.0, 0.02, 1.38), (bw + 0.06, 0.06, bh + 0.06), back_m, outline=0.013, parent=piv)
    if asset.get("image_path"):
        img_m = make_image_sequence_material(f"Gag_{idx}_sign_img", asset["image_path"], frame_count=1, emission_strength=1.0, alpha_blend=False)
        _add_uv_plane(col, f"Gag_{idx}_face", (0.0, -0.014, 1.38), bw, bh, img_m, parent=piv)


def _gag_cartoon_fire_smoke(col: Any, idx: int, gag: Dict[str, Any], env_cfg: Dict[str, Any], num_frames: int) -> None:
    loc, _ = _resolve_gag_loc(gag, env_cfg, "roof_fire_0")
    sc = float(gag.get("scale", 1.0))
    f_org = make_material(f"Gag_{idx}_fo", "#F97316", "cartoon_diorama", "cartoon_fire", emission_strength=2.5)
    f_yel = make_material(f"Gag_{idx}_fy", "#FACC15", "cartoon_diorama", "cartoon_fire", emission_strength=2.9)
    smk_m = make_material(f"Gag_{idx}_sm", "#94A3B8", "cartoon_diorama", "matte")

    piv = bpy.data.objects.new(f"Gag_{idx}_fire", None)
    piv.location = loc
    col.objects.link(piv)
    n_f = max(2, int(num_frames))

    for fi in range(7):
        ang = fi * (math.tau / 7.0)
        rad = 0.24 * sc if fi > 0 else 0.0
        fx, fy = rad * math.cos(ang), rad * math.sin(ang)
        fz = (0.28 if fi == 0 else 0.20) * sc
        fl = _add_sphere(
            col,
            f"Gag_{idx}_fl_{fi}",
            (fx, fy, fz),
            (0.24 if fi == 0 else 0.17) * sc,
            f_yel if fi % 2 == 0 else f_org,
            scale_dims=(0.8, 0.8, 1.65),
            segs=10,
            outline=0.011,
            parent=piv,
        )
        fl.keyframe_insert("scale", frame=1)
        fl.scale = (1.10, 1.10, 1.25 if fi % 2 == 0 else 0.85)
        fl.keyframe_insert("scale", frame=max(2, n_f // 2))
        fl.scale = (1.0, 1.0, 1.0)
        fl.keyframe_insert("scale", frame=n_f)
        set_keyframe_interpolation(fl, "BEZIER", "AUTO_CLAMPED")

    for si in range(6):
        sx = (si - 2.5) * 0.14 * sc
        sz = (0.72 + si * 0.30) * sc
        sm = _add_sphere(col, f"Gag_{idx}_sm_{si}", (sx, 0.0, sz), (0.22 + si * 0.04) * sc, smk_m, segs=10, outline=0.011, parent=piv)
        sm.keyframe_insert("location", frame=1)
        sm.location = (sx + 0.14 * sc, 0.0, sz + 0.42 * sc)
        sm.keyframe_insert("location", frame=n_f)
        set_keyframe_interpolation(sm, "BEZIER", "AUTO_CLAMPED")


def _build_star_mesh(name: str, points: int, outer_r: float, inner_r: float, depth: float, mat: Any, outline: float) -> Any:
    mesh = bpy.data.meshes.new(name + "_m")
    bm = bmesh.new()
    verts_f, verts_b = [], []
    hy = depth * 0.5
    for i in range(points * 2):
        r = outer_r if i % 2 == 0 else inner_r
        ang = i * (math.pi / points)
        x, z = r * math.cos(ang), r * math.sin(ang)
        verts_f.append(bm.verts.new((x, -hy, z)))
        verts_b.append(bm.verts.new((x, hy, z)))
    bm.faces.new(verts_f)
    bm.faces.new(list(reversed(verts_b)))
    n = len(verts_f)
    for i in range(n):
        ni = (i + 1) % n
        bm.faces.new((verts_f[i], verts_b[i], verts_b[ni], verts_f[ni]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    if outline > 0.0:
        add_ink_outline(obj, thickness=outline)
    return obj


def _gag_comic_punch_burst(col: Any, idx: int, gag: Dict[str, Any], actor_handles: Dict[str, Any], env_cfg: Dict[str, Any], num_frames: int, cam_loc: Optional[Tuple[float, float, float]]) -> None:
    a1 = actor_handles.get(gag.get("actor_a") or gag.get("actor_id"))
    a2 = actor_handles.get(gag.get("actor_b"))
    if a1 and a2:
        loc = (
            0.5 * (a1["loc"][0] + a2["loc"][0]),
            0.5 * (a1["loc"][1] + a2["loc"][1]) - 0.12,
            0.5 * (a1["loc"][2] + a2["loc"][2]) + 0.92,
        )
    else:
        loc, _ = _resolve_gag_loc(gag, env_cfg, "plaza_center")
        loc = (loc[0], loc[1], loc[2] + 0.92)

    yaw_deg = _face_camera_yaw(loc, cam_loc)
    piv = bpy.data.objects.new(f"Gag_{idx}_burst", None)
    piv.location = loc
    piv.rotation_euler = (0.0, 0.0, math.radians(yaw_deg))
    col.objects.link(piv)

    yel_m = make_material(f"Gag_{idx}_by", "#FACC15", "cartoon_diorama", "cartoon_fire", emission_strength=1.5)
    red_m = make_material(f"Gag_{idx}_br", "#EF4444", "cartoon_diorama", "cartoon_fire", emission_strength=1.6)
    outer = _build_star_mesh(f"Gag_{idx}_b_out", 9, 0.44, 0.21, 0.06, yel_m, outline=0.014)
    col.objects.link(outer)
    outer.parent = piv
    inner = _build_star_mesh(f"Gag_{idx}_b_in", 7, 0.25, 0.12, 0.08, red_m, outline=0.010)
    inner.location = (0.0, -0.02, 0.0)
    col.objects.link(inner)
    inner.parent = piv

    n_f = max(4, int(num_frames))
    for fr in range(1, n_f + 1, max(2, n_f // 8)):
        sc = 0.85 + 0.35 * abs(math.sin(fr * 0.45))
        piv.scale = (sc, sc, sc)
        piv.rotation_euler = (0.0, math.radians(math.sin(fr * 0.3) * 14.0), math.radians(yaw_deg))
        piv.keyframe_insert("scale", frame=fr)
        piv.keyframe_insert("rotation_euler", frame=fr)
    set_keyframe_interpolation(piv, "BEZIER", "AUTO_CLAMPED")


def _gag_pinocchio_nose(col: Any, idx: int, gag: Dict[str, Any], actor_handles: Dict[str, Any], num_frames: int) -> None:
    aid = gag.get("actor_id")
    ah = actor_handles.get(aid) if aid else (next(iter(actor_handles.values())) if actor_handles else None)
    if ah is None:
        return
    nose_m = make_material(f"Gag_{idx}_nose_m", "#FDE68A", "cartoon_diorama", "matte")
    end_len = max(0.28, min(0.85, float(gag.get("end_len", 0.56))))

    # Baked cylinder protruding along -Y; slides out cleanly from inside head so outline thickness stays 100% uniform
    nose = _add_cyl(col, f"Gag_{idx}_nose", (0.0, -0.10, -0.01), 0.032, 0.018, end_len, nose_m, rot_deg=(90, 0, 0), segs=14, outline=0.008, parent=ah["head"])
    tip = _add_sphere(col, f"Gag_{idx}_ntip", (0.0, -end_len * 0.5, 0.0), 0.026, nose_m, segs=12, outline=0.007, parent=nose)
    tip.location = (0.0, 0.0, -end_len * 0.5)  # cylinder local -Z points toward -Y after rot_x=90

    n_f = max(4, int(num_frames))
    f_done = max(3, int(round(n_f * 0.44)))
    y_start = -0.10 + end_len * 0.5 - 0.14
    y_end = -0.26 - end_len * 0.5
    nose.location = (0.0, y_start, -0.01)
    nose.keyframe_insert("location", frame=1)
    nose.location = (0.0, y_end, -0.01)
    nose.keyframe_insert("location", frame=f_done)
    nose.keyframe_insert("location", frame=n_f)
    set_keyframe_interpolation(nose, "BEZIER", "AUTO_CLAMPED")


def _gag_carry_prop(col: Any, idx: int, gag: Dict[str, Any], asset: Dict[str, Any], actor_handles: Dict[str, Any], num_frames: int) -> None:
    aid = gag.get("actor_id")
    ah = actor_handles.get(aid) if aid else (next(iter(actor_handles.values())) if actor_handles else None)
    if ah is None:
        return
    item = str(gag.get("item", "money_bag"))
    hand_r = ah["hand_R"]
    body = ah["body"]

    if item == "money_bag":
        bag_m = make_material(f"Gag_{idx}_bag", "#C28B4E", "cartoon_diorama", "matte")
        tie_m = make_material(f"Gag_{idx}_tie", "#78350F", "cartoon_diorama", "matte")
        piv = bpy.data.objects.new(f"Gag_{idx}_mbag", None)
        piv.location = (0.02, -0.14, -0.08)
        col.objects.link(piv)
        piv.parent = hand_r
        _add_sphere(col, f"Gag_{idx}_mb_b", (0.0, 0.0, -0.12), 0.22, bag_m, scale_dims=(1.05, 0.92, 1.15), segs=14, outline=0.011, parent=piv)
        _add_cyl(col, f"Gag_{idx}_mb_n", (0.0, 0.0, 0.10), 0.09, 0.06, 0.12, tie_m, segs=12, outline=0.008, parent=piv)
        _add_cyl(col, f"Gag_{idx}_mb_top", (0.0, 0.0, 0.17), 0.06, 0.11, 0.08, bag_m, segs=12, outline=0.008, parent=piv)
        if asset.get("image_path"):
            dm = make_image_sequence_material(f"Gag_{idx}_mb_d", asset["image_path"], frame_count=1, emission_strength=1.0, alpha_blend=False)
            _add_uv_plane(col, f"Gag_{idx}_mb_lbl", (0.0, -0.21, -0.11), 0.20, 0.20, dm, parent=piv)

    elif item == "stolen_tv":
        case_m = make_material(f"Gag_{idx}_tv_c", "#1E293B", "cartoon_diorama", "matte")
        scr_m = make_material(f"Gag_{idx}_tv_s", "#38BDF8", "cartoon_diorama", "matte")
        piv = bpy.data.objects.new(f"Gag_{idx}_tv", None)
        piv.location = (0.0, -0.34, 0.08)
        col.objects.link(piv)
        piv.parent = body
        _add_box(col, f"Gag_{idx}_tv_bx", (0.0, 0.0, 0.0), (0.48, 0.26, 0.34), case_m, outline=0.011, parent=piv)
        _add_box(col, f"Gag_{idx}_tv_sc", (0.0, -0.135, 0.0), (0.38, 0.02, 0.24), scr_m, parent=piv)

    elif item == "hammer":
        wd_m = make_material(f"Gag_{idx}_hm_w", "#92400E", "cartoon_diorama", "matte")
        hd_m = make_material(f"Gag_{idx}_hm_h", "#94A3B8", "cartoon_diorama", "matte")
        _add_cyl(col, f"Gag_{idx}_hm_hnd", (0.0, -0.14, 0.08), 0.024, 0.024, 0.42, wd_m, rot_deg=(65, 0, 0), segs=10, outline=0.007, parent=hand_r)
        _add_box(col, f"Gag_{idx}_hm_hd", (0.0, -0.31, 0.16), (0.22, 0.10, 0.10), hd_m, rot_deg=(0, 0, 90), outline=0.009, parent=hand_r)

    elif item == "torch":
        wd_m = make_material(f"Gag_{idx}_tr_w", "#78350F", "cartoon_diorama", "matte")
        fl_m = make_material(f"Gag_{idx}_tr_f", "#F97316", "cartoon_diorama", "cartoon_fire", emission_strength=2.6)
        _add_cyl(col, f"Gag_{idx}_tr_st", (0.0, -0.04, 0.18), 0.026, 0.036, 0.44, wd_m, segs=10, outline=0.007, parent=hand_r)
        fl = _add_sphere(col, f"Gag_{idx}_tr_fl", (0.0, -0.04, 0.46), 0.11, fl_m, scale_dims=(0.8, 0.8, 1.5), segs=10, outline=0.009, parent=hand_r)
        fl.keyframe_insert("scale", frame=1)
        fl.scale = (1.15, 1.15, 1.25)
        fl.keyframe_insert("scale", frame=max(2, num_frames // 2))
        fl.scale = (1.0, 1.0, 1.0)
        fl.keyframe_insert("scale", frame=max(2, num_frames))
        set_keyframe_interpolation(fl, "BEZIER", "AUTO_CLAMPED")

    elif item == "watering_can":
        cn_m = make_material(f"Gag_{idx}_wc_m", "#38BDF8", "cartoon_diorama", "matte")
        _add_cyl(col, f"Gag_{idx}_wc_b", (0.0, -0.14, -0.08), 0.13, 0.13, 0.24, cn_m, segs=14, outline=0.009, parent=hand_r)
        _add_cyl(col, f"Gag_{idx}_wc_sp", (0.0, -0.32, -0.04), 0.025, 0.045, 0.24, cn_m, rot_deg=(58, 0, 0), segs=10, outline=0.007, parent=hand_r)

    elif item == "red_rules_book":
        bk_m = make_material(f"Gag_{idx}_rb_m", "#DC2626", "cartoon_diorama", "matte")
        pg_m = make_material(f"Gag_{idx}_rb_p", "#FFFFFF", "cartoon_diorama", "matte")
        piv = bpy.data.objects.new(f"Gag_{idx}_rbook", None)
        piv.location = (0.0, -0.32, 0.04)
        piv.rotation_euler = (math.radians(-18), 0.0, 0.0)
        col.objects.link(piv)
        piv.parent = body
        _add_box(col, f"Gag_{idx}_rb_c", (0.0, 0.0, 0.0), (0.28, 0.06, 0.36), bk_m, outline=0.009, parent=piv)
        _add_box(col, f"Gag_{idx}_rb_pg", (0.01, 0.0, 0.0), (0.25, 0.045, 0.34), pg_m, parent=piv)
        if asset.get("image_path"):
            dm = make_image_sequence_material(f"Gag_{idx}_rb_d", asset["image_path"], frame_count=1, emission_strength=1.0, alpha_blend=False)
            _add_uv_plane(col, f"Gag_{idx}_rb_lbl", (0.0, -0.034, 0.0), 0.24, 0.32, dm, parent=piv)

    elif item == "megaphone":
        mg_m = make_material(f"Gag_{idx}_mg_m", "#F97316", "cartoon_diorama", "matte")
        _add_cyl(col, f"Gag_{idx}_mg_c", (0.0, -0.15, 0.04), 0.04, 0.13, 0.28, mg_m, rot_deg=(82, 0, -20), segs=16, outline=0.008, parent=hand_r)


def _gag_start_button_pedestal(col: Any, idx: int, gag: Dict[str, Any], asset: Dict[str, Any], env_cfg: Dict[str, Any], num_frames: int) -> None:
    loc, yaw = _resolve_gag_loc(gag, env_cfg, "hero_prop")
    piv = bpy.data.objects.new(f"Gag_{idx}_pedestal", None)
    piv.location = loc
    piv.rotation_euler = (0.0, 0.0, math.radians(yaw))
    col.objects.link(piv)

    ped_m = make_material(f"Gag_{idx}_ped_m", "#CBD5E1", "cartoon_diorama", "matte")
    trim_m = make_material(f"Gag_{idx}_ped_t", "#334155", "cartoon_diorama", "matte")
    red_m = make_material(f"Gag_{idx}_ped_r", "#EF4444", "cartoon_diorama", "matte")

    _add_box(col, f"Gag_{idx}_base", (0.0, 0.0, 0.05), (0.48, 0.48, 0.10), trim_m, outline=0.011, parent=piv)
    _add_cyl(col, f"Gag_{idx}_col", (0.0, 0.0, 0.44), 0.16, 0.19, 0.72, ped_m, segs=16, outline=0.011, parent=piv)
    _add_box(col, f"Gag_{idx}_collar", (0.0, 0.0, 0.83), (0.44, 0.44, 0.09), trim_m, rot_deg=(-22, 0, 0), outline=0.011, parent=piv)

    btn_piv = bpy.data.objects.new(f"Gag_{idx}_btn_piv", None)
    btn_piv.location = (0.0, -0.02, 0.89)
    btn_piv.rotation_euler = (math.radians(-22), 0.0, 0.0)
    col.objects.link(btn_piv)
    btn_piv.parent = piv
    _add_cyl(col, f"Gag_{idx}_btn", (0.0, 0.0, 0.04), 0.18, 0.17, 0.10, red_m, segs=18, outline=0.010, parent=btn_piv)

    if asset.get("image_path"):
        sm = make_image_sequence_material(f"Gag_{idx}_st_img", asset["image_path"], frame_count=1, emission_strength=1.0, alpha_blend=False)
        # Front-tilted START decal + top cap decal
        _add_uv_plane(col, f"Gag_{idx}_st_top", (0.0, 0.0, 0.095), 0.30, 0.30, sm, rot_deg=(-90, 0, 0), parent=btn_piv)
        _add_uv_plane(col, f"Gag_{idx}_st_fr", (0.0, -0.23, -0.26), 0.34, 0.34, sm, rot_deg=(22, 0, 0), parent=btn_piv)

    n_f = max(4, int(num_frames))
    f_press = max(3, int(round(n_f * float(gag.get("press_frame_frac", 0.5)))))
    btn_piv.location = (0.0, -0.02, 0.89)
    btn_piv.keyframe_insert("location", frame=1)
    btn_piv.keyframe_insert("location", frame=max(2, f_press - 3))
    btn_piv.location = (0.0, -0.02, 0.84)
    btn_piv.keyframe_insert("location", frame=f_press)
    btn_piv.location = (0.0, -0.02, 0.89)
    btn_piv.keyframe_insert("location", frame=min(n_f, f_press + 5))
    set_keyframe_interpolation(btn_piv, "BEZIER", "AUTO_CLAMPED")


def _add_deck_chair(col: Any, parent: Any, name: str, loc: Tuple[float, float, float], rot_z_deg: float, stripe_hex: str) -> None:
    """Build colorful striped cartoon garden deck chair for todo_board gag."""
    ch = bpy.data.objects.new(name, None)
    ch.location = loc
    ch.rotation_euler = (0.0, 0.0, math.radians(rot_z_deg))
    col.objects.link(ch)
    ch.parent = parent

    frame_m = make_material(f"{name}_fr", "#F8FAFC", "cartoon_diorama", "matte")
    fab_a = make_material(f"{name}_fa", stripe_hex, "cartoon_diorama", "matte")
    fab_b = make_material(f"{name}_fb", "#FEF08A", "cartoon_diorama", "matte")

    for sx in (-0.25, 0.25):
        _add_box(col, f"{name}_lg1_{sx}", (sx, 0.0, 0.20), (0.045, 0.56, 0.045), frame_m, rot_deg=(-24, 0, 0), outline=0.008, parent=ch)
        _add_box(col, f"{name}_lg2_{sx}", (sx, 0.06, 0.36), (0.045, 0.045, 0.72), frame_m, rot_deg=(28, 0, 0), outline=0.008, parent=ch)
    for si, cx in enumerate((-0.14, 0.0, 0.14)):
        m_use = fab_a if si % 2 == 0 else fab_b
        _add_box(col, f"{name}_st_{si}", (cx, -0.02, 0.30), (0.14, 0.44, 0.04), m_use, rot_deg=(-12, 0, 0), outline=0.008, parent=ch)
        _add_box(col, f"{name}_bk_{si}", (cx, 0.20, 0.58), (0.14, 0.04, 0.52), m_use, rot_deg=(28, 0, 0), outline=0.008, parent=ch)


def _gag_todo_board(col: Any, idx: int, gag: Dict[str, Any], asset: Dict[str, Any], env_cfg: Dict[str, Any]) -> None:
    loc, yaw = _resolve_gag_loc(gag, env_cfg, "sign_right")
    piv = bpy.data.objects.new(f"Gag_{idx}_todo", None)
    piv.location = loc
    piv.rotation_euler = (0.0, 0.0, math.radians(yaw))
    col.objects.link(piv)

    wood_m = make_material(f"Gag_{idx}_td_w", "#B45309", "cartoon_diorama", "matte")
    _add_cyl(col, f"Gag_{idx}_leg_l", (-0.32, 0.06, 0.65), 0.03, 0.03, 1.32, wood_m, rot_deg=(8, -10, 0), segs=10, outline=0.008, parent=piv)
    _add_cyl(col, f"Gag_{idx}_leg_r", (0.32, 0.06, 0.65), 0.03, 0.03, 1.32, wood_m, rot_deg=(8, 10, 0), segs=10, outline=0.008, parent=piv)
    _add_box(col, f"Gag_{idx}_frame", (0.0, 0.02, 1.05), (0.84, 0.06, 1.08), wood_m, rot_deg=(-8, 0, 0), outline=0.012, parent=piv)
    if asset.get("image_path"):
        im = make_image_sequence_material(f"Gag_{idx}_td_img", asset["image_path"], frame_count=1, emission_strength=1.0, alpha_blend=False)
        _add_uv_plane(col, f"Gag_{idx}_td_pl", (0.0, -0.015, 1.05), 0.76, 1.00, im, rot_deg=(-8, 0, 0), parent=piv)

    if bool(gag.get("add_chairs", True)):
        _add_deck_chair(col, piv, f"Gag_{idx}_dch_l", (-0.92, -0.18, 0.0), 14.0, "#3B82F6")
        _add_deck_chair(col, piv, f"Gag_{idx}_dch_r", (0.92, -0.18, 0.0), -14.0, "#EF4444")


def _gag_sequence_board(col: Any, idx: int, gag: Dict[str, Any], asset: Dict[str, Any], env_cfg: Dict[str, Any]) -> None:
    if not asset.get("first_frame"):
        return
    slot_tf = env_cfg["slots"].get(gag.get("slot") or "chalkboard", env_cfg["slots"].get("bg_screen", {"loc": [0.0, 2.02, 2.28], "rot_z_deg": 0.0, "scale": 2.68}))
    loc = tuple(slot_tf["loc"])
    rot_z = float(slot_tf.get("rot_z_deg", 0.0))
    w = float(slot_tf.get("scale", 2.68))
    h = w * (9.0 / 16.0)
    im = make_image_sequence_material(f"Gag_{idx}_seq", asset["first_frame"], frame_count=int(asset["frame_count"]), emission_strength=1.0, alpha_blend=False)
    _add_uv_plane(col, f"Gag_{idx}_seq_pl", (loc[0], loc[1] - 0.016, loc[2]), w, h, im, rot_deg=(0.0, 0.0, rot_z))


def _gag_coin_pile_hide(col: Any, idx: int, gag: Dict[str, Any], actor_handles: Dict[str, Any], env_cfg: Dict[str, Any], num_frames: int) -> None:
    aid = gag.get("actor_id")
    ah = actor_handles.get(aid) if aid else None
    if ah is not None:
        # Place shiny gold pile behind actor's back, peeking out slightly to one side so camera spots it
        yaw_rad = math.radians(ah["yaw_deg"])
        side_x = float(gag.get("peek_x", 0.24))
        back_y = float(gag.get("back_y", 0.38))
        wx = ah["loc"][0] + side_x * math.cos(yaw_rad) - back_y * math.sin(yaw_rad)
        wy = ah["loc"][1] + side_x * math.sin(yaw_rad) + back_y * math.cos(yaw_rad)
        loc = (wx, wy, ah["loc"][2])
    else:
        loc, _ = _resolve_gag_loc(gag, env_cfg, "hero_prop")

    gold_m = make_material(f"Gag_{idx}_gold", "#FACC15", "cartoon_diorama", "gold_coin")
    spark_m = make_material(f"Gag_{idx}_spk", "#FEF08A", "cartoon_diorama", "cartoon_fire", emission_strength=2.2)

    piv = bpy.data.objects.new(f"Gag_{idx}_coins", None)
    piv.location = loc
    col.objects.link(piv)

    # Stacked cartoon coin mound
    stacks = [
        (0.0, 0.0, 5),
        (-0.16, -0.06, 4),
        (0.16, -0.05, 4),
        (0.02, 0.14, 3),
        (-0.10, 0.12, 2),
    ]
    ci = 0
    for sx, sy, cnt in stacks:
        for k in range(cnt):
            _add_cyl(col, f"Gag_{idx}_cn_{ci}", (sx, sy, 0.025 + k * 0.044), 0.105, 0.105, 0.042, gold_m, segs=14, outline=0.008, parent=piv)
            ci += 1

    # Animated 4-point cartoon sparkle above pile
    sp = _build_star_mesh(f"Gag_{idx}_cspark", 4, 0.12, 0.03, 0.02, spark_m, outline=0.006)
    sp.location = (0.05, -0.05, 0.36)
    col.objects.link(sp)
    sp.parent = piv
    n_f = max(4, int(num_frames))
    sp.scale = (0.7, 0.7, 0.7)
    sp.keyframe_insert("scale", frame=1)
    sp.scale = (1.25, 1.25, 1.25)
    sp.keyframe_insert("scale", frame=max(2, n_f // 2))
    sp.scale = (0.7, 0.7, 0.7)
    sp.keyframe_insert("scale", frame=n_f)
    set_keyframe_interpolation(sp, "BEZIER", "AUTO_CLAMPED")


def _gag_iron_gate_open(col: Any, idx: int, gag: Dict[str, Any], env_cfg: Dict[str, Any], num_frames: int) -> None:
    loc, yaw = _resolve_gag_loc(gag, env_cfg, "gate_slot")
    piv = bpy.data.objects.new(f"Gag_{idx}_gate", None)
    piv.location = loc
    piv.rotation_euler = (0.0, 0.0, math.radians(yaw))
    col.objects.link(piv)

    stone_m = make_material(f"Gag_{idx}_gst", "#94A3B8", "cartoon_diorama", "matte")
    iron_m = make_material(f"Gag_{idx}_gir", "#1E293B", "cartoon_diorama", "matte")
    _add_box(col, f"Gag_{idx}_gp_l", (-1.15, 0.0, 0.90), (0.28, 0.28, 1.80), stone_m, outline=0.015, parent=piv)
    _add_box(col, f"Gag_{idx}_gp_r", (1.15, 0.0, 0.90), (0.28, 0.28, 1.80), stone_m, outline=0.015, parent=piv)

    n_f = max(4, int(num_frames))
    for side, hx, sgn in (("L", -1.00, 1.0), ("R", 1.00, -1.0)):
        leaf = bpy.data.objects.new(f"Gag_{idx}_gleaf_{side}", None)
        leaf.location = (hx, 0.0, 0.0)
        col.objects.link(leaf)
        leaf.parent = piv
        dir_x = 1.0 if side == "L" else -1.0
        _add_box(col, f"Gag_{idx}_gt_{side}", (dir_x * 0.50, 0.0, 1.45), (1.00, 0.06, 0.08), iron_m, outline=0.008, parent=leaf)
        _add_box(col, f"Gag_{idx}_gb_{side}", (dir_x * 0.50, 0.0, 0.25), (1.00, 0.06, 0.08), iron_m, outline=0.008, parent=leaf)
        for bi in range(4):
            bx = dir_x * (0.18 + bi * 0.24)
            _add_cyl(col, f"Gag_{idx}_gbar_{side}_{bi}", (bx, 0.0, 0.85), 0.025, 0.025, 1.25, iron_m, segs=8, outline=0.006, parent=leaf)
        leaf.rotation_euler = (0.0, 0.0, 0.0)
        leaf.keyframe_insert("rotation_euler", frame=1)
        leaf.rotation_euler = (0.0, 0.0, math.radians(sgn * 92.0))
        leaf.keyframe_insert("rotation_euler", frame=max(4, int(n_f * 0.72)))
        leaf.keyframe_insert("rotation_euler", frame=n_f)
        set_keyframe_interpolation(leaf, "BEZIER", "AUTO_CLAMPED")


def build_cartoon_gags(
    gags: List[Dict[str, Any]],
    gag_assets: List[Dict[str, Any]],
    env_cfg: Dict[str, Any],
    actor_handles: Dict[str, Any],
    render_style: str = "cartoon_diorama",
    num_frames: int = 60,
    scene: Optional[Any] = None,
    col: Optional[Any] = None,
    cam_loc: Optional[Tuple[float, float, float]] = None,
) -> None:
    if not HAS_BPY:
        raise RuntimeError("build_cartoon_gags must run inside Blender")
    sc = scene or bpy.context.scene
    target_col = col or sc.collection

    for idx, gag in enumerate(gags or []):
        gtype = str(gag["type"])
        asset = gag_assets[idx] if idx < len(gag_assets) else {}

        if gtype == "overhead_energy_bar":
            _gag_overhead_energy_bar(target_col, idx, gag, actor_handles, num_frames, cam_loc)
        elif gtype == "street_sign_minimal":
            _gag_street_sign(target_col, idx, gag, asset, env_cfg, cam_loc)
        elif gtype == "cartoon_fire_smoke":
            _gag_cartoon_fire_smoke(target_col, idx, gag, env_cfg, num_frames)
        elif gtype == "comic_punch_burst":
            _gag_comic_punch_burst(target_col, idx, gag, actor_handles, env_cfg, num_frames, cam_loc)
        elif gtype == "pinocchio_nose":
            _gag_pinocchio_nose(target_col, idx, gag, actor_handles, num_frames)
        elif gtype == "carry_prop":
            _gag_carry_prop(target_col, idx, gag, asset, actor_handles, num_frames)
        elif gtype == "start_button_pedestal":
            _gag_start_button_pedestal(target_col, idx, gag, asset, env_cfg, num_frames)
        elif gtype == "todo_board":
            _gag_todo_board(target_col, idx, gag, asset, env_cfg)
        elif gtype in ("brand_board_4", "scoreboard_ranking"):
            _gag_sequence_board(target_col, idx, gag, asset, env_cfg)
        elif gtype == "coin_pile_hide":
            _gag_coin_pile_hide(target_col, idx, gag, actor_handles, env_cfg, num_frames)
        elif gtype == "iron_gate_open":
            _gag_iron_gate_open(target_col, idx, gag, env_cfg, num_frames)
