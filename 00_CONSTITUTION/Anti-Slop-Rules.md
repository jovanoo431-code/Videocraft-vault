---
title: "Anti-Slop Rules — Blacklist Non Negoziabile"
type: constitution
category: constitution
status: active
tags: [videocraft, constitution, anti-slop, remocn, determinism]
updated: 2026-11-27
---

# Anti-Slop Rules (Blacklist Dura v2.0)

Questa blacklist unifica le regole critiche estratte da `Remocn/remocn`, `motion-video-kit`, `remotion-ffmpeg-skill`, `remotion-captioneer`, `auto-vertical-reframe`, `unofficial-davinci-mcp` e `video-short`. Qualsiasi violazione **P0** comporta blocco immediato nel linter (`scripts/lint_edit.mjs`) o veto automatico in [[Human-Feel-Scorecard]] (soglia `88/100`).

---

## A1. Zero Linear Easing sul Movimento `[P0 — Hard Fail]`
- **Vietato** `Easing.linear`, `linearTiming(...)`, CSS `linear` o velocità costanti su traslazioni, scale, rotazioni, aperture UI e camere.
- Usare esclusivamente preset `spring()` (`mass`, `stiffness`, `damping`) o curve `cubic-bezier` asimmetriche definite in [[Easing-And-Springs]].
- *Unica eccezione*: scroll continuo `page:` che simula lettura umana o progress bar lineare esplicita.

## A2. Remocn Visual Craft Blacklist `[P0 / P1]`
Dalle Craft Rules di `Remocn/remocn` (`SKILL.md` & `scene-reviewer.md`):
- **Vietato più di 1 solo accent color (`max_accent_colors: 1`)** in `style-tokens.json`: un secondo accento trasforma l'estetica in volantino. `[P0]`
- **Vietati Glow Halo gratuiti**: mai applicare `textShadow` diffusi multi-livello o aureole neon su testi, box o icone aggiunte da te (ammesso solo in componenti di terze parti la cui essenza strutturale sia quell'effetto). `[P1]`
- **Vietati Gradient Text Fills**: i titoli aggiunti usano **colore solido pieno (`ink`)** ad alto contrasto (`>= 4.5:1`), mai riempimenti sfumati che uccidono la leggibilità su mobile. `[P1]`
- **Vietato ALL-CAPS decorativo & letter-spacing artificiale**: usa **sentence case** naturale e tracking di default sulle aggiunte editoriali (riserva il maiuscolo solo a micro-badge tecnici già previsti dal design system o parole urlate esplicitamente nella trascrizione). `[P1]`
- **Vietato testo placeholder** (*"Scene A"*, *"Lorem ipsum"*, *"Your title here"*). `[P0]`

## A3. Zero Opacity-Only Fade & Assenza di Stagger `[P1]`
- **Vietato** animare un ingresso/uscita variando solo `opacity`. Combina sempre **2–3 proprietà** (`opacity` + `translateY/X` + `scale` con `output: 'perceptual-scale'`) e applica **stagger `3–6 frame`** su elementi fratelli.
- Le uscite accelerano via (`Expo In`) invece di dissolversi pigramente sul posto.

## A4. Zero Caption Word-Spam & Rimbalzo Uniforme `[P1]`
- **Vietato** far rimbalzare o illuminare allo stesso modo ogni singola parola (`bounce-all`).
- Applica **enfasi acustica selettiva (`markEmphasis`)**: massimo `1–2 parole` per frase/segmento, attivate solo quando la durata supera `1.8×` la mediana (`>= 350 ms`) o il picco energetico audio supera `1.6×` la mediana (`[[Typography-And-SafeZones]]`).
- Per ingrandire una parola enfatizzata usa **`fontBoost: 1.15`** (layout box cresce col testo) al posto di `transform: scale()` che invade i margini delle parole vicine.

## A5. Zero B-Roll Statici & Nauseating Continuous Panning `[P0 — Hard Fail]`
- **Vietato** inserire immagini statiche immobili come B-roll. Ogni visual off-camera deve vivere (`@start-end` video reale, `page:` scroll, `receipt:` con slow push + `mark` sweep, `card:` progressiva, `number:` counter, Ken Burns `3–5%`).
- **Vietato il panning continuo su scene cinematografiche 16:9 → 9:16**: per clip di film/serie/interviste statiche usa il preset `movie-locked-crop` (`auto-vertical-reframe`: zoom `1.00`, inquadratura bloccata per shot e **hard cut** sul cambio di scena o soggetto) in [[Layout-And-Reframe-Catalog]].

## A6. Zero Frame 0 Vuoto, Text-over-Text o Wipe Splicing `[P0 — Hard Fail]`
- **Frame 0** deve essere una composizione compiuta e leggibile (niente nero, niente titolo entrato al 15%).
- Controllare **tutti i frame di transizione** (`entry`, `settled`, `end-of-hold` + `transition-frames.jpg`): mai testo su testo a metà crossfade, mai titolo tagliato da un wipe (l'uscente esce prima del wipe; l'entrante entra dopo), mai bocca/mento coperti da caption o UI.

## A7. Determinismo Assoluto & Exact Stream Rate `[P0 — Hard Fail]`
- **Vietati** `Math.random()`, `Date.now()`, `new Date()`, `requestAnimationFrame()`, CSS `transition`/`animation` e classi Tailwind `animate-*`. Usare `random("seed-" + frame)` da `@remotion/random` e `useCurrentFrame()` / `useVideoConfig()`.
- **Vietato arrotondare NTSC**: usare il rate esatto (`30000/1001`, regola `TB-2` da `remotion-ffmpeg-skill`) invece di `29.97` per prevenire drift di sync su clip lunghe.
- **Vietato passare VFR o HDR/BT.2020 crudi in Remotion**: eseguire prima `scripts/conform_media.py` per ottenere un master **CFR SDR BT.709** deterministico.

## A8. Zero Exposure/WB Dentro le LUT & Zero Fatti Inventati `[P0 — Hard Fail]`
- **Ordine colore intoccabile**: mai cuocere correzioni di esposizione o bilanciamento del bianco dentro una LUT look ([[Color-And-Texture-Science]]).
- **Verità fattuale**: zero statistiche, testimonianze, nomi cliente o loghi inventati; i loghi terzi si usano solo da file ufficiali del brand.

## A9. Zero Audio Robotico, Silenzi Tutti Uguali o Boom/Hiss AI `[P1]`
- **Vietato** tagliare ogni singola pausa allo stesso millesimo (su talking-head/podcast lascia intatta **1 pausa naturale ogni 3–4** per evitare l'effetto mitragliatrice, [[Editorial-Story-Psychology]]).
- **Vietato** applicare `afftdn` quando il rumore di fondo della stanza è già `< -60 dB` (mangia le consonanti finali), oppure tagliare dentro vocali sostenute (taglia prima di consonanti dure `t, k, p, b`).
- **Vietati** whoosh boomy (`>50% <150 Hz`), tick taglienti (`>40% >6 kHz`), thock sintetici e tagli musicali fuori frase ([[Audio-And-Rhythm-Standards]]).

## A10. Zero "No Bugs = Good" `[P1]`
- Un video senza glitch ma piatto (`1` layout ripetuto, `>40%` spazio vuoto, nessun re-hook, zero dinamica) fallisce il [[Human-Feel-Scorecard]] (soglia minima `>= 88/100`).
