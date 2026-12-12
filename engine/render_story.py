#!/usr/bin/env python3
"""
Unified v5.3 3D Viral Shorts Studio Orchestrator (`engine/render_story.py`).
- Validates storyboard via `sanitize_story.py`
- Generates host-Python Pillow assets (faces + outfits + animated mobile-first screens)
- `--precheck`: builds BOTH `tmp/_precheck_<slug>.jpg` (270x480 full grid) AND
  `tmp/_precheck_hd_<slug>.jpg` (540x960 HD inspection grid for S01, rehook, screens, dialogue)
- `--render`: SHA-256 per-shot cache (`out/shots_cache/`, 720x1280 @ 8 samples + GPU OIDN + FOG_GLOW),
  broadcast VO (-14 LUFS) + deterministic curated SFX + auto music ducking (-20 dB + 1.2s Beat-4 drop),
  0-token Remotion captions (`viral-3d-pop` + `ComicImpactCard`),
  and `qc_gate.py --profile youtube_shorts_3d` -> `READY_FOR_YOUTUBE` + auto-cleanup!
"""
import argparse
import hashlib
import json
import math
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFont

ENGINE_DIR = Path(__file__).resolve().parent
REPO_ROOT = ENGINE_DIR.parent
REMOTION_DIR = ENGINE_DIR / "remotion"

if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

from blender_studio.blender_env import find_blender, probe_blender_version  # noqa: E402
from blender_studio.cartoon_actor_rig import (  # noqa: E402
    generate_cartoon_face_sequence,
    generate_crowd_face_pngs,
    generate_egg_outfit_texture,
)
from blender_studio.cartoon_gags import prepare_gag_assets  # noqa: E402
from blender_studio.character_rig import generate_actor_face_sequence, generate_outfit_texture  # noqa: E402
from blender_studio.diorama_world import (  # noqa: E402
    DIORAMA_ENV_CATALOG,
    generate_brand_sign_png,
    generate_chalkboard_default_png,
    generate_district_sign_png,
)
from blender_studio.screen_animator import generate_screen_sequence  # noqa: E402
from compile_story_captions import compile_captions  # noqa: E402
from qc_gate import run_qc  # noqa: E402
from sanitize_story import sanitize_storyboard  # noqa: E402
from sfx_bootstrap import bootstrap_sfx_manifest  # noqa: E402


def _run_cmd(cmd: List[str], cwd: Optional[Path] = None, capture: bool = False) -> subprocess.CompletedProcess:
    res = subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        capture_output=capture,
        text=True,
        check=False,
        shell=(sys.platform == "win32" and cmd[0].lower() in ("npx", "npm")),
    )
    if res.returncode != 0:
        tail = (res.stderr or res.stdout or "")[-1200:] if capture else ""
        raise RuntimeError(f"Command failed ({res.returncode}): {' '.join(cmd)}\n{tail}")
    return res


def _resolve_path(raw: str, story_dir: Path) -> Path:
    p = Path(raw)
    if p.is_absolute():
        return p
    cand = story_dir / p
    if cand.exists():
        return cand
    return REPO_ROOT / p


def _probe_video_duration(mp4: Path) -> float:
    res = _run_cmd(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=duration", "-of", "default=nw=1:nk=1", str(mp4)],
        capture=True,
    )
    return float(res.stdout.strip())


def _shot_hash(
    shot: Dict[str, Any],
    meta: Dict[str, Any],
    cast: Dict[str, Any],
    env_slice: List[float],
    samples: int,
    render_res: str = "720x1280",
    profile: str = "laptop_4gb",
) -> str:
    relevant_cast = {a["id"]: cast[a["id"]] for a in (shot.get("actors") or []) if a["id"] in cast}
    has_speaker = any(bool(a.get("speaking")) for a in (shot.get("actors") or []))
    ver_tag = "7.0.0" if meta["world_render_style"] == "cartoon_diorama" else "6.0.0"
    shot_for_hash = {k: v for k, v in shot.items() if k != "transition_in"}
    payload = {
        "v": ver_tag,
        "shot": shot_for_hash,
        "world_render_style": meta["world_render_style"],
        "fps": meta.get("fps", 30),
        "samples": samples,
        "render_res": render_res,
        "profile": profile,
        "cast": relevant_cast,
        "env_slice": env_slice if has_speaker else [],
    }
    raw = json.dumps(payload, sort_keys=True, ensure_ascii=True).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:12]


def _prepare_shot_assets(
    shot: Dict[str, Any],
    cast: Dict[str, Any],
    envelope_frames: List[float],
    assets_root: Path,
    fps: int,
    precheck_only: bool,
    render_style: str = "hybrid_textured",
) -> Dict[str, Any]:
    sid = shot["id"]
    dur_s = max(0.25, float(shot["end_s"]) - float(shot["start_s"]))
    num_frames = max(1, int(round(dur_s * fps)))
    s_dir = assets_root / sid
    if s_dir.exists():
        shutil.rmtree(s_dir)
    s_dir.mkdir(parents=True, exist_ok=True)

    st_f = max(0, int(round(float(shot["start_s"]) * fps)))
    env_slice = envelope_frames[st_f : st_f + num_frames] if envelope_frames else [0.0] * num_frames
    if len(env_slice) < num_frames:
        env_slice = env_slice + [0.0] * (num_frames - len(env_slice))

    is_cartoon = (render_style == "cartoon_diorama")
    dead_frames: Dict[str, int] = {}
    if is_cartoon:
        for g in shot.get("gags") or []:
            if g.get("type") == "overhead_energy_bar" and float(g.get("end_pct", 100.0)) <= 0.0:
                target_aid = str(g.get("actor_id") or "")
                if target_aid:
                    dead_frames[target_aid] = max(4, int(round(num_frames * 0.42)))

    actors_assets: Dict[str, Any] = {}
    for a in shot.get("actors") or []:
        aid = a["id"]
        cspec = cast[aid]
        seed = sum(ord(c) for c in (sid + aid))
        if is_cartoon:
            face_info = generate_cartoon_face_sequence(
                actor_spec=a,
                cast_spec=cspec,
                envelope_slice=env_slice,
                num_frames=num_frames,
                out_dir=s_dir / f"face_{aid}",
                seed=seed,
                precheck_only=precheck_only,
                dead_at_frame=dead_frames.get(aid),
            )
            outfit_path = generate_egg_outfit_texture(cspec, s_dir / f"outfit_{aid}.png")
        else:
            face_info = generate_actor_face_sequence(
                actor_spec=a,
                cast_spec=cspec,
                envelope_slice=env_slice,
                num_frames=num_frames,
                out_dir=s_dir / f"face_{aid}",
                seed=seed,
                precheck_only=precheck_only,
            )
            outfit_path = generate_outfit_texture(cspec, s_dir / f"outfit_{aid}.png")
        actors_assets[aid] = {"face_seq": face_info, "outfit_tex": outfit_path}

    screens_assets: List[Dict[str, Any]] = []
    for idx, sc in enumerate(shot.get("screens") or []):
        sc_info = generate_screen_sequence(
            screen_spec=sc,
            out_dir=s_dir / f"screen_{idx}",
            num_frames=num_frames,
            fps=fps,
            precheck_only=precheck_only,
        )
        screens_assets.append(sc_info)

    diorama_assets: Dict[str, Any] = {}
    gags_assets: List[Dict[str, Any]] = []
    env_name = str(shot.get("env", ""))
    if is_cartoon or env_name in DIORAMA_ENV_CATALOG:
        diorama_assets["brand_sign"] = generate_brand_sign_png(s_dir / "brand_sign.png")
        if int(shot.get("crowd_count") or 0) > 0 or env_name == "multi_town_aerial":
            diorama_assets["crowd_faces"] = generate_crowd_face_pngs(s_dir / "crowd_faces")
        if env_name == "multi_town_aerial":
            labels = shot.get("district_labels") or {}
            d_colors = {"red": "#EF4444", "green": "#22C55E", "orange": "#F97316", "blue": "#3B82F6"}
            d_defaults = {"red": "RED TOWN", "green": "GREEN TOWN", "orange": "ORANGE TOWN", "blue": "BLUE TOWN"}
            diorama_assets["district_signs"] = {
                qk: generate_district_sign_png(str(labels.get(qk, d_defaults[qk])), d_colors[qk], s_dir / f"dsign_{qk}.png")
                for qk in ("red", "green", "orange", "blue")
            }
        if env_name == "lab_chalkboard":
            has_board_gag = any(g.get("type") in ("brand_board_4", "scoreboard_ranking") for g in (shot.get("gags") or []))
            if not has_board_gag:
                diorama_assets["chalkboard_default"] = generate_chalkboard_default_png(s_dir / "chalk_default.png")
        if shot.get("gags"):
            gags_assets = prepare_gag_assets(shot, s_dir / "gags", num_frames=num_frames, fps=fps, precheck_only=precheck_only)

    return {
        "num_frames": num_frames,
        "actors": actors_assets,
        "screens": screens_assets,
        "diorama": diorama_assets,
        "gags": gags_assets,
    }


def _render_comic_preview_tile(shot: Dict[str, Any], out_png: Path, size: Tuple[int, int] = (270, 480)) -> None:
    w, h = int(size[0]), int(size[1])
    sc = w / 270.0
    card = shot["comic_card"]

    img = Image.new("RGB", (w, h), (7, 11, 20))
    d = ImageDraw.Draw(img)
    cx, cy = w // 2, int(h * 0.44)
    # Subtle FailState Dark Tech grid + crimson concentric rings
    for gx in range(0, w, max(18, int(45 * sc))):
        d.line([gx, 0, gx, h], fill=(14, 28, 48), width=1)
    for gy in range(0, h, max(18, int(60 * sc))):
        d.line([0, gy, w, gy], fill=(14, 28, 48), width=1)
    r1 = int(85 * sc)
    r2 = int(118 * sc)
    d.ellipse([cx - r1, cy - r1, cx + r1, cy + r1], outline=(239, 68, 68), width=max(1, int(2 * sc)))
    d.ellipse([cx - r2, cy - r2, cx + r2, cy + r2], outline=(28, 62, 92), width=max(1, int(2 * sc)))
    # Minimalist crimson tech ring + gold bolt badge above headline
    ir = int(28 * sc)
    icy = int(145 * sc)
    d.ellipse([cx - ir, icy - ir, cx + ir, icy + ir], fill=(11, 18, 34), outline=(239, 68, 68), width=max(2, int(3 * sc)))
    d.polygon([(cx + int(4 * sc), icy - int(16 * sc)), (cx - int(12 * sc), icy + int(3 * sc)), (cx + int(2 * sc), icy + int(3 * sc)), (cx - int(4 * sc), icy + int(16 * sc)), (cx + int(12 * sc), icy - int(3 * sc)), (cx - int(2 * sc), icy - int(3 * sc))], fill=(250, 204, 21))
    d.rectangle([int(9 * sc), int(9 * sc), w - int(9 * sc), h - int(9 * sc)], outline=(239, 68, 68), width=max(2, int(3 * sc)))

    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\impact.ttf", int(30 * sc))
    except Exception:
        font = ImageFont.load_default()  # type: ignore
    head = str(card.get("headline", "BOOM!")).upper()
    bbox = d.textbbox((0, 0), head, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx, ty = max(int(12 * sc), (w - tw) // 2), (h - th) // 2
    d.text((tx + int(2 * sc), ty + int(2 * sc)), head, font=font, fill=(0, 0, 0))
    d.text((tx, ty), head, font=font, fill=(255, 255, 255))
    bar_w = int(60 * sc)
    d.rectangle([cx - bar_w // 2, ty + th + int(10 * sc), cx + bar_w // 2, ty + th + int(14 * sc)], fill=(239, 68, 68))
    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png, format="PNG")


def _select_hd_precheck_shots(story: Dict[str, Any]) -> List[str]:
    """Select key shots for 540x960 HD precheck: S01, re-hook shot, ALL screens/billboard shots, and 1 dialogue shot."""
    shots = story.get("shots") or []
    if not shots:
        return []
    rehook_s = story.get("meta", {}).get("rehook_drop_s")
    selected = set()
    selected.add(shots[0]["id"])  # S01 Hook frame 0:00

    if rehook_s is not None:
        rs = float(rehook_s)
        for sh in shots:
            if (float(sh["start_s"]) - 0.05) <= rs < float(sh["end_s"]):
                selected.add(sh["id"])
                break

    for sh in shots:
        if sh.get("screens") or sh.get("gags"):
            selected.add(sh["id"])

    dialogue_added = any(
        sh["id"] in selected and (sh.get("cam_view") in ("two_shot", "closeup_reaction") or len(sh.get("actors") or []) >= 2)
        for sh in shots
    )
    if not dialogue_added:
        for sh in shots:
            if sh.get("cam_view") in ("two_shot", "closeup_reaction") or len(sh.get("actors") or []) >= 2:
                selected.add(sh["id"])
                break

    return [sh["id"] for sh in shots if sh["id"] in selected]


def _build_precheck_grid(
    tiles: List[Tuple[str, Path]],
    out_jpg: Path,
    tile_size: Tuple[int, int] = (270, 480),
    max_cols: int = 4,
    quality: int = 88,
) -> None:
    cols = min(max_cols, max(1, len(tiles)))
    rows = max(1, math.ceil(len(tiles) / cols))
    tw, th = int(tile_size[0]), int(tile_size[1])
    sc = tw / 270.0
    pad = max(10, int(12 * sc))
    grid = Image.new("RGB", (cols * tw + (cols + 1) * pad, rows * th + (rows + 1) * pad), (15, 23, 42))
    draw = ImageDraw.Draw(grid)
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", int(22 * sc))
    except Exception:
        font = ImageFont.load_default()  # type: ignore

    for idx, (label, tp) in enumerate(tiles):
        r = idx // cols
        c = idx % cols
        x0 = pad + c * (tw + pad)
        y0 = pad + r * (th + pad)
        if tp.exists():
            tile_im = Image.open(tp).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
            grid.paste(tile_im, (x0, y0))
        draw.rectangle([x0 + int(6 * sc), y0 + int(6 * sc), x0 + int(112 * sc), y0 + int(38 * sc)], fill=(0, 0, 0))
        draw.text((x0 + int(14 * sc), y0 + int(10 * sc)), label, font=font, fill=(250, 204, 21))

    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    grid.save(out_jpg, format="JPEG", quality=quality)


def _auto_spot_sfx(story: Dict[str, Any], sfx_map: Dict[str, Dict[str, str]]) -> List[Dict[str, Any]]:
    """Collect explicit SFX plus deterministic coherent auto-SFX micro-hits."""
    events: List[Dict[str, Any]] = []
    for idx, sh in enumerate(story["shots"]):
        st = float(sh["start_s"])
        en = float(sh["end_s"])
        dur = max(0.25, en - st)
        explicit_keys = set()
        for item in sh.get("sfx") or []:
            if isinstance(item, str):
                key, at_s, gain = item, st, -16.0
            else:
                key = item["key"]
                at_s = float(item.get("at_s", st))
                gain = float(item.get("gain_db", -16.0))
            explicit_keys.add(key)
            if key in sfx_map:
                events.append({"key": key, "path": sfx_map[key]["path"], "source": sfx_map[key].get("source", "curated"), "at_s": max(0.0, at_s), "gain_db": gain})

        # Automatic coherent micro-SFX spotting when not already specified
        if idx >= 1 and sh.get("transition_in") in ("whip_left", "whip_right", "zoom_punch") and "whoosh" not in explicit_keys and "whoosh" in sfx_map:
            events.append({"key": "whoosh", "path": sfx_map["whoosh"]["path"], "source": sfx_map["whoosh"].get("source", "curated"), "at_s": max(0.0, st - 0.05), "gain_db": -16.0})
        if sh.get("kind") == "comic_2d" and "pop" not in explicit_keys and "pop" in sfx_map:
            events.append({"key": "pop", "path": sfx_map["pop"]["path"], "source": sfx_map["pop"].get("source", "curated"), "at_s": st, "gain_db": -15.5})
        if sh.get("cam_move") == "impact_shake" and "thud" not in explicit_keys and "boom" not in explicit_keys and "thud" in sfx_map:
            events.append({"key": "thud", "path": sfx_map["thud"]["path"], "source": sfx_map["thud"].get("source", "curated"), "at_s": st, "gain_db": -16.0})
        for fx in sh.get("fx") or []:
            ft = fx["type"]
            if ft == "electric_arcs" and "zap" not in explicit_keys and "zap" in sfx_map:
                events.append({"key": "zap", "path": sfx_map["zap"]["path"], "source": sfx_map["zap"].get("source", "curated"), "at_s": st, "gain_db": -18.5})
            elif ft == "freeze_beam" and "freeze" not in explicit_keys and "freeze" in sfx_map:
                events.append({"key": "freeze", "path": sfx_map["freeze"]["path"], "source": sfx_map["freeze"].get("source", "curated"), "at_s": st, "gain_db": -17.5})
        for sc in sh.get("screens") or []:
            if sc["template"] in ("counter_hero", "stadium_flipboard") and "tick" not in explicit_keys and "tick" in sfx_map:
                events.append({"key": "tick", "path": sfx_map["tick"]["path"], "source": sfx_map["tick"].get("source", "curated"), "at_s": st + 0.15, "gain_db": -20.0})
        for g in sh.get("gags") or []:
            gt = g.get("type")
            if gt == "comic_punch_burst" and "punch" not in explicit_keys and "punch" in sfx_map:
                events.append({"key": "punch", "path": sfx_map["punch"]["path"], "source": sfx_map["punch"].get("source", "curated"), "at_s": st + 0.15, "gain_db": -14.5})
            elif gt == "cartoon_fire_smoke" and "fire_crackle" not in explicit_keys and "fire_crackle" in sfx_map:
                events.append({"key": "fire_crackle", "path": sfx_map["fire_crackle"]["path"], "source": sfx_map["fire_crackle"].get("source", "curated"), "at_s": st, "gain_db": -19.0})
            elif gt == "start_button_pedestal" and "click" not in explicit_keys and "click" in sfx_map:
                events.append({"key": "click", "path": sfx_map["click"]["path"], "source": sfx_map["click"].get("source", "curated"), "at_s": st + 0.35 * dur, "gain_db": -15.0})
            elif gt in ("scoreboard_ranking", "todo_board") and "bell_ding" not in explicit_keys and "bell_ding" in sfx_map:
                events.append({"key": "bell_ding", "path": sfx_map["bell_ding"]["path"], "source": sfx_map["bell_ding"].get("source", "curated"), "at_s": st + 0.15, "gain_db": -16.5})
    return events


def _build_base_video(story: Dict[str, Any], shot_mp4s: Dict[str, Path], out_base: Path) -> None:
    fps = int(story["meta"].get("fps", 30))
    shots = story["shots"]
    has_transitions = any(
        idx >= 1 and sh.get("transition_in", "cut") in ("whip_left", "whip_right", "zoom_punch")
        for idx, sh in enumerate(shots)
    )

    inputs: List[str] = []
    f_parts: List[str] = []
    concat_labels: List[str] = []
    dur_f_list: List[int] = []
    in_idx = 0

    for idx, sh in enumerate(shots):
        sid = sh["id"]
        dur_s = max(0.25, float(sh["end_s"]) - float(sh["start_s"]))
        dur_f = max(1, int(round(dur_s * fps)))
        dur_f_list.append(dur_f)
        tb_part = f",settb=1/{fps}" if has_transitions else ""
        if sh["kind"] == "3d":
            inputs.extend(["-i", str(shot_mp4s[sid])])
            f_parts.append(
                f"[{in_idx}:v]fps={fps}/1,scale=1080:1920:flags=lanczos,unsharp=3:3:0.35,setsar=1,"
                f"trim=end_frame={dur_f}{tb_part},setpts=PTS-STARTPTS,format=yuv420p[v{idx}]"
            )
            in_idx += 1
        else:
            f_parts.append(
                f"color=c=0x111827:s=1080x1920:r={fps}:d={(dur_f + 1)/fps:.6f},"
                f"trim=end_frame={dur_f}{tb_part},setpts=PTS-STARTPTS,format=yuv420p[v{idx}]"
            )
        concat_labels.append(f"[v{idx}]")

    if not has_transitions:
        f_parts.append(f"{''.join(concat_labels)}concat=n={len(concat_labels)}:v=1:a=0,fps={fps}/1,format=yuv420p[vout]")
    else:
        xf_map = {"whip_left": "slideleft", "whip_right": "slideright", "zoom_punch": "zoomin"}
        trans_f = 4
        trans_s = trans_f / float(fps)
        cur = "[v0]"
        cum_frames = dur_f_list[0]
        whip_windows: List[Tuple[int, int]] = []
        zoom_windows: List[Tuple[int, int]] = []

        for idx in range(1, len(shots)):
            trans = str(shots[idx].get("transition_in") or "cut")
            dur_f = dur_f_list[idx]
            if trans in xf_map and dur_f >= 10 and cum_frames >= 10:
                xf_name = xf_map[trans]
                offset_s = cum_frames / float(fps)
                f_parts.append(f"{cur}tpad=stop={trans_f}:stop_mode=clone,settb=1/{fps},setpts=PTS-STARTPTS[p{idx}]")
                f_parts.append(
                    f"[p{idx}][v{idx}]xfade=transition={xf_name}:duration={trans_s:.6f}:offset={offset_s:.6f},"
                    f"settb=1/{fps},setpts=PTS-STARTPTS[m{idx}]"
                )
                win = (cum_frames, cum_frames + trans_f - 1)
                if trans in ("whip_left", "whip_right"):
                    whip_windows.append(win)
                else:
                    zoom_windows.append(win)
            else:
                f_parts.append(f"{cur}[v{idx}]concat=n=2:v=1:a=0,settb=1/{fps},setpts=PTS-STARTPTS[m{idx}]")
            cur = f"[m{idx}]"
            cum_frames += dur_f

        post_filters: List[str] = []
        if whip_windows:
            expr = "+".join(f"between(n,{a},{b})" for a, b in whip_windows)
            post_filters.append(f"avgblur=sizeX=28:sizeY=1:enable='{expr}'")
        if zoom_windows:
            expr = "+".join(f"between(n,{a},{b})" for a, b in zoom_windows)
            post_filters.append(f"avgblur=sizeX=6:sizeY=6:enable='{expr}'")
        post_filters.extend([f"trim=end_frame={cum_frames}", f"fps={fps}/1", "format=yuv420p"])
        f_parts.append(f"{cur}{','.join(post_filters)}[vout]")

    _run_cmd([
        "ffmpeg", "-y", "-loglevel", "error",
        *inputs,
        "-filter_complex", ";".join(f_parts),
        "-map", "[vout]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "15",
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-an",
        str(out_base),
    ])


def _synthesize_tension_bed_wav(out_wav: Path, duration_s: float, rehook_drop_s: Optional[float] = None) -> Path:
    """Synthesize clean dark sub-bass pulse + subtle 120 BPM clock-tick tension bed when music/ is empty."""
    import wave
    import numpy as np

    sr = 48000
    n_samples = max(1, int(round(duration_s * sr)))
    t = np.arange(n_samples, dtype=np.float32) / float(sr)

    # Dark sub-bass pulse (55 Hz root + subtle 82.5 Hz fifth) modulated gently at 120 BPM (2 Hz)
    pulse_env = 0.58 + 0.42 * np.maximum(0.0, np.sin(2.0 * math.pi * 2.0 * t)) ** 2
    sub_bass = (0.55 * np.sin(2.0 * math.pi * 55.0 * t) + 0.18 * np.sin(2.0 * math.pi * 82.5 * t)) * pulse_env

    # Subtle crisp clock-tick on every 0.5s beat (120 BPM)
    beat_phase = np.mod(t, 0.5)
    tick_env = np.exp(-beat_phase * 140.0) * (beat_phase < 0.045)
    tick_sig = 0.22 * np.sin(2.0 * math.pi * 1760.0 * beat_phase) * tick_env

    bed = (sub_bass + tick_sig) * 0.42
    if rehook_drop_s is not None:
        ds = float(rehook_drop_s)
        d0 = max(0.0, ds - 0.15)
        d1 = ds + 0.95
        d2 = d1 + 0.20
        env = np.ones_like(t)
        in_drop = (t >= d0) & (t < d1)
        in_rise = (t >= d1) & (t < d2)
        after_rise = t >= d2
        env[in_drop] = 0.02
        env[in_rise] = 0.02 + 1.31 * ((t[in_rise] - d1) / 0.20)
        env[after_rise] = 1.33  # +2.5 dB climax lift on Beat 5
        bed *= env

    fade_n = min(n_samples, int(0.45 * sr))
    if fade_n > 0:
        bed[-fade_n:] *= np.linspace(1.0, 0.0, fade_n, dtype=np.float32)

    pcm = np.clip(bed * 32767.0, -32767.0, 32767.0).astype(np.int16)
    stereo = np.column_stack([pcm, pcm]).reshape(-1)
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(stereo.tobytes())
    return out_wav


def _build_story_audio(
    story: Dict[str, Any],
    story_dir: Path,
    work_dir: Path,
    exact_dur_s: float,
    dst_wav: Path,
) -> Dict[str, Any]:
    meta = story["meta"]
    vo_src = _resolve_path(meta["voice_file"], story_dir)
    if not vo_src.exists():
        alt = story_dir / "voice_48k.wav"
        if alt.exists():
            vo_src = alt
        else:
            raise FileNotFoundError(f"Voice file not found: {meta['voice_file']}")

    vo_clean = work_dir / "_vo_clean.wav"
    vo_norm = work_dir / "_vo_norm.wav"

    _run_cmd([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(vo_src),
        "-af", "highpass=f=80,afftdn=nf=-26:nr=6,alimiter=limit=0.80:level=disabled",
        "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le",
        str(vo_clean),
    ])

    p1 = _run_cmd(
        ["ffmpeg", "-hide_banner", "-i", str(vo_clean), "-af", "loudnorm=I=-14.0:TP=-1.8:LRA=7.0:print_format=json", "-f", "null", "-"],
        capture=True,
    )
    m = re.search(r"\{[\s\S]*?\}", p1.stderr)
    if not m:
        raise RuntimeError(f"loudnorm pass-1 JSON missing:\n{p1.stderr}")
    ln = json.loads(m.group(0))
    ln_filter = (
        f"loudnorm=I=-14.0:TP=-1.8:LRA=7.0:"
        f"measured_I={ln['input_i']}:measured_LRA={ln['input_lra']}:"
        f"measured_TP={ln['input_tp']}:measured_thresh={ln['input_thresh']}:"
        f"offset={ln['target_offset']}:linear=true"
    )
    _run_cmd([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(vo_clean),
        "-af", ln_filter,
        "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le",
        str(vo_norm),
    ])

    sfx_manifest = bootstrap_sfx_manifest(ensure_synth=True)
    sfx_events = _auto_spot_sfx(story, sfx_manifest["sfx"])
    music_raw = meta.get("music_track")
    music_acts_spec = meta.get("music_acts") or []
    music_path: Optional[Path] = None
    synth_bed_tmp: Optional[Path] = None
    using_synth_bed = False
    audio_warnings: List[str] = []
    music_acts_used: List[Dict[str, Any]] = []

    inputs = ["-i", str(vo_norm)]
    fg = ["[0:a]aformat=sample_rates=48000:channel_layouts=stereo[voice]"]
    mix_labels = ["[voice]"]
    nxt = 1

    if music_acts_spec:
        acts = sorted(music_acts_spec, key=lambda x: float(x["start_s"]))
        act_durs = [max(0.5, float(a["end_s"]) - float(a["start_s"])) for a in acts]
        xf = round(min(0.8, 0.35 * min(act_durs)), 3) if len(acts) > 1 else 0.0
        act_map = sfx_manifest.get("music_acts") or {}
        real_music = sfx_manifest.get("music") or []
        base_gain = float(meta.get("music_gain_db", -18.0))
        act_labels: List[str] = []

        for k, act in enumerate(acts):
            mood = str(act["mood"])
            m_str = act_map.get(mood)
            act_is_synth = False
            if m_str and Path(m_str).exists():
                act_path = Path(m_str)
            else:
                warn_msg = f"[WARN] MISSING_ACT_MUSIC: {mood}"
                print(warn_msg)
                audio_warnings.append(warn_msg)
                if real_music:
                    act_path = Path(real_music[0])
                else:
                    if synth_bed_tmp is None:
                        synth_bed_tmp = REPO_ROOT / "tmp" / f"_synth_tension_bed_{meta['slug']}.wav"
                        _synthesize_tension_bed_wav(synth_bed_tmp, exact_dur_s, rehook_drop_s=meta.get("rehook_drop_s"))
                    act_path = synth_bed_tmp
                    act_is_synth = True

            act_start = float(act["start_s"])
            if len(acts) == 1:
                trim_dur = exact_dur_s + 0.5
            elif k == 0:
                trim_dur = max(xf + 0.25, float(acts[1]["start_s"]) + xf * 0.5)
            elif k < len(acts) - 1:
                trim_dur = max(xf + 0.25, (float(acts[k + 1]["start_s"]) - act_start) + xf)
            else:
                trim_dur = max(xf + 0.5, (exact_dur_s - act_start) + xf * 0.5 + 0.5)

            act_gain = float(act.get("gain_db", -22.0 if act_is_synth else base_gain))
            inputs.extend(["-stream_loop", "-1", "-i", str(act_path)])
            fg.append(
                f"[{nxt}:a]atrim=0:{trim_dur:.6f},asetpts=PTS-STARTPTS,"
                f"volume={act_gain:.1f}dB,aformat=sample_rates=48000:channel_layouts=stereo[mact{k}]"
            )
            act_labels.append(f"[mact{k}]")
            music_acts_used.append({
                "mood": mood,
                "file": act_path.name,
                "start_s": act_start,
                "end_s": float(act["end_s"]),
                "fallback": not (m_str and Path(m_str).exists()),
            })
            nxt += 1

        if len(act_labels) == 1:
            xf_label = act_labels[0]
        else:
            cur_m = act_labels[0]
            for k in range(1, len(act_labels)):
                out_m = "[mus_xf]" if k == len(act_labels) - 1 else f"[mxf{k}]"
                fg.append(f"{cur_m}{act_labels[k]}acrossfade=d={xf:.3f}:c1=tri:c2=tri{out_m}")
                cur_m = out_m
            xf_label = "[mus_xf]"

        raw_drops: List[float] = []
        for dk in ("rehook_drop_s", "twist_drop_s"):
            if meta.get(dk) is not None:
                raw_drops.append(float(meta[dk]))
        if not raw_drops and len(acts) >= 2:
            raw_drops.append(float(acts[-1]["start_s"]))
        drops: List[float] = []
        for ds in sorted(raw_drops):
            if not drops or abs(ds - drops[-1]) >= 1.5:
                drops.append(ds)

        drop_filters = ""
        for ds in drops:
            d0 = max(0.0, ds - 0.10)
            d1 = ds + 0.80
            d2 = d1 + 0.20
            drop_filters += (
                f",volume='if(between(t,{d0:.3f},{d1:.3f}),0.04,"
                f"if(between(t,{d1:.3f},{d2:.3f}),0.04+0.96*((t-{d1:.3f})/0.200),1.0))':eval=frame"
            )

        fade_st = max(0.0, exact_dur_s - 0.6)
        fg.append(
            f"{xf_label}atrim=0:{exact_dur_s:.6f},asetpts=PTS-STARTPTS"
            f"{drop_filters},afade=t=out:st={fade_st:.4f}:d=0.60,"
            f"aformat=sample_rates=48000:channel_layouts=stereo[mus_raw];"
            f"[voice]asplit=2[v_main][v_sc];"
            f"[mus_raw][v_sc]sidechaincompress=threshold=0.02:ratio=6:attack=150:release=350[mus_duck]"
        )
        mix_labels = ["[v_main]", "[mus_duck]"]
        music_path = Path(music_acts_used[0]["file"])
        has_music = True
    else:
        if music_raw is None or str(music_raw).strip().lower() in ("", "auto"):
            real_music = sfx_manifest.get("music") or []
            if real_music:
                music_path = Path(real_music[0])
                print(f"[AUTO_MUSIC] Selected curated track: {music_path.name}")
            else:
                warn_msg = "[WARN] NO_REAL_MUSIC_FOUND: 03_CURATED_ASSETS/music/ is empty — using synthesized sub-bass/clock tension bed (-22 dB + Beat-4 rehook drop)."
                print(warn_msg)
                audio_warnings.append(warn_msg)
                synth_bed_tmp = REPO_ROOT / "tmp" / f"_synth_tension_bed_{meta['slug']}.wav"
                _synthesize_tension_bed_wav(synth_bed_tmp, exact_dur_s, rehook_drop_s=meta.get("rehook_drop_s"))
                music_path = synth_bed_tmp
                using_synth_bed = True
        else:
            cand = _resolve_path(str(music_raw), story_dir)
            if cand.exists():
                music_path = cand
            else:
                warn_msg = f"[WARN] MUSIC_NOT_FOUND: '{music_raw}' not found; using synthesized tension bed fallback."
                print(warn_msg)
                audio_warnings.append(warn_msg)
                synth_bed_tmp = REPO_ROOT / "tmp" / f"_synth_tension_bed_{meta['slug']}.wav"
                _synthesize_tension_bed_wav(synth_bed_tmp, exact_dur_s, rehook_drop_s=meta.get("rehook_drop_s"))
                music_path = synth_bed_tmp
                using_synth_bed = True

        has_music = bool(music_path and music_path.exists())
        if has_music and music_path is not None:
            inputs.extend(["-stream_loop", "-1", "-i", str(music_path)])
            m_gain = float(meta.get("music_gain_db", -22.0 if using_synth_bed else -18.0))
            drop_s = meta.get("rehook_drop_s")
            drop_filter = ""
            if drop_s is not None and not using_synth_bed:
                ds = float(drop_s)
                d0 = max(0.0, ds - 0.15)
                d1 = ds + 0.95
                d2 = d1 + 0.20
                # Sharp -28 dB drop (gain=0.04) for 1.1s on Beat-4 Re-Hook + punchy 0.20s return
                drop_filter = (
                    f",volume='if(between(t,{d0:.3f},{d1:.3f}),0.04,"
                    f"if(between(t,{d1:.3f},{d2:.3f}),0.04+0.96*((t-{d1:.3f})/0.200),1.0))':eval=frame"
                )
            fade_st = max(0.0, exact_dur_s - 0.6)
            fg.append(
                f"[{nxt}:a]atrim=0:{exact_dur_s:.6f},asetpts=PTS-STARTPTS,"
                f"volume={m_gain:.1f}dB{drop_filter},afade=t=out:st={fade_st:.4f}:d=0.60,"
                f"aformat=sample_rates=48000:channel_layouts=stereo[mus_raw];"
                f"[voice]asplit=2[v_main][v_sc];"
                f"[mus_raw][v_sc]sidechaincompress=threshold=0.02:ratio=6:attack=180:release=380[mus_duck]"
            )
            mix_labels = ["[v_main]", "[mus_duck]"]
            nxt += 1

    sfx_used: List[Dict[str, str]] = []
    seen_sfx = set()
    for ev in sfx_events:
        sp = Path(ev["path"])
        if not sp.exists():
            continue
        inputs.extend(["-i", str(sp)])
        delay_ms = max(0, int(round(float(ev["at_s"]) * 1000)))
        fg.append(
            f"[{nxt}:a]aformat=sample_rates=48000:channel_layouts=stereo,"
            f"volume={float(ev['gain_db']):.1f}dB,adelay={delay_ms}|{delay_ms}[sfx{nxt}]"
        )
        mix_labels.append(f"[sfx{nxt}]")
        if (ev["key"], sp.name) not in seen_sfx:
            seen_sfx.add((ev["key"], sp.name))
            sfx_used.append({"key": ev["key"], "file": sp.name, "source": ev.get("source", "curated")})
        nxt += 1

    out_st = max(0.0, exact_dur_s - 0.08)
    fg.append(
        f"{''.join(mix_labels)}amix=inputs={len(mix_labels)}:duration=first:normalize=0,"
        f"alimiter=limit=0.82:level=disabled,apad,atrim=0:{exact_dur_s:.6f},"
        f"afade=t=out:st={out_st:.6f}:d=0.080[aout]"
    )
    _run_cmd([
        "ffmpeg", "-y", "-loglevel", "error",
        *inputs,
        "-filter_complex", ";".join(fg),
        "-map", "[aout]",
        "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le",
        str(dst_wav),
    ])

    vo_clean.unlink(missing_ok=True)
    vo_norm.unlink(missing_ok=True)
    if synth_bed_tmp is not None:
        synth_bed_tmp.unlink(missing_ok=True)
    return {
        "music_used": "3_act_dynamic" if music_acts_used else ("synth_tension_bed" if using_synth_bed else (str(music_path) if has_music and music_path else None)),
        "music_acts_used": music_acts_used,
        "sfx_used": sfx_used,
        "audio_warnings": audio_warnings,
    }


def _build_remotion_props(story: Dict[str, Any], words_tsv: Path, exact_dur_s: float, script_path: Optional[Path] = None) -> Dict[str, Any]:
    meta = story["meta"]
    fps = int(meta.get("fps", 30))
    is_cartoon = (meta.get("world_render_style") == "cartoon_diorama")
    accent = meta.get("caption_accent_color", "#FDE047" if is_cartoon else "#FACC15")
    cues = compile_captions(words_tsv, story, accent_color=accent, script_path=script_path)
    if cues:
        cues[-1]["end_s"] = round(max(cues[-1]["end_s"], min(exact_dur_s - 0.04, cues[-1]["start_s"] + 1.98)), 3)
    total_frames = max(1, int(round(exact_dur_s * fps)))

    comic_cards = []
    for sh in story["shots"]:
        if sh["kind"] == "comic_2d":
            cc = sh["comic_card"]
            comic_cards.append({
                "id": sh["id"],
                "start_s": float(sh["start_s"]),
                "end_s": float(sh["end_s"]),
                "headline": cc["headline"],
                "subline": cc.get("subline"),
                "bg_primary": cc.get("bg_primary", "#F97316"),
                "bg_secondary": cc.get("bg_secondary", "#FACC15"),
                "accent_color": cc.get("accent_color", "#FEF08A"),
                "icon": cc.get("icon", "hooded"),
            })

    if is_cartoon:
        style_cfg = {
            "style_id": "cartoon_clean_bottom",
            "colors": {
                "background": "#0B0D10",
                "surface": "#141820",
                "accent": accent,
                "speakers": {"narrator": "#FFFFFF"},
                "stroke": "#000000",
            },
            "typography": {
                "font_family": "\"Inter\", \"Montserrat\", \"Segoe UI\", \"Arial\", sans-serif",
                "card_font_family": "\"Inter\", \"Arial\", sans-serif",
                "mono_font_family": "\"Consolas\", monospace",
                "caption_font_size_px": 44,
                "banner_font_size_px": 42,
                "stroke_width_px": 6,
                "emphasis_font_boost": 1.06,
                "uppercase_captions": True,
            },
            "banner_mode": "none",
            "caption_mode": "cartoon-clean-bottom",
            "safe_zone": {
                "top_px": 160,
                "bottom_px": 340,
                "symmetric_x_padding_px": 100,
                "right_rail_x_px": 920,
                "banner_y_px": 220,
                "caption_y_px": 1530,
                "caption_max_y_px": 1640,
            },
        }
    else:
        style_cfg = {
            "style_id": "viral_3d_pop",
            "colors": {
                "background": "#0B0D10",
                "surface": "#141820",
                "accent": accent,
                "speakers": {"narrator": "#FFFFFF"},
                "stroke": "#000000",
            },
            "typography": {
                "font_family": "\"Arial Black\", \"Impact\", \"Inter\", sans-serif",
                "card_font_family": "\"Inter\", \"Arial Black\", sans-serif",
                "mono_font_family": "\"Consolas\", monospace",
                "caption_font_size_px": 64,
                "banner_font_size_px": 48,
                "stroke_width_px": 10,
                "emphasis_font_boost": 1.09,
                "uppercase_captions": True,
            },
            "banner_mode": "none",
            "caption_mode": "viral-3d-pop",
            "safe_zone": {
                "top_px": 160,
                "bottom_px": 420,
                "symmetric_x_padding_px": 80,
                "right_rail_x_px": 920,
                "banner_y_px": 220,
                "caption_y_px": 1465,
                "caption_max_y_px": 1620,
            },
        }

    return {
        "clip_id": meta["slug"],
        "campaign_id": "yt_shorts_cartoon" if is_cartoon else "yt_shorts_3d",
        "width": 1080,
        "height": 1920,
        "fps": fps,
        "duration_frames": total_frames,
        "duration_s": round(exact_dur_s, 4),
        "style": style_cfg,
        "banner": {"enabled": False, "mode": "none"},
        "captions": cues,
        "cards": [],
        "lower_thirds": [],
        "interstitials": [],
        "chevron_lists": [],
        "comic_cards": comic_cards,
        "brand": {"enabled": False, "mode": "none", "outro_duration_s": 0, "outro_frames": 0, "outro_start_s": exact_dur_s, "outro_bg_color": "#000000", "watermark_position": "top-left", "watermark_opacity": 0, "watermark_max_width_px": 120, "safe_top_y_px": 160},
    }


def render_story(
    story_dir: Path,
    precheck: bool = False,
    render: bool = False,
    only_shot: Optional[str] = None,
    skip_blender: bool = False,
    keep_cache: bool = False,
    samples: Optional[int] = None,
    full_res: bool = False,
    allow_short: bool = False,
    update_tracker: bool = False,
    port: int = 3405,
    qc_profile: str = "auto",
) -> Dict[str, Any]:
    t_total_0 = time.perf_counter()
    sb_path = story_dir / "storyboard.json"
    san = sanitize_storyboard(sb_path)
    if san["status"] != "pass":
        raise RuntimeError("sanitize_story.py FAILED:\n" + "\n".join(san["errors"]))

    story = json.loads(sb_path.read_text(encoding="utf-8-sig"))
    meta = story["meta"]
    slug = meta["slug"]
    fps = int(meta.get("fps", 30))
    profile = "full_res" if full_res else "laptop_4gb"
    render_w, render_h = (1080, 1920) if full_res else (720, 1280)
    render_res = f"{render_w}x{render_h}"
    use_samples = int(samples if samples is not None else (int(meta.get("samples", 16)) if full_res else 8))
    cast = story["cast"]
    out_dir = story_dir / "out"
    out_dir.mkdir(parents=True, exist_ok=True)

    env_json = story_dir / "speech_envelope.json"
    envelope_frames = json.loads(env_json.read_text(encoding="utf-8")).get("frames", []) if env_json.exists() else []
    words_tsv = story_dir / "words.tsv"

    # Guarantee 0.40s clean tail after last spoken word so final syllable is never cut off
    if words_tsv.exists() and story.get("shots"):
        w_lines = [ln for ln in words_tsv.read_text(encoding="utf-8-sig").splitlines()[1:] if ln.strip()]
        if w_lines:
            try:
                last_word_end = float(w_lines[-1].split("\t")[1])
                min_tail_end = round(last_word_end + 0.40, 2)
                last_sh = story["shots"][-1]
                max_tail_shot = 3.5 if meta.get("world_render_style") == "cartoon_diorama" else 3.0
                if float(last_sh["end_s"]) < min_tail_end and (min_tail_end - float(last_sh["start_s"])) <= max_tail_shot:
                    last_sh["end_s"] = min_tail_end
            except Exception:
                pass

    blender_info = probe_blender_version()
    blender_exe = Path(blender_info["path"])

    if precheck:
        t_pre0 = time.perf_counter()
        tiles_dir = out_dir / "_precheck_tiles"
        hd_tiles_dir = out_dir / "_precheck_hd_tiles"
        assets_root = out_dir / "_shot_assets"
        if tiles_dir.exists():
            shutil.rmtree(tiles_dir)
        if hd_tiles_dir.exists():
            shutil.rmtree(hd_tiles_dir)
        tiles_dir.mkdir(parents=True, exist_ok=True)
        hd_tiles_dir.mkdir(parents=True, exist_ok=True)

        hd_ids = set(_select_hd_precheck_shots(story))
        blender_tasks = []
        tiles_order: List[Tuple[str, Path]] = []
        hd_tiles_order: List[Tuple[str, Path]] = []
        shots_3d_count = 0

        for sh in story["shots"]:
            sid = sh["id"]
            if only_shot and sid != only_shot:
                continue
            tile_png = tiles_dir / f"{sid}.png"
            tiles_order.append((sid, tile_png))
            is_hd = sid in hd_ids or bool(only_shot and sid == only_shot)
            hd_tile_png = hd_tiles_dir / f"{sid}.png"
            if is_hd:
                hd_tiles_order.append((sid, hd_tile_png))

            if sh["kind"] == "comic_2d":
                _render_comic_preview_tile(sh, tile_png, size=(270, 480))
                if is_hd:
                    _render_comic_preview_tile(sh, hd_tile_png, size=(540, 960))
            else:
                shots_3d_count += 1
                r_style = str(sh.get("render_style_override") or meta["world_render_style"])
                s_assets = _prepare_shot_assets(sh, cast, envelope_frames, assets_root, fps, precheck_only=True, render_style=r_style)
                blender_tasks.append({
                    "shot_id": sid,
                    "assets": s_assets,
                    "output_path": str(tile_png.resolve()),
                    "precheck_width": 270,
                    "precheck_height": 480,
                })
                if is_hd:
                    blender_tasks.append({
                        "shot_id": sid,
                        "assets": s_assets,
                        "output_path": str(hd_tile_png.resolve()),
                        "precheck_width": 540,
                        "precheck_height": 960,
                    })

        if blender_tasks:
            manifest_p = out_dir / "_precheck_manifest.json"
            manifest_p.write_text(
                json.dumps({"mode": "precheck", "samples": 4, "story": story, "envelope_frames": envelope_frames, "tasks": blender_tasks}),
                encoding="utf-8",
            )
            res = _run_cmd(
                [str(blender_exe), "--background", "--python-exit-code", "1", "--python", str(ENGINE_DIR / "blender_studio" / "render_shot.py"), "--", "--manifest", str(manifest_p.resolve())],
                capture=True,
            )
            for ln in res.stdout.splitlines():
                if "[SHOT_DONE]" in ln:
                    print(ln)
            manifest_p.unlink(missing_ok=True)

        grid_jpg = REPO_ROOT / "tmp" / f"_precheck_{slug}.jpg"
        hd_grid_jpg = REPO_ROOT / "tmp" / f"_precheck_hd_{slug}.jpg"
        _build_precheck_grid(tiles_order, grid_jpg, tile_size=(270, 480), max_cols=4, quality=88)
        if hd_tiles_order:
            _build_precheck_grid(hd_tiles_order, hd_grid_jpg, tile_size=(540, 960), max_cols=4, quality=92)
        shutil.rmtree(tiles_dir, ignore_errors=True)
        shutil.rmtree(hd_tiles_dir, ignore_errors=True)
        shutil.rmtree(assets_root, ignore_errors=True)
        dt = time.perf_counter() - t_pre0
        out = {
            "mode": "precheck",
            "blender_version": blender_info["version_str"],
            "grid_path": str(grid_jpg),
            "hd_grid_path": str(hd_grid_jpg) if hd_tiles_order else None,
            "hd_shots": [lbl for lbl, _ in hd_tiles_order],
            "shots_3d": shots_3d_count,
            "elapsed_s": round(dt, 2),
        }
        print(json.dumps(out, indent=2))
        if not render:
            return out

    # Full render pipeline
    cache_dir = out_dir / "shots_cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    assets_root = out_dir / "_shot_assets"
    shot_mp4s: Dict[str, Path] = {}
    blender_tasks = []
    cache_hits = 0
    cache_misses = 0

    for sh in story["shots"]:
        sid = sh["id"]
        if sh["kind"] != "3d":
            continue
        dur_s = max(0.25, float(sh["end_s"]) - float(sh["start_s"]))
        num_f = max(1, int(round(dur_s * fps)))
        st_f = max(0, int(round(float(sh["start_s"]) * fps)))
        env_slice = envelope_frames[st_f : st_f + num_f] if envelope_frames else []
        r_style = str(sh.get("render_style_override") or meta["world_render_style"])
        sh_hash = _shot_hash(sh, {**meta, "world_render_style": r_style}, cast, env_slice, use_samples, render_res=render_res, profile=profile)
        c_path = cache_dir / f"{sid}_{sh_hash}.mp4"
        shot_mp4s[sid] = c_path

        force_re = bool(only_shot and sid == only_shot)
        if c_path.exists() and not force_re:
            cache_hits += 1
            print(f"[CACHE HIT] {sid} -> {c_path.name}")
        elif skip_blender:
            if not c_path.exists():
                raise RuntimeError(f"--skip-blender specified but cached shot missing: {c_path}")
            cache_hits += 1
            print(f"[CACHE HIT] {sid} -> {c_path.name}")
        else:
            cache_misses += 1
            print(f"[RENDER] {sid} (cache miss -> {c_path.name})")
            s_assets = _prepare_shot_assets(sh, cast, envelope_frames, assets_root, fps, precheck_only=False, render_style=r_style)
            blender_tasks.append({"shot_id": sid, "assets": s_assets, "output_path": str(c_path.resolve())})

    blender_elapsed_s = 0.0
    if blender_tasks and not skip_blender:
        t_b0 = time.perf_counter()
        manifest_p = out_dir / "_render_manifest.json"
        manifest_p.write_text(
            json.dumps({
                "mode": "render",
                "samples": use_samples,
                "render_width": render_w,
                "render_height": render_h,
                "profile": profile,
                "story": story,
                "envelope_frames": envelope_frames,
                "tasks": blender_tasks,
            }),
            encoding="utf-8",
        )
        res = _run_cmd(
            [str(blender_exe), "--background", "--python-exit-code", "1", "--python", str(ENGINE_DIR / "blender_studio" / "render_shot.py"), "--", "--manifest", str(manifest_p.resolve())],
            capture=True,
        )
        for ln in res.stdout.splitlines():
            if "[SHOT_DONE]" in ln:
                print(ln)
        manifest_p.unlink(missing_ok=True)
        blender_elapsed_s = time.perf_counter() - t_b0

    base_3d = out_dir / "base_3d.mp4"
    _build_base_video(story, shot_mp4s, base_3d)
    exact_v_dur = _probe_video_duration(base_3d)

    audio_master = out_dir / "_audio_story_master.wav"
    audio_info = _build_story_audio(story, story_dir, out_dir, exact_v_dur, audio_master)

    script_p = story_dir / "script.md"
    props = _build_remotion_props(story, words_tsv, exact_v_dur, script_path=script_p if script_p.exists() else None)
    props_path = out_dir / "_resolved_story.json"
    props_path.write_text(json.dumps(props, indent=2), encoding="utf-8")

    overlay_mov = out_dir / "_overlay_story_alpha.mov"
    _run_cmd([
        "npx", "remotion", "render",
        "src/index.ts", "UniversalOverlay",
        str(overlay_mov.resolve()),
        f"--props={props_path.resolve()}",
        f"--port={port}",
    ], cwd=REMOTION_DIR)

    final_mp4 = out_dir / f"final_{slug}.mp4"
    _run_cmd([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(base_3d),
        "-i", str(overlay_mov),
        "-i", str(audio_master),
        "-filter_complex", "[0:v][1:v]overlay=0:0:shortest=1,format=yuv420p[v]",
        "-map", "[v]", "-map", "2:a",
        "-c:v", "libx264", "-preset", "medium", "-crf", "16",
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-t", f"{exact_v_dur:.6f}",
        "-movflags", "+faststart",
        str(final_mp4),
    ])

    resolved_qc_profile = (
        ("youtube_shorts_cartoon" if meta.get("world_render_style") == "cartoon_diorama" else "youtube_shorts_3d")
        if qc_profile == "auto"
        else qc_profile
    )
    qc = run_qc(
        final_mp4,
        campaign_path=None,
        allow_short=allow_short,
        clip_id=slug,
        should_update_tracker=update_tracker,
        profile=resolved_qc_profile,
    )

    # Cleanup heavy intermediates; remove precheck grid automatically upon READY_FOR_YOUTUBE
    overlay_mov.unlink(missing_ok=True)
    audio_master.unlink(missing_ok=True)
    props_path.unlink(missing_ok=True)
    base_3d.unlink(missing_ok=True)
    shutil.rmtree(assets_root, ignore_errors=True)
    if qc["verdict"] == "READY_FOR_YOUTUBE":
        (REPO_ROOT / "tmp" / f"_precheck_{slug}.jpg").unlink(missing_ok=True)
        (REPO_ROOT / "tmp" / f"_precheck_hd_{slug}.jpg").unlink(missing_ok=True)
        if not keep_cache:
            shutil.rmtree(cache_dir, ignore_errors=True)

    qc["qc_profile"] = resolved_qc_profile
    qc["audio_warnings"] = audio_info.get("audio_warnings", [])
    qc["music_used"] = audio_info.get("music_used")
    qc["music_acts_used"] = audio_info.get("music_acts_used", [])
    qc["sfx_used"] = audio_info.get("sfx_used", [])
    qc["cache_stats"] = {
        "profile": profile,
        "render_res": render_res,
        "samples": use_samples,
        "hits": cache_hits,
        "misses": cache_misses,
        "blender_elapsed_s": round(blender_elapsed_s, 2),
        "total_elapsed_s": round(time.perf_counter() - t_total_0, 2),
        "blender_version": blender_info["version_str"],
    }
    print(json.dumps(qc, indent=2))
    if qc["verdict"] != "READY_FOR_YOUTUBE":
        raise RuntimeError(f"QC Gate FAILED: {qc['fixes']}")
    return qc


def main() -> int:
    parser = argparse.ArgumentParser(description="VideoCraft-Vault v5.0 3D Viral Shorts Render Orchestrator")
    parser.add_argument("target", help="Story project directory containing storyboard.json")
    parser.add_argument("--precheck", action="store_true", help="Render fast 270x480 grid + 540x960 HD precheck grid")
    parser.add_argument("--render", action="store_true", help="Run full 3D render + audio mix + Remotion + QC Gate")
    parser.add_argument("--only-shot", help="Force re-render only the given shot ID (e.g. S04)")
    parser.add_argument("--skip-blender", action="store_true", help="Reuse cached shots & re-mix audio/captions/Remotion only")
    parser.add_argument("--keep-cache", action="store_true", help="Keep out/shots_cache/ after READY_FOR_YOUTUBE")
    parser.add_argument("--samples", type=int, help="Override EEVEE render samples (default 8 on laptop_4gb, 16 on --full-res)")
    parser.add_argument("--full-res", action="store_true", help="Render 3D shots at native 1080x1920 instead of laptop_4gb 720x1280")
    parser.add_argument("--allow-short", action="store_true", help="Skip 55-78s length requirement for short smoke tests")
    parser.add_argument("--update-tracker", action="store_true", help="Update 05_PROJECTS/TRACKER.md on pass")
    parser.add_argument("--port", type=int, default=3405, help="Remotion port (default 3405)")
    parser.add_argument(
        "--profile",
        choices=["auto", "youtube_shorts_3d", "youtube_shorts_cartoon"],
        default="auto",
        help="QC profile (auto picks youtube_shorts_cartoon for cartoon_diorama)",
    )
    args = parser.parse_args()

    do_pre = args.precheck
    do_ren = args.render or (not args.precheck)
    render_story(
        story_dir=Path(args.target),
        precheck=do_pre,
        render=do_ren,
        only_shot=args.only_shot,
        skip_blender=args.skip_blender,
        keep_cache=args.keep_cache,
        samples=args.samples,
        full_res=args.full_res,
        allow_short=args.allow_short,
        update_tracker=args.update_tracker,
        port=args.port,
        qc_profile=args.profile,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
