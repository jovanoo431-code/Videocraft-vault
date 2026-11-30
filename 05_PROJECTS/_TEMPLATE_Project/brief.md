---
type: project-brief
category: project-template
status: template
tags:
  - videocraft
  - brief
  - project-template
  - phase-1
updated: 2026-11-27
---

# Project Brief — `<Nome Progetto>`

> [!NOTE] Fase 1 — Contratto Director
> Compilare questo documento prima di scrivere `edit-plan.md` o avviare qualsiasi script di render. I parametri qui definiti guidano `video-director`, `remotion-motion-craft`, `talking-head-cutter`, `nle-pro-bridge` e `critic-gauntlet`.

Riferimenti di architettura selezionati:
- **Deconstruction di riferimento:** [[Ref-001-Podcast-Contrarian-Receipt]] *(oppure sostituisci con [[Ref-002-Faceless-Commentary-Essay]], [[Ref-003-HyperPaced-Stylized-BeatEdit]] o [[Ref-004-Cinematic-Product-Launch]])*
- **Golden Example affine:** [[06_GOLDEN_EXAMPLES/Golden-01-Viral-Podcast-Clip/edit-plan|Golden-01-Viral-Podcast-Clip]]
- **Palette & token:** [`style-tokens.json`](./style-tokens.json)
- **Catalogo asset ammessi:** `03_CURATED_ASSETS/assets_index.json`

---

## 1. Obiettivo Editoriale & Pubblico

| Campo | Valore Progetto |
| :--- | :--- |
| **Canale / Piattaforma** | `Reels / TikTok / YouTube Shorts (9:16 1080x1920 @ 30fps CFR)` |
| **Stile Montaggio** | `podcast-clip` *(opzioni: `tight`, `podcast-clip`, `youtube`, `faceless-commentary`, `stylized-beat`, `product-launch`)* |
| **Durata Target** | `32.0 s` (`min 25s – max 45s`) |
| **Promessa Hook (0–3s)** | `<Tesi contrarian o dato concreto comprensibile in Mute-Test>` |
| **Open Loop / Re-hook** | `<Domanda o cambio prova intorno a 12–16s>` |
| **Payoff Finale** | `<Chiusura netta con callback all'hook iniziale>` |

---

## 2. Sorgenti Media & Conformazione Richiesta

| File Sorgente | Tipo | FPS / CFR / Color | Azione Pre-Build |
| :--- | :--- | :--- | :--- |
| `raw/a_roll_main.mp4` | Talking head / Multi-cam | Da verificare con `conform_media.py` | Conform -> CFR `30/1` (o exact source rate) + BT.709 SDR |
| `raw/evidence_01.png` | Receipt / Tabella | Statica raster | Animazione obbligatoria (drift + focus highlight + caption) |

---

## 3. Selezione Meccanismi dal Vault

- **Regole Anti-Slop:** [[Anti-Slop-Rules]] (zero easing lineare, zero glow halo, max 1 accent `#F59E0B`, zero ALL-CAPS decorativo).
- **Psicologia & Ritmo:** [[Retention-Physics]] · [[Editorial-Story-Psychology]].
- **Compositing & Reframe:** [[Five-Layer-Compositing]] · [[Layout-And-Reframe-Catalog]].
- **Mix & Caption:** [[Audio-And-Rhythm-Standards]] (`-14.0 LUFS`, `<= -1.0 dBTP`, micro-fade `4ms`, ducking `-7.5dB`, `markEmphasis`).

---

## 4. Trascrizione & Ancore Evidenze (`receipt:` / `number:` / `page:`)

> [!TIP] Prima di generare `edit-plan.md`
> Incolla qui la trascrizione time-coded (`faster-whisper` / JSON) e annota le parole chiave per `receipt:`, `number:`, `page:` e le pause naturali da preservare (ogni 3ª–4ª pausa umana).

```text
[00.00 - 02.80] "Il 90% dei creator perde metà pubblico al secondo 2 per questo dettaglio." -> number: 90%, 2s
[02.80 - 08.40] "Quando tagli ogni singolo respiro, il cervello sente subito che è robotico..." -> a-roll + punch
```

---

## 5. Approvazione Umana Pre-Build (Gate Fase 1)

- [ ] Strategia Hook Mute-Test approvata dall'utente
- [ ] Palette 1-accent verificata in `style-tokens.json`
- [ ] Approvazione esplicita scritta di `edit-plan.md` ricevuta prima di invocare Builder
