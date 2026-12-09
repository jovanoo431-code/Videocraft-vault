#!/usr/bin/env python3
"""
9:16 Portrait Camera Director (1080x1920) anchored to Semantic Stage Views.
Supports smooth Bezier eases, micro-breathing, dutch punch, drone flyover,
and exponentially-decaying impact shake without fighting TRACK_TO constraints.
"""
import math
from typing import Any, Dict

try:
    import bpy  # type: ignore
    HAS_BPY = True
except ImportError:
    HAS_BPY = False

if HAS_BPY:
    from .blender_env import set_keyframe_interpolation


CAM_MOVES = (
    "static_breathe",
    "push_in",
    "pull_back",
    "orbit_left",
    "orbit_right",
    "crane_up",
    "pan_reveal",
    "drone_flyover",
    "dutch_punch",
    "impact_shake",
)


def setup_camera(
    scene: Any,
    view_spec: Dict[str, Any],
    cam_move: str = "static_breathe",
    num_frames: int = 75,
    fps: int = 30,
    enable_dof: bool = True,
) -> Any:
    if not HAS_BPY:
        raise RuntimeError("setup_camera must run inside Blender")
    col = scene.collection

    loc0 = [float(x) for x in view_spec["loc"]]
    tgt0 = [float(x) for x in view_spec["target"]]
    lens0 = float(view_spec.get("lens", 38.0))

    target = bpy.data.objects.new("VC_CameraTarget", None)
    target.location = tuple(tgt0)
    col.objects.link(target)

    cam_data = bpy.data.cameras.new("VC_Camera")
    cam_data.sensor_fit = "VERTICAL"
    cam_data.sensor_height = 36.0
    cam_data.lens = lens0
    cam_data.clip_start = 0.05
    cam_data.clip_end = 200.0
    if enable_dof and hasattr(cam_data, "dof"):
        cam_data.dof.use_dof = True
        cam_data.dof.focus_object = target
        cam_data.dof.aperture_fstop = 4.0

    cam = bpy.data.objects.new("VC_Camera", cam_data)
    cam.location = tuple(loc0)
    col.objects.link(cam)

    tr = cam.constraints.new(type="TRACK_TO")
    tr.target = target
    tr.track_axis = "TRACK_NEGATIVE_Z"
    tr.up_axis = "UP_Y"
    scene.camera = cam

    n_f = max(2, int(num_frames))
    dx = loc0[0] - tgt0[0]
    dy = loc0[1] - tgt0[1]
    dz = loc0[2] - tgt0[2]
    dist = math.sqrt(dx * dx + dy * dy + dz * dz)

    if cam_move == "static_breathe":
        cam.keyframe_insert("location", frame=1)
        cam.location = (loc0[0] + 0.04, loc0[1] + 0.06, loc0[2] + 0.04)
        cam.keyframe_insert("location", frame=max(2, n_f // 2))
        cam.location = tuple(loc0)
        cam.keyframe_insert("location", frame=n_f)

    elif cam_move == "push_in":
        cam.keyframe_insert("location", frame=1)
        cam.location = (
            tgt0[0] + dx * 0.78,
            tgt0[1] + dy * 0.78,
            tgt0[2] + dz * 0.86,
        )
        cam.keyframe_insert("location", frame=n_f)

    elif cam_move == "pull_back":
        cam.keyframe_insert("location", frame=1)
        cam.location = (
            tgt0[0] + dx * 1.24,
            tgt0[1] + dy * 1.24,
            tgt0[2] + dz * 1.12,
        )
        cam.keyframe_insert("location", frame=n_f)

    elif cam_move in ("orbit_left", "orbit_right"):
        sign = -1.0 if cam_move == "orbit_left" else 1.0
        base_ang = math.atan2(dy, dx)
        rad_xy = math.hypot(dx, dy)
        steps = 6
        for i in range(steps + 1):
            frac = i / steps
            fr = 1 + int(round(frac * (n_f - 1)))
            ang = base_ang + sign * math.radians(16.0) * frac
            cam.location = (tgt0[0] + rad_xy * math.cos(ang), tgt0[1] + rad_xy * math.sin(ang), loc0[2])
            cam.keyframe_insert("location", frame=fr)

    elif cam_move == "crane_up":
        cam.location = (loc0[0], loc0[1], max(0.35, loc0[2] - 0.55))
        cam.keyframe_insert("location", frame=1)
        cam.location = (loc0[0], loc0[1] * 1.05, loc0[2] + 0.58)
        cam.keyframe_insert("location", frame=n_f)

    elif cam_move == "pan_reveal":
        target.location = (tgt0[0] - 0.75, tgt0[1], tgt0[2])
        target.keyframe_insert("location", frame=1)
        target.location = (tgt0[0] + 0.35, tgt0[1], tgt0[2])
        target.keyframe_insert("location", frame=n_f)
        cam.location = (loc0[0] - 0.35, loc0[1], loc0[2])
        cam.keyframe_insert("location", frame=1)
        cam.location = (loc0[0] + 0.25, loc0[1], loc0[2])
        cam.keyframe_insert("location", frame=n_f)

    elif cam_move == "drone_flyover":
        cam.location = (loc0[0] - 0.85, loc0[1] - 0.9, loc0[2] + 0.45)
        cam.keyframe_insert("location", frame=1)
        cam.location = (loc0[0] + 0.85, loc0[1] + 1.4, max(1.6, loc0[2] - 0.75))
        cam.keyframe_insert("location", frame=n_f)

    elif cam_move == "dutch_punch":
        cam_data.lens = lens0
        cam_data.keyframe_insert("lens", frame=1)
        cam_data.lens = lens0 * 1.16
        cam_data.keyframe_insert("lens", frame=min(n_f, 10))
        cam_data.lens = lens0 * 1.06
        cam_data.keyframe_insert("lens", frame=n_f)

    elif cam_move == "impact_shake":
        shake_frames = min(n_f, 24)
        for fr in range(1, shake_frames + 1, 2):
            t = (fr - 1) / float(fps)
            decay = math.exp(-5.2 * t)
            amp = 0.085 * decay * max(0.7, dist / 4.0)
            sx = amp * math.sin(fr * 2.4)
            sz = amp * 0.75 * math.cos(fr * 3.1)
            cam.location = (loc0[0] + sx, loc0[1], loc0[2] + sz)
            target.location = (tgt0[0] + sx * 0.4, tgt0[1], tgt0[2] + sz * 0.4)
            cam.keyframe_insert("location", frame=fr)
            target.keyframe_insert("location", frame=fr)
        cam.location = (loc0[0], loc0[1], loc0[2])
        target.location = tuple(tgt0)
        cam.keyframe_insert("location", frame=n_f)
        target.keyframe_insert("location", frame=n_f)

    set_keyframe_interpolation(cam, "BEZIER", "AUTO_CLAMPED")
    set_keyframe_interpolation(target, "BEZIER", "AUTO_CLAMPED")
    set_keyframe_interpolation(cam_data, "BEZIER", "AUTO_CLAMPED")
    return cam
