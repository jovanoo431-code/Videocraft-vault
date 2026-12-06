---
name: campaign-onboarder
description: Fast v4.0 onboarding that clones any viral reference clip and podcast/source video into campaigns/<id>/{campaign.json,style.json,cameras.json} using engine/onboard_campaign.py and 2 temporary preview strips (auto-cleaned).
---

# Campaign Onboarder (v4.0 Plug-and-Play Setup)

Attiva questa skill quando l'utente avvia una nuova campagna Whop/social oppure cambia video di riferimento e/o sorgente podcast/live.

## Token & Disk Budget
- **Zero Markdown pesanti:** genera solo i 3 file JSON in `campaigns/<id>/`.
- **Zero screenshot persistenti:** usa `--keep-preview` solo durante la calibrazione visiva e lascia poi pulire i 2 JPG temporanei in `tmp/`.

## Workflow
1. **Analisi Automatica & Strisce Temporanee:**
   ```powershell
   python engine/onboard_campaign.py --id <campaign_id> --reference <ref.mp4> --source <podcast.mp4> --tags "@handle1" --assets-dir "03_CURATED_ASSETS/overlays/<campaign_id>" --keep-preview
   ```
   *(Se passato `--assets-dir`, converte eventuali `.webp` statici in `.png` lossless, registra gli asset in `03_CURATED_ASSETS/assets_index.json` e popola `brand_requirement` in `campaign.json`.)*
2. **Calibrazione Rapida Visiva (1 sola lettura):**
   - Guarda `tmp/onboard_<id>_ref_strip.jpg` per verificare: `banner_mode` (`bicolor-2line` / `pill-tag` / `headline-box` / `none`), `caption_mode` (`clean-block` / `active-word` / `editorial-minimal` / `dim-highlight` / `pill-box`), accenti hex (`<= 2`), posizione `caption_y_px` / `banner_y_px`.
   - Guarda `tmp/onboard_<id>_cam_grid.jpg` con linee `EYE_LINE = 0.38` per confermare o rifinire i crop bloccati (`host`, `guest_aroll`, `guest_punch` `110–114%`, `split_50_50`) dentro `campaigns/<id>/cameras.json`.
3. **Finalizzazione & Pulizia Immediata:**
   - Aggiorna se necessario `campaigns/<id>/{campaign.json,style.json,cameras.json}` e rimuovi subito `tmp/onboard_<id>_*.jpg` (o esegui `python engine/cleanup.py`).
