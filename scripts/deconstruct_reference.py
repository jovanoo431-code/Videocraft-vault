#!/usr/bin/env python3
"""
VideoCraft-Vault v2.0 — Reverse-Engineering Deconstructor
Measures duration, exact CFR/color, shot cuts & ASL (PySceneDetect or FFmpeg scene fallback),
ebur128 loudness/True Peak, BPM/onset density (librosa or FFmpeg PCM energy fallback),
and renders opening_grid.jpg + contact_sheet.jpg + draft Ref-NNN Markdown note.
"""
import argparse
import array
import datetime
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


def run_ffprobe(video_path: Path) -> Dict[str, Any]:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(video_path)],
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode != 0:
        raise RuntimeError(f"ffprobe failed: {res.stderr.strip()}")
    return json.loads(res.stdout)


def detect_scenes(video_path: Path, duration: float, threshold: float = 0.30) -> Tuple[List[float], str]:
    """Detect cut timestamps using PySceneDetect if available, else pure FFmpeg."""
    try:
        from scenedetect import SceneManager, open_video
        from scenedetect.detectors import ContentDetector

        video = open_video(str(video_path))
        manager = SceneManager()
        manager.add_detector(ContentDetector(threshold=27.0))
        manager.detect_scenes(video)
        scene_list = manager.get_scene_list()
        cuts = [round(s[0].get_seconds(), 3) for s in scene_list[1:] if s[0].get_seconds() > 0.05]
        return cuts, "pyscenedetect"
    except ImportError:
        pass

    # Pure FFmpeg fallback
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-i",
        str(video_path),
        "-vf",
        f"select=gt(scene\\,{threshold}),showinfo",
        "-f",
        "null",
        "-",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    cuts: List[float] = []
    for match in re.finditer(r"pts_time:\s*([0-9]+(?:\.[0-9]+)?)", res.stderr):
        t = round(float(match.group(1)), 3)
        if 0.05 < t < max(0.1, duration - 0.05):
            if not cuts or (t - cuts[-1]) >= 0.15:
                cuts.append(t)
    return cuts, "ffmpeg_scene_filter_fallback"


def measure_ebur128(video_path: Path) -> Dict[str, Optional[float]]:
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-nostats",
        "-i",
        str(video_path),
        "-af",
        "ebur128=peak=true",
        "-f",
        "null",
        "-",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    stderr = res.stderr or ""
    idx = stderr.rfind("Summary:")
    tail = stderr[idx:] if idx != -1 else stderr[-1500:]

    def extract_num(pattern: str) -> Optional[float]:
        m = re.search(pattern, tail)
        return round(float(m.group(1)), 2) if m else None

    lufs = extract_num(r"I:\s*(-?[0-9]+(?:\.[0-9]+)?)\s*LUFS")
    lra = extract_num(r"LRA:\s*(-?[0-9]+(?:\.[0-9]+)?)\s*LU")
    peak = extract_num(r"Peak:\s*(-?[0-9]+(?:\.[0-9]+)?)\s*dBFS")
    return {
        "lufs_integrated": lufs,
        "lra_lu": lra,
        "true_peak_dbtp": peak,
    }


def estimate_bpm(video_path: Path, has_audio: bool, known_bpm: Optional[float]) -> Dict[str, Any]:
    if known_bpm is not None:
        return {"bpm": round(float(known_bpm), 1), "method": "user_provided"}
    if not has_audio:
        return {"bpm": None, "method": "no_audio_stream"}

    try:
        import librosa  # type: ignore

        y, sr = librosa.load(str(video_path), sr=22050, mono=True, duration=60.0)
        tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
        val = float(tempo[0]) if hasattr(tempo, "__len__") else float(tempo)
        return {"bpm": round(val, 1), "method": "librosa_beat_track"}
    except Exception:
        pass

    # Lightweight zero-dependency FFmpeg PCM energy autocorrelation fallback (100Hz envelope)
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-t",
        "45",
        "-i",
        str(video_path),
        "-vn",
        "-ac",
        "1",
        "-ar",
        "8000",
        "-f",
        "s16le",
        "-",
    ]
    res = subprocess.run(cmd, capture_output=True, check=False)
    if res.returncode != 0 or len(res.stdout) < 16000:
        return {"bpm": None, "method": "ffmpeg_pcm_insufficient_audio"}

    samples = array.array("h")
    usable = len(res.stdout) - (len(res.stdout) % 2)
    samples.frombytes(res.stdout[:usable])
    hop = 80  # 100 Hz envelope (10ms step)
    env: List[float] = []
    for i in range(0, len(samples) - hop, hop):
        chunk = samples[i : i + hop]
        rms = math.sqrt(sum(s * s for s in chunk) / hop)
        env.append(rms)

    if len(env) < 200 or max(env) < 10.0:
        return {"bpm": None, "method": "ffmpeg_pcm_silent"}

    # Positive onset flux
    flux = [max(0.0, env[i] - env[i - 1]) for i in range(1, len(env))]
    best_lag = 50
    best_score = -1.0
    # Scan 75..165 BPM => lag in 10ms steps: 6000 / bpm
    for bpm_cand in range(75, 166):
        lag = round(6000 / bpm_cand)
        if lag >= len(flux) - 10:
            continue
        score = sum(flux[j] * flux[j - lag] for j in range(lag, len(flux)))
        if score > best_score:
            best_score = score
            best_lag = lag

    est = round(6000.0 / best_lag, 1) if best_lag > 0 else None
    return {"bpm": est, "method": "ffmpeg_pcm_flux_fallback"}


def extract_frame(video_path: Path, sec: float, out_jpg: Path) -> bool:
    cmd = [
        "ffmpeg",
        "-y",
        "-loglevel",
        "error",
        "-ss",
        f"{sec:.3f}",
        "-i",
        str(video_path),
        "-frames:v",
        "1",
        "-q:v",
        "3",
        str(out_jpg),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    return res.returncode == 0 and out_jpg.exists() and out_jpg.stat().st_size > 0


def build_grid(frames: List[Tuple[str, Path]], cols: int, out_path: Path) -> str:
    """Build grid JPEG using Pillow if available (with captions), else FFmpeg tile fallback."""
    valid = [(lbl, p) for lbl, p in frames if p.exists() and p.stat().st_size > 0]
    if not valid:
        raise RuntimeError(f"No valid frames available to build grid {out_path}")

    try:
        from PIL import Image, ImageDraw  # type: ignore

        thumbs = []
        target_w = 320
        for lbl, p in valid:
            with Image.open(p) as im:
                im = im.convert("RGB")
                ratio = target_w / float(im.width)
                im_resized = im.resize((target_w, max(1, int(im.height * ratio))))
                draw = ImageDraw.Draw(im_resized)
                draw.rectangle([4, 4, 118, 28], fill=(10, 12, 16))
                draw.text((10, 10), lbl, fill=(248, 250, 252))
                thumbs.append(im_resized)

        w, h = thumbs[0].size
        rows = math.ceil(len(thumbs) / cols)
        sheet = Image.new("RGB", (cols * w, rows * h), (12, 14, 18))
        for idx, thumb in enumerate(thumbs):
            r = idx // cols
            c = idx % cols
            sheet.paste(thumb, (c * w, r * h))
        out_path.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(out_path, quality=88)
        return "pillow"
    except ImportError:
        pass

    # Pure FFmpeg tile fallback
    tmp_seq_dir = out_path.parent / f".seq_{out_path.stem}"
    if tmp_seq_dir.exists():
        shutil.rmtree(tmp_seq_dir)
    tmp_seq_dir.mkdir(parents=True, exist_ok=True)
    for idx, (_, src_jpg) in enumerate(valid, start=1):
        shutil.copy2(src_jpg, tmp_seq_dir / f"f_{idx:03d}.jpg")

    rows = math.ceil(len(valid) / cols)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg",
        "-y",
        "-loglevel",
        "error",
        "-framerate",
        "1",
        "-i",
        str(tmp_seq_dir / "f_%03d.jpg"),
        "-vf",
        f"scale=320:-2,tile={cols}x{rows}:margin=4:padding=4:color=0x0B0E14",
        "-frames:v",
        "1",
        "-q:v",
        "3",
        str(out_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    shutil.rmtree(tmp_seq_dir, ignore_errors=True)
    if res.returncode != 0 or not out_path.exists():
        raise RuntimeError(f"FFmpeg tile grid failed for {out_path}: {res.stderr}")
    return "ffmpeg_tile_fallback"


def render_markdown_draft(metrics: Dict[str, Any], slug: str, ref_id: str) -> str:
    today = datetime.date.today().isoformat()
    shots = metrics["cuts"]["shots"]
    shot_rows = "\n".join(
        f"| `{s['start_s']:.2f}` | `{s['end_s']:.2f}` | `{s['duration_s']:.2f}s` | `TODO` | `TODO (a-roll/punch/split/b-roll)` | `TODO` |"
        for s in shots[:16]
    )
    return f"""---
title: "{ref_id} — {slug}"
type: reference-deconstruction
category: references
status: draft
ref_id: "{ref_id}"
archetype: "TODO-archetype"
format: "{metrics['stream']['width']}x{metrics['stream']['height']}@{metrics['stream']['r_frame_rate']}"
duration_s: {metrics['stream']['duration_s']}
fps_exact: "{metrics['stream']['r_frame_rate']}"
platform: "TikTok / Reels / Shorts"
asl_sec: {metrics['cuts']['asl_sec']}
first_change_sec: {metrics['cuts']['first_change_sec']}
lufs_integrated: {metrics['audio']['lufs_integrated'] if metrics['audio']['lufs_integrated'] is not None else 'null'}
true_peak_dbtp: {metrics['audio']['true_peak_dbtp'] if metrics['audio']['true_peak_dbtp'] is not None else 'null'}
bpm: {metrics['rhythm']['bpm'] if metrics['rhythm']['bpm'] is not None else 0}
bpm_estimated: {metrics['rhythm']['bpm'] if metrics['rhythm']['bpm'] is not None else 'null'}
palette_accent: "#TODOHEX"
hook_type: "TODO-hook-type"
energy: "medium"
tags:
  - videocraft
  - reference-deconstruction
  - reverse-engineered
updated: {today}
---

# {ref_id} — {slug}

> [!NOTE] Bozza Generata da `deconstruct_reference.py`
> Completa i campi `TODO` dopo aver ispezionato visivamente `opening_grid.jpg` e `contact_sheet.jpg` (`Mute-Test`, safe zone, tipografia e palette 1-accent). Poi imposta `status: canonical`.

Collegamenti: [[_TEMPLATE_Reference]] · [[Retention-Physics]] · [[Anti-Slop-Rules]] · [[Audio-And-Rhythm-Standards]].

---

## 1. Telemetria Estratta Automaticamente

| Metrica | Valore Reale Misurato |
| :--- | :--- |
| **Risoluzione & FPS Esatto** | `{metrics['stream']['width']}x{metrics['stream']['height']}` · `r={metrics['stream']['r_frame_rate']}` / `avg={metrics['stream']['avg_frame_rate']}` (`CFR={metrics['stream']['cfr_ok']}`) |
| **Spazio Colore** | `{metrics['stream']['color_space']}` (`primaries={metrics['stream']['color_primaries']}`) |
| **Durata Totale** | `{metrics['stream']['duration_s']}s` |
| **Shot Rilevati & ASL** | `{metrics['cuts']['shot_count']}` shot · **ASL = `{metrics['cuts']['asl_sec']}s`** (`method={metrics['cuts']['method']}`) |
| **Primo Cambio Visivo** | `{metrics['cuts']['first_change_sec']}s` |
| **Loudness & True Peak** | `{metrics['audio']['lufs_integrated']} LUFS` · `LRA {metrics['audio']['lra_lu']} LU` · `Peak {metrics['audio']['true_peak_dbtp']} dBFS` |
| **BPM Stimato** | `{metrics['rhythm']['bpm']}` (`method={metrics['rhythm']['method']}`) |

---

## 2. Analisi Mute-Test (0.0s – 3.0s) & Craft Visivo (`TODO`)

- **Frame 0.0s (Mute-Test):** `TODO descrivi cosa comunica senza audio`
- **Meccanismo Primo Cambio (<1s):** `TODO descrivi il cambio rilevato a {metrics['cuts']['first_change_sec']}s`
- **Safe Zones & Accent Color:** `TODO conferma assenza glow halo / gradient text e identifica singolo accent #HEX`

---

## 3. Sequenza Shot Rilevata

| Start | End | Durata | Funzione Retention | Layout | Note Motion & Audio (`TODO`) |
| :---: | :---: | :---: | :--- | :--- | :--- |
{shot_rows}
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Reverse-engineer a benchmark video into deterministic telemetry + contact sheets.")
    parser.add_argument("video", help="Input video file")
    parser.add_argument("--slug", default="Untitled-Reference", help="Slug for Ref note filename")
    parser.add_argument("--ref-id", default="Ref-005", help="Reference ID e.g. Ref-005")
    parser.add_argument("--out-dir", help="Directory for grids and metrics JSON (default: tmp/deconstruct_<slug>)")
    parser.add_argument("--note-out", help="Output path for Markdown deconstruction draft")
    parser.add_argument("--no-write-note", action="store_true", help="Do not write Markdown note")
    parser.add_argument("--bpm", type=float, help="Optional known BPM override")
    parser.add_argument("--scene-threshold", type=float, default=0.30, help="FFmpeg scene fallback threshold (default 0.30)")
    parser.add_argument("--json", action="store_true", help="Print JSON telemetry on stdout")
    args = parser.parse_args()

    src = Path(args.video)
    if not src.exists():
        print(f"Error: video not found: {src}", file=sys.stderr)
        return 2

    out_dir = Path(args.out_dir) if args.out_dir else Path("tmp") / f"deconstruct_{args.slug}"
    out_dir.mkdir(parents=True, exist_ok=True)

    meta = run_ffprobe(src)
    v = next((s for s in meta.get("streams", []) if s.get("codec_type") == "video"), None)
    a = next((s for s in meta.get("streams", []) if s.get("codec_type") == "audio"), None)
    if not v:
        print("Error: no video stream in file.", file=sys.stderr)
        return 1

    dur = float(v.get("duration") or meta.get("format", {}).get("duration") or 0.0)
    r_frac = v.get("r_frame_rate", "30/1")
    avg_frac = v.get("avg_frame_rate", r_frac)

    def _f(fr: str) -> float:
        n, d = fr.split("/") if "/" in fr else (fr, "1")
        return float(n) / float(d) if float(d) else 0.0

    cfr_ok = abs(_f(r_frac) - _f(avg_frac)) < 0.05
    cuts, scene_method = detect_scenes(src, dur, threshold=args.scene_threshold)

    boundaries = [0.0] + cuts + [dur]
    shots = []
    for i in range(len(boundaries) - 1):
        s_t = round(boundaries[i], 3)
        e_t = round(boundaries[i + 1], 3)
        d_t = round(max(0.0, e_t - s_t), 3)
        if d_t > 0.02:
            shots.append({"index": len(shots) + 1, "start_s": s_t, "end_s": e_t, "duration_s": d_t})

    asl = round(sum(s["duration_s"] for s in shots) / max(1, len(shots)), 2)
    first_change = round(cuts[0], 2) if cuts else None
    audio_stats = measure_ebur128(src) if a else {"lufs_integrated": None, "lra_lu": None, "true_peak_dbtp": None}
    bpm_stats = estimate_bpm(src, a is not None, args.bpm)

    # Extract frames safely into temp subdir and render grids
    with tempfile.TemporaryDirectory() as tmpd:
        tmp_path = Path(tmpd)
        max_safe = max(0.0, dur - 0.12)
        open_times = [round(min(t, max_safe), 3) for t in [0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0] if t <= dur + 0.01]
        if not open_times:
            open_times = [0.0]

        open_frames: List[Tuple[str, Path]] = []
        for idx, t in enumerate(open_times):
            p = tmp_path / f"open_{idx}.jpg"
            if extract_frame(src, t, p):
                open_frames.append((f"{t:.1f}s", p))

        sheet_count = 12
        step = max(0.1, (max_safe / max(1, sheet_count - 1))) if max_safe > 0 else 0.0
        sheet_frames: List[Tuple[str, Path]] = []
        for idx in range(sheet_count):
            t = round(min(max_safe, idx * step), 3)
            p = tmp_path / f"sheet_{idx}.jpg"
            if extract_frame(src, t, p):
                sheet_frames.append((f"{t:.1f}s", p))

        opening_grid = out_dir / "opening_grid.jpg"
        contact_sheet = out_dir / "contact_sheet.jpg"
        open_renderer = build_grid(open_frames, cols=min(7, len(open_frames)), out_path=opening_grid)
        sheet_renderer = build_grid(sheet_frames, cols=4, out_path=contact_sheet)

    metrics: Dict[str, Any] = {
        "status": "ok",
        "source": str(src),
        "stream": {
            "width": v.get("width"),
            "height": v.get("height"),
            "r_frame_rate": r_frac,
            "avg_frame_rate": avg_frac,
            "cfr_ok": cfr_ok,
            "color_space": v.get("color_space") or "unspecified",
            "color_primaries": v.get("color_primaries") or "unspecified",
            "duration_s": round(dur, 3),
        },
        "cuts": {
            "method": scene_method,
            "cut_timestamps_s": cuts,
            "shot_count": len(shots),
            "asl_sec": asl,
            "first_change_sec": first_change,
            "shots": shots,
        },
        "audio": audio_stats,
        "rhythm": bpm_stats,
        "artifacts": {
            "opening_grid": str(opening_grid),
            "contact_sheet": str(contact_sheet),
            "grid_renderer": open_renderer or sheet_renderer,
        },
    }

    metrics_file = out_dir / "deconstruct_metrics.json"
    metrics_file.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    note_written = None
    if not args.no_write_note:
        note_path = Path(args.note_out) if args.note_out else Path("02_REFERENCE_DECONSTRUCTIONS") / f"{args.ref_id}-{args.slug}.md"
        note_path.parent.mkdir(parents=True, exist_ok=True)
        note_path.write_text(render_markdown_draft(metrics, args.slug, args.ref_id), encoding="utf-8")
        note_written = str(note_path)

    metrics["artifacts"]["note_draft"] = note_written
    metrics["artifacts"]["metrics_json"] = str(metrics_file)

    if args.json:
        print(json.dumps(metrics, indent=2))
    else:
        print(f"Deconstructed : {src} ({dur:.2f}s, {v.get('width')}x{v.get('height')}, CFR={cfr_ok})")
        print(f"Shots / ASL   : {len(shots)} shots, ASL={asl}s, first_change={first_change}s [{scene_method}]")
        print(f"Audio / BPM   : {audio_stats['lufs_integrated']} LUFS, TP={audio_stats['true_peak_dbtp']} dBFS, BPM={bpm_stats['bpm']} [{bpm_stats['method']}]")
        print(f"Outputs       : {opening_grid} | {contact_sheet} | {metrics_file}")
        if note_written:
            print(f"Markdown Draft: {note_written}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
