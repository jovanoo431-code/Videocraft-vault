---
title: "Clip #2 Brief — Vi City Industry Secret (Budget vs Organic)"
type: project-brief
category: projects
status: active
style: podcast-clip
tags:
  - videocraft
  - brief
  - vicity
  - whop
  - podcast-clip
updated: 2026-11-28
---

# Project Brief — Clip #2: One Industry Secret Nobody Tells Artists

> [!IMPORTANT] Fase 1 — Contratto Director (`video-director`)
> Documento approvato come base per la Fase 2. Nessun render finale viene eseguito prima dell'OK esplicito dell'utente su [`edit-plan.md`](./edit-plan.md).

Riferimenti di architettura:
- **Brief Campagna:** [[05_PROJECTS/ViCity-Campaign-Brief|ViCity-Campaign-Brief]]
- **Reference Ufficiale:** [[Ref-005-ViCity-Podcast-Style]]
- **Golden Example Affine:** [[06_GOLDEN_EXAMPLES/Golden-01-Viral-Podcast-Clip/edit-plan|Golden-01-Viral-Podcast-Clip]]
- **Costituzione:** [[Anti-Slop-Rules]] · [[Retention-Physics]] · [[Audio-And-Rhythm-Standards]] · [[Layout-And-Reframe-Catalog]]

---

## 1. Sorgente & Telemetria `conform_media.py`

| Parametro | Valore Misurato (`conformed.mp4`) | Note |
| :--- | :--- | :--- |
| **Episodio Origine** | `tmp/vicity_podcast_1.mp4` (`01:06:45.00 → 01:07:20.30`) | Slice locale non distruttivo da `35.30s` |
| **Stream Video** | `1280x720` (`16:9`), `h264`, `yuv420p`, **`30/1` CFR (`is_vfr=False`)**, `bt709` | Zero VFR / Zero HDR |
| **Stream Audio** | `48000 Hz` AAC stereo, durata `35.30s` (`av_delta=0.0s`) | Pronto per normalizzazione `-14.0 LUFS` in Fase 2 |
| **Layout Camera Sorgente** | **Camera fissa 2-shot studio**: Vi City a sx (`x≈359px`), Host a dx (`x≈959px`) | Richiede crop statici separati `movie-locked-crop` per ogni parlante |

---

## 2. Coordinate Crop Calcolate (`tmp/clip2_layout_grid.jpg`)

- **Host Karisha (`a-roll` destra):** `crop=378:672:770:0,scale=1080:1920:flags=lanczos` — centro `x=959px`, occhi a `y≈258px` (**`EYE_LINE = 0.384`**), include microfono e schede.
- **Vi City (`a-roll` sinistra `1.00×`):** `crop=378:672:170:0,scale=1080:1920:flags=lanczos` — centro `x=359px`, occhi a `y≈240px` (**`EYE_LINE = 0.357`**), include gesticolazione fino a `x=548px` prima del tavolino centrale.
- **Vi City (`punch-115` sinistra `1.15×`):** `crop=328:584:194:24,scale=1080:1920:flags=lanczos` — centro `x=358px`, occhi a `y=216/584` (**`EYE_LINE = 0.370`**), stretto sui turning point senza panning continuo.

---

## 3. Trascrizione Verificata (Audio Diretto + `words.json`)

> [!NOTE] Correzione Manuale su `words.json`
> L'ascolto diretto di `tmp/clip2_audio.mp3` ha corretto due micro-imprecisioni di Whisper al secondo `8–12s` (*"organic is real, it can happen"* invece di *"can't"*, *"the secret they used to tell people"* invece di *"you should tell"*). Il testo dei sottotitoli in [`edit-plan.md`](./edit-plan.md) riflette al 100% le parole reali pronunciate.

```text
[02.02 - 03.42] HOST   : "Give us one industry secret."
[05.20 - 07.04] VICITY : "That you need a budget to do anything."  (Host off-mic: "Oh.")
[07.86 - 14.08] VICITY : "You can be—organic is real, it can happen, but the secret they used to tell people, tryin' to make people believe, is that..."
[14.52 - 23.72] VICITY : "...if it didn't go, it was—now yeah, you can have a budget and it still not go, cuz you still need the product, and it still need to be dope, and it still gotta be real, and people has to connect—they have to connect to it. So that's real."
[24.52 - 29.98] VICITY : "But the whole—anything and everything that you see that's just organic, it took a budget to get there first."
[30.25 - 30.50] HOST   : "Okay."  (reaction cut 0.70s confermato da picco RMS a 30.25-30.50s)
[30.84 - 33.34] VICITY : "It took—it took gas to move the machine."
```

---

## 4. Approvazione Umana Pre-Build (Gate Fase 1)

- [x] File di pre-produzione creati (`brief.md`, `style-tokens.json`, `edit-plan.md`, `post-caption.txt`, `critic-ledger.md`)
- [x] Gate `node scripts/lint_edit.mjs` superato con 0 errori
- [ ] Approvazione esplicita dell'utente ricevuta prima di eseguire Fase 2 (Render) e Fase 3 (`critic-gauntlet`)
