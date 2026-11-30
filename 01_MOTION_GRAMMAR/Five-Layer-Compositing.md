---
title: "Five-Layer Compositing — Stack Canonico a 5 Livelli"
type: motion-grammar
category: motion-grammar
status: active
tags: [videocraft, motion-grammar, compositing, 5-layer, remocn, grain]
updated: 2026-11-27
---

# Five-Layer Compositing (v2.0)

Ogni scena motion, grafica o `split`/`callout` deve possedere profondità reale tramite questo stack dal basso (`z=1`) verso l'alto (`z=5`), evitando fondi neri piatti e integrazioni sintetiche ([[Anti-Slop-Rules]], [[Color-And-Texture-Science]]).

```text
┌────────────────────────────────────────────────────────────────────┐
│ L5: Optical Texture (Film Grain 3–5% deterministico + Vignette + Halation) │ pointer-events: none
├────────────────────────────────────────────────────────────────────┤
│ L4: Color Grade (BT.709, Primary Exposure/WB -> Look LUT -> Trims) │ Coerenza fra sorgenti
├────────────────────────────────────────────────────────────────────┤
│ L3: Grafica, UI & Typography (Remocn / Captions / Receipt / Card)  │ Safe Box & 1 Accent Max
├────────────────────────────────────────────────────────────────────┤
│ L2: Media & Assets (Talking-Head, B-Roll Ken Burns, 3D Hero)       │ CFR, EYE_LINE 0.38
├────────────────────────────────────────────────────────────────────┤
│ L1: Background (Animated Mesh / Remocn @remocn/gsh --gl=angle)     │ Zero fondi piatti
└────────────────────────────────────────────────────────────────────┘
```

---

## Specifiche per Livello

### Layer 1 — Background & Ground (`--gl=angle`)
- Dark editorial default: base `#0B0B0D` / `#111318` con 2 radial gradient sfalsati in lento drift (`sin/cos` di `frame/fps`).
- Light clean default: `#F6F7FB` con griglia tecnica leggera (`opacity <= 0.04`).
- Se usi un `ground` WebGL2 di `Remocn` (`@remocn/gsh`), renderizza **obbligatoriamente** con `--gl=angle` (CLI) o `chromiumOptions: { gl: "angle" }`, altrimenti esce nero.

### Layer 2 — Media & Assets
- Ogni footage prima di entrare in Remotion passa da `scripts/conform_media.py` (**CFR SDR BT.709**, exact rate `TB-2`).
- B-roll mai statico (`1.00 -> 1.05` Ken Burns eased o `zoom`); soggetto principale `60–85%` del pannello.
- Se usato come sfondo di numeri/testi, applica scrim controllato (`rgba(11,11,13,0.45..0.55)`) per proteggere WCAG AA.

### Layer 3 — Grafica, UI & Typography
- Usa componenti verificati dal catalogo live `Remocn` (`https://remocn.dev/mcp`) o primitive HTML/SVG nitide.
- Rispetta la **Craft Rule di 1 solo accent color**; aggiunte proprie sempre in *sentence case*, zero glow halo, zero gradient text (`[[Typography-And-SafeZones]]`).
- Imposta `overflow: hidden` sui contenitori split/animati per evitare sforamenti durante transizioni di larghezza.
- In `ai-promo-video` / `remocn` tieni un `ReviewOverlay` (render-only) opzionale alla fine dell'albero per testare Safe Box e bounding box.

### Layer 4 — Color Grade
- Separa sempre primary exposure/WB dalla LUT creativa (`[[Color-And-Texture-Science]]`).
- Su video web compressi (`4:2:0`), pre-tratta con `hqdn3d=2:1.5:3:3,deband` prima del grade per non far esplodere banding e macroblocking.

### Layer 5 — Optical Texture (Grain, Vignette & Halation)
- **Film Grain deterministico**: `opacity: 0.03 – 0.05` (`overlay` / `soft-light`) mosso con hash primo deterministico su `frame` (`((frame * 17) % 97)`), mai `Math.random()`.
- **Vignette morbida**: solo per incorniciare (`transparent 58% -> rgba(0,0,0,0.36) 100%`) senza rendere buio il Frame 0.
- **Halation leggera** *(solo look cinema/promo)*: leggero bloom caldo (`opacity <= 0.08`, raggio morbido) esclusivamente su alte luci `> 85%` luminanza, mai attorno a testo UI piccolo.
