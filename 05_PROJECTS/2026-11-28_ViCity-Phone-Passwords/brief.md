---
title: "Clip #4 Brief — Vi City Would You Share Phone Passwords?"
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

# Project Brief — Clip #4: Would You Share Phone Passwords?

> [!IMPORTANT] Fase 1 — Contratto Director (`video-director`)
> Documento di pre-produzione Phase 1 per la Clip #4 (`01:10:46.60 → 01:11:39.10`). Nessun render di produzione (Fase 2) né Gauntlet Loop (Fase 3) viene eseguito prima dell'OK esplicito dell'utente su [`edit-plan.md`](./edit-plan.md).

Riferimenti di architettura:
- **Brief Campagna:** [[05_PROJECTS/ViCity-Campaign-Brief|ViCity-Campaign-Brief]]
- **Reference Ufficiale:** [[Ref-005-ViCity-Podcast-Style]]
- **Golden Example Affine:** [[06_GOLDEN_EXAMPLES/Golden-01-Viral-Podcast-Clip/edit-plan|Golden-01-Viral-Podcast-Clip]]
- **Costituzione & Grammatica:** [[Anti-Slop-Rules]] · [[Retention-Physics]] · [[Audio-And-Rhythm-Standards]] · [[Layout-And-Reframe-Catalog]] · [[Typography-And-SafeZones]]

---

## 1. Sorgente & Telemetria `conform_media.py`

| Parametro | Valore Misurato (`conformed.mp4`) | Note |
| :--- | :--- | :--- |
| **Episodio Origine** | `tmp/vicity_podcast_1.mp4` (`01:10:44.60 → 01:11:41.10`) | Ritaglio grezzo con `2s` di margine (`56.50s` totali) |
| **Stream Video** | `1280×720` (`16:9`), `h264`, `yuv420p`, **`30/1` CFR (`is_vfr=False`)**, `bt709` | Zero VFR / Zero HDR |
| **Stream Audio** | `48000 Hz` AAC stereo, durata `56.50s` (`av_delta=0.0s`) | Pronto per normalizzazione `-14.0 LUFS` / `TP <= -1.0 dBTP` |
| **Layout Camera Sorgente** | **Camera fissa 2-shot studio** (`tmp/clip4_layout_grid.jpg`, `tmp/clip4_banter_grid.jpg`): Vi City a sx (`x≈359px`), Host Karisha a dx (`x≈959px`) | Crop statici `movie-locked-crop` separati per ogni parlante |

---

## 2. Coordinate Crop Calcolate (`EYE_LINE = 0.36–0.38`)

- **Host Karisha (`a-roll` destra `1.00×`):** `crop=378:672:770:0,scale=1080:1920:flags=lanczos` — centro `x=959px`, `EYE_LINE = 0.357..0.38`, include microfono e foglio domande.
- **Vi City (`a-roll` sinistra `1.00×`):** `crop=378:672:170:0,scale=1080:1920:flags=lanczos` — centro `x=359px`, `EYE_LINE = 0.357`, conserva tutta la gestualità delle mani fino a `x=548px`.
- **Vi City (`punch` sinistra `1.125×` nella fascia `110–114%`):** `crop=336:598:186:20,scale=1080:1920:flags=lanczos` — centro `x=354px`, `EYE_LINE = 0.368`, maschera jump cut e rompe la staticità **prima dei 6–7s** su ogni cambio frase o punto di enfasi.

---

## 3. Regole Permanenti Integrate

1. **Centraggio Rigoroso Caption (anche `1` sola parola):** ogni blocco caption usa container `width: '100%'` (`left: 0`) con `textAlign: 'center'` e padding orizzontale simmetrico (`164px` sx/dx → box `164..916px`, centro esatto `x = 540px`), evitando qualsiasi offset verso sinistra su parole singole.
2. **Stop Camera Statica `>= 10s` (`Max 6–7s` senza stacco):** nessuno shot talking-head supera i **`5.78s`** senza `punch-in` (`112.5%`), `reaction shot` sull'Host o `card:` grafica progressiva.

---

## 4. Trascrizione Verificata (Ascolto Diretto + `words.json`)

> [!NOTE] Correzioni Verificate ad Orecchio su `words.json`
> L'ascolto diretto di `tmp/clip4_audio.mp3`, `tmp/clip4_lyric.mp3`, `tmp/clip4_word41.mp3` e `tmp/clip4_end51.mp3` ha chiarito quattro punti dove Whisper sbagliava o sovrapponeva voci:
> - `00.97`: Host inizia `"Have you got into a relationship?"` (taglio pulito in valle `-49.4 dB` a `0.90s`, eliminando la coda `"even more"`).
> - `30.84`: Vi City cita **`"'Dre 3000"`** (*Erykah Badu*) e **`"unlocked"`**, non *"Drake 3000"*.
> - `41.10`: dice **`"you should be—cuz say if something happens"`**, non *"be a cassette"*.
> - `51.90`: risata con battuta **`"Ah I can't, I got it—y'know?"`**, seguita dal `"Right!"` dell'Host (`53.86`) subito prima di tagliare a `54.20s` prima di `"so I believe"`.

```text
[00.90 - 03.56] HOST   : "Have you got into a relationship? Are you cool with sharing passwords?"
[04.54 - 08.68] VICITY : "It depends on the relationship." (Host: "Okay.") "I mean, a dating relationship, it depends."
[08.68 - 13.96] VICITY : "I think some things are reserved for your—your fiancée." (Host: "Okay.") "Some things are reserved for your wife."
[13.96 - 18.42] VICITY : "But if I'm in something serious, and I'm really—the intentions for us to grow..."
[18.42 - 22.28] VICITY : (Host: "Yeah.") "I would want us to have passwords and all that stuff, because..."
[24.02 - 27.58] HOST   : "Wait, you would?!" (Co-host: "Y'all would?!") [Vi City: "I would, absolutely!"] "Okay, I don't need it—"
[27.78 - 32.54] VICITY : "But I wouldn't have a problem. Remember 'Dre 3000 had that song, Erykah Badu..."
[32.54 - 37.30] VICITY : "He said challenge: leave your phone face up, unlocked..." (Host: "Yeah.") "...without throwing your bitch off balance." (Host: "Yeah.")
[37.90 - 41.18] VICITY : "If you really locked in and you're honest and all that stuff, you should be—"
[41.18 - 46.22] VICITY : "Cuz say if something happens and I need you to go in my phone or on my computer to get something, and—"
[46.22 - 48.42] HOST   : "...you can't! Because you don't know the password!"
[48.42 - 54.20] VICITY : "Right! Or if I'm on bogus, y'know what I'm sayin'? If I'm on dummy... Ah I can't, I got it, I— y'know?" (Host: "Right!")
```

---

## 5. Approvazione Umana Pre-Build (Gate Fase 1)

- [x] File di pre-produzione creati (`brief.md`, `style-tokens.json`, `edit-plan.md`, `post-caption.txt`)
- [x] Gate `node scripts/lint_edit.mjs` superato con 0 errori e 0 warning
- [x] Approvazione esplicita dell'utente su [`edit-plan.md`](./edit-plan.md) ricevuta prima di avviare Fase 2 e Fase 3
