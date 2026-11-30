---
title: "Ref-004 — Cinematic Studio Product Launch (5-Layer & Remocn, 30.0s)"
type: reference-deconstruction
category: references
status: active
ref_id: "Ref-004"
archetype: "product-launch"
format: "1080x1920@60fps"
duration_s: 30.0
fps_exact: "60/1"
platform: "Instagram Reels / LinkedIn / TikTok"
asl_sec: 2.14
first_change_sec: 0.8
lufs_integrated: -14.2
true_peak_dbtp: -1.3
bpm: 120
bpm_estimated: 120
palette_accent: "#2563EB"
hook_type: "payoff-first"
energy: "high"
tags: [videocraft, reference, product-launch, remotion, remocn, 5-layer, back-timing]
updated: 2026-11-27
---

# `Ref-004` — Cinematic Studio Product Launch (`120 BPM` Back-Timed, `30.0s`)

Riferimento modello per video promo SaaS / app / prodotto tech costruiti con **Remotion + Remocn + 5-Layer Compositing**. Applica i principi di `motion-video-kit` (28 launch films), `Remocn` (1 accent color, zero glow halo, zero gradient text, `--gl=angle`) e `ai-promo-video` (separazione ambient/story rig, `continuousCameraPath`, cursore con compressione su click).

## Scheda Tecnica Misurata

- **Durata / Risoluzione / FPS**: `30.0 s` (`1800 frame`) · `1080×1920` · `60 fps` CFR BT.709
- **Numero Beat / ASL**: `14 composizioni` · **`ASL = 2.14 s`** (range `1.4 s – 3.2 s`)
- **BPM / Musica**: `120 BPM` (`0.50 s/beat` = `30 frame/beat` @60fps), **back-timed** in un pezzo continuo: button ending atterra al frame esatto `28.50 s` (`1710f`) con `1.5 s` di ring-out naturale
- **Loudness (`ebur128`)**: `I: -14.2 LUFS` · `LRA: 4.1 LU` · `True Peak: -1.3 dBTP` · Musica sola a `-29 LUFS` sotto SFX meccanici/UI chirurgici
- **Frozen-Time (`YAVG < 0.35`)**: `0.2 s` su `30.0 s` (zero hold immobili `> 0.45s`)

---

## 1. Hook (`0.0s–3.0s`), Mute-Test & 5-Layer Stack

- **Frame 0 (`0.0s`)**: Prodotto/UI hero già aperto al `75%` della Safe Box (`y: 280..1360`), su Layer 1 `@remocn/gsh` animated ground (`--gl=angle`) + Layer 5 grain `4%`; titolo pulito in *sentence case* `#FFFFFF` solido (zero glow halo, zero gradient text).
- **Primo Cambio Visivo (`0.8s`)**: Il cursore o una selezione chiave innesca un cambio di stato immediato (*Causa → Effetto*).
- **Mute-Test**: Un viewer muto legge in `3s` cos'è il prodotto, vede l'interfaccia reale fare un'azione concreta e coglie l'unico colore accento (`#2563EB`) che segnala il risultato finale.

---

## 2. Deconstruction Timestamp-per-Timestamp

| # | Time (`s`) | Dur (`s`) | Layout | Visual, Scale & Safe Zone | Motion / Spring / Rig | Audio & SFX Esatto (Livelli in Banda) | Funzione Retention |
|---|---|---|---|---|---|---|---|
| 01 | `0.0–1.5` | `1.5s` | `kinetic-callout` | Shell prodotto `75%` Safe Box su Layer 1 ground (`#0B0B0D` + `#2563EB` soft orb); headline `76px` *sentence case* | Frame 0 completo; `<AmbientRig>` drift `sin-wave` continuo, zero pop iniziale | `120 BPM` back-timed parte al frame 0 (`40ms` cosine in); VO/risposta chiara | Payoff immediato + Mute-Test |
| 02 | `1.5–3.0` | `1.5s` | `b-roll-card` | **Foreground Fly-Through**: parola chiave o frame UI scala verso camera rivelando il pannello successivo già sotto | `Hero Impact` (`1.0/220/20`) su `scale` (`perceptual-scale`) + directional blur `4f` | `sfx_air_whoosh_soft_220ms.wav` (`+2.5 dB` in-band, HP `180Hz`) | Transizione senza frame vuoti |
| 03 | `3.0–5.5` | `2.5s` | `b-roll-card` | **Selection → Expansion**: riga selezionata dal cursore (`x: 100..900`) si espande al `78%` della Safe Box | Cursore muove con `Expo Out`, comprime `0.90x` al click, pulsa `1` cerchio `#2563EB` | `sfx_mouse_click_clean.wav` (`+1.0 dB` in-band) al millisecondo esatto del click | Causa → Effetto visibile |
| 04 | `5.5–8.0` | `2.5s` | `b-roll-card` | **Materializing Result**: prima entra la cornice card (`1px` border `#FFFFFF24`), poi `3` righe di output reale | `Snappy UI` (`0.8/260/24`) con **stagger `4f` (`@30fps` = `8f @60fps`)** | `sfx_ui_tick_soft.wav` ×3 (`0/+1 dB`, cluster `<0.15s` attenuati `×0.6`) | Costruzione gerarchica leggibile |
| 05 | `8.0–10.5` | `2.5s` | `kinetic-callout` | **Persistent Rails**: due assi verticali restano fissi mentre cambia il testo del confronto *Prima → Dopo* | Testo uscente esce in `6f` (`Expo In`) **prima** che entri il testo nuovo (`Expo Out`) | `sfx_mechanical_detent.wav` (`+7.5 dB` hero move) sul cambio stato | **Re-Hook #1 (8.0s)**: zero wipe splicing |
| 06 | `10.5–13.5` | `3.0s` | `b-roll-card` | Screen capture reale ad alta risoluzione dentro mockup angolato in prospettiva coerente | **`continuousCameraPath`**: camera scivola in diagonale senza mai azzerare la velocità | Musica continua su griglia `0.5s` (`120 BPM`), zero tagli audio artificiali | Prova prodotto reale (no login/loading) |
| 07 | `13.5–15.5` | `2.0s` | `kinetic-callout` | `number: 3.4x ; più veloce del flusso manuale` (`tabular-nums`, `168px`, `#FFFFFF` + `#2563EB`) | `Kinetic Callout` (`0.7/320/18`) + micro-respiro `SinWaveBreath` | `sfx_sub_knock_hp35_lp500.wav` (`+8 dB` hero) sul numero pieno | Dato quantitativo ad alto contrasto |
| 08 | `15.5–18.5` | `3.0s` | `b-roll-card` | Card stack di `3` schermate reali (mobile + desktop crop su campo singolo leggibile) | `Heavy Mechanical` (`1.4/160/26`) con `overflow: hidden` sui bordi | `sfx_card_slide_soft.wav` (`+3.0 dB` in-band, LP `7kHz`) | Mostra versatilità senza affollare |
| 09 | `18.5–21.0` | `2.5s` | `split-receipt` | Top: badge verifica/test reale (`860px`); Bottom: metrica `0 errori` / status `"Ready"` coerente col numero | Stato cambia solo *dopo* fine conteggio (mai label contraddittoria!) | `sfx_confirm_chime_soft.wav` (accordato in tonalità alla traccia, `+3.5 dB`) | **Re-Hook #2 (18.5s)**: chiusura proof |
| 10 | `21.0–24.0` | `3.0s` | `b-roll-card` | **Wall → One Actor**: griglia di `9` mini-card converge al centro in `1` bottone/flusso hero | Smootherstep anti-pop all'avvio convergenza; il solo attore centrale resta nitido | `sfx_air_whoosh_soft_220ms.wav` morbido (`<= +0.5 LU` short-term) | Semplifica prima del climax |
| 11 | `24.0–26.5` | `2.5s` | `kinetic-callout` | Bottone/CTA animato che produce lo stato finale (`"Live"`) | Anticipazione (`0.96x` per `4f`) -> espansione (`1.04x -> 1.00x`) | `sfx_mechanical_lock.wav` (`+8.5 dB` hero) sul blocco finale | Climax funzionale del prodotto |
| 12 | `26.5–28.5` | `2.0s` | `kinetic-callout` | **Logo-as-Portal**: marchio ufficiale (SVG originale, mai ridisegnato da AI) si centra con respiro | `Smooth Push` (`damping: 200`), zero glow halo attorno al logo | Build finale della traccia verso la battuta risolutiva di `28.50s` | Transizione pulita verso end-card |
| 13 | `28.5–30.0` | `1.5s` | `kinetic-callout` | End-card CTA chiara (`URL` + azione singola `4` parole in *sentence case*, `>= 4.5:1`) | Push continuo `1.00 -> 1.03` (zero `frozen-time`!) | **Button ending `120 BPM` atterra a `28.50s`** + coda naturale fino a `30.00s` | Chiusura da studio senza fade bruschi |

---

## 3. Meccanismi Trasferibili

1. **Rig Ambient + Beat Separati**: il ground `@remocn/gsh` e la micro-deriva continuano senza scatti attraverso tutti i 14 beat.
2. **Una Sola Famiglia SFX + Hero Exempt**: i tick restano a `0/+1 dB` in-band, mentre i `3` eventi chiave (Shot 05, 07, 11) salgono a `+8 dB` in-band per bucare gli speaker del telefono.
3. **Back-Timing Matematico a `120 BPM`**: tagli solo a multipli di `0.5s` (`1.5, 3.0, 5.5, 8.0, 10.5, 13.5, 15.5, 18.5, 21.0, 24.0, 26.5, 28.5`), così musica e grafica respirano insieme senza splices artificiali.

---

## 4. Perché NON Sembra AI

- **Craft discipline (`Remocn`)**: un solo accento `#2563EB`, zero gradient text, zero glow neon, zero badge `"100% AI"` posticci.
- **Ogni movimento ha una causa**: il cursore clicca un pulsante vero e *poi* il pannello risponde; nessuna card si limita a fluttuare nel vuoto.
- **UI reale leggibile su smartphone**: zoom mirati su un campo alla volta invece di incollare un intero schermo desktop 16:9 minuscolo dentro un 9:16.
