---
type: skill-reference
category: skills-references
status: canonical
tags:
  - videocraft
  - remotion
  - remocn
  - craft-rules
updated: 2026-11-27
---

# Remocn & Antigravity Craft Rules (`@remocn` + Determinismo)

Riferimento operativo estratto da `_upstream/remocn`, `_upstream/motion-video-kit` e `_upstream/remotion-ffmpeg-skill`.

## 1. Disciplina Visiva Remocn (Craft Bar Obbligatorio)
1. **Un solo accent color:** sfondo neutro + surface card + inchiostro testo + **1** accento cromatico (`#F59E0B`, `#DC2626`, `#10B981`, `#3B82F6`, ecc.). Mai arcobaleni o gradienti decorativi tra due accenti saturi.
2. **Niente glow halo:** proibiti `boxShadow` o `textShadow` colorati diffusi intorno a badge, card o testi (`0 0 24px rgba(accent, 0.6)` = **AI-slop**). Se serve separazione sul background scuro usa `border: 1px solid rgba(255,255,255,0.08)` o un'ombra scura neutra `0 16px 40px rgba(0,0,0,0.45)`.
3. **Niente gradient text:** vietato `backgroundImage: 'linear-gradient(...)'` con `backgroundClip: 'text'` e `color: 'transparent'`. Usa inchiostro pieno ad alto contrasto (`>= 4.5:1`).
4. **Tipografia in Sentence Case & `tabular-nums`:** usa Maiuscolo/Minuscolo naturale. Mai `textTransform: 'uppercase'` su frasi o titoli superiori a `3` parole (consentito solo per micro-eyebrow/etichette dati tipo `SOURCE` o `Q4 2025` con `letterSpacing: '0.08em'`). Numeri e contatori **sempre** con `fontVariantNumeric: 'tabular-nums'`.
5. **Catalogo Live MCP (`https://remocn.dev/mcp`):** interroga sempre i componenti pronti (`@remocn/<nome>`) prima di improvvisare widget grezzi; passa `--gl=angle` se presenti shader `@remotion/gsh`.

## 2. Determinismo Frame-by-Frame (`remotion-ffmpeg-skill` + `@remotion/random`)
- **Zero `Math.random()`:** usa `import { random } from 'remotion'` (o `@remotion/random`) passando sempre una stringa seed deterministica (`random(\`particle-\${index}\`)`).
- **Rate Esatto `TB-2`:** per sorgenti `29.97` NTSC usa la frazione esatta `{ num: 30000, den: 1001 }` in composizioni derivate o conforma a monte con `conform_media.py`.
- **Ambient vs Story Rigs (`ai-promo-video`):** tieni sfondi, griglie, particelle e grain su animazioni continue basate su `frame / fps` (`sin-wave`), indipendenti dalle transizioni delle scene narrative (`<TransitionSeries>`), per evitare tagli bruschi dello sfondo tra scene.

## 3. Regola dei 3 Beat Frame (`scene-reviewer`)
Ogni scena animata deve superare l'ispezione di 3 momenti:
- **`entry` (~20% durata scena):** visibile ingresso progressivo con stagger (`3–6f` @ 30fps, `6–12f` @ 60fps).
- **`settled` (~50%):** composizione bilanciata dentro safe zone (`x <= 920px` area dx, `y: 180..1480px`), nessuna sovrapposizione testi.
- **`end-of-hold` (~88%):** ancora viva tramite `sin-wave` micro-motion o leggero camera push, zero svanimento prematuro in schermo vuoto.
