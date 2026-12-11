---
name: story-producer
description: Ultra-low-token v5.4 3D Short producer. Reads ONLY engine/STORY_CHEATSHEET.md, script.md, and words.tsv; writes compact storyboard.json using Semantic Stage Anchors (zero manual XYZ, zero manual captions), runs sanitize_story.py, dual --precheck (_precheck + _precheck_hd), and cached --render until READY_FOR_YOUTUBE.
---

# Story Producer (v5.4 — Bug Extermination & Director Intelligence)

## Budget Token Rigoroso
- **LEGGI SOLO questi 3 file:**
  1. [STORY_CHEATSHEET.md](file:///c:/Users/Dorde/Desktop/VideoCraft-Vault/engine/STORY_CHEATSHEET.md) (`<= 2.6 KB`)
  2. `<story_dir>/script.md`
  3. `<story_dir>/words.tsv`
- **NON leggere** il codice Python in `engine/blender_studio/` né scrivere manualmente `captions[]` nel JSON!

## Regole di Produzione `storyboard.json` (v5.4)
1. **Zero Coordinate XYZ Inventate:** usa solo `env`, `cam_view` e `slot` da `STORY_CHEATSHEET.md` (eventuali micro-aggiustamenti con `offset: [dx, dy, dz]` entro `±0.4m`).
2. **Zero Caption Manuali:** `compile_story_captions.py` genera automaticamente tutte le caption `viral-3d-pop` da `words.tsv` (soppresse automaticamente sui frame `comic_2d`).
3. **Hyper-Retention Pacing & Guardrail Bloccanti (45–52s):**
   - **`S01` Hook (`HOOK_SHOT_TOO_LONG` / `HOOK_STATIC_CAMERA`):** `S01` DEVE durare `<= 1.8s` (errore se `> 2.0s`) e usare `cam_move` dinamico (`push_in`, `dutch_punch`, `crane_up`, `orbit_left`, `orbit_right`, `impact_shake` — VIETATO `static_breathe`/`pull_back`).
   - **`EARLY_PACING_DRAG`:** nessun shot nei primi `15.0s` può superare `2.5s`; nel resto del video hard max `3.0s` (warning `> 2.6s`). Shot contigui (`end_s == next.start_s`).
   - **`REHOOK_TOO_LATE`:** `meta.rehook_drop_s` deve ricadere tra `42%` e `62%` (target Beat 4: `48–58%`, mai oltre `65%`) su inquadratura frontale (`closeup_reaction`, `hero_med` o `two_shot`).
   - **Varietà, Coerenza & Guardrail v5.4:** max `1` solo `comic_2d` (headline sincronizzata alle parole di quello shot: `COMIC_TEXT_DESYNC`), max **`4` shot per `env`** (`ENV_OVERUSE`, mai `> 2` consecutivi `(env, cam_view)`), `retail_store` SOLO per negozi/prezzi fisici, `tech_lab_vault` per server/codice/archivi.
   - **Coerenza Emotiva & FX (`MOOD_MISMATCH` / `SCREEN_DIRECTION_BUG`):** VIETATI `arms_raised_celebrate`/`happy` su parole negative (`wiped`, `lose`, `break`, `crash`, `erased`, `slop`). Schermi di danno (`WIPED`, `BROKEN`, `ERASED`, `LOST`) devono salire (`0 -> 80`), mai scendere. `coin_river_rain` SOLO per guadagni/spese; per perdite usa `money_burn_down`.
   - **Schermi Mobile-First:** su `video_grid_vanish` passa sempre `tiles: [...]` (6 etichette corte coerenti col tema), zero schermi consecutivi duplicati, `price_sign` `start!=end`, copertura `>= 32%` entro `[4%..96%]` (auto-pullback in `render_shot`).
   - **Qualità Render (`laptop_4gb` default):** `720×1280` @ **`8 samples`** + GPU OIDN + subtle `FOG_GLOW` Bloom + rim light di stacco + `0.40s` coda finale anti-taglio, upscalato a `1080×1920` prima di Remotion.
   - **Audio:** `music_track: "auto"` usa automaticamente tracce reali da `03_CURATED_ASSETS/music/` con ducking `-20 dB` e drop `-18 dB` (`1.2s`) su `rehook_drop_s`. Abbina SFX coerenti ai picchi (`whoosh`, `pop`, `thud`, `boom`, `riser`, `alarm`).

## Ciclo Qualità a Doppio Precheck (`_precheck` + `_precheck_hd`)
1. **Validazione bloccante:**
   ```powershell
   python engine/sanitize_story.py "<story_dir>"
   ```
2. **Precheck Dual-Grid (`tmp/_precheck_<slug>.jpg` + `tmp/_precheck_hd_<slug>.jpg` @ `540×960`):**
   ```powershell
   python engine/render_story.py "<story_dir>" --precheck
   ```
   **OBBLIGATORIO — Ispeziona ENTRAMBE le immagini (`_precheck_<slug>.jpg` e `_precheck_hd_<slug>.jpg`) prima di lanciare `--render`, verificando esplicitamente tutti i 5 punti:**
   1. `S01` ha forte impatto visivo, colore, movimento e soggetto chiarissimo?
   2. Ogni testo su ogni schermo/cartellone è leggibile istantaneamente come su un telefono?
   3. Gli occhi/pupille dietro gli occhiali sono puliti al 100%?
   4. Zero compenetrazioni, zero pose flottanti, zero collisioni con le caption in basso (`y > 70%`)?
   5. Coerenza 100% tra ciò che dice lo script e ciò che si vede in quel riquadro?
   Se serve correggi `storyboard.json` e rilancia `--precheck --only-shot Sxx` oppure `--precheck`.
3. **Render Finale + Hash-Cache + QC YouTube (`READY_FOR_YOUTUBE`):**
   ```powershell
   python engine/render_story.py "<story_dir>" --render --keep-cache --update-tracker
   ```
   *(Entrambi i file `tmp/_precheck*.jpg` vengono eliminati automaticamente al `READY_FOR_YOUTUBE`.)*
4. **Conferma Igiene Vault:** verifica che `INDEX.md`, `README.md` e `05_PROJECTS/TRACKER.md` siano aggiornati e senza wikilink rotti.
