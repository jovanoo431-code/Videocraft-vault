---
title: "Audio and Rhythm Standards — Psico-Acustica, Mix & Beat-Sync"
type: constitution
category: constitution
status: active
tags: [videocraft, constitution, audio, lufs, beat-sync, deepfilternet, silero-vad]
updated: 2026-11-27
---

# Audio and Rhythm Standards (v2.0)

Soglie numeriche estratte da `unofficial-davinci-mcp` (`mixing.md`, `music-editing.md`, `beat-cutting.md`, `dialogue-editing.md`), `motion-video-kit`, `mortemtrimmer` e `video-editing-skill`. Misurate con `scripts/build_qc_report.py` (`ebur128`) e verificate in [[Pacing-And-Audio-QC-Checklist]].

---

## 1. Specifiche Loudness & Delivery (`EBU R128`)

| Destinazione | Integrated Target | True Peak Max | LRA Sana | Codec & Campioni |
|---|---|---|---|---|
| **Social 9:16 (TikTok / Reels / Shorts)** | **`-14.0 LUFS`** (±0.5) | **`<= -1.0 dBTP`** (`-2.0 dBTP` pre-AAC) | `3.0 – 6.0 LU` | AAC `192–256k`, Stereo, `48 kHz` |
| **Web / YouTube / Podcast Talking-Head** | **`-16.0 LUFS`** (±0.5) | **`<= -1.0 dBTP`** (`-2.0 dBTP` pre-AAC) | `5.0 – 11.0 LU` | AAC `192–256k`, Stereo, `48 kHz` |
| **Calm Launch Motion Film (con SFX nitidi)** | **`-19.0 LUFS`** (±1.0) | **`<= -1.0 dBTP`** | `2.0 – 4.5 LU` | AAC `256k`, Stereo, `48 kHz` |
| **Broadcast EU (EBU R128) / US (ATSC A/85)** | `-23.0 LUFS` / `-24.0 LKFS` | `<= -1.0 / -2.0 dBTP` | `<= 15–20 LU` | PCM `24-bit` / Broadcast spec |

- **Regola Limiter AAC**: i codec lossy (AAC) possono generare overs inter-campione in decodifica. Imposta il true-peak limiter a **`-2.0 dBTP`** in uscita su render AAC così il file decodificato resta sempre sotto **`-1.0 dBTP`**.
- **Controllo su speaker reali scarsi**: il mix vocale deve restare intellegibile su altoparlante smartphone (dove i bassi spariscono). Le consonanti vivono tra **`3–5 kHz`**.

---

## 2. Ordine Gain-Staging & Pulizia Vocale (`DeepFilterNet3` + `Silero VAD`)

Rispetta sempre quest'ordine (mai livellare prima di ripulire, altrimenti amplifichi il rumore):
1. **Repair**:
   - **Neural Denoise (preferito su rumore reale, da `mortemtrimmer`)**: **DeepFilterNet3** a **`48 kHz`** (`chunk_duration = 10 s`) oppure spectral gating (`prop_decrease = 0.8`).
   - **Fallback FFmpeg leggero**: `highpass=f=80` (o `70 Hz` per voci profonde) -> `afftdn=nr=10:nf=<floor>:tn=1` **solo se** il floor post-gain supera `-60 dB` (altrimenti saltare!).
2. **Clip Gain / Pre-normalize**: porta i segmenti voce intorno a `-20 LUFS`.
3. **EQ Sottrattiva & Presenza**: taglio stretto su `200–400 Hz` se scatolato (`boxy`), eventuale presence lift `+2/+3 dB` a `3–5 kHz`.
4. **Compressione Morbida**: Ratio `2:1 – 4:1` (default `3:1`), `threshold -24 dB`, `attack 5–15 ms`, `release 80–150 ms` (`3–6 dB` gain reduction sui picchi; mai oltre `8 dB`).
5. **De-Essing** (`5–8 kHz`, dopo compressione).
6. **Bus Loudness** al target (`-14` o `-16 LUFS`) + **True-Peak Limiter** finale (`-1 / -2 dBTP`).

### Taglio Silenzi & Micro-Fade Anti-Click
- **Speech Detection (`mortemtrimmer` + `video-editing-skill`)**: **Silero VAD v6.2** (`16 kHz`, `min_speech = 100 ms`, `min_silence = 0.30–0.50 s`, `pad = 0.10–0.20 s`) oppure ricerca audio `floor + 6 dB` per `30 ms` (`PRE_ROLL >= 0.10 s`, keep handles `60–120 ms` per proteggere attacchi consonantici `t/k/s`).
- **Micro-Fade Anti-Click**: **`4–15 ms`** su tagli rapidi `tight` (`afade=t=in:d=0.004`, `afade=t=out:st=d-0.004:d=0.004`), **`20–40 ms`** sui tagli dialogo/room-tone per cucire il tappeto ambientale senza stacchi secchi.
- **Handles Interchange**: su timeline esportate in **FCPXML** verso Resolve/Premiere, preservare **`0.5 s`** di handle su entrambi i lati per J/L-cut e crossfade.

---

## 3. Ducking Musicale & Livelli Relativi

- **Ancora**: il parlato è l'ancora (`-14` o `-16 LUFS`, picchi `-6..-3 dBFS`, mono/centrato).
- **Bed Musicale sotto Voce**: `-18` a `-22 LUFS` (**`6–8 dB`** sotto la voce nei mix bilanciati, fino a `-18 dB` su talking-head molto asciutti). Nelle sezioni *solo musica* il bed risale verso il target (`-14/-16 LUFS`).
- **Parametri Ducking (`unofficial-davinci-mcp`)**:
  - **Profondità**: **`-6` a `-8 dB`** (sotto `-6 dB` la musica combatte con le consonanti; oltre `-10 dB` "pompa").
  - **Attack**: **`0.3 s`** (non scendere sotto `0.2 s`).
  - **Release**: **`0.5 s`** (leggermente più lento dell'attack per un ritorno fluido nelle pause).
- **Ambience / Room Tone**: **`-24` a `-30 LUFS`** (si sente come spessore spaziale, mai sopra la voce).

---

## 4. Pre-Cut Percettivo sul Beat & `cut_music` (Zero Amputazioni)

1. **Regola del Pre-Cut Percettivo (`unofficial-davinci-mcp`)**:
   - **Shot statico** → taglia **esattamente sul beat** (`±2 frame` sul drop/chorus, `±3–4 frame` nel verse).
   - **Shot in movimento** → taglia **`1–2 frame PRIMA del beat`** (`~33–66 ms` @30fps). L'occhio impiega `1–2` frame a registrare il cambio: anticipando il taglio, il movimento "atterra" sul beat in sincronia percettiva perfetta.
   - **Dialogue Overrides Music**: **mai** spostare un taglio dentro una parola per colpire un beat musicale.
2. **Quando NON tagliare sul beat singolo**: sotto **`~10 frame/beat`** (es. `160 BPM` a `24/30fps`), tagliare ogni singolo beat rende i frame illeggibili — taglia ogni `2` beat (mezza battuta) o sul downbeat.
3. **`cut_music` & Back-Timing (`unofficial-davinci-mcp` + `motion-video-kit`)**:
   - Taglia la musica **solo su confini di frase `4/8 bar`**, rimuovendo blocchi interni per preservare il **vero finale composto dall'artista**, cucendo la giuntura sul downbeat (beat 1) con **equal-power crossfade `15–60 ms`**.
   - Oppure **Back-Timing**: `source_start = hit_time - end_card_time` (varispeed tape-style ammesso `<= 1.7%`).
   - **Gerarchia Finali**:
     - *Button Ending* (hard cut / logo stinger): taglio sul colpo risolutivo con fade **`0.2–0.4 s`** sulla coda di riverbero e opzionale **pre-sting silence gap `0.15–0.35 s`** prima del colpo per amplificarne l'impatto.
     - *Ring-Out* (dissolvenza / chiusura emotiva): fade esponenziale **`1.5–2.5 s`** sull'accordo finale.
   - **Attacco brano**: `5 ms` minimo anti-click (o `40 ms` cosine / `0.5–1.5 s` bed fade-in).

---

## 5. SFX: Screening Spettrale & Livelli per Banda

- **Softening FFmpeg**: `highpass=f=150..220`, `lowpass=f=6500..11000`, `afade=t=in:d=0.01`, `afade=t=out:st=dur-0.15:d=0.15`, `48 kHz`.
- **Screening**: rigetta file con **`> 50%` energia `< 150 Hz`** (boomy) o **`> 40%` `> 6 kHz`** (hissy/clicky).
- **Mix in Banda vs Musica**:
  - Soft Air-Pass Whoosh: `+2 / +3 dB` (`<= +0.5 LU` bump short-term).
  - UI Micro-Click (1 sola famiglia coerente): `0 / +1 dB` in-band, cap severo `<= +4 dB` nella banda `2–8 kHz`.
  - **Hero Mechanical Moves / Hard Impact**: esenti da micro-cap, **`+8 / +10 dB`** in-band (picco momentaneo al livello del parlato o fino a `+6/+8 dB` sul picco locale musica), posizionati **sul hit visivo**, mai sopra una sillaba critica (o spostati nel micro-gap adiacente).
  - Cluster `< 0.15 s`: attenuazione `×0.6` sui secondari.
  - Consegna sempre anche un **music-only fallback** per isolare eventuali artefatti.
