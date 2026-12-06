# VideoCraft-Vault v4.0 — Lean Multi-Campaign Factory

Fabbrica short-form 9:16 (**TikTok / Instagram Reels / YouTube Shorts / Whop**) plug-and-play per cambiare video di riferimento, sorgente podcast/live e brand rules in pochi minuti — con **zero screenshot salvati per clip**, **zero file Markdown duplicati (`1 clip = clip.json + post-caption.txt`)**, **`-80/-85%` token per clip** ed un unico progetto **`engine/remotion/`** condiviso.

---

## Architettura v4.0 (Plug-and-Play)

```text
  campaigns/<campaign_id>/             engine/ (Motore Unico)               05_PROJECTS/<campaign>/<slug>/
  ├── campaign.json (regole Whop)  ──▶  ├── CHEATSHEET.md (<= 2KB)      ──▶ ├── conformed.mp4
  ├── style.json    (DNA visivo)       ├── onboard_campaign.py              ├── words.tsv (< 3KB)
  └── cameras.json  (crop locked)      ├── scout.py + valley_snap.py        ├── clip.json (Single Truth)
                                       ├── sanitize_clip.py + qc_gate.py    ├── post-caption.txt (3 var.)
                                       ├── render_clip.py (--skip-base)     └── out/final_<slug>.mp4
                                       └── remotion/ (UniversalOverlay)
                                                                            └── 05_PROJECTS/TRACKER.md
```

### Skills Antigravity Attive (Solo 3 Essenziali)
1. **`campaign-onboarder`**: clona stile + inquadrature di una nuova campagna in `campaigns/<id>/` usando `engine/onboard_campaign.py` e 2 strisce temporanee auto-rimosse.
2. **`clip-scout`**: scova i 6–8 momenti migliori da un podcast/live tramite `tmp/<stem>_scout.tsv` compatto ed estrae slice conformati con `words.tsv`.
3. **`clip-producer`**: legge **solo** `engine/CHEATSHEET.md`, `campaigns/<id>/*.json` e `words.tsv` → scrive `clip.json` + `post-caption.txt` → gate `sanitize_clip.py` → `render_clip.py` → `qc_gate.py` (`READY_FOR_WHOP` + update [[05_PROJECTS/TRACKER|TRACKER.md]]).

---

## I 3 Comandi Rapidi Operativi (Windows PowerShell & macOS/Linux)

### 1. Cambiare Campagna (Nuovo Reference + Nuovo Podcast + Brand Kit)
```powershell
python engine/onboard_campaign.py --id mio_show --reference path/ref.mp4 --source path/podcast.mp4 --tags "@handle1" --assets-dir "03_CURATED_ASSETS/overlays/mio_show"
```

### 2. Fare Scouting & Tagliare lo Slice Pronto con `words.tsv`
```powershell
python engine/scout.py "tmp/podcast.mp4"
python engine/scout.py "tmp/podcast.mp4" --slice "00:12:30" "00:13:20" --campaign mio_show --slug clip_01
```

### 3. Validare, Renderizzare & Promuovere a `READY_FOR_WHOP`
```powershell
python engine/sanitize_clip.py "05_PROJECTS/mio_show/clip_01"
python engine/render_clip.py "05_PROJECTS/mio_show/clip_01" --snap-valley --update-tracker
```
*(Per testare varianti Hook A/B senza ri-renderizzare il video base: usa `--keep-base` sul primo render e `--variant b --skip-base` sul secondo, oppure `python engine/render_batch.py`.)*

---

## Diagnostica & Pulizia Disco
```powershell
node .agents/skills/remotion-motion-craft/scripts/check-env.mjs
python engine/cleanup.py --dry-run
```

Mappa completa del Knowledge Graph Obsidian: [[INDEX]].
