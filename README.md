# VideoCraft-Vault v5.0 — Lean Clip Factory & 3D Viral Shorts Studio

Fabbrica short-form 9:16 (**TikTok / Instagram Reels / YouTube Shorts / Whop**) con **due pipeline modulari parallele**:
- **v4.1 Podcast/Whop Factory:** cambia reference, sorgente podcast e brand kit in pochi minuti (`1 clip = clip.json + post-caption.txt`).
- **v5.0 3D Viral Shorts Studio:** produce YouTube Shorts 3D originali da 60–75s in Blender EEVEE (`hybrid_textured` / `cel_comic`) + Geometry Nodes + compilazione caption 0-token (`viral-3d-pop`) + cutaway `ComicImpactCard` + Hash-Caching per singolo shot.

---

## Architettura Unificata (v4.1 + v5.0)

```text
  [v4.1 Whop Clips]                    engine/ (Motore Unico)               [v5.0 YouTube 3D Shorts]
  campaigns/<id>/                ──▶   ├── CHEATSHEET.md / STORY_CHEATSHEET  ◀──  script.md + voice_pipeline.py
  ├── campaign/style/cameras           ├── render_clip.py / render_story.py       ├── words.tsv + speech_envelope.json
  └── 05_PROJECTS/<id>/<slug>/         ├── blender_studio/ (7 env, 9 scr)         ├── storyboard.json (Stage Anchors)
                                       ├── compile_story_captions.py (0 tok)      └── out/final_<slug>.mp4
                                       ├── sanitize_clip / sanitize_story
                                       └── remotion/ (UniversalOverlay)     ──▶  05_PROJECTS/TRACKER.md
```

### Skills Antigravity Attive
- **Podcast v4.1:** `campaign-onboarder`, `clip-scout`, `clip-producer`, `nle-pro-bridge`
- **3D Shorts v5.0:** `story-architect` (script 7-Beat + CTR meta) · `story-producer` (storyboard Stage Anchors + 1-grid `--precheck` + cached `--render`)
*(Le 5 skill legacy v2 sono archiviate in `.agents/skills/_legacy_v2/`.)*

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

## I 3 Comandi Rapidi per 1 Short 3D Reale da 70s (`v5.0`)
```powershell
python engine/voice_pipeline.py --out-dir "05_PROJECTS/yt_shorts_3d/mio_short" --script "05_PROJECTS/yt_shorts_3d/mio_short/script.md" --draft-tts
python engine/render_story.py "05_PROJECTS/yt_shorts_3d/mio_short" --precheck
python engine/render_story.py "05_PROJECTS/yt_shorts_3d/mio_short" --render --keep-cache --update-tracker
```

## Diagnostica & Pulizia Disco
```powershell
node engine/remotion/scripts/check-env.mjs
node engine/remotion/scripts/lint-rules.mjs engine/remotion/src
python engine/cleanup.py --dry-run
```

Mappa completa del Knowledge Graph Obsidian: [[INDEX]].
