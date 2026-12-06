---
name: video-director
description: Leads Phase 1 editorial planning in VideoCraft-Vault by turning raw transcripts and media probes into validated brief.md, style-tokens.json, and contiguous edit-plan.md blueprints, and gating human approval before any rendering starts.
---

# Video Director *(Legacy v2.0 — Unificato in v4.0 in `clip-producer`)*

> [!NOTE] Percorso snello v4.0
> Per la produzione quotidiana a token ridotti (`engine/CHEATSHEET.md` + `campaigns/<id>/*.json` + `words.tsv` -> `clip.json`), usa `.agents/skills/clip-producer/SKILL.md`. Questa skill resta solo per retrocompatibilità NLE/template v2.0.

> [!IMPORTANT] Ruolo Rigido: Solo Progettazione
> `video-director` non renderizza clip finali e non esegue taglio video definitivo. Progetta l'intero arco narrativo, seleziona i meccanismi dal Vault, verifica il piano con `scripts/lint_edit.mjs` e **si ferma in attesa di approvazione esplicita dell'utente** prima di passare la mano ai Builder (`talking-head-cutter`, `remotion-motion-craft`, `nle-pro-bridge`).

## Goal

Produrre un pacchetto di pre-produzione deterministico dentro `05_PROJECTS/<NomeProgetto>/` (`brief.md`, `style-tokens.json`, `edit-plan.md`) conforme a [[Anti-Slop-Rules]], [[Retention-Physics]], [[Editorial-Story-Psychology]] e [[Audio-And-Rhythm-Standards]], privo di difetti strutturali già prima di spendere un solo secondo di render.

## Prerequisites

1. Sorgente media o trascrizione time-coded fornita dall'utente (`raw/` o SRT/JSON).
2. Diagnosi sorgente eseguita con:
   `python scripts/conform_media.py <input_video> --analyze-only`
3. Lettura mirata delle note canoniche pertinenti al formato scelto:
   - Costituzione: [[Anti-Slop-Rules]], [[Retention-Physics]], [[Editorial-Story-Psychology]], [[Audio-And-Rhythm-Standards]]
   - Grammatica visiva: [[Five-Layer-Compositing]], [[Layout-And-Reframe-Catalog]], [[Typography-And-SafeZones]]
   - Archetipo simile in `02_REFERENCE_DECONSTRUCTIONS/` e `06_GOLDEN_EXAMPLES/`
   - Asset reali ammessi in `03_CURATED_ASSETS/assets_index.json`

## Workflow Step-by-Step

1. **Inizializza la cartella progetto (non distruttiva):**
   Copia la struttura di `05_PROJECTS/_TEMPLATE_Project/` in `05_PROJECTS/YYYY-MM-DD_<Slug>/` senza alterare progetti esistenti.
2. **Audit Tecnico Pre-Piano:**
   Lancia `python scripts/conform_media.py <sorgente> --analyze-only --json`. Se il file sorgente è VFR o HDR (HLG/PQ), annota subito in `brief.md` l'obbligo di conformazione CFR BT.709 SDR con rate esatto (`TB-2`, mai `29.97` approssimato).
3. **Analisi Psicologica & Struttura a 3 Atti:**
   Dalla trascrizione individua:
   - **Hook (0.0–3.0s)** che superi il *Mute-Test* visivo già al frame `0.0s`,
   - **Primo Cambio Visivo entro `<= 1.0s`** (punch-in, receipt, numero o split),
   - **Ancore Evidenza (`receipt:`, `page:`, `card:`, `number:`)** legate alle affermazioni più forti,
   - **Re-hook ogni 12–18s** per evitare curve di drop piatto a metà video,
   - **Pause umane naturali**: pianifica esplicitamente di preservare ogni **3ª–4ª pausa naturale** nel parlato riflessivo (`preserve_natural_pause_every_n: 3`).
4. **Compila `brief.md` e `style-tokens.json`:**
   - Scegli **esattamente 1 accent color** (`maxAccentColors: 1`), disattiva glow halo, gradient text, ALL-CAPS decorativo e easing lineare nei `craft_guards`.
   - Associa solo ID SFX, tracce musicali (con BPM / `drop_sec` / `button_hit_s`) e font registrati in `03_CURATED_ASSETS/assets_index.json`.
5. **Stila `edit-plan.md` Contiguo da `0.00s`:**
   - Tabella continua senza buchi tra `End` e `Start` successivo (`precision 0.1s` o `0.01s`),
   - Includi la colonna obbligatoria **`Funzione Retention`** su ogni riga,
   - Specifica preset motion espliciti (`spring` o `bezier`), pre-cut percettivi `-1/-2f`, target `-14 LUFS`, micro-fade `4ms` sui tagli audio e strategia finale reale musicale (`button_ending` con `0.15–0.35s` pre-sting gap o `ring_out` `1.5–2.5s`, più eventuale back-timing `source_start = hit_time - end_card_time`).
6. **Linting Deterministico:**
   Esegui `node scripts/lint_edit.mjs 05_PROJECTS/YYYY-MM-DD_<Slug>/` e correggi ogni `ERROR` prima di presentare il piano.
7. **Gate di Approvazione Umana:**
   Presenta all'utente un riepilogo asciutto (Hook Mute-Test, architettura `0.0s -> end`, durata totale, asset selezionati, esito `lint_edit.mjs`) e attendi risposta esplicita (`Approvo` / modifiche) prima di attivare qualsiasi skill Builder.

## Hard Constraints

- **Mai invocare render finali o tool destructivi in Fase 1.**
- **Mai più di 1 accent color** in `style-tokens.json`.
- **Nessuna riga `b-roll` isolata oltre `3.5s`** senza animazione, cambio stato o ritorno su speaker (in stili `podcast-clip`/`tight`/`youtube`, presenza speaker minima `>= 50%`).
- **Niente `10+` secondi di camera talking-head completamente statica:** se uno shot talking-head supera `6–7` secondi senza `card:` grafiche o reaction shot, pianifica sempre un punch-in pulito (`110–114%`) su cambio frase o punto di enfasi.
- **Zero asset inventati:** ogni SFX, musica, LUT o font deve esistere in `03_CURATED_ASSETS/assets_index.json` o nella cartella `raw/` del progetto.
- **Zero silenzio iniziale `> 0.3s` o staticità d'apertura `> 1.0s`.**

## Verification Gate

Prima di chiedere l'ok all'utente verifica tutti e 4 i punti seguenti:
- [ ] `brief.md`, `style-tokens.json` e `edit-plan.md` compilati con frontmatter YAML valido.
- [ ] `node scripts/lint_edit.mjs 05_PROJECTS/<Progetto>/` restituisce **exit code `0`** (`0` errori).
- [ ] Presenza di almeno 1 Golden Example e 1 Reference Deconstruction linkati in `brief.md`.
- [ ] Richiesta esplicita all'utente posta al termine della risposta senza aver avviato ancora alcun Builder.
