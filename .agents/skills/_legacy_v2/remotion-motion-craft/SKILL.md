---
name: remotion-motion-craft
description: Executes Phase 2B deterministic Remotion motion graphics, Remocn studio components, 5-layer compositing, markEmphasis captions, sparse overlay rendering, and surgical patch verification via check-env.mjs, lint-rules.mjs, and verify-frames.mjs.
---

# Remotion Motion Craft *(Legacy v2.0 — Unificato in v4.0 in `engine/remotion/` + `clip-producer`)*

> [!NOTE] Percorso snello v4.0
> Tutte le clip condividono ora l'unico progetto `engine/remotion/` (`UniversalOverlay` pilotato da `style.json` + `--props`) orchestrato da `clip-producer`. Questa nota resta per riferimento agli script `check-env.mjs`, `lint-rules.mjs` e `verify-frames.mjs`.

Sintetizza il rigoroso **stack a 5 livelli**, i **preset Remocn (`@remocn`)**, la **captioning energetica `markEmphasis`** (`remotion-captioneer`), l'architettura deterministica **CFR / BT.709 / `--sparse`** (`remotion-ffmpeg-skill`) e le patch chirurgiche (`ai-promo-video`).

## Goal

Generare composizioni Remotion `1080×1920` broadcast-grade a **`0` AI-slop visivo**, perfettamente sincronizzate con l'audio e validate tramite `lint-rules.mjs` e `verify-frames.mjs` sui 3 beat frame (`entry`, `settled`, `end-of-hold`) prima della consegna a `critic-gauntlet`.

## Prerequisites

1. `edit-plan.md` e `style-tokens.json` approvati dall'utente e passati a `node scripts/lint_edit.mjs`.
2. Media video di base eventualmente presenti già conformati con:
   `python scripts/conform_media.py <input> --output <conformed.mp4>`
3. Environment verificato:
   `node .agents/skills/remotion-motion-craft/scripts/check-env.mjs`
4. Lettura dei riferimenti interni:
   - [craft-rules.md](./references/craft-rules.md)
   - [spring-presets.md](./references/spring-presets.md)
   - [caption-specs.md](./references/caption-specs.md)
   - Vault canonici: [[Anti-Slop-Rules]], [[Five-Layer-Compositing]], [[Easing-And-Springs]], [[Typography-And-SafeZones]]

## Workflow Step-by-Step

1. **Discovery Live dei Componenti Remocn (`935+` componenti):**
   - Prima di scrivere UI complesse da zero (browser frame, chart, cursori, card 3D, waveform), interroga l'endpoint MCP `https://remocn.dev/mcp` (o `https://remocn.dev/llms-components.txt`).
   - Installa solo i componenti necessari con `npx shadcn@latest add @remocn/<nome>` e rimuovi subito i props di test non usati.
   - Se usi shader WebGL `@remotion/gsh`, renderizza sempre con flag `--gl=angle`.
2. **Allinea Tempo & Frame Rate (`30fps` vs `60fps` + Rate Esatto `TB-2`):**
   - Usa esattamente l'`fps` di `style-tokens.json` (o la frazione esatta `30000/1001` dalla `conform_media.py`, **mai** `29.97` troncato).
   - Se passi da `30fps` a `60fps`, **raddoppia tutti gli offset di stagger, frame delay e `durationInFrames`**; gli effetti visivi `Math.sin(frame * omega)` scalano dividendo la pulsazione per `fps`.
3. **Costruisci lo Stack a 5 Livelli (`Five-Layer-Compositing`):**
   - **Layer 1 (Base):** Background solido o plate video conformato BT.709 + camera path continuo (`continuousCameraPath`).
   - **Layer 2 (Ambiente & Griglia):** Pattern geometrici, mappe o rig ambientali nidificati separati dalla storia.
   - **Layer 3 (UI / Card / Evidence):** Componenti `@remocn`, `receipt:`, `page:`, `card:` animati con stagger `3–6` frame (30fps) / `6–12` frame (60fps) e **1 solo accent color**.
   - **Layer 4 (Caption & Safe Zones):** `<Sequence>` condivisa con `BasicCaptions` e algoritmo `markEmphasis` (`stretchFactor: 1.8`, `loudFactor: 1.6`, `fontBoost: 1.15`, max `2` parole per segmento), sempre a `y <= 1480px` (`y = 880px` in `split`). **Centraggio X obbligatorio su ogni blocco (anche `1` sola parola):** container sempre a **`width: '100%'`** (`left: 0`, `1080px`) con **`textAlign: 'center'`**, `display: 'flex', flexDirection: 'column', alignItems: 'center'` (ed SVG `x={540}` con `textAnchor="middle"`). **Vietato** spostare l'asse con container asimmetrici come `left: 72, width: 816` (centro `480px`, decenta a sinistra le parole singole!): per proteggere la Right Rail (`x >= 920px`) usare invece **padding orizzontale simmetrico** (`paddingLeft: 164, paddingRight: 164` → box centrato su `x = 540px`, estensione massima `164..916px`, wrap pulito sopra `750px`).
   - **Layer 5 (Texture Finitoria):** `ovl_grain_35mm_fine` / polvere leggera (`opacity <= 0.08`, blend `soft-light`) per unire video reale e grafica sintetica.
4. **Motion Physics & Anti-Linearità:**
   - Usa sempre interpolazione multi-proprietà (es. `translateY` + `scale` + `opacity` insieme) con `spring({ frame, fps, config: ... })` o `Easing.bezier(0.16, 1, 0.3, 1)`.
   - Per il respiro nei blocchi statici usa micro-oscillazione **`sin-wave`** deterministica (`Math.sin((frame / fps) * freq)`).
   - Per il random usa esclusivamente **`random(seed)` da `@remotion/random`**, mai `Math.random()`.
   - Transizioni fra scene con `<TransitionSeries>` + `springTiming` e percezione scala `output: 'perceptual-scale'` dove disponibile.
5. **Ottimizzazione `--sparse` & Patch Chirurgiche:**
   - Quando aggiungi grafica Remotion sopra un lungo A-roll video, renderizza **solo gli intervalli effettivamente disegnati** (`--sparse` pattern di `remotion-ffmpeg-skill`, overlay alpha ProRes/WebM posizionato tramite FFmpeg `overlay` per mantenere bit-exact il footage originale).
   - Su correzioni dal Critic (`critic-ledger.md`), aggiorna solo `rangeStart..rangeEnd` + `replace_video_range` e verifica i frame di giunzione.
6. **Pre-Flight Obbligatorio (`lint-rules.mjs` + `verify-frames.mjs`):**
   - Esegui `node .agents/skills/remotion-motion-craft/scripts/lint-rules.mjs <src_dir>` (`0` errori richiesti).
   - Renderizza e ispeziona i frame **`entry`**, **`settled`** e **`end-of-hold`** con:
     `node .agents/skills/remotion-motion-craft/scripts/verify-frames.mjs <render.mp4> <project>/out/frames`
   - Ispeziona visivamente ogni JPG generato prima di consegnare a `critic-gauntlet`.

## Hard Constraints

- **Zero `Easing.linear`** su UI, card, camere o callout.
- **Zero `Math.random()` non-seeded** nei file React/Remotion (rompe il determinismo tra worker di render).
- **Zero glow halo neon**, **zero gradient text**, **zero ALL-CAPS decorativo** su titoli lunghi/frasi, **max 1 accent color** attivo.
- **Centraggio rigoroso sull'asse X per ogni caption (anche di `1` sola parola):** il container delle caption deve avere `width: '100%'` (`1080px`) e `textAlign: 'center'` (con padding simmetrico `>= 164px` dx/sx per tenere libera la Right Rail `x >= 920px` centrando esattamente a `x = 540px`); vietati container asimmetrici (`left: 72, width: 816` → `x_center = 480px`).
- **Zero skip del gate locale (`lint-rules.mjs` + `verify-frames.mjs`)** prima di invocare `critic-gauntlet`.

## Verification Gate

- [ ] `node .agents/skills/remotion-motion-craft/scripts/check-env.mjs` passa senza errori bloccanti.
- [ ] `node .agents/skills/remotion-motion-craft/scripts/lint-rules.mjs <src_dir>` restituisce exit code **`0`**.
- [ ] `node .agents/skills/remotion-motion-craft/scripts/verify-frames.mjs <out.mp4>` restituisce `failed: 0` ed estrae `opening`, `entry`, `settled`, `end-of-hold` e frame finale leggibili.
- [ ] Ogni blocco caption (incluse caption da **1 sola parola**) verificato centrato a `x = 540px` (`width: '100%'`, `textAlign: 'center'`) senza invadere la Right Rail (`x >= 920px`).
- [ ] Stream finale CFR (`avg_frame_rate == r_frame_rate`), `1080x1920`, BT.709, pronto per il Critic.
