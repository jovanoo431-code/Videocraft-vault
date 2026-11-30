---
title: "Critic Ledger — Clip #4 Vi City Phone Passwords"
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

# Critic Ledger — Clip #4: Would You Share Phone Passwords?

> [!IMPORTANT] Regola Gauntlet Loop (`builder ≠ judge`)
> Ogni ciclo viene valutato da un agente critico indipendente in sola lettura su `out/qc/qc_report.json`, `opening.jpg`, `contact_sheet.jpg`, `cuts.jpg`, `transition-frames.jpg` e frame campione.
> Soglia consegna: **`>= 88 / 100`**, `0` Hard-Fail [[Human-Feel-Scorecard]] (inclusi centraggio rigoroso caption singola parola a `x = 540px` e zero shot talking-head statici `>= 10s`) e `5 / 5` gate [[05_PROJECTS/ViCity-Campaign-Brief|ViCity-Campaign-Brief]].

Riferimenti: [[05_PROJECTS/2026-11-28_ViCity-Phone-Passwords/brief|brief]] · [[05_PROJECTS/2026-11-28_ViCity-Phone-Passwords/edit-plan|edit-plan]] · [[Visual-QC-Checklist]] · [[Pacing-And-Audio-QC-Checklist]] · [[Human-Feel-Scorecard]].

---

## 1. Stato Cicli Gauntlet

| Ciclo | Render Analizzato | Score (`0–100`) | Hard-Fail | Verdetto | Note |
| :---: | :--- | :---: | :---: | :--- | :--- |
| **#1** | `out/draft_v1.mp4` | **`87 / 100`** | **`0`** (`5/5` Gates) | `NEEDS_PATCH` | `-1` sotto soglia per `G4-01..03` su `[41.80 → 49.77s]` e rifiniture `G4-04..05`; regole `x=540px` & `<10s` superate 100% |
| **#2** | `out/patch_v2.mp4` → `out/final_vicity_phone_passwords.mp4` | **`93 / 100`** | **`0`** (`5/5` Gates) | **`SHIPPABLE`** | `5 / 5` difetti `G4-01..05` **`VERIFIED`**, zero regressioni, pronto per pubblicazione |

---

## 2. Misure Oggettive Ciclo #1 vs Ciclo #2

Confronto tra `out/qc/qc_report.json` (`draft_v1.mp4`) e `out/qc_v2/qc_report.json` (`patch_v2.mp4` / `final_vicity_phone_passwords.mp4`):

| Metrica | Ciclo #1 (`draft_v1.mp4`) | Ciclo #2 (`patch_v2.mp4`) | Target / Soglia | Esito #2 |
| :--- | :---: | :---: | :---: | :---: |
| **Integrated Loudness** | `-14.6 LUFS` | **`-14.6 LUFS`** | `-14.0 ± 1.0 LUFS` | **`PASS`** |
| **True Peak Max** | `-1.6 dBFS` | **`-1.7 dBFS`** | `<= -1.0 dBTP` (fail `> -0.8`) | **`PASS`** |
| **Loudness Range (LRA)** | `6.3 LU` | **`6.3 LU`** | `4.0 – 8.0 LU` | **`PASS`** |
| **Max Static Talking-Head Shot** | `5.77s` | **`5.97s`** (`12` shot) | `<= 6–7s` senza card/reaction (`>= 10.0s` FAIL) | **`PASS`** |
| **Max Frozen Stretch (`YAVG < 0.35`)** | `1.2s` | **`1.2s`** | `<= 2.50s` | **`PASS`** |
| **CFR / Color Space** | `30/1`, `bt709` | **`30/1 == 30/1`, `bt709`** (`1080×1920`) | `avg_fps == r_fps`, `bt709` | **`PASS`** |
| **A/V Duration Delta** | `0.0053s` | **`0.0133s`** (`49.9667s` V / `49.9533s` A) | `< 0.05s` | **`PASS`** |
| **Caption X-Center (`x=540px`, 1 parola inclusa)** | `538.0..541.5px` | **`538.0..542.5px`** (`x_max <= 808px < 920px`) | `width: 100%`, `textAlign: center`, `< 920px` | **`PASS`** |

### Scorecard 6 Dimensioni (Ciclo #2 — Agente Critico Indipendente)

| Dimensione | Punteggio | Massimo | Esito |
| :--- | :---: | :---: | :--- |
| **1. Hook & Primi 3s (`opening.jpg`)** | `19` | `20` | `PASS` |
| **2. Ritmo, Frozen-Time & Story Arc** | `19` | `20` | `PASS` |
| **3. Qualità Moto & Craft Remocn** | `14` | `15` | `PASS` |
| **4. Audio Engineering & Musicalità** | `13` | `15` | `PASS` |
| **5. Tipografia, Safe Zone & Reframe** | `14` | `15` | `PASS` |
| **6. Coerenza Visiva, Texture & Evidenza** | `14` | `15` | `PASS` |
| **Totale** | **`93`** | **`100`** | **`SHIPPABLE` (`0` Hard-Fail, `5/5` Gates `PASS`)** |

---

## 3. Registro Difetti per Intervallo (Chiusura Ciclo #2)

| ID | Ciclo | Intervallo `[t_start → t_end]` | Sev | Categoria Checklist | Difetto Osservato | Patch Applicata & Verifica Ciclo #2 | Stato |
| :--- | :---: | :--- | :---: | :--- | :--- | :--- | :--- |
| `G4-01` | `#1` | `41.80 → 42.20` | `P1` | Sync Caption / Active Speaker | Al cut su Host (`41.80s`), Karisha parla già da `41.84s`, ma caption `#49 YOU CAN'T` entrava `12f` tardi. | `#49 YOU CAN'T` anticipato a `41.80s`; verificato su `qc_v2/cuts.jpg` (`+0.05`) e `frames_v2/seam_41p85_host.jpg`. | `VERIFIED` |
| `G4-02` | `#1` | `46.85 → 49.38` | `P1` | Sync & Verbatim Caption | `1.75s` vuoto prima di `48.60s` e parola alterata `"I GOTTA"` al posto di `"I got it"`. | Divisa in `#55` (`47.55→48.55s` `AH I CAN'T / I GOT IT`) e `#56` (`48.55→49.38s` `Y'KNOW?` `🤫🔑`), centrati `cx=539px`. | `VERIFIED` |
| `G4-03` | `#1` | `49.40 → 49.77` | `P1` | Audio Tail Truncation | Cut a `1626f` troncava coda vocale di `"Right!"`. | Esteso a `1632f` (`49.97s`) e `#57 RIGHT` a `49.97s`; decadimento naturale `"Right!"` completo senza tagli (`frames_v2/seam_49p90_tail.jpg`). | `VERIFIED` |
| `G4-04` | `#1` | `12.16 → 20.40` | `P2` | Craft Card & Contrast | Riga `02` inattiva a contrasto basso (`0.28`) e uscita solo `opacity`. | Riga `02` montata progressivamente da `16.56s` (`>10:1` contrasto) + uscita combinata `translateY(-12px)` / `scale(0.96)` con `EXPO_IN_EXIT`. | `VERIFIED` |
| `G4-05` | `#1` | `26.05 → 27.74` & `43.95 → 44.00` | `P2` | Polish Testo & Igiene Cue | Omissione `'HAD'` su `#33`, micro-overlap `50ms` fra `#50` e `#51`. | `#33` corretto in `HAD THAT SONG / ERYKAH BADU`, `#50→#51` allineati a `44.00s` (`0` overlap su 57 cue), verificati frame 3-beat card e seam. | `VERIFIED` |

> [!NOTE] Residui Minori Non Bloccanti (`P2`)
> - Micro-residuo EOF audio (`49.920s` vs `49.967s` video, `av_delta = 0.0133s`) dovuto alla latenza di lookahead `loudnorm`: l'ultimo campione chiude liscio (`-27.2 dBFS`, nessun click né troncamento di `"Right!"`).
> - Cinque cue brevi (`#19`, `#25`, `#50`, `#53`, `#55`) contengono `5–6` parole corte ben centrate su 2 righe dentro `752px`.

---

## 4. Consegna Finale

- **Render finale approvato:** [final_vicity_phone_passwords.mp4](out/final_vicity_phone_passwords.mp4) (`1080×1920`, `30/1 CFR`, `bt709`, `49.97s`, `-14.6 LUFS`, `-1.7 dBTP`)
- **Telemetria QC Ciclo #2:** [qc_report.json](out/qc_v2/qc_report.json)
- **Caption social pronte:** [post-caption.txt](post-caption.txt)
