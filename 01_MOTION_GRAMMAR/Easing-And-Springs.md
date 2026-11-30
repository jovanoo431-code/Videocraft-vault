---
title: "Easing and Springs — Fisica del Movimento Deterministico"
type: motion-grammar
category: motion-grammar
status: active
tags: [videocraft, motion-grammar, easing, spring, bezier, remotion, remocn]
updated: 2026-11-27
---

# Easing and Springs (v2.0)

Il movimento cinematografico e UI di qualità umana nasce da inerzia fisica, separazione dei rig e asimmetria tra entrate e uscite (`[[Anti-Slop-Rules]]`, `[[Retention-Physics]]`).

---

## 1. Preset Matematici `spring(mass, stiffness, damping)`

| Preset | `mass` | `stiffness` | `damping` | Overshoot | Settle (`@30fps` / `@60fps`) | Uso |
|---|---:|---:|---:|---|---|---|
| **`Smooth Push`** | `1.0` | `180` | `200` | `0%` | `12–15f` / `24–30f` | Camera push, `split-receipt`, `Easing.spring({ damping: 200 })` |
| **`Snappy UI`** | `0.8` | `260` | `24` | `< 1%` | `9–11f` / `18–22f` | Righe `b-roll-card`, badge, cursor arrival, popover |
| **`Kinetic Callout`** | `0.7` | `320` | `18` | `~4%` | `10–12f` / `20–24f` | `kinetic-callout`, stat numbers, hero keyword slam |
| **`Hero Impact`** | `1.0` | `220` | `20` | `~3%` | `12–14f` / `24–28f` | Titolo hook, portal reveal, product hero card |
| **`Heavy Mechanical`** | `1.4` | `160` | `26` | `< 2%` | `15–18f` / `30–36f` | Pannelli grandi, device mockups, scomposizioni 3D |

---

## 2. Curve `cubic-bezier` Reali & Smootherstep

| Ruolo | Curva | Durata (`@30fps`) | Scopo |
|---|---|---:|---|
| **Entrata Decisa (`Expo Out`)** | `cubic-bezier(0.16, 1, 0.3, 1)` | `8–12 frame` | Arrivo veloce, decelerazione morbida per lettura immediata |
| **Entrata Morbida (`Quint Out`)** | `cubic-bezier(0.22, 1, 0.36, 1)` | `10–15 frame` | Sottotitoli, badge, secondari |
| **Uscita Accelerata (`Expo In`)** | `cubic-bezier(0.70, 0, 0.84, 0)` | `5–8 frame` | Elemento accelera via prima di wipe o cambio scena |
| **Camera / Zoom (`InOut`)** | `cubic-bezier(0.65, 0, 0.35, 1)` | `18–36 frame` | Zoom `b-roll-card`, pan mirati |
| **Anti-Pop (`Smootherstep`)** | $6t^5 - 15t^4 + 10t^3$ | `6–10 frame` | Sollevamenti 3D o maschere che altrimenti "scattano" al frame 1 |

---

## 3. Regole di Coreografia, Scala & Determinismo

1. **Multi-Property Entrances + `perceptual-scale`**: combina almeno `opacity` + `translate` (`24–48px`) + `scale` (`0.94 -> 1.00`, con `output: 'perceptual-scale'` e clamp `extrapolateLeft/Right: 'clamp'`).
2. **Stagger Timing**: applica ritardo progressivo di **`3–6 frame` @30fps** (`6–12f` @60fps) su figli, card e righe di elenco (`[[Five-Layer-Compositing]]`).
3. **Conto Frame Remocn (`30fps` vs `60fps`)**: la `Length` dichiarata su Remocn è in frame `@30fps` (es. `24f` = `0.8s`); quando componi a `60fps`, **raddoppia** `durationInFrames`, `from` e `timing`, ma lascia eventuali prop `delay` interne ai componenti secondo la loro specifica esatta.
4. **Separazione Rig Ambient vs Story (`ai-promo-video/motion-quality.md`)**:
   - **Mai** far scrivere allo stesso nodo sia l'animazione semantica del beat sia il movimento ambientale (`float`, `camera drift`), altrimenti si crea stop-start o salti di fase ai tagli.
   - Usa **nested rigs** (`<AmbientRig>` esterno continuo + `<BeatRig>` interno).
   - Quando una camera attraversa più beat con slancio continuo, usa una **timeline continua di velocità** (`continuousCameraPath`) invece di tante curve ease-in/ease-out spezzate.
5. **Seeded Micro-Motion (`sin-wave` & `@remotion/random`)**:
   ```tsx
   import { random } from "@remotion/random";
   const t = frame / fps;
   const floatY = Math.sin(t * Math.PI * 2 * 0.35) * 4; // 0.35 Hz, ±4px
   const jitter = (random(`grain-${frame}`) - 0.5) * 2;  // MAI Math.random()!
   ```
6. **Cursor blink & Terminal Scroll (`remocn`)**: cursore deterministico `Math.floor(frame / (fps / 2)) % 2 === 0`; terminal scroll a **step istantanei**, mai con spring/ease.
