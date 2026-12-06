---
name: reference-deconstructor
description: Reverse-engineers benchmark vertical or promo videos into structured, Dataview-ready Obsidian Markdown sheets inside 02_REFERENCE_DECONSTRUCTIONS/ by combining deterministic FFmpeg/scene metrics with visual contact-sheet critique.
---

# Reference Deconstructor *(Legacy v2.0 — Sostituito in v4.0 da `campaign-onboarder`)*

> [!NOTE] Percorso snello v4.0
> Per creare rapidamente nuove campagne plug-and-play in `campaigns/<id>/`, usa `.agents/skills/campaign-onboarder/SKILL.md` (`python engine/onboard_campaign.py`). Questa skill resta solo come archivio consultivo Obsidian.

Trasforma qualsiasi video di riferimento ad alte prestazioni (MP4/MOV) in conoscenza azionabile per Obsidian e per `video-director`, estraendo parametri misurabili invece di aggettivi vaghi.

## Goal

Generare e completare una scheda canonica `02_REFERENCE_DECONSTRUCTIONS/Ref-NNN-<Slug>.md` conforme a [[_TEMPLATE_Reference]], popolata con telemetria reale estratta da `scripts/deconstruct_reference.py`, analisi visiva sui frame chiave (Mute-Test, layout, tipografia, palette) e regole riusabili per i prossimi edit.

## Prerequisites

1. Video sorgente locale scaricato o fornito dall'utente (`*.mp4`, `*.mov`, `*.mkv`).
2. Ambiente pronto verificato via `node scripts/check_env.mjs` (`ffmpeg`/`ffprobe` obbligatori; `scenedetect`, `librosa`, `Pillow` raccomandati ma con fallback puro FFmpeg integrato).
3. Lettura di [[_TEMPLATE_Reference]] per rispettare tutti i campi Dataview richiesti (`ref_id`, `archetype`, `duration_s`, `fps_exact`, `asl_sec`, `first_change_sec`, `lufs_integrated`, `true_peak_dbtp`, `bpm_estimated`, `palette_accent`, `status`).

## Workflow Step-by-Step

1. **Analisi Deterministica:**
   Esegui:
   `python scripts/deconstruct_reference.py <path_video> --slug <Slug> --ref-id Ref-NNN [--bpm <bpm_noto>]`
   Lo script produce dentro `<out_dir>`:
   - `deconstruct_metrics.json` (stream rate esatto `avg_frame_rate`/`r_frame_rate`, VFR/HDR check, shot list e ASL, intro vs drop shot density, `-14`/`ebur128` integrated LUFS & True Peak, stima BPM/onset),
   - `opening_grid.jpg` (frame ravvicinati `0.0s .. 3.0s`),
   - `contact_sheet.jpg` (panoramica completa dell'intera durata),
   - bozza `02_REFERENCE_DECONSTRUCTIONS/Ref-NNN-<Slug>.md`.
2. **Ispezione Visiva Mute-Test (`opening_grid.jpg`):**
   Osserva l'immagine generata senza audio e rispondi con timestamp reali a:
   - Cosa succede al frame `0.0s` (nessun fade-in)?
   - A che decimo di secondo avviene il **primo cambio visivo netto**?
   - Quale dispositivo tratteneva l'attenzione nei primi 3 secondi (movimento, numero, testo contrastato, taglio fisico)?
3. **Analisi Grammatica Motoria & Craft (`contact_sheet.jpg`):**
   Identifica e annota nella scheda:
   - Archetipo prevalente (`talking-head`, `podcast-clip`, `faceless-commentary`, `stylized-beat`, `product-launch`),
   - Alternanza layout (`a-roll` / `punch` / `split` / `b-roll`),
   - Gerarchia tipografica, `caption_y`, presenza o assenza di gradient-text/glow-halo/accenti multipli,
   - Comportamento reframe (`locked` su taglio vs tracking continuo).
4. **Completamento Scheda & Collegamenti Vault:**
   Sostituisci tutti i segnaposto `TODO` nella bozza `Ref-NNN-<Slug>.md`, aggiungi timestamp concreti nella Timeline Decostruita e verifica le relazioni verso `00_CONSTITUTION/` e `01_MOTION_GRAMMAR/`.
5. **Indicizzazione in Vault:**
   Se la scheda viene promossa a `status: canonical`, verifica che `[[INDEX]]` o le query Dataview la intercettino correttamente senza wikilink rotti.

## Hard Constraints

- **Mai inventare numeri** (`ASL`, `LUFS`, `True Peak`, `BPM`, `fps`): ogni valore numerico in frontmatter deve provenire da `deconstruct_metrics.json` o da ispezione diretta dei frame.
- **Preserva media originali e `contact_sheet.jpg` fuori da Git**: le immagini/clip temporanee di analisi restano in `tmp/` o in una sottocartella ignorata, mai committate nella root Vault.
- **Nomi coerenti:** ogni nuova scheda deve chiamarsi `Ref-NNN-<Slug>.md` e includere YAML frontmatter completo per Dataview.

## Verification Gate

- [ ] `02_REFERENCE_DECONSTRUCTIONS/Ref-NNN-<Slug>.md` possiede tutti i campi YAML frontmatter di [[_TEMPLATE_Reference]] compilati senza `TODO` o `null` indebiti.
- [ ] `deconstruct_metrics.json`, `opening_grid.jpg` e `contact_sheet.jpg` sono stati letti realmente prima della stesura narrativa.
- [ ] Zero ``[[wikilink]]`` rotti nel file generato.
