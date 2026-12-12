---
title: "VideoCraft-Vault v4.0 — Central Clip Performance & QC Tracker"
type: tracker
category: projects
status: active
tags:
  - videocraft
  - tracker
  - whop
  - dataview
updated: 2026-12-01
---

# Clip Production & Performance Tracker (v4.0)

Registro centrale unico per tutte le campagne. Aggiornato automaticamente da `engine/qc_gate.py` a fine render (`READY_FOR_WHOP`) e manualmente con le metriche reali di pubblicazione.

Riferimenti: [[INDEX]] · `campaigns/` · `engine/CHEATSHEET.md`.

| clip_id | campaign | status | qc_score | duration_s | lufs | views | hold_3s_pct | avd_s | payout_usd | lesson |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `2026-11-28_ViCity-Industry-Secret` | `vicity` | `READY` | `89` | `29.57` | `-15.0` | `—` | `—` | `—` | `—` | Fix centraggio singola parola `width:100%` + padding simmetrico `164px` |
| `2026-11-28_ViCity-Phone-Passwords` | `vicity` | `READY` | `93` | `49.97` | `-14.6` | `—` | `—` | `—` | `—` | Valley-snap su coda parole + card progressiva `EXPO_IN_EXIT` |
| `patricia_vibe_coding_trojan_horse` | `patricia` | `READY` | `100` | `42.90` | `-14.3` | `—` | `—` | `—` | `—` | Auto-promoted via qc_gate.py |
| `patricia_doctors_make_own_drugs` | `patricia` | `READY` | `100` | `34.90` | `-14.3` | `—` | `—` | `—` | `—` | Auto-promoted via qc_gate.py |
| `2026-12-06_ai-stops-needing-ram` | `yt_shorts_3d` | `READY` | `100` | `61.67` | `-13.9` | `—` | `—` | `—` | `—` | Auto-promoted via qc_gate.py |
| `2026-12-10_youtube-deletes-old-videos` | `yt_shorts_3d` | `READY` | `100` | `46.43` | `-13.9` | `—` | `—` | `—` | `—` | Auto-promoted via qc_gate.py |
| `2026-12-11_gps-shuts-off-24-hours` | `yt_shorts_3d` | `READY` | `100` | `45.57` | `-13.9` | `—` | `—` | `—` | `—` | Auto-promoted via qc_gate.py |
