#!/usr/bin/env python3
"""
Host-Python Pillow Generator for Animated Diegetic 3D Screens (zero bpy dependency).
v6.0 True Cinema & Semantic UI:
- Zero hardcoded YouTube Play logos or fake `5.2B` / `WIPED` text on non-YouTube themes.
- Automatic red/amber danger styling on negative titles (`STALLED`, `FROZEN`, `LOST`, `OFFLINE`, etc.).
- 17 animated templates including 4 new v6.0 templates:
  `status_alert`, `stock_crash_chart`, `phone_screen_ui` (640x1200 vertical), `system_grid_offline`.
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
    "video_grid_vanish",
    "system_grid_offline",
    "error_404_wall",
    "breaking_ticker",
    "timeline_wipe",
    "status_alert",
    "stock_crash_chart",
    "phone_screen_ui",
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


def _short_words(text: str, max_words: int = 3) -> str:
    parts = [p for p in str(text or "").strip().split() if p]
    return " ".join(parts[:max_words])


def _fit_font(
    draw: ImageDraw.ImageDraw,
    text: str,
    max_w: int,
    max_h: int,
    start_size: int,
    min_size: int = 20,
    kind: str = "impact",
) -> ImageFont.FreeTypeFont:
    """Shrink font cleanly until text fits strictly within (max_w, max_h) with zero overflow."""
    txt = str(text or " ")
    sz = int(start_size)
    while sz > int(min_size):
        fnt = _load_font(sz, kind)
        bbox = draw.textbbox((0, 0), txt, font=fnt)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        if tw <= max_w and th <= max_h:
            return fnt
        step = 6 if sz > 90 else (4 if sz > 44 else 2)
        sz = max(int(min_size), sz - step)
    return _load_font(int(min_size), kind)


def _draw_centered(
    draw: ImageDraw.ImageDraw,
    cx: int,
    cy: int,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: Tuple[int, int, int],
    stroke_width: int = 0,
    stroke_fill: Tuple[int, int, int] = (0, 0, 0),
) -> None:
    bbox = draw.textbbox((0, 0), text, font=font, stroke_width=stroke_width)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(
        (cx - tw // 2 - bbox[0], cy - th // 2 - bbox[1]),
        text,
        font=font,
        fill=fill,
        stroke_width=stroke_width,
        stroke_fill=stroke_fill,
    )


def _draw_fit_centered(
    draw: ImageDraw.ImageDraw,
    cx: int,
    cy: int,
    text: str,
    max_w: int,
    max_h: int,
    start_size: int,
    kind: str = "impact",
    fill: Tuple[int, int, int] = (255, 255, 255),
    min_size: int = 20,
    stroke_width: int = 0,
    stroke_fill: Tuple[int, int, int] = (0, 0, 0),
) -> None:
    fnt = _fit_font(draw, text, max_w, max_h, start_size, min_size=min_size, kind=kind)
    _draw_centered(draw, cx, cy, text, fnt, fill=fill, stroke_width=stroke_width, stroke_fill=stroke_fill)


_DAMAGE_WORDS = (
    "WIPED", "BROKEN", "ERASED", "LOST", "DELETED", "CRASH", "FAIL", "FAILED",
    "GONE", "BURN", "DROP", "DROPPED", "REMOVED", "STALLED", "FROZEN", "DOWN",
    "OFFLINE", "BLACKOUT", "DEAD", "DECLINED", "HALTED", "LOCKED", "NO CASH",
    "NO SIGNAL", "NO CARRIER", "OUT OF SERVICE", "FAILURE",
)


def _is_damage_screen(title: str, subtitle: str) -> bool:
    blob = f"{title} {subtitle}".upper()
    return any(k in blob for k in _DAMAGE_WORDS)


def _draw_vector_icon(
    d: ImageDraw.ImageDraw,
    kind: str,
    cx: int,
    cy: int,
    size: int,
    color: Tuple[int, int, int],
) -> None:
    r = size // 2
    lw = max(5, size // 11)
    if kind == "lock":
        d.arc([cx - int(r * 0.52), cy - r, cx + int(r * 0.52), cy + int(r * 0.1)], 180, 360, fill=color, width=lw)
        d.rounded_rectangle([cx - int(r * 0.72), cy - int(r * 0.25), cx + int(r * 0.72), cy + int(r * 0.85)], radius=14, fill=color)
        d.ellipse([cx - lw, cy + int(r * 0.12), cx + lw, cy + int(r * 0.12) + lw * 2], fill=(11, 16, 32))
    elif kind == "no_signal":
        for i in range(4):
            bw = max(8, size // 7)
            bx0 = cx - r + i * int(size * 0.26)
            bh = int(size * (0.28 + i * 0.18))
            d.rounded_rectangle([bx0, cy + r - bh, bx0 + bw, cy + r], radius=4, fill=(71, 85, 105))
        d.line([cx - r, cy + r - 6, cx + r, cy - r + 6], fill=color, width=lw + 2)
    elif kind == "no_cash":
        d.rounded_rectangle([cx - r, cy - int(r * 0.62), cx + r, cy + int(r * 0.62)], radius=12, outline=color, width=lw)
        _draw_fit_centered(d, cx, cy, "$0", int(size * 0.8), int(size * 0.65), int(size * 0.55), "impact", color, min_size=16)
        d.line([cx - r + 8, cy + int(r * 0.55), cx + r - 8, cy - int(r * 0.55)], fill=color, width=lw)
    elif kind == "alert":
        d.polygon([(cx, cy - r), (cx - r, cy + int(r * 0.8)), (cx + r, cy + int(r * 0.8))], outline=color, width=lw)
        d.line([cx, cy - int(r * 0.35), cx, cy + int(r * 0.28)], fill=color, width=lw)
        d.ellipse([cx - lw // 2, cy + int(r * 0.45), cx + lw // 2, cy + int(r * 0.45) + lw], fill=color)
    else:
        # Crisp crimson X-mark inside circle
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color, width=lw)
        off = int(r * 0.48)
        d.line([cx - off, cy - off, cx + off, cy + off], fill=color, width=lw + 2)
        d.line([cx + off, cy - off, cx - off, cy + off], fill=color, width=lw + 2)


def _infer_alert_icon(spec: Dict[str, Any], title: str, subtitle: str) -> str:
    explicit = str(spec.get("icon") or "").strip().lower()
    if explicit in ("x_mark", "lock", "no_signal", "no_cash", "alert"):
        return explicit
    blob = f"{title} {subtitle}".upper()
    if any(k in blob for k in ("FROZEN", "LOCKED", "BANK")):
        return "lock"
    if any(k in blob for k in ("GPS", "SIGNAL", "5G", "NETWORK", "CARRIER")):
        return "no_signal"
    if any(k in blob for k in ("CASH", "ATM", "MONEY")):
        return "no_cash"
    if "DECLINED" in blob or "DEAD" in blob or "OFFLINE" in blob:
        return "x_mark"
    return "alert"


def _render_frame_pil(spec: Dict[str, Any], prog: float, frame_idx: int) -> Image.Image:
    tpl = spec["template"]
    accent = _hex(spec.get("accent_color", "#FACC15"), (250, 204, 21))
    title = str(spec.get("title", "STATUS")).strip().upper()
    subtitle = str(spec.get("subtitle", "")).strip().upper()
    p_eased = _ease_out(min(1.0, prog / 0.65))
    is_dmg = _is_damage_screen(title, subtitle)

    bg_dark = (11, 16, 32)  # #0B1020
    bg_obs = (7, 11, 20)    # #070B14
    col_white = (255, 255, 255)
    col_yellow = (250, 204, 21)
    col_red = (239, 68, 68)
    col_amber = (245, 158, 11)
    col_cyan = (56, 189, 248)
    col_green = (34, 197, 94)

    if tpl == "phone_screen_ui":
        w, h = 640, 1200
    elif tpl in ("hang_tag", "price_sign"):
        w, h = 600, 800
    else:
        w, h = 960, 540

    if tpl == "phone_screen_ui":
        img = Image.new("RGB", (w, h), bg_obs)
        d = ImageDraw.Draw(img)
        # Subtle grid + modern smartphone top status bar
        for gy in range(80, h, 80):
            d.line([0, gy, w, gy], fill=(16, 24, 44), width=1)
        d.rectangle([0, 0, w, 92], fill=(12, 18, 34))
        _draw_fit_centered(d, 130, 52, "NO SERVICE", 210, 36, 26, "bold", col_red, min_size=16)
        _draw_fit_centered(d, w - 95, 52, "12:04", 120, 36, 26, "mono", col_white, min_size=16)

        icon_kind = _infer_alert_icon(spec, title, subtitle)
        card_border = col_red if is_dmg else col_cyan
        d.rounded_rectangle([38, 146, w - 38, 760], radius=34, fill=(15, 23, 42), outline=card_border, width=6)
        d.rounded_rectangle([38, 146, w - 38, 224], radius=24, fill=(127, 29, 29) if is_dmg else (14, 116, 144))
        _draw_fit_centered(d, w // 2, 185, "ALERT" if is_dmg else "LIVE STATUS", w - 120, 44, 34, "impact", col_white)

        _draw_vector_icon(d, icon_kind, w // 2, 340, 148, col_red if is_dmg else col_cyan)
        _draw_fit_centered(d, w // 2, 515, _short_words(title, 3), w - 110, 110, 74, "impact", col_white, stroke_width=3)
        if subtitle:
            pulse = (frame_idx // 5) % 2 == 0
            pill_bg = col_red if (is_dmg and pulse) else (30, 41, 59)
            pill_fg = col_white if (is_dmg and pulse) else col_yellow
            d.rounded_rectangle([72, 616, w - 72, 718], radius=22, fill=pill_bg, outline=col_red if is_dmg else col_yellow, width=4)
            _draw_fit_centered(d, w // 2, 667, _short_words(subtitle, 3), w - 170, 62, 46, "impact", pill_fg)

        rows = spec.get("rows") or (["GPS TIMING: LOST", "AUTH SERVER: OFFLINE"] if is_dmg else ["STATUS: ACTIVE", "NETWORK: OK"])
        for ri, rtxt in enumerate(rows[:2]):
            ry0 = 812 + ri * 136
            d.rounded_rectangle([42, ry0, w - 42, ry0 + 106], radius=20, fill=(17, 24, 39), outline=(51, 65, 85), width=3)
            d.ellipse([68, ry0 + 38, 98, ry0 + 68], fill=col_red if is_dmg else col_green)
            _draw_fit_centered(d, w // 2 + 20, ry0 + 53, _short_words(str(rtxt).upper(), 4), w - 160, 52, 34, "mono", col_white)
        return img

    if tpl == "status_alert":
        img = Image.new("RGB", (w, h), bg_obs)
        d = ImageDraw.Draw(img)
        for gx in range(0, w, 64):
            d.line([gx, 0, gx, h], fill=(15, 22, 40), width=1)
        for gy in range(0, h, 64):
            d.line([0, gy, w, gy], fill=(15, 22, 40), width=1)
        pulse = (frame_idx // 4) % 2 == 0
        border_c = col_red if (is_dmg or "DECLINED" in title) else accent
        d.rectangle([12, 12, w - 12, h - 12], outline=border_c, width=10)
        icon_kind = _infer_alert_icon(spec, title, subtitle)
        _draw_vector_icon(d, icon_kind, w // 2, 118, 124, border_c)
        _draw_fit_centered(d, w // 2, 278, _short_words(title, 3), w - 80, 145, 118, "impact", col_white, stroke_width=4, stroke_fill=(0, 0, 0))
        sub_txt = _short_words(subtitle or "SYSTEM OFFLINE", 3)
        d.rounded_rectangle([120, 392, w - 120, 488], radius=18, fill=border_c if pulse else (26, 20, 32), outline=border_c, width=5)
        _draw_fit_centered(d, w // 2, 440, sub_txt, w - 280, 68, 52, "impact", bg_obs if pulse else col_white)
        return img

    if tpl == "stock_crash_chart":
        img = Image.new("RGB", (w, h), bg_dark)
        d = ImageDraw.Draw(img)
        d.rectangle([10, 10, w - 10, h - 10], outline=col_red, width=8)
        d.rectangle([14, 14, w - 14, 92], fill=(22, 26, 46))
        _draw_fit_centered(d, w // 2, 53, _short_words(title, 3), w - 80, 62, 50, "impact", col_white)
        gx0, gy0, gx1, gy1 = 52, 120, w - 52, h - 42
        d.rectangle([gx0, gy0, gx1, gy1], fill=(10, 15, 28), outline=(51, 65, 85), width=3)
        for x in range(gx0 + 95, gx1, 95):
            d.line([x, gy0, x, gy1], fill=(24, 34, 58), width=1)
        for y in range(gy0 + 68, gy1, 68):
            d.line([gx0, y, gx1, y], fill=(24, 34, 58), width=1)

        # Stepped downward crash trajectory from top-left to bottom-right
        raw_fracs = [
            (0.00, 0.14), (0.14, 0.12), (0.24, 0.24), (0.36, 0.21),
            (0.48, 0.48), (0.58, 0.44), (0.72, 0.78), (0.85, 0.84), (1.00, 0.92),
        ]
        reveal_u = max(0.06, min(1.0, prog / 0.78))
        pts: List[Tuple[int, int]] = []
        for fx, fy in raw_fracs:
            if fx <= reveal_u:
                pts.append((gx0 + 24 + int((gx1 - gx0 - 48) * fx), gy0 + 24 + int((gy1 - gy0 - 48) * fy)))
            else:
                if pts:
                    prev_fx, prev_fy = raw_fracs[len(pts) - 1]
                    seg_t = (reveal_u - prev_fx) / max(1e-4, fx - prev_fx)
                    iy = prev_fy + (fy - prev_fy) * seg_t
                    pts.append((gx0 + 24 + int((gx1 - gx0 - 48) * reveal_u), gy0 + 24 + int((gy1 - gy0 - 48) * iy)))
                break
        if len(pts) >= 2:
            d.line(pts, fill=col_red, width=10)
            lx, ly = pts[-1]
            d.ellipse([lx - 13, ly - 13, lx + 13, ly + 13], fill=col_yellow, outline=col_red, width=4)

        if prog >= 0.45:
            pulse = (frame_idx // 4) % 2 == 0
            stamp = _short_words(subtitle or "TRADING HALTED", 3)
            d.rounded_rectangle([240, 185, w - 240, 295], radius=16, fill=(127, 29, 29) if pulse else (30, 18, 28), outline=col_yellow if pulse else col_red, width=6)
            _draw_fit_centered(d, w // 2, 240, stamp, w - 520, 74, 58, "impact", col_white)
        return img

    if tpl == "hang_tag":
        img = Image.new("RGB", (w, h), (244, 232, 198))
        d = ImageDraw.Draw(img)
        d.rectangle([12, 12, w - 12, h - 12], outline=(18, 20, 26), width=12)
        d.ellipse([w // 2 - 34, 34, w // 2 + 34, 102], fill=(42, 42, 48), outline=(18, 20, 26), width=8)
        year_txt = str(spec.get("year") or _short_words(title, 2))
        _draw_fit_centered(d, w // 2, 225, year_txt, w - 64, 175, 164, "impact", (18, 20, 26))
        d.line([48, 336, w - 48, 336], fill=(18, 20, 26), width=7)
        sv = float(spec.get("start_val", 0))
        ev = float(spec.get("end_val", 1000000))
        val = sv + (ev - sv) * p_eased if sv != ev else ev
        num_txt = _fmt_num(val, spec)
        _draw_fit_centered(d, w // 2, 455, _short_words(subtitle or "UNDER", 3), w - 64, 96, 78, "bold", (185, 28, 28))
        _draw_fit_centered(d, w // 2, 610, num_txt, w - 56, 150, 118, "impact", (18, 20, 26))
        return img

    if tpl == "price_sign":
        img = Image.new("RGB", (w, h), (250, 250, 249))
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, w, 134], fill=(220, 38, 38))
        _draw_fit_centered(d, w // 2, 67, _short_words(title, 3), w - 48, 96, 68, "impact", col_white)
        d.rectangle([10, 10, w - 10, h - 10], outline=(17, 24, 39), width=10)
        sv = float(spec.get("start_val", 100))
        ev = float(spec.get("end_val", 200))
        old_txt = f"${int(sv):,}"
        new_txt = f"${int(ev):,}"
        _draw_fit_centered(d, w // 2, 245, old_txt, w - 72, 110, 96, "bold", (107, 114, 128))
        if prog > 0.22:
            strike_p = min(1.0, (prog - 0.22) / 0.22)
            x0, x1 = 110, int(110 + (w - 220) * strike_p)
            d.line([x0, 255, x1, 232], fill=(220, 38, 38), width=16)
        scale_in = ev if prog >= 0.35 else sv
        col_new = (220, 38, 38) if prog >= 0.35 else (17, 24, 39)
        disp_new = f"${int(scale_in):,}" if sv != ev else new_txt
        _draw_fit_centered(d, w // 2, 435, disp_new, w - 56, 190, 168, "impact", col_new)
        if subtitle:
            d.rectangle([28, 595, w - 28, 705], fill=(17, 24, 39))
            _draw_fit_centered(d, w // 2, 650, _short_words(subtitle, 3), w - 72, 82, 50, "bold", col_yellow)
        return img

    if tpl == "counter_hero":
        img = Image.new("RGB", (w, h), bg_dark)
        d = ImageDraw.Draw(img)
        for gx in range(0, w, 64):
            d.line([gx, 0, gx, h], fill=(18, 26, 48), width=1)
        for gy in range(0, h, 64):
            d.line([0, gy, w, gy], fill=(18, 26, 48), width=1)
        border_c = col_red if is_dmg else accent
        d.rectangle([12, 12, w - 12, h - 12], outline=border_c, width=8)
        _draw_fit_centered(d, w // 2, 82, _short_words(title, 3), w - 64, 78, 60, "bold", col_white)
        sv = float(spec.get("start_val", 812))
        ev = float(spec.get("end_val", 0))
        val = sv + (ev - sv) * p_eased
        num_col = col_red if (is_dmg or (ev < sv and val <= max(1.0, sv * 0.25))) else col_yellow
        _draw_fit_centered(d, w // 2, 268, _fmt_num(val, spec), w - 56, 245, 224, "impact", num_col, stroke_width=4, stroke_fill=(0, 0, 0))
        if subtitle:
            d.rounded_rectangle([90, 412, w - 90, 494], radius=18, fill=(22, 34, 62), outline=border_c, width=4)
            _draw_fit_centered(d, w // 2, 453, _short_words(subtitle, 3), w - 210, 62, 46, "bold", col_white)
        return img

    if tpl == "progress_upgrade":
        img = Image.new("RGB", (w, h), bg_dark)
        d = ImageDraw.Draw(img)
        border_c = col_red if is_dmg else accent
        d.rectangle([12, 12, w - 12, h - 12], outline=border_c, width=8)
        _draw_fit_centered(d, w // 2, 78, _short_words(title, 3), w - 64, 78, 58, "bold", col_white)
        sv = float(spec.get("start_val", 0))
        ev = float(spec.get("end_val", 100))
        val = sv + (ev - sv) * p_eased
        val_col = col_red if is_dmg else col_yellow
        _draw_fit_centered(
            d, w // 2, 222,
            _fmt_num(val, {**spec, "suffix": spec.get("suffix", "%")}),
            w - 64, 190, 168, "impact", val_col,
        )
        bar_x0, bar_y0, bar_x1, bar_y1 = 60, 340, w - 60, 422
        d.rounded_rectangle([bar_x0, bar_y0, bar_x1, bar_y1], radius=22, fill=(24, 34, 58), outline=col_white, width=4)
        fill_w = max(24, int((bar_x1 - bar_x0 - 12) * max(0.0, min(1.0, val / 100.0))))
        # NEVER green on negative/stalled/failed titles!
        bar_col = col_red if is_dmg else (col_green if ev > sv else col_amber)
        d.rounded_rectangle([bar_x0 + 6, bar_y0 + 6, bar_x0 + 6 + fill_w, bar_y1 - 6], radius=16, fill=bar_col)
        if subtitle:
            _draw_fit_centered(d, w // 2, 476, _short_words(subtitle, 3), w - 72, 56, 42, "bold", col_white)
        return img

    if tpl == "task_manager":
        img = Image.new("RGB", (w, h), bg_dark)
        d = ImageDraw.Draw(img)
        d.rectangle([10, 10, w - 10, h - 10], outline=(56, 189, 248), width=6)
        d.rectangle([14, 14, w - 14, 78], fill=(22, 34, 58))
        _draw_fit_centered(d, w // 2, 46, _short_words(title, 3), w - 64, 52, 40, "bold", col_white)
        sv = float(spec.get("start_val", 1))
        ev = float(spec.get("end_val", 1))
        val = sv + (ev - sv) * p_eased
        stat_txt = _fmt_num(val, {**spec, "suffix": spec.get("suffix", "%")})
        _draw_fit_centered(d, w // 2, 134, stat_txt, w - 80, 96, 86, "impact", col_yellow)
        gx0, gy0, gx1, gy1 = 38, 198, w - 38, h - 76
        d.rectangle([gx0, gy0, gx1, gy1], fill=(14, 22, 42), outline=(56, 189, 248), width=4)
        for x in range(gx0 + 75, gx1, 75):
            d.line([x, gy0, x, gy1], fill=(28, 44, 72), width=1)
        for y in range(gy0 + 55, gy1, 55):
            d.line([gx0, y, gx1, y], fill=(28, 44, 72), width=1)
        pts = []
        steps = 28
        for i in range(steps + 1):
            px = gx0 + int((gx1 - gx0) * (i / steps))
            frac = max(0.04, min(0.95, (val / 100.0) + 0.03 * math.sin(i * 0.7 + prog * 10.0)))
            py = gy1 - int((gy1 - gy0 - 18) * frac) - 6
            pts.append((px, py))
        if len(pts) > 1:
            d.line(pts, fill=col_yellow, width=7)
        if subtitle:
            _draw_fit_centered(d, w // 2, h - 42, _short_words(subtitle, 3), w - 80, 44, 34, "bold", col_white)
        return img

    if tpl == "stadium_flipboard":
        img = Image.new("RGB", (w, h), bg_dark)
        d = ImageDraw.Draw(img)
        d.rectangle([12, 12, w - 12, h - 12], outline=col_yellow, width=8)
        _draw_fit_centered(d, w // 2, 82, _short_words(title, 3), w - 64, 74, 56, "bold", col_yellow)
        sv = float(spec.get("start_val", 39999900000))
        ev = float(spec.get("end_val", 39999950620))
        val = sv + (ev - sv) * p_eased
        disp = _fmt_num(val, spec)
        box_n = min(13, max(4, len(disp)))
        disp = disp[:box_n]
        bw = min(70, (w - 72) // box_n - 6)
        start_x = (w - box_n * (bw + 6)) // 2
        f_digit = _load_font(max(36, int(bw * 1.05)), "mono")
        for idx, ch in enumerate(disp):
            bx0 = start_x + idx * (bw + 6)
            d.rounded_rectangle([bx0, 165, bx0 + bw, 365], radius=10, fill=(18, 26, 48), outline=(148, 163, 184), width=3)
            d.line([bx0 + 2, 265, bx0 + bw - 2, 265], fill=(38, 52, 82), width=3)
            _draw_centered(d, bx0 + bw // 2, 265, ch, f_digit, col_white)
        if subtitle:
            _draw_fit_centered(d, w // 2, 448, _short_words(subtitle, 3), w - 72, 68, 50, "bold", col_white)
        return img

    if tpl == "live_feed_wall":
        img = Image.new("RGB", (w, h), bg_dark)
        d = ImageDraw.Draw(img)
        d.rectangle([10, 10, w - 10, h - 10], outline=accent, width=6)
        d.rectangle([14, 14, w - 14, 96], fill=(22, 34, 58))
        d.ellipse([32, 36, 68, 72], fill=col_red if (frame_idx // 5) % 2 == 0 else col_green)
        _draw_fit_centered(d, w // 2 + 18, 55, _short_words(title, 3), w - 130, 62, 52, "bold", col_white)
        rows = spec.get("rows") or [
            "NODE 01    OFFLINE",
            "LINK       DROPPED",
            "BACKUP     STALLED",
            "SYNC       FAILED",
        ]
        shift = int(prog * 2)
        for r_i in range(4):
            ry = 116 + r_i * 102
            txt = _short_words(str(rows[(r_i + shift) % len(rows)]), 4)
            is_top = r_i == 0
            d.rounded_rectangle(
                [26, ry, w - 26, ry + 84],
                radius=14,
                fill=(30, 44, 74) if is_top else (18, 27, 48),
                outline=col_yellow if is_top else (71, 85, 105),
                width=4 if is_top else 2,
            )
            _draw_fit_centered(d, w // 2, ry + 42, txt, w - 90, 58, 44, "mono", col_yellow if is_top else col_white)
        return img

    if tpl == "countdown_clock":
        img = Image.new("RGB", (w, h), bg_dark)
        d = ImageDraw.Draw(img)
        d.rectangle([12, 12, w - 12, h - 12], outline=col_red, width=10)
        _draw_fit_centered(d, w // 2, 82, _short_words(title, 3), w - 64, 74, 56, "bold", col_yellow)
        sv = float(spec.get("start_val", 30))
        ev = float(spec.get("end_val", 0))
        rem = max(0, int(round(sv + (ev - sv) * prog)))
        mins, secs = divmod(rem, 60)
        colon = ":" if (frame_idx // 5) % 2 == 0 else " "
        txt = f"{mins:02d}{colon}{secs:02d}"
        _draw_fit_centered(d, w // 2, 264, txt, w - 64, 240, 224, "mono", col_red if rem <= 5 else col_white)
        frac = max(0.0, min(1.0, (sv - rem) / max(1.0, abs(sv - ev))))
        d.rectangle([58, 420, w - 58, 472], fill=(45, 18, 28), outline=col_white, width=3)
        d.rectangle([62, 424, 62 + max(16, int((w - 124) * (1.0 - frac))), 468], fill=col_red)
        return img

    if tpl in ("video_grid_vanish", "system_grid_offline"):
        theme = str(spec.get("theme") or ("youtube" if "YOUTUBE" in title else "generic")).strip().lower()
        is_yt = (tpl == "video_grid_vanish" and theme == "youtube")
        img = Image.new("RGB", (w, h), bg_dark)
        d = ImageDraw.Draw(img)
        d.rectangle([10, 10, w - 10, h - 10], outline=col_red, width=8)
        d.rectangle([14, 14, w - 14, 108], fill=(22, 28, 48))

        if is_yt:
            d.rounded_rectangle([32, 32, 102, 86], radius=14, fill=col_red)
            d.polygon([(58, 44), (58, 74), (82, 59)], fill=col_white)
        else:
            # Clean non-YouTube technical status badge (signal/node grid icon)
            d.rounded_rectangle([32, 32, 98, 88], radius=12, fill=(30, 41, 59), outline=col_red, width=4)
            d.ellipse([50, 46, 80, 76], fill=col_red)

        del_count = min(6, int(prog * 6.5))
        if spec.get("counter_label"):
            count_txt = str(spec["counter_label"]).strip().upper()
        elif not is_yt:
            count_txt = f"{del_count} / 6 DOWN"
        else:
            sv = float(spec.get("start_val", 14.8))
            ev = float(spec.get("end_val", 2.1))
            val = sv + (ev - sv) * p_eased
            count_txt = _fmt_num(val, {**spec, "suffix": spec.get("suffix", "B")})

        _draw_fit_centered(d, 355, 61, _short_words(title, 3), 450, 62, 48, "impact", col_white)
        d.rounded_rectangle([600, 24, w - 28, 96], radius=12, fill=(38, 14, 24), outline=col_red, width=4)
        _draw_fit_centered(d, (600 + w - 28) // 2, 60, count_txt, w - 648, 56, 46, "impact", col_yellow)

        card_labels = spec.get("tiles") or spec.get("rows") or (
            ["CLIP #1", "CLIP #2", "CLIP #3", "CLIP #4", "CLIP #5", "CLIP #6"]
            if is_yt
            else ["NODE 1", "NODE 2", "NODE 3", "NODE 4", "NODE 5", "NODE 6"]
        )
        stamp_txt = str(spec.get("stamp_text") or ("DELETED" if is_yt else "OFFLINE")).strip().upper()
        cols, rows_n = 3, 2
        pad_x, pad_y = 26, 20
        cw = (w - 56 - (cols - 1) * pad_x) // cols
        ch = (h - 134 - pad_y) // rows_n
        inner_pad_w = int(cw * 0.78)
        for idx in range(6):
            r, c = divmod(idx, cols)
            x0 = 28 + c * (cw + pad_x)
            y0 = 124 + r * (ch + pad_y)
            x1, y1 = x0 + cw, y0 + ch
            is_del = idx < del_count
            card_bg = (30, 34, 48) if is_del else (18, 36, 56)
            d.rounded_rectangle([x0, y0, x1, y1], radius=14, fill=card_bg, outline=col_red if is_del else col_green, width=5 if is_del else 3)
            raw_lbl = str(card_labels[idx % len(card_labels)]).strip().upper()[:12]
            if is_del:
                d.line([x0 + 16, y0 + 16, x1 - 16, y1 - 16], fill=(127, 29, 29), width=5)
                d.line([x1 - 16, y0 + 16, x0 + 16, y1 - 16], fill=(127, 29, 29), width=5)
                d.rounded_rectangle([x0 + 18, y0 + ch // 2 - 32, x1 - 18, y0 + ch // 2 + 32], radius=8, fill=col_red, outline=col_white, width=3)
                _draw_fit_centered(d, x0 + cw // 2, y0 + ch // 2, stamp_txt, int(cw * 0.74), 48, 38, "impact", col_white, min_size=16)
            else:
                if is_yt:
                    d.ellipse([x0 + cw // 2 - 26, y0 + 22, x0 + cw // 2 + 26, y0 + 74], fill=(11, 16, 32))
                    d.polygon([(x0 + cw // 2 - 8, y0 + 34), (x0 + cw // 2 - 8, y0 + 62), (x0 + cw // 2 + 16, y0 + 48)], fill=col_white)
                else:
                    # Clean green ONLINE status indicator dot + label (zero Play buttons!)
                    d.ellipse([x0 + cw // 2 - 18, y0 + 24, x0 + cw // 2 + 18, y0 + 60], fill=col_green)
                    _draw_fit_centered(d, x0 + cw // 2, y0 + 82, "ONLINE", int(cw * 0.65), 26, 22, "mono", col_green, min_size=14)
                d.rectangle([x0 + 8, y1 - 54, x1 - 8, y1 - 8], fill=(11, 16, 32))
                _draw_fit_centered(d, x0 + cw // 2, y1 - 31, raw_lbl, inner_pad_w, 36, 30, "bold", col_white, min_size=16)
        return img

    if tpl == "error_404_wall":
        img = Image.new("RGB", (w, h), bg_dark)
        d = ImageDraw.Draw(img)
        pulse = (frame_idx // 4) % 2 == 0
        border_col = col_red if pulse else col_yellow
        d.rectangle([12, 12, w - 12, h - 12], outline=border_col, width=10)
        d.rectangle([16, 16, w - 16, 108], fill=(153, 27, 27))
        badge_hdr = str(spec.get("badge_text") or ("404  CRITICAL ERROR" if "404" in title else "SYSTEM ERROR")).strip().upper()
        _draw_fit_centered(d, w // 2, 62, badge_hdr, w - 64, 68, 56, "impact", col_white)
        _draw_fit_centered(d, w // 2, 224, _short_words(title, 3), w - 64, 138, 124, "impact", col_red, stroke_width=4, stroke_fill=(0, 0, 0))
        pct = min(100, max(0, int(round(prog * 100))))
        bx0, by0, bx1, by1 = 68, 326, w - 68, 398
        d.rounded_rectangle([bx0, by0, bx1, by1], radius=16, fill=(30, 18, 24), outline=col_white, width=4)
        fw = max(24, int((bx1 - bx0 - 10) * max(0.05, prog)))
        d.rounded_rectangle([bx0 + 5, by0 + 5, bx0 + 5 + fw, by1 - 5], radius=12, fill=col_red)
        bar_lbl = str(spec.get("bar_label") or ("WIPED" if "WIPED" in title else "OFFLINE")).strip().upper()
        _draw_fit_centered(d, w // 2, 362, f"{pct}% {bar_lbl}", bx1 - bx0 - 40, 52, 42, "impact", col_white)
        pill_txt = _short_words(subtitle or "SYSTEM OFFLINE", 3)
        d.rounded_rectangle([120, 426, w - 120, 500], radius=16, fill=col_yellow if pulse else (38, 24, 34), outline=col_yellow, width=4)
        _draw_fit_centered(d, w // 2, 463, pill_txt, w - 270, 56, 46, "impact", bg_dark if pulse else col_yellow)
        return img

    if tpl == "breaking_ticker":
        img = Image.new("RGB", (w, h), bg_dark)
        d = ImageDraw.Draw(img)
        d.rectangle([12, 12, w - 12, h - 12], outline=col_red, width=8)
        d.rectangle([14, 14, w - 14, 108], fill=(220, 38, 38))
        dot_col = col_yellow if (frame_idx // 4) % 2 == 0 else col_white
        d.ellipse([36, 40, 74, 78], fill=dot_col)
        badge_txt = _short_words(subtitle or "BREAKING NEWS", 3)
        _draw_fit_centered(d, w // 2 + 18, 61, badge_txt, w - 140, 70, 56, "impact", col_white)
        _draw_fit_centered(d, w // 2, 204, _short_words(title, 4), w - 64, 118, 102, "impact", col_white, stroke_width=3, stroke_fill=(0, 0, 0))
        sv = float(spec.get("start_val", 100))
        ev = float(spec.get("end_val", 12))
        val = sv + (ev - sv) * p_eased
        falling = ev < sv
        arrow = "▼ " if falling else "▲ "
        stat_col = col_red if (falling or is_dmg) else col_yellow
        d.rounded_rectangle([54, 290, w - 54, 494], radius=20, fill=(20, 26, 46), outline=stat_col, width=5)
        _draw_fit_centered(d, w // 2, 392, arrow + _fmt_num(val, spec), w - 140, 175, 162, "impact", stat_col)
        return img

    if tpl == "timeline_wipe":
        img = Image.new("RGBA", (w, h), (*bg_dark, 255))
        d = ImageDraw.Draw(img)
        d.rectangle([12, 12, w - 12, h - 12], outline=col_yellow, width=8)
        _draw_fit_centered(d, w // 2, 72, _short_words(title, 3), w - 64, 74, 58, "impact", col_white)
        yrs = [str(x).strip().upper() for x in (spec.get("rows") or []) if str(x).strip()]
        y0_lbl = yrs[0] if len(yrs) >= 1 else "2005"
        ym_lbl = yrs[1] if len(yrs) >= 2 else "2021"
        y1_lbl = yrs[2] if len(yrs) >= 3 else "2026"

        bx0, by0, bx1, by1 = 54, 175, w - 54, 315
        split_x = bx0 + int((bx1 - bx0) * 0.68)
        wipe_x = bx0 + int((split_x - bx0) * min(1.0, prog / 0.72))

        d.rounded_rectangle([bx0, by0, split_x - 8, by1], radius=16, fill=(44, 18, 28, 255), outline=col_red, width=5)
        hatch = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        hd = ImageDraw.Draw(hatch)
        if wipe_x > bx0 + 12:
            hd.rounded_rectangle([bx0 + 4, by0 + 4, wipe_x, by1 - 4], radius=12, fill=(185, 28, 28, 150))
            for sx in range(bx0 + 24, wipe_x - 10, 44):
                hd.line([sx, by0 + 12, sx - 26, by1 - 12], fill=(252, 165, 165, 90), width=6)
        img = Image.alpha_composite(img, hatch)
        d = ImageDraw.Draw(img)
        _draw_fit_centered(
            d, (bx0 + split_x) // 2, (by0 + by1) // 2,
            f"{y0_lbl} — {ym_lbl}", split_x - bx0 - 40, 82, 64, "impact",
            col_white, stroke_width=5, stroke_fill=(0, 0, 0),
        )

        d.rounded_rectangle([split_x + 8, by0, bx1, by1], radius=16, fill=(14, 54, 38, 255), outline=col_green, width=5)
        _draw_fit_centered(d, (split_x + bx1) // 2, (by0 + by1) // 2, f"{ym_lbl}—{y1_lbl}", bx1 - split_x - 28, 70, 52, "impact", col_yellow)

        pill = _short_words(subtitle or f"ONLY {ym_lbl}-{y1_lbl} LEFT", 3)
        d.rounded_rectangle([96, 368, w - 96, 476], radius=18, fill=col_red, outline=col_white, width=4)
        _draw_fit_centered(d, w // 2, 422, pill, w - 230, 74, 58, "impact", col_white)
        return img.convert("RGB")

    # desk_calendar
    img = Image.new("RGB", (w, h), (245, 243, 238))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, 128], fill=(220, 38, 38))
    for rx in (170, w // 2, w - 170):
        d.ellipse([rx - 18, 20, rx + 18, 56], fill=(24, 24, 30))
    _draw_fit_centered(d, w // 2, 84, _short_words(title, 3), w - 64, 70, 56, "bold", col_white)
    sv = float(spec.get("start_val", 1))
    ev = float(spec.get("end_val", 10))
    val = sv + (ev - sv) * p_eased
    big_txt = str(spec.get("year")) if spec.get("year") and sv == ev else _fmt_num(val, spec)
    _draw_fit_centered(d, w // 2, 306, big_txt, w - 64, 210, 188, "impact", (17, 24, 39))
    if subtitle:
        _draw_fit_centered(d, w // 2, 464, _short_words(subtitle, 3), w - 72, 64, 48, "bold", (185, 28, 28))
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
    if tpl == "phone_screen_ui":
        aspect = 640.0 / 1200.0
    elif tpl in ("hang_tag", "price_sign"):
        aspect = 600.0 / 800.0
    else:
        aspect = 960.0 / 540.0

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

    step = 2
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
