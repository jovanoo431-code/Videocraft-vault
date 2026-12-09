---
name: story-producer
description: Ultra-low-token v5.0 3D Short producer. Reads ONLY engine/STORY_CHEATSHEET.md, script.md, and words.tsv; writes compact storyboard.json using Semantic Stage Anchors (zero manual XYZ, zero manual captions), runs sanitize_story.py, 1-grid --precheck, and cached --render until READY_FOR_YOUTUBE.
---

# Story Producer (v5.0 — Zero-Bloat 3D Studio)

## Budget Token Rigoroso
- **LEGGI SOLO questi 3 file:**
  1. [STORY_CHEATSHEET.md](file:///c:/Users/Dorde/Desktop/VideoCraft-Vault/engine/STORY_CHEATSHEET.md) (`<= 2.2 KB`)
  2. `<story_dir>/script.md`
  3. `<story_dir>/words.tsv`
- **NON leggere** il codice Python in `engine/blender_studio/` né scrivere manualmente `captions[]` nel JSON!

## Regole di Produzione `storyboard.json` (v5.2)
1. **Zero Coordinate XYZ Inventate:** usa solo `env`, `cam_view` e `slot` da `STORY_CHEATSHEET.md` (eventuali micro-aggiustamenti con `offset: [dx, dy, dz]` entro `±0.4m`).
2. **Zero Caption Manuali:** `compile_story_captions.py` genera automaticamente tutte le caption `viral-3d-pop` da `words.tsv` (soppresse automaticamente sui frame `comic_2d`).
3. **Pacing & Guardrail Anti-Slop (1.5–2.8s/shot, hard max 3.5s):**
   - Usa shot contigui (`end_s == next.start_s`), sincronizzati ai cambi frase di `words.tsv`.
   - Alterna `cam_view` (`hero_med`, `closeup_reaction`, `two_shot`, `wide_establish`, `over_shoulder`, `screen_closeup`, `low_dramatic`, `drone_high`). Max **`1` solo cutaway `kind: "comic_2d"`** in tutto il video (sul climax centrale).
   - Max **5 shot per singolo `env`** (mai > 2 shot consecutivi identici per `(env, cam_view)`), `price_sign` sempre con `start_val != end_val`, zero schermi consecutivi duplicati, e **`rehook_drop_s` SEMPRE su inquadratura frontale** (`closeup_reaction`, `hero_med` o `two_shot` — MAI di spalle!).
   - **`coin_river_rain` SOLO per soldi/costi/ricavi** (mai per bot/RAM!); schermi diegetici con max 3–4 parole e numero grande leggibile.
   - Profilo `laptop_4gb` default: **`720×1280` @ `6 samples` + GPU OIDN**, upscalato a `1080×1920` prima degli overlay Remotion.
   - Abbina sempre SFX coerenti ai picchi visivi (`thud`, `pop`, `zap`, `coin_cascade`, `riser`).

## Ciclo Qualità a 1 Sola Immagine
1. **Validazione bloccante:**
   ```powershell
   python engine/sanitize_story.py "<story_dir>"
   ```
2. **Precheck 1-Griglia ultra-veloce (`tmp/_precheck_<slug>.jpg`):**
   ```powershell
   python engine/render_story.py "<story_dir>" --precheck
   ```
   Apri l'unica griglia numerata `tmp/_precheck_<slug>.jpg` e verifica per ogni riquadro `S01..SN`: nessun personaggio tagliato o buio, outline visibile, schermi leggibili e zona bassa (`y > 70%`) libera per le caption. Se serve correggi `storyboard.json` e rilancia `--precheck --only-shot Sxx` oppure `--precheck`.
3. **Render Finale + Hash-Cache + QC YouTube (`READY_FOR_YOUTUBE`):**
   ```powershell
   python engine/render_story.py "<story_dir>" --render --keep-cache --update-tracker
   ```
   *(Se modifichi poi solo colori caption/SFX/musica, rilancia con `--skip-blender` o senza `--keep-cache` per pulizia finale. `tmp/_precheck_<slug>.jpg` viene eliminata automaticamente al `READY_FOR_YOUTUBE`.)*
4. **Conferma Igiene Vault:** verifica che `INDEX.md`, `README.md` e `05_PROJECTS/TRACKER.md` siano aggiornati e senza wikilink rotti.
