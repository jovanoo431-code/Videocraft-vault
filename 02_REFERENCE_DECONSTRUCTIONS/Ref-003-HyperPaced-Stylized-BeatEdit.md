---
title: "Ref-003 — Hyper-Paced Stylized Beat-Edit (-2 Frame Pre-Cut, 24.0s)"
type: reference-deconstruction
category: references
status: active
ref_id: "Ref-003"
archetype: "stylized-beat"
format: "1080x1920@60fps"
duration_s: 24.0
fps_exact: "60/1"
platform: "TikTok / Reels / Shorts"
asl_sec: 0.96
first_change_sec: 1.8
lufs_integrated: -13.9
true_peak_dbtp: -1.2
bpm: 132
bpm_estimated: 132
palette_accent: "#EF4444"
hook_type: "visual-impact"
energy: "explosive"
tags: [videocraft, reference, beat-edit, stylized, pre-cut, speed-ramp, 60fps]
updated: 2026-11-27
---

# `Ref-003` — Hyper-Paced Stylized Beat-Edit (`132 BPM`, `24.0s`)

Riferimento modello per montaggi ritmati ad alta energia (gaming, anime, action, car/sport, montage stilizzati `1080×1920 @ 60fps`). Applica alla lettera il playbook di `unofficial-davinci-mcp` (`beat-cutting.md` & `music-editing.md`): **curva di densità Intro → Build → Drop**, **pre-cut percettivi `-1/-2 frame` sul beat**, **`movie-locked-crop`** contro il pan nauseante, **`0.25s` pre-sting gap** prima del button ending.

## Scheda Tecnica Misurata

- **Durata / Risoluzione / FPS**: `24.0 s` (`1440 frame`) · `1080×1920` · `60 fps` CFR BT.709
- **Numero Shot / ASL**: `25 shot` · **`ASL = 0.96 s`** (Intro `2.0s`, Build `1.1s`, Drop **`0.45–0.68s`**)
- **BPM / Struttura Musicale**: `132 BPM` (`0.455 s/beat`, `~27.3 frame/beat` @60fps — spazio sufficiente per ogni beat!)
- **Loudness (`ebur128`)**: `I: -13.9 LUFS` · `LRA: 4.8 LU` · `True Peak: -1.2 dBTP`
- **Frozen-Time (`YAVG < 0.35`)**: `0.0 s` su `24.0 s`

---

## 1. Curva di Densità Musicale (`132 BPM` · 1 Bar = `1.82s`)

```text
0.0–3.6s  [INTRO / HOOK]      2 shot  (~1.8s/shot)  -> 2-3 shot per 8 bar equivalenti (spazio per leggere contesto)
3.6–10.9s [VERSE / PRE-DROP]  6 shot  (~1.2s/shot)  -> Accelerazione graduale + speed ramps
10.9–11.2s [AIR GAP]          0.27s silenziato/filtrato (HP sweep 40->350Hz + micro vuoto 16f)
11.2–22.0s [DROP / CHORUS]   15 shot  (~0.68s/shot) -> Tagli su beat/half-beat con PRE-CUT -2 FRAME
22.0–24.0s [OUTRO / BUTTON]   2 shot  (~1.0s/shot)  -> Decelerazione + button ending risolto a 22.8s
```

---

## 2. Deconstruction Timestamp-per-Timestamp (Momenti Chiave & Pre-Cut)

| # | Time (`s`) | Dur (`s`) | Layout | Visual, Scale & Framing | Motion / Speed / Pre-Cut | Audio & SFX Esatto | Funzione Retention |
|---|---|---|---|---|---|---|---|
| 01 | `0.0–1.8` | `1.8s` | `movie-locked-crop` | Campo largo d'impatto (`1.00x`), soggetto centrato `70%` Safe Box; micro-titolo Hook `y=260` (1 accent `#EF4444`) | Frame 0 nitido (zero fade-in da nero!); speed `1.0x -> 0.5x` morbido | Intro filtrata (`HP 320Hz` + `-2.5 dB` sotto il drop); `sfx_riser_subtle_1.5s.wav` | Hook visivo + spazio per capire la posta |
| 02 | `1.8–3.6` | `1.8s` | `kinetic-callout` | Testo statement `sentence case` con `3` frame di impact shake (`±3px` decadente, zero glow) | **Pre-cut `-2f` (`@60fps`: `33ms` prima del beat `1.82s`)** sul movimento entrante | `sfx_sub_punch_soft.wav` (`+6 dB`, `LP 180Hz`) atterra sul beat esatto | Prepara la salita di tensione |
| 03–05 | `3.6–7.3` | `1.2s` cad. | `movie-locked-crop` | 3 inquadrature azione bloccate per shot (`camera_mode=locked`, zero panning laterale) | **Action-Cut on Beat**: movimento iniziato in shot 03 finisce nello shot 04; taglia `-2f` prima | Batteria entra filtrata gradualmente; `sfx_whip_clean_160ms.wav` (`+2.5 dB`) sui 2 match-cut | Coerenza eye-trace nonostante l'alta velocità |
| 06–08 | `7.3–10.9` | `1.2s` cad. | `b-roll-card` | Speed-ramp sequenziali `300% -> 40%` (`cubic-bezier(0.65,0,0.35,1)`) sul picco di ogni azione | Accelerazione prima dell'apice, slow-mo esattamente sul colpo | Build musicale con `HP sweep 40Hz->350Hz` progressivo (`motion-video-kit` drop prep) | **Build-up** fisico prima della pausa d'aria |
| 09 | `10.9–11.2` | `0.3s` | `kinetic-callout` | Micro-flash tipografico o respiro scuro contrastato (`18 frame` a `60fps`) | `Hero Impact` compressione prima del drop (`scale 1.0 -> 0.96`) | **Pre-Sting Air Gap (`0.27 s`)** (`-18 dB` dip post-compressore) per caricare l'esplosione | Contrasto silenzio→impatto (Re-Hook) |
| 10–17 | `11.2–16.6` | `0.68s` cad. | `movie-locked-crop` | 8 tagli ultra-puliti su ogni beat (`0.45s`/`0.91s`), ogni shot con direzione moto alternata (`L->R`, `R->L`) | **Pre-cut `-2 frame` su tutti gli shot in movimento** + `2 frame` motion blur di camera (non per coprire errori!) | **DROP PIENO** a `-13.9 LUFS`; sub hit sul downbeat `11.2s` (`+8 dB` in banda, `-2 dBTP` limiter) | Scarica dopaminergica sincronizzata al frame |
| 18–23 | `16.6–22.0` | `0.90s` cad. | `b-roll-card` | 6 shot match-cut (colore/forma ricorrente, **1 solo accent `#EF4444`** sugli overlay grafici) | Mix match-cut geometrici e action-cut a metà frase musicale | Snare fills naturali della traccia guidano i micro-stacchi (zero SFX ridondanti sopra rullate) | Mantiene densità senza rumore caotico |
| 24 | `22.0–22.8` | `0.8s` | `a-roll` / hero close-up | Primo piano finale di reazione o risultato (decelerazione visiva improvvisa) | Slow-mo `0.4x` che fa atterrare l'occhio | Taglio musica preciso sul pre-button (`0.15s` aria) | Decelerazione fisiologica prima della chiusura |
| 25 | `22.8–24.0` | `1.2s` | `kinetic-callout` | End-card minimale (`1.2s` CTA / Loop visual collegato a Frame 0) | `Smooth Push` `1.00 -> 1.04` continuo | **Button ending `132 BPM` a `22.80s`** con coda naturale `0.35s` (`cut_music` fade `0.3s`) | Chiusura secca, nessun fade-out amatoriale |

---

## 3. Meccanismi Trasferibili

1. **Pre-Cut Percettivo `-2 Frame` su Shot in Movimento**: rende ogni stacco "incollato" alla musica anziché leggermente in ritardo.
2. **Pre-Drop Filter Sweep (`40->350 Hz`) + Dip `-2.5 dB` Post-Compressore**: garantisce che il drop misuri `+2.5/+3.0 LU` reali di impatto anziché essere schiacciato dal limiter di bus (`motion-video-kit`).
3. **`movie-locked-crop` + Action-Cut**: nessuna nausea da tracking continuo su clip 16:9; la velocità vive nella sequenza dei tagli, non nella camera digitale ubriaca.

---

## 4. Perché NON Sembra AI

- **Non taglia ogni beat alla cieca (`0.45s` x 50 volte)**: usa una curva di densità reale (*Intro lento -> Build medio -> Air Gap -> Drop veloce -> Outro decelerato*).
- **Zero SFX spammosi sopra la musica densa**: nei beat del Drop (Shot 10–23) lascia che la batteria reale porti il ritmo, aggiungendo sub-impact solo sul downbeat principale.
- **Color match uniforme `lab_hist` (`0.55`)**: clip diverse condividono lo stesso nero e la stessa temperatura cromatica (`BT.709`) senza esplosione di grana nelle ombre.
