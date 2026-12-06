---
type: skill-reference
category: skills-references
status: canonical
tags:
  - videocraft
  - remotion
  - captions
  - mark-emphasis
updated: 2026-11-27
---

# Caption Specs & `markEmphasis` Energy Algorithm

Specifiche estratte da `_upstream/remotion-captioneer`, `_upstream/remotion-skills` (`display-captions.md`) e `_upstream/video-short`.

## 1. Algoritmo `markEmphasis` (Niente Rimbalzo Uniforme Parola-per-Parola)
Non evidenziare o ingrandire **ogni** parola allo stesso modo. Applica l'enfasi solo sulle parole davvero allungate dal parlante o pronunciate con picco energetico vocale (`remotion-captioneer`):

| Parametro | Valore Canonico | Significato Operativo |
| :--- | :---: | :--- |
| **`stretchFactor`** | `1.8` | La parola dura almeno `1.8×` la durata media delle parole del segmento |
| **`minStretchedMs`** | `350` | Durata minima assoluta della parola per triggerare enfasi temporale |
| **`loudFactor`** | `1.6` | Energia RMS parola `>= 1.6×` la media locale del segmento |
| **`minLoudEnergy`** | `0.05` | Soglia minima per ignorare sillabe rumorose in pause quasi mute |
| **`maxPerSegment`** | `2` | Massimo **2 parole enfatizzate** per ogni blocco caption |
| **`fontBoost`** | `1.15` | Incremento ottico `fontSize * 1.15` (o peso tipografico/colore accent) anziché `transform: scale()` grezzo che altera interlinea |

## 2. Posizionamento Safe Zone (`1080×1920`)
| Layout (`edit-plan.md`) | `caption_y` Target | Max Sforo Inferiore | Regole Visive |
| :--- | :---: | :---: | :--- |
| `a-roll` / `punch` | `1360 – 1420 px` | `<= 1480 px` | Max `2` righe contemporanee (`<= 4–6` parole per riga) |
| `split` (50/50) | **`880 px`** | fascia cerniera `840–940 px` | Centrata sullo stacco orizzontale; mai sopra gli occhi |
| `b-roll` / `motion` | `1400 – 1440 px` | `<= 1480 px` | Contrasto garantito da pill `#141820/85%` o stroke scuro netto (0 neon halo) |

## 3. Montaggio in `<Sequence>` Unica (`BasicCaptions`)
Tieni la traccia `BasicCaptions` dentro un componente dedicatocon `<Sequence from={0}>` che riceve l'array time-coded `captions` (o `createTikTokStyleCaptions` con paginazione ~`1200ms`) in modo che i tagli fra clip video sottostanti non interrompano o resettino il ritmo di lettura.

## 4. Centraggio Assoluto Asse X (Anche Caption a Singola Parola)
- Il container caption deve sempre coprire l'intera larghezza del canvas **`width: '100%'`** (`left: 0`, `1080px`) con **`textAlign: 'center'`**, `display: 'flex', flexDirection: 'column', alignItems: 'center'` (e su `<svg>` usare `viewBox="0 0 1080 ..."` con `<text x={540} textAnchor="middle">`).
- **Mai usare box spostati/asimmetrici** come `left: 72, width: 816` (`x_center = 480px`): spostano le parole brevi o singole (es. `CONNECT`) di `60px` a sinistra del baricentro visivo.
- Per rispettare la Right Rail TikTok/Reels (`x >= 920px`) mantenendo il centro a **`x = 540px`**, applicare padding simmetrico **`paddingLeft: 164, paddingRight: 164`** (box testuale effettivo `164..916px`, larghezza utile `752px`, wrap automatico per righe più lunghe).
