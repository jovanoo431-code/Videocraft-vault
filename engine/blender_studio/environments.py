#!/usr/bin/env python3
"""
10 Rich Modular 3D Environments with Calibrated Semantic Stage Anchors (`slots` + `cam_views`)
and 5 `lighting_mood` presets (v6.0 True Cinema & Viral Retention Engine).
- Includes 3 new cinema/macro sets: `space_orbit`, `street_traffic`, `macro_device`.
- Animated `env_fx`: `satellites_fail` (cyan->crimson orbital failure) and `blackout_wave` (top-left->bottom-right window darkout).
- Calibrated 3-stop sky gradients on exteriors (zero white horizon blow-out under Standard color management).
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
    from .blender_env import ensure_node_tree, set_keyframe_interpolation, set_material_blended
    from .diorama_world import DIORAMA_ENV_CATALOG, build_diorama_environment, setup_diorama_world_and_lights
    from .materials import add_ink_outline, hex_to_linear_rgba, make_image_sequence_material, make_material
    from .props_and_fx import try_import_glb
else:
    from .diorama_world import DIORAMA_ENV_CATALOG


LIGHTING_MOODS: Dict[str, Dict[str, Any]] = {
    "bright_day": {
        "sky_top": "#1D4ED8",
        "sky_mid": "#3B82F6",
        "sky_horizon": "#93C5FD",
        "sun_energy": 3.8,
        "sun_color": "#FFF6E5",
        "sun_rot_deg": (46, 12, -32),
        "sun_elev_deg": 30.0,
        "fill_energy": 95.0,
        "fill_color": "#DBEAFE",
        "rim_energy": 250.0,
        "rim_color": "#FCD34D",
        "world_strength": 0.54,
        "physical_sky": False,
    },
    "dramatic_lab": {
        "sky_top": "#091326",
        "sky_mid": "#101E3A",
        "sky_horizon": "#172B52",
        "sun_energy": 3.0,
        "sun_color": "#F0F9FF",
        "sun_rot_deg": (50, -18, -32),
        "sun_elev_deg": 24.0,
        "fill_energy": 145.0,
        "fill_color": "#93C5FD",
        "rim_energy": 280.0,
        "rim_color": "#38BDF8",
        "world_strength": 0.58,
        "physical_sky": False,
    },
    "moody_overcast": {
        "sky_top": "#1E293B",
        "sky_mid": "#334155",
        "sky_horizon": "#64748B",
        "sun_energy": 2.4,
        "sun_color": "#FDE68A",
        "sun_rot_deg": (54, 8, -24),
        "sun_elev_deg": 18.0,
        "fill_energy": 95.0,
        "fill_color": "#BAE6FD",
        "rim_energy": 240.0,
        "rim_color": "#FBBF24",
        "world_strength": 0.52,
        "physical_sky": False,
    },
    "neon_hype": {
        "sky_top": "#130724",
        "sky_mid": "#1E0B3B",
        "sky_horizon": "#2E1065",
        "sun_energy": 2.8,
        "sun_color": "#F5D0FE",
        "sun_rot_deg": (44, 18, -38),
        "sun_elev_deg": 12.0,
        "fill_energy": 115.0,
        "fill_color": "#D946EF",
        "rim_energy": 285.0,
        "rim_color": "#22D3EE",
        "world_strength": 0.56,
        "physical_sky": False,
    },
    "cold_freeze": {
        "sky_top": "#082036",
        "sky_mid": "#1E40AF",
        "sky_horizon": "#60A5FA",
        "sun_energy": 3.2,
        "sun_color": "#E0F7FF",
        "sun_rot_deg": (50, -15, -28),
        "sun_elev_deg": 28.0,
        "fill_energy": 115.0,
        "fill_color": "#7DD3FC",
        "rim_energy": 260.0,
        "rim_color": "#38BDF8",
        "world_strength": 0.56,
        "physical_sky": False,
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
            "closeup_reaction": {"loc": [1.05, 1.38, 1.28], "target": [-0.36, 0.42, 1.24], "lens": 36.0},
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
    "space_orbit": {
        "outdoor": False,
        "slots": {
            "center_hero": {"loc": [0.0, -1.25, 0.0], "rot_z_deg": 0.0},
            "bg_screen": {"loc": [0.0, 1.85, 2.85], "rot_z_deg": 0.0, "scale": 2.15},
            "hero_prop": {"loc": [0.0, 1.40, 0.65], "rot_z_deg": 0.0},
        },
        "cam_views": {
            "orbit_wide": {"loc": [0.0, -6.40, 1.85], "target": [0.0, 0.85, 0.95], "lens": 32.0},
            "orbit_closeup": {"loc": [1.45, -3.95, 1.75], "target": [0.0, 0.95, 1.05], "lens": 40.0},
            "hero_med": {"loc": [0.0, -5.40, 1.55], "target": [0.0, 0.85, 0.95], "lens": 34.0},
            "wide_establish": {"loc": [0.0, -6.60, 1.95], "target": [0.0, 0.85, 0.95], "lens": 32.0},
            "drone_high": {"loc": [-1.65, -5.60, 3.35], "target": [0.0, 1.15, 0.95], "lens": 33.0},
            "low_dramatic": {"loc": [0.35, -4.85, 0.25], "target": [0.0, 1.10, 1.15], "lens": 34.0},
            "screen_closeup": {"loc": [0.0, -1.95, 2.85], "target": [0.0, 1.85, 2.85], "lens": 30.0},
            "closeup_reaction": {"loc": [0.38, -3.15, 1.48], "target": [0.0, -1.25, 1.32], "lens": 42.0},
            "two_shot": {"loc": [0.0, -5.20, 1.55], "target": [0.0, 0.85, 0.95], "lens": 33.0},
            "over_shoulder": {"loc": [-1.25, -4.15, 1.65], "target": [0.0, 1.10, 0.95], "lens": 36.0},
        },
    },
    "street_traffic": {
        "outdoor": True,
        "slots": {
            "center_hero": {"loc": [0.0, -0.55, 0.0], "rot_z_deg": 0.0},
            "left_actor": {"loc": [-0.72, -0.40, 0.0], "rot_z_deg": -18.0},
            "right_actor": {"loc": [0.72, -0.40, 0.0], "rot_z_deg": 18.0},
            "bg_screen": {"loc": [0.0, 3.15, 2.85], "rot_z_deg": 0.0, "scale": 2.35},
            "hero_prop": {"loc": [0.0, 1.85, 0.0], "rot_z_deg": 0.0},
        },
        "cam_views": {
            **_DEFAULT_CAMS,
            "hero_med": {"loc": [0.0, -4.10, 1.38], "target": [0.0, 0.65, 1.18], "lens": 34.0},
            "wide_establish": {"loc": [0.32, -5.35, 1.82], "target": [0.0, 1.45, 1.24], "lens": 32.0},
            "low_dramatic": {"loc": [0.42, -3.45, 0.62], "target": [0.0, 0.95, 1.25], "lens": 33.0},
            "drone_high": {"loc": [-1.45, -6.10, 3.95], "target": [0.0, 2.05, 1.15], "lens": 32.0},
            "screen_closeup": {"loc": [0.0, -1.65, 2.85], "target": [0.0, 3.15, 2.85], "lens": 30.0},
        },
    },
    "macro_device": {
        "outdoor": False,
        "slots": {
            "center_hero": {"loc": [0.0, 0.0, 0.0], "rot_z_deg": 0.0},
            "bg_screen": {"loc": [0.0, 0.0, 1.42], "rot_z_deg": 0.0, "scale": 0.96},
            "hero_prop": {"loc": [0.0, 0.0, 1.40], "rot_z_deg": 0.0},
        },
        "cam_views": {
            "macro_hero": {"loc": [0.0, -2.15, 1.30], "target": [0.0, 0.0, 1.26], "lens": 42.0},
            "hero_med": {"loc": [0.0, -2.15, 1.30], "target": [0.0, 0.0, 1.26], "lens": 42.0},
            "screen_closeup": {"loc": [0.0, -1.85, 1.34], "target": [0.0, 0.0, 1.32], "lens": 44.0},
            "wide_establish": {"loc": [0.18, -2.35, 1.40], "target": [0.0, 0.0, 1.26], "lens": 38.0},
            "low_dramatic": {"loc": [0.18, -2.05, 0.96], "target": [0.0, 0.0, 1.26], "lens": 40.0},
            "closeup_reaction": {"loc": [0.0, -1.95, 1.30], "target": [0.0, 0.0, 1.26], "lens": 44.0},
            "two_shot": {"loc": [0.0, -2.15, 1.30], "target": [0.0, 0.0, 1.26], "lens": 40.0},
            "over_shoulder": {"loc": [-0.32, -2.05, 1.40], "target": [0.0, 0.0, 1.26], "lens": 40.0},
            "drone_high": {"loc": [-0.35, -2.15, 1.75], "target": [0.0, 0.0, 1.26], "lens": 38.0},
        },
    },
    **DIORAMA_ENV_CATALOG,
}


def get_effective_screen_slot(
    env_name: str,
    slot_name: str = "bg_screen",
    device_type: Optional[str] = None,
    override: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Return resolved screen slot transform including macro_device chassis adjustments & auto-occlusion overrides."""
    cfg = ENV_CATALOG.get(env_name, {})
    slots = cfg.get("slots", {})
    base = dict(slots.get(slot_name, slots.get("bg_screen", {"loc": [0.0, 2.5, 2.0], "rot_z_deg": 0.0, "scale": 1.8})))
    if env_name == "macro_device":
        dt = (device_type or "phone").strip().lower()
        if dt == "pos_terminal":
            base = {"loc": [0.0, 0.0, 1.38], "rot_z_deg": 0.0, "scale": 0.84, "tilt_x_deg": -12.0}
        elif dt == "atm":
            base = {"loc": [0.0, 0.04, 1.34], "rot_z_deg": 0.0, "scale": 0.84, "tilt_x_deg": 0.0}
        else:
            base = {"loc": [0.0, 0.0, 1.42], "rot_z_deg": 0.0, "scale": 0.96, "tilt_x_deg": 0.0}
    if override:
        base.update(override)
    return base


def compute_screen_world_dims(slot_tf: Dict[str, Any], template: str = "counter_hero") -> Tuple[float, float]:
    """Return world (width, height) in meters for a screen template mounted at slot_tf."""
    scale = float(slot_tf.get("scale", 1.8))
    if template == "phone_screen_ui":
        aspect = 640.0 / 1200.0
        w = scale * 0.60
        h = w / aspect
        return (w, h)
    is_portrait = template in ("hang_tag", "price_sign")
    aspect = 0.75 if is_portrait else (16.0 / 9.0)
    w = scale * 0.72 if is_portrait else scale
    h = w / aspect
    return (w, h)


def estimate_screen_bounds(
    env_name: str,
    cam_view: str,
    slot_name: str = "bg_screen",
    template: str = "counter_hero",
    view_override: Optional[Dict[str, Any]] = None,
    device_type: Optional[str] = None,
    slot_override: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Pure-Python geometric bounds of full screen bezel in 9:16 portrait frame ([0..1] X/Y range)."""
    cfg = ENV_CATALOG.get(env_name)
    if not cfg:
        return {"left_u": 0.1, "right_u": 0.9, "top_v": 0.2, "bottom_v": 0.5, "width_ratio": 0.8, "clipped": False}
    slot_tf = get_effective_screen_slot(env_name, slot_name, device_type=device_type, override=slot_override)
    view = view_override or cfg["cam_views"].get(cam_view, cfg["cam_views"].get("hero_med"))
    if not view:
        return {"left_u": 0.1, "right_u": 0.9, "top_v": 0.2, "bottom_v": 0.5, "width_ratio": 0.8, "clipped": False}

    w, h = compute_screen_world_dims(slot_tf, template)
    bezel_w = w + (0.04 if env_name == "macro_device" else 0.14)
    bezel_h = h + (0.04 if env_name == "macro_device" else 0.14)
    sc = [float(x) for x in slot_tf.get("loc", [0.0, 2.5, 2.0])]
    rot_rad = math.radians(float(slot_tf.get("rot_z_deg", 0.0)))
    rx, ry = math.cos(rot_rad) * (bezel_w * 0.5), math.sin(rot_rad) * (bezel_w * 0.5)
    hz = bezel_h * 0.5
    corners = [
        (sc[0] - rx, sc[1] - ry, sc[2] - hz),
        (sc[0] + rx, sc[1] + ry, sc[2] - hz),
        (sc[0] - rx, sc[1] - ry, sc[2] + hz),
        (sc[0] + rx, sc[1] + ry, sc[2] + hz),
    ]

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
    cam_up = [
        right[1] * fwd[2] - right[2] * fwd[1],
        right[2] * fwd[0] - right[0] * fwd[2],
        right[0] * fwd[1] - right[1] * fwd[0],
    ]

    half_tan_x = 10.125 / max(10.0, lens)
    half_tan_y = 18.0 / max(10.0, lens)

    us: List[float] = []
    vs: List[float] = []
    for pt in corners:
        d = [pt[i] - cam_loc[i] for i in range(3)]
        z_cam = sum(d[i] * fwd[i] for i in range(3))
        if z_cam <= 0.1:
            us.append(0.5)
            vs.append(0.5)
            continue
        x_cam = sum(d[i] * right[i] for i in range(3))
        y_cam = sum(d[i] * cam_up[i] for i in range(3))
        us.append(0.5 * (x_cam / (z_cam * half_tan_x) + 1.0))
        vs.append(0.5 * (1.0 - y_cam / (z_cam * half_tan_y)))

    left_u = round(min(us), 4)
    right_u = round(max(us), 4)
    top_v = round(min(vs), 4)
    bottom_v = round(max(vs), 4)
    vis_l = max(0.0, min(1.0, left_u))
    vis_r = max(0.0, min(1.0, right_u))
    return {
        "left_u": left_u,
        "right_u": right_u,
        "top_v": top_v,
        "bottom_v": bottom_v,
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
    parent: Optional[Any] = None,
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
    if parent is not None:
        obj.parent = parent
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
    parent: Optional[Any] = None,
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
    if parent is not None:
        obj.parent = parent
    if outline:
        add_ink_outline(obj, 0.008)
    return obj


def _add_sphere(
    col: Any,
    name: str,
    loc: Tuple[float, float, float],
    radius: float,
    mat: Any,
    u_seg: int = 20,
    v_seg: int = 14,
    scale: Tuple[float, float, float] = (1.0, 1.0, 1.0),
    parent: Optional[Any] = None,
) -> Any:
    mesh = bpy.data.meshes.new(name + "_m")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u_seg, v_segments=v_seg, radius=radius)
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.scale = scale
    obj.data.materials.append(mat)
    col.objects.link(obj)
    if parent is not None:
        obj.parent = parent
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
        _add_sphere(col, f"{name}_c_{idx}", (loc[0] + dx * scale, loc[1] + dy * scale, dz * scale), r * scale, leaf_m, u_seg=14, v_seg=10)


def _setup_world_and_lights(
    scene: Any,
    col: Any,
    mood_name: str,
    render_style: str,
    is_outdoor: bool,
    env_name: str = "",
) -> None:
    mood = LIGHTING_MOODS.get(mood_name, LIGHTING_MOODS["bright_day"])
    world = bpy.data.worlds.new("VC_World")
    scene.world = world
    nt = ensure_node_tree(world)
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")

    if env_name == "space_orbit":
        bg.inputs["Strength"].default_value = 0.18
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.15
        cr.color_ramp.elements[0].color = hex_to_linear_rgba("#050B18", 1.0)
        cr.color_ramp.elements[1].position = 0.85
        cr.color_ramp.elements[1].color = hex_to_linear_rgba("#02040A", 1.0)
        nt.links.new(sep.outputs["Z"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], bg.inputs["Color"])
    elif env_name == "macro_device":
        bg.inputs["Strength"].default_value = 0.28
        bg.inputs["Color"].default_value = hex_to_linear_rgba("#070B14", 1.0)
    elif env_name == "street_traffic":
        # Rich calibrated sunset/dusk gradient (deep navy zenith -> cool dusk blue -> warm sunset horizon, zero white washout)
        bg.inputs["Strength"].default_value = 0.52
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.44
        cr.color_ramp.elements[0].color = hex_to_linear_rgba("#9A3412" if mood_name in ("bright_day", "moody_overcast") else "#4C1D95", 1.0)
        mid = cr.color_ramp.elements.new(0.56)
        mid.color = hex_to_linear_rgba("#1E3A8A" if mood_name == "bright_day" else "#1E293B", 1.0)
        cr.color_ramp.elements[2].position = 0.80
        cr.color_ramp.elements[2].color = hex_to_linear_rgba("#090D16", 1.0)
        nt.links.new(sep.outputs["Z"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], bg.inputs["Color"])
    else:
        # Clean calibrated 3-stop sky gradient (eliminates Nishita white blow-out on Standard view transform)
        bg.inputs["Strength"].default_value = float(mood["world_strength"])
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.36
        cr.color_ramp.elements[0].color = hex_to_linear_rgba(mood["sky_horizon"], 1.0)
        mid = cr.color_ramp.elements.new(0.54)
        mid.color = hex_to_linear_rgba(mood.get("sky_mid", mood["sky_top"]), 1.0)
        cr.color_ramp.elements[2].position = 0.78
        cr.color_ramp.elements[2].color = hex_to_linear_rgba(mood["sky_top"], 1.0)
        nt.links.new(sep.outputs["Z"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # 3-Point Cinema Lighting: Key Sun + Warm/Cool Fill + Balanced Rim separation
    sun_d = bpy.data.lights.new("VC_KeySun", type="SUN")
    sun_mult = 1.15 if env_name in ("space_orbit", "macro_device") else (1.12 if render_style == "cel_comic" else 1.0)
    sun_d.energy = float(mood["sun_energy"]) * sun_mult
    sun_d.color = hex_to_linear_rgba("#E0F2FE" if env_name == "space_orbit" else mood["sun_color"])[:3]
    sun_d.angle = math.radians(1.6 if env_name == "space_orbit" else (2.2 if render_style == "cel_comic" else 3.2))
    sun = bpy.data.objects.new("VC_KeySun", sun_d)
    sun.rotation_euler = tuple(math.radians(a) for a in ((38, -28, -42) if env_name == "space_orbit" else mood["sun_rot_deg"]))
    col.objects.link(sun)

    fill_d = bpy.data.lights.new("VC_FillArea", type="AREA")
    fill_d.energy = 60.0 if env_name == "space_orbit" else float(mood["fill_energy"])
    fill_d.color = hex_to_linear_rgba(mood["fill_color"])[:3]
    fill_d.size = 5.2
    if hasattr(fill_d, "use_shadow"):
        fill_d.use_shadow = False
    fill = bpy.data.objects.new("VC_FillArea", fill_d)
    fill.location = (-2.6, -3.5, 2.4)
    fill.rotation_euler = (math.radians(65), 0.0, math.radians(-35))
    col.objects.link(fill)

    rim_d = bpy.data.lights.new("VC_RimArea", type="AREA")
    rim_d.energy = 320.0 if env_name in ("space_orbit", "macro_device") else float(mood["rim_energy"])
    rim_d.color = hex_to_linear_rgba("#38BDF8" if env_name == "space_orbit" else mood["rim_color"])[:3]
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
    no_tv_bezel: bool = False,
) -> None:
    tpl = str(screen_asset.get("template", "counter_hero"))
    w, h = compute_screen_world_dims(slot_tf, tpl)
    loc = tuple(slot_tf.get("loc", [0.0, 2.5, 2.0]))
    rot_z = float(slot_tf.get("rot_z_deg", 0.0))
    tilt_x = float(slot_tf.get("tilt_x_deg", 0.0))

    if not no_tv_bezel:
        frame_m = make_material(f"{name}_bezel", "#0F172A", render_style, "brushed_metal", 0.35, 0.7)
        _add_box(col, f"{name}_bezel", (loc[0], loc[1] + 0.04, loc[2]), (w + 0.12, 0.07, h + 0.12), frame_m, (tilt_x, 0, rot_z), outline=(render_style == "cel_comic"))
        glow_m = make_material(f"{name}_rim_glow", "#38BDF8", render_style, "neon_emission", emission_strength=1.55)
        _add_box(col, f"{name}_rim_glow", (loc[0], loc[1] + 0.015, loc[2]), (w + 0.07, 0.02, h + 0.07), glow_m, (tilt_x, 0, rot_z))

    scr_m = make_image_sequence_material(
        f"{name}_mat",
        screen_asset["first_frame"],
        frame_count=int(screen_asset["frame_count"]),
        emission_strength=1.18 if no_tv_bezel else 1.16,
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
    obj.location = (loc[0], loc[1] - 0.008, loc[2])
    obj.rotation_euler = (math.radians(tilt_x), 0.0, math.radians(rot_z))
    obj.data.materials.append(scr_m)
    col.objects.link(obj)


def _make_animated_emission_mat(name: str, hex_col: str, strength: float) -> Tuple[Any, Any]:
    mat = bpy.data.materials.new(name)
    nt = ensure_node_tree(mat)
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = hex_to_linear_rgba(hex_col, 1.0)
    em.inputs["Strength"].default_value = float(strength)
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat, em


def _build_space_orbit(col: Any, render_style: str, env_fx: Optional[str], num_frames: int) -> None:
    """Build stylized 3D Earth + atmospheric Fresnel glow + starfield + orbital rings of 3D GPS satellites."""
    # Starfield dome (120 emissive star specks far behind planet)
    star_w = make_material("sp_star_w", "#F8FAFC", render_style, "neon_emission", emission_strength=3.2)
    star_b = make_material("sp_star_b", "#93C5FD", render_style, "neon_emission", emission_strength=2.6)
    import random

    rng = random.Random(3101)
    for si in range(120):
        sx = rng.uniform(-16.0, 16.0)
        sy = rng.uniform(8.5, 22.0)
        sz = rng.uniform(-7.0, 11.0)
        sr = rng.uniform(0.025, 0.065)
        _add_sphere(col, f"sp_star_{si}", (sx, sy, sz), sr, star_w if si % 3 else star_b, u_seg=6, v_seg=5)

    # Stylized 3D Earth centered at (0.0, 1.4, 0.65)
    earth_piv = bpy.data.objects.new("sp_earth_piv", None)
    earth_piv.location = (0.0, 1.4, 0.65)
    col.objects.link(earth_piv)

    ocean_m = make_material("sp_ocean", "#1D4ED8", render_style, "matte", roughness=0.45, emission_strength=0.18)
    land_m = make_material("sp_land", "#16A34A", render_style, "matte", roughness=0.65, emission_strength=0.08)
    land2_m = make_material("sp_land2", "#15803D", render_style, "matte", roughness=0.68, emission_strength=0.06)
    ice_m = make_material("sp_ice", "#E2E8F0", render_style, "matte", roughness=0.50, emission_strength=0.14)

    _add_sphere(col, "sp_earth_ocean", (0.0, 0.0, 0.0), 1.62, ocean_m, u_seg=32, v_seg=22, parent=earth_piv)

    # Low-poly raised continent clusters hugging the ocean surface cleanly
    continent_blobs = [
        ((-0.62, -1.24, 0.58), 0.36, (1.10, 0.48, 0.90), land_m),
        ((-0.36, -1.38, 0.28), 0.30, (0.95, 0.45, 1.08), land2_m),
        ((-0.18, -1.28, -0.42), 0.32, (0.82, 0.46, 1.15), land_m),
        ((0.60, -1.24, 0.46), 0.38, (1.15, 0.48, 0.82), land_m),
        ((0.72, -1.20, -0.14), 0.34, (0.95, 0.48, 1.04), land2_m),
        ((1.08, -0.74, 0.72), 0.38, (1.05, 0.55, 0.86), land_m),
        ((-1.10, -0.78, 0.22), 0.34, (0.92, 0.55, 0.92), land2_m),
        ((0.10, 0.0, 1.54), 0.54, (1.12, 1.12, 0.26), ice_m),
        ((0.0, 0.0, -1.54), 0.50, (1.12, 1.12, 0.26), ice_m),
    ]
    for ci, (cloc, cr, csc, cmat) in enumerate(continent_blobs):
        _add_sphere(col, f"sp_cont_{ci}", cloc, cr, cmat, u_seg=14, v_seg=10, scale=csc, parent=earth_piv)

    # Atmospheric Fresnel Cyan Rim Glow shell
    atmo_mat = bpy.data.materials.new("sp_atmo")
    set_material_blended(atmo_mat)
    ant = ensure_node_tree(atmo_mat)
    ant.nodes.clear()
    a_out = ant.nodes.new("ShaderNodeOutputMaterial")
    lw = ant.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.28
    cr = ant.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.35
    cr.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    cr.color_ramp.elements[1].position = 0.88
    cr.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    ant.links.new(lw.outputs["Facing"], cr.inputs["Fac"])
    tr_bsdf = ant.nodes.new("ShaderNodeBsdfTransparent")
    em_atmo = ant.nodes.new("ShaderNodeEmission")
    em_atmo.inputs["Color"].default_value = hex_to_linear_rgba("#38BDF8", 1.0)
    em_atmo.inputs["Strength"].default_value = 2.4
    mix_sh = ant.nodes.new("ShaderNodeMixShader")
    ant.links.new(cr.outputs["Color"], mix_sh.inputs["Fac"])
    ant.links.new(tr_bsdf.outputs["BSDF"], mix_sh.inputs[1])
    ant.links.new(em_atmo.outputs["Emission"], mix_sh.inputs[2])
    ant.links.new(mix_sh.outputs["Shader"], a_out.inputs["Surface"])
    _add_sphere(col, "sp_atmosphere", (0.0, 0.0, 0.0), 1.78, atmo_mat, u_seg=32, v_seg=22, parent=earth_piv)

    earth_piv.rotation_euler = (0.0, 0.0, math.radians(-6.0))
    earth_piv.keyframe_insert("rotation_euler", frame=1)
    earth_piv.rotation_euler = (0.0, 0.0, math.radians(10.0))
    earth_piv.keyframe_insert("rotation_euler", frame=max(2, num_frames))
    set_keyframe_interpolation(earth_piv, "BEZIER", "AUTO_CLAMPED")

    # Satellite materials
    sat_body_m = make_material("sp_sat_body", "#CBD5E1", render_style, "brushed_metal", 0.28, 0.85)
    sat_gold_m = make_material("sp_sat_gold", "#F59E0B", render_style, "gold_coin", 0.22, 0.85)
    sat_solar_m = make_material("sp_sat_solar", "#1D4ED8", render_style, "brushed_metal", 0.20, 0.65)
    orbit_ring_m = make_material("sp_orbit_ring", "#38BDF8", render_style, "neon_emission", emission_strength=1.5)

    # 3 Staggered LED beacon materials so satellites fail sequentially in wave
    beacon_mats: List[Tuple[Any, Any]] = [
        _make_animated_emission_mat(f"sp_sat_led_{w}", "#38BDF8", 3.6) for w in range(3)
    ]
    if env_fx == "satellites_fail":
        cyan_rgba = hex_to_linear_rgba("#38BDF8", 1.0)
        red_rgba = hex_to_linear_rgba("#EF4444", 1.0)
        dark_red_rgba = hex_to_linear_rgba("#7F1D1D", 1.0)
        n_f = max(8, num_frames)
        for w_i, (b_mat, b_em) in enumerate(beacon_mats):
            f_start = max(2, int(round(n_f * (0.14 + w_i * 0.20))))
            f_flash = min(n_f, f_start + 3)
            f_dim = min(n_f, f_start + 9)
            b_em.inputs["Color"].default_value = cyan_rgba
            b_em.inputs["Strength"].default_value = 3.6
            b_em.inputs["Color"].keyframe_insert("default_value", frame=1)
            b_em.inputs["Strength"].keyframe_insert("default_value", frame=1)
            b_em.inputs["Color"].keyframe_insert("default_value", frame=f_start)
            b_em.inputs["Strength"].keyframe_insert("default_value", frame=f_start)

            b_em.inputs["Color"].default_value = red_rgba
            b_em.inputs["Strength"].default_value = 5.4
            b_em.inputs["Color"].keyframe_insert("default_value", frame=f_flash)
            b_em.inputs["Strength"].keyframe_insert("default_value", frame=f_flash)

            b_em.inputs["Color"].default_value = dark_red_rgba
            b_em.inputs["Strength"].default_value = 0.55
            b_em.inputs["Color"].keyframe_insert("default_value", frame=f_dim)
            b_em.inputs["Strength"].keyframe_insert("default_value", frame=f_dim)
            if f_dim + 5 <= n_f:
                b_em.inputs["Color"].default_value = red_rgba
                b_em.inputs["Strength"].default_value = 2.6
                b_em.inputs["Color"].keyframe_insert("default_value", frame=f_dim + 4)
                b_em.inputs["Strength"].keyframe_insert("default_value", frame=f_dim + 4)
                b_em.inputs["Color"].default_value = dark_red_rgba
                b_em.inputs["Strength"].default_value = 0.35
                b_em.inputs["Color"].keyframe_insert("default_value", frame=n_f)
                b_em.inputs["Strength"].keyframe_insert("default_value", frame=n_f)

    # 2 inclined orbital planes with 14 stylized 3D GPS satellites
    plane_specs = [
        ("A", (18.0, -24.0, 0.0), 2.38, 7),
        ("B", (-16.0, 26.0, 25.0), 2.52, 7),
    ]
    sat_counter = 0
    for p_lbl, p_rot, p_rad, count in plane_specs:
        ring_piv = bpy.data.objects.new(f"sp_ring_{p_lbl}", None)
        ring_piv.location = (0.0, 1.4, 0.65)
        ring_piv.rotation_euler = tuple(math.radians(a) for a in p_rot)
        col.objects.link(ring_piv)

        # Thin glowing orbital ring curve
        crv = bpy.data.curves.new(f"sp_orb_crv_{p_lbl}", type="CURVE")
        crv.dimensions = "3D"
        crv.bevel_depth = 0.011
        sp = crv.splines.new("POLY")
        n_ring = 48
        sp.points.add(n_ring - 1)
        for ri in range(n_ring):
            ang = ri * (math.tau / n_ring)
            sp.points[ri].co = (p_rad * math.cos(ang), p_rad * math.sin(ang), 0.0, 1.0)
        sp.use_cyclic_u = True
        ring_ob = bpy.data.objects.new(f"sp_orb_path_{p_lbl}", crv)
        ring_ob.data.materials.append(orbit_ring_m)
        col.objects.link(ring_ob)
        ring_ob.parent = ring_piv

        for si in range(count):
            ang = si * (math.tau / count) + (0.22 if p_lbl == "B" else 0.0)
            sx, sy = p_rad * math.cos(ang), p_rad * math.sin(ang)
            sat_piv = bpy.data.objects.new(f"sp_sat_{p_lbl}_{si}", None)
            sat_piv.location = (sx, sy, 0.0)
            sat_piv.rotation_euler = (0.0, 0.0, ang + math.pi * 0.5)
            col.objects.link(sat_piv)
            sat_piv.parent = ring_piv

            _add_box(col, f"sp_sb_{sat_counter}", (0.0, 0.0, 0.0), (0.18, 0.16, 0.18), sat_gold_m, parent=sat_piv)
            _add_box(col, f"sp_sw_l_{sat_counter}", (-0.30, 0.0, 0.0), (0.36, 0.13, 0.02), sat_solar_m, parent=sat_piv)
            _add_box(col, f"sp_sw_r_{sat_counter}", (0.30, 0.0, 0.0), (0.36, 0.13, 0.02), sat_solar_m, parent=sat_piv)
            _add_cyl(col, f"sp_sd_{sat_counter}", (0.0, -0.11, 0.0), 0.075, 0.05, sat_body_m, (90, 0, 0), segments=12, parent=sat_piv)
            led_m = beacon_mats[sat_counter % 3][0]
            _add_sphere(col, f"sp_sled_{sat_counter}", (0.0, 0.0, 0.14), 0.065, led_m, u_seg=10, v_seg=8, parent=sat_piv)
            sat_counter += 1

        # Gentle orbital motion along ring
        ring_piv.keyframe_insert("rotation_euler", frame=1)
        ring_piv.rotation_euler = (
            math.radians(p_rot[0]),
            math.radians(p_rot[1]),
            math.radians(p_rot[2] + (10.0 if p_lbl == "A" else -8.0)),
        )
        ring_piv.keyframe_insert("rotation_euler", frame=max(2, num_frames))
        set_keyframe_interpolation(ring_piv, "BEZIER", "AUTO_CLAMPED")


def _build_street_traffic(col: Any, render_style: str, cel_out: bool, num_frames: int) -> None:
    """Build urban 3D intersection with stalled cars/delivery van, red traffic light gantry & flanking buildings."""
    asph = make_material("tr_road", "#1E293B", render_style, "asphalt", 0.88)
    stripe = make_material("tr_stripe", "#FACC15", render_style, "matte", 0.7)
    white_m = make_material("tr_white", "#F8FAFC", render_style, "matte", 0.7)
    curb = make_material("tr_curb", "#94A3B8", render_style, "concrete", 0.85)
    metal = make_material("tr_metal", "#334155", render_style, "brushed_metal", 0.35, 0.75)
    tire_m = make_material("tr_tire", "#090D16", render_style, "matte", 0.85)
    glass_m = make_material("tr_glass", "#38BDF8", render_style, "brushed_metal", 0.15, 0.45)
    red_glow = make_material("tr_red_l", "#EF4444", render_style, "neon_emission", emission_strength=4.5)
    head_glow = make_material("tr_head_l", "#FEF08A", render_style, "neon_emission", emission_strength=3.2)
    amber_mat, amber_em = _make_animated_emission_mat("tr_amber_blink", "#F59E0B", 3.4)
    # Pulse amber hazard lights across shot
    for fr in range(1, max(2, num_frames) + 1, 8):
        amber_em.inputs["Strength"].default_value = 3.2 if (fr // 8) % 2 == 0 else 0.15
        amber_em.inputs["Strength"].keyframe_insert("default_value", frame=fr)

    # Road & Crosswalk & Sidewalks
    _add_box(col, "tr_road", (0, 2.5, -0.05), (9.5, 22.0, 0.10), asph)
    for cy in range(-4, 14, 2):
        _add_box(col, f"tr_line_l_{cy}", (-0.08, cy, 0.005), (0.08, 1.3, 0.01), stripe)
        _add_box(col, f"tr_line_r_{cy}", (0.08, cy, 0.005), (0.08, 1.3, 0.01), stripe)
    for wx in (-2.4, -1.6, -0.8, 0.0, 0.8, 1.6, 2.4):
        _add_box(col, f"tr_cw_{wx}", (wx, 0.45, 0.006), (0.45, 1.15, 0.01), white_m)
    _add_box(col, "tr_sw_l", (-5.5, 3.0, 0.10), (3.4, 22.0, 0.20), curb, outline=cel_out)
    _add_box(col, "tr_sw_r", (5.5, 3.0, 0.10), (3.4, 22.0, 0.20), curb, outline=cel_out)

    # Overhead Traffic Light Gantry with bright RED signal heads
    _add_cyl(col, "tr_pole_r", (3.65, 2.2, 1.95), 0.11, 3.9, metal, segments=12)
    _add_box(col, "tr_arm", (1.2, 2.2, 3.75), (5.0, 0.14, 0.14), metal)
    for tx in (-0.4, 1.2):
        _add_box(col, f"tr_sig_box_{tx}", (tx, 2.08, 3.42), (0.38, 0.28, 0.90), tire_m, outline=cel_out)
        _add_sphere(col, f"tr_sig_r_{tx}", (tx, 1.91, 3.68), 0.14, red_glow, u_seg=10, v_seg=8)
        _add_sphere(col, f"tr_sig_a_{tx}", (tx, 1.91, 3.42), 0.09, amber_mat, u_seg=10, v_seg=8)

    # 4 Stalled Vehicles in Gridlock (delivery van + rideshare sedan + 2 stalled cars)
    cars = [
        ("van", (1.55, 1.85, 0.0), "#F8FAFC", "#EF4444", 1.85, 1.55, 1.48, 0.0),
        ("uber", (-1.55, 1.55, 0.0), "#111827", "#38BDF8", 1.55, 2.25, 0.95, 4.0),
        ("car3", (1.48, 5.20, 0.0), "#EAB308", "#F97316", 1.50, 2.15, 0.92, -3.0),
        ("car4", (-1.62, 4.95, 0.0), "#DC2626", "#991B1B", 1.52, 2.20, 0.94, 2.0),
    ]
    for cid, cloc, body_h, acc_h, cw, cl, ch, yaw in cars:
        cpiv = bpy.data.objects.new(f"tr_{cid}_piv", None)
        cpiv.location = cloc
        cpiv.rotation_euler = (0.0, 0.0, math.radians(yaw))
        col.objects.link(cpiv)
        bm_body = make_material(f"tr_{cid}_b", body_h, render_style, "brushed_metal", 0.30, 0.25)
        bm_acc = make_material(f"tr_{cid}_a", acc_h, render_style, "matte", 0.45)
        _add_box(col, f"tr_{cid}_hull", (0.0, 0.0, 0.48), (cw, cl, 0.56), bm_body, outline=cel_out, parent=cpiv)
        if cid == "van":
            _add_box(col, f"tr_{cid}_cargo", (0.0, 0.35, 1.04), (cw * 0.98, cl * 1.15, 0.88), bm_body, outline=cel_out, parent=cpiv)
            _add_box(col, f"tr_{cid}_stripe", (0.0, 0.35, 1.04), (cw + 0.02, cl * 0.90, 0.22), bm_acc, parent=cpiv)
            _add_box(col, f"tr_{cid}_ws", (0.0, -cl * 0.48, 0.95), (cw * 0.82, 0.06, 0.38), glass_m, parent=cpiv)
        else:
            _add_box(col, f"tr_{cid}_cab", (0.0, 0.05, 0.94), (cw * 0.84, cl * 0.56, 0.44), bm_body, outline=cel_out, parent=cpiv)
            _add_box(col, f"tr_{cid}_ws", (0.0, -cl * 0.24, 0.92), (cw * 0.78, 0.06, 0.32), glass_m, (-20, 0, 0), parent=cpiv)
        # 4 Wheels + Headlights + Red brake/hazard lights
        for wx_s in (-cw * 0.46, cw * 0.46):
            for wy_s in (-cl * 0.32, cl * 0.32):
                _add_cyl(col, f"tr_{cid}_wh_{wx_s}_{wy_s}", (wx_s, wy_s, 0.24), 0.24, 0.16, tire_m, (0, 90, 0), segments=14, parent=cpiv)
        for lx_s in (-cw * 0.34, cw * 0.34):
            _add_box(col, f"tr_{cid}_hl_{lx_s}", (lx_s, -cl * 0.51, 0.48), (0.24, 0.04, 0.14), head_glow, parent=cpiv)
            _add_box(col, f"tr_{cid}_bl_{lx_s}", (lx_s, cl * 0.51, 0.52), (0.24, 0.04, 0.12), red_glow, parent=cpiv)
            _add_box(col, f"tr_{cid}_hz_{lx_s}", (lx_s * 1.15, -cl * 0.51, 0.34), (0.14, 0.04, 0.08), amber_mat, parent=cpiv)

    # Flanking urban buildings & trees
    b1 = make_material("tr_b1", "#334155", render_style, "painted_plaster")
    b2 = make_material("tr_b2", "#475569", render_style, "concrete")
    win_l = make_material("tr_bwin", "#FDE047", render_style, "neon_emission", emission_strength=1.5)
    for side_x, b_mat in ((-6.2, b1), (6.2, b2)):
        for by in (2.5, 7.5, 12.5):
            _add_box(col, f"tr_bld_{side_x}_{by}", (side_x, by, 3.4), (3.4, 4.2, 6.8), b_mat, outline=cel_out)
            for wz in (1.4, 2.8, 4.2):
                _add_box(col, f"tr_bwin_{side_x}_{by}_{wz}", (side_x + (-1.72 if side_x > 0 else 1.72), by, wz), (0.06, 2.2, 0.65), win_l)
    _add_tree(col, "tr_tree_l", (-4.4, 0.6, 0.18), render_style, scale=1.05)
    _add_tree(col, "tr_tree_r", (4.4, 0.6, 0.18), render_style, scale=1.05)
    _add_box(col, "tr_horizon", (0, 15.5, 1.5), (28, 1.2, 3.2), b1)


def _build_macro_device(col: Any, render_style: str, cel_out: bool, device_type: str) -> None:
    """Build crisp dark studio macro framing around Smartphone, POS Terminal, or Bank ATM."""
    dt = (device_type or "phone").strip().lower()
    chassis_m = make_material("md_chassis", "#0F172A", render_style, "brushed_metal", 0.24, 0.85)
    trim_m = make_material("md_trim", "#334155", render_style, "brushed_metal", 0.28, 0.90)
    cyan_ring = make_material("md_cyan", "#38BDF8", render_style, "neon_emission", emission_strength=1.4)
    red_led = make_material("md_red", "#EF4444", render_style, "neon_emission", emission_strength=2.4)

    if dt == "pos_terminal":
        # Cafe counter + 3D POS card reader chassis + tapping credit card + ceramic coffee cup
        cnt_m = make_material("md_counter", "#1E293B", render_style, "wood", 0.45)
        cup_m = make_material("md_cup", "#F8FAFC", render_style, "matte", 0.35)
        coffee_m = make_material("md_coffee", "#451A03", render_style, "matte", 0.20)
        card_m = make_material("md_card", "#2563EB", render_style, "brushed_metal", 0.30, 0.40)
        gold_m = make_material("md_chip", "#FACC15", render_style, "gold_coin", 0.22, 0.85)
        _add_box(col, "md_counter", (0.0, 0.25, 0.50), (3.4, 1.6, 0.96), cnt_m)
        _add_box(col, "md_pos_base", (0.0, 0.20, 1.32), (0.94, 0.24, 0.72), chassis_m, (-12, 0, 0), outline=cel_out)
        _add_box(col, "md_pos_bezel", (0.0, 0.035, 1.38), (0.90, 0.05, 0.54), trim_m, (-12, 0, 0))
        _add_box(col, "md_pos_pad", (0.0, -0.06, 1.01), (0.74, 0.22, 0.07), chassis_m, (-35, 0, 0))
        _add_box(col, "md_pos_err", (0.0, 0.07, 1.68), (0.48, 0.04, 0.04), red_led, (-12, 0, 0))
        # Coffee mug on left + Debit card on right
        _add_cyl(col, "md_mug", (-0.64, -0.10, 1.08), 0.11, 0.22, cup_m, segments=18)
        _add_cyl(col, "md_mug_liq", (-0.64, -0.10, 1.18), 0.095, 0.02, coffee_m, segments=16)
        _add_box(col, "md_card", (0.58, -0.16, 1.12), (0.28, 0.18, 0.015), card_m, (22, -15, -18), outline=cel_out)
        _add_box(col, "md_card_chip", (0.52, -0.18, 1.13), (0.05, 0.04, 0.018), gold_m, (22, -15, -18))

    elif dt == "atm":
        wall_m = make_material("md_atm_wall", "#1E293B", render_style, "concrete", 0.72)
        steel_m = make_material("md_atm_steel", "#94A3B8", render_style, "brushed_metal", 0.25, 0.88)
        _add_box(col, "md_atm_wall", (0.0, 0.35, 1.25), (3.8, 0.35, 3.2), wall_m)
        _add_box(col, "md_atm_frame", (0.0, 0.14, 1.26), (1.16, 0.18, 1.32), steel_m, outline=cel_out)
        _add_box(col, "md_atm_scr_bz", (0.0, 0.06, 1.34), (0.94, 0.05, 0.56), chassis_m)
        _add_box(col, "md_atm_pad", (-0.12, 0.02, 0.90), (0.38, 0.14, 0.16), steel_m)
        _add_box(col, "md_atm_slot", (0.28, 0.03, 0.95), (0.20, 0.06, 0.05), red_led)
        _add_box(col, "md_atm_cash", (0.0, 0.03, 0.72), (0.48, 0.06, 0.09), chassis_m)

    else:
        # Sleek 3D Smartphone chassis framing the vertical 640x1200 `phone_screen_ui` display (shifted above caption zone)
        _add_box(col, "md_desk_bg", (0.0, 0.45, 0.25), (4.0, 2.5, 0.20), make_material("md_bg_p", "#0B1020", render_style, "matte", 0.6))
        _add_box(col, "md_phone_body", (0.0, 0.03, 1.42), (0.64, 0.060, 1.15), chassis_m, outline=cel_out)
        _add_box(col, "md_phone_rim", (0.0, 0.005, 1.42), (0.61, 0.024, 1.11), trim_m)
        _add_box(col, "md_phone_glow", (0.0, 0.04, 1.42), (0.665, 0.015, 1.175), cyan_ring)
        # Side buttons + Dynamic Island notch bar
        _add_box(col, "md_btn_r", (0.328, 0.03, 1.54), (0.018, 0.022, 0.12), trim_m)
        _add_box(col, "md_btn_l1", (-0.328, 0.03, 1.59), (0.018, 0.022, 0.08), trim_m)
        _add_box(col, "md_btn_l2", (-0.328, 0.03, 1.47), (0.018, 0.022, 0.08), trim_m)
        _add_box(col, "md_island", (0.0, -0.012, 1.935), (0.14, 0.01, 0.032), chassis_m)


def build_environment(
    env_name: str,
    render_style: str,
    lighting_mood: str,
    screens_assets: List[Dict[str, Any]],
    scene: Optional[Any] = None,
    env_fx: Optional[str] = None,
    device_type: Optional[str] = None,
    num_frames: int = 75,
    screen_slot_overrides: Optional[Dict[int, Dict[str, Any]]] = None,
    faction_theme: Optional[str] = None,
    town_state: Optional[str] = None,
    iron_gate: bool = False,
    diorama_assets: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    if not HAS_BPY:
        raise RuntimeError("build_environment must run inside Blender")
    sc = scene or bpy.context.scene
    col = sc.collection
    cfg = ENV_CATALOG[env_name]

    if env_name in DIORAMA_ENV_CATALOG:
        build_diorama_environment(
            env_name=env_name,
            render_style=render_style,
            lighting_mood=lighting_mood,
            scene=sc,
            col=col,
            diorama_assets=diorama_assets,
            faction_theme=str(faction_theme or "mixed"),
            town_state=str(town_state or "thriving"),
            iron_gate=bool(iron_gate),
            num_frames=num_frames,
        )
        for idx, sc_asset in enumerate(screens_assets):
            sl_name = sc_asset.get("slot") or "bg_screen"
            ov = screen_slot_overrides.get(idx) if screen_slot_overrides else None
            slot_tf = get_effective_screen_slot(env_name, sl_name, device_type=device_type, override=ov)
            _mount_screen(col, f"VC_Screen_{idx}", sc_asset, slot_tf, render_style, no_tv_bezel=False)
        return cfg

    if render_style == "cartoon_diorama":
        setup_diorama_world_and_lights(sc, col, is_outdoor=bool(cfg.get("outdoor", False)), env_name=env_name, num_frames=num_frames)
    else:
        _setup_world_and_lights(sc, col, lighting_mood, render_style, is_outdoor=bool(cfg.get("outdoor", False)), env_name=env_name)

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

        _add_box(col, "bd_win_outer", (1.42, 2.34, 1.80), (1.36, 0.10, 1.40), trim, outline=cel_out)
        _add_box(col, "bd_win_sky", (1.42, 2.31, 1.80), (1.16, 0.04, 1.20), sky_w)
        _add_box(col, "bd_win_bar_v", (1.42, 2.28, 1.80), (0.05, 0.06, 1.24), trim)
        _add_box(col, "bd_win_bar_h", (1.42, 2.28, 1.80), (1.20, 0.06, 0.05), trim)
        _add_box(col, "bd_curt_l", (0.76, 2.24, 1.82), (0.24, 0.12, 1.65), curtain_m)
        _add_box(col, "bd_curt_r", (2.08, 2.24, 1.82), (0.24, 0.12, 1.65), curtain_m)

        poster_specs = [
            (-1.05, 2.05, "#1E1B4B", "#D946EF", "#38BDF8"),
            (-0.35, 2.18, "#0F172A", "#FACC15", "#EF4444"),
        ]
        for idx, (px, pz, pbg, pa1, pa2) in enumerate(poster_specs):
            _add_box(col, f"bd_pf_{idx}", (px, 2.34, pz), (0.58, 0.04, 0.74), trim)
            _add_box(col, f"bd_pbg_{idx}", (px, 2.31, pz), (0.48, 0.03, 0.64), make_material(f"bd_pbg_{idx}", pbg, render_style, "matte"))
            _add_cyl(col, f"bd_psun_{idx}", (px, 2.29, pz + 0.06), 0.14, 0.02, make_material(f"bd_pa1_{idx}", pa1, render_style, "neon_emission", emission_strength=1.5), (90, 0, 0), 18)
            _add_box(col, f"bd_pbar_{idx}", (px, 2.28, pz - 0.16), (0.36, 0.02, 0.09), make_material(f"bd_pa2_{idx}", pa2, render_style, "neon_emission", emission_strength=1.3))

        _add_box(col, "bd_shelf", (-1.85, 2.15, 0.95), (0.95, 0.36, 1.90), make_material("bd_sh_w", "#78350F", render_style, "wood", 0.55))
        book_palette = ("#EF4444", "#38BDF8", "#22C55E", "#FACC15", "#D946EF", "#F97316")
        for r_i, bz in enumerate((0.46, 0.94, 1.42)):
            for b_i in range(5):
                bm_k = make_material(f"bd_bk_{r_i}_{b_i}", book_palette[(r_i + b_i) % len(book_palette)], render_style, "matte")
                _add_box(col, f"bd_book_{r_i}_{b_i}", (-2.12 + b_i * 0.13, 2.08, bz + 0.13), (0.095, 0.22, 0.26), bm_k, (0, 6 if b_i == 4 else 0, 0))

        if try_import_glb("desk_setup", col, loc=(0.0, 1.24, 0.0), scale=1.0, target_height=1.15) is None:
            _add_box(col, "bd_desk_top", (0.0, 1.24, 0.74), (1.92, 0.76, 0.06), desk_m, outline=cel_out)
            for lx, ly in ((-0.88, 0.92), (0.88, 0.92), (-0.88, 1.56), (0.88, 1.56)):
                _add_box(col, f"bd_dleg_{lx}_{ly}", (lx, ly, 0.36), (0.055, 0.055, 0.72), metal_m)
            _add_box(col, "bd_desk_mat", (0.05, 1.12, 0.775), (0.92, 0.42, 0.01), make_material("bd_mat", "#0F172A", render_style, "matte"))
            _add_box(col, "bd_kb", (0.02, 1.05, 0.79), (0.44, 0.16, 0.025), rgb_m)
            _add_box(col, "bd_mouse", (0.36, 1.05, 0.79), (0.075, 0.11, 0.03), cyan_m)
            _add_box(col, "bd_mon_stand", (0.05, 1.38, 0.88), (0.12, 0.08, 0.24), metal_m)
            _add_cyl(col, "bd_lamp_base", (-0.92, 1.48, 0.79), 0.08, 0.03, metal_m, segments=14)
            _add_cyl(col, "bd_lamp_stem", (-0.92, 1.48, 0.94), 0.018, 0.28, metal_m, (8, 8, 0), segments=10)
            _add_cyl(col, "bd_lamp_shade", (-0.88, 1.44, 1.08), 0.10, 0.13, lamp_glow, (14, 10, 0), segments=14)
            _add_cyl(col, "bd_mug", (-0.42, 1.02, 0.83), 0.045, 0.11, make_material("bd_mug_m", "#F8FAFC", render_style, "matte"), segments=14)
            _add_box(col, "bd_pc_case", (-0.78, 1.25, 0.25), (0.26, 0.46, 0.50), make_material("bd_pc", "#090D16", render_style, "brushed_metal", 0.3, 0.8), outline=cel_out)
            _add_box(col, "bd_pc_fan1", (-0.78, 1.01, 0.34), (0.15, 0.02, 0.15), rgb_m)
            _add_box(col, "bd_pc_fan2", (-0.78, 1.01, 0.15), (0.15, 0.02, 0.15), cyan_m)

        # Dual dramatic monitor cyan fill + warm amber rim on seated/dialogue actor faces
        face_fill_d = bpy.data.lights.new("bd_face_fill", type="AREA")
        face_fill_d.energy = 85.0
        face_fill_d.color = hex_to_linear_rgba("#7DD3FC" if lighting_mood in ("dramatic_lab", "neon_hype") else "#FFF1DF")[:3]
        face_fill_d.size = 1.4
        if hasattr(face_fill_d, "use_shadow"):
            face_fill_d.use_shadow = False
        face_fill = bpy.data.objects.new("bd_face_fill", face_fill_d)
        face_fill.location = (0.78, 1.28, 1.46)
        face_fill.rotation_euler = (math.radians(78), 0.0, math.radians(128))
        col.objects.link(face_fill)

        warm_rim_d = bpy.data.lights.new("bd_warm_rim", type="AREA")
        warm_rim_d.energy = 110.0
        warm_rim_d.color = hex_to_linear_rgba("#F59E0B")[:3]
        warm_rim_d.size = 1.2
        if hasattr(warm_rim_d, "use_shadow"):
            warm_rim_d.use_shadow = False
        warm_rim = bpy.data.objects.new("bd_warm_rim", warm_rim_d)
        warm_rim.location = (-1.15, -0.35, 1.85)
        warm_rim.rotation_euler = (math.radians(68), 0.0, math.radians(-38))
        col.objects.link(warm_rim)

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
        _add_box(col, "lv_side_l", (-4.2, 0.8, 2.6), (0.3, 10, 5.6), wall)
        _add_box(col, "lv_side_r", (4.2, 0.8, 2.6), (0.3, 10, 5.6), wall)
        _add_box(col, "lv_ceil", (0, 1.0, 5.15), (14, 12, 0.3), wall)

        _add_cyl(col, "lv_vault_outer", (0, 3.44, 1.48), 1.38, 0.26, steel, (90, 0, 0), 28, outline=cel_out)
        _add_cyl(col, "lv_vault_inner", (0, 3.36, 1.48), 1.12, 0.22, wall, (90, 0, 0), 28)
        for bi in range(12):
            ang = bi * (math.tau / 12.0)
            _add_cyl(col, f"lv_bolt_{bi}", (1.24 * math.cos(ang), 3.30, 1.48 + 1.24 * math.sin(ang)), 0.055, 0.12, gold, (90, 0, 0), 10)
        for ang in range(0, 360, 60):
            _add_box(col, f"lv_spoke_{ang}", (0, 3.22, 1.48), (0.88, 0.06, 0.06), gold, (0, ang, 0))
        _add_cyl(col, "lv_hub", (0, 3.20, 1.48), 0.18, 0.12, steel, (90, 0, 0), 16)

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
        _add_box(col, "st_sidewalk", (0, 1.35, 0.12), (34, 1.5, 0.24), curb, outline=cel_out)
        _add_box(col, "st_lawn", (0, 9.5, 0.05), (42, 16.0, 0.10), grass)

        # Taller rolling hills & distant treeline barrier (completely blocks low horizon gap)
        for hi, (hx, hy, rx, rz) in enumerate([(-6.5, 16.0, 8.0, 3.8), (0.5, 17.5, 10.0, 4.4), (7.0, 15.8, 7.8, 3.6)]):
            _add_sphere(col, f"st_hill_{hi}", (hx, hy, -0.4), 1.0, hill_m, u_seg=16, v_seg=10, scale=(rx, 4.0, rz))

        _add_box(col, "st_f_rail_t", (0, 2.35, 0.72), (18, 0.04, 0.06), fence_m)
        _add_box(col, "st_f_rail_b", (0, 2.35, 0.36), (18, 0.04, 0.06), fence_m)
        for px in [x * 0.45 for x in range(-16, 17)]:
            _add_box(col, f"st_fpick_{px:.2f}", (px, 2.35, 0.56), (0.11, 0.04, 0.75), fence_m)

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
        for lx in (-1.4, 1.4):
            _add_box(col, f"rs_ceil_lamp_{lx}", (lx, 1.4, 3.65), (0.95, 0.45, 0.06), warm_ceil)

        _add_box(col, "rs_counter", (0.0, 0.85, 0.46), (2.4, 0.65, 0.92), cnt, outline=cel_out)
        _add_box(col, "rs_pos_stand", (-0.65, 0.82, 0.96), (0.10, 0.10, 0.10), shelf_m)
        _add_box(col, "rs_pos", (-0.65, 0.82, 1.12), (0.38, 0.05, 0.26), neon)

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

        for ax, ac in ((-1.65, "#38BDF8"), (1.85, "#D946EF")):
            _add_box(col, f"rs_aisle_fr_{ax}", (ax, 2.45, 2.86), (1.45, 0.10, 0.34), banner_bg)
            _add_box(col, f"rs_aisle_ln_{ax}", (ax, 2.39, 2.86), (1.30, 0.03, 0.22), make_material(f"rs_an_{ax}", ac, render_style, "neon_emission", emission_strength=2.2))

    elif env_name == "city_skyline":
        roof_m = make_material("cs_roof", "#475569", render_style, "concrete", 0.85)
        b1 = make_material("cs_b1", "#1E293B", render_style, "concrete", 0.72)
        b2 = make_material("cs_b2", "#334155", render_style, "concrete", 0.72)
        b3 = make_material("cs_b3", "#0F172A", render_style, "concrete", 0.78)
        _add_box(col, "cs_rooftop", (0, 0.6, -0.15), (5.2, 4.4, 0.3), roof_m, outline=cel_out)
        _add_box(col, "cs_parapet", (0, 2.72, 0.15), (5.2, 0.16, 0.35), roof_m)
        _add_box(col, "cs_ground_deck", (0, 10.0, -3.5), (36, 22, 0.4), b3)

        # 8 grouped window materials for progressive `blackout_wave` animation (top-left -> bottom-right)
        win_zones: List[Tuple[Any, Any]] = []
        for zi in range(8):
            hex_c = "#38BDF8" if zi % 2 == 0 else "#FDE047"
            w_mat, w_em = _make_animated_emission_mat(f"cs_win_z_{zi}", hex_c, 2.0)
            win_zones.append((w_mat, w_em))
            if env_fx == "blackout_wave":
                n_f = max(8, num_frames)
                f_drop = max(2, int(round(n_f * (0.22 + zi * 0.085))))
                f_flick = min(n_f, f_drop + 2)
                f_dark = min(n_f, f_drop + 5)
                orig_rgba = hex_to_linear_rgba(hex_c, 1.0)
                dark_rgba = hex_to_linear_rgba("#0B1020", 1.0)
                w_em.inputs["Color"].default_value = orig_rgba
                w_em.inputs["Strength"].default_value = 2.3
                w_em.inputs["Color"].keyframe_insert("default_value", frame=1)
                w_em.inputs["Strength"].keyframe_insert("default_value", frame=1)
                w_em.inputs["Color"].keyframe_insert("default_value", frame=f_drop)
                w_em.inputs["Strength"].keyframe_insert("default_value", frame=f_drop)
                w_em.inputs["Strength"].default_value = 0.28
                w_em.inputs["Strength"].keyframe_insert("default_value", frame=f_flick)
                w_em.inputs["Strength"].default_value = 1.75
                w_em.inputs["Strength"].keyframe_insert("default_value", frame=min(n_f, f_flick + 1))
                w_em.inputs["Strength"].default_value = 0.10
                w_em.inputs["Color"].default_value = dark_rgba
                w_em.inputs["Strength"].keyframe_insert("default_value", frame=f_dark)
                w_em.inputs["Color"].keyframe_insert("default_value", frame=f_dark)
                w_em.inputs["Strength"].keyframe_insert("default_value", frame=n_f)

        towers = [
            (-4.2, 5.2, 8.8, 1.75, b1, True),
            (-1.9, 6.2, 11.4, 1.80, b2, True),
            (1.6, 5.8, 9.6, 1.70, b1, True),
            (3.9, 5.1, 8.2, 1.75, b2, True),
            (-5.8, 8.8, 12.2, 2.1, b3, True),
            (-3.0, 9.4, 14.5, 2.0, b1, True),
            (0.0, 9.0, 13.8, 2.2, b3, True),
            (2.8, 9.6, 12.8, 1.9, b2, True),
            (5.6, 8.6, 11.0, 2.1, b1, True),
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
                        # Sweep zone index from top-left (0) to bottom-right (7)
                        norm_x = max(0.0, min(1.0, (bx + 6.0) / 12.0))
                        norm_z = max(0.0, min(1.0, 1.0 - (wz_i / 5.0)))
                        zone_idx = min(7, int((norm_x * 0.55 + norm_z * 0.45) * 8))
                        _add_box(col, f"cs_w_{i}_{wz_i}_{wx}", (bx + wx, by - bw * 0.5 - 0.02, wz), (0.26, 0.04, 0.40), win_zones[zone_idx][0])

        # Stylized 5G Tower Mast on right foreground rooftop + sector panels + red warning beacon
        steel_5g = make_material("cs_5g_steel", "#94A3B8", render_style, "brushed_metal", 0.30, 0.85)
        panel_5g = make_material("cs_5g_panel", "#E2E8F0", render_style, "matte", 0.35)
        beacon_5g, beacon_em = _make_animated_emission_mat("cs_5g_beacon", "#EF4444", 3.2)
        if env_fx == "blackout_wave":
            beacon_em.inputs["Strength"].default_value = 3.5
            beacon_em.inputs["Strength"].keyframe_insert("default_value", frame=1)
            beacon_em.inputs["Strength"].default_value = 0.08
            beacon_em.inputs["Strength"].keyframe_insert("default_value", frame=max(4, int(num_frames * 0.65)))
        tx_5g, ty_5g, tz_5g = 1.48, 3.85, 0.20
        _add_cyl(col, "cs_5g_mast", (tx_5g, ty_5g, tz_5g + 1.45), 0.065, 2.9, steel_5g, segments=10)
        _add_box(col, "cs_5g_base", (tx_5g, ty_5g, tz_5g + 0.14), (0.42, 0.42, 0.28), steel_5g)
        for ang_deg in (-35, 25, 145):
            rad = math.radians(ang_deg)
            _add_box(col, f"cs_5g_sec_{ang_deg}", (tx_5g + 0.14 * math.sin(rad), ty_5g - 0.14 * math.cos(rad), tz_5g + 2.55), (0.14, 0.06, 0.44), panel_5g, (0, 0, ang_deg))
        _add_sphere(col, "cs_5g_beacon", (tx_5g, ty_5g, tz_5g + 2.95), 0.07, beacon_5g, u_seg=10, v_seg=8)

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
        _add_box(col, "fe_building", (0, 4.9, 2.1), (10.5, 3.2, 4.2), fac, outline=cel_out)
        for s_i, sx in enumerate((-3.2, 0.0, 3.2)):
            _add_gable_roof(col, f"fe_saw_{s_i}", (sx, 4.9, 4.18), 3.4, 3.3, 1.05, roof_m, outline=cel_out)
        for dx in (-1.35, 1.35):
            _add_box(col, f"fe_bay_fr_{dx}", (dx, 3.26, 1.05), (1.75, 0.10, 2.05), roof_m)
            _add_box(col, f"fe_bay_dr_{dx}", (dx, 3.22, 0.98), (1.50, 0.08, 1.85), door_m)
        _add_box(col, "fe_truss", (0, 3.45, 5.45), (5.2, 0.16, 0.18), roof_m)
        # Moved pipe flush against upper facade ABOVE bg_screen (zero screen obstruction!)
        _add_cyl(col, "fe_pipe_main", (0, 3.32, 4.08), 0.12, 9.6, pipe_m, (0, 90, 0), segments=12)
        for wx in (-3.6, 3.6):
            _add_box(col, f"fe_win_{wx}", (wx, 3.26, 2.75), (1.3, 0.08, 0.72), win_m)
        for tx in (-4.4, 4.4):
            _add_cyl(col, f"fe_tank_{tx}", (tx, 2.95, 1.75), 0.56, 3.5, tank, (0, 0, 0), 18, outline=cel_out)
        for sx in (-2.4, 2.4):
            _add_cyl(col, f"fe_stack_{sx}", (sx, 5.9, 5.2), 0.34, 4.2, roof_m, segments=14)
        _add_box(col, "fe_horizon", (0, 13.5, 1.4), (30, 1.0, 2.8), hill_m)

    elif env_name == "space_orbit":
        _build_space_orbit(col, render_style, env_fx=env_fx, num_frames=num_frames)

    elif env_name == "street_traffic":
        _build_street_traffic(col, render_style, cel_out=cel_out, num_frames=num_frames)

    elif env_name == "macro_device":
        _build_macro_device(col, render_style, cel_out=cel_out, device_type=str(device_type or "phone"))

    # Mount all screens onto calibrated slots (with macro_device & anti-occlusion overrides)
    for idx, sc_asset in enumerate(screens_assets):
        sl_name = sc_asset.get("slot") or "bg_screen"
        ov = screen_slot_overrides.get(idx) if screen_slot_overrides else None
        slot_tf = get_effective_screen_slot(env_name, sl_name, device_type=device_type, override=ov)
        if idx > 0 and sl_name == "bg_screen" and not ov:
            slot_tf["loc"] = [slot_tf["loc"][0] + idx * 1.4, slot_tf["loc"][1], slot_tf["loc"][2]]
        _mount_screen(
            col,
            f"VC_Screen_{idx}",
            sc_asset,
            slot_tf,
            render_style,
            no_tv_bezel=(env_name == "macro_device"),
        )

    return cfg
