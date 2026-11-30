---
type: critic-rubric
category: critic-rubrics
status: canonical
tags:
  - videocraft
  - visual-qc
  - remocn
  - color
  - safe-zones
updated: 2026-11-27
---

# Visual QC Checklist (Critico Visivo & Craft Bar)

> [!IMPORTANT] Principio `builder ≠ judge`
> Chi esegue questa checklist (`critic-gauntlet`) **non può** essere la stessa istanza di lavoro che ha scritto la composizione o tagliato il montaggio. Valuta sempre a partire dalle prove generate in `out/qc/` (`opening.jpg`, `contact_sheet.jpg`, `cuts.jpg`, `transition-frames.jpg`, `qc_report.json`) e dai beat frame di scena (`entry`, `settled`, `end-of-hold`).

Riferimenti normativi: [[Anti-Slop-Rules]] · [[Five-Layer-Compositing]] · [[Typography-And-SafeZones]] · [[Layout-And-Reframe-Catalog]] · [[Color-And-Texture-Science]].

---

## 1. Ispezione Primi 3 Secondi (`opening.jpg` — Mute-Test)

Valuta la griglia `0.0s`, `0.5s`, `1.0s`, `1.5s`, `2.0s`, `2.5s`, `3.0s` **senza audio**:
- [ ] **Frame `0.0s` leggibile immediatamente:** niente fade-in dal nero, niente titolo centrato piatto su sfondo vuoto.
- [ ] **Primo cambio visivo entro `<= 1.0s`:** confrontando `0.0s` vs `1.0s` emerge un cambio reale (punch-in, receipt card, callout numerico o cambio camera).
- [ ] **Hook visivo comprensibile da muto:** la promessa o tensione della clip è visibile dalla sola composizione + testo d'apertura.
- [ ] **Stabilità cinetica al cut d'apertura:** nessun fotogramma "frozen" (`tblend YAVG < 0.35`) per più di `2.5 s` consecutivi in tutto l'arco.

---

## 2. Craft Bar Tipografico, Colore & Anti-Slop (Regole Remocn + Antigravity)

- [ ] **Accento unico rigoroso:** al massimo **1 solo accent color** attivo sull'intero progetto (`style-tokens.json`); sfondo/surface coerente con gerarchia chiaroscuro.
- [ ] **Zero glow halo neon:** nessuna ombreggiatura diffusiva colorata dietro card o badge (`box-shadow` colorato vietato).
- [ ] **Zero gradient text:** nessun titolo o statistica usa `linear-gradient` su testo.
- [ ] **Zero ALL-CAPS decorativo:** maiuscolo riservato solo a sigle/etichette micro (`<= 3` parole, es. `SOURCE` o `Q4 FY25`), altrimenti sentence case.
- [ ] **Zero easing lineare su UI/camera:** nessuno spostamento, scala o opacità UI avviene a velocità costante (solo curve cubiche `Easing.bezier` o spring sotto-smorzate/critiche con micro-movimento vitale).
- [ ] **Enfasi caption selettiva (stile `remotion-captioneer`):** al massimo `2` parole enfatizzate per segmento (`fontBoost ~ 1.15`), mai tutte le parole che rimbalzano uniformemente.
- [ ] **Zero overlay B-roll statici (`video-short`):** nessuna immagine ferma resta immobile per > `0.8 s` senza zoom/drift/animazione o layer superiore vivo.

---

## 3. Ispezione Safe Zones Verticali (`1080×1920`)

- [ ] **Margine alto libero (`y: 0–180px`):** nessun testo critico, logo o volto tagliato nella fascia status bar / ricerca TikTok & Reels.
- [ ] **Colonna destra libera (`x: 920–1080px`, `y: 780–1500px`):** nessun badge, grafico o ricevuta coperto dai pulsanti Like / Comment / Share / Bookmark.
- [ ] **Fascia bassa libera (`y: 1520–1920px`):** nessuna didascalia essenziale scende sotto `y = 1480px`.
- [ ] **Layout & posizioni caption coerenti:**
  - `a-roll` / `punch` / `b-roll`: `caption_y` intorno a `1360–1440px` (`y <= 1480px`),
  - `split`: `caption_y` sulla linea di giunzione (`~880px`), mai sopra il volto del speaker inferiore.
- [ ] **Centraggio X rigoroso (inclusi blocchi da 1 sola parola):** ogni caption usa container `width: '100%'` e `textAlign: 'center'` centrato esattamente a **`x = 540px`** (proteggendo `>= 920px` con padding simmetrico `>= 164px` dx/sx; mai decentrato a sinistra a `x_center = 480px`).
- [ ] **Eye-line parlante (`0.33–0.40` da top):** gli occhi in A-roll/punch restano vicino a `EYE_LINE = 0.38` senza salti laterali fastidiosi sui jump cut.
- [ ] **Niente `10+s` di camera talking-head completamente statica:** se uno shot supera `6–7s` senza `card:` grafica o reaction shot, verificare un punch-in pulito (`110–114%`) su cambio frase/enfasi.

---

## 4. Verifica Beat a 3 Frame (`entry`, `settled`, `end-of-hold`)

Per **ogni** scena motion graphic o card composita (`remocn scene-reviewer` pattern):
1. **Frame `entry` (15–30% dall'inizio scena):** l'elemento sta entrando con stagger chiaro (`3–6` frame tra elementi fratelli), non compare di colpo al 100% già fermo né è invisibile per ritardo eccessivo.
2. **Frame `settled` (metà hold):** gerarchia visiva cristallina, zero collisioni di box, contrasto testo `>= 4.5:1` (`>= 3:1` testi grandi), pelle parlante naturale e fuori dal tint di LUT/grade.
3. **Frame `end-of-hold` (prima dell'exit):** il micro-movimento (`sin-wave` / gentle Ken Burns `1.00 → 1.05`) mantiene vivo il quadro senza drift oltre safe zone; nessuna uscita anticipata che lascia cornice vuota.

---

## 5. Reframe Multi-Speaker, Seam Patch & Integrità Colore

- [ ] **Reframe locked vs drift nauseante:** in shot con `camera_mode="locked"` (preset `movie` di `auto-vertical-reframe`), zero micro-panning continuo; cambio inquadratura solo su cut pulito o `min_subject_hold_frames >= 36`.
- [ ] **Active Speaker coerente:** nei passaggi multi-speaker, il crop segue chi sta effettivamente parlando senza inseguimenti isterici sui cenni di assenso.
- [ ] **Pelle & match colore:** tonalità incarnato coerenti tra A-roll e insert (`lab_histogram` 0.50–0.65), nessuna compressione ombre/alte luci da SDR/HDR non conformato (`--conform` BT.709 verificato).
- [ ] **Zero artefacti su giunzioni (`transition-frames.jpg` / patch seams):** nessun frame nero isolato, nessun scatto di luminosità improvviso o salto di z-index tra clip adiacenti.
