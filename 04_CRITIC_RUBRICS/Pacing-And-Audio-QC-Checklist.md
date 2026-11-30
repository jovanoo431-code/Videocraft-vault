---
type: critic-rubric
category: critic-rubrics
status: canonical
tags:
  - videocraft
  - pacing
  - audio-qc
  - loudness
  - beat-sync
  - ffmpeg
updated: 2026-11-27
---

# Pacing & Audio QC Checklist

Verifica oggettiva di ritmo editoriale, sincronia percettiva e ingegneria audio basata sui target di `motion-video-kit`, `unofficial-davinci-mcp`, `mortemtrimmer`, `video-editing-skill` e `remotion-ffmpeg-skill`.

Riferimenti normativi: [[Retention-Physics]] · [[Editorial-Story-Psychology]] · [[Audio-And-Rhythm-Standards]].

---

## 1. Ritmo & Struttura Temporale (`cuts.jpg` + `qc_report.json`)

- [ ] **Average Shot Length (ASL) coerente con lo stile:**
  - `tight` / `podcast-clip`: parlato serrato con stacchi `2.5–4.5 s` o punch-in compensativi ogni `6–7 s` al massimo (**mai `>= 10.0 s` di camera talking-head completamente statica** senza `card:` grafica, reaction shot o punch-in `110–114%` su cambio frase/enfasi).
  - `faceless-commentary` / `youtube`: ASL `2.2–4.0 s`, B-roll max `3.5 s` per singola clip statica/non integrata.
  - `stylized-beat`: ASL allineato alle battute (intro `1–3` cut / 8 bar → drop `8–16` cut / 8 bar).
- [ ] **Variazione di pacing deliberata (anti-monotonia):** il ritmo non è metronomico dall'inizio alla fine; esistono momenti di respiro e accelerazioni su payoff.
- [ ] **Frozen-Time Check (`tblend YAVG`):** nessun intervallo continuativo oltre `2.5 s` (talking head) o `1.8 s` (promo/commentary) con moto inter-frame medio `YAVG < 0.35`.
- [ ] **Re-hook strutturali presenti:** in clip `>= 30 s`, almeno un cambio netto di direzione/evidenza/stato ogni `12–18 s` (vedi colonne `Funzione Retention` in `edit-plan.md`).

---

## 2. Sincronia Tagli, Musicalità & Cut Percettivi

- [ ] **Cut percettivo anticipato (`-1` / `-2` frame):** sui cambi scena beat-synced o d'impatto visivo, l'occhio percepisce la transizione *in tempo* perché il taglio video precede di `1–2` frame il transiente audio/musicale (o il whoosh peak è a `-2f`).
- [ ] **Tagli su frasi musicali (`phrase_bars`):** eventuali stacchi o cambi sezione della musica cadono sui confini di battuta (`4` o `8` bar), mai troncando a metà frase melodica.
- [ ] **Chiusura musicale autentica (`cut_music`):**
  - Finale serrato: `button_ending` (`0.2–0.4 s` hit finale + `0.15–0.35 s` respiro pre-sting) oppure back-timing reale sul drop/finale.
  - Finale disteso: `ring_out` naturale di `1.5–2.5 s`, **mai** un fade-out lineare improvviso sulla battuta 3.

---

## 3. Catena Voce, Silenzi & Anti-Click (`ebur128` + ispezione ascolto)

- [ ] **Integrità respiri & Silero VAD:** niente troncature delle consonanti finali/iniziali (padding VAD `>= 0.2 s`, `min_silence >= 0.5 s` sul parlato naturale).
- [ ] **Cadenza umana preservata:** in parlato riflessivo o storytelling, **ogni 3ª–4ª pausa naturale** viene preservata per evitare effetto mitragliatrice AI innaturale.
- [ ] **Micro-fades sui tagli (`afade` / crossfade):** tutti i cut audio applicano crossfade `4–15 ms` (`afade=t=in:d=0.004`, `afade=t=out:d=0.004`), **zero** click o pop elettrici nei giunti (`cuts.jpg`).
- [ ] **Catena cleanup corretta (niente sovra-denoising metallico):** `afftdn` / DeepFilterNet3 usato con moderazione solo dove il rumore supera `-60 dB`, `highpass=f=80`, voce compatta senza sibilanti taglienti.

---

## 4. Target Loudness, Headroom & Bilanciamento Mix (`qc_report.json`)

| Metrica | Target Social (`9:16`) | Target Web / YouTube | Tolleranza Blocco Critic |
| :--- | :--- | :--- | :--- |
| **Integrated Loudness** | **`-14.0 LUFS`** | **`-16.0 LUFS`** | ± `1.0 LU` (fail se `< -16.5` o `> -12.5`) |
| **True Peak Max** | **`<= -1.0 dBTP`** (`-2.0` per AAC) | **`<= -1.0 dBTP`** | **FAIL IMMEDIATO** se `> -0.8 dBTP` |
| **Loudness Range (LRA)** | `4.0 – 8.0 LU` | `5.0 – 10.0 LU` | Fail se `< 2.5` (iper-compressa) o `> 12.0` |
| **Musica sotto voce (ducked)** | `-6` a `-8 dB` (`-22 / -28 LUFS` relativi) | `-6` a `-8 dB` | Attack `0.3s`, Release `0.5s` |
| **SFX vs Voce** | `-12` a `-18 dB` | `-12` a `-18 dB` | Nessun SFX copre la prima sillaba |

---

## 5. Integrità Tecnica Stream & Determinismo Render

- [ ] **CFR rigoroso e rate esatto:** `ffprobe` riporta `avg_frame_rate == r_frame_rate` (es. `30/1`, `30000/1001`, `60/1`), zero VFR residuo.
- [ ] **Spazio colore BT.709 SDR:** `color_primaries=bt709`, `color_trc=bt709`, `colorspace=bt709`, `pix_fmt=yuv420p` per piena compatibilità TikTok / Instagram / YouTube Shorts.
- [ ] **Allineamento Audio/Video & Sparse/Patch Seams:** durata audio e video differiscono di `< 0.05 s`; eventuali patch incrementali (`--sparse` overlay o `replace_video_range`) non introducono drop di frame o drift A/V nei punti di giunzione.
