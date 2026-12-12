#!/usr/bin/env python3
"""
Headless Blender Shot Renderer for VideoCraft-Vault v6.0.
Runs inside Blender (`blender --background --python engine/blender_studio/render_shot.py -- ...`)
and renders one or more 3D shots in a single Blender launch using clean factory resets.
Includes v6.0 geometric pre-render guards:
- Actor Frame-Margin Check (x in [8%..92%], zero half-cropped actors)
- Head-vs-Screen Occlusion Check (raises screen Z or shifts actor to eliminate head/text overlap)
"""
import argparse
import json
import math
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import bpy  # type: ignore

STUDIO_DIR = Path(__file__).resolve().parent
ENGINE_DIR = STUDIO_DIR.parent
if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

from blender_studio.blender_env import configure_eevee, enable_compositor_denoise  # noqa: E402
from blender_studio.camera_director import setup_camera  # noqa: E402
from blender_studio.cartoon_actor_rig import build_cartoon_character, spawn_crowd  # noqa: E402
from blender_studio.cartoon_gags import build_cartoon_gags  # noqa: E402
from blender_studio.character_rig import build_character  # noqa: E402
from blender_studio.environments import ENV_CATALOG, build_environment, estimate_screen_bounds, get_effective_screen_slot  # noqa: E402
from blender_studio.props_and_fx import build_props_and_fx  # noqa: E402


def _cam_basis(view_spec: Dict[str, Any]) -> Tuple[List[float], List[float], List[float], List[float], float, float]:
    cam_loc = [float(x) for x in view_spec["loc"]]
    tgt = [float(x) for x in view_spec["target"]]
    lens = float(view_spec.get("lens", 36.0))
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
    return cam_loc, fwd, right, cam_up, half_tan_x, half_tan_y


def _project_uv(pt: Tuple[float, float, float], view_spec: Dict[str, Any]) -> Tuple[float, float, float]:
    cam_loc, fwd, right, cam_up, half_tan_x, half_tan_y = _cam_basis(view_spec)
    d = [pt[i] - cam_loc[i] for i in range(3)]
    z_cam = sum(d[i] * fwd[i] for i in range(3))
    if z_cam <= 0.15:
        return (0.5, 0.5, z_cam)
    x_cam = sum(d[i] * right[i] for i in range(3))
    y_cam = sum(d[i] * cam_up[i] for i in range(3))
    u = 0.5 * (x_cam / (z_cam * half_tan_x) + 1.0)
    v = 0.5 * (1.0 - y_cam / (z_cam * half_tan_y))
    return (u, v, z_cam)


def _actor_head_uv_box(loc: Tuple[float, float, float], pose: str, view_spec: Dict[str, Any]) -> Tuple[float, float, float, float]:
    hip_z = 0.50 if pose == "sit_desk_lean" else (0.32 if pose == "sit_curb_sad" else 0.70)
    head_cz = loc[2] + hip_z + 0.84
    r_x, r_z = 0.28, 0.28
    pts = [
        (loc[0] - r_x, loc[1], head_cz - r_z),
        (loc[0] + r_x, loc[1], head_cz - r_z),
        (loc[0] - r_x, loc[1], head_cz + r_z),
        (loc[0] + r_x, loc[1], head_cz + r_z),
    ]
    uvs = [_project_uv(p, view_spec) for p in pts]
    return (min(p[0] for p in uvs), max(p[0] for p in uvs), min(p[1] for p in uvs), max(p[1] for p in uvs))


def render_single_shot(
    shot: Dict[str, Any],
    meta: Dict[str, Any],
    cast: Dict[str, Any],
    shot_assets: Dict[str, Any],
    envelope_frames: List[float],
    out_path: Path,
    mode: str,
    samples: int,
    width: int = 720,
    height: int = 1280,
    profile: str = "laptop_4gb",
    precheck_width: int = 270,
    precheck_height: int = 480,
) -> float:
    t0 = time.perf_counter()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    fps = int(meta.get("fps", 30))
    dur_s = max(0.25, float(shot["end_s"]) - float(shot["start_s"]))
    num_frames = int(shot_assets.get("num_frames") or max(1, int(round(dur_s * fps))))

    render_style = str(shot.get("render_style_override") or meta["world_render_style"])
    env_name = str(shot["env"])
    lighting_mood = str(shot.get("lighting_mood", "bright_day"))
    cam_view = str(shot.get("cam_view", "hero_med"))
    cam_move = str(shot.get("cam_move", "static_breathe"))
    env_fx = shot.get("env_fx")
    device_type = shot.get("device_type")

    is_precheck = (mode == "precheck")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    configure_eevee(
        scene,
        width=width,
        height=height,
        fps=fps,
        samples=samples,
        is_precheck=is_precheck,
        output_path=out_path,
        profile=profile,
        precheck_width=precheck_width,
        precheck_height=precheck_height,
        render_style=render_style,
    )
    enable_compositor_denoise(scene, enabled=not is_precheck, profile=profile, render_style=render_style)

    env_cfg = ENV_CATALOG[env_name]
    view_spec = dict(env_cfg["cam_views"].get(cam_view, env_cfg["cam_views"].get("hero_med")))
    shot_screens = shot.get("screens") or []
    screen_slot_overrides: Dict[int, Dict[str, Any]] = {}

    if shot_screens and env_name != "macro_device":
        bounds_list = [
            (
                estimate_screen_bounds(
                    env_name, cam_view, sc.get("slot", "bg_screen"), sc["template"],
                    view_override=view_spec, device_type=device_type,
                ),
                sc,
            )
            for sc in shot_screens
        ]
        max_b, best_sc = max(bounds_list, key=lambda x: x[0]["width_ratio"])
        max_ratio = float(max_b["width_ratio"])
        if max_ratio > 0.05 and max_ratio < 0.32:
            old_lens = float(view_spec.get("lens", 36.0))
            new_lens = min(56.0, round(old_lens * (0.38 / max(max_ratio, 0.12)), 1))
            view_spec["lens"] = new_lens
            sl_name = best_sc.get("slot", "bg_screen")
            scr_loc = get_effective_screen_slot(env_name, sl_name, device_type=device_type).get("loc")
            if scr_loc:
                tgt = list(view_spec["target"])
                view_spec["target"] = [
                    round(tgt[0] * 0.45 + float(scr_loc[0]) * 0.55, 3),
                    round(tgt[1] * 0.50 + float(scr_loc[1]) * 0.50, 3),
                    round(tgt[2] * 0.45 + float(scr_loc[2]) * 0.55, 3),
                ]
            print(f"[AUTO_CAM_TIGHTEN] {shot['id']} screen_ratio={max_ratio*100:.1f}% < 32% -> lens {old_lens}->{new_lens}")
            max_b = estimate_screen_bounds(
                env_name, cam_view, best_sc.get("slot", "bg_screen"), best_sc["template"],
                view_override=view_spec, device_type=device_type,
            )

        if max_b["left_u"] < 0.98 and max_b["right_u"] > 0.02 and (max_b["left_u"] < 0.04 or max_b["right_u"] > 0.96):
            orig_loc = [float(x) for x in view_spec["loc"]]
            tgt = [float(x) for x in view_spec["target"]]
            sl_name = best_sc.get("slot", "bg_screen")
            scr_loc = get_effective_screen_slot(env_name, sl_name, device_type=device_type).get("loc")
            if scr_loc:
                tgt[0] = round(tgt[0] * 0.4 + float(scr_loc[0]) * 0.6, 3)
            for mult in (1.12, 1.24, 1.38, 1.54, 1.72, 1.90):
                cand_view = {
                    "loc": [round(tgt[i] + (orig_loc[i] - tgt[i]) * mult, 3) for i in range(3)],
                    "target": tgt,
                    "lens": float(view_spec.get("lens", 34.0)),
                }
                cb = estimate_screen_bounds(
                    env_name, cam_view, sl_name, best_sc["template"],
                    view_override=cand_view, device_type=device_type,
                )
                view_spec = cand_view
                if cb["left_u"] >= 0.05 and cb["right_u"] <= 0.95:
                    print(f"[AUTO_CAM_PULLBACK] {shot['id']} bezel clipped ({max_b['left_u']}..{max_b['right_u']}) -> pullback {mult:.2f}x ({cb['left_u']}..{cb['right_u']})")
                    break

    # Compute initial actor world positions & enforce v6.0 Actor Frame-Margin Check [8%..92%]
    actor_specs = [dict(a) for a in (shot.get("actors") or [])]
    actor_locs: Dict[str, Tuple[float, float, float]] = {}
    for a in actor_specs:
        sl = a.get("slot") or "center_hero"
        base_loc = list(env_cfg["slots"].get(sl, env_cfg["slots"]["center_hero"])["loc"])
        off = list(a.get("offset") or [0.0, 0.0, 0.0])
        loc = (base_loc[0] + float(off[0]), base_loc[1] + float(off[1]), base_loc[2] + float(off[2]))

        if cam_view != "screen_closeup" and env_name not in ("macro_device", "multi_town_aerial") and a.get("pose") != "brawl_punch":
            u_l, u_r, _v_t, _v_b = _actor_head_uv_box(loc, str(a.get("pose", "stand_idle")), view_spec)
            if u_l < 0.08 or u_r > 0.92:
                # Nudge actor X gently toward center so head/torso remain fully inside [8%..92%]
                for step_dx in (0.14, 0.28, 0.42, 0.56):
                    sign = 1.0 if u_l < 0.08 else -1.0
                    cand_off = [off[0] + sign * step_dx, off[1], off[2]]
                    cand_loc = (base_loc[0] + cand_off[0], base_loc[1] + cand_off[1], base_loc[2] + cand_off[2])
                    cu_l, cu_r, _, _ = _actor_head_uv_box(cand_loc, str(a.get("pose", "stand_idle")), view_spec)
                    if cu_l >= 0.08 and cu_r <= 0.92:
                        a["offset"] = cand_off
                        loc = cand_loc
                        print(f"[AUTO_ACTOR_MARGIN] {shot['id']} actor '{a['id']}' nudged dx={sign * step_dx:+.2f}m -> u=[{cu_l:.2f}..{cu_r:.2f}]")
                        break
                else:
                    # Fallback: gentle 1.18x camera pullback keeping target centered
                    orig_loc = [float(x) for x in view_spec["loc"]]
                    tgt = [float(x) for x in view_spec["target"]]
                    view_spec["loc"] = [round(tgt[i] + (orig_loc[i] - tgt[i]) * 1.18, 3) for i in range(3)]
                    print(f"[AUTO_ACTOR_MARGIN] {shot['id']} actor '{a['id']}' near frame edge ({u_l:.2f}..{u_r:.2f}) -> camera pullback 1.18x")
        actor_locs[a["id"]] = loc

    # v6.0 Head-vs-Screen Occlusion Check: raise screen Z if actor head overlaps projected screen text box
    if shot_screens and actor_specs and env_name != "macro_device":
        for s_idx, sc in enumerate(shot_screens):
            sl_name = sc.get("slot", "bg_screen")
            base_slot = get_effective_screen_slot(env_name, sl_name, device_type=device_type)
            sb = estimate_screen_bounds(
                env_name, cam_view, sl_name, sc["template"],
                view_override=view_spec, device_type=device_type,
            )
            overlaps = False
            for a in actor_specs:
                au_l, au_r, av_t, av_b = _actor_head_uv_box(actor_locs[a["id"]], str(a.get("pose", "stand_idle")), view_spec)
                if (au_r > sb["left_u"] + 0.03 and au_l < sb["right_u"] - 0.03) and (av_b > sb["top_v"] + 0.02 and av_t < sb["bottom_v"] - 0.02):
                    overlaps = True
                    break
            if overlaps:
                for dz in (0.35, 0.55, 0.78):
                    cand_slot = dict(base_slot)
                    cand_loc = list(base_slot["loc"])
                    cand_loc[2] = round(cand_loc[2] + dz, 3)
                    cand_slot["loc"] = cand_loc
                    csb = estimate_screen_bounds(
                        env_name, cam_view, sl_name, sc["template"],
                        view_override=view_spec, device_type=device_type, slot_override=cand_slot,
                    )
                    still_hit = False
                    for a in actor_specs:
                        au_l, au_r, av_t, av_b = _actor_head_uv_box(actor_locs[a["id"]], str(a.get("pose", "stand_idle")), view_spec)
                        if (au_r > csb["left_u"] + 0.03 and au_l < csb["right_u"] - 0.03) and (av_b > csb["top_v"] + 0.02 and av_t < csb["bottom_v"] - 0.02):
                            still_hit = True
                            break
                    if not still_hit and csb["top_v"] >= 0.04:
                        screen_slot_overrides[s_idx] = cand_slot
                        print(f"[AUTO_HEAD_SCREEN_CLEAR] {shot['id']} raised screen {s_idx} +{dz:.2f}m to clear actor head")
                        break

    screens_assets = list(shot_assets.get("screens") or [])
    env_cfg = build_environment(
        env_name,
        render_style,
        lighting_mood,
        screens_assets,
        scene=scene,
        env_fx=env_fx,
        device_type=device_type,
        num_frames=num_frames,
        screen_slot_overrides=screen_slot_overrides or None,
        faction_theme=shot.get("faction_theme"),
        town_state=shot.get("town_state"),
        iron_gate=bool(shot.get("iron_gate", False)),
        diorama_assets=shot_assets.get("diorama"),
    )
    build_props_and_fx(
        env_cfg,
        shot.get("props") or [],
        shot.get("fx") or [],
        render_style=render_style,
        num_frames=num_frames,
        scene=scene,
    )

    start_fr = max(0, int(round(float(shot["start_s"]) * fps)))
    env_slice = envelope_frames[start_fr : start_fr + num_frames] if envelope_frames else [0.0] * num_frames
    if len(env_slice) < num_frames:
        env_slice = env_slice + [0.0] * (num_frames - len(env_slice))

    # Map dead_at_frame from overhead_energy_bar gags draining to 0%
    dead_frames: Dict[str, int] = {}
    for g in shot.get("gags") or []:
        if g.get("type") == "overhead_energy_bar" and float(g.get("end_pct", 100.0)) <= 0.0:
            target_aid = str(g.get("actor_id") or "")
            if target_aid:
                dead_frames[target_aid] = max(4, int(round(num_frames * 0.42)))

    actors_assets = shot_assets.get("actors") or {}
    actor_handles: Dict[str, Any] = {}
    for a in actor_specs:
        aid = str(a["id"])
        sl = a.get("slot") or "center_hero"
        slot_tf = env_cfg["slots"].get(sl, env_cfg["slots"]["center_hero"])
        look_key = a.get("look_at")
        look_target = actor_locs.get(look_key) if look_key and look_key in actor_locs else None
        if render_style == "cartoon_diorama":
            actor_handles[aid] = build_cartoon_character(
                actor_spec=a,
                cast_spec=cast[aid],
                slot_tf=slot_tf,
                asset_paths=actors_assets[aid],
                envelope_slice=env_slice,
                num_frames=num_frames,
                render_style=render_style,
                look_target_loc=look_target,
                cam_loc=tuple(float(x) for x in view_spec["loc"]),
                cam_view=cam_view,
                dead_at_frame=dead_frames.get(aid),
            )
        else:
            build_character(
                actor_spec=a,
                cast_spec=cast[aid],
                slot_tf=slot_tf,
                asset_paths=actors_assets[aid],
                envelope_slice=env_slice,
                num_frames=num_frames,
                render_style=render_style,
                look_target_loc=look_target,
                lighting_mood=lighting_mood,
                cam_loc=tuple(float(x) for x in view_spec["loc"]),
                cam_view=cam_view,
            )

    if render_style == "cartoon_diorama":
        build_cartoon_gags(
            gags=shot.get("gags") or [],
            gag_assets=list(shot_assets.get("gags") or []),
            env_cfg=env_cfg,
            actor_handles=actor_handles,
            render_style=render_style,
            num_frames=num_frames,
            scene=scene,
            cam_loc=tuple(float(x) for x in view_spec["loc"]),
        )
        crowd_n = int(shot.get("crowd_count") or (8 if env_name == "multi_town_aerial" else 0))
        if crowd_n > 0 or env_name == "multi_town_aerial":
            spawn_crowd(
                scene=scene,
                col=scene.collection,
                env_name=env_name,
                crowd_count=crowd_n,
                faction_theme=str(shot.get("faction_theme") or "mixed"),
                hero_locs=list(actor_locs.values()),
                cam_loc=tuple(float(x) for x in view_spec["loc"]),
                num_frames=num_frames,
                seed=100 + sum(ord(c) for c in str(shot["id"])),
                crowd_face_paths=(shot_assets.get("diorama") or {}).get("crowd_faces"),
            )

    setup_camera(
        scene,
        view_spec,
        cam_move=cam_move,
        num_frames=num_frames,
        fps=fps,
        enable_dof=(not is_precheck and profile != "laptop_4gb"),
    )

    if is_precheck:
        mid_f = max(1, num_frames // 2)
        scene.frame_start = mid_f
        scene.frame_end = mid_f
        scene.frame_set(mid_f)
        bpy.ops.render.render(write_still=True)
    else:
        scene.frame_start = 1
        scene.frame_end = num_frames
        scene.frame_set(1)
        bpy.ops.render.render(animation=True)

    dt = time.perf_counter() - t0
    res_lbl = f"{precheck_width}x{precheck_height}" if is_precheck else f"{width}x{height}"
    eff_samples = 4 if is_precheck else samples
    print(f"[SHOT_DONE] id={shot['id']} mode={mode} style={render_style} res={res_lbl} samples={eff_samples} frames={num_frames} sec={dt:.2f}")
    return dt


def main() -> int:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
    parser = argparse.ArgumentParser(description="Blender Headless Shot Renderer v6.0")
    parser.add_argument("--manifest", required=True, help="JSON job manifest with story + resolved shot assets + targets")
    args = parser.parse_args(argv)

    job = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    story = job["story"]
    meta = story["meta"]
    cast = story["cast"]
    envelope_frames = job.get("envelope_frames") or []
    mode = job["mode"]
    samples = int(job.get("samples", 8))
    width = int(job.get("render_width", 720))
    height = int(job.get("render_height", 1280))
    profile = str(job.get("profile", "laptop_4gb"))
    shots_by_id = {s["id"]: s for s in story["shots"]}

    for task in job["tasks"]:
        sid = task["shot_id"]
        render_single_shot(
            shot=shots_by_id[sid],
            meta=meta,
            cast=cast,
            shot_assets=task["assets"],
            envelope_frames=envelope_frames,
            out_path=Path(task["output_path"]),
            mode=mode,
            samples=samples,
            width=width,
            height=height,
            profile=profile,
            precheck_width=int(task.get("precheck_width", 270)),
            precheck_height=int(task.get("precheck_height", 480)),
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
