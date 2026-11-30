---
type: golden-edit-plan
category: golden-examples
status: golden
style: podcast-clip
tags:
  - videocraft
  - golden-example
  - podcast-clip
  - receipt
  - talking-head
updated: 2026-11-27
---

# Golden-01 — Viral Podcast Contrarian + Receipt (32.0s)

**Stile:** `podcast-clip` | **Durata:** `32.0s @ 30fps CFR` | **Target Audio:** `-14.0 LUFS`, `<= -1.0 dBTP`, micro-fade `4ms`, pre-cut `-1f`
**Riferimenti:** [[Ref-001-Podcast-Contrarian-Receipt]] · [`style-tokens.json`](./style-tokens.json) · [[Retention-Physics]] · [[Typography-And-SafeZones]]

---

## Timeline Eseguibile (Contigua a `0.1s`)

| Start | End | Durata | Tipo | Visual & Framing | Motion / Transizione | Audio / SFX | Funzione Retention |
| :---: | :---: | :---: | :--- | :--- | :--- | :--- | :--- |
| `0.0` | `0.8` | `0.8s` | `a-roll` | Guest su `eye_line: 0.38`, banner claim superiore sentence-case in `surface #151A24` | Cut freddo a `0.0s`, micro-drift `sin-wave` 1.00–1.02 | Voce `-14 LUFS`, `mus_minimal_tech_122` a `-22 LUFS` | **Hook Apertura (Mute-Test)** |
| `0.8` | `3.1` | `2.3s` | `punch` | Punch-in `1.15x` sugli occhi + `number: -64%` evidenziato con accento `#F59E0B` | Spring snap (`damping:24, stiffness:240, mass:0.85`), 0 glow | `sfx_ui_click_01` (`-16dB`) a `0.8s`, fade `4ms` | **Cambio <1s & Promessa Dati** |
| `3.1` | `5.8` | `2.7s` | `b-roll` | `receipt:` estratto report PDF animato con riga cerchiata in `#F59E0B` e `ovl_grain_35mm_fine` (`0.05`) | Dolly morbido `1.00 -> 1.06` (`bezier 0.16,1,0.3,1`), wipe maschera | `sfx_whoosh_airy_01` (`-14dB`) picco a `3.03s` (`-2f`) | **Prova Concreta Immediata** |
| `5.8` | `10.4` | `4.6s` | `a-roll` | Ritorno A-roll locked reframe, `BasicCaptions` (`y=1400`) con `markEmphasis` (`fontBoost: 1.15`, max 2 parole) | Stacco percettivo `-1f` su consonante + respiro naturale a `8.6s` (`0.3s`) | Ducking `-8dB` (`0.3s/0.5s`), pausa preservata | **Spiegazione & Credibilità Umana** |
| `10.4` | `13.2` | `2.8s` | `punch` | Punch-in `1.16x` cambio camera B + pill `card:` comparazione "vecchio vs nuovo" | Entrata `card:` con stagger `4f` (`spring damping:24`) | `sfx_ui_click_01` a `10.4s` + taglio salto mascherato `4ms` | **Escalation & Contrasto** |
| `13.2` | `16.4` | `3.2s` | `split` | Split `50/50`: chart animato sopra (senza neon/gradient text), guest sotto, caption `y=880` | Barre grafico animate (`bezier 0.16,1,0.3,1`), micro-pan zero | `sfx_riser_sub_08s` (`12.4 → 13.2s`), `-15dB` | **Re-Hook Strutturale (Meta Clip)** |
| `16.4` | `19.3` | `2.9s` | `b-roll` | `page:` highlight documentazione/articolo autorevole con lente highlight `#F59E0B` animata | Pan calibrato `1.02 -> 1.07` su asse X, zero staticità | `sfx_whoosh_airy_01` a `16.33s` (`-2f`) | **Seconda Evidenza Terza Parte** |
| `19.3` | `24.5` | `5.2s` | `a-roll` | Guest A-roll pulito su secondo turno, terza pausa naturale conservata a `22.1s` | Cut pulito `-1f`, leggerissima spinta ottica `1.00 -> 1.04` in 5s | Voce asciutta (`highpass 80Hz`), zero sibilanti | **Sviluppo & Risoluzione Meccanismo** |
| `24.5` | `27.6` | `3.1s` | `punch` | Punch-in `1.18x` sul turning point ("il motivo vero è questo...") + `number: 3x` | Scale snap `6f` + box `surface` solido a `#151A24` | `sfx_hit_deep_01` (`-13.5dB`) a `24.5s`, cut `4ms` | **Picco Climax / Aha Moment** |
| `27.6` | `32.0` | `4.4s` | `a-roll` | Ritorno A-roll `1.00x`, payoff callback visivo al `0.8s` (`number: -64% -> 3x`) a chiusura | Exit ordinata caption + chiusura netta senza coda lunga morta | Back-timing `mus_minimal_tech_122`: `button_ending` (`28.0 → 31.8s` + `0.2s` silence buffer), peak `<= -1.0 dBTP` | **Payoff & Button Ending Pulito** |

---

## Metriche Verificate da `lint_edit.mjs`

- **Durata totale:** `32.0s` (contigua, gap `0.0s`)
- **Primo cambio visivo:** `0.8s` (`<= 1.0s`)
- **Presenza speaker (`a-roll` + `punch` + `split`):** `26.4s / 32.0s = 82.5%` (`>= 50%`)
- **B-roll massimo consecutivo:** `2.9s` (`<= 3.5s`)
- **Pause naturali preservate:** `8.6s` e `22.1s` (circa ogni 3–4 tagli)
