---
name: story-producer
description: Ultra-low-token v6.0 3D Short producer. Reads ONLY engine/STORY_CHEATSHEET.md, script.md, and words.tsv; writes compact storyboard.json using cinematic sets (space_orbit, street_traffic, macro_device), semantic UI screens, and zero manual captions; validates with sanitize_story.py, dual --precheck, and cached --render until READY_FOR_YOUTUBE.
---

# Story Producer (v6.0 — True Cinema & Viral Retention Engine)

## Budget Token Rigoroso
- **LEGGI SOLO questi 3 file:**
  1. [STORY_CHEATSHEET.md](file:///c:/Users/Dorde/Desktop/VideoCraft-Vault/engine/STORY_CHEATSHEET.md) (`<= 3.0 KB`)
  2. `<story_dir>/script.md`
  3. `<story_dir>/words.tsv`
- **NON leggere** il codice Python in `engine/blender_studio/` né scrivere manualmente `captions[]` nel JSON!

## Regole di Produzione `storyboard.json` (v6.0)
1. **Zero Coordinate XYZ Inventate:** usa solo `env`, `cam_view`, `env_fx`, `device_type` e `slot` da `STORY_CHEATSHEET.md` (eventuali micro-aggiustamenti con `offset: [dx, dy, dz]` entro `±0.4m`).
2. **Zero Caption Manuali:** `compile_story_captions.py` genera automaticamente tutte le caption `viral-3d-pop` da `words.tsv` + `script.md` preservando tutti i numeri in cifre (`10`, `$3`, `30`, `31`, `24`, `5G`, `99%`).
3. **Regia Cinema "Show, Don't Tell" & Guardrail Bloccanti v6.0:**
   - **`HOOK_MUST_BE_CINEMATIC`:** `S01` (`<= 1.8s`, `cam_move` dinamico) NON può essere una stanza standard con omino + TV `%`: usa `space_orbit` (`env_fx: "satellites_fail"`), `macro_device`, `street_traffic`, `city_skyline` (`env_fx: "blackout_wave"`), `comic_2d`, o azione pura ad alto impatto.
   - **`BILLBOARD_MONOTONY`:** max **`2` shot consecutivi** con `actor + floating screen` e max **`45%`** degli shot totali! Alterna set cinematografici puri (`space_orbit`, `street_traffic`), inserti macro (`macro_device` con `phone`, `pos_terminal`, `atm`) e reaction pure senza TV dietro (`closeup_reaction`, `two_shot`).
   - **`BINARY_EVENT_PERCENT_BUG`:** su eventi binari (`DECLINED`, `OFFLINE`, `LOCKED`, `DEAD`, `FROZEN`, `NO CASH`) usa `status_alert`, `phone_screen_ui` o `system_grid_offline` — VIETATI `progress_upgrade`, `error_404_wall` o `%`.
   - **`MAX_SCREEN_TEMPLATE_REUSE` & `WRONG_ENV_FOR_TOPIC`:** max `2x` per lo stesso `screen.template`; vietato `factory_exterior` su voli/banche e `warehouse_giant` su borse/carte/caffè.
   - **Pacing & Re-Hook:** `0–15s <= 2.5s`, resto `<= 2.6s` (hard max `3.0s`); `meta.rehook_drop_s` tra `42%` e `62%` (target `48–58%`) su inquadratura frontale (`closeup_reaction`, `hero_med`, `two_shot`). Max `1` solo `comic_2d` (stile Dark Tech FailState, parola sincronizzata).
   - **Coerenza Emotiva:** vieta `deadpan` su domande finali o frasi di shock (usa `shocked`, `worried`, `confused`, `intense`); zero `happy`/`arms_raised_celebrate` su eventi negativi.
   - **Audio:** `music_track: "auto"` usa tracce reali in `03_CURATED_ASSETS/music/` o genera automaticamente il dark sub-bass + clock-tick tension bed con drop sul re-hook. In `shot.sfx[]` usa solo SFX reali (`boom`, `click`, `pop`, `riser`, `thud`, `whoosh`).

## Ciclo Qualità a Doppio Precheck (`_precheck` + `_precheck_hd`)
1. `python engine/sanitize_story.py "<story_dir>"` -> `0 errori, 0 warning`.
2. `python engine/render_story.py "<story_dir>" --precheck` -> ispeziona **ENTRAMBE** `_precheck_<slug>.jpg` e `_precheck_hd_<slug>.jpg` verificando impatto `S01`, leggibilità UI, occhi/cuffie puliti, zero compenetrazioni/crop e coerenza visivo-vocale.
3. `python engine/render_story.py "<story_dir>" --render --keep-cache --update-tracker` fino a `READY_FOR_YOUTUBE`.
4. Verifica igiene `tmp/` e [TRACKER.md](file:///c:/Users/Dorde/Desktop/VideoCraft-Vault/05_PROJECTS/TRACKER.md).
