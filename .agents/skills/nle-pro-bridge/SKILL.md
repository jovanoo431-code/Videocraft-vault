---
name: nle-pro-bridge
description: Bridges VideoCraft-Vault plans into DaVinci Resolve, Adobe After Effects, Adobe Premiere Pro, and OpenTimelineIO (.otio) via deterministic MCP contracts, beat-sync curves, FCPXML 1.9 interchange with 0.5s handles, atomic undo checkpoints, and frame verification.
---

# NLE Pro Bridge (Fase 2C — DaVinci Resolve, After Effects, Premiere Pro & OTIO)

Porta l'`edit-plan.md` fuori dal solo FFmpeg/Remotion verso suite professionali tramite **MCP verificati** (`unofficial-davinci-mcp`, `mcp-aftereffects`, `premiere-mcp-imt`, `OpenTimelineIO`), rispettando sicurezza dei salvataggi, portabilità multilingua e controlli visivi diretti.

## Goal

Convertire, rifinire o finalizzare sequenze `VideoCraft-Vault` dentro DaVinci Resolve, After Effects o Premiere Pro mantenendo determinismo ritmico (`-1/-2f` beat pre-cut, `button_ending` / `ring_out`, `lab_histogram` color match senza bruciare WB/esposizione nelle LUT), **zero danni ai progetti aperti** (checkpoint / `batch.run` undo atomici) e verifica visiva frame-by-frame.

## Prerequisites

1. Piano approvato in `edit-plan.md` e `style-tokens.json`.
2. Server MCP attivo secondo `[[MCP_SETUP]]` per il target NLE scelto:
   - DaVinci Resolve: `unofficial-davinci-mcp`
   - After Effects: `mcp-aftereffects` (con *"Allow Scripts to Write Files and Access Network"* attivo e Node `>= 24`)
   - Premiere Pro: `premiere-mcp-imt` (UXP plugin installato; `PR_MCP_ENABLE_SCRIPT` disattivato di default per sicurezza)
3. Lettura di [[Audio-And-Rhythm-Standards]] e [[Color-And-Texture-Science]].

## Workflow Step-by-Step

### Flusso A — DaVinci Resolve (`unofficial-davinci-mcp`)
1. **Rileva Modalità Studio vs Free:** se l'API scripting live Resolve non è abilitata (versione Free), esporta pacchetto di interscambio pulito **`FCPXML 1.9` con handles `>= 0.5s`**, **EDL** e LUT **`.cube`** calibrate separatamente dall'esposizione/bilanciamento del bianco.
2. **Beat Cutting & Densità Dinamica:** applica tagli video anticipati di **`-1` o `-2` frame** sul transiente musicale; costruisci curve di densità coerenti (`1–3` shot per `8` battute nell'intro vs `8–16` shot per `8` battute sul drop).
3. **Musica (`cut_music`) & Color (`lab_histogram`):** taglia le tracce sui confini di battuta preservando il finale autentico con **`button_ending`** (`0.2–0.4s` hit + `0.15–0.35s` respiro pre-sting) o **`ring_out`** (`1.5–2.5s` decay naturale). Allinea le cam secondarie col match `lab_histogram` a peso **`0.50–0.65`**, correggendo esposizione/WB a monte prima di qualsiasi `.cube`.
4. **Mix Mastering:** `-14 LUFS` social / `-16 LUFS` web, True Peak `<= -1.0 dBTP` (`-2.0 dBTP` se export diretto AAC), ducking musica `-6` / `-8 dB` (`0.3s` attack, `0.5s` release).

### Flusso B — Adobe After Effects (`mcp-aftereffects`)
1. **Inspect-First Obbligatorio:** chiama sempre `ae_context` prima di operare per mappare composizione attiva, fps, durata e stato progetto; poi consulta `ae_catalog` prima di comporre operazioni sconosciute.
2. **Mutazioni Atomiche via `ae_do(batch.run)`:** raggruppa creazione comp, layer, espressioni spring/cubic, track matte e keyframes in un'unica chiamata `batch.run` così da produrre **1 singolo Undo group** pulito in After Effects.
3. **Verifica OCIO & Rendering Visivo:** verifica coerenza spazio colore (Rec.709 / OCIO) e lancia **`ae_render_frame`** con `times`, `contactSheet` e **`analyze: true`** sui frame `entry`, `settled` ed `end-of-hold` prima di esportare la comp.

### Flusso C — Adobe Premiere Pro (`premiere-mcp-imt`)
1. **Locale-Agnostic & Backup Prima Tutto:** i 9 facade tool funzionano su tutte le **10 lingue Adobe inclusa l'interfaccia italiana** risolvendo tramite `matchName` e pannelli visivi. Prima di qualsiasi serie di tagli, invoca obbligatoriamente **`create_sequence_checkpoint`**.
2. **Esecuzione Pulita & Verifica Frame:** applica modifiche tramite le facciate strutturate senza abilitare `PR_MCP_ENABLE_SCRIPT` salvo autorizzazione esplicita dell'utente. Controlla l'esito visivo con **`pr_export_frame`** su cut e overlay critici.

### Flusso D — Interscambio OpenTimelineIO (`.otio`)
Esporta o trasforma la timeline (`@remotion/otio` / script Python `opentimelineio`) preservando esattamente i source range frame-accurate ed evitando qualsiasi troncamento decimale su `30000/1001` (`TB-2`).

## Hard Constraints

- **Mai cuocere esposizione o WB dentro una `.cube` LUT.**
- **Mai modificare timeline in After Effects senza `ae_context` + `batch.run`**, né modificare sequenze Premiere senza **`create_sequence_checkpoint`**.
- **Mai abilitare `PR_MCP_ENABLE_SCRIPT=1` di default** o ignorare modalità `PR_MCP_READONLY` se impostata dall'utente.
- **Mai tagliare tracce musicali con fade lineare a caso**: usa solo fraseggi musicali + `button_ending` / `ring_out`.

## Verification Gate

- [ ] Checkpoint o undo group atomico creato e verificato sull'NLE target.
- [ ] Frame ispezionati via `ae_render_frame`, `pr_export_frame` o pacchetto `build_qc_report.py` su render esportato.
- [ ] Export verificato conforme a `-14/-16 LUFS`, `<= -1.0 dBTP`, `avg_frame_rate == r_frame_rate`, `bt709` e zero seam neri o salti A/V.
