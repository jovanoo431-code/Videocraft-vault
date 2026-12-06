#!/usr/bin/env python3
"""
Host-Python Pillow Generator for Animated Diegetic 3D Screens (zero bpy dependency).
Generates crisp animated PNG sequences (960x540 or 600x800 for portrait tags) applied
to 3D monitors, wall displays, flipboards, calendars, and price tags in Blender.
"""
import math
import os
import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFont

SCREEN_TEMPLATES = (
    "counter_hero",
    "progress_upgrade",
    "task_manager",
    "stadium_flipboard",
    "live_feed_wall",
    "price_sign",
    "hang_tag",
    "countdown_clock",
    "desk_calendar",
)

_FONT_CACHE: Dict[Tuple[str, int], ImageFont.FreeTypeFont] = {}


def _load_font(size: int, kind: str = "bold") -> ImageFont.FreeTypeFont:
    key = (kind, int(size))
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    win_fonts = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
    if kind == "mono":
        candidates = [win_fonts / "consolab.ttf", win_fonts / "lucon.ttf", win_fonts / "arialbd.ttf"]
    elif kind == "impact":
        candidates = [win_fonts / "impact.ttf", win_fonts / "arialbd.ttf"]
    else:
        candidates = [win_fonts / "segoeuib.ttf", win_fonts / "arialbd.ttf", win_fonts / "calibrib.ttf"]
    font: Optional[ImageFont.FreeTypeFont] = None
    for cand in candidates:
        if cand.exists():
            try:
                font = ImageFont.truetype(str(cand), size=int(size))
                break
            except Exception:
                continue
    if font is None:
        font = ImageFont.load_default()  # type: ignore
    _FONT_CACHE[key] = font
    return font


def _hex(h: str, default: Tuple[int, int, int] = (255, 255, 255)) -> Tuple[int, int, int]:
    s = (h or "").strip().lstrip("#")
    if len(s) != 6:
        return default
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def _ease_out(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def _fmt_num(val: float, spec: Dict[str, Any]) -> str:
    prefix = spec.get("prefix", "")
    suffix = spec.get("suffix", "")
    if abs(val - round(val)) < 1e-4 or abs(val) >= 10:
        core = f"{int(round(val)):,}"
    else:
        core = f"{val:.1f}"
    return f"{prefix}{core}{suffix}"


def _draw_centered(draw: ImageDraw.ImageDraw, cx: int, cy: int, text: str, font: ImageFont.FreeTypeFont, fill: Tuple[int, int, int]) -> None:
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text((cx - tw // 2, cy - th // 2 - bbox[1] // 2), text, font=font, fill=fill)


def _render_frame_pil(spec: Dict[str, Any], prog: float, frame_idx: int) -> Image.Image:
    tpl = spec["template"]
    accent = _hex(spec.get("accent_color", "#FACC15"), (250, 204, 21))
    title = str(spec.get("title", "STATUS")).upper()
    subtitle = str(spec.get("subtitle", "")).upper()
    p_eased = _ease_out(min(1.0, prog * 1.15))

    if tpl in ("hang_tag", "price_sign"):
        w, h = 600, 800
    else:
        w, h = 960, 540

    if tpl == "hang_tag":
        img = Image.new("RGB", (w, h), (244, 232, 198))
        d = ImageDraw.Draw(img)
        d.rectangle([16, 16, w - 16, h - 16], outline=(24, 24, 27), width=12)
        d.ellipse([w // 2 - 36, 42, w // 2 + 36, 114], fill=(42, 42, 48), outline=(24, 24, 27), width=8)
        year_txt = str(spec.get("year") or title)
        _draw_centered(d, w // 2, 225, year_txt, _load_font(128, "impact"), (20, 20, 24))
        d.line([64, 325, w - 64, 325], fill=(24, 24, 27), width=6)
        sv = float(spec.get("start_val", 0))
        ev = float(spec.get("end_val", 1000000))
        val = sv + (ev - sv) * p_eased if sv != ev else ev
        num_txt = _fmt_num(val, spec)
        _draw_centered(d, w // 2, 465, subtitle or "UNDER", _load_font(60, "bold"), (185, 28, 28))
        _draw_centered(d, w // 2, 595, num_txt, _load_font(76, "impact"), (20, 20, 24))
        return img

    if tpl == "price_sign":
        img = Image.new("RGB", (w, h), (250, 250, 249))
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, w, 150], fill=(220, 38, 38))
        _draw_centered(d, w // 2, 75, title[:20], _load_font(54, "impact"), (255, 255, 255))
        d.rectangle([14, 14, w - 14, h - 14], outline=(17, 24, 39), width=10)
        sv = float(spec.get("start_val", 100))
        ev = float(spec.get("end_val", 200))
        old_txt = f"${int(sv):,}"
        new_txt = f"${int(ev):,}"
        _draw_centered(d, w // 2, 310, old_txt, _load_font(86, "bold"), (107, 114, 128))
        if prog > 0.25:
            strike_p = min(1.0, (prog - 0.25) / 0.25)
            x0, x1 = 135, int(135 + (w - 270) * strike_p)
            d.line([x0, 318, x1, 298], fill=(220, 38, 38), width=14)
        scale_in = ev if prog >= 0.35 else sv
        col_new = (220, 38, 38) if prog >= 0.35 else (17, 24, 39)
        _draw_centered(d, w // 2, 505, f"${int(scale_in):,}" if sv != ev else new_txt, _load_font(132, "impact"), col_new)
        if subtitle:
            d.rectangle([40, 650, w - 40, 745], fill=(17, 24, 39))
            _draw_centered(d, w // 2, 697, subtitle[:24], _load_font(36, "bold"), (250, 204, 21))
        return img

    if tpl == "counter_hero":
        img = Image.new("RGB", (w, h), (10, 15, 28))
        d = ImageDraw.Draw(img)
        for gx in range(0, w, 64):
            d.line([gx, 0, gx, h], fill=(22, 30, 50), width=1)
        for gy in range(0, h, 64):
            d.line([0, gy, w, gy], fill=(22, 30, 50), width=1)
        d.rectangle([20, 20, w - 20, h - 20], outline=accent, width=6)
        _draw_centered(d, w // 2, 92, title, _load_font(46, "bold"), (186, 200, 224))
        sv = float(spec.get("start_val", 812))
        ev = float(spec.get("end_val", 0))
        val = sv + (ev - sv) * p_eased
        num_col = (239, 68, 68) if (ev < sv and val <= max(1.0, sv * 0.15)) else accent
        _draw_centered(d, w // 2, 272, _fmt_num(val, spec), _load_font(176, "impact"), num_col)
        if subtitle:
            d.rounded_rectangle([140, 412, w - 140, 488], radius=20, fill=(24, 34, 58), outline=accent, width=3)
            _draw_centered(d, w // 2, 450, subtitle, _load_font(34, "bold"), (255, 255, 255))
        return img

    if tpl == "progress_upgrade":
        img = Image.new("RGB", (w, h), (12, 18, 32))
        d = ImageDraw.Draw(img)
        d.rectangle([20, 20, w - 20, h - 20], outline=(56, 189, 248), width=5)
        _draw_centered(d, w // 2, 90, title, _load_font(44, "bold"), (248, 250, 252))
        sv = float(spec.get("start_val", 0))
        ev = float(spec.get("end_val", 100))
        val = sv + (ev - sv) * p_eased
        _draw_centered(d, w // 2, 225, _fmt_num(val, {**spec, "suffix": spec.get("suffix", "%")}), _load_font(128, "impact"), accent)
        bar_x0, bar_y0, bar_x1, bar_y1 = 90, 345, w - 90, 420
        d.rounded_rectangle([bar_x0, bar_y0, bar_x1, bar_y1], radius=22, fill=(30, 41, 59), outline=(148, 163, 184), width=3)
        fill_w = max(24, int((bar_x1 - bar_x0 - 12) * max(0.0, min(1.0, val / 100.0))))
        d.rounded_rectangle([bar_x0 + 6, bar_y0 + 6, bar_x0 + 6 + fill_w, bar_y1 - 6], radius=16, fill=accent)
        if subtitle:
            _draw_centered(d, w // 2, 475, subtitle, _load_font(32, "bold"), (148, 163, 184))
        return img

    if tpl == "task_manager":
        img = Image.new("RGB", (w, h), (24, 24, 28))
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, w, 64], fill=(38, 38, 44))
        d.text((28, 16), f"Task Manager  |  {title}", font=_load_font(28, "bold"), fill=(228, 228, 231))
        sv = float(spec.get("start_val", 1))
        ev = float(spec.get("end_val", 1))
        val = sv + (ev - sv) * p_eased
        stat_txt = _fmt_num(val, {**spec, "suffix": spec.get("suffix", "% Memory")})
        d.text((34, 88), stat_txt, font=_load_font(62, "bold"), fill=(56, 189, 248))
        gx0, gy0, gx1, gy1 = 34, 185, w - 34, h - 75
        d.rectangle([gx0, gy0, gx1, gy1], fill=(16, 20, 28), outline=(56, 189, 248), width=3)
        for x in range(gx0 + 60, gx1, 60):
            d.line([x, gy0, x, gy1], fill=(30, 46, 62), width=1)
        for y in range(gy0 + 50, gy1, 50):
            d.line([gx0, y, gx1, y], fill=(30, 46, 62), width=1)
        pts = []
        steps = 28
        for i in range(steps + 1):
            px = gx0 + int((gx1 - gx0) * (i / steps))
            frac = max(0.02, min(0.95, (val / 100.0) + 0.03 * math.sin(i * 0.7 + prog * 10.0)))
            py = gy1 - int((gy1 - gy0 - 20) * frac) - 6
            pts.append((px, py))
        if len(pts) > 1:
            d.line(pts, fill=(56, 189, 248), width=6)
        if subtitle:
            d.text((34, h - 55), subtitle, font=_load_font(26, "mono"), fill=(161, 161, 170))
        return img

    if tpl == "stadium_flipboard":
        img = Image.new("RGB", (w, h), (15, 23, 42))
        d = ImageDraw.Draw(img)
        d.rectangle([14, 14, w - 14, h - 14], outline=(234, 179, 8), width=8)
        _draw_centered(d, w // 2, 85, title, _load_font(44, "bold"), (250, 204, 21))
        sv = float(spec.get("start_val", 39999900000))
        ev = float(spec.get("end_val", 39999950620))
        val = sv + (ev - sv) * p_eased
        disp = _fmt_num(val, spec)
        box_n = min(14, max(4, len(disp)))
        disp = disp[:box_n]
        bw = min(62, (w - 90) // box_n - 6)
        start_x = (w - box_n * (bw + 6)) // 2
        f_digit = _load_font(max(32, int(bw * 0.95)), "mono")
        for idx, ch in enumerate(disp):
            bx0 = start_x + idx * (bw + 6)
            d.rounded_rectangle([bx0, 175, bx0 + bw, 355], radius=8, fill=(9, 12, 20), outline=(71, 85, 105), width=2)
            d.line([bx0 + 2, 265, bx0 + bw - 2, 265], fill=(30, 41, 59), width=3)
            _draw_centered(d, bx0 + bw // 2, 265, ch, f_digit, (248, 250, 252))
        if subtitle:
            _draw_centered(d, w // 2, 445, subtitle, _load_font(38, "bold"), (148, 163, 184))
        return img

    if tpl == "live_feed_wall":
        img = Image.new("RGB", (w, h), (9, 13, 22))
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, w, 86], fill=(17, 24, 39))
        d.ellipse([30, 28, 56, 54], fill=(34, 197, 94) if (frame_idx // 6) % 2 == 0 else (21, 128, 61))
        d.text((74, 20), title, font=_load_font(40, "bold"), fill=(248, 250, 252))
        rows = spec.get("rows") or [
            "#842910  VERIFIED   +0.42s",
            "#842911  ACTIVE     +0.18s",
            "#842912  PENDING    +0.04s",
            "#842913  SEALED     +0.91s",
            "#842914  LOCKED     +0.27s",
        ]
        shift = int(prog * 3)
        f_row = _load_font(30, "mono")
        for r_i in range(5):
            ry = 112 + r_i * 80
            txt = str(rows[(r_i + shift) % len(rows)])
            is_top = r_i == 0
            d.rounded_rectangle([28, ry, w - 28, ry + 64], radius=12, fill=(24, 38, 62) if is_top else (17, 25, 42), outline=accent if is_top else (51, 65, 85), width=3 if is_top else 1)
            d.text((50, ry + 16), txt[:36], font=f_row, fill=accent if is_top else (203, 213, 225))
        return img

    if tpl == "countdown_clock":
        img = Image.new("RGB", (w, h), (18, 8, 12))
        d = ImageDraw.Draw(img)
        d.rectangle([18, 18, w - 18, h - 18], outline=(239, 68, 68), width=8)
        _draw_centered(d, w // 2, 90, title, _load_font(42, "bold"), (252, 165, 165))
        sv = float(spec.get("start_val", 30))
        ev = float(spec.get("end_val", 0))
        rem = max(0, int(round(sv + (ev - sv) * prog)))
        mins, secs = divmod(rem, 60)
        colon = ":" if (frame_idx // 5) % 2 == 0 else " "
        txt = f"{mins:02d}{colon}{secs:02d}"
        _draw_centered(d, w // 2, 265, txt, _load_font(184, "mono"), (239, 68, 68) if rem <= 5 else (255, 255, 255))
        frac = max(0.0, min(1.0, (sv - rem) / max(1.0, abs(sv - ev))))
        d.rectangle([80, 415, w - 80, 455], fill=(45, 18, 24))
        d.rectangle([80, 415, 80 + int((w - 160) * (1.0 - frac)), 455], fill=(239, 68, 68))
        return img

    # desk_calendar
    img = Image.new("RGB", (w, h), (245, 243, 238))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, 130], fill=(220, 38, 38))
    for rx in (190, w // 2, w - 190):
        d.ellipse([rx - 18, 22, rx + 18, 58], fill=(30, 30, 36))
    _draw_centered(d, w // 2, 85, title[:18], _load_font(48, "bold"), (255, 255, 255))
    sv = float(spec.get("start_val", 1))
    ev = float(spec.get("end_val", 10))
    val = sv + (ev - sv) * p_eased
    big_txt = spec.get("year") if spec.get("year") and sv == ev else _fmt_num(val, spec)
    _draw_centered(d, w // 2, 315, big_txt, _load_font(138, "impact"), (17, 24, 39))
    if subtitle:
        _draw_centered(d, w // 2, 465, subtitle, _load_font(38, "bold"), (75, 85, 99))
    return img


def generate_screen_sequence(
    screen_spec: Dict[str, Any],
    out_dir: Path,
    num_frames: int,
    fps: int = 30,
    precheck_only: bool = False,
) -> Dict[str, Any]:
    """Generate PNG sequence (15fps stepped -> 30fps sequence) or single mid-frame for precheck."""
    out_dir.mkdir(parents=True, exist_ok=True)
    tpl = screen_spec["template"]
    aspect = 600.0 / 800.0 if tpl in ("hang_tag", "price_sign") else 960.0 / 540.0

    if precheck_only:
        p = out_dir / "frame_0001.png"
        img = _render_frame_pil(screen_spec, 0.55, max(1, num_frames // 2))
        img.save(p, format="PNG", optimize=False)
        return {
            "first_frame": str(p.resolve()),
            "frame_count": 1,
            "aspect": aspect,
            "template": tpl,
            "slot": screen_spec.get("slot", "bg_screen"),
        }

    step = 2  # Render unique frames at 15fps and copy pairs for 30fps sequence
    last_written: Optional[Path] = None
    for f in range(1, num_frames + 1):
        out_p = out_dir / f"frame_{f:04d}.png"
        if (f - 1) % step == 0 or last_written is None:
            prog = (f - 1) / max(1, num_frames - 1)
            img = _render_frame_pil(screen_spec, prog, f)
            img.save(out_p, format="PNG", optimize=False)
            last_written = out_p
        else:
            shutil.copyfile(last_written, out_p)

    return {
        "first_frame": str((out_dir / "frame_0001.png").resolve()),
        "frame_count": int(num_frames),
        "aspect": aspect,
        "template": tpl,
        "slot": screen_spec.get("slot", "bg_screen"),
    }
