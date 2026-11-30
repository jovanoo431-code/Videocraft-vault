---
type: golden-edit-plan
category: golden-examples
status: golden
style: product-launch
tags:
  - videocraft
  - golden-example
  - product-launch
  - remotion
  - five-layer
updated: 2026-11-27
---

# Golden-04 — Studio Product Launch 5-Layer Motion (28.0s @ 60fps)

**Stile:** `product-launch` | **Durata:** `28.0s @ 60fps CFR` | **Target Audio:** `-14.0 LUFS`, `<= -1.0 dBTP`, stack 5 livelli Remotion + `@remocn` senza glow halo
**Riferimenti:** [[Ref-004-Cinematic-Product-Launch]] · [`style-tokens.json`](./style-tokens.json) · [[Five-Layer-Compositing]] · [[Easing-And-Springs]]

---

## Timeline Eseguibile (Contigua a `0.1s` — Multi-Property Spring + Scene-Reviewer 3-Frame)

| Start | End | Durata | Tipo | Visual & Framing | Motion / Transizione | Audio / SFX | Funzione Retention |
| :---: | :---: | :---: | :--- | :--- | :--- | :--- | :--- |
| `0.0` | `0.8` | `0.8s` | `motion` | Layer 1 `#0A0C10` + Layer 2 grid sottile + headline prodotto 5 parole sentence-case | Entrata immediata da scala `0.96 -> 1.00` + `translateY` (`bezier 0.16,1,0.3,1`), zero black-in | `sfx_hit_deep_01` morbido (`-14dB`) + voce `-14 LUFS` | **Hook Valore (Mute-Test 0.0s)** |
| `0.8` | `3.6` | `2.8s` | `motion` | Layer 3 UI card `#121722` con `@remocn` mockup finestra e singolo accent `#3B82F6` | Multi-property `spring({damping: 200})` su scala/Y/opacità + drift `sin-wave` continuo | `sfx_ui_click_01` (`-16dB`) su stagger finestra (`8f`) | **Cambio <1s & Demo Tangibile** |
| `3.6` | `7.2` | `3.6s` | `motion` | Focus zoom su micro-flusso interattivo: cursore sintetico clicca azione chiave `#3B82F6` | `continuousCameraPath` su UI canvas (`1.00 -> 1.38`), `TransitionSeries` `springTiming` | `sfx_whoosh_airy_01` picco `-2f` (`3.57s`) + click conferma | **Prova Meccanismo (Show Don't Tell)** |
| `7.2` | `10.8` | `3.6s` | `motion` | Cambio scena laterale: confronto tempo processo `number: 42m -> 90s` (`tabular-nums`) | Counter animato con `Easing.bezier(0.16, 1, 0.3, 1)` + barra progresso solida | `sfx_ui_click_01` su arrivo valore `90s` | **Quantificazione Risultato** |
| `10.8` | `14.6` | `3.8s` | `split` | Layer 3 split card: codice pulito sopra / preview live render sotto, caption `y=880` | Stagger righe evidenziate ogni `4f` (`66ms` @ 60fps), zero gradient text / zero ALL-CAPS | `sfx_riser_sub_08s` (`10.0 → 10.8s`) + ducking `-7.5dB` | **Re-Hook Tecnico (Metà Clip)** |
| `14.6` | `18.4` | `3.8s` | `motion` | Layer 3 stacked notification cards (`3` card) entrano sequenziali con ombra neutra scura | Ambient background continuo + foreground spring sfalsati di `6f`, 0 glow halo | `sfx_ui_click_01` morbido su ciascuna delle 3 card (`-17dB`) | **Velocità Esecuzione & Flessibilità** |
| `18.4` | `22.2` | `3.8s` | `motion` | Panoramic `continuousCameraPath` che rivela l'architettura modulare completa (4 blocchi) | Zoom out morbido `1.28 -> 1.00` + `sin-wave` micro-parallax fra Layer 2 e Layer 3 | Musica sale leggermente a `-18 LUFS` tra frasi vocali | **Visione d'Insieme Architettura** |
| `22.2` | `25.4` | `3.2s` | `card` | `card:` riepilogo benefici 3 righe asciutte (`<= 5` parole per riga) dentro safe zone | Entrata compatta in `12f`, caption `BasicCaptions` con `markEmphasis` (`fontBoost: 1.15`) | `sfx_whoosh_airy_01` a `22.17s` (`-2f`), fade cut `4ms` | **Sintesi Pre-Chiusura** |
| `25.4` | `28.0` | `2.6s` | `motion` | Lockup finale marchio su `#0A0C10` + URL breve, Layer 5 `ovl_grain_35mm_fine` (`0.05`) | Assestamento spring critico + hold vivo `sin-wave` `0.8%`, `render --sparse` safe | `mus_cinematic_ambient_96` `button_ending` / `ring_out` pulito fino a `28.0s`, `<= -1.0 dBTP` | **Lockup Finale & CTA Pulita** |

---

## Metriche Verificate da `lint_edit.mjs`

- **Durata totale:** `28.0s` (contigua da `0.0s`)
- **Primo cambio visivo:** `0.8s` (`<= 1.0s`)
- **Stack compositing:** 5 livelli completi, zero `Math.random()`, zero easing lineare, solo `#3B82F6` come accent color
- **Ispezione 3-Frame prevista:** `entry` / `settled` / `end-of-hold` su tutte e 9 le scene
