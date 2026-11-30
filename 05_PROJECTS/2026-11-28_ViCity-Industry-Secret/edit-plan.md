---
title: "Edit Plan — Clip #2 Vi City Industry Secret (29.53s)"
type: edit-plan
category: projects
status: draft
style: podcast-clip
tags:
  - videocraft
  - edit-plan
  - vicity
  - podcast-clip
updated: 2026-11-28
---

# Edit Plan — Clip #2: One Industry Secret Nobody Tells Artists (`29.53s`)

**Stile:** `podcast-clip` | **Formato:** `1080x1920 @ 30fps CFR BT.709` | **Target Audio:** `-14.0 LUFS`, `<= -1.0 dBTP`, fade tagli `4ms`, dialogo broadcast pulito (zero SFX superflui)
**Riferimenti:** [[05_PROJECTS/2026-11-28_ViCity-Industry-Secret/brief|brief]] · [`style-tokens.json`](./style-tokens.json) · [[05_PROJECTS/ViCity-Campaign-Brief|ViCity-Campaign-Brief]] · [[Ref-005-ViCity-Podcast-Style]]

---

## 1. Timeline Deterministica Contigua (da `0.00s`, sorgente `conformed.mp4`)

| Start | End | Durata | Tipo | Source `In → Out` & Crop Esatto | Motion / Transizione | Audio / SFX | Funzione Retention |
| :---: | :---: | :---: | :--- | :--- | :--- | :--- | :--- |
| `0.00` | `0.50` | `0.50s` | `a-roll` | **Host (`1.98 → 2.48s`)**: *"GIVE US ONE..."* · `crop=378:672:770:0` (`EYE_LINE: 0.384`) | Apertura a freddo a `0.00s` (zero nero / zero fade-in), camera locked | Voce Host `-14 LUFS`, `highpass=f=80`, respiro naturale | **Hook Istantaneo 0.0s (Mute-Test)** |
| `0.50` | `1.55` | `1.05s` | `a-roll` | **Host (`2.48 → 3.53s`)**: *"...INDUSTRY SECRET."* + **Banner 2 Righe IN** (`y=940px`) | Entrata banner con `spring(damping:24, stiffness:240, mass:0.85)`, zero glow halo | Coda pulita fino a `3.53s`, taglio pre-dead-air (`4ms` out-fade) | **Cambio Visivo `0.5s` & Domanda Secca** |
| `1.55` | `3.53` | `1.98s` | `a-roll` | **Vi City (`5.10 → 7.08s`)**: *"THAT YOU NEED A BUDGET..."* · `crop=378:672:170:0` (`EYE_LINE: 0.357`) | Hard cut netto dall'Host a Vi City (rimossi `1.57s` silenzio), Banner exit a `3.53s` | `afade=t=in:d=0.004`, parlato protagonista pulito | **Payoff Risposta Diretta (`< 2s`)** |
| `3.53` | `11.95` | `8.42s` | `a-roll` | **Vi City (`7.08 → 15.50s`)**: *"Organic is real... secret they used to tell..."* · `crop=378:672:170:0` | Camera studio fissa pulita (zero panning), pausa `7.08→7.86s` + `"Oh"` Host preservati | Dinamica naturale intatta (pausa pre-pensiero `14.22→14.52s` preservata) | **Costruzione Contrasto & Verità** |
| `11.95` | `20.30` | `8.35s` | `punch` | **Vi City `1.15×` (`15.50 → 23.85s`)**: *"Now yeah, you can have a budget..."* · `crop=328:584:194:24` (`EYE_LINE: 0.370`) | Snap punch `1.15×` esatto su turning point (`12s` meta video), uscita `punch` pulita | Voce chiara, nessuna musica competitiva, micro-pausa naturale | **Re-Hook Sfumatura (`12s` Mid-Clip)** |
| `20.30` | `25.98` | `5.68s` | `a-roll` | **Vi City (`24.42 → 30.10s`)**: *"But anything and everything you see..."* · `crop=378:672:170:0` | Ritorno `1.00×` (rimuove solo `0.57s` silenzio morto), enfatizza gesto mani | `afade` `4ms` in/out sul taglio di pausa, voce piena | **Tesi Principale (*Organic = Budget*)** |
| `25.98` | `26.68` | `0.70s` | `a-roll` | **Host Reaction (`30.10 → 30.80s`)**: *"OKAY."* · `crop=378:672:770:0` | Reaction shot stile `Ref-005` (`0.70s`), taglio pulito su sguardo attento | Cattura picco vocale `"Okay."` (`30.25→30.50s`) su valle silenziosa | **Social Proof Studio Pre-Chiusura** |
| `26.68` | `29.53` | `2.85s` | `punch` | **Vi City `1.15×` (`30.80 → 33.65s`)**: *"IT TOOK GAS TO MOVE THE MACHINE."* · `crop=328:584:194:24` | Snap punch finale centrato su occhi, uscita secca con `0.31s` respiro coda | Chiusura pulita prima domanda successiva (`33.90s`), `TP <= -1.0 dBTP` | **Mic-Drop Finale & Loopability** |

---

## 2. Specifica Banner Apertura (`0.50s → 3.53s`)

- **Posizione:** Centrato orizzontalmente a `y ≈ 940px` (sopra i sottotitoli a `y=1260px`, completamente dentro la Safe Zone e sotto il viso di Vi City).
- **Stile:** `Montserrat Black` / `Inter Tight` ExtraBold, outline nero `#000000` da `8px`, zero glow neon, zero gradient text.
- **Testo Esatto:**
  - **Riga 1 (`#FFFFFF`):** `ONE INDUSTRY SECRET`
  - **Riga 2 (`#EF4444`):** `NOBODY TELLS ARTISTS`

---

## 3. Tabella Sottotitoli Verbatim (`2–4` parole, `y = 1260px`, zero spam)

Codifica colore stile [[Ref-005-ViCity-Podcast-Style]]: **Azzurro (`#38BDF8`)** per Host Karisha · **Bianco (`#FFFFFF`)** per Vi City · max `3` emoji contestuali discrete (timestamp calcolati al centesimo su `words.json` + tagli pausa).

| Timeline (`s`) | Parlante | Colore | Testo Sottotitolo (Safe Zone `y=1260`) | Emoji |
| :---: | :--- | :---: | :--- | :---: |
| `0.00 – 0.64` | Host | `#38BDF8` | `GIVE US ONE` | — |
| `0.64 – 1.52` | Host | `#38BDF8` | `INDUSTRY SECRET` | `🤫🎙️` |
| `1.65 – 2.65` | Vi City | `#FFFFFF` | `THAT YOU NEED A BUDGET` | — |
| `2.65 – 3.53` | Vi City | `#FFFFFF` | `TO DO ANYTHING` | — |
| `4.31 – 6.35` | Vi City | `#FFFFFF` | `ORGANIC IS REAL` | — |
| `6.35 – 7.35` | Vi City | `#FFFFFF` | `AND IT CAN HAPPEN` | — |
| `7.35 – 8.60` | Vi City | `#FFFFFF` | `BUT THE SECRET` | — |
| `8.60 – 9.85` | Vi City | `#FFFFFF` | `THEY USED TO TELL PEOPLE` | — |
| `9.85 – 11.00` | Vi City | `#FFFFFF` | `TRYIN' TO MAKE BELIEVE` | — |
| `11.00 – 11.90` | Vi City | `#FFFFFF` | `IS IF IT DIDN'T GO` | — |
| `11.95 – 12.60` | Vi City | `#FFFFFF` | `NOW YEAH YOU CAN` | — |
| `12.60 – 13.35` | Vi City | `#FFFFFF` | `HAVE A BUDGET` | — |
| `13.35 – 13.95` | Vi City | `#FFFFFF` | `AND STILL NOT GO` | — |
| `13.95 – 14.85` | Vi City | `#FFFFFF` | `CUZ YOU STILL NEED PRODUCT` | — |
| `14.85 – 15.85` | Vi City | `#FFFFFF` | `AND STILL NEED TO BE DOPE` | — |
| `15.85 – 17.30` | Vi City | `#FFFFFF` | `AND IT STILL GOTTA BE REAL` | — |
| `17.30 – 18.55` | Vi City | `#FFFFFF` | `PEOPLE HAS TO CONNECT` | — |
| `18.55 – 20.25` | Vi City | `#FFFFFF` | `CONNECT TO IT — THAT'S REAL` | — |
| `20.40 – 21.40` | Vi City | `#FFFFFF` | `BUT THE WHOLE` | — |
| `22.00 – 23.25` | Vi City | `#FFFFFF` | `ANYTHING YOU SEE` | — |
| `23.25 – 24.10` | Vi City | `#FFFFFF` | `THAT'S JUST ORGANIC` | — |
| `24.10 – 25.95` | Vi City | `#FFFFFF` | `TOOK A BUDGET FIRST` | `💰🔥` |
| `26.05 – 26.68` | Host | `#38BDF8` | `OKAY` | — |
| `26.72 – 28.35` | Vi City | `#FFFFFF` | `IT TOOK GAS TO` | — |
| `28.35 – 29.45` | Vi City | `#FFFFFF` | `MOVE THE MACHINE` | `⛽⚙️` |

---

## 4. Riepilogo Metriche & Conformità Campagna Vi City

- **Durata totale:** `29.53s` (target campagna `25–55s` OK)
- **Hook duro:** Host domanda `0.00–1.55s` -> risposta Vi City a `1.55s` (`<= 2.0s` OK)
- **Primo cambio visivo:** `0.50s` (`<= 1.00s` OK)
- **Visibilità Vi City a schermo:** `27.28s / 29.53s = 92.4%` (`100%` parlanti in studio, `0%` B-roll coprenti)
- **Integrità del significato:** tagliate solo due pause morte (`1.57s` post-domanda e `0.57s` pre-climax), zero parole troncate o estrapolate.
