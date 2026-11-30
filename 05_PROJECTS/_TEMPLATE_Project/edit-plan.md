---
type: edit-plan
category: project-template
status: template
style: podcast-clip
tags:
  - videocraft
  - edit-plan
  - talking-head
  - retention
updated: 2026-11-27
---

# Edit Plan — `<Nome Progetto>`

**Stile:** `podcast-clip` | **Formato:** `1080x1920 @ 30fps CFR` | **Target Audio:** `-14.0 LUFS`, `<= -1.0 dBTP`, fade tagli `4ms`, pre-cut `-1f`
**Riferimenti:** [[05_PROJECTS/_TEMPLATE_Project/brief|brief]] · [`style-tokens.json`](./style-tokens.json) · [[Retention-Physics]] · [[Audio-And-Rhythm-Standards]]

---

## 1. Timeline Deterministica Contigua (da `0.00s`)

> [!IMPORTANT] Regole Linter (`scripts/lint_edit.mjs`)
> 1. Nessun buco temporale tra `End` precedente e `Start` successivo (inizio obbligatorio a `0.00s`).
> 2. Primo cambio visivo entro `<= 1.00s`.
> 3. Per stili `podcast-clip`/`tight`/`youtube`: presenza speaker (`a-roll`, `punch`, `split`) `>= 50%` e nessun blocco `b-roll` `> 3.50s` senza ritorno/stacco visivo.
> 4. Colonna `Funzione Retention` obbligatoria su ogni riga.

| Start | End | Durata | Tipo | Visual & Framing | Motion / Transizione | Audio / SFX | Funzione Retention |
| :---: | :---: | :---: | :--- | :--- | :--- | :--- | :--- |
| `0.00` | `0.85` | `0.85s` | `a-roll` | A-roll medio piano (`eye_line: 0.38`), headline Mute-Test top-safe | Entrata secca a `0.00s` (no black-in); micro-drift `sin-wave` | Voce `-14 LUFS`, letto musica `-22 LUFS` | **Hook Apertura (Mute-Test)** |
| `0.85` | `3.20` | `2.35s` | `punch` | Punch-in `1.14x` centrato sugli occhi + pill `number: 90%` (`#F59E0B`) | Snap spring (`damping:22, stiffness:220`) in `6` frame | `sfx_ui_click_01` a `0.85s` (`-16dB`), fade cut `4ms` | **Primo Cambio <1s & Promessa** |
| `3.20` | `6.10` | `2.90s` | `b-roll` | `receipt:` screenshot annotato con highlight riga chiave (animato, zero still morti) | Dolly lento `1.00 -> 1.06` (`bezier 0.16,1,0.3,1`) + mask wipe | `sfx_whoosh_airy_01` picco a `-2f` (`3.13s`), voce continua | **Prova Visiva / Receipt** |
| `6.10` | `10.50` | `4.40s` | `a-roll` | Ritorno A-roll `1.00x`, caption `y=1400` con `markEmphasis` max 2 parole | Cut percettivo `-1f` su consonante + grain `0.05` | Pausa umana `0.35s` preservata a `8.90s` | **Spiegazione & Respiro Umano** |
| `10.50` | `13.40` | `2.90s` | `split` | Split 50/50: speaker sotto, grafico comparativo animato sopra, caption `y=880` | Stagger `4` frame su barre grafico (`spring`) | `sfx_riser_sub_08s` pre-stacco + ducking `-7.5dB` | **Re-Hook Strutturale (~12s)** |
| `13.40` | `16.20` | `2.80s` | `punch` | Punch-in `1.16x` sul contrasto chiave + badge payoff `#F59E0B` | Scale snap senza glow halo, zero gradient text | `sfx_hit_deep_01` a `13.40s` (`<= -13dB`), `button_ending` musica | **Payoff & Callback Hook** |

---

## 2. Riepilogo Gate Matematico

- **Durata totale:** `16.20s` (espandere preservando contiguità fino al target di `brief.md`)
- **Primo cambio visivo:** `0.85s` (`<= 1.00s` OK)
- **Presenza speaker (`a-roll` + `punch` + `split`):** `13.30s / 16.20s = 82.1%` (`>= 50%` OK)
- **B-roll più lungo:** `2.90s` (`<= 3.50s` OK)
- **Pausa umana preservata:** presente a `8.90s`
- **Approvazione Umana Pre-Build:** `[ ] Confermata da utente prima dell'invocazione Builder`
