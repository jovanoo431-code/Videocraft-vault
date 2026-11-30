---
title: "Vi City Podcast — Whop Clipping Campaign Brief"
type: campaign-brief
category: projects
status: active
style: podcast-clip
platform: "TikTok / Instagram Reels / YouTube Shorts (9:16)"
reference: "02_REFERENCE_DECONSTRUCTIONS/Ref-005-ViCity-Podcast-Style.md"
tags:
  - videocraft
  - campaign-brief
  - vicity
  - whop
  - podcast-clip
updated: 2026-11-28
---

# Vi City Podcast — Whop Clipping Campaign Brief

> [!IMPORTANT] Profilo Operativo Riusabile (Ogni Clip Vi City)
> Questo brief è il contratto permanente per tutte le clip prodotte per la campagna Whop **Vi City Podcast**. Prima di generare qualsiasi piano (`edit-plan.md`) o montaggio, `video-director`, `talking-head-cutter` e `critic-gauntlet` devono rispettare **tutti** i vincoli elencati di seguito oltre ai pilastri del Vault: [[Ref-005-ViCity-Podcast-Style]], [[Anti-Slop-Rules]] e [[Retention-Physics]].

Collegamenti operativi: [[INDEX]] · [[Ref-005-ViCity-Podcast-Style]] · [[Anti-Slop-Rules]] · [[Retention-Physics]] · [[Audio-And-Rhythm-Standards]] · [[Layout-And-Reframe-Catalog]].

---

## 1. Vincoli Non Negoziabili di Campagna

| Parametro | Regola Obbligatoria Vi City | Confronto vs Default Vault |
| :--- | :--- | :--- |
| **Formato Output** | **`9:16` (`1080×1920`)**, CFR BT.709 SDR (`30/1` o `25/1` esatto da sorgente via `conform_media.py`) | Identico allo standard social (`Reels / TikTok / Shorts`) |
| **Hook Duro (`1–2s`)** | **Entro i primi `1.0–2.0s`** (nessun fade-in, zero premesse lente): aggancia su **personalità di Vi City, retroscena musicali, storie autentiche o frasi memorabili** | Più stretto della finestra generica `0–3s` ([[Retention-Physics]]) |
| **Integrità del Significato** | Rimuovi *dead air*, inciampi morti e silenzi superflui **SENZA mai tagliare parole o alterare il contesto/significato** delle sue dichiarazioni | Vietato estrapolare frasi fuorvianti o tagliare i respiri drammatici pre-punchline |
| **Visibilità Costante di Vi City** | **Vi City deve restare visibile a schermo** per la quasi totalità della clip (`>= 80–90%`). Evita B-roll lunghi a schermo intero che lo coprono; usa `a-roll`, `punch-115` mirati, tagli sulle reazioni dell'host (`0.7–1.2s`) e **overlay discreti** | Priorità assoluta su faccia, mani ed espressioni rispetto a inserti `b-roll` |
| **Dialogo Nitido Protagonista** | Voce cristallina in primo piano (`-14.0 LUFS`, True Peak `<= -1.0 dBTP`, `highpass=f=80`, fade tagli `4–10ms`). Eventuali *trending sounds* o musica vanno tenuti **bassi con ducking pulito (`-8 dB` / tappeto `-24 a -28 LUFS`)** senza mai competere con la voce | Allinea [[Ref-005-ViCity-Podcast-Style]] (`dialogo pulito`) allo standard `-14 LUFS` ([[Audio-And-Rhythm-Standards]]) |
| **Stile & Gusto Umano** | Tagli ritmati sul fraseggio reale, zoom/punch ben dosati (`1.12x–1.16x` su turning point, mai panning continuo), **caption altamente leggibili** (`2–4` parole in Safe Zone `y <= 1400px`, codice colore pulito se parla l'host, max 1 accento), reazioni a tempo, **tono naturale e zero AI-slop** | Rispetta [[Anti-Slop-Rules]] (niente neon halo, gradient text o bounce robotico word-by-word) |
| **Deliverable Obbligatorio Extra** | Ogni cartella clip in `05_PROJECTS/` deve generare anche un file **`post-caption.txt`** pronto da copiare con **3 varianti di caption brevi**, tutte contenenti **`@vicityclips`** o **`@iamvicity`** | Specifico per pubblicazione Whop / social |

---

## 2. Grammatica Visiva & Audio Approvata per Vi City

### Layout & Pacing Consigliati (`Layout-And-Reframe-Catalog`)
1. **`a-roll` (Base Studio, `EYE_LINE ~ 0.36–0.38`):** inquadratura pulita `movie-locked-crop` su Vi City (mai micro-panning continuo). **Mai `10+` secondi di camera completamente statica:** se uno shot supera `6–7s` senza `card:` grafiche o reaction shot, inserisci un punch-in pulito (`110–114%`) su cambio frase o punto di enfasi.
2. **`punch-115` (`1.10x–1.14x`):** usato su cambi frase/enfasi oltre `6–7s`, sulle rivelazioni biografiche o per mascherare un jump cut necessario dopo aver tagliato dead air.
3. **Reaction Cut (`0.7s – 1.2s`):** stacco breve su chi ascolta/reagisce (host/co-host) ogni `10–15s` nei passaggi più lunghi per creare respiro e *social proof* senza far sparire la conversazione dal set.
4. **Overlay Discreti (No Full-Screen B-Roll):** se serve mostrare una copertina, un brano, un tweet o un nome citato, usa un **badge o `card:` flottante laterale/superiore** (`<= 35%` dello schermo, fuori dalla faccia e fuori dalla fascia UI destra `x >= 920px`), mantenendo Vi City chiaramente visibile sotto.
5. **Titolo Hook Iniziale (`0.0s – 3.5s`):** banner opzionale a inizio clip (`2` righe concise dentro top/mid safe box `y: 260–900px`, 1 solo accento colore `#EF4444` o `#F59E0B`, senza glow halo) che poi esce pulito quando entra la storia.

### Sottotitoli (`Typography-And-SafeZones`)
- **Posizione & Centraggio X Assoluto:** `y = 1220–1380px` (sicura da UI `y > 1480px`). **Ogni blocco caption (anche da `1` sola parola) deve usare container `width: 100%` e `textAlign: center` esattamente centrato su `x = 540px`** con padding simmetrico `>= 164px` per tenere libera la Right Rail (`x >= 920px`).
- **Densità:** `2–4` parole per schermata sincronizzate a fraseggio naturale; colore **bianco** `#FFFFFF` con contorno/ombra scura neutra leggibile per Vi City, eventuale colore secondario morbido/azzurro chiarissimo solo quando interviene l'Host per distinguere i turni di parola.
- **Enfasi:** evidenziazione selettiva solo sulle parole cardine (o micro-emoji contestuale moderata stile `Ref-005`, max `1` blocco ogni `8–12s` senza spammare ogni battuta).

---

## 3. Struttura Obbligatoria di Ogni Nuova Clip (`05_PROJECTS/ViCity_YYYY-MM-DD_<Slug>/`)

Copia sempre `05_PROJECTS/_TEMPLATE_Project/`, aggiungi il vincolo `"style": "podcast-clip"` e consegna **tutti** questi file:

```text
05_PROJECTS/ViCity_YYYY-MM-DD_<Slug>/
├── brief.md             # Specifico della clip (linka [[ViCity-Campaign-Brief]])
├── style-tokens.json    # 1 accento, safe zones <= 1480px, target -14 LUFS, fade 4ms
├── edit-plan.md         # Contiguo da 0.00s, primo cambio <= 1.2–1.5s, colonna Funzione Retention
├── critic-ledger.md     # Score >= 88/100 + check integrità significato & visibilità Vi City
├── post-caption.txt     # OBBLIGATORIO: 3 varianti pronte da copiare con @vicityclips o @iamvicity
└── out/
    └── final_vicity_<slug>.mp4
```

### Template Obbligatorio per `post-caption.txt`

Ogni `post-caption.txt` generato dagli agenti per questa campagna deve seguire questo formato:

```text
--- VARIANTE 1 (Hook Diretto / Storia) ---
<Frase breve ad alta curiosità (max 12 parole)> 🎙️🔥 @vicityclips @iamvicity #vicity #podcast #hiphop

--- VARIANTE 2 (Citazione / Valore) ---
"<Estratto reale della frase più memorabile della clip>" — @iamvicity 💭 @vicityclips #vicity #motivation #clips

--- VARIANTE 3 (Domanda / Comment Bait Autentico) ---
<Domanda aperta fedele al tema della clip senza clickbait falso> 👀👇 @vicityclips #iamvicity #vicitypodcast
```

---

## 4. Gate Supplementare di Verifica per `critic-gauntlet`

Oltre agli standard di [[Human-Feel-Scorecard]] (`>= 88/100`), una clip **Vi City** è `FAIL` se viola anche uno solo di questi punti:
- [ ] **Hook oltre `2.0s`:** l'aggancio verbale o visivo tarda più di 2 secondi dall'apertura.
- [ ] **Distorsione contesto:** un taglio di silenzio ha unito frasi alterando ciò che Vi City intendeva dire.
- [ ] **Vi City coperto:** blocchi di B-roll pieno schermo `> 2.5s` che nascondono il parlante senza motivo indispensabile.
- [ ] **Musica invadente:** il trending sound sporca le consonanti o supera `-20 dB` relativi alla voce.
- [ ] **Manca `post-caption.txt`** o manca `@vicityclips` / `@iamvicity` nelle 3 varianti.
