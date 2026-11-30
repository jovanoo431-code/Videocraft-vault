---
title: "Typography, Safe Zones & Acoustic Emphasis (1080×1920)"
type: motion-grammar
category: motion-grammar
status: active
tags: [videocraft, motion-grammar, typography, safe-zones, captions, emphasis]
updated: 2026-11-27
---

# Typography, Safe Zones & Acoustic Emphasis (v2.0)

Specifica pixel-exact per `1080×1920` (TikTok, Instagram Reels, YouTube Shorts) combinata con le Craft Rules di `Remocn` e l'algoritmo di enfasi acustica di `remotion-captioneer` (`src/components/emphasis.ts`, `src/emphasis.ts`).

---

## 1. Mappa Pixel-Exact Safe Zones (`1080×1920`)

```text
  x=0       64                                     900      1080
y=0 ┌────────────────────────────────────────────────────────┐
    │  TOP EXCLUSION (y: 0–200px) — Notch, Search, Tab Bar   │
200 ├─┌──────────────────────────────────────────────┐───────┤
    │ │                                              │       │
    │ │           UNIVERSAL SAFE BOX                 │       │
    │ │       x: 64..900px  |  y: 200..1460px        │       │
    │ │                                              │       │
760 │ │  • Eye line speaker: y ≈ 730px (38%)         ├─────┐ │
    │ │  • Split seam (receipt/card): y = 880px      │ R   │ │
    │ │  • Caption a-roll / punch: y = 1400px        │ I   │ │ RIGHT RAIL
    │ │  • Caption b-roll-card: y = 1440px           │ G   │ │ x: 920..1080
    │ │  • Mouth clearance: >= 120px sotto labbra    │ H   │ │ y: 760..1520
1460├─┴──────────────────────────────────────────────┴─────┘─┤
    │  BOTTOM EXCLUSION (y: 1480–1920px) — Caption/Audio/Nav │
1920└────────────────────────────────────────────────────────┘
```

### Tabella Piattaforme & Coordinate
| Zona / Parametro | Valore Pixel (`1080×1920`) | Note Critiche |
|---|---|---|
| **Margine Sicuro Sinistro / Destro (basso)** | `x >= 64px` / `x <= 900px` | Lascia libero `920..1080px` per icone Like/Comment/Share |
| **Centraggio Assoluto X Caption (Anche 1 Parola)** | **`x_center = 540px`** (`width: 100%`, `textAlign: center`) | Mai usare box asimmetrici spostati (es. `left: 72, width: 816` che sposta il centro a `480px`). Proteggere la Right Rail `>= 920px` tramite **padding simmetrico `>= 164px` sx/dx** (`164..916px`, max `752px`, wrap sopra `750px`) |
| **Top Exclusion (TikTok/Reels/Shorts)** | `y: 0 – 200px` | Mai mettere headline hook o prima riga card qui |
| **Bottom Exclusion** | `y: 1480 – 1920px` | Zona coperta da descrizione, nome account e audio bar |
| **Area Top `split` (`split-receipt`)** | `1080 × 880px` (`y: 0..880px`) | Card larga `760–960px` centrata, padding top dentro Safe Box se possibile |
| **`caption_y` Canonica** | `a-roll/punch-115`: `1400` · `split`: `880` · `b-roll`: `1440` | Controlla sempre su `opening.jpg` e `contact_sheet.jpg` che **non copra bocca o mento** |

---

## 2. Gerarchia Tipografica & Remocn Craft Rules

Usa al massimo **1 pairing tipografico** (1 Sans geometrica/umanistica + opzionale 1 Mono per numeri/codice) e **1 solo accent color**:

| Ruolo | Peso | Dimensione (`1080×1920`) | Stile (`Remocn Craft`) |
|---|---|---:|---|
| **`Ftitle`** | `700–800` | `72 – 108px` (Hook `20–30%` > body) | **Sentence case**, tracking default (`-0.02em` max), colore solido `ink` (niente gradient text né glow halo) |
| **`Fbody`** | `500–600` | `42 – 56px` | Line-height `1.22`, elevazione sottile `1px` su card |
| **`Fnum`** | `800` | `120 – 190px` | `font-variant-numeric: tabular-nums` obbligatorio su tutti i contatori |
| **`Fcap`** | `600–800` | `56 – 64px` | Chunk `3–4 parole` (`18–26 char`, max `32`), contrasto `>= 4.5:1` (pill `#0B0B0DD9` o stroke `8%` + shadow morbida) |

---

## 3. Enfasi Acustica Selettiva (`markEmphasis` da `remotion-captioneer`)

Invece di animare ogni parola allo stesso modo (slop meccanico), evidenzia **solo le parole davvero "succose"** (max **`1–2` per frase/segmento**) guidate da durata temporale ed energia audio:

| Trigger (`remotion-captioneer`) | Soglia Numerica | Significato Editoriale |
|---|---|---|
| **`stretched`** | `wordDuration >= max(350 ms, 1.8 × medianDuration)` | Parola rallentata o caricata emotivamente dallo speaker |
| **`loud`** | `wordAudioEnergy >= 1.6 × medianEnergy` (con floor `>= 0.05`) | Picco vocale su parola chiave / enfasi naturale |
| **`caps` / `manual`** | `ALL-CAPS` da trascrizione o `## Emphasis` esplicito | Nome proprio, numero chiave, termine tecnico |
| **Cap per segmento (`maxPerSegment`)** | **`<= 2` parole** | Vince la durata maggiore se i candidati superano il limite |

### Regola CSS Critica (`fontBoost: 1.15`)
- Quando evidenzi una parola con scala (`emphasisStyle: "scale"`), **NON usare `transform: scale(1.15)`** sul solo span: dipinge fuori dal bounding box e mangia gli spazi fra parole vicine!
- Usa **`fontBoost: 1.15`** (moltiplicatore diretto su `fontSize`) oppure cambio colore puro sull'unico accent color (`colors.accent`), così il layout ricalcola naturalmente i margini laterali.
- **Integrità `BasicCaptions`**: tieni `<Video>` e `<BasicCaptions>` dentro lo **stesso** `<Sequence>` / `<TransitionSeries.Sequence>` con `trimBefore`, `durationInFrames` e `playbackRate` sul parent comune.
