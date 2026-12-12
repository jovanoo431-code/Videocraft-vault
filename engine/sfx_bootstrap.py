#!/usr/bin/env python3
"""
SFX & Music Bootstrap + Clean Synthetic WAV Fallback Generator (VideoCraft-Vault v5.0).
Scans 03_CURATED_ASSETS/sfx/ & music/, builds 03_CURATED_ASSETS/sfx_story_manifest.json
for the 14 canonical story SFX keys, and generates clean 48kHz stereo fallback WAVs
in tmp/_synth_sfx/ for any missing SFX so prototyping/rendering never breaks.
"""
import argparse
import json
import math
import sys
import wave
from pathlib import Path
from typing import Any, Dict, Optional

import numpy as np

ENGINE_DIR = Path(__file__).resolve().parent
REPO_ROOT = ENGINE_DIR.parent

SFX_KEYS = (
    "whoosh",
    "pop",
    "thud",
    "boom",
    "coin_cascade",
    "zap",
    "tick",
    "riser",
    "alarm",
    "freeze",
    "click",
    "lever",
    "cash_register",
    "glimmer",
    "punch",
    "bell_ding",
    "crowd_gasp",
    "fire_crackle",
)

_SUBSTR_ALIASES = {
    "whoosh": ("whoosh", "swish", "swoosh"),
    "pop": ("pop", "bubble"),
    "thud": ("thud", "hit_deep", "slam"),
    "boom": ("boom", "impact", "sub_hit", "explosion"),
    "coin_cascade": ("coin_cascade", "coin", "coins"),
    "zap": ("zap", "electric", "spark"),
    "tick": ("tick", "clock", "timer"),
    "riser": ("riser", "swell", "sweep"),
    "alarm": ("alarm", "siren", "alert", "beep"),
    "freeze": ("freeze", "ice", "frost"),
    "click": ("click", "ui_click", "button", "tap"),
    "lever": ("lever", "switch", "clunk", "latch"),
    "cash_register": ("cash_register", "cash", "kaching", "register"),
    "glimmer": ("glimmer", "sparkle", "chime"),
    "punch": ("punch", "slap", "smack"),
    "bell_ding": ("bell_ding", "bell", "ding"),
    "crowd_gasp": ("crowd_gasp", "gasp", "crowd"),
    "fire_crackle": ("fire_crackle", "fire", "crackle"),
}


def _write_stereo_wav(path: Path, mono: np.ndarray, sr: int = 48000) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    peak = float(np.max(np.abs(mono))) if len(mono) else 1.0
    if peak > 0.92:
        mono = mono * (0.88 / peak)
    pcm = np.clip(mono * 32767.0, -32767.0, 32767.0).astype(np.int16)
    stereo = np.column_stack([pcm, pcm]).reshape(-1)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(stereo.tobytes())


def _synth_sfx_wave(key: str, sr: int = 48000) -> np.ndarray:
    rng = np.random.default_rng(abs(hash(key)) % (2**31))

    if key == "pop":
        t = np.linspace(0, 0.14, int(sr * 0.14), False)
        freq = 320.0 + 780.0 * np.exp(-32.0 * t)
        return np.sin(2.0 * np.pi * np.cumsum(freq) / sr) * np.exp(-26.0 * t) * 0.8

    if key == "thud":
        t = np.linspace(0, 0.35, int(sr * 0.35), False)
        freq = 55.0 + 130.0 * np.exp(-24.0 * t)
        return np.tanh(1.6 * np.sin(2.0 * np.pi * np.cumsum(freq) / sr) * np.exp(-10.0 * t)) * 0.85

    if key == "boom":
        t = np.linspace(0, 0.95, int(sr * 0.95), False)
        freq = 38.0 + 140.0 * np.exp(-16.0 * t)
        sub = np.sin(2.0 * np.pi * np.cumsum(freq) / sr) * np.exp(-3.8 * t)
        noise = rng.normal(0.0, 0.25, len(t)) * np.exp(-12.0 * t)
        return np.tanh(1.4 * (sub + noise)) * 0.85

    if key == "whoosh":
        t = np.linspace(0, 0.42, int(sr * 0.42), False)
        env = np.sin(np.pi * t / 0.42) ** 1.6
        raw = rng.normal(0.0, 1.0, len(t))
        # Smooth low-pass moving average for airy whoosh
        k = 28
        airy = np.convolve(raw, np.ones(k) / k, mode="same")
        return airy * env * 1.4

    if key == "coin_cascade":
        t = np.linspace(0, 0.85, int(sr * 0.85), False)
        sig = np.zeros_like(t)
        for i in range(9):
            t0 = i * 0.065
            mask = t >= t0
            dt = t[mask] - t0
            f0 = 2600.0 + (i % 4) * 420.0
            sig[mask] += (np.sin(2 * np.pi * f0 * dt) + 0.5 * np.sin(2 * np.pi * f0 * 1.5 * dt)) * np.exp(-18.0 * dt)
        return sig * 0.28

    if key == "zap":
        t = np.linspace(0, 0.28, int(sr * 0.28), False)
        mod = np.sin(2 * np.pi * 65.0 * t) * 400.0
        carrier = np.sin(2 * np.pi * np.cumsum(900.0 - 1800.0 * t + mod) / sr)
        return carrier * np.exp(-10.0 * t) * 0.65

    if key == "tick":
        t = np.linspace(0, 0.06, int(sr * 0.06), False)
        return np.sin(2 * np.pi * 1650.0 * t) * np.exp(-75.0 * t) * 0.8

    if key == "riser":
        t = np.linspace(0, 0.90, int(sr * 0.90), False)
        freq = 120.0 * (2.0 ** (3.2 * t))
        env = (t / 0.90) ** 1.8 * np.exp(-6.0 * np.maximum(0.0, t - 0.82))
        return np.sin(2 * np.pi * np.cumsum(freq) / sr) * env * 0.7

    if key == "alarm":
        t = np.linspace(0, 0.70, int(sr * 0.70), False)
        gate = ((t * 6.0).astype(int) % 2 == 0).astype(np.float32)
        return (np.sin(2 * np.pi * 880.0 * t) + 0.5 * np.sin(2 * np.pi * 1175.0 * t)) * gate * np.exp(-1.5 * t) * 0.45

    if key == "freeze":
        t = np.linspace(0, 0.65, int(sr * 0.65), False)
        bell = sum(np.sin(2 * np.pi * f * t) for f in (2100.0, 2800.0, 3550.0)) * 0.22
        wind = np.convolve(rng.normal(0.0, 0.35, len(t)), np.ones(12) / 12, mode="same")
        return (bell + wind) * np.exp(-3.8 * t)

    if key == "click":
        t = np.linspace(0, 0.045, int(sr * 0.045), False)
        return np.sin(2 * np.pi * 2400.0 * t) * np.exp(-110.0 * t) * 0.8

    if key == "lever":
        t = np.linspace(0, 0.22, int(sr * 0.22), False)
        clunk1 = np.sin(2 * np.pi * 140.0 * t) * np.exp(-30.0 * t)
        shift = np.roll(clunk1, int(0.08 * sr)) * 0.85
        return (clunk1 + shift) * 0.7

    if key == "cash_register":
        t = np.linspace(0, 0.65, int(sr * 0.65), False)
        d1 = np.sin(2 * np.pi * 2200.0 * t) * np.exp(-12.0 * t)
        m2 = t >= 0.09
        d2 = np.zeros_like(t)
        d2[m2] = (np.sin(2 * np.pi * 3100.0 * (t[m2] - 0.09)) + 0.4 * np.sin(2 * np.pi * 4650.0 * (t[m2] - 0.09))) * np.exp(-8.0 * (t[m2] - 0.09))
        return (d1 * 0.45 + d2 * 0.55)

    if key == "punch":
        t = np.linspace(0, 0.24, int(sr * 0.24), False)
        freq = 95.0 + 380.0 * np.exp(-38.0 * t)
        snap = rng.normal(0.0, 0.45, len(t)) * np.exp(-28.0 * t)
        return np.tanh(1.5 * (np.sin(2.0 * np.pi * np.cumsum(freq) / sr) * np.exp(-16.0 * t) + snap)) * 0.85

    if key == "bell_ding":
        t = np.linspace(0, 0.75, int(sr * 0.75), False)
        return (np.sin(2 * np.pi * 1568.0 * t) + 0.45 * np.sin(2 * np.pi * 3136.0 * t)) * np.exp(-5.5 * t) * 0.48

    if key == "crowd_gasp":
        t = np.linspace(0, 0.55, int(sr * 0.55), False)
        env = np.sin(np.pi * np.minimum(1.0, t / 0.28)) ** 1.4 * np.exp(-3.2 * t)
        airy = np.convolve(rng.normal(0.0, 1.0, len(t)), np.ones(18) / 18, mode="same")
        tone = np.sin(2 * np.pi * (420.0 + 260.0 * t) * t) * 0.15
        return (airy * 0.9 + tone) * env

    if key == "fire_crackle":
        t = np.linspace(0, 1.20, int(sr * 1.20), False)
        base = np.convolve(rng.normal(0.0, 0.22, len(t)), np.ones(36) / 36, mode="same")
        pops = np.zeros_like(t)
        for p_idx in rng.integers(0, max(1, len(t) - 800), size=18):
            dt = np.arange(800) / float(sr)
            pops[p_idx : p_idx + 800] += np.sin(2 * np.pi * rng.uniform(1600, 3800) * dt) * np.exp(-55.0 * dt) * 0.35
        return (base + pops) * 0.55

    # glimmer
    t = np.linspace(0, 0.70, int(sr * 0.70), False)
    sig = np.zeros_like(t)
    for idx, f in enumerate((1318.5, 1567.98, 1975.53, 2637.02)):
        t0 = idx * 0.07
        m = t >= t0
        sig[m] += np.sin(2 * np.pi * f * (t[m] - t0)) * np.exp(-7.5 * (t[m] - t0))
    return sig * 0.32


def bootstrap_sfx_manifest(ensure_synth: bool = True) -> Dict[str, Any]:
    sfx_dir = REPO_ROOT / "03_CURATED_ASSETS" / "sfx"
    music_dir = REPO_ROOT / "03_CURATED_ASSETS" / "music"
    synth_dir = REPO_ROOT / "tmp" / "_synth_sfx"

    curated_files = (
        sorted(
            [p for p in sfx_dir.rglob("*") if p.is_file() and p.suffix.lower() in (".wav", ".mp3", ".m4a", ".ogg")],
            key=lambda p: p.as_posix().lower(),
        )
        if sfx_dir.exists()
        else []
    )
    music_files = (
        sorted(
            [p for p in music_dir.rglob("*") if p.is_file() and p.suffix.lower() in (".wav", ".mp3", ".m4a", ".ogg")],
            key=lambda p: p.as_posix().lower(),
        )
        if music_dir.exists()
        else []
    )

    sfx_map: Dict[str, Dict[str, str]] = {}
    for key in SFX_KEYS:
        found: Optional[Path] = None
        aliases = _SUBSTR_ALIASES.get(key, (key,))
        # Priority 1: exact stem match
        for f in curated_files:
            if f.stem.lower() == key.lower():
                found = f
                break
        # Priority 2: deterministic alias substring match (longest alias first)
        if found is None:
            for a in sorted(aliases, key=len, reverse=True):
                for f in curated_files:
                    if a in f.stem.lower():
                        found = f
                        break
                if found is not None:
                    break
        if found is not None:
            sfx_map[key] = {"path": str(found.resolve()), "source": "curated"}
        else:
            synth_wav = synth_dir / f"{key}.wav"
            if ensure_synth and not synth_wav.exists():
                _write_stereo_wav(synth_wav, _synth_sfx_wave(key))
            sfx_map[key] = {"path": str(synth_wav.resolve()), "source": "synth_fallback"}

    act_patterns = {
        "curious": "act1_curious",
        "chaos": "act2_chaos",
        "emotional": "act3_emotional",
    }
    music_acts_map: Dict[str, Optional[str]] = {}
    for mood, stem_prefix in act_patterns.items():
        matched = next(
            (m for m in music_files if m.stem.lower() == stem_prefix or m.stem.lower().startswith(stem_prefix)),
            None,
        )
        music_acts_map[mood] = str(matched.resolve()) if matched is not None else None

    manifest = {
        "sfx": sfx_map,
        "curated_sfx_files": [str(f.resolve()) for f in curated_files],
        "music": [str(m.resolve()) for m in music_files],
        "music_acts": music_acts_map,
    }
    manifest_path = REPO_ROOT / "03_CURATED_ASSETS" / "sfx_story_manifest.json"
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description="Bootstrap SFX & Music manifest (+ synth fallbacks)")
    parser.add_argument("--no-synth", action="store_true", help="Do not generate fallback WAVs")
    args = parser.parse_args()
    mf = bootstrap_sfx_manifest(ensure_synth=not args.no_synth)
    cur_cnt = sum(1 for v in mf["sfx"].values() if v["source"] == "curated")
    syn_cnt = len(mf["sfx"]) - cur_cnt
    print(json.dumps({"sfx_total": len(mf["sfx"]), "curated": cur_cnt, "synth_fallback": syn_cnt, "music_count": len(mf["music"])}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
