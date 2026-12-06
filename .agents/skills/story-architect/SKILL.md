---
name: story-architect
description: Generates original 180-215 word (60-75s) YouTube Shorts 3D story scripts following the 7-Beat retention structure with ElevenLabs voice tone cues plus high-CTR post-meta.txt (titles, description, tags).
---

# Story Architect (v5.0 — 3D Viral Shorts Studio)

Crea lo script narrativo e il pack di pubblicazione YouTube per uno Short 3D originale da **60–75 secondi** (`180–215` parole in inglese naturale e serrato, zero fuffa).

## Struttura Obbligatoria a 7 Beat
1. **Beat 1 — Hook + Open Loop (`0–6s`, 15–22w):** Premessa paradossale o cifra shock + promessa di svelamento (nessun saluto, parti in media res).
2. **Beat 2 — Fatto Reale (`7–15s`, 22–30w):** Dato reale/storico/tecnico che ancora la storia alla realtà.
3. **Beat 3 — Scenetta con Micro-Dialogo Comico (`15–26s`, 30–38w):** Botta e risposta rapido tra 2 personaggi (`[smug]`, `[deadpan]`, `[panicked]`) con gag visiva.
4. **Beat 4 — Escalation Numerica Visiva (`26–40s`, 35–42w):** Numeri che crescono/crollano rapidamente su schermi 3D e pile di oggetti.
5. **Beat 5 — Climax + Domanda Re-Hook (`40–54s`, 32–38w):** Punto di rottura + domanda netta tipo *"Wait, so what's the actual catch?"* (qui andrà `meta.rehook_drop_s` con drop musicale `-18 dB`!).
6. **Beat 6 — Svelamento del Meccanismo (`54–63s`, 22–28w):** La spiegazione vera dietro la storia.
7. **Beat 7 — Paradosso Finale da Rewatch/Commenti (`63–72s`, 18–24w):** Chiusura circolare o twist che spinge al commento e al loop verso l'Hook.

## Output nella Cartella Progetto (`05_PROJECTS/yt_shorts_3d/<slug>/`)
1. **`script.md`**:
   - Testo pulito diviso nei 7 Beat con cue di recitazione inline per ElevenLabs tra parentesi quadre (es. `[excited]`, `[whispering]`, `[deadpan]`) — `voice_pipeline.py` li rimuove automaticamente in modalità `--draft-tts`.
2. **`post-meta.txt`**:
   - `--- 3 TITOLI YOUTUBE ALTA CTR (<= 55 char) ---`
   - `--- DESCRIZIONE YPP-SAFE ---` (2-3 frasi ad alta curiosità + disclaimer creativo sintetico se storia ipotetica)
   - `--- TAGS ---` (8–12 keyword mirate separate da virgola + `#shorts`).

## Passo Successivo
Se hai già la voce reale (ElevenLabs):
```powershell
python engine/voice_pipeline.py --out-dir "05_PROJECTS/yt_shorts_3d/<slug>" --audio "<voce.mp3>"
```
Se vuoi testare subito pacing e precheck 3D gratis a 0 crediti:
```powershell
python engine/voice_pipeline.py --out-dir "05_PROJECTS/yt_shorts_3d/<slug>" --script "05_PROJECTS/yt_shorts_3d/<slug>/script.md" --draft-tts
```
Poi passa a **`story-producer`**.
