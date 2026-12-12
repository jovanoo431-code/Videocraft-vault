#!/usr/bin/env python3
"""
Voice-First Audio Pipeline for VideoCraft-Vault v5.1 (Real Studio Rescue).
- Mode A (`--audio`): conforms real VO (ElevenLabs/mic) -> vocal polish -> faster-whisper -> words.tsv + 30fps envelope.
- Mode B (`--draft-tts --script`): EXCLUSIVELY uses English neural `edge-tts` with automatic
  dual-voice dialogue switching (`en-US-AndrewMultilingualNeural` + `en-US-BrianNeural`).
  NO local Windows SAPI fallback (never emits Italian/robotic fallback audio).
"""
import argparse
import asyncio
import hashlib
import json
import math
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

ENGINE_DIR = Path(__file__).resolve().parent
if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

from analyze_audio_words import compute_words_with_emphasis, transcribe_words_numpy, write_words_tsv  # noqa: E402
from valley_snap import load_mono_16k  # noqa: E402

DEFAULT_VOICE_A = "en-US-AndrewNeural"
DEFAULT_VOICE_B = "en-US-BrianNeural"


def _parse_script_segments(
    script_path: Path,
    voice_a: str = DEFAULT_VOICE_A,
    voice_b: str = DEFAULT_VOICE_B,
    base_rate: str = "+12%",
) -> List[Tuple[str, str, float, str, str]]:
    """Parse script.md into ordered (voice_id, spoken_text, pause_before_s, rate, pitch) chunks."""
    txt = script_path.read_text(encoding="utf-8-sig")
    if txt.lstrip().startswith("---"):
        parts = txt.split("---", 2)
        if len(parts) >= 3:
            txt = parts[2]

    segments: List[Tuple[str, str, float, str, str]] = []
    quote_turn = 0
    for ln in txt.splitlines():
        s = ln.strip()
        if not s or s.startswith("#") or s.startswith(">"):
            quote_turn = 0
            continue

        explicit_b = bool(
            re.search(r"\[(?:speaker|voice)\s*:\s*b\]", s, flags=re.IGNORECASE)
            or re.match(r"^(?:\*\*)?(?:Maya|Friend|Guest|Speaker\s*B|Voice\s*B|B)\s*:(?:\*\*)?", s, flags=re.IGNORECASE)
        )
        explicit_a = bool(
            re.search(r"\[(?:speaker|voice)\s*:\s*a\]", s, flags=re.IGNORECASE)
            or re.match(r"^(?:\*\*)?(?:Narrator|Alex|Host|Speaker\s*A|Voice\s*A|A)\s*:(?:\*\*)?", s, flags=re.IGNORECASE)
        )

        is_rehook = bool(
            re.search(r"\[(?:whispering|rehook)\]", s, flags=re.IGNORECASE)
            or re.search(
                r"\bwait,?\s+(?:it\s+gets\s+worse|so\s+what'?s\s+the\s+(?:real\s+|actual\s+)?catch|what'?s\s+the\s+(?:real\s+)?problem)\b",
                s,
                flags=re.IGNORECASE,
            )
        )
        is_excited = bool(re.search(r"\[excited\]", s, flags=re.IGNORECASE))
        is_deadpan_joke = bool(re.search(r"\[deadpan_joke\]", s, flags=re.IGNORECASE))
        is_sad_story = bool(re.search(r"\[sad_story\]", s, flags=re.IGNORECASE))
        has_prosody_tag = is_rehook or is_excited or is_deadpan_joke or is_sad_story

        is_quoted_line = s.startswith('"') and ('"' in s[1:])
        if explicit_b:
            use_voice = voice_b
        elif explicit_a:
            use_voice = voice_a
        elif is_quoted_line:
            use_voice = voice_b if (quote_turn % 2 == 1) else voice_a
            quote_turn += 1
        else:
            use_voice = voice_a
            quote_turn = 0

        # Clean inline cue tags & speaker prefixes
        clean = re.sub(r"\[[^\]]+\]", " ", s)
        clean = re.sub(r"\([^)]*\b(?:beat|cue|sfx|shot)\b[^)]*\)", " ", clean, flags=re.IGNORECASE)
        clean = re.sub(r"^\*\*[A-Za-z0-9 _-]+:\*\*", " ", clean)
        clean = re.sub(r"^[A-Za-z][A-Za-z0-9 _-]{0,16}:\s+", " ", clean)
        clean = clean.replace('"', "")
        clean = re.sub(r"\s+", " ", clean).strip()
        if not clean:
            continue

        if is_rehook:
            pause_before, seg_rate, seg_pitch = 0.28, "+4%", "-3Hz"
        elif is_sad_story:
            pause_before, seg_rate, seg_pitch = 0.18, "+2%", "-3Hz"
        elif is_deadpan_joke:
            pause_before, seg_rate, seg_pitch = 0.14, "+6%", "-2Hz"
        elif is_excited:
            pause_before, seg_rate, seg_pitch = 0.06, "+14%", "+2Hz"
        else:
            pause_before, seg_rate, seg_pitch = 0.08, base_rate, "+0Hz"

        if (
            segments
            and segments[-1][0] == use_voice
            and not has_prosody_tag
            and segments[-1][3] == seg_rate
            and segments[-1][4] == seg_pitch
        ):
            prev_v, prev_txt, prev_pause, prev_rate, prev_pitch = segments[-1]
            segments[-1] = (prev_v, f"{prev_txt} {clean}", prev_pause, prev_rate, prev_pitch)
        else:
            segments.append((use_voice, clean, pause_before, seg_rate, seg_pitch))

    return segments


async def _edge_tts_to_file(text: str, voice: str, out_mp3: Path, rate: str = "+12%", pitch: str = "+0Hz") -> None:
    import edge_tts  # type: ignore

    comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
    await comm.save(str(out_mp3))


def _synth_edge_tts_segments(
    segments: List[Tuple[str, str, float, str, str]],
    work_dir: Path,
    dst_raw_wav: Path,
    rate: str = "+12%",
) -> Path:
    """Synthesize all dialogue/narration chunks via US English neural edge-tts with automatic retry."""
    try:
        import edge_tts  # type: ignore  # noqa: F401
    except ImportError as exc:
        raise RuntimeError(
            "edge-tts is required for --draft-tts (install with: pip install --upgrade edge-tts). "
            "Local Windows SAPI fallback is disabled."
        ) from exc

    if not segments:
        raise RuntimeError("No spoken text found in script.md for --draft-tts")

    silence_af = "silenceremove=start_periods=1:start_duration=0.02:start_threshold=-40dB:stop_periods=-1:stop_duration=0.12:stop_threshold=-40dB"
    seg_wavs: List[Tuple[Path, float]] = []
    for idx, (voice_id, chunk_txt, pause_before_s, seg_rate, seg_pitch) in enumerate(segments):
        seg_mp3 = work_dir / f"_tts_seg_{idx:02d}.mp3"
        seg_wav = work_dir / f"_tts_seg_{idx:02d}.wav"
        last_exc: Optional[Exception] = None
        for attempt in range(3):
            try:
                asyncio.run(_edge_tts_to_file(chunk_txt, voice_id, seg_mp3, rate=seg_rate or rate, pitch=seg_pitch))
                last_exc = None
                break
            except Exception as exc:
                last_exc = exc
                if attempt < 2:
                    time.sleep(1.5 * (attempt + 1))
        if last_exc is not None:
            raise RuntimeError(
                f"edge-tts synthesis failed on segment {idx} ({voice_id}): {last_exc}. "
                "Upgrade edge-tts (`pip install --upgrade edge-tts`) and check network access. "
                "Local SAPI fallback is intentionally disabled."
            ) from last_exc

        if not seg_mp3.exists() or seg_mp3.stat().st_size < 800:
            raise RuntimeError(f"edge-tts produced empty audio for segment {idx} ({voice_id})")

        res = subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-i", str(seg_mp3),
                "-af", silence_af,
                "-ar", "48000", "-ac", "1", "-c:a", "pcm_s24le",
                str(seg_wav),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        seg_mp3.unlink(missing_ok=True)
        if res.returncode != 0:
            raise RuntimeError(f"ffmpeg decode failed for edge-tts segment {idx}: {res.stderr}")
        seg_wavs.append((seg_wav, pause_before_s))

    if len(seg_wavs) == 1:
        seg_wavs[0][0].replace(dst_raw_wav)
        return dst_raw_wav

    inputs: List[str] = []
    fg_parts: List[str] = []
    labels: List[str] = []
    for i, (sw, _pb) in enumerate(seg_wavs):
        inputs.extend(["-i", str(sw)])
        if i < len(seg_wavs) - 1:
            next_pause = seg_wavs[i + 1][1]
            fg_parts.append(f"[{i}:a]apad=pad_dur={next_pause:.2f}[s{i}]")
            labels.append(f"[s{i}]")
        else:
            labels.append(f"[{i}:a]")
    fg_parts.append(f"{''.join(labels)}concat=n={len(seg_wavs)}:v=0:a=1[aout]")

    res = subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            *inputs,
            "-filter_complex", ";".join(fg_parts),
            "-map", "[aout]",
            "-ar", "48000", "-ac", "1", "-c:a", "pcm_s24le",
            str(dst_raw_wav),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    for sw, _pb in seg_wavs:
        sw.unlink(missing_ok=True)
    if res.returncode != 0:
        raise RuntimeError(f"ffmpeg concat failed for edge-tts segments: {res.stderr}")
    return dst_raw_wav


def _conform_vo_48k(src_audio: Path, dst_wav: Path, tighten_silences: bool = True) -> None:
    dst_wav.parent.mkdir(parents=True, exist_ok=True)
    filters = []
    if tighten_silences:
        filters.append(
            "silenceremove=start_periods=1:start_duration=0.02:start_threshold=-40dB:stop_periods=-1:stop_duration=0.12:stop_threshold=-40dB"
        )
    filters.append(
        "highpass=f=80,acompressor=threshold=-18dB:ratio=3:attack=10:release=120,"
        "alimiter=limit=0.88:level=disabled,apad=pad_dur=0.40"
    )
    res = subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(src_audio),
            "-af", ",".join(filters),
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
    n_frames = max(1, int(math.ceil(dur_s * fps)))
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
    voice_a: str = DEFAULT_VOICE_A,
    voice_b: str = DEFAULT_VOICE_B,
    rate: str = "+12%",
) -> Dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    raw_tmp: Optional[Path] = None
    tts_mode = "external_audio"
    voices_used: List[str] = []

    if draft_tts:
        if not script_path or not script_path.exists():
            raise FileNotFoundError(f"Script file required for --draft-tts: {script_path}")
        segments = _parse_script_segments(script_path, voice_a=voice_a, voice_b=voice_b, base_rate=rate)
        voices_used = sorted({seg[0] for seg in segments})
        raw_tmp = out_dir / "_voice_edge_raw.wav"
        _synth_edge_tts_segments(segments, out_dir, raw_tmp, rate=rate)
        raw_src = raw_tmp
        tts_mode = "edge_tts"
    else:
        if not audio_path or not audio_path.exists():
            raise FileNotFoundError(f"Audio file not found: {audio_path}")
        raw_src = audio_path

    voice_wav = out_dir / "voice_48k.wav"
    _conform_vo_48k(raw_src, voice_wav, tighten_silences=not draft_tts)
    if raw_tmp is not None:
        raw_tmp.unlink(missing_ok=True)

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
        "tts_engine": tts_mode,
        "voices": voices_used,
        "voice_wav": str(voice_wav),
        "words_tsv": str(words_tsv),
        "speech_envelope": str(env_path),
        "word_count": len(scored),
        "duration_s": env["duration_s"],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Voice-First Audio Pipeline (English edge-tts + words.tsv + 30fps envelope)")
    parser.add_argument("--out-dir", required=True, help="Story project directory")
    parser.add_argument("--audio", help="Real VO audio path (.wav/.mp3)")
    parser.add_argument("--script", help="Script markdown file for --draft-tts")
    parser.add_argument("--draft-tts", action="store_true", help="Synthesize English neural draft VO via edge-tts")
    parser.add_argument("--voice-a", default=DEFAULT_VOICE_A, help=f"Primary narrator voice (default {DEFAULT_VOICE_A})")
    parser.add_argument("--voice-b", default=DEFAULT_VOICE_B, help=f"Dialogue partner voice (default {DEFAULT_VOICE_B})")
    parser.add_argument("--rate", default="+12%", help="Edge-TTS base speaking rate (default +12%%)")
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
        voice_a=args.voice_a,
        voice_b=args.voice_b,
        rate=args.rate,
    )
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
