---
title: "Layout and Reframe Catalog — 7 Layout Canonici 9:16"
type: motion-grammar
category: motion-grammar
status: active
tags: [videocraft, motion-grammar, layouts, reframe, speakframe, auto-vertical-reframe]
updated: 2026-11-27
---

# Layout and Reframe Catalog (`1080×1920`)

Ogni scena in `edit-plan.md` deve usare esclusivamente uno dei **7 layout canonici** seguenti, validati da `scripts/lint_edit.mjs` (che combina le regole di `video-short`, `video-editing-skill`, `auto-vertical-reframe`, `speakframe` e `remocn`).

---

## Matrice Rapida dei 7 Layout

| Layout ID | Uso Primario | Strategia Camera / Crop | `caption_y` | Durata Tipica |
|---|---|---|---|---|
| **`a-roll`** | Hook, tesi, chiusura umana | `1.0x`, `EYE_LINE 0.38`, volto centrato | `1400px` | `1.2s – 3.8s` |
| **`punch-115`** | Mascherare jump cut, enfasi frase | `1.15x` (`1.10x` YT), `EYE_LINE 0.38` fissa | `1400px` | `1.2s – 3.5s` |
| **`movie-locked-crop`** | Clip film/serie/cinematiche 16:9→9:16 | `camera_mode=locked`, zoom `1.00`, **hard cut** | `1440px` | `1.0s – 4.0s` |
| **`active-speaker-split`** | Podcast / stream 2–3 speaker | ASD audio+labiale (`speakframe`) -> split o switch | `880px` / `1400px` | `1.5s – 6.0s` |
| **`split-receipt`** | Fonti citate (tweet, articoli, dati) | Top `1080×880` (`960px` card) + Bottom speaker `1.2x` | `880px` | `3.0s – 8.0s` |
| **`b-roll-card`** | Demo clip, `page:` scroll, `card:` progressiva | Video `@start-end`, `zoom`, `page:`, `card:` | `1440px` / `880px` | `1.0s – 3.5s` max full |
| **`kinetic-callout`** | Statistiche `number:`, Remocn beats, CTA | Stack 5-Layer, `60–85%` Safe Box | `1440px` | `1.2s – 2.5s` |

---

## Specifiche Dettagliate

### 1. `a-roll` (Full-Screen Speaker)
- Crop `1080×1920` con `scale=lanczos,setsar=1`, `focus_x = 0.50`, occhi ancorati a `EYE_LINE = 0.36–0.38`.
- **Regola**: mai restare in `a-roll` fisso oltre `1.0s` all'apertura (`Retention-Physics`) né oltre `3.5–4.0s` senza punch-in o inserto.

### 2. `punch-115` (Jump-Cut Mask & Emphasis)
- Zoom `1.15x` (default `tight` 9:16; `1.10x` su `youtube`; cap `1.20x` per non sfocare 1080p).
- **Eye-Line Lock**: `y = min(max(0.38 * src_h * (1 - 1/zoom), 0), src_h - ch)`.
- **Trigger**: toggle `1.00x <-> 1.15x` su ogni taglio che rimuove `>= 1.0s`, oppure dopo `>= 2.5s` (`tight`) / `>= 4.0s` (`youtube`) sulla stessa inquadratura. Mai su cambio camera reale o card grafica.

### 3. `movie-locked-crop` *(da `auto-vertical-reframe` preset `movie`)*
- **Problema risolto**: un crop che segue continuamente un attore con panning digitale su una scena cinematografica appare amatoriale e nauseante.
- **Parametri tecnici (`auto_reframe.py`)**:
  - `camera_mode: "locked"`, `min_zoom: 1.00`, `max_zoom: 1.00`, `saliency: "off"`.
  - `min_subject_hold_frames: 36` (`~1.2–1.5s`), `switch_score_threshold: 1.45`.
  - Calcola il centro ottimale dello shot (YOLOv11 + MediaPipe face/pose), **blocca un crop statico per l'intero shot**, centra le title card e i campi larghi, ed esegue un **hard cut** netto sul cambio di inquadratura o cambio soggetto principale.

### 4. `active-speaker-split` *(da `speakframe` ASD)*
- **Problema risolto**: un podcast 16:9 a due o tre persone croppato al centro taglia via chi sta parlando.
- **Funzionamento**:
  1. Analisi audio + movimento labiale (**Active Speaker Detection**) su tracce facciali rilevate (S3FD/MediaPipe + encoder audio-visivo).
  2. **Modalità Split 50/50 Verticale**: Speaker A sopra (`y: 0..960`), Speaker B sotto (`y: 960..1920`), con **bordo o badge attivo sottile** (`colors.accent`, zero glow halo) solo sul parlante corrente, caption al seam (`y = 960` o `880`).
  3. **Modalità Dynamic Cut**: switch a tutto schermo sul volto con score ASD più alto, con hold minimo `>= 1.0s` (anti-ping-pong sulle micro-reazioni) e pre-lap J-cut `2–6 frame`.

### 5. `split-receipt` (Proof & Commentary Split)
- **Top (`1080×880`)**: Layer 1 mesh + screenshot reale `receipt:` largo `760–960px` (mai righe tagliate), slow push `1.00 -> 1.04` (`Smooth Push`) + sweep evidenziatore `mark X,Y,W,H` sulla riga esatta citata.
- **Bottom (`1080×1040`)**: speaker `1.2x` centrato al `42%` del pannello inferiore (`y ≈ 1317px`).
- **Caption**: esattamente sul seam (`y = 880`). Può restare `4–8s` in commentary perché la presenza umana è continua.

### 6. `b-roll-card` (Clip Dinamica, Web Scroll `page:` o Lista `card:`)
- **Video Clip**: `path @start-end [fit|fill] [zoom X,Y,W>X,Y,W] [hold]`. Mai clip con caption altrui già bruciate; usa `hold` finale invece di loop brevi. **Max `3.5s` consecutivi** in full-screen sui talking-head.
- **`page:`**: capture web `1080px` wide che scorre verticalmente lungo una sezione completa (`cubic-bezier(0.65,0,0.35,1)`).
- **`card:`**: `card: Titolo ; Riga 1 ; Riga 2` con `Snappy UI` stagger `4 frame`. Se la scena seguente ripete le righe precedenti aggiungendone una nuova, **animano solo le nuove righe**.

### 7. `kinetic-callout` (`number:`, Remocn Beats & Hero CTA)
- Full-screen `1080×1920` sul **5-Layer Stack**. Soggetto `60–85%` della Safe Box.
- Include contatori `number: 88% ; label` (`tabular-nums`), statement tipografici sentence-case o componenti `Remocn` verificati (`shadcn add @remocn/<name>`). Durata `1.2–2.5s`, entrata multi-proprietà + uscita `Expo In` prima del taglio successivo.
