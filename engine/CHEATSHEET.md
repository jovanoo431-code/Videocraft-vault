# VideoCraft v4.1 — Production Cheatsheet (<= 2KB)

Unico file regole per produzione (non caricare `00_CONSTITUTION/`).

## 1. Hook, Pacing & Retention
- **Hook Visivo `0.00-2.80s`:** se `hook_banner_required`, apri a `0.00s` con domanda/tensione `<= 2` righe (chiude `<= 3.2s`). Primo cambio camera `<= 4.5s`.
- **Ritmo & Anti-Flash:** min segmento `>= 0.8s` (`allow_short_reaction` per eccezioni). Target staticità `<= 4.8s`, hard-fail `> 6.5s`. Alterna `aroll -> punch 112% -> split_50_50`.
- **Pulizia Vocale:** taglia esitazioni/inciampi e pause morte `> 0.45s` su valli RMS (`valley_snap.py`), salva pause drammatiche intenzionali. `SpeakerLowerThird` solo se parla `>= 2.0s`.

## 2. Tipografia Mobile & Safe Zone (`1080x1920`)
- **Caption High-Contrast (`56-64px`, X=`540px`):** padding `>= 160px` (Right Rail `>= 920px` libera). Usa UNO stile coerente (`dim-highlight` con backing scuro su singole); `pill-box` SOLO su `split-seam` (`y=960px`).
- **Anti-Freeze & Zero Buchi:** ogni cue `<= 2.2s`, `0` overlap, gap `<= 0.50s` durante parlato (`<= 22` char/riga, max `2` righe).

## 3. Interstitial & Craft Guards
- **`color-block` (`1.5-2.2s`, hard `<= 2.4s`):** gradiente/pattern animato, tipografia full-width in sync (`line_triggers_s`/`word_timings`), zero spoiler.
- **`editorial-pip` (`2.5-3.8s`):** Editorial Split Card (video wide `886x590` sopra + titolo/max 2 bullet sotto). Zero residui `< 0.6s` prima di `split_50_50`.
- **Max 1-2 accenti brand**, zero glow neon/gradient text/`Easing.linear`/`Math.random()`.

## 4. Audio & QC (`qc_gate.py`)
- `1080x1920`, `30/1 CFR`, `bt709`, **`av_delta < 0.005s`**, `0` frame neri, `max_frozen <= 2.5s`.
- Voce nitida `-14.0 LUFS` (`TP <= -1.0 dBTP`, `highpass 80Hz`), pronta per eventuale musica in-app TikTok/Reels; `music`/`sfx` opzionali (`post-caption.txt` con frase + `required_hashtags_min..max`).
