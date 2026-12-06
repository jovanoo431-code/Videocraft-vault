---
name: talking-head-cutter
description: Executes approved Phase 2A talking-head, podcast, and vertical reframe edits with deterministic CFR/BT.709 conform, VAD/DeepFilterNet silence trimming preserving human breaths, 4-15ms anti-click fades, eye-line punch-in jump-cut masking, and -14 LUFS loudness normalization.
---

# Talking-Head Cutter *(Legacy v2.0 — Unificato in v4.0 in `clip-producer` & `engine/render_clip.py`)*

> [!NOTE] Percorso snello v4.0
> Tagli FFmpeg, valley snap, punch `110–114%` e mastering audio `-14 LUFS` sono ora eseguiti dal motore unico `engine/render_clip.py` guidato da `clip-producer`.

Implementa fedelmente un `edit-plan.md` approvato su clip talking-head o multi-speaker via FFmpeg CLI, `ffmpeg-skill` MCP o `kinocut` MCP, integrando i guardrail di `video-editing-skill`, `video-short`, `mortemtrimmer`, `speakframe` e `auto-vertical-reframe`.

## Goal

Produrre un montaggio verticale `1080×1920` CFR SDR BT.709 privo di pause morte o "esitazioni AI-slop", con tagli mascherati da punch-in sull'`EYE_LINE = 0.38`, Zero click nei giunti (`4–15 ms` fade), voce pulita normalizzata a **`-14.0 LUFS` / `<= -1.0 dBTP`** e musica duckata sotto la voce.

## Prerequisites

1. `edit-plan.md` e `style-tokens.json` approvati dall'utente e passati a `node scripts/lint_edit.mjs <project_dir>` con `0` errori.
2. Media conformati con `python scripts/conform_media.py <input> --output <conformed.mp4>` (CFR esatto `TB-2` e spazio colore `bt709` SDR; mai editing su VFR/HDR crudo).
3. Lettura di [[Retention-Physics]], [[Audio-And-Rhythm-Standards]] e [[Layout-And-Reframe-Catalog]].

## Workflow Step-by-Step

1. **Conform & Analisi Parlato (`conform_media.py` + `whisper`/VAD):**
   - Verifica `avg_frame_rate == r_frame_rate` e `bt709`.
   - Applica il rilevamento voce/silenzio stile **Silero VAD (`16kHz`)** (`min_speech_duration_ms = 100`, `min_silence_duration_ms = 500`, `speech_pad_ms = 200`) scegliendo la soglia dal profilo di `style-tokens.json`:
     - `tight` / `podcast-clip`: taglia silenzi `> 0.35s`, lascia respiro coda `>= 0.08s`,
     - `youtube`: soglia `> 0.55s`, respiro `0.12s`,
     - `podcast` riflessivo: soglia `> 0.75s`.
   - **Preserva ogni 3ª–4ª pausa naturale (`preserve_natural_pause_every_n: 3`)** nei passaggi argomentativi per mantenere autorevolezza ed evitare effetto mitragliatrice sintetica.
2. **Tagli Chirurgici & Anti-Click (`4–15 ms` micro-fade):**
   - Su ogni segmento audio applica micro-fade d'ingresso e uscita di almeno **`4 ms`** (`afade=t=in:d=0.004`, `afade=t=out:st=<end-0.004>:d=0.004`, o crossfade `acrossfade=d=0.006` fino a `15 ms`).
   - Applica il **pre-cut percettivo `-1/-2 frame`** quando il taglio coincide con un cambio visivo forte o stacco su azione.
3. **Reframe Verticale `9:16` & Active Speaker:**
   - Per tagli narrativi/podcast puliti usa la disciplina del preset **`movie`** di `auto-vertical-reframe`: **`camera_mode="locked"`**, `min_zoom=1.00`, `max_zoom=1.00`, cambio soggetto solo su stacco netto con `min_subject_hold_frames >= 36` e `switch_score_threshold >= 1.45`. **Vietato il micro-panning continuo.**
   - In multi-speaker attiva logiche ASD (Active Speaker Detection su voce + movimento labbra alla `speakframe`) evitando di tagliare sui soli cenni di assenso muti.
   - Mantieni gli occhi allineati su **`EYE_LINE = 0.38`** (fascia `0.33–0.40` dal bordo superiore).
4. **Mascheramento Jump-Cut, Anti-Staticità `6–7s` & Evidence Overlay (`video-short`):**
   - **Mai tenere uno shot talking-head completamente statico oltre `6–7` secondi (vietato `>= 10s`):** se nello shot non entrano `card:` grafiche o `reaction shot`, inserisci un punch-in pulito (`110–114%`, scala `1.10x–1.14x`) su un cambio di frase o punto di enfasi.
   - Su tagli consecutivi sullo stesso parlante, alterna scala `1.00x` (`a-roll`) → `1.10x–1.14x` (`punch`) centrato sugli occhi (oppure `split` con `caption_y = 880` / inserto `b-roll` dinamico di `1.5–3.5s`).
   - Inserisci le ancore visive `receipt:`, `page:`, `card:`, `number:` con animazione propria e zero B-roll statici.
5. **Catena Audio a 6 Stadi (`video-editing-skill` + DeepFilterNet3):**
   1. **Pre-gain** verso riferimento parlante (~`-20 LUFS`).
   2. **Sub-rumble cut**: `highpass=f=80`.
   3. **Denoising condizionale**: misura il noise floor prima; applica DeepFilterNet3 (`48kHz`, chunk `10s`) o FFmpeg `afftdn` **solo** se il noise floor supera `-60 dB` (altrimenti saltalo per non rendere la voce metallica).
   4. **Compressione trasparente**: `acompressor` (ratio ~`3:1`, attack `5–10ms`, release `80–120ms`).
   5. **Brickwall Limiter**: `alimiter=limit=-1.0dB` (`<= -1.0 dBTP`, `-2.0 dBTP` se export diretto AAC compresso).
   6. **Normalizzazione finale & Ducking**: two-pass `loudnorm=I=-14:TP=-1.0:LRA=7`, con musica di sottofondo duckata a `-6` / `-8 dB` (`attack=0.3s`, `release=0.5s`) e SFX ammorbiditi (`-12` a `-18 dB`).
6. **Hand-off al Critic:**
   Esporta il render candidato in `05_PROJECTS/<Progetto>/out/draft_v1.mp4` e notifica l'avvio di `critic-gauntlet` senza auto-validarti.

## Hard Constraints

- **Mai applicare `afftdn` o denoising aggressivo alla cieca** se il parlato registrato ha fondo `<= -60 dB`.
- **Mai consegnare tagli audio secchi** privi di fade `>= 4ms` o crossfade.
- **Mai panning continuo nauseante** su clip stabili (rispetta `locked` crop + hard cut).
- **Zero auto-promozione:** questo agente non modifica `critic-ledger.md` come verdetto finale e non firma il pass `>= 88/100`.

## Verification Gate

- [ ] Output `out/draft_v1.mp4` esistente, CFR (`avg_frame_rate == r_frame_rate`), `1080x1920`, spazio colore `bt709`.
- [ ] Passato pre-check locale su tagli e durate (`python scripts/build_qc_report.py <out.mp4>` eseguito come preparazione pacchetto prove per `critic-gauntlet`).
- [ ] In fase di patch Gauntlet: ripatchati **solo** gli intervalli `OPEN` in `critic-ledger.md` preservando il resto del montaggio.
