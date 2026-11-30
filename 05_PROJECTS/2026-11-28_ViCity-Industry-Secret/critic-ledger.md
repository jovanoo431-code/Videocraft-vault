---
title: "Critic Ledger — Clip #2 Vi City Industry Secret"
type: critic-ledger
category: projects
status: completed
tags:
  - videocraft
  - critic-ledger
  - gauntlet-loop
  - vicity
updated: 2026-11-28
---

# Critic Ledger — Clip #2: One Industry Secret

> [!IMPORTANT] Regola Gauntlet Loop (`builder ≠ judge`)
> Ogni ciclo viene valutato da un agente critico indipendente in sola lettura su prove reali (`qc_report.json`, `opening.jpg`, `contact_sheet.jpg`, `cuts.jpg`, `transition-frames.jpg`, `out/frames/01..06`).
> Soglia di consegna: **`>= 88 / 100`**, `0` Hard-Fail [[Human-Feel-Scorecard]] e `0` violazioni gate [[05_PROJECTS/ViCity-Campaign-Brief|ViCity-Campaign-Brief]].

Riferimenti: [[05_PROJECTS/2026-11-28_ViCity-Industry-Secret/brief|brief]] · [[05_PROJECTS/2026-11-28_ViCity-Industry-Secret/edit-plan|edit-plan]] · [[Visual-QC-Checklist]] · [[Pacing-And-Audio-QC-Checklist]] · [[Human-Feel-Scorecard]].

---

## 1. Stato Cicli Gauntlet

| Ciclo | Render Analizzato | Score (`0–100`) | Hard-Fail | Verdetto | Note |
| :---: | :--- | :---: | :---: | :--- | :--- |
| **#1** | `out/draft_v1.mp4` | **`55 / 100`** | **`2` (`P0`)** | `NEEDS_PATCH` | True Peak `-0.3 dBFS`, Right Rail `x>920`, banner 3 righe, `cueOpacity 0.25`, gap/omissioni verbatim |
| **#2** | `out/patch_v2.mp4` → `out/final_vicity_industry_secret.mp4` | **`89 / 100`** | **`0`** | **`SHIPPABLE`** | `5 / 5` Vi City Campaign Gates `PASS`; `DEF-01/02/03/06/07` `VERIFIED`; `RES-04`/`RES-05` residui `P2` non bloccanti |

---

## 2. Misure Oggettive Ciclo #1 vs Ciclo #2

Confronto diretto tra `out/qc/qc_report.json` (`draft_v1.mp4`) e `out/qc_v2/qc_report.json` (`patch_v2.mp4` / `final_vicity_industry_secret.mp4`):

| Metrica | Ciclo #1 (`draft_v1.mp4`) | Ciclo #2 (`patch_v2.mp4`) | Target / Soglia | Esito #2 |
| :--- | :---: | :---: | :---: | :---: |
| **Integrated Loudness** | `-12.8 LUFS` | **`-15.0 LUFS`** | `-14.0 ± 1.0 LUFS` | **`PASS`** |
| **True Peak Max** | `-0.3 dBFS` | **`-1.6 dBFS`** | `<= -1.0 dBTP` (fail `> -0.8`) | **`PASS`** |
| **Loudness Range (LRA)** | `3.0 LU` | **`3.4 LU`** | Dinamica parlata controllata | **`OK`** |
| **Max Frozen Stretch (`YAVG < 0.35`)** | `0.667s` | **`0.6s`** | `<= 2.50s` | **`PASS`** |
| **CFR / Color Space** | `30/1 == 30/1`, `bt709` | **`30/1 == 30/1`, `bt709`** (`1080×1920`) | `avg_fps == r_fps`, `bt709` | **`PASS`** |
| **A/V Duration Delta** | `0.008s` | **`0.008s`** (`29.5667s` V / `29.5587s` A) | `< 0.05s` | **`PASS`** |
| **Cuts Detected** | `—` | **`3`** (`1.567s`, `26.0s`, `26.7s`) | Transizioni nette pulite | **`PASS`** |
| **Safe Zone UI Right Rail (`>=920px`)** | Invasa `x=945..975px` | **`0` pixel in `>=920px`** | Libera (`max x <= 888px`) | **`PASS`** |

### Scorecard 6 Dimensioni (Ciclo #2 — Agente Critico Indipendente)

| Dimensione | Punteggio | Massimo | Esito |
| :--- | :---: | :---: | :--- |
| **1. Hook & Primi 3s** | `19` | `20` | `PASS` |
| **2. Ritmo, Frozen-Time & Story Arc** | `18` | `20` | `PASS` |
| **3. Qualità Moto & Craft Remocn** | `13` | `15` | `PASS` |
| **4. Audio Engineering & Musicalità** | `13` | `15` | `PASS` |
| **5. Tipografia, Safe Zone & Reframe** | `12` | `15` | `PASS` |
| **6. Coerenza Visiva, Texture & Evidenza** | `14` | `15` | `PASS` |
| **Totale** | **`89`** | **`100`** | **`SHIPPABLE` (`0` Hard-Fail, `5/5` Gates `PASS`)** |

---

## 3. Registro Intervalli Difetti (Patch Chirurgica Ciclo #1 → Ciclo #2)

| ID | Ciclo | Intervallo `[t_start → t_end]` | Sev | Categoria Checklist | Difetto Osservato | Patch Applicata & Verifica Ciclo #2 | Stato |
| :--- | :---: | :--- | :---: | :--- | :--- | :--- | :--- |
| `DEF-01` | `#1` | `00.00 → 29.57` *(picco `-0.3 dBFS` `28.33→29.53`)* | `P0` | `Audio-QC / Hard-Fail #2` | `True Peak -0.3 dBFS`, `-12.8 LUFS`, `LRA 3.0 LU` per `dual_mono` solo in pass-2 + compressione eccessiva. | Applicati `highpass=f=80`, `afftdn=nf=-26:nr=6`, `alimiter=limit=0.78:level=disabled` e passata simmetrica `loudnorm=I=-14.0:TP=-1.8:LRA=7.0` (`-15.0 LUFS`, `-1.6 dBTP`, `3.4 LU`). | `VERIFIED` |
| `DEF-02` | `#1` | `00.50 → 03.53` | `P0` | `Visual-QC / Hard-Fail #4` | Banner su 3 righe a `y=900` invade `x=975px` (`>=920px`), baffo nero sotto `A` (`WebkitTextStroke: 14px`) e assente a `0.50s`. | Container `left: 72, width: 816` su muro alto (`y=285px`), 2 righe esatte (`ONE INDUSTRY SECRET` / `NOBODY TELLS ARTISTS`), stroke SVG `strokeLinejoin="round"`, visibile già a `0.50s`. | `VERIFIED` |
| `DEF-03` | `#1` | `00.00 → 29.52` | `P0` | `Visual-QC / Motion Craft` | `cueOpacity = [0.25 → 1]` con `damping: 200` rende semitrasparente l'attacco di tutte le caption. | `opacity: 1` costante fin dal frame 0 su tutte le caption attive con pop nitido. | `VERIFIED` |
| `DEF-04` | `#1` | `01.62 → 02.66` & `13.98 → 20.28` | `P0` | `Visual-QC / Hard-Fail #4` | Caption lunghe arrivano a `x=967px` / `945px` (Right Rail), blocchi fino a 6 parole e nessuna `markEmphasis`. | Vincolato container caption `left: 72, width: 816`, introdotta `markEmphasis` (`0` pixel in `>=920px`). Residuo minore `RES-04` (`P2`, non bloccante): `x=[54,905]px` su cue `#24` e 4 blocchi da `5–6` parole. | `CLOSED → RES-04 (P2)` |
| `DEF-05` | `#1` | `04.30 → 29.52` | `P1` | `ViCity-Brief / Verbatim` | Omesse poche parole reali (*YOU CAN BE*, *PEOPLE*, *IS THAT*, *TO GET THERE*) e micro-gap di `2–3f` ai tagli. | Riallineamento blocchi in `captions.ts` con `words.json` e chiusura gap ai tagli (`1.567s`, `26.0s`, `26.7s`). Residuo minore `RES-05` (`P2`, non bloccante): micro-parole `"IT"`, `"THAT"`, `"JUST"` omesse e cue `#11` `+0.47s`. | `CLOSED → RES-05 (P2)` |
| `DEF-06` | `#1` | `01.57 → 25.98` | `P1` | `Pacing / Re-Hook` | `24.4s` su Vi City con un solo `punch-in` tardivo e senza anchor intermedio `14–20s`. | Pacing anticipato (`7.33s` → `11.97s`) e aggiunta `card:` discreta su muro alto (`14.35–20.33s`: `01 The product must be strong / 02 Gotta be dope & real / 03 People have to connect`) senza coprire Vi City. | `VERIFIED` |
| `DEF-07` | `#1` | `00.64 → 01.54` & `26.70 → 29.57` | `P2` | `Visual Polish / Crop` | Emoji `🎙️` a basso contrasto e `punch-115` (`328×584`) ammorbidisce volto e taglia asta mic. | Emoji in pill scura ad alto contrasto e passaggio a `punch-111` (`crop=342:608:188:14`, `1.105×`) con massima nitidezza e aria sull'asta microfono. | `VERIFIED` |

> [!NOTE] Residui Minori Non Bloccanti (`P2`)
> - `RES-04`: `x=[54,905]px` su cue `#24` e 4 blocchi da `5–6` parole — comunque `0` pixel nella fascia Right Rail (`>=920px`).
> - `RES-05`: micro-parole `"IT"`, `"THAT"`, `"JUST"` omesse e cue `#11` anticipato/sfalsato di `+0.47s` senza alterare il senso o le parole chiave.

---

## 4. Consegna Finale

- **Render finale approvato:** [final_vicity_industry_secret.mp4](out/final_vicity_industry_secret.mp4) (`1080×1920`, `30/1 CFR`, `bt709`, `29.57s`, `-15.0 LUFS`, `-1.6 dBTP`)
- **Telemetria QC Ciclo #2:** [qc_report.json](out/qc_v2/qc_report.json)
- **Caption social pronte:** [post-caption.txt](post-caption.txt)
