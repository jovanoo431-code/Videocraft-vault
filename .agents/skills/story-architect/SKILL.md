---
name: story-architect
description: Generates original 135-160 word (45-52s) YouTube Shorts 3D story scripts following the v5.3 Hyper-Retention 6-Beat structure with ElevenLabs voice tone cues plus high-CTR post-meta.txt (titles, description, tags).
---

# Story Architect (v5.3 — Hyper-Retention 6-Beat 3D Studio)

Crea lo script narrativo e il pack di pubblicazione YouTube per uno Short 3D originale da **45–52 secondi** (`135–160` parole in inglese naturale e serrato, zero premesse lente).

## Struttura Obbligatoria Hyper-Retention a 6 Beat
1. **Beat 1 — Hook Visivo + Verbale Shock (`0–4s`, 12–16w):** Apri subito in media res nel mezzo del caos o con una cifra/evento universale shock (zero saluti, zero premesse).
2. **Beat 2 — Impatto Immediato (`4–12s`, 22–28w):** Cosa succede nei primi 60 secondi reali — conseguenze concrete e visive.
3. **Beat 3 — Scenetta Relatable / Micro-Dialogo Comico (`12–21s`, 26–32w):** Botta e risposta serrato tra 2 personaggi (`[smug]`, `[deadpan]`, `[panicked]`) per `two_shot` + `closeup_reaction`.
4. **Beat 4 — Escalation + Re-Hook Anticipato (`21–29s`, 24–30w, `48–58%` durata totale!):** Svolta improvvisa tipo *"Wait, it gets worse..."* o *"Wait, so what's the real catch?"* tra `0:23–0:29` PRIMA che lo spettatore medio abbandoni (qui va `meta.rehook_drop_s` con drop musicale `-18 dB` da `1.2s`).
5. **Beat 5 — Svelamento del Meccanismo / Effetto Domino (`29–41s`, 30–38w):** La spiegazione vera dietro la storia (max 1 `comic_2d`, schermi grandi e leggibili).
6. **Beat 6 — Paradosso Finale + Comment-Bait Implicito (`41–50s`, 18–26w):** Chiusura secca ad alto rewatch che spinge a commentare o condividere con un amico.

## Output nella Cartella Progetto (`05_PROJECTS/yt_shorts_3d/<slug>/`)
1. **`script.md`**:
   - Testo pulito diviso nei 6 Beat con cue di recitazione inline per ElevenLabs tra parentesi quadre (es. `[excited]`, `[whispering]`, `[deadpan]`) — `voice_pipeline.py` li rimuove automaticamente in modalità `--draft-tts`.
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
