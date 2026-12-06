---
type: skill-reference
category: skills-references
status: canonical
tags:
  - videocraft
  - remotion
  - springs
  - easing
updated: 2026-11-27
---

# Spring Presets, Curves & 30fps / 60fps Scaling

Estratti numerici verificati da `remotion-best-practices`, `remocn` e `motion-video-kit`.

## 1. Curva Cubica Standard UI (Sostituta di `linear`)
```ts
import { Easing } from 'remotion';

// Entrata decisa con frenata serica (niente arresto secco, niente linear)
export const EDITORIAL_BEZIER = Easing.bezier(0.16, 1, 0.3, 1);

// Micro-dolly su B-roll / mappe / receipt
export const CAMERA_DRIFT_BEZIER = Easing.bezier(0.22, 1, 0.36, 1);
```

## 2. Spring Configurations Verificate
| Preset | Parametri Remotion `spring({ config })` | Caso d'Uso Tipico |
| :--- | :--- | :--- |
| **`CRITICAL_UI` (No-Bounce)** | `{ damping: 200 }` | Card editoriali, testi principali, pannelli dati seri (`remotion-skills`) |
| **`SNAPPY_RECEIPT`** | `{ damping: 22, stiffness: 220, mass: 0.9 }` | Comparsa receipt, highlight, punch-in rapidi talking-head |
| **`TACTILE_POP` (Micro Bounce)** | `{ damping: 14, stiffness: 260, mass: 0.8 }` | Badge num, pill piccole (`number:`), micro-cursor click |
| **`HEAVY_PANEL`** | `{ damping: 28, stiffness: 180, mass: 1.1 }` | Modali larghe `@remocn`, grafici a barre completi, split layout |

## 3. Regola Scala FPS (`30fps` ↔ `60fps`)
```ts
// Helper deterministico: definisci SEMPRE le pause e gli stagger in millisecondi o beat frame normalizzati a 30fps
export const framesAt = (ms: number, fps: number) => Math.round((ms / 1000) * fps);

// Esempio stagger 4 frame @ 30fps (= 133ms) -> automaticamente 8 frame @ 60fps:
const STAGGER_MS = 133;
const delay = index * framesAt(STAGGER_MS, fps);
```

## 4. Micro-Movimento Vitale `sin-wave` & `perceptual-scale`
```ts
// Evita frame congelati (tblend YAVG < 0.35) durante hold testuali:
const floatY = Math.sin((frame / fps) * 2.2) * 4; // +-4px respiro organico
const floatRot = Math.cos((frame / fps) * 1.5) * 0.35; // +-0.35 deg

// Per scaling logaritmico naturale senza accelerazione percepita a fine zoom:
// scale = interpolate(frame, [0, duration], [1.0, 1.35], { easing: EDITORIAL_BEZIER, output: 'perceptual-scale' })
```
