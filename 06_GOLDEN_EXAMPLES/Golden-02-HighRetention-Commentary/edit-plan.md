---
type: golden-edit-plan
category: golden-examples
status: golden
style: faceless-commentary
tags:
  - videocraft
  - golden-example
  - faceless
  - commentary
  - motion-graphics
updated: 2026-11-27
---

# Golden-02 — High-Retention Faceless Commentary (36.0s)

**Stile:** `faceless-commentary` | **Durata:** `36.0s @ 30fps CFR` | **Target Audio:** `-14.0 LUFS`, `<= -1.0 dBTP`, micro-fade `4ms`
**Riferimenti:** [[Ref-002-Faceless-Commentary-Essay]] · [`style-tokens.json`](./style-tokens.json) · [[Five-Layer-Compositing]] · [[Easing-And-Springs]]

---

## Timeline Eseguibile (Contigua a `0.1s` — Zero Frame Morti)

| Start | End | Durata | Tipo | Visual & Framing | Motion / Transizione | Audio / SFX | Funzione Retention |
| :---: | :---: | :---: | :--- | :--- | :--- | :--- | :--- |
| `0.0` | `0.9` | `0.9s` | `motion` | Sfondo carta scura `#12100E`, headline domanda secca + documento sfocato Layer 1 | Stagger entrata testo `4f` (`bezier 0.16,1,0.3,1`), `ovl_paper_subtle_matte` `0.04` | Voce narrante `-14 LUFS`, letto `mus_cinematic_ambient_96` a `-22 LUFS` | **Hook Enigma (Mute-Test)** |
| `0.9` | `3.4` | `2.5s` | `b-roll` | `page:` documento ufficiale 3D tilt, pennarello rettangolare `#DC2626` evidenzia frase | Micro-rotazione camera `-2deg -> +1deg` + sweep highlighter spring | `sfx_ui_click_01` + attrito carta morbido `-16dB` | **Cambio <1s & Evidenza Visiva** |
| `3.4` | `6.6` | `3.2s` | `motion` | Grafico a barre a 3 colonne (`#DC2626` solo sulla colonna anomala, zero gradient text) | Stagger `4f` tra barre (`damping:26, stiffness:200`), numeri `tabular-nums` | `sfx_whoosh_airy_01` a `3.33s` (`-2f`) + click su picco barra 3 | **Esca Dati / Proof Point 1** |
| `6.6` | `10.0` | `3.4s` | `b-roll` | Clip archivio de-saturata conformata BT.709 + overlay `date: 2019` mono | Ken Burns lento `1.00 -> 1.07` + `sin-wave` micro-floating su tag anno | Ducking musica `-7dB`, parlato continuo, fade `4ms` | **Contesto Storico Dinamico** |
| `10.0` | `13.5` | `3.5s` | `motion` | Mappa vettoriale semplificata con rotta animata tra 2 nodi (Layer 3 + 4 caption `y=1420`) | Tracciato `strokeDashoffset` su curva cubica + camera zoom `1.05x` | `sfx_riser_sub_08s` (`9.2 → 10.0s`) + click nodo arrivo | **Visualizzazione Causa-Effetto** |
| `13.5` | `16.8` | `3.3s` | `card` | Twist card "`card: Il dettaglio nascosto`" ribalta la tesi iniziale in `#1E1B18` + `#DC2626` | Flip/slide z-axis netto in `8f` (`spring damping:26`), zero halo glow | `sfx_hit_deep_01` (`-13.5dB`) a `13.5s`, micro-pausa voce `0.3s` | **Re-Hook Twist (Meta Video)** |
| `16.8` | `20.2` | `3.4s` | `b-roll` | `receipt:` screenshot bilancio/articolo con zoom progressivo su margine annotato | Zoom progressivo `1.00 -> 1.08` + highlight progressivo `#DC2626` | `sfx_whoosh_airy_01` a `16.73s` (`-2f`) | **Prova Secondaria / Conferma** |
| `20.2` | `24.0` | `3.8s` | `motion` | Timeline verticale a 3 nodi comparativi + caption selettive `markEmphasis` (`<= 2` parole) | `continuousCameraPath` verticale morbido tra nodo 1, 2 e 3 | `sfx_ui_click_01` su nodi 2 e 3 (`-17dB`) | **Sintesi Sequenziale Rapida** |
| `24.0` | `27.5` | `3.5s` | `b-roll` | B-roll macro dinamico con drift leggero + overlay callout `number: $4.2M` | Push ottico `1.01 -> 1.06` + parallax leggero su testo foreground | Taglio audio su consonante `-1f`, crossfade `6ms` | **Escalation Impatto Reale** |
| `27.5` | `31.8` | `4.3s` | `motion` | Schema sintesi 2 colonne: "Cosa appare" vs "Cosa accade" su griglia Layer 2 | Stagger colonna dx `6f` dopo colonna sx (`damping:26`), nessuna parola ferma >1s | Voce asciutta, respiro naturale `0.35s` a `29.4s` | **Risoluzione Intellettuale** |
| `31.8` | `36.0` | `4.2s` | `motion` | End card minimal integrata (`ovl_grain_35mm_fine` `0.05`) con domanda aperta finale | Rilascio camera dolce `1.05 -> 1.00`, zero cut brusco | `mus_cinematic_ambient_96` `ring_out` naturale `2.0s` (`34.0 → 36.0s`), `<= -1.0 dBTP` | **Payoff & Ring-Out per Commenti** |

---

## Metriche Verificate da `lint_edit.mjs`

- **Durata totale:** `36.0s` (contigua da `0.0s`)
- **Primo cambio visivo:** `0.9s` (`<= 1.0s`)
- **ASL medio:** `36.0s / 11 blocchi = 3.27s` (Zero static B-roll, animazione esplicita su ogni blocco)
- **Accent color:** `#DC2626` unico su sfondo `#12100E` e surface `#1E1B18`
