---
type: golden-edit-plan
category: golden-examples
status: golden
style: stylized-beat
tags:
  - videocraft
  - golden-example
  - beat-sync
  - stylized-edit
  - pacing
updated: 2026-11-27
---

# Golden-03 — Beat-Synced Stylized Edit (26.0s @ 60fps)

**Stile:** `stylized-beat` | **Durata:** `26.0s @ 60fps CFR` | **Target Audio:** `-14.0 LUFS`, `<= -1.0 dBTP`, pre-cut `-2f` (`-33ms`), densità intro `3 cut / 8 bar` -> drop `12 cut / 8 bar`
**Riferimenti:** [[Ref-003-HyperPaced-Stylized-BeatEdit]] · [`style-tokens.json`](./style-tokens.json) · [[Audio-And-Rhythm-Standards]] · [[Retention-Physics]]

---

## Timeline Eseguibile (Contigua a `0.1s`)

| Start | End | Durata | Tipo | Visual & Framing | Motion / Transizione | Audio / SFX | Funzione Retention |
| :---: | :---: | :---: | :--- | :--- | :--- | :--- | :--- |
| `0.0` | `0.9` | `0.9s` | `motion` | Frame apertura freddo: soggetto scontornato su surface `#111614` + testo anchor `#10B981` | Entrata spring secca (`damping:20, stiffness:280, mass:0.8`), zero neon halo | Impatto intro + voce `-14 LUFS`, respiro beat | **Hook Mute-Test Istantaneo** |
| `0.9` | `3.8` | `2.9s` | `a-roll` | Sequenza intro ariosa (`2` shot larghi locked per creare contrasto prima del drop) | Cut percettivo `-2f` (`0.87s`) sul downbeat, push ottico lento `1.00 -> 1.05` | Musica in intro (`-21 LUFS`, nessuna saturazione basse) | **Cambio <1s & Contrasto Ritmico** |
| `3.8` | `6.8` | `3.0s` | `b-roll` | `card:` preview setup/workflow con overlay UI minimal sentence-case | Wipe maschera orizzontale su beat, zero `Math.random()` | `sfx_whoosh_airy_01` picco a `3.77s` (`-2f`) + click UI | **Build-Up Pre-Riser** |
| `6.8` | `7.7` | `0.9s` | `motion` | Zoom tunnel su dettaglio macro chiave con micro-oscillazione `sin-wave` | Accelerazione `bezier(0.16, 1, 0.3, 1)` verso blackout di `2f` pre-drop | `sfx_riser_sub_08s` (`6.85 → 7.70s`), crescendo `-15dB` | **Riser Tensione Pre-Drop** |
| `7.7` | `9.2` | `1.5s` | `b-roll` | Drop Hit 1: clip azione match-cut geometrico centrato su regola terzi (`1.05x`) | Taglio `-2f` (`7.67s`) + micro-punch scale `1.08 -> 1.00` in `8f` | `sfx_hit_deep_01` (`-13.5dB`) + kick musicale pieno | **Drop Impact #1 (Accelerazione)** |
| `9.2` | `10.6` | `1.4s` | `b-roll` | Drop Hit 2: inserto `number: 0.48s` con `JetBrains Mono tabular-nums` | Whip pan match su asse X con motion blur controllato, zero gradient text | Taglio percettivo `-2f` sul rullante (`9.17s`), fade `4ms` | **Beat Cut Velocità Alta #2** |
| `10.6` | `12.1` | `1.5s` | `punch` | Drop Hit 3: close-up reazione espressiva (`eye_line: 0.38`) | Snap punch `1.12x` (`spring damping:20`), zero drift continuo | `sfx_ui_click_01` sul picco vocale + ducking `-6.5dB` | **Ancoraggio Umano nel Drop** |
| `12.1` | `13.6` | `1.5s` | `b-roll` | Drop Hit 4: dettagli multi-angolazione con taglio su azione (`lab_histogram 0.55`) | Match cut rotazionale `1.00 -> 1.06` (`bezier 0.16,1,0.3,1`) | `sfx_whoosh_airy_01` a `12.07s` (`-2f`) | **Drop Sequence Momentum #4** |
| `13.6` | `16.4` | `2.8s` | `split` | Break respiro metà video: split comparativo "prima vs dopo", caption `y=880` | Allargamento quadro netto su downbeat frase (`bar 9`), freeze visivo bandito (`sin-wave` vivo) | Pausa musicale strumentale (`lowpass` leggero 4 bar), voce chiara | **Re-Hook Contrastivo (Decompressione)** |
| `16.4` | `18.8` | `2.4s` | `b-roll` | Mini-montaggio 2 shot (`1.2s + 1.2s`) sincronizzati ai transienti cassa/rullante | Cut `-2f` su ogni transiente, transition slide morbida | `sfx_ui_click_01` + `sfx_whoosh_airy_01`, crossfade `4ms` | **Riaccelerazione Secondo Picco** |
| `18.8` | `22.2` | `3.4s` | `motion` | Breakdown grafico Layer 2+3 con diagramma flusso 3 step `#10B981` | Stagger `6f` (60fps = `100ms`) tra nodi, caption `markEmphasis` max 2 parole | Ducking musicale `-6.5dB` (`0.3s/0.5s`) per intelligibilità | **Trasferimento Valore / Metodo** |
| `22.2` | `26.0` | `3.8s` | `a-roll` | Ritorno pulito + callback visivo su `number: 0.48s`, chiusura nitida con ovl grana `0.04` | Exit ordinata UI prima del button finale | Back-timing `button_ending`: colpo musicale esatto a `25.6s` + `0.25s` tail pulita, `<= -1.0 dBTP` | **Payoff & Button Ending Asciutto** |

---

## Metriche Verificate da `lint_edit.mjs`

- **Durata totale:** `26.0s` (contigua da `0.0s`)
- **Primo cambio visivo:** `0.9s` (`<= 1.0s`)
- **Pre-cut espliciti (`-2f`):** applicati su ogni downbeat di drop
- **Zero overload:** max `1` accento `#10B981`, alternanza densità intro `2.9s` -> drop `1.4s` -> decompressione `2.8s`
