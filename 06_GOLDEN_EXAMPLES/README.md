---
type: golden-examples-index
category: golden-examples
status: canonical
tags:
  - videocraft
  - golden-examples
  - blueprints
  - styles
updated: 2026-11-27
---

# 06_GOLDEN_EXAMPLES — Blueprint Gold-Standard Eseguibili

> [!IMPORTANT] Standard di Veridicità & Linter
> Ogni esempio in questa cartella è **validato deterministicamente** da `scripts/lint_edit.mjs`: timeline contigua da `0.00s`, primo cambio entro `<= 1.00s`, timestamp a `0.1s`, SFX nominati da `03_CURATED_ASSETS/assets_index.json`, valori spring/bezier espliciti, 1 solo accent color in `style-tokens.json` e colonna `Funzione Retention` completa.

Collegamenti: [[INDEX]] · [[Anti-Slop-Rules]] · [[Retention-Physics]] · [[Layout-And-Reframe-Catalog]].

---

## Catalogo Archetipi

| Archetipo | Stile (`style`) | Riferimento Deconstruction | Blueprint & Token |
| :--- | :--- | :--- | :--- |
| **Podcast Clip Virale (Talking Head + Receipt)** | `podcast-clip` | [[Ref-001-Podcast-Contrarian-Receipt]] | [[06_GOLDEN_EXAMPLES/Golden-01-Viral-Podcast-Clip/edit-plan|Golden-01 Edit Plan]] · [`style-tokens.json`](./Golden-01-Viral-Podcast-Clip/style-tokens.json) |
| **Commentary Faceless (Mappa, Paper & Evidenza)** | `faceless-commentary` | [[Ref-002-Faceless-Commentary-Essay]] | [[06_GOLDEN_EXAMPLES/Golden-02-HighRetention-Commentary/edit-plan|Golden-02 Edit Plan]] · [`style-tokens.json`](./Golden-02-HighRetention-Commentary/style-tokens.json) |
| **Edit Stilizzato Beat-Synced (128 BPM Drop)** | `stylized-beat` | [[Ref-003-HyperPaced-Stylized-BeatEdit]] | [[06_GOLDEN_EXAMPLES/Golden-03-BeatSynced-Stylized-Edit/edit-plan|Golden-03 Edit Plan]] · [`style-tokens.json`](./Golden-03-BeatSynced-Stylized-Edit/style-tokens.json) |
| **Studio Product Launch (5-Layer Motion UI)** | `product-launch` | [[Ref-004-Cinematic-Product-Launch]] | [[06_GOLDEN_EXAMPLES/Golden-04-Studio-Promo-Motion/edit-plan|Golden-04 Edit Plan]] · [`style-tokens.json`](./Golden-04-Studio-Promo-Motion/style-tokens.json) |

---

## Come Usare un Golden Example in un Nuovo Progetto

1. Copia `05_PROJECTS/_TEMPLATE_Project/` in `05_PROJECTS/YYYY-MM-DD_NomeProgetto/`.
2. Seleziona l'`edit-plan.md` e lo `style-tokens.json` dell'archetipo più vicino qui sopra come struttura ritmica di partenza.
3. Esegui `node scripts/lint_edit.mjs 05_PROJECTS/YYYY-MM-DD_NomeProgetto/` prima di passare a Builder.
