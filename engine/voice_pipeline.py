#!/usr/bin/env python3
"""
Voice-First Audio Pipeline for VideoCraft-Vault v5.0.
Mode A (`--audio`): conforms real VO (ElevenLabs/mic) to 48kHz WAV -> faster-whisper (cached) -> words.tsv + 30fps speech_envelope.json.
Mode B (`--draft-tts --script`): synthesizes free draft VO via edge-tts (or Windows SAPI fallback) -> same pipeline!
"""
import argparse
import asyncio
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import wave
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np

ENGINE_DIR = Path(__file__).resolve().parent
if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

from analyze_audio_words import compute_words_with_emphasis, transcribe_words_numpy, write_words_tsv  # noqa: E402
from valley_snap import load_mono_16k  # noqa: E402


def _clean_script_text(script_path: Path) -> str:
    txt = script_path.read_text(encoding="utf-8-sig")
    if txt.lstrip().startswith("---"):
        parts = txt.split("---", 2)
        if len(parts) >= 3:
            txt = parts[2]
    lines = []
    for ln in txt.splitlines():
        s = ln.strip()
        if not s or s.startswith("#") or s.startswith(">"):
            continue
        # Strip inline tone/beat cues like [deadpan] or (Beat 1: 0-6s)
        s = re.sub(r"\[[^\]]+\]", " ", s)
        s = re.sub(r"\([^)]*\b(?:beat|cue|sfx|shot)\b[^)]*\)", " ", s, flags=re.IGNORECASE)
        s = re.sub(r"\*\*(?:Speaker|Voice|Narrator|[A-Za-z]+):\*\*", " ", s, flags=re.IGNORECASE)
        s = re.sub(r"\s+", " ", s).strip()
        if s:
            lines.append(s)
    return " ".join(lines)


def _synth_draft_tts(text: str, out_raw: Path, voice: str = "en-US-AndrewNeural") -> Path:
    """Try edge-tts first; seamlessly fall back to local Windows SAPI SpeechSynthesizer if offline."""
    out_raw.parent.mkdir(parents=True, exist_ok=True)
    mp3_path = out_raw.with_suffix(".mp3")
    try:
        import edge_tts  # type: ignore

        async def _run() -> None:
            comm = edge_tts.Communicate(text, voice)
            await comm.save(str(mp3_path))

        asyncio.run(_run())
        if mp3_path.exists() and mp3_path.stat().st_size > 1000:
            return mp3_path
    except Exception as exc:
        print(f"WARN: edge-tts failed ({exc}); using local Windows Speech fallback", file=sys.stderr)

    wav_fb = out_raw.with_suffix(".wav")
    if sys.platform == "win32":
        escaped = text.replace("'", "''")
        ps = (
            "Add-Type -AssemblyName System.Speech; "
            "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
            "$s.Rate = 1; "
            f"$s.SetOutputToWaveFile('{str(wav_fb)}'); "
            f"$s.Speak('{escaped}'); "
            "$s.Dispose()"
        )
        res = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True, check=False)
        if res.returncode == 0 and wav_fb.exists() and wav_fb.stat().st_size > 1000:
            return wav_fb
        raise RuntimeError(f"Both edge-tts and Windows SAPI TTS failed: {res.stderr}")
    raise RuntimeError("edge-tts failed and no local TTS fallback available on this OS")


def _conform_vo_48k(src_audio: Path, dst_wav: Path) -> None:
    dst_wav.parent.mkdir(parents=True, exist_ok=True)
    res = subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(src_audio),
            "-af", "highpass=f=80",
            "-ar", "48000", "-ac", "1", "-c:a", "pcm_s24le",
            str(dst_wav),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode != 0:
        raise RuntimeError(f"ffmpeg conform failed: {res.stderr}")


def compute_speech_envelope(wav_48k_mono: Path, fps: int = 30) -> Dict[str, Any]:
    """Compute normalized per-frame RMS energy (0.0..1.0) at 30fps for Blender lip-flap & acting."""
    y, sr = load_mono_16k(wav_48k_mono)
    dur_s = len(y) / float(sr) if len(y) else 0.0
    n_frames = max(1, int(math.ceil(dur_s * fps)) if "math" in globals() else int(np.ceil(dur_s * fps)))
    hop = sr / float(fps)
    raw = []
    for f in range(n_frames):
        s0 = max(0, int(round(f * hop)))
        s1 = min(len(y), max(s0 + 1, int(round((f + 1) * hop))))
        rms = float(np.sqrt(np.mean(y[s0:s1] ** 2) + 1e-12)) if s1 > s0 else 0.0
        raw.append(rms)
    arr = np.array(raw, dtype=np.float32)
    ref = float(np.percentile(arr, 95)) if len(arr) else 1.0
    ref = max(ref, 1e-4)
    norm = [round(min(1.0, max(0.0, float(v / ref))), 3) for v in arr]
    return {"fps": int(fps), "duration_s": round(dur_s, 4), "frames": norm}


def run_voice_pipeline(
    out_dir: Path,
    audio_path: Optional[Path] = None,
    script_path: Optional[Path] = None,
    draft_tts: bool = False,
    model_name: str = "small",
    language: str = "en",
    fps: int = 30,
) -> Dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    if draft_tts:
        if not script_path or not script_path.exists():
            raise FileNotFoundError(f"Script file required for --draft-tts: {script_path}")
        txt = _clean_script_text(script_path)
        raw_src = _synth_draft_tts(txt, out_dir / "voice_draft_raw")
    else:
        if not audio_path or not audio_path.exists():
            raise FileNotFoundError(f"Audio file not found: {audio_path}")
        raw_src = audio_path

    voice_wav = out_dir / "voice_48k.wav"
    _conform_vo_48k(raw_src, voice_wav)

    sha = hashlib.sha256(voice_wav.read_bytes()).hexdigest()[:16]
    cache_json = out_dir / f".whisper_cache_{sha}.json"
    y16, sr16 = load_mono_16k(voice_wav)
    if cache_json.exists():
        raw_words = json.loads(cache_json.read_text(encoding="utf-8"))
    else:
        raw_words = transcribe_words_numpy(y16, sr16, model_name=model_name, language=language)
        cache_json.write_text(json.dumps(raw_words, indent=2), encoding="utf-8")

    scored = compute_words_with_emphasis(raw_words, y16, sr16)
    words_tsv = out_dir / "words.tsv"
    write_words_tsv(scored, words_tsv)

    env = compute_speech_envelope(voice_wav, fps=fps)
    env_path = out_dir / "speech_envelope.json"
    env_path.write_text(json.dumps(env), encoding="utf-8")

    return {
        "voice_wav": str(voice_wav),
        "words_tsv": str(words_tsv),
        "speech_envelope": str(env_path),
        "word_count": len(scored),
        "duration_s": env["duration_s"],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Voice-First Audio Pipeline (VO + words.tsv + 30fps envelope)")
    parser.add_argument("--out-dir", required=True, help="Story project directory")
    parser.add_argument("--audio", help="Real VO audio path (.wav/.mp3)")
    parser.add_argument("--script", help="Script markdown file for --draft-tts")
    parser.add_argument("--draft-tts", action="store_true", help="Synthesize free draft VO from script.md")
    parser.add_argument("--model", default="small", help="faster-whisper model (default small)")
    parser.add_argument("--language", default="en", help="Language code")
    parser.add_argument("--fps", type=int, default=30, help="Envelope frame rate")
    args = parser.parse_args()

    res = run_voice_pipeline(
        out_dir=Path(args.out_dir),
        audio_path=Path(args.audio) if args.audio else None,
        script_path=Path(args.script) if args.script else None,
        draft_tts=args.draft_tts,
        model_name=args.model,
        language=args.language,
        fps=args.fps,
    )
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
