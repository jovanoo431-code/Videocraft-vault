# VideoCraft-Vault v2.0

Sistema operativo di **produzione video AI-assisted** di qualità editoriale umana (clipping 9:16, talking-head, podcast multi-speaker, commentary essay, beat-edit stilizzati e launch film), progettato per operare simultaneamente su tre livelli integrati:

1. **Obsidian Knowledge Graph** ([[INDEX]]): note collegate via `[[wikilink]]` e metadati **Dataview-ready** per esplorare regole costituzionali, grammatica del moto, decostruzioni di video virali e registri di qualità.
2. **Sistema Multi-Agente Nativo Antigravity** (`.agents/skills/`): separazione rigida di responsabilità **`Director → Builder → Critic`** (`builder ≠ judge`) con hard gate di approvazione umana prima di ogni render costoso.
3. **Engine Deterministico di Produzione & Reverse-Engineering** (`scripts/`): conform VFR/HDR → **CFR SDR BT.709**, auto-decostruzione virale (`PySceneDetect` + `librosa` + `ebur128` + contact sheet), linting statico anti-slop e QC report oggettivo con **patch chirurgico su intervallo**.

---

## Architettura End-to-End (v2.0)

```text
  [VIDEO VIRALE DI RIFERIMENTO]                  [GIRATO GREZZO + BRIEF]
               │                                            │
               ▼                                            ▼
  scripts/deconstruct_reference.py               scripts/conform_media.py
  (PySceneDetect/FFmpeg + librosa + ebur128)     (VFR/HDR -> CFR SDR BT.709 + rate TB-2)
               │                                            │
               ▼                                            ▼
  skill: reference-deconstructor                 FASE 1 — skill: video-director
  -> 02_REFERENCE_DECONSTRUCTIONS/Ref-XXX.md     -> brief.md + style-tokens.json + edit-plan.md
                                                 -> node scripts/lint_edit.mjs (0 errors)
                                                 -> HARD GATE: Approvazione Umana Obbligatoria
                                                            │
                                                            ▼
                                                 FASE 2 — BUILDERS SPECIALIZZATI
                                                 ├── talking-head-cutter (DeepFilterNet3 + Silero VAD + ASD/movie reframe + -14 LUFS)
                                                 ├── remotion-motion-craft (Remocn MCP + markEmphasis + --sparse + verify-frames)
                                                 └── nle-pro-bridge (DaVinci Resolve FCPXML/LUT · After Effects · Premiere IT/ML)
                                                            │
                                                            ▼
                                                 FASE 3 — skill: critic-gauntlet (builder ≠ judge)
                                                 -> python scripts/build_qc_report.py
                                                 -> Visual/Pacing Checklists + Human-Feel-Scorecard (soglia >= 88/100)
                                                 -> Sotto 88 o P0: critic-ledger.md + patch chirurgico sull'intervallo
```

---

## Quickstart Comandi Rapidi (Windows PowerShell & macOS/Linux)

### 0. Diagnostica Macchina Locale
```powershell
node scripts/check_env.mjs
node .agents/skills/remotion-motion-craft/scripts/check-env.mjs
```

### 1. Workflow A — Reverse-Engineering di un Video Virale
```powershell
# Estrae cut list, ASL, BPM, LUFS, contact sheet e crea bozza Dataview-ready
python scripts/deconstruct_reference.py path/to/viral_clip.mp4 --out 02_REFERENCE_DECONSTRUCTIONS/Ref-005-MyReference.md
```
Poi attiva la skill `reference-deconstructor` per far compilare all'agente layout, SFX, curve di tensione e *"Perché NON sembra AI"*.

### 2. Workflow B — Produzione Video End-to-End
```powershell
# 1) Conform non distruttivo in CFR SDR BT.709 + analisi picchi/silenzi
python scripts/conform_media.py footage/raw_clip.mp4

# 2) Validazione deterministica di style-tokens.json, edit-plan.md e Remotion TSX
node scripts/lint_edit.mjs 05_PROJECTS/my-project/
node scripts/lint_edit.mjs 06_GOLDEN_EXAMPLES/

# 3) QC oggettivo post-render per Critic Gauntlet (contact_sheet, opening, cuts, transition-frames, ebur128, frozen-time)
python scripts/build_qc_report.py renders/clip-v1.mp4 --out 05_PROJECTS/my-project/work/qa
```

---

## Provenienza Upstream (`_upstream/`, isolata dal Vault via `.gitignore`)

| Repository | Stato | Commit | Contributo Chiave Estratto in v2.0 |
|---|---|---|---|
| `echris6/motion-video-kit` | Clonato | `e4b1c00` | Gauntlet Loop (`builder ≠ judge`), 6 regole Motion Grammar, back-timing musica, spectral SFX solving, `frozen-time` |
| `kajisho5/remotion-ffmpeg-skill` | Clonato | `0ec9a0f` | Conform VFR/HDR → CFR SDR BT.709, rate esatto TB-2 (`30000/1001`), `--sparse` packing, determinismo ADR-0001 |
| `kajisho5/ffmpeg-skill` | Clonato | `a2ecaa7` | Contratti deterministici FFmpeg, guardie alpha/VFR/HDR, MCP server stdio 42 tool |
| `Remocn/remocn` | Clonato | `63cf48b` | Craft rules anti-slop (no glow halo, no gradient text, no ALL-CAPS decorativo, 1 accent), MCP live `remocn.dev/mcp`, `scene-reviewer` 3-frame beat check |
| `neutral-Stage/remotion-captioneer` | Clonato | `e86e738` | `markEmphasis` acustico (`stretchFactor 1.8`, `loudFactor 1.6`, `maxPerSegment 2`), `fontBoost: 1.15` layout-safe |
| `MendesCorporation/ai-promo-video` | Clonato | `91e43c7` | Patch chirurgico per intervallo (`rangeStart..rangeEnd`), separazione ambient/story rig, `continuousCameraPath` |
| `petergyang/video-short` | Clonato | `53a869f` | Hook 0–3s, Mute-Test, visual change `<1s`, `receipt:` cropped, `page:` drift, `card:` cumulativa |
| `social-media-skills/video-editing-skill` | Clonato | `f94d051` | Flusso `edit-plan.md` pre-render, tagli audio-aware, micro-fade `4ms`, punch-in, catena vocale 6 stadi `-14 LUFS`, `cuts.jpg` |
| `remotion-dev/skills` | Clonato | `a3f4098` | `BasicCaptions` nel `<Sequence>` condiviso, `TransitionSeries`, `Easing.bezier`/`spring`, `perceptual-scale`, export `.otio` |
| `wassermanproductions/unofficial-davinci-mcp` | Clonato | `22580fb` | Pre-cut percettivo `-1/-2f` su moto, curva densità Intro→Drop (`1–3` vs `8–16`), `cut_music`, ducking `0.3s/0.5s`, `lab_histogram` LUT, FCPXML interchange |
| `KazKozDev/auto-vertical-reframe` | Clonato | `1556b3c` | Preset `movie` (`camera_mode=locked`, zoom `1.00`, hard cut su cambio shot), `talking_head`, `sports`, YOLOv11+ByteTrack |
| `Viraj-rana/speakframe` | Clonato | `6549e88` | Active Speaker Detection (audio + labiale) per `active-speaker-split` su podcast multi-soggetto |
| `fadhiilahahmadzikri/mortemtrimmer` | Clonato | `e8ca49f` | Architettura DeepFilterNet3 (`48kHz`) + Silero VAD v6.2 (`16kHz`, `min_silence 0.5s`, `pad 0.2s`), guardie non-distruttive |
| `Rajbharti06/Ultimate-Video-Editing-Skills` | Clonato | `7d0af0d` | Struttura narrativa 3 Atti, curve di densità/emozione, pattern interrupt e pacing recipes |
| `KyaniteLabs/kinocut` | Clonato | `c890db7` | 8 famiglie MCP tipizzate + hot-path (205 op), human gates, `music_grid` beat-locked |
| `kumoproductions/mcp-aftereffects` | Clonato | `73fea51` | `ae_context` → `ae_catalog` → `ae_do(batch.run)` undo-atomico, worker instances, `ae_render_frame` OCIO |
| `Immersive-Media-Technologies/premiere-mcp-imt` | Clonato | `ce661b3` | Supporto nativo UI multilingua/Italiano (`matchName` + vision), `create_sequence_checkpoint`, `pr_export_frame` |
| `luminexlabs-io/antigravity-remotion-skill` | **Fallito** (`exit 128`) | — | Repo privato/rimosso su GitHub (`terminal prompts disabled`). Ricostruito in `.agents/skills/remotion-motion-craft/` combinando `remotion-ffmpeg-skill`, `remocn`, `remotion-captioneer`, `remotion-skills` e `motion-video-kit` con attribuzioni MIT. |
