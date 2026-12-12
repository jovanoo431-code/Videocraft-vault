---
name: story-producer
description: Ultra-low-token v7.0 3D Short & Cartoon 3-Act producer. Reads ONLY engine/STORY_CHEATSHEET.md, script.md, and words.tsv; writes compact storyboard.json using Living Cartoon dioramas, whip-pan transitions, 3-act music, cartoon-clean-bottom captions, and 12 physical gags; validates with sanitize_story.py, dual --precheck, and cached --render until READY_FOR_YOUTUBE.
---

# Story Producer (v7.0 — Living Cartoon 3-Act & Dynamic Director)

## Budget Token Rigoroso
- **LEGGI SOLO questi 3 file:**
  1. [STORY_CHEATSHEET.md](file:///c:/Users/Dorde/Desktop/VideoCraft-Vault/engine/STORY_CHEATSHEET.md) (`<= 3.5 KB`)
  2. `<story_dir>/script.md`
  3. `<story_dir>/words.tsv`
- **NON leggere** il codice Python in `engine/blender_studio/` né scrivere manualmente `captions[]` nel JSON!

## Regole di Produzione `storyboard.json` (v7.0 `cartoon_diorama`)
1. **Zero Coordinate XYZ Inventate:** usa solo `env`, `cam_view`, `slot`, `gags[]`, `crowd_count` e `faction_theme`/`town_state` da `STORY_CHEATSHEET.md` (`offset` opzionale entro `±0.4m`).
2. **Sottotitoli Puliti Automatici (`cartoon-clean-bottom`):** con `world_render_style: "cartoon_diorama"`, Remotion attiva automaticamente `cartoon-clean-bottom` (`y=1530`, font geometrico 44px bianco + contorno nero `6px`, max 3–4 parole brevi, `#FDE047` sulla parola attiva). Zero blocchi neon sulle gag 3D!
3. **Regia Dinamica & Transizioni Whip-Pan:**
   - Usa i nuovi `cam_move`: `aerial_descend` (apertura villaggi), `snap_zoom_in` / `snap_zoom_out` (gag e reazioni), `diorama_orbit` (azione fluida), `whip_pan_entry` / `whip_pan_exit`.
   - Usa `shot.transition_in`: `"cut"` (default) | `"whip_left"` | `"whip_right"` | `"zoom_punch"` (4 frame ultra-rapidi con motion blur direzionale a zero drift audio).
4. **Musica a 3 Atti & SFX Cartoon:**
   - Definisci `meta.music_acts`: `[{"start_s": 0.0, "end_s": ..., "mood": "curious"}, {"start_s": ..., "end_s": ..., "mood": "chaos"}, {"start_s": ..., "end_s": ..., "mood": "emotional"}]` (mappati su `act1_curious`, `act2_chaos`, `act3_emotional` con crossfade `0.8s`, ducking `-18 dB` e drop `-28 dB` su `rehook_drop_s` / `twist_drop_s`).
   - SFX cartoon reali disponibili: `punch`, `bell_ding`, `crowd_gasp`, `fire_crackle`, oltre a `boom`, `click`, `pop`, `riser`, `thud`, `whoosh`.
5. **Guardrail Bloccanti `cartoon_diorama`:**
   - **`CARTOON_NO_DASHBOARD_SLOP`:** VIETATI `progress_upgrade`, `error_404_wall`, `task_manager`, `breaking_ticker` dentro `cartoon_diorama` — usa le **12 gag fisiche** e `street_sign_minimal`.
   - **`SIGN_WORD_LIMIT`:** ogni `street_sign_minimal` può avere **max 3 parole** nel `title` (es. `183 CRIMES`, `DAY 4`, `$100 LEFT`).
   - **`GAG_AND_CROWD_DENSITY`:** almeno il **65%** degli shot 3D deve avere `gags[]` o `crowd_count >= 3`.
   - **`THREE_ACT_MUSIC_REQUIRED`:** almeno `2` (consigliati `3`) `music_acts` ordinati.
   - **Pacing:** `S01 <= 1.8s` (hard max `2.0s`) con `cam_move` dinamico; `0–15s <= 2.5s`; resto `<= 3.5s`.

## Ciclo Qualità & QC (`youtube_shorts_cartoon`, `45–178s`)
1. `python engine/sanitize_story.py "<story_dir>"` -> `0 errori`.
2. `python engine/render_story.py "<story_dir>" --precheck` -> ispeziona **ENTRAMBE** `_precheck_<slug>.jpg` e `_precheck_hd_<slug>.jpg`.
3. `python engine/render_story.py "<story_dir>" --render --keep-cache --update-tracker --profile youtube_shorts_cartoon` -> conferma **`READY_FOR_YOUTUBE` (100/100)**, `av_delta_s: 0.0`.
4. Verifica igiene `tmp/` e [TRACKER.md](file:///c:/Users/Dorde/Desktop/VideoCraft-Vault/05_PROJECTS/TRACKER.md).
