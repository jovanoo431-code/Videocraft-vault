---
title: "Template Reference Deconstruction (Dataview-Ready)"
type: reference-template
category: references
status: active
ref_id: "Ref-XXX"
archetype: "talking-head"
format: "1080x1920@30fps"
duration_s: 0.0
fps_exact: "30/1"
platform: "TikTok / Reels / Shorts"
asl_sec: 0.00
first_change_sec: 0.0
lufs_integrated: -14.0
true_peak_dbtp: -1.0
bpm: 0
bpm_estimated: 0
palette_accent: "#F59E0B"
hook_type: "open-loop"
energy: "medium"
tags: [videocraft, reference, template, deconstruction]
updated: 2026-11-27
---

# `Ref-XXX` — `<Titolo Descrittivo del Riferimento>`

> [!NOTE]
> Generabile automaticamente come bozza tramite `python scripts/deconstruct_reference.py <viral.mp4> --ref-id Ref-XXX --slug <Slug> --note-out 02_REFERENCE_DECONSTRUCTIONS/Ref-XXX-<Slug>.md` e poi rifinita con la skill `reference-deconstructor`. Si emulano **meccanismi di ritmo, reframe e suono**, mai asset o testi altrui ([[Anti-Slop-Rules]]).

## Scheda Tecnica Misurata

- **Creatore / Canale**: `<Nome>`
- **Durata / Risoluzione / FPS**: `<00.0 s>` · `1080×1920` · `<30 / 60> fps`
- **ASL (`Average Shot Length`)**: `<0.00 s>` · **Numero Tagli**: `<N>`
- **BPM / Struttura Musicale**: `<es. 120 BPM (button ending / continuous)>`
- **Loudness (`ebur128`)**: `<I: -14.0 LUFS | LRA: 3.5 LU | TP: -1.3 dBTP>`
- **Frozen-Time (`YAVG < 0.35`)**: `<0.0 s / 30 s>`

---

## 1. Hook (`0.0s–3.0s`), Mute-Test & Re-Hooks

- **Frame 0 (`0.0s`)**: `<Cosa compare al primo fotogramma e perché supera il Mute-Test>`
- **Primo Cambio Visivo (`< 1.0s`)**: `<Timestamp esatto al decimo di secondo e tipo di cambio>`
- **Curiosity Gap / Open Loop**: `<Tensione aperta nei primi 3s>`
- **Mappa Re-Hooks (`8–12s`)**: `<Timestamp dei reset attentivi durante lo sviluppo>`

---

## 2. Deconstruction Timestamp-per-Timestamp

| # | Time (`s`) | Dur (`s`) | Layout (`Layout-And-Reframe-Catalog`) | Visual, Scale & Safe Zone | Motion / Spring / Curve | Audio, J/L-Cut & SFX Esatto | Funzione Retention (`Story-Psychology`) |
|---|---|---|---|---|---|---|---|
| 01 | `0.0–0.9` | `0.9s` | `a-roll` | `<Framing, EYE_LINE, lead %, caption y>` | `<Spring/bezier esatti>` | `<Voice LUFS, bed dB, SFX file>` | `Hook & Mute-Test` |
| 02 | `0.9–2.2` | `1.3s` | `punch-115` | `<Zoom 1.15x eye-locked>` | `<Hard cut>` | `<4ms fade, nessuna pausa morta>` | `Visual Change < 1.0s` |

*(Compila una riga per ogni shot al decimo di secondo fino al frame finale.)*

---

## 3. Meccanismi Trasferibili (Per `video-director`)

1. **Meccanismo di Taglio / Eye-Trace**: `<Come i tagli preservano l'occhio dello spettatore>`
2. **Meccanismo Audio / Ritmo**: `<Uso di J/L-cut, pre-cut percettivo, pause preservate o ducking>`
3. **Meccanismo Visivo 5-Layer**: `<Gestione di layer, tipografia selettiva e 1 accent>`

---

## 4. Perché NON Sembra AI

- [ ] **Varianza Ritmica Non-Metronomica**: `<Durate variabili e pause umane preservate 1 su 3–4>`
- [ ] **Enfasi Acustica Selettiva (`<= 2` parole/frase)**: `<Zero word-by-word spam uniforme>`
- [ ] **Prove Reali & Safe Zone Rispettate**: `<Card/receipt leggibili a 1080×1920 senza bocca coperta>`
- [ ] **Coerenza Timbrica SFX & Musica**: `<Unica famiglia SFX filtrata, zero boom/hiss artificiali>`
- [ ] **Coesione Ottica & Colore**: `<Grade uniforme su BT.709, pelle naturale, niente glow halo o gradient text>`
