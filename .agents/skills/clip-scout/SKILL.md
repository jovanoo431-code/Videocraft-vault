---
name: clip-scout
description: Fast token-lean scouting of long podcasts or live streams via engine/scout.py, reading compact tmp/<stem>_scout.tsv and slicing selected clips directly to conformed.mp4 + words.tsv.
---

# Clip Scout (v4.0 Long-Form Mining)

Estrae i momenti ad alta retention da episodi podcast o live lunghi senza caricare trascrizioni JSON pesanti nel contesto.

## Workflow
1. **Estrazione Indice Ultra-Compatto:**
   ```powershell
   python engine/scout.py "tmp/<podcast>.mp4"
   ```
   *(Genera `tmp/<stem>_cache.json` una sola volta e produce il TSV compatto `tmp/<stem>_scout.tsv`.)*
2. **Analisi Viralità:**
   Leggi **solo** `tmp/<stem>_scout.tsv` e `campaigns/<id>/campaign.json`. Individua i migliori `6–8` segmenti autocontenuti (`campaign.duration_s.min .. max`) con hook immediato nei primi `1–2s` e alto potenziale su TikTok/Reels/Shorts.
3. **Proposta Numerata all'Utente:**
   Presenta la tabella (ID, titolo hook proposto 2 righe, `inizio → fine` + durata, frase d'apertura, voto `1–10`) e attendi la scelta.
4. **Estrazione & Conform Diretto della Clip Scelta:**
   ```powershell
   python engine/scout.py "tmp/<podcast>.mp4" --slice "<START>" "<END>" --campaign <id> --slug <clip_slug>
   ```
   Produce direttamente `conformed.mp4` (`30/1 CFR BT.709`) e `words.tsv` (`< 3KB`) pronti per `clip-producer`.
