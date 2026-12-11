#!/usr/bin/env python3
"""
Headless Blender Shot Renderer for VideoCraft-Vault v5.0.
Runs inside Blender (`blender --background --python engine/blender_studio/render_shot.py -- ...`)
and renders one or more 3D shots in a single Blender launch using clean factory resets.
"""
import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any, Dict, List

import bpy  # type: ignore

STUDIO_DIR = Path(__file__).resolve().parent
ENGINE_DIR = STUDIO_DIR.parent
if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

from blender_studio.blender_env import configure_eevee, enable_compositor_denoise  # noqa: E402
from blender_studio.camera_director import setup_camera  # noqa: E402
from blender_studio.character_rig import build_character  # noqa: E402
from blender_studio.environments import ENV_CATALOG, build_environment, estimate_screen_bounds  # noqa: E402
from blender_studio.props_and_fx import build_props_and_fx  # noqa: E402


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
    )
    enable_compositor_denoise(scene, enabled=not is_precheck, profile=profile)

    screens_assets = list(shot_assets.get("screens") or [])
    env_cfg = build_environment(env_name, render_style, lighting_mood, screens_assets, scene=scene)
    build_props_and_fx(
        env_cfg,
        shot.get("props") or [],
        shot.get("fx") or [],
        render_style=render_style,
        num_frames=num_frames,
        scene=scene,
    )

    # Compute actor world positions first so `look_at` targets another actor accurately
    actor_locs: Dict[str, Any] = {}
    for a in shot.get("actors") or []:
        sl = a.get("slot") or "center_hero"
        base_loc = list(env_cfg["slots"].get(sl, env_cfg["slots"]["center_hero"])["loc"])
        off = a.get("offset") or [0.0, 0.0, 0.0]
        actor_locs[a["id"]] = (base_loc[0] + float(off[0]), base_loc[1] + float(off[1]), base_loc[2] + float(off[2]))

    start_fr = max(0, int(round(float(shot["start_s"]) * fps)))
    env_slice = envelope_frames[start_fr : start_fr + num_frames] if envelope_frames else [0.0] * num_frames
    if len(env_slice) < num_frames:
        env_slice = env_slice + [0.0] * (num_frames - len(env_slice))

    view_spec = dict(env_cfg["cam_views"].get(cam_view, ENV_CATALOG[env_name]["cam_views"]["hero_med"]))
    shot_screens = shot.get("screens") or []
    if shot_screens:
        bounds_list = [
            (
                estimate_screen_bounds(env_name, cam_view, sc.get("slot", "bg_screen"), sc["template"], view_override=view_spec),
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
            scr_loc = env_cfg["slots"].get(sl_name, env_cfg["slots"].get("bg_screen", {})).get("loc")
            if scr_loc:
                tgt = list(view_spec["target"])
                view_spec["target"] = [
                    round(tgt[0] * 0.45 + float(scr_loc[0]) * 0.55, 3),
                    round(tgt[1] * 0.50 + float(scr_loc[1]) * 0.50, 3),
                    round(tgt[2] * 0.45 + float(scr_loc[2]) * 0.55, 3),
                ]
            print(f"[AUTO_CAM_TIGHTEN] {shot['id']} screen_ratio={max_ratio*100:.1f}% < 32% -> lens {old_lens}->{new_lens}")
            max_b = estimate_screen_bounds(env_name, cam_view, best_sc.get("slot", "bg_screen"), best_sc["template"], view_override=view_spec)

        # Pull camera back if screen bezel overflows horizontal safe bounds [0.04..0.96]
        if max_b["left_u"] < 0.98 and max_b["right_u"] > 0.02 and (max_b["left_u"] < 0.04 or max_b["right_u"] > 0.96):
            orig_loc = [float(x) for x in view_spec["loc"]]
            tgt = [float(x) for x in view_spec["target"]]
            sl_name = best_sc.get("slot", "bg_screen")
            scr_loc = env_cfg["slots"].get(sl_name, env_cfg["slots"].get("bg_screen", {})).get("loc")
            if scr_loc:
                tgt[0] = round(tgt[0] * 0.4 + float(scr_loc[0]) * 0.6, 3)
            for mult in (1.12, 1.24, 1.38, 1.54, 1.72, 1.90):
                cand_view = {
                    "loc": [round(tgt[i] + (orig_loc[i] - tgt[i]) * mult, 3) for i in range(3)],
                    "target": tgt,
                    "lens": float(view_spec.get("lens", 34.0)),
                }
                cb = estimate_screen_bounds(env_name, cam_view, sl_name, best_sc["template"], view_override=cand_view)
                view_spec = cand_view
                if cb["left_u"] >= 0.05 and cb["right_u"] <= 0.95:
                    print(f"[AUTO_CAM_PULLBACK] {shot['id']} bezel clipped ({max_b['left_u']}..{max_b['right_u']}) -> pullback {mult:.2f}x ({cb['left_u']}..{cb['right_u']})")
                    break

    actors_assets = shot_assets.get("actors") or {}
    for a in shot.get("actors") or []:
        aid = str(a["id"])
        sl = a.get("slot") or "center_hero"
        slot_tf = env_cfg["slots"].get(sl, env_cfg["slots"]["center_hero"])
        look_key = a.get("look_at")
        look_target = actor_locs.get(look_key) if look_key and look_key in actor_locs else None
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
    parser = argparse.ArgumentParser(description="Blender Headless Shot Renderer v5.0")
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
