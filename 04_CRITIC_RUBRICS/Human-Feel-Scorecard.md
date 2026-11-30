---
type: critic-rubric
category: critic-rubrics
status: canonical
tags:
  - videocraft
  - scorecard
  - gauntlet-loop
  - critic
  - qg
updated: 2026-11-27
---

# Human-Feel Scorecard (Gauntlet Loop Rubric `0–100`)

> [!IMPORTANT] Soglia di Promozione v2.0: **`>= 88 / 100`** (e Zero Hard-Fail)
> Un render può essere consegnato all'umano come `SHIPPABLE` **solo** quando totalizza almeno **`88/100`** su questa scorecard **e** non viola nessuno dei 7 Hard-Fail bloccanti. Se totalizza `< 88`, il Critic compila `critic-ledger.md` con intervalli temporali esatti (`[t_start → t_end]`) e il Builder applica esclusivamente patch chirurgiche sugli intervalli aperti.

Collegamenti: [[Visual-QC-Checklist]] · [[Pacing-And-Audio-QC-Checklist]] · [[Anti-Slop-Rules]] · [[Retention-Physics]].

---

## 1. Tabella Punteggio (100 punti totali)

| Dimensione | Peso | Criterio `Eccellente` (90–100% del peso) | Criterio `Insufficiente / AI-Slop` (< 60%) |
| :--- | :---: | :--- | :--- |
| **1. Hook & Primi 3s (`opening.jpg`)** | **20** | Mute-Test superato istantaneamente al frame `0.0s`; primo cambio visivo `< 1.0s`; tensione/promessa chiara senza audio. | Intro lenta, fade dal nero, parlato nudo oltre `1.5s` senza contesto visivo, clickbait scollegato. |
| **2. Ritmo, Frozen-Time & Story Arc** | **20** | Cambio stato ogni `1.5–4.0s` (o punch `110–114%` ogni `6–7s` senza card/reaction), `0` shot statici `>= 10s`, almeno 1 re-hook ogni `12–18s`, payoff collegato all'hook. | Pacing metronomico piatto, pause tagliate a mitragliatrice, camera talking-head statica oltre `10s`, B-roll statici. |
| **3. Qualità Moto & Craft Remocn** | **15** | Solo curve cubiche/spring naturali, stagger leggibile sui beat frame, 1 accent color unico, zero glow/gradient-text/ALL-CAPS decorativo. | Movimenti lineari, tutto entra insieme, troppe palette o effetti neon generici da template gratis. |
| **4. Audio Engineering & Musicalità** | **15** | `-14 LUFS` (±1), `TP <= -1.0 dBTP`, zero click ai tagli (`4ms` fade), pre-cut `-1/-2f`, ducking `-7dB` pulito, `button_ending` / `ring_out`. | Clipping (`> -0.8 dBTP`), click tra tagli, musica che copre la voce o sfuma bruscamente a caso. |
| **5. Tipografia, Safe Zone & Reframe** | **15** | Testo sempre dentro safe area (`y <= 1480px`, `< 920px`), **ogni caption (anche 1 parola) centrata a `x = 540px`** (`width: 100%`, `textAlign: center`), `eye_line ~0.38`, `markEmphasis` selettiva (`<= 2` parole/seg). | Caption decentrate a sinistra (es. `x_center = 480px`), sotto UI TikTok/Reels, rimbalzo costante parola-per-parola, panning continuo. |
| **6. Coerenza Visiva, Texture & Evidenza** | **15** | `receipt:` / `number:` legittimi e leggibili, colore pelle fedele, grana sottile (`<= 0.08`), render CFR BT.709 senza artefatti di giunzione. | B-roll stock generici decontestualizzati, LUT che spara le facce arancioni, mismatch HDR/VFR. |

---

## 2. Regola dei 7 Hard-Fail (Bocciatura Automatica Indipendente dal Punteggio)

Anche con punteggio aggregato >= 88, **uno solo** di questi difetti forza lo stato `FAIL` e blocca la consegna:

1. **Silenzio/Black-in d'apertura** superiore a `0.3s` o assenza di primo cambio visivo entro `1.0s`.
2. **True Peak `> -0.8 dBTP`** o **Loudness** fuori dalla finestra `[-16.5, -12.5] LUFS`.
3. **Click/Pop audio udibile** o taglio netto con fade `< 4ms` rilevato sui giunti in `cuts.jpg`.
4. **Caption o dato chiave troncato/coperto/decentrato** nelle Safe Zone UI (`y > 1480px`, top `< 180px`, Right Rail `>= 920px`, oppure singola parola decentrata fuori `x = 540px` per container non `width: 100%` / `textAlign: center`).
5. **Eccesso cromatico / Slop visivo Remocn** (`> 1` accent color attivo, testo con gradiente, glow neon halo o ALL-CAPS decorativo su frasi).
6. **Immagine statica morta / Shot Talking-Head Statico `>= 10.0s` / Frozen Time (`tblend YAVG < 0.35`) `> 2.5s`:** nessun blocco narrato può restare in camera completamente fissa `>= 10s` senza punch-in (`110–114%` ogni `6–7s`), card grafica o reaction shot.
7. **Stream corrotto / VFR / Drift A/V** (`avg_frame_rate != r_frame_rate`, non BT.709, o mismatch durata A/V `>= 0.05s`).

---

## 3. Protocollo Patch Chirurgica per Intervalli (`critic-ledger.md`)

Quando il verdetto è `< 88` o presenta un Hard-Fail (da `ai-promo-video/revision-workflow.md`):

1. **Mai rigenerare l'intero video se il problema è locale:** registra in `critic-ledger.md` una riga per ciascun difetto usando intervalli precisi `t_start → t_end` con severity (`P0` Hard-Fail, `P1` Impatto Score, `P2` Polish).
2. **Passaggio singolo Builder per batch di fix:** il Builder corregge tutti gli intervalli `OPEN` in un'unica passata (in Remotion usando `--sparse` o `replace_video_range`; in FFmpeg/NLE rigenerando solo i segmenti impattati con giunzione a fade `4ms`).
3. **Verifica giunzione post-patch (`transition-frames.jpg`):** il Critic controlla specificamente i frame a cavallo di `t_start` e `t_end` oltre a ricalcolare `qc_report.json`.
4. **Limite loop:** massimo **3 cicli Gauntlet** per progetto. Se al ciclo 3 il punteggio resta `< 88`, interrompi le iterazioni autonome e riporta all'umano l'ostacolo strutturale (es. script/ripresa sorgente da rifare).
