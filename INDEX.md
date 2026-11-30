---
title: "VideoCraft-Vault v2.0 — Map of Content"
type: moc
category: navigation
status: active
tags: [videocraft, moc, obsidian, antigravity, dataview]
updated: 2026-11-27
---

# VideoCraft-Vault v2.0 — Map of Content (MOC)

Indice centrale di navigazione del Knowledge Graph. Ogni produzione segue la sequenza: **Costituzione → Grammatica → Reference Deconstruction → Golden Example → Piano Lintato + Gate Umano → Build → Critic Gauntlet (`>= 88/100`)**.

---

## 00 — Costituzione (Leggi Non Negoziabili)

- [[Anti-Slop-Rules]] — Blacklist dura: Craft Rules di Remocn (zero glow halo, gradient text, decorative ALL-CAPS, max 1 accent), zero linear easing, zero B-roll statici/panning cinematografico continuo, determinismo `@remotion/random` & rate TB-2.
- [[Retention-Physics]] — Hook `0–3s`, Mute-Test, primo visual change `<1.0s`, Curiosity Gap, Open Loops, Re-Hooks ogni `8–12s`, `HIT -> hold -> build -> HIT`, limiti `frozen-time`, curva di densità musicale.
- [[Editorial-Story-Psychology]] — Walter Murch *Rule of Six* per short-form, J-Cut (`2–6f`) / L-Cut (`0.2–0.5s`), Pattern Interrupt con funzione narrativa, varianza ASL e Tension-Release.
- [[Audio-And-Rhythm-Standards]] — `-14/-16/-19 LUFS`, True Peak `<= -1.0 dBTP` (`-2.0 dBTP` AAC), ducking `-6/-8 dB` (`0.3s/0.5s`), pre-cut percettivo `-1/-2f` sul beat, `cut_music` su battuta/button, DeepFilterNet3 + Silero VAD, handles `0.5s`, micro-fade `4–15ms`.

## 01 — Motion Grammar & Color Science

- [[Easing-And-Springs]] — Preset matematici `spring(mass, stiffness, damping)`, curve `cubic-bezier`, stagger `3–6f`, `sin-wave` micro-motion deterministica, rig separati ambient vs story.
- [[Five-Layer-Compositing]] — Stack canonico a 5 livelli (L1 Bg Mesh / WebGL `--gl=angle` → L2 Media/Ken Burns → L3 Grafica/Remocn → L4 Color Grade → L5 Film Grain + Vignette + Halation).
- [[Typography-And-SafeZones]] — Safe zones pixel-exact `1080×1920` (TikTok, Reels, Shorts), `caption_y` (`1400`/`880`/`1440`), mouth clearance, gerarchia 4 ruoli e algoritmo acustico `markEmphasis` (`stretchFactor 1.8`, `loudFactor 1.6`, `fontBoost 1.15`).
- [[Layout-And-Reframe-Catalog]] — Specifiche di tutti e 7 i layout: `a-roll`, `punch-115`, `movie-locked-crop`, `active-speaker-split`, `split-receipt`, `b-roll-card`, `kinetic-callout`.
- [[Color-And-Texture-Science]] — Conform CFR SDR BT.709, catena colore intoccabile (mai exposure/WB nella LUT), `lab_histogram` (`0.50–0.65`), `chroma="preserve"`, bright-and-clean rule, skin-tone check, noise amplification `<= 1.5`.

## 02 — Reference Deconstructions (Dataset di Gusto Umano)

- [[_TEMPLATE_Reference]] — Scheda Dataview-ready con tabella timestamp al decimo di secondo e checklist *"Perché NON sembra AI"*.
- [[Ref-001-Podcast-Contrarian-Receipt]] — Clip podcast `38.0s` (`ASL 2.71s`, `92 BPM`, hook contrarian, `active-speaker-split` + `split-receipt`, J-cut `4f`).
- [[Ref-002-Faceless-Commentary-Essay]] — Commentary essay `55.0s` (`ASL 3.05s`, `108 BPM`, open loop + re-hooks `10s`, `page:` scroll, `card:` cumulativa, sound design 4 strati).
- [[Ref-003-HyperPaced-Stylized-BeatEdit]] — Beat-edit `24.0s` (`ASL 0.96s`, `132 BPM`, drop `12` shot/8 bar, pre-cut `-2f`, `movie-locked-crop`, `0.25s` pre-sting gap + button).
- [[Ref-004-Cinematic-Product-Launch]] — Promo launch `30.0s` (`ASL 2.14s`, `120 BPM` back-timed, 5-layer Remocn `--gl=angle`, 1 accent, staggered UI reveal).
- [[Ref-005-ViCity-Podcast-Style]] — Clip ufficiale **Vi City Podcast** (`36.04s`, `1080x1920 @ 25fps`, `94%` visibilità parlante, hook domanda `1.28s` + reaction shot `0.88s` a `14.68s`, voce pulita protagonist).

## 03 — Curated Assets (Qualità > Quantità)

- [[03_CURATED_ASSETS/README|Curated Assets Guide]] — Protocollo curatela (30–40 SFX filtrati, musica con `drop_sec`/`button_hit_s`, LUT 33-pt pure look, font pairing).
- `03_CURATED_ASSETS/assets_index.json` — Registro strutturato (`sfx`, `music`, `overlays`, `luts`, `fonts`).

## 04 — Critic Rubrics (`builder ≠ judge`)

- [[Visual-QC-Checklist]] — Check su safe zone, 3-frame per beat (`entry`/`settled`/`end-of-hold`), Remocn craft bar, transition frames, skin-tone & noise.
- [[Pacing-And-Audio-QC-Checklist]] — Check su ASL, curva densità, `frozen-time`, `cuts.jpg`, `ebur128`, pre-cut percettivo, `--sparse` / patch seams.
- [[Human-Feel-Scorecard]] — Punteggio pesato `0–100` con Hard Veto P0 e **soglia minima `88/100`** (`< 88` → Critic Gauntlet + patch chirurgico su intervallo).

## 05 — Progetti & Template

- [[05_PROJECTS/ViCity-Campaign-Brief|Vi City Podcast — Whop Clipping Campaign Brief]] (profilo riutilizzabile, vincoli 9:16 + `post-caption.txt`)
- [[05_PROJECTS/_TEMPLATE_Project/brief|Template Brief (brief.md)]]
- `05_PROJECTS/_TEMPLATE_Project/style-tokens.json`
- [[05_PROJECTS/_TEMPLATE_Project/edit-plan|Template Edit Plan (edit-plan.md)]]
- [[05_PROJECTS/_TEMPLATE_Project/critic-ledger|Template Critic Ledger (critic-ledger.md)]]
- [[05_PROJECTS/_TEMPLATE_Project/post-mortem|Template Post-Mortem (post-mortem.md)]]

## 06 — Golden Examples (Few-Shot Pronti all'Uso)

- [[06_GOLDEN_EXAMPLES/README|Golden Examples Guide]]
- [[06_GOLDEN_EXAMPLES/Golden-01-Viral-Podcast-Clip/edit-plan|Golden-01 — Viral Podcast Clip (edit-plan.md)]] (+ `style-tokens.json`)
- [[06_GOLDEN_EXAMPLES/Golden-02-HighRetention-Commentary/edit-plan|Golden-02 — High-Retention Commentary (edit-plan.md)]] (+ `style-tokens.json`)
- [[06_GOLDEN_EXAMPLES/Golden-03-BeatSynced-Stylized-Edit/edit-plan|Golden-03 — Beat-Synced Stylized Edit (edit-plan.md)]] (+ `style-tokens.json`)
- [[06_GOLDEN_EXAMPLES/Golden-04-Studio-Promo-Motion/edit-plan|Golden-04 — Studio Promo Motion (edit-plan.md)]] (+ `style-tokens.json`)

---

## Tooling, MCP & Script Deterministici

- [[MCP_SETUP]] — Config JSON per `remocn`, `kinocut`, `ffmpeg-skill`, `unofficial-davinci-mcp`, `mcp-aftereffects`, `premiere-mcp-imt`, `obsidian`.
- **Skills Antigravity (`.agents/skills/`)**: `video-director`, `reference-deconstructor`, `talking-head-cutter`, `remotion-motion-craft`, `critic-gauntlet`, `nle-pro-bridge`.
- **Engine Locale (`scripts/`)**: `check_env.mjs`, `conform_media.py`, `deconstruct_reference.py`, `lint_edit.mjs`, `build_qc_report.py`.

---

## Query Dataview Pronte (Obsidian Plugin: Dataview)

### Libreria Reference Ordinata per Ritmo (`asl_sec`)
```dataview
TABLE format, platform, asl_sec AS "ASL (s)", bpm AS "BPM", hook_type AS "Hook", energy AS "Energia"
FROM "02_REFERENCE_DECONSTRUCTIONS"
WHERE type = "reference-deconstruction"
SORT asl_sec ASC
```

### Progetti Attivi in Corso
```dataview
TABLE status AS "Stato", platform AS "Piattaforma", target_style AS "Stile", updated AS "Aggiornato"
FROM "05_PROJECTS"
WHERE type = "project-brief" AND status != "archived"
SORT updated DESC
```
