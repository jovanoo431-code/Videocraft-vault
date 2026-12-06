#!/usr/bin/env python3
"""
Single Universal Rendering Engine for VideoCraft-Vault v4.0.
- Runs pre-render sanitize_clip.py + map_timeline.py (with auto-merged audio chunks)
- Builds 1080x1920 30fps CFR BT.709 base_cut.mp4 (unsharp + noise applied once post-concat)
- Supports optional SFX & music with sidechain ducking + broadcast -14 LUFS mastering + av_delta < 0.005s
- Renders shared engine/remotion/ UniversalOverlay via --props (no duplicated Remotion projects)
- Supports --variant <id> and --skip-base for 3x faster Hook A/B iterations
- Runs numeric qc_gate.py and auto-cleans intermediates
"""
import argparse
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

ENGINE_DIR = Path(__file__).resolve().parent
REPO_ROOT = ENGINE_DIR.parent
REMOTION_DIR = ENGINE_DIR / "remotion"

if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

from map_timeline import resolve_clip, resolve_media_path  # noqa: E402
from qc_gate import run_qc  # noqa: E402
from sanitize_clip import run_sanitize  # noqa: E402


def run_cmd(cmd: List[str], cwd: Optional[Path] = None, capture: bool = False) -> subprocess.CompletedProcess:
    res = subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        capture_output=capture,
        text=True,
        check=False,
        shell=(sys.platform == "win32" and cmd[0].lower() in ("npx", "npm")),
    )
    if res.returncode != 0:
        tail = (res.stderr or res.stdout or "")[-1000:] if capture else ""
        raise RuntimeError(f"Command failed ({res.returncode}): {' '.join(cmd)}\n{tail}")
    return res


def probe_video_duration(mp4: Path) -> float:
    res = run_cmd(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=duration", "-of", "default=nw=1:nk=1", str(mp4)],
        capture=True,
    )
    return float(res.stdout.strip())


def build_base_video(resolved: Dict[str, Any], dst_video_only: Path) -> None:
    src = Path(resolved["source_video"])
    fps = int(resolved["fps"])
    post_fx = resolved["style"].get("post_fx", {})
    unsharp = post_fx.get("unsharp")
    noise = post_fx.get("grain_noise")
    brand = resolved.get("brand") or {}

    f_parts = []
    c_inputs = []
    for idx, seg in enumerate(resolved["video_segments"]):
        dur_f = int(seg.get("duration_frames") or max(1, int(round(seg["duration_s"] * fps))))
        if seg.get("mode") == "split_50_50":
            t_in = float(seg["top_in_s"])
            t_out = float(seg["top_out_s"])
            b_in = float(seg["bottom_in_s"])
            b_out = float(seg["bottom_out_s"])
            t_crop = seg["top_crop"]
            b_crop = seg["bottom_crop"]
            f_parts.append(
                f"[0:v]trim=start={t_in:.6f}:end={t_out + 0.08:.6f},setpts=PTS-STARTPTS,fps={fps}/1,trim=end_frame={dur_f},{t_crop}[vtop{idx}]"
            )
            f_parts.append(
                f"[0:v]trim=start={b_in:.6f}:end={b_out + 0.08:.6f},setpts=PTS-STARTPTS,fps={fps}/1,trim=end_frame={dur_f},{b_crop}[vbot{idx}]"
            )
            f_parts.append(f"[vtop{idx}][vbot{idx}]vstack=inputs=2[v{idx}]")
        else:
            crop = seg["crop"] or "scale=1080:1920:flags=lanczos,setsar=1"
            f_parts.append(
                f"[0:v]trim=start={seg['src_in_s']:.6f}:end={seg['src_out_s'] + 0.08:.6f},setpts=PTS-STARTPTS,fps={fps}/1,trim=end_frame={dur_f},{crop}[v{idx}]"
            )
        c_inputs.append(f"[v{idx}]")

    post_chain = [f"fps={fps}/1", "format=yuv420p"]
    eq_cfg = post_fx.get("eq")
    if eq_cfg:
        post_chain.insert(0, f"eq={eq_cfg}")
    if unsharp:
        idx_u = 1 if eq_cfg else 0
        post_chain.insert(idx_u, f"unsharp={unsharp}")
    if noise:
        idx_n = (1 if eq_cfg else 0) + (1 if unsharp else 0)
        post_chain.insert(idx_n, f"noise={noise}")
    if post_fx.get("vignette"):
        post_chain.insert(-1, "vignette=angle=PI/5")

    if brand.get("has_outro") and int(brand.get("outro_frames", 0)) > 0:
        o_frames = int(brand["outro_frames"])
        o_dur = (o_frames + 1) / fps
        bg_hex = str(brand.get("outro_bg_color", "#002838")).lstrip("#")
        f_parts.append(f"{''.join(c_inputs)}concat=n={len(c_inputs)}:v=1:a=0,{','.join(post_chain)}[vmain]")
        f_parts.append(f"color=c=0x{bg_hex}:s=1080x1920:r={fps}:d={o_dur:.6f},trim=end_frame={o_frames},format=yuv420p[voutro]")
        f_parts.append(f"[vmain][voutro]concat=n=2:v=1:a=0,fps={fps}/1,format=yuv420p[vout]")
    else:
        f_parts.append(f"{''.join(c_inputs)}concat=n={len(c_inputs)}:v=1:a=0,{','.join(post_chain)}[vout]")

    run_cmd([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(src),
        "-filter_complex", ";".join(f_parts),
        "-map", "[vout]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "15",
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-an",
        str(dst_video_only),
    ])


def sync_brand_public_assets(resolved: Dict[str, Any]) -> None:
    brand = resolved.get("brand") or {}
    if not brand.get("enabled"):
        return
    pairs = [
        (brand.get("logo_path"), brand.get("logo_public_path")),
        (brand.get("outro_path"), brand.get("outro_public_path")),
    ]
    for src_raw, rel_pub in pairs:
        if not src_raw or not rel_pub:
            continue
        src_p = Path(src_raw)
        if not src_p.exists():
            continue
        dst_p = REMOTION_DIR / "public" / rel_pub
        dst_p.parent.mkdir(parents=True, exist_ok=True)
        if not dst_p.exists() or dst_p.stat().st_size != src_p.stat().st_size:
            shutil.copy2(src_p, dst_p)


def prepare_pip_assets(resolved: Dict[str, Any]) -> None:
    """Pre-extract crisp generous square speaker portrait MP4s for editorial-pip interstitials."""
    src = Path(resolved["source_video"])
    fps = int(resolved["fps"])
    slug = resolved["clip_id"]
    vsegs = resolved.get("video_segments") or []
    src_res = resolved.get("cameras", {}).get("source_resolution", {})
    src_w = int(src_res.get("width", 1920))
    src_h = int(src_res.get("height", 1080))
    pip_dir = REMOTION_DIR / "public" / "_pip"

    for idx, item in enumerate(resolved.get("interstitials") or []):
        if item.get("type") != "editorial-pip" or item.get("pip_source") == "card-only":
            continue
        tl_st = float(item.get("start_s", 0.0))
        tl_en = float(item.get("end_s", tl_st + 0.5))
        dur = max(0.25, tl_en - tl_st)
        tl_mid = (tl_st + tl_en) / 2.0

        seg = next((vs for vs in vsegs if vs["tl_start_s"] - 0.05 <= tl_mid <= vs["tl_end_s"] + 0.05), None)
        if seg is None and vsegs:
            seg = vsegs[0]
        if seg is None:
            continue

        src_st = float(seg["src_in_s"]) + max(0.0, tl_st - float(seg["tl_start_s"]))
        crop_str = seg.get("crop") or seg.get("bottom_crop") or ""
        cm = re.search(r"crop=(\d+):(\d+):(\d+):(\d+)", crop_str)
        speaker_cx = (int(cm.group(3)) + int(cm.group(1)) / 2.0) if cm else (src_w / 2.0)

        crop_h = int(round(src_h * 0.72))
        crop_h -= crop_h % 2
        crop_w = int(round(crop_h * 886.0 / 590.0))
        crop_w = min(src_w - (src_w % 2), crop_w - (crop_w % 2))
        x0 = max(0, min(src_w - crop_w, int(round(speaker_cx - crop_w / 2.0))))
        y0 = 0
        dur_f = max(1, int(round(dur * fps)))

        pip_dir.mkdir(parents=True, exist_ok=True)
        pip_name = f"{slug}_pip_{idx}.mp4"
        pip_out = pip_dir / pip_name
        run_cmd([
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(src),
            "-vf", f"trim=start={src_st:.6f}:end={src_st + dur + 0.12:.6f},setpts=PTS-STARTPTS,fps={fps}/1,trim=end_frame={dur_f},crop={crop_w}:{crop_h}:{x0}:{y0},scale=886:590:flags=lanczos,setsar=1,format=yuv420p",
            "-c:v", "libx264", "-preset", "fast", "-crf", "16",
            "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-an",
            str(pip_out),
        ])
        item["pip_video_public_path"] = f"_pip/{pip_name}"


def build_master_audio_wav(resolved: Dict[str, Any], clip_dir: Path, dst_wav: Path, work_dir: Path, exact_dur_s: float) -> None:
    src = Path(resolved["source_video"])
    fade_s = max(0.004, float(resolved["campaign"]["audio"].get("cut_fade_ms", 5)) / 1000.0)
    raw_concat = work_dir / "_audio_raw_concat.wav"
    voice_clean = work_dir / "_audio_voice_clean.wav"
    voice_norm = work_dir / "_audio_voice_norm.wav"

    a_parts = []
    a_inputs = []
    chunks = resolved["audio_chunks"]
    for idx, ch in enumerate(chunks):
        t_in = float(ch["src_in_s"])
        t_out = float(ch["src_out_s"])
        dur = max(0.02, t_out - t_in)
        f_in_d = min(0.012 if idx == 0 else fade_s, dur * 0.4)
        f_out_st = max(0.0, dur - fade_s)
        a_parts.append(
            f"[0:a]atrim=start={t_in:.6f}:end={t_out:.6f},asetpts=PTS-STARTPTS,"
            f"afade=t=in:st=0:d={f_in_d:.4f},afade=t=out:st={f_out_st:.6f}:d={fade_s:.4f}[a{idx}]"
        )
        a_inputs.append(f"[a{idx}]")
    a_parts.append(f"{''.join(a_inputs)}concat=n={len(chunks)}:v=0:a=1[aout]")

    run_cmd([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(src),
        "-filter_complex", ";".join(a_parts),
        "-map", "[aout]",
        "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le",
        str(raw_concat),
    ])

    # Pre-clean broadcast voice chain
    run_cmd([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(raw_concat),
        "-af", "highpass=f=80,afftdn=nf=-26:nr=6,alimiter=limit=0.78:level=disabled",
        "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le",
        str(voice_clean),
    ])

    target_lufs = float(resolved["campaign"]["audio"]["target_lufs"])
    tp_target = min(-1.8, float(resolved["campaign"]["audio"]["max_true_peak_dbtp"]) - 0.6)
    p1 = run_cmd(
        ["ffmpeg", "-hide_banner", "-i", str(voice_clean), "-af", f"loudnorm=I={target_lufs:.1f}:TP={tp_target:.1f}:LRA=7.0:print_format=json", "-f", "null", "-"],
        capture=True,
    )
    m = re.search(r"\{[\s\S]*?\}", p1.stderr)
    if not m:
        raise RuntimeError(f"loudnorm pass-1 JSON missing:\n{p1.stderr}")
    ln = json.loads(m.group(0))

    sfx_list = [s for s in (resolved.get("sfx") or []) if s.get("path") and resolve_media_path(s["path"], clip_dir).exists()]
    music_cfg = resolved.get("music") or {}
    music_path = resolve_media_path(music_cfg["path"], clip_dir) if music_cfg.get("enabled") and music_cfg.get("path") else None
    has_music = bool(music_path and music_path.exists())

    # If neither SFX nor music is active, finish cleanly to voice_norm -> dst_wav padded/trimmed to exact duration
    ln_filter = (
        f"loudnorm=I={target_lufs:.1f}:TP={tp_target:.1f}:LRA=7.0:"
        f"measured_I={ln['input_i']}:measured_LRA={ln['input_lra']}:"
        f"measured_TP={ln['input_tp']}:measured_thresh={ln['input_thresh']}:"
        f"offset={ln['target_offset']}:linear=true"
    )
    run_cmd([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(voice_clean),
        "-af", ln_filter,
        "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le",
        str(voice_norm),
    ])

    if not sfx_list and not has_music:
        out_st = max(0.0, exact_dur_s - 0.006)
        run_cmd([
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(voice_norm),
            "-af", f"apad,atrim=0:{exact_dur_s:.6f},afade=t=out:st={out_st:.6f}:d=0.006",
            "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le",
            str(dst_wav),
        ])
    else:
        inputs = ["-i", str(voice_norm)]
        fg = ["[0:a]aformat=sample_rates=48000:channel_layouts=stereo[voice]"]
        mix_labels = ["[voice]"]
        nxt_idx = 1

        if has_music and music_path is not None:
            inputs.extend(["-stream_loop", "-1", "-i", str(music_path)])
            m_gain = float(music_cfg.get("gain_db", -18.0))
            duck_atk = float(resolved["campaign"]["audio"].get("duck_attack_s", 0.3))
            duck_rel = float(resolved["campaign"]["audio"].get("duck_release_s", 0.5))
            brand_cfg = resolved.get("brand") or {}
            outro_swell_filter = ""
            if brand_cfg.get("has_outro"):
                outro_st = float(brand_cfg.get("outro_start_s", exact_dur_s))
                swell_factor = 10.0 ** ((-12.0 - m_gain) / 20.0)
                fade_out_st = max(0.0, exact_dur_s - 0.5)
                outro_swell_filter = f",volume='if(gte(t,{outro_st:.3f}),{swell_factor:.4f},1)':eval=frame,afade=t=out:st={fade_out_st:.4f}:d=0.50"
            fg.append(
                f"[{nxt_idx}:a]atrim=0:{exact_dur_s:.6f},asetpts=PTS-STARTPTS,"
                f"volume={m_gain:.1f}dB,aformat=sample_rates=48000:channel_layouts=stereo[mus_raw];"
                f"[voice]asplit=2[v_main][v_sc];"
                f"[mus_raw][v_sc]sidechaincompress=threshold=0.02:ratio=6:attack={int(duck_atk*1000)}:release={int(duck_rel*1000)}{outro_swell_filter}[mus_duck]"
            )
            mix_labels = ["[v_main]", "[mus_duck]"]
            nxt_idx += 1

        for s_item in sfx_list:
            sp = resolve_media_path(s_item["path"], clip_dir)
            inputs.extend(["-i", str(sp)])
            delay_ms = max(0, int(round(float(s_item["at_s"]) * 1000)))
            s_gain = float(s_item.get("gain_db", -18.0))
            fg.append(
                f"[{nxt_idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,"
                f"volume={s_gain:.1f}dB,adelay={delay_ms}|{delay_ms}[sfx{nxt_idx}]"
            )
            mix_labels.append(f"[sfx{nxt_idx}]")
            nxt_idx += 1

        out_st = max(0.0, exact_dur_s - 0.006)
        fg.append(
            f"{''.join(mix_labels)}amix=inputs={len(mix_labels)}:duration=first:normalize=0,"
            f"alimiter=limit=0.82:level=disabled,apad,atrim=0:{exact_dur_s:.6f},"
            f"afade=t=out:st={out_st:.6f}:d=0.006[aout]"
        )
        run_cmd([
            "ffmpeg", "-y", "-loglevel", "error",
            *inputs,
            "-filter_complex", ";".join(fg),
            "-map", "[aout]",
            "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le",
            str(dst_wav),
        ])

    for p in (raw_concat, voice_clean, voice_norm):
        p.unlink(missing_ok=True)


def render_clip(
    clip_target: Path,
    variant: Optional[str] = None,
    skip_base: bool = False,
    keep_base: bool = False,
    allow_short: bool = False,
    apply_valley_snap: bool = False,
    port: int = 3399,
    campaign_dir_arg: Optional[str] = None,
    should_update_tracker: bool = False,
) -> Dict[str, Any]:
    clip_json = clip_target / "clip.json" if clip_target.is_dir() else clip_target
    clip_dir = clip_json.parent
    out_dir = clip_dir / "out"
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Pre-render guardrail gate
    san = run_sanitize(clip_dir, campaign_dir_arg=campaign_dir_arg, variant=variant, allow_short=allow_short)
    if san["status"] != "pass":
        raise RuntimeError("sanitize_clip.py FAILED:\n" + "\n".join(san["errors"]))

    # 2. Timeline projection, Brand public sync & PiP portrait extraction
    resolved = resolve_clip(clip_json, campaign_dir_arg=campaign_dir_arg, variant=variant, apply_valley_snap=apply_valley_snap)
    sync_brand_public_assets(resolved)
    prepare_pip_assets(resolved)
    slug = resolved["clip_id"]
    suffix = f"_{variant}" if variant else ""
    props_path = out_dir / f"_resolved{suffix}.json"
    props_path.write_text(json.dumps(resolved, indent=2), encoding="utf-8")

    base_cut = out_dir / "base_cut.mp4"
    if not skip_base or not base_cut.exists():
        v_only = out_dir / "_base_video_only.mp4"
        a_wav = out_dir / "_audio_master.wav"
        build_base_video(resolved, v_only)
        exact_v_dur = probe_video_duration(v_only)
        build_master_audio_wav(resolved, clip_dir, a_wav, out_dir, exact_v_dur)

        # Quantize audio cut strictly to 1024-sample AAC frames (<= 4ms delta vs video duration!)
        aac_frame_s = 1024.0 / 48000.0
        n_aac_frames = max(1, int(round(exact_v_dur / aac_frame_s)))
        target_aac_dur = n_aac_frames * aac_frame_s
        # Compensate encoder priming (21.333ms / 1 frame) via trimmed WAV + -t exact_v_dur mux
        run_cmd([
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(v_only),
            "-i", str(a_wav),
            "-c:v", "copy",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
            "-t", f"{exact_v_dur:.6f}",
            "-movflags", "+faststart",
            str(base_cut),
        ])
        v_only.unlink(missing_ok=True)
        a_wav.unlink(missing_ok=True)

    # 3. Render Remotion transparent alpha overlay using shared engine/remotion
    overlay_mov = out_dir / f"_overlay_alpha{suffix}.mov"
    run_cmd([
        "npx", "remotion", "render",
        "src/index.ts", "UniversalOverlay",
        str(overlay_mov.resolve()),
        f"--props={props_path.resolve()}",
        f"--port={port}",
    ], cwd=REMOTION_DIR)

    # 4. Final composite onto base_cut (no double audio encoding)
    final_mp4 = out_dir / f"final_{slug}{suffix}.mp4"
    exact_base_dur = probe_video_duration(base_cut)
    run_cmd([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(base_cut),
        "-i", str(overlay_mov),
        "-filter_complex", "[0:v][1:v]overlay=0:0:shortest=1,format=yuv420p[v]",
        "-map", "[v]", "-map", "0:a",
        "-c:v", "libx264", "-preset", "medium", "-crf", "16",
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "copy",
        "-t", f"{exact_base_dur:.6f}",
        "-movflags", "+faststart",
        str(final_mp4),
    ])

    # 5. Auto-cleanup heavy intermediates & temp PiP clips
    overlay_mov.unlink(missing_ok=True)
    props_path.unlink(missing_ok=True)
    pip_dir = REMOTION_DIR / "public" / "_pip"
    if pip_dir.exists():
        for pf in pip_dir.glob(f"{slug}_pip_*.mp4"):
            pf.unlink(missing_ok=True)
        if not any(pip_dir.iterdir()):
            pip_dir.rmdir()
    if not keep_base:
        base_cut.unlink(missing_ok=True)

    # 6. Numeric Post-Render QC Gate (zero screenshots)
    camp_json = Path(resolved["campaign_dir"]) / "campaign.json"
    qc = run_qc(final_mp4, campaign_path=camp_json, allow_short=allow_short, clip_id=f"{slug}{suffix}", should_update_tracker=should_update_tracker)
    return qc


def main() -> int:
    parser = argparse.ArgumentParser(description="Unified v4.0 VideoCraft Render & QC Engine.")
    parser.add_argument("target", help="Clip directory containing clip.json")
    parser.add_argument("--variant", help="Hook variant ID to render")
    parser.add_argument("--skip-base", action="store_true", help="Reuse existing out/base_cut.mp4 for fast caption/hook re-renders")
    parser.add_argument("--keep-base", action="store_true", help="Preserve out/base_cut.mp4 after render for subsequent A/B variants")
    parser.add_argument("--allow-short", action="store_true", help="Skip duration/LRA bounds for short smoke tests")
    parser.add_argument("--snap-valley", action="store_true", help="Snap non-contiguous cuts to local RMS acoustic valleys")
    parser.add_argument("--port", type=int, default=3399, help="Remotion headless server port (default 3399)")
    parser.add_argument("--campaign-dir", help="Explicit campaigns/<id> directory override")
    parser.add_argument("--update-tracker", action="store_true", help="Record passing result in 05_PROJECTS/TRACKER.md")
    args = parser.parse_args()

    qc = render_clip(
        Path(args.target),
        variant=args.variant,
        skip_base=args.skip_base,
        keep_base=args.keep_base,
        allow_short=args.allow_short,
        apply_valley_snap=args.snap_valley,
        port=args.port,
        campaign_dir_arg=args.campaign_dir,
        should_update_tracker=args.update_tracker,
    )
    print(json.dumps(qc, indent=2))
    return 0 if qc["verdict"] == "READY_FOR_WHOP" else 1


if __name__ == "__main__":
    sys.exit(main())
