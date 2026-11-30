---
title: "Color and Texture Science — Conform BT.709, Lab Matching & Texture Ottica"
type: motion-grammar
category: motion-grammar
status: active
tags: [videocraft, motion-grammar, color, bt709, lab-histogram, lut, grain]
updated: 2026-11-27
---

# Color and Texture Science (v2.0)

Principi operativi di conformità spazio colore, shot-matching scientifico e texture ottica sintetizzati da `unofficial-davinci-mcp` (`skills/color-looks.md`), `remotion-ffmpeg-skill` e `ffmpeg-skill`.

---

## 1. Conform Obbligatorio: VFR / HDR / BT.2020 → CFR SDR BT.709

Prima che una clip entri in Remotion, in color matching o in compositing 5-layer:
1. Esegui `python scripts/conform_media.py <input>` (non distruttivo: produce `<stem>_conformed.mp4` + JSON).
2. **VFR → CFR con Rate Esatto (`TB-2`)**: i video smartphone sono quasi sempre Variable Frame Rate (`avg_frame_rate != r_frame_rate`). Il conform fissa il frame grid esatto (`30000/1001`, `30`, `60`) eliminando il drift di audio-sync e caption.
3. **HDR / HLG / PQ (`bt2020`) → SDR `bt709`**: applica tone-mapping SDR esplicito e tagga tutti i metadati `-color_primaries bt709 -color_trc bt709 -colorspace bt709` (`yuv420p`) affinché il girato iPhone non risulti slavatissimo né troppo saturo.

---

## 2. La Regola d'Oro della Catena Colore (`unofficial-davinci-mcp`)

> **Esposizione e Bilanciamento del Bianco PRIMA; Look LUT DOPO. Mai cuocere esposizione o WB dentro una Look LUT.**

Ordine fisso sui nodi DaVinci Resolve / adjustment layers Premiere-AE / filtri FFmpeg:
```text
[0. Pre-Prep web 4:2:0] -> [1. Primary Exposure & White Balance] -> [2. Creative Look LUT (33-pt .cube)] -> [3. Final Trims & Skin Check]
```
- Se il sorgente è **web-compressed (4:2:0 / H.264 scaricato)**, le ombre sono povere di dati: prima di applicare qualsiasi contrasto o LUT fai un passaggio leggero di pulizia:
  ```bash
  ffmpeg -i src.mp4 -vf "hqdn3d=2:1.5:3:3,deband" -c:v prores_ks -profile:v 3 -c:a pcm_s16le prepped.mov
  ```
- **Una sola Timeline LUT** per stile uniforme (talking-head coerente / montage); **`color_match` per-clip** solo per riconciliare camere o luci differenti.

---

## 3. `lab_histogram` vs `reinhard` & Gate Numerici di Accettazione

| Metodo (`color_match`) | `strength` Consigliata | Comportamento | Quando Usarlo |
|---|---:|---|---|
| **`lab_hist` (CIE Lab Histogram)** | **`0.50 – 0.65`** *(default `0.55–0.70`)* | Trasferisce anche forma della curva di contrasto e tinta ombre/alte luci | Teal & Orange, look cinema forti, match tra camere molto diverse |
| **`reinhard` (Mean / Std)** | **`0.35 – 0.55`** | Spostamento dolce di tono/esposizione senza stravolgere il rolloff | Golden hour, pastel/airy, skin delicata |
| **`chroma="preserve"`** | `0.40 – 0.60` | Adotta luminanza e contrasto dal riferimento ma lascia i colori reali della clip | **Obbligatorio su footage web compresso** per non amplificare chiazze `4:2:0` |

### Acceptance Checklist Numerica (`quality` report)
Un grade o match è **accettabile SOLO se**:
- `contrast_L_std >= 0.8 × reference`
- `mean_chroma >= 0.6 × source` (salvo look monocromatici intenzionali)
- `black_point_L` e `white_point_L` entro `±8 L*` dal riferimento (per look *bright & clean*: nero reale `< 8 L*` allo `0.5°` percentile, bianchi `> 93 L*` al `99.5°` percentile)
- **`noise_amplification` (`shadow_ratio` / `overall_ratio`) `<= 1.5`**: sopra `1.5–1.6` il grade sta fabbricando rumore digitale/macroblocking → **RIFIUTA**, riduci `strength`, abbassa il lift ombre o applica temporal NR prima del nodo LUT.

---

## 4. Bright-and-Clean Trap & Skin-Tone Tripwire

- **Bright & Clean ≠ Desaturato**: i look commerciali luminosi non tolgono saturazione globale; sono **bilanciati al bianco e contrastati**. Le dominanti si rimuovono **shiftando** il bilanciamento del bianco con peso sulla luminanza (`~75%` nelle alte luci -> `~40%` nelle ombre), mai comprimendo tutta la chroma.
- **Skin-Tone Tripwire (Controllo Finale Obbligatorio)**: dopo ogni LUT o matching controlla un frame con volto a **risoluzione 100%** (i thumbnail nascondono il mottling). Verifica sulla linea pelle (vettorscopio / occhio) che gli incarnati non virino verso **verde malato, giallo-senape o magenta**.

---

## 5. Optical Texture: Film Grain & Halation Leggera

- **Film Grain (`3–5%`)**: utile come ultimo livello (`Layer 5`) su gradienti lisci per spezzare il banding 8-bit e dare coesione ottica tra B-roll diversi; mai usare grana pesante su clip compresse a basso bitrate (`< 3 Mbps`) che distrugge il codec di TikTok/Reels.
- **Halation Leggera**: un alone caldo estremamente contenuto (raggio `8–16px`, `opacity 0.04–0.08`) riservato ai soli picchi specular `> 85%` in `Ref-004` / look filmici (`Kodak Vision3`), rigorosamente assente intorno a testo UI e caption piccole.
