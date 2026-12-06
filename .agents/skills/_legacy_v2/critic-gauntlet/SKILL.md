---
name: critic-gauntlet
description: Executes independent Phase 3 Gauntlet Loop verification (builder != judge) by generating contact sheets, opening grids, cut inspection strips, ebur128 loudness and tblend frozen-time telemetry, scoring against Human-Feel-Scorecard (>=88/100), and filing surgical interval patches in critic-ledger.md.
---

# Critic Gauntlet *(Legacy v2.0 — Sostituito in v4.0 da `engine/sanitize_clip.py` + `engine/qc_gate.py`)*

> [!NOTE] Percorso snello v4.0
> Nel workflow v4.0 zero-bloat il controllo pre-render (`sanitize_clip.py`) e il gate numerico FFmpeg/ffprobe post-render (`qc_gate.py`, zero screenshot salvati) sostituiscono il loop su 4 griglie JPG per ogni singola clip. Usa `--debug-visual` solo in caso di debugging esplicito.

> [!IMPORTANT] Separazione Invalicabile: `builder ≠ judge`
> `critic-gauntlet` non genera animazioni, non scrive scene Remotion e non rilancia cut FFmpeg. Il suo unico compito è misurare oggettivamente il render, ispezionare i frame generati come un editor umano severo, assegnare un punteggio da `0` a `100` in base a [[Human-Feel-Scorecard]] e bloccare ogni AI-slop sotto **`88 / 100`**.

## Goal

Valutare un render candidato (`draft_v1.mp4` / `patch_vN.mp4`), produrre il verdetto oggettivo in `critic-ledger.md` con prove visive (`opening.jpg`, `contact_sheet.jpg`, `cuts.jpg`, `transition-frames.jpg`) e telemetria (`qc_report.json`), promuovendo a `SHIPPABLE` solo ciò che raggiunge **`>= 88 / 100` e zero Hard-Fail**.

## Prerequisites

1. File video candidato esportato dal Builder in `05_PROJECTS/<Progetto>/out/`.
2. Lettura obbligatoria delle 3 rubriche canoniche:
   - [[Visual-QC-Checklist]]
   - [[Pacing-And-Audio-QC-Checklist]]
   - [[Human-Feel-Scorecard]]
3. Accesso ai file di intenti del progetto (`brief.md`, `style-tokens.json`, `edit-plan.md`).

## Workflow Step-by-Step

1. **Genera il Pacchetto Prove Deterministico:**
   Esegui:
   `python scripts/build_qc_report.py <render.mp4> --out-dir <project>/out/qc`
   Lo script calcola e salva:
   - `qc_report.json` (CFR exact check, colori `bt709`, durata delta A/V, `ebur128` Integrated LUFS / True Peak / LRA, rilevazione stretti "frozen" tramite `tblend YAVG < 0.35`, elenco timestamps tagli rilevati),
   - `opening.jpg` (Mute-Test `0.0s .. 3.0s`),
   - `contact_sheet.jpg` (griglia intera clip),
   - `cuts.jpg` (coppie frame prima/dopo i tagli),
   - `transition-frames.jpg` (frame intorno alle giunzioni o patch seams),
   - `loudness_profile.svg` (curva momento/breve termine nel tempo).
2. **Verifica 3-Frame su Scene Motion (se Remotion / AE / Premiere):**
   Richiedi o leggi i frame **`entry`**, **`settled`** ed **`end-of-hold`** (via `.agents/skills/remotion-motion-craft/scripts/verify-frames.mjs`, `ae_render_frame` con `analyze: true`, o `pr_export_frame`) per assicurarti che nessuno stagger sia collassato e nessun elemento sbordi dalle safe zone.
3. **Esegui il Mute-Test e le Due Checklist:**
   - Controlla `opening.jpg` ignorando completamente l'audio: frame `0.0s` leggibile? Primo cambio visivo entro `<= 1.0s`?
   - Verifica su `contact_sheet.jpg`, `opening.jpg` e frame extra che **ogni blocco caption — incluse le caption da `1` sola parola — sia rigorosamente centrato sull'asse X (`x_center = 540px`, `textAlign: center`, container `width: 100%`)** e mai decentrato a sinistra/destra per container asimmetrici, mantenendo comunque libera la Right Rail (`x >= 920px`).
   - Verifica su timeline, `contact_sheet.jpg` e `cuts.jpg` la regola anti-staticità talking-head: **mai `10+` secondi consecutivi di camera talking-head completamente statica**; se uno shot talking-head supera **`6–7` secondi** senza card grafiche (`card:`, `receipt:`) o reaction shot, deve esserci un **punch-in pulito (`110–114%`)** su un cambio di frase o punto di enfasi.
   - Verifica i **Hard-Fail** in [[Human-Feel-Scorecard]] (black-in `> 0.3s`, True Peak `> -0.8 dBTP`, loudness fuori `[-16.5, -12.5] LUFS`, click `< 4ms`, safe zones `y > 1480px`, `> 1` accent color / glow halo / gradient text / ALL-CAPS decorativo, frozen `> 2.5s`, shot talking-head statico `>= 10.0s`, mismatch CFR/BT.709/A-V).
4. **Assegna Punteggio Ponderato (`0–100`):**
   Compila le 6 dimensioni di [[Human-Feel-Scorecard]] (Hook 20 + Pacing 20 + Moto/Craft 15 + Audio 15 + Tipografia/Safe 15 + Coerenza/Texture 15).
5. **Decisione & Compilazione `critic-ledger.md`:**
   - **Se `score >= 88` e `Hard-Fail == 0`:** imposta stato `SHIPPABLE`, segna `VERIFIED` gli intervalli precedentemente `PATCHED` e notifica all'umano i numeri esatti di `qc_report.json`.
   - **Se `score < 88` o `Hard-Fail > 0`:** lascia stato `NEEDS_PATCH`, registra ogni difetto come intervallo preciso `[t_start → t_end]` (`P0`/`P1`/`P2`) in `critic-ledger.md` indicando la patch chirurgica minima al Builder (senza rigenerare l'intero video se il problema è localizzato).
6. **Guardia Anti-Loop Infinito:**
   Al raggiungimento del **Ciclo #3** con esito ancora `< 88 / 100`, **ferma** il loop automatico e consegna all'umano una relazione diagnostica sulle cause strutturali da risolvere in ripresa o riscrittura.

## Hard Constraints

- **Divieto assoluto di modifica codice o video** da parte del Critic (`builder ≠ judge`).
- **Mai promuovere a voce senza numeri da `qc_report.json`** né dichiarare superato il Mute-Test senza aver letto `opening.jpg` e `contact_sheet.jpg`.
- **Mai approvare render con caption decentrate sull'asse X** (incluse singole parole non centrate a `x = 540px` con `textAlign: center` / `width: 100%` o che invadono la Right Rail `>= 920px`).
- **Niente `10+` secondi di camera talking-head completamente statica:** se uno shot talking-head supera `6–7` secondi senza card grafiche o reaction shot, è richiesto un punch-in pulito (`110–114%`) su un cambio di frase o punto di enfasi (hold statico `>= 10.0s` senza movimento visivo/cambio inquadratura = blocco Critic).
- **Mai approvare render con True Peak `> -0.8 dBTP`**, `> 1` accent color, o easing lineare su grafica UI.
- **Massimo 3 iterazioni Gauntlet** per progetto senza intervento umano.

## Verification Gate

- [ ] `out/qc/qc_report.json`, `opening.jpg`, `contact_sheet.jpg`, `cuts.jpg` e `transition-frames.jpg` esistono e sono stati ispezionati.
- [ ] Ogni caption (incluse singole parole) verificata rigorosamente centrata a `x = 540px` (`textAlign: center`, container `width: 100%`) e fuori dalla Right Rail (`< 920px`).
- [ ] Nessuno shot talking-head supera `10.0s` completamente statico (punch-in `110–114%` ogni `6–7s` in assenza di card grafiche o reaction shot).
- [ ] Tabella metriche e tabella intervalli in `05_PROJECTS/<Progetto>/critic-ledger.md` aggiornate con misure reali e stato esplicito (`SHIPPABLE` o `NEEDS_PATCH`).
- [ ] Verdetto coerente con la soglia `>= 88 / 100` + `0` Hard-Fail.
