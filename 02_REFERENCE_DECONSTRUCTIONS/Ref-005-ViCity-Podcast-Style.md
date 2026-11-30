---
title: "Ref-005 — Vi City Podcast Official Style (Whop Clipping, 36.04s)"
type: reference-deconstruction
category: references
status: active
ref_id: "Ref-005"
archetype: "podcast-clip"
format: "1080x1920@25/1"
duration_s: 36.04
fps_exact: "25/1"
platform: "TikTok / Reels / Shorts"
asl_sec: 9.01
first_change_sec: 1.28
lufs_integrated: -23.6
true_peak_dbtp: -2.0
bpm: 75.9
bpm_estimated: 75.9
palette_accent: "#EF4444"
hook_type: "curiosity-question"
energy: "medium-high"
tags:
  - videocraft
  - reference-deconstruction
  - reverse-engineered
  - vicity
  - podcast
  - whop
updated: 2026-11-28
---

# `Ref-005` — Vi City Podcast Style (`Baller Alert` Reference, `36.04s`)

Deconstruction reale del video esempio ufficiale salvato in `tmp/vicity_esempio.mp4` per la campagna Whop **Vi City Podcast**. Riferimento canonico per stile narrativo autentico ad alta visibilità del soggetto (`94%` di presenza diretta di Vi City a schermo, `0` B-roll coprenti).

Collegamenti: [[_TEMPLATE_Reference]] · [[Retention-Physics]] · [[Anti-Slop-Rules]] · [[Audio-And-Rhythm-Standards]] · [[Layout-And-Reframe-Catalog]] · [[05_PROJECTS/ViCity-Campaign-Brief|ViCity Campaign Brief]].

---

## 1. Scheda Tecnica Misurata (`deconstruct_metrics.json` + FFmpeg)

| Metrica | Valore Misurato Reale | Note Operative |
| :--- | :--- | :--- |
| **Risoluzione & FPS Esatto** | `1080x1920` · `r=25/1` / `avg=25/1` (`CFR=True`) | Sorgente già verticale `9:16` senza VFR |
| **Spazio Colore** | `bt709` (`color_primaries=bt709`) | Nessuna conversione HDR necessaria sul campione |
| **Durata Totale** | `36.04s` (`901` frame @ `25fps`) | Arco narrativo completo (domanda -> origine -> climax spirituale) |
| **Macro-Cut (`pyscenedetect`)** | `4` shot · **`ASL = 9.01s`** (`1.28s`, `14.68s`, `15.56s`) | Salendo a sensibilità `scene > 0.08` emerge `1` micro-cut aggiuntivo su gesto a **`10.00s`** (ASL effettivo `7.21s`) |
| **Primo Cambio Visivo** | **`1.28s`** | Stacco netto dall'Host a Vi City subito dopo la domanda iniziale |
| **Loudness (`ebur128`)** | **`-23.6 LUFS`** · `LRA 14.1 LU` · `True Peak -2.0 dBFS` | Campione grezzo sotto il target social `-14.0 LUFS`; grande escursione vocale naturale |
| **Presenza Vi City a Schermo** | `33.88s / 36.04s` (**`94.0%`**) | `1.28s` Host iniziale + `0.88s` reaction shot Host a `14.68s` |

---

## 2. Analisi dei 4 Pilastri Richiesti (`opening_grid.jpg`, `contact_sheet.jpg`, `jumps_strip.jpg`, `audio.mp3`)

### A. Aggancio nei Primi `1–2` Secondi (`0.00s → 1.28s` + Hook Banner `0.5s → 3.5s`)
- **Frame `0.00s` (Mute-Test vivo):** si apre **senza nero e senza fade-in** sull'Host (`Baller Alert`, cappellino nero girato e t-shirt bianca) col braccio già alzato in movimento verso il microfono, mentre pronuncia la domanda diretta: *"Where'd your name come from?"*.
- **Titolo Hook bicolore al centro (`0.5s – ~3.5s`):** compare un titolo topic fisso su 2 righe esattamente sopra la linea dei sottotitoli:
  - Riga 1 bianca: `WHERE VI CITY`
  - Riga 2 accento rosso (`#EF4444`): `GOT HIS NAME`
  Il titolo resta sovraimpresso anche nei primi secondi della risposta di Vi City e poi scompare prima di `6.5s`, lasciando l'inquadratura pulita.
- **Cut al `1.28s`:** stacco secco sul protagonista Vi City appena l'Host finisce di fare la domanda — l'occhio cambia soggetto entro **`1.28s`**, ancorando immediatamente l'attenzione sulla sua presenza scenica (occhiali scuri, giacca varsity blu, catena, microfono in primo piano).

### B. Stile, Font, Posizione e Comportamento dei Sottotitoli
- **Font & Rendering:** sans-serif extra-bold compatto e largo (stile *Montserrat Black / Impact / Arial Black* maiuscolo) con **contorno nero spesso (`stroke` / hard drop-shadow)** ad altissimo contrasto contro lo studio luminoso, senza glow neon né gradienti sul testo.
- **Codifica Colore per Parlante:**
  - **Host:** testo **azzurro brillante** (`NAME COME FROM?`, `VI CITY` al cut `14.68s`) per distinguere a colpo d'occhio chi interviene.
  - **Vi City:** testo **bianco pieno** (`#FFFFFF`) per tutta la narrazione principale.
- **Posizione Safe Zone:** centrati orizzontalmente a **`~64–68%` dall'alto (`y ≈ 1230–1310px` su `1920px`)**, sopra il microfono/busto ma ben sopra l'area coperta dai pulsanti descrizione/UI di TikTok e Reels (`y > 1480px` sempre libera).
- **Ritmo & Comportamento:** `2–4` parole per blocco sincronizzate esattamente con il fraseggio parlato (niente word-by-word spam isterico da AI), integrate nei momenti salienti da **emoji contestuali** posizionate subito sotto la riga di testo (`🤔❓` sulla domanda, `👶🏼💬` su *"were Chi-City"*, `💯📣` sul nome *"Vi City"*).

### C. Frequenza e Tipo di Tagli, Zoom / Punch-in e Reazioni
- **Disciplina Anti-Slop Visiva (`0` B-roll coprenti):** l'edit **non copre mai** il protagonista con clip stock generiche; la camera resta bloccata in stile `movie-locked-crop` da studio (`1080×1920` pulito, microfono e volto sempre leggibili, `eye_line ~ 0.34–0.38`).
- **Mappa esatta dei tagli (`5` unità narrative reali):**
  1. `0.00 – 1.28s` (`1.28s`): **Domanda Host (`a-roll` medio)** — imposta il Curiosity Gap.
  2. `1.28 – 10.00s` (`8.72s`): **Vi City aneddoto familiare** — racconta la storia della nonna/zie (*"first words were Chi-City"*), tenendo il piano fisso senza zoom artificiali continui mentre gesticola.
  3. `10.00 – 14.68s` (`4.68s`): **Jump-cut interno (`10.00s`) su gesto mano/cambio frase** — taglia lo scarto di pausa sull'attacco *"But LaVelle's my gov name..."* creando una leggera variazione posturale naturale senza effetti artificiali.
  4. `14.68 – 15.56s` (`0.88s`): **Reaction Shot rapido sull'Host (`active-speaker` cut)** — l'Host annuisce confermando *"Vi City"* con emoji `💯📣`: funziona da **re-hook ritmico esatto a metà clip (`~15s`)** e valida socialmente ciò che Vi City sta dicendo.
  5. `15.56 – 36.04s` (`20.48s`): **Monologo continuo payoff** — stacco finale prolungato su Vi City fino alla chiusura potente (*"If I'm here, He exists"*), dove l'intensità emotiva della voce e lo sguardo in camera sostituiscono gli effetti visivi.
- **Caratteristica chiave del ritmo:** pacing organico, **pause espressive naturali rispettate** (es. ~`1.2s` tra *"Chi-City"* e *"I don't know why..."* attorno a `7.1–8.3s`, ~`1.0s` prima di *"the voice..."* attorno a `18.6–19.6s`, `0.79s` prima di *"So if you think..."* attorno a `29.8–30.6s`). Zero taglio frenetico da "robot senza respiro".

### D. Bilanciamento Audio tra Voce di Vi City e Musica / Sound Design
- **Protagonismo vocale assoluto (`Clean Broadcast Voice`):** all'ascolto diretto di `audio.mp3`, il video esempio ufficiale non ha musica di sottofondo pesante né whoosh continui — il parlato da microfono podcast è totalmente pulito, caldo e in primo piano.
- **LRA ampia (`14.1 LU`) & Volume sorgente (`-23.6 LUFS`):** nel campione grezzo il parlato conserva tutta la sua dinamica umana (dalla confidenza morbida iniziale all'enfasi conclusiva), ma risulta sotto lo standard algoritmico social. Nelle clip di produzione derivate (vedi [[05_PROJECTS/ViCity-Campaign-Brief|ViCity Campaign Brief]]) manterremo questa identica **pulizia e priorità totale sul dialogo**, portando però il bus master vocale a **`-14.0 LUFS` (`TP <= -1.0 dBTP`)** con micro-fade `4ms` sui tagli ed eventuale musica/trending sound tenuto rigorosamente basso (`ducking -8 dB` / `-24..-28 LUFS`).

---

## 3. Timeline & Trascrizione Ricostruita (`0.00s → 36.04s`)

| Intervallo | Durata | Parlante / Layout | Testo Chiave & Cue Visivi | Funzione Retention |
| :---: | :---: | :--- | :--- | :--- |
| `0.00 – 1.28` | `1.28s` | Host (`a-roll`) | *"Where'd your name come from?"* · Caption azzurra `🤔❓` + Banner `WHERE VI CITY / GOT HIS NAME` | **Hook Immediato (`< 1.5s`)** |
| `1.28 – 10.00` | `8.72s` | Vi City (`a-roll`) | *"Vi City... story from my grandma, rest in peace... first words were Chi-City"* (`👶🏼💬` a `6.5s`, pausa naturale `7.1–8.3s`) | **Storytelling Personale & Familiarità** |
| `10.00 – 14.68` | `4.68s` | Vi City (`jump cut 10.0s`) | *"But LaVelle's my gov name, and Vi is short for that"* (taglio pulito su gesto mano) | **Rivelazione Identità / Progressione** |
| `14.68 – 15.56` | `0.88s` | Host (`reaction cut`) | *"Vi City!"* con cenno d'assenso · Caption azzurra + `💯📣` | **Re-Hook Studio & Social Proof (~15s)** |
| `15.56 – 36.04` | `20.48s` | Vi City (`a-roll` locked) | *"If Durk and all of them is the voice, I'm the hope of the city... kept movin'... if I'm here, He exists."* | **Climax Emotivo & Payoff Memorabile** |

---

## 4. Regole Estratte per la Campagna Whop (Perché NON sembra AI)

1. **Taglio guidato dal significato, non dal silenzio cieco:** le micro-pause riflessive prima delle punchline emotive restano vive; si rimuove solo il dead air morto prima/dopo le battute utili.
2. **Vi City resta il centro gravitazionale dell'inquadratura:** il re-hook non si fa coprendolo con stock footage di grattacieli o soldi, ma con **reaction shot dell'host (`0.8–1.0s`)**, **micro-punch controllati (`punch-115`)** sulle frasi chiave e **sottotitoli/banner discreti ma leggibili**.
3. **Zero overload sonoro:** i trending sounds o i tappeti beat servono solo a sostenere il mood in basso sotto voce; la voce naturale di Vi City domina sempre il mix.
