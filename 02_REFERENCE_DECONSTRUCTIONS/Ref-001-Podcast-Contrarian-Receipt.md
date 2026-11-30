---
title: "Ref-001 — Podcast Contrarian Hook + Active-Speaker & Split-Receipt (38.0s)"
type: reference-deconstruction
category: references
status: active
ref_id: "Ref-001"
archetype: "podcast-clip"
format: "1080x1920@30fps"
duration_s: 38.0
fps_exact: "30/1"
platform: "TikTok / Reels / Shorts"
asl_sec: 2.71
first_change_sec: 0.8
lufs_integrated: -14.1
true_peak_dbtp: -1.4
bpm: 92
bpm_estimated: 92
palette_accent: "#F59E0B"
hook_type: "contrarian"
energy: "medium-high"
tags: [videocraft, reference, podcast, clipping, active-speaker, receipt]
updated: 2026-11-27
---

# `Ref-001` — Podcast Clipping: Hook Contrarian + Active Speaker + Receipt (`38.0s`)

Riferimento modello per clipping di podcast/interviste 16:9 convertiti in `1080×1920`. Dimostra come evitare l'effetto "faccia fissa tagliata al centro" grazie a **J-cut da 4 frame**, **active-speaker switching**, **pausa naturale preservata prima del twist** e **`split-receipt` probatorio**. Vedi [[Layout-And-Reframe-Catalog]] e [[Editorial-Story-Psychology]].

## Scheda Tecnica Misurata

- **Durata / Risoluzione / FPS**: `38.0 s` (`1140 frame`) · `1080×1920` · `30 fps` CFR BT.709
- **Numero Shot / ASL**: `14 shot` · **`ASL = 2.71 s`** (range `0.8 s – 5.2 s`)
- **Presenza Speaker**: `34.2 s / 38.0 s` (**`90.0%`**, inclusi gli split)
- **BPM / Struttura Musicale**: `92 BPM` warm low-pulse bass + Rhodes (ducked `-7 dB`, `0.3s` attack / `0.5s` release)
- **Loudness (`ebur128`)**: `I: -14.1 LUFS` · `LRA: 5.4 LU` · `True Peak: -1.4 dBTP`
- **Frozen-Time (`YAVG < 0.35`)**: `0.3 s` su `38.0 s`

---

## 1. Hook (`0.0s–3.0s`), Mute-Test & Re-Hooks

- **Frame 0 (`0.0s`)**: Ospite in `a-roll` (`EYE_LINE 0.38`) con mano alzata a metà gesto reale; headline in alto *sentence case* dentro Safe Box (`y = 240`, `78px`, testo pieno `#FFFFFF` senza glow né gradient): *"Il 90% dei montaggi fallisce sul suono, non sul video"*.
- **Primo Cambio Visivo (`0.8s`)**: Switch immediato su `active-speaker-split` (Host che reagisce incredulo in alto, Ospite sotto) esattamente sulla parola `"suono"`.
- **Open Loop**: *"Te lo dimostro in 30 secondi con un test che puoi fare col telefono muto."*
- **Re-Hooks**: `11.5 s` (ingresso `split-receipt` con studio/dati evidenziati) e `23.2 s` (`kinetic-callout` sul numero reale `-14 LUFS` vs `-9 LUFS` distorto).

---

## 2. Deconstruction Timestamp-per-Timestamp

| # | Time (`s`) | Dur (`s`) | Layout | Visual, Scale & Safe Zone | Motion / Spring / Curve | Audio, J/L-Cut & SFX Esatto | Funzione Retention |
|---|---|---|---|---|---|---|---|
| 01 | `0.0–0.8` | `0.8s` | `a-roll` | Ospite `1.0x`, `EYE_LINE 0.38`, hook pill `y=240` (`x: 90..900`), cap `y=1400` (`60px`, 1 accent `#F59E0B` su `"suono"`) | Frame 0 già formato; micro-drift `sin-wave` `±3px` | Voce `-14 LUFS`, `8ms` head pad; bed `92 BPM` entra con `40ms` cosine a `-21 LUFS` | Hook contrarian + Mute-Test |
| 02 | `0.8–2.5` | `1.7s` | `active-speaker-split` | Top (`0..960`): Host `1.1x`; Bottom (`960..1920`): Ospite `1.1x`; bordo attivo `#F59E0B` `3px` su Ospite; cap `y=960` | Hard cut eye-locked; `Snappy UI` (`0.8/260/24`) solo sul badge speaker attivo | Micro-fade `8ms`; nessuna musica pesante sul parlato iniziale | Visual change `<1.0s` + mostra reazione a due |
| 03 | `2.5–4.1` | `1.6s` | `punch-115` | Ospite solo `1.15x` (`EYE_LINE 0.38`); enfasi `fontBoost 1.15` su `"muto"` | Toggle `1.0x -> 1.15x` dopo taglio di `1.1s` di esitazione ("uhm") | `sfx_ui_soft_pop.wav` (`+1.0 dB` in-band) sul cambio focale | Maschera jump cut + fissa la promessa |
| 04 | `4.1–5.5` | `1.4s` | `a-roll` | Host inquadrato `1.0x` (`J-cut` anticipa la domanda di `4 frame` = `0.13s` prima del taglio video!) | Hard cut pulito guidato da ASD (`speakframe` score Host > 0.85) | **J-Cut `4f`**: voce Host entra a `3.97s` sotto il sorriso dell'Ospite | Crea botta-e-risposta naturale |
| 05 | `5.5–8.2` | `2.7s` | `punch-115` | Ospite `1.15x` con **pausa naturale di `0.42s` lasciata intatta** tra `"Aspetta"` e `"guarda questo"` | Slow push leggero `1.15 -> 1.18` (`Smooth Push` `damping: 200`) | Respiro finale conservato (zero taglio mitragliatrice); bed `-21 LUFS` | Tension-build umano prima della prova |
| 06 | `8.2–11.5` | `3.3s` | `b-roll-card` | Full `1080×1920` (entro limite `3.5s`!): clip screen-record waveform `zoom .5,.5,.9>.4,.45,.52` | Zoom `cubic-bezier(0.65,0,0.35,1)`, `L-cut` voce ospite continua `0.3s` sopra | `sfx_air_whoosh_soft_220ms.wav` (`+2.5 dB` in-band, HP `180Hz`) | Dimostra visivamente l'errore di clipping |
| 07 | `11.5–16.7` | `5.2s` | `split-receipt` | Top (`0..880`): articolo/spec loudness `880px` wide; Bottom (`880..1920`): Ospite `1.2x` (`42%` panel); cap `y=880` | Slow push `1.00 -> 1.04` + highlight sweep `mark .08,.56,.82,.12` in `#F59E0B` (`Expo Out 10f`) | `sfx_marker_brush_soft.wav` (`+1.8 dB` in-band, LP `6.5kHz`) sulla riga marcata | **Re-Hook #1**: prova documentale + volto visibile |
| 08 | `16.7–19.4` | `2.7s` | `a-roll` | Ospite `1.0x`, gesto aperto | Hard cut post-uscita card (nessun testo sovrapposto mid-cut) | Taglio prima della consonante `"P"` (`PRE_ROLL 0.10s`) | Ripristina contatto visivo diretto |
| 09 | `19.4–23.2` | `3.8s` | `active-speaker-split` | Ritorno 50/50 mentre Host interrompe con obiezione breve (`"Ma tutti spingono il volume..."`) | **J-cut `3f`** sull'obiezione Host; `hold >= 1.2s` anti-ping-pong | Micro-fade `12ms` fra i due canali separati | Mantiene conflitto dialettico |
| 10 | `23.2–25.4` | `2.2s` | `kinetic-callout` | 5-Layer stack (`#0B0B0D` mesh + grain 4%): `number: -14 LUFS ; target streaming senza pompa` | `Kinetic Callout` (`0.7/320/18`) su `-14`, `tabular-nums`, exit `Expo In` ultimi `6f` | `sfx_mechanical_thock_100ms.wav` (`+8 dB` hero move, peak `<= -3 dBFS`) | **Re-Hook #2**: dato numerico secco e memorabile |
| 11 | `25.4–28.6` | `3.2s` | `punch-115` | Ospite `1.15x` che spiega il trucco finale del limiter `-2 dBTP` | `Snappy UI` pill tecnico in alto (`y=260`) con stagger `4f` | `sfx_ui_soft_pop.wav` (`+0.8 dB`, stessa famiglia dello shot 03) | Chiude la spiegazione tecnica |
| 12 | `28.6–32.0` | `3.4s` | `split-receipt` | Top: confronto waveform Prima/Dopo (`zoom 1.0 -> 1.04`); Bottom: Host che annuisce | **L-cut `0.35s`** voce Ospite mentre appare il consenso dell'Host | Bed risale leggermente a `-17 LUFS` (release `0.5s`) | Validazione sociale interna al video |
| 13 | `32.0–36.1` | `4.1s` | `a-roll` | Ospite `1.0x` diretto in camera per il take-away dell'open loop | Slow push continuo `1.00 -> 1.05` (`Smooth Push`) | Pausa `0.28s` prima dell'ultima frase lasciata intatta | Chiusura circolare sulla promessa `0–3s` |
| 14 | `36.1–38.0` | `1.9s` | `kinetic-callout` | End-card minimale su mesh: testo 4 parole + handle (1 accent `#F59E0B`), zero glow | `Smooth Push` 3% continuo (`1.00 -> 1.03`), zero frame congelati | **Button ending `92 BPM`** risolto a `36.5s` + ring-out controllato fino a `38.0s` | CTA chiara anche a volume muto |

---

## 3. Meccanismi Trasferibili

1. **Asincronia `J-Cut 3–4f` / `L-Cut 0.3s`**: impedisce l'effetto slideshow rigido nei podcast multi-cam.
2. **Pausa Conservata Pre-Payoff (Shot 05 & Shot 13)**: mantenere `0.28–0.42s` di respiro prima della frase forte crea autorità reale anziché fretta artificiale.
3. **Active-Speaker con Hold Minimo `1.2s`**: evita il rimbalzo epilettico tra volti ad ogni `"sì/uh-huh"`.

---

## 4. Perché NON Sembra AI

- **Pausa umana non rasata a zero**: l'editor lascia respirare la reazione dell'Host (Shot 04 e 12) e conserva `1 pausa su 4`.
- **Enfasi acustica parsimoniosa**: al massimo 1–2 parole per blocco ricevono `fontBoost: 1.15` o `#F59E0B` (`markEmphasis`), nessuna pioggia di emoji o testo arcobaleno.
- **Tipografia disciplinata (`Remocn Craft`)**: *sentence case*, nessun glow halo attorno ai titoli, nessun fondo nero piatto.
- **Cut invisibili sul parlato**: tagli spostati sui confini consonantici con micro-fade `8–12ms` senza click né tagli dentro le vocali.
