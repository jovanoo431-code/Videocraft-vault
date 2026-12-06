---
title: "VideoCraft-Vault v4.0 — Lean Multi-Campaign Factory (MOC)"
type: moc
category: navigation
status: active
tags: [videocraft, moc, obsidian, antigravity, v4, dataview]
updated: 2026-12-01
---

# VideoCraft-Vault v4.0 — Lean Multi-Campaign Factory (MOC)

Indice centrale del Knowledge Graph e della fabbrica short-form multi-campagna zero-bloat (**`1 Clip = clip.json + post-caption.txt`**).

---

## Motore & Campagne v4.0 (`engine/` & `campaigns/`)

- **`engine/CHEATSHEET.md`** — Unico file regole `<= 2.0 KB` per produzione quotidiana (`clip-producer`).
- **Campagne plug-and-play (`campaigns/`)**: `_TEMPLATE_campaign/` · `vicity/` · `patricia/` (`campaign.json`, `style.json`, `cameras.json`).
- **Pipeline deterministica (`engine/`)**: `onboard_campaign.py` · `scout.py` · `analyze_audio_words.py` · `valley_snap.py` · `map_timeline.py` · `sanitize_clip.py` · `render_clip.py` · `render_batch.py` · `qc_gate.py` · `cleanup.py`.
- **Remotion Condiviso (`engine/remotion/`)**: `UniversalOverlay` dinamico via `--props` (`HookBanner`, `SmartCaptions` [`dim-highlight`/`pill-box`/`clean-block`], `SpeakerLowerThird`, `InterstitialScene`, `ChevronListCallout`, `BrandOutroAndWatermark`, `ProgressCard`, `QuoteReceiptCard`, `StatCallout`).
- **Registro Centrale Performance & QC:** [[05_PROJECTS/TRACKER|TRACKER.md]]

---

## 00 — Costituzione (Archivio Canonico)

- [[Anti-Slop-Rules]] — Craft Rules (zero glow halo, gradient text, linear easing, max 1 accent), determinismo `@remotion/random` & rate TB-2.
- [[Retention-Physics]] — Hook `0–3s`, Mute-Test, visual change `<1.0s`, re-hook, limiti `frozen-time` e camera statica `< 6.5s`.
- [[Editorial-Story-Psychology]] — *Rule of Six*, J/L-cut, varianza ASL e pause umane naturali.
- [[Audio-And-Rhythm-Standards]] — `-14 LUFS`, `TP <= -1.0 dBTP`, ducking `-8 dB`, micro-fade `4–15ms`.

## 01 — Motion Grammar & Color Science

- [[Easing-And-Springs]] · [[Five-Layer-Compositing]] · [[Typography-And-SafeZones]] · [[Layout-And-Reframe-Catalog]] · [[Color-And-Texture-Science]].

## 02 — Reference Deconstructions (Archivio Reference)

- [[_TEMPLATE_Reference]] · [[Ref-001-Podcast-Contrarian-Receipt]] · [[Ref-002-Faceless-Commentary-Essay]] · [[Ref-003-HyperPaced-Stylized-BeatEdit]] · [[Ref-004-Cinematic-Product-Launch]] · [[Ref-005-ViCity-Podcast-Style]].

## 03 — Curated Assets

- [[03_CURATED_ASSETS/README|Curated Assets Guide]] · `03_CURATED_ASSETS/assets_index.json`

## 04 — Critic Rubrics

- [[Visual-QC-Checklist]] · [[Pacing-And-Audio-QC-Checklist]] · [[Human-Feel-Scorecard]]

## 05 — Progetti & Template

- [[05_PROJECTS/TRACKER|TRACKER — Registro Centrale Clip]]
- [[05_PROJECTS/ViCity-Campaign-Brief|Vi City Podcast — Whop Clipping Campaign Brief]] (profilo storico v2.0 migrato in `campaigns/vicity/`)
- [[05_PROJECTS/_TEMPLATE_Project/brief|Template Legacy (brief.md)]] · [[05_PROJECTS/_TEMPLATE_Project/edit-plan|edit-plan.md]] · [[05_PROJECTS/_TEMPLATE_Project/critic-ledger|critic-ledger.md]] · [[05_PROJECTS/_TEMPLATE_Project/post-mortem|post-mortem.md]]

## 06 — Golden Examples

- [[06_GOLDEN_EXAMPLES/README|Golden Examples Guide]]
- [[06_GOLDEN_EXAMPLES/Golden-01-Viral-Podcast-Clip/edit-plan|Golden-01]] · [[06_GOLDEN_EXAMPLES/Golden-02-HighRetention-Commentary/edit-plan|Golden-02]] · [[06_GOLDEN_EXAMPLES/Golden-03-BeatSynced-Stylized-Edit/edit-plan|Golden-03]] · [[06_GOLDEN_EXAMPLES/Golden-04-Studio-Promo-Motion/edit-plan|Golden-04]]

---

## Tooling & Skills Antigravity v4.0

- **Skills Attive v4.0 (`.agents/skills/`):** `campaign-onboarder`, `clip-scout`, `clip-producer`, `nle-pro-bridge`. *(Archiviate v2.0: `reference-deconstructor`, `video-director`, `talking-head-cutter`, `remotion-motion-craft`, `critic-gauntlet`.)*
- [[MCP_SETUP]] — Configurazione MCP opzionale NLE / Remocn.

---

## Query Dataview Pronte (Obsidian Plugin: Dataview)

```dataview
TABLE campaign AS "Campagna", status AS "Stato", qc_score AS "QC", duration_s AS "Durata", lufs AS "LUFS"
FROM "05_PROJECTS"
WHERE type = "tracker"
```
