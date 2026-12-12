---
name: story-architect
description: Generates original YouTube Shorts scripts following either the v7.0 Living Cartoon 3-Act Viral Story format (55-75s Shorts or 90-165s Mini-Stories, Afterhour Theory style) or the v6.0 6-Beat 3D structure, with conversational prosody tags and high-CTR post-meta.txt.
---

# Story Architect (v7.0 — Living Cartoon 3-Act & Viral Shorts Engine)

Crea lo script narrativo e il pack di pubblicazione YouTube per **FailState** in inglese naturale, ironico e conversazionale (MAI tono da telegiornale).

## Formato A — "Living Cartoon Experiment / 3-Act Viral Story" (v7.0 Default)
Supporta sia **Shorts serrati (`55–75s`, 150–210 parole)** sia **Mini-Storie virali a 3 Atti (`90–165s`, 240–440 parole)** stile *Afterhour Theory* (sotto il limite ufficiale YouTube Shorts 3 minuti):

1. **Atto 1 — Hook Tribale + Regole da Gioco + Open Loop (`0–22%`):**
   - Apri subito con fazioni/brand riconoscibili (`brand_board_4` + `multi_town_aerial`), una regola visiva immediata (es. barra energia, soldi, o punteggio), il bottone `START` e una domanda aperta secca (`WHO WINS?`).
   - Tono `[excited]`, zero saluti o premesse lente.
2. **Atto 2 — Classifica / Escalation a Gag Fisiche (`22–68%`):**
   - Ritmo serrato con commenti ironici umani a caldo (`[deadpan_joke]`), cartelli brevi a max 2–3 parole (`183 CRIMES`, `DAY 4`), fuoco, risse, occhiali da sole e naso di Pinocchio.
   - Usa numeri concreti in parole o cifre pulite (`183`, `DAY 4`, `$100`) che verranno resi in cifre nette dalle caption.
3. **Atto 3 — Reset/Twist + Protagonista con un Nome (`68–100%`):**
   - Cambia improvvisamente la regola (es. `iron_gate_open`, tutte le fazioni insieme, `twist_drop_s` con drop musicale).
   - Zooma su **1 personaggio con un nome proprio** (es. *Leo*, *Kade*, *Mia*) con un mini arco emotivo su tono `[sad_story]` e chiudi con una battuta finale memorabile ad alto rewatch!

## Formato B — Dark Tech 6-Beat (v6.0 Legacy, `45–52s`, 135–160 parole)
- Beat 1 (`0–4s`) -> Beat 2 (`4–12s`) -> Beat 3 (`12–21s`) -> Beat 4 Re-Hook (`21–29s`, `48–58%`) -> Beat 5 (`29–41s`) -> Beat 6 (`41–50s`).

## Tag Prosodici Inline in `script.md` (`voice_pipeline.py`)
Inserisci i tag a inizio riga per dare ritmo umano e ironico (vengono rimossi automaticamente dal testo parlato e tradotti in rate/pitch neurali):
- `[excited]` (`rate="+14%", pitch="+2Hz"`): hook iniziale, momenti di caos e classifiche veloci.
- `[deadpan_joke]` (`rate="+6%", pitch="-2Hz"`): commenti sarcastici/ironici a caldo.
- `[sad_story]` (`rate="+2%", pitch="-3Hz"`): Atto 3 emozionale sul protagonista con nome.
- `[whispering]` / `[rehook]` (`rate="+4%", pitch="-3Hz"`): svolta improvvisa / cambio regola.

## Output nella Cartella Progetto (`05_PROJECTS/yt_shorts_3d/<slug>/`)
1. **`script.md`**: testo pulito diviso per Atti/Beat con tag prosodici inline.
2. **`post-meta.txt`**:
   - `--- 3 TITOLI YOUTUBE ALTA CTR (<= 55 char) ---`
   - `--- DESCRIZIONE YPP-SAFE ---`
   - `--- TAGS ---` (8–12 keyword mirate + `#shorts`).

## Passo Successivo
```powershell
python engine/voice_pipeline.py --out-dir "05_PROJECTS/yt_shorts_3d/<slug>" --script "05_PROJECTS/yt_shorts_3d/<slug>/script.md" --draft-tts
```
(Oppure `--audio "<voce.mp3>"` per voce reale ElevenLabs.) Poi passa a **`story-producer`**.
