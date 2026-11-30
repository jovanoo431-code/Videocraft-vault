---
type: critic-ledger
category: project-template
status: template
tags:
  - videocraft
  - critic-ledger
  - gauntlet-loop
  - qc
updated: 2026-11-27
---

# Critic Ledger — `<Nome Progetto>`

> [!IMPORTANT] Regola Gauntlet Loop (`builder ≠ judge`)
> Ogni iterazione parte dai dati misurati in `out/qc/qc_report.json` e dall'ispezione visiva di `opening.jpg`, `contact_sheet.jpg`, `cuts.jpg` e `transition-frames.jpg`.
> **Soglia promozione v2.0:** punteggio `>= 88 / 100` **e** zero Hard-Fail (vedi [[Human-Feel-Scorecard]]). Massimo `3` cicli prima dell'escalation umana.

Riferimenti: [[Visual-QC-Checklist]] · [[Pacing-And-Audio-QC-Checklist]] · [[Human-Feel-Scorecard]].

---

## 1. Stato Cicli Gauntlet

| Ciclo | Render Analizzato | Score (`0–100`) | Hard-Fail | Verdetto | Note Principali |
| :---: | :--- | :---: | :---: | :--- | :--- |
| **#1** | `out/draft_v1.mp4` | `— / 100` | `—` | `PENDING` | Prima ispezione su bozza iniziale |
| **#2** | `out/patch_v2.mp4` | `— / 100` | `—` | `PENDING` | Solo patch intervalli `OPEN` + verifica giunzioni |
| **#3** | `out/final_rc.mp4` | `— / 100` | `—` | `PENDING` | Chiusura finale pre-consegna |

---

## 2. Misure Oggettive (`out/qc/qc_report.json`)

| Metrica | Valore Misurato | Target / Soglia | Esito |
| :--- | :---: | :---: | :---: |
| **Integrated Loudness** | `— LUFS` | `-14.0 ± 1.0 LUFS` | `PENDING` |
| **True Peak Max** | `— dBTP` | `<= -1.0 dBTP` (fail `> -0.8`) | `PENDING` |
| **Loudness Range (LRA)** | `— LU` | `4.0 – 8.0 LU` | `PENDING` |
| **Max Frozen Stretch (`YAVG < 0.35`)** | `— s` | `<= 2.50s` | `PENDING` |
| **CFR / Color Space** | `— / —` | `avg_fps == r_fps`, `bt709` | `PENDING` |
| **A/V Duration Delta** | `— s` | `< 0.05s` | `PENDING` |

---

## 3. Registro Difetti per Intervallo (Patch Chirurgica)

Stati ammessi: `OPEN` · `PATCHED` · `VERIFIED` · `WONTFIX-APPROVED`.

| ID | Ciclo | Intervallo `[t_start → t_end]` | Sev | Categoria Checklist | Difetto Osservato | Patch Richiesta al Builder | Stato |
| :--- | :---: | :---: | :---: | :--- | :--- | :--- | :--- |
| `D-01` | `#1` | `00.00 → 01.00` | `P0` | `Visual-QC / Mute-Test` | `<Esempio: Nessun cambio visivo prima di 1.4s>` | `<Inserire punch-in 1.14x o receipt card a 0.75s>` | `OPEN` |
| `D-02` | `#1` | `11.80 → 12.10` | `P1` | `Pacing-Audio / Micro-Fade` | `<Esempio: Click udibile su giunzione cut audio>` | `<Applicare afade in/out 4ms e verificare seam>` | `OPEN` |
