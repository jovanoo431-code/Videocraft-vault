---
title: "MCP Setup Guide — Antigravity & NLE Pro Bridges"
type: guide
category: tooling
status: active
tags: [videocraft, mcp, remocn, kinocut, ffmpeg, davinci, aftereffects, premiere, obsidian]
updated: 2026-11-27
---

# MCP Setup Guide (`~/.gemini/config/mcp_config.json`)

Configurazione copia-incolla per collegare ad **Antigravity** tutti gli ecosistemi di `VideoCraft-Vault v2.0` (vedi [[INDEX]]). Su Windows usare barre `/` nei percorsi e `python` (non `python3`, salvo installazioni Microsoft Store). Verificare i server attivi da **Additional Options (...) > MCP Servers**.

---

## Blocco JSON Completo (`mcp_config.json`)

```json
{
  "mcpServers": {
    "remocn": {
      "url": "https://remocn.dev/mcp"
    },
    "kinocut": {
      "command": "uvx",
      "args": ["--from", "kinocut==2.2.0", "kino", "--mcp"],
      "env": {
        "KINOCUT_VISION_MODE": "off"
      }
    },
    "ffmpeg-skill": {
      "command": "python",
      "args": [
        "C:/Users/Dorde/Desktop/VideoCraft-Vault/_upstream/ffmpeg-skill/mcp/server.py"
      ]
    },
    "davinci": {
      "command": "python",
      "args": ["-m", "davinci_mcp"]
    },
    "aftereffects": {
      "command": "npx",
      "args": ["-y", "@kumoproductions/mcp-aftereffects"],
      "env": {
        "AE_MCP_READONLY": "0"
      }
    },
    "premiere": {
      "command": "npx",
      "args": ["-y", "@immersive-media-technologies/premiere-mcp-imt"]
    },
    "obsidian": {
      "command": "npx",
      "args": [
        "-y",
        "@modelcontextprotocol/server-filesystem",
        "C:/Users/Dorde/Desktop/VideoCraft-Vault"
      ]
    }
  }
}
```

---

## Note Specifiche per Ogni Server

### 1. `remocn` (Catalogo Live ~935 Componenti Remotion)
*Fonte: `_upstream/remocn/plugins/remocn/mcp.json` e `SKILL.md`.*
- Transport **Streamable HTTP** (`"url": "https://remocn.dev/mcp"`, nessuna autenticazione).
- Consente ad Antigravity di interrogare i props esatti e installare componenti via `npx shadcn add @remocn/<nome>` senza inventare prop inesistenti. Per componenti con `ground` WebGL2 usare `--gl=angle` al render.

### 2. `kinocut` (Operazioni Video Strutturate & Guardrail)
*Fonte: `_upstream/kinocut/examples/claude_mcp_config.json`, `docs/MCP_TOOL_FAMILIES.md`.*
- Espone 18 tool di default (8 hot-path + 8 famiglie tipizzate + `list_operations`/`describe_operation`) che coprono tutte le 205 operazioni. Profili estesi via `"KINOCUT_TOOLS": "profile:editor"` o `"all"`.
- Mantenere `"KINOCUT_VISION_MODE": "off"` per delegare l'ispezione visiva dei frame estratti al modello host Antigravity.

### 3. `ffmpeg-skill` (Operazioni FFmpeg Deterministic-First)
*Fonte: `_upstream/ffmpeg-skill/mcp/server.py`, `server.json`.*
- Alternativa npm senza percorso locale: `"command": "npx", "args": ["-y", "ffmpeg-skill", "mcp"]`.
- 12 tool core di default (tutti i 42 chiamabili per nome; `"FFMPEG_SKILL_MCP_FULL": "1"` per esporli tutti).

### 4. `davinci` (`unofficial-davinci-mcp` — Free & Studio)
*Fonte: `_upstream/unofficial-davinci-mcp/README.md`, `davinci_mcp/server.py`.*
- **Installazione una tantum** (necessaria per `python -m davinci_mcp`):
  ```powershell
  pip install -e "C:/Users/Dorde/Desktop/VideoCraft-Vault/_upstream/unofficial-davinci-mcp"
  # Opzionale per beat_grid avanzato con librosa:
  pip install librosa
  ```
- **Due Tier Automatici** (chiamare sempre **`resolve_capabilities`** come primo step):
  - **Studio Live Tier** (DaVinci Resolve Studio aperto con scripting abilitato): costruisce timeline, applica `.cube` LUT via `resolve_apply_lut`, inserisce marker e avvia render in app.
  - **Free Interchange Tier** (Resolve Free o app chiusa): ogni motore deterministico (`beat_grid`, `cut_music`, `color_match` `lab_hist`, `tighten_dialogue`, `mix_plan`, `assemble_edit`) funziona comunque e scrive file pronti all'importazione in un clic: **`FCPXML 1.9`** (`File ▸ Import ▸ Timeline`), `EDL CM3600`, marker CSV, `.cube` 33-pt e premix WAV.

### 5. `aftereffects` (`@kumoproductions/mcp-aftereffects`)
*Fonte: `_upstream/mcp-aftereffects/README.md`, `docs/TOOLS.md`.*
- Richiede **Node.js >= 24** e After Effects 2024–2026 aperto.
- **Spunta obbligatoria in AE**: `Preferences → Scripting & Expressions → Allow Scripts to Write Files and Access Network`.
- Regola d'uso: raggruppare sempre le mutazioni in un solo `ae_do({ operation: "batch.run", ... })` (undo atomico singolo `Ctrl+Z`) seguito da `ae_render_frame` (`analyze: true`, `contactSheet`) per verificare OCIO e bounds. Tenere `AE_MCP_ENABLE_EVAL` spento di default.

### 6. `premiere` (`@immersive-media-technologies/premiere-mcp-imt`)
*Fonte: `_upstream/premiere-mcp-imt/README.md`, `docs/client-configuration.md`.*
- Richiede Node.js `>= 20.19` e Premiere Pro 2024–2026 aperto.
- **Connettore CEP**: al primo avvio chiamare `pr_install_connector` (oppure eseguire `.\install.ps1` dal checkout `_upstream/premiere-mcp-imt`), poi riavviare completamente Premiere Pro.
- **Supporto Nativo Multilingua / Italiano**: individua effetti, transizioni e parametri tramite `matchName` e traduce i dizionari interni di Premiere; inoltre localizza Program Monitor, timeline e Controllo Effetti tramite forma/icona visiva anziché etichette di testo inglesi — funziona in modo identico su **Premiere in Italiano** e in tutte le 10 lingue Adobe.
- **Sicurezza**: espone `9` tool facade (~440 operazioni, ~1.5K token). Impostare `PR_MCP_READONLY=true` per audit; `PR_MCP_ENABLE_SCRIPT` resta spento di default; usare sempre `create_sequence_checkpoint` + `pr_export_frame` prima e dopo gli edit critici.

### 7. `obsidian`
- La configurazione filesystem nel JSON sopra è zero-plugin e legge/cerca l'intero Vault in sicurezza.
- Se usi il community plugin **Local REST API** dentro Obsidian, puoi sostituirla con `uvx mcp-obsidian` impostando `"OBSIDIAN_API_KEY"`, `"OBSIDIAN_HOST": "127.0.0.1"`, `"OBSIDIAN_PORT": "27124"`.
