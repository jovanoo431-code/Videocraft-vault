---
name: clip-producer
description: Unified v4.1 lean production workflow replacing multi-stage Markdown bloat. Reads only engine/CHEATSHEET.md, campaigns/<id>/*.json, and words.tsv; outputs clip.json + post-caption.txt; gates and renders via sanitize_clip.py, render_clip.py, and qc_gate.py.
---

# Clip Producer (v4.1 End-to-End Agency Flow)

Unifica regia retention, taglio FFmpeg, motion Remotion e QC numerico in un flusso lineare senza file burocratici duplicati e senza cartelle di screenshot.

## Budget Token Stretto (Obbligatorio)
Leggi **ESCLUSIVAMENTE**:
1. `engine/CHEATSHEET.md` (`<= 2.0 KB`)
2. `campaigns/<campaign_id>/{campaign.json,style.json,cameras.json}`
3. `05_PROJECTS/<campaign_id>/<clip_slug>/words.tsv`

*(Non caricare `00_CONSTITUTION/`, `01_MOTION_GRAMMAR/` né `words.json` nella produzione di routine.)*

## Workflow in 2 Step

### Step A — Piano Compatto (`clip.json` + `post-caption.txt`)
1. Dai tagli estratti in `words.tsv`, correggi eventuali refusi Whisper senza alterare il senso, rimuovi esitazioni e pause morte `> 0.45s` (`valley_snap`), e costruisci `clip.json` rispettando i vincoli bloccanti:
   - **Hook & Prima Mossa:** `HookBanner` (`headline-box` o preset di campagna) attivo a `0.00–2.80s` (`<= hook_banner_max_end_s`) se richiesto da `campaign.json`; primo stacco/cambio scala `<= 4.5s`.
   - **Ritmo Camere & Zero Flash-Cut:** nessun segmento `< 0.8s` (salvo `allow_short_reaction: true`), static hold target `<= 4.8s` (`> 6.5s` bloccato), zero residui `< 0.6s` prima di `split_50_50`.
   - **Interstitials & Lower-Third:** `color-block` `1.5–2.2s` (hard `<= 2.4s`, animato a tempo tramite `line_triggers_s`/`word_timings`), `editorial-pip` `2.5–3.8s` (Editorial Split Card `886x590` + bullet sotto), `SpeakerLowerThird` **solo** se lo speaker parla attivamente `>= 2.0s`.
   - **Caption Coerenti & Anti-Freeze:** `dim-highlight` ad alto contrasto su singole (`pill-box` **esclusivamente** su `placement: "split-seam"` nei segmenti `split_50_50`), durata singolo cue `<= 2.2s`, gap tra cue `<= 0.50s` sul parlato attivo, `<= 22` char/riga (`max 2` righe).
   - **Brand & Audio:** `brand` (watermark trasparente + outro `2.0s` se richiesto); `music`/`sfx` 100% opzionali (se assenti, dialogo `-14.0 LUFS` pulito pronto per trending audio in-app).
2. Scrivi `post-caption.txt` con `3` varianti brevi rispettando `required_tags`, `required_caption_phrase`, `required_hashtags_min` e `required_hashtags_max`.
3. Esegui il gate pre-render bloccante:
   ```powershell
   python engine/sanitize_clip.py "05_PROJECTS/<campaign_id>/<clip_slug>"
   python engine/map_timeline.py --clip "05_PROJECTS/<campaign_id>/<clip_slug>/clip.json" --dry-run
   ```
4. Presenta all'utente un **riepilogo compatto <= 10 righe** (Hook, durata, blocchi/interstitials e caption) e attendi OK prima di renderizzare.

### Step B — Build & Numeric QC Gate (Zero Screenshot Bloat)
1. Lancia il motore unico con auto-update tracker:
   ```powershell
   python engine/render_clip.py "05_PROJECTS/<campaign_id>/<clip_slug>" --snap-valley --update-tracker
   ```
2. Se `qc_gate.py` restituisce `FAIL`: leggi `fixes[]`, aggiorna **solo** `clip.json` e rilancia (usa `--skip-base` + `--keep-base` se cambi solo testo/banner/caption) finché non ottieni **`READY_FOR_WHOP`**.
3. Consegna il link a `out/final_<slug>.mp4`, le varianti di `post-caption.txt` e le metriche di `qc_gate.py`.
