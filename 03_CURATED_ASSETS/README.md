---
type: asset-index-guide
category: curated-assets
status: canonical
tags:
  - videocraft
  - sfx
  - music
  - luts
  - typography
  - assets
updated: 2026-11-27
---

# 03_CURATED_ASSETS — Libreria Curata Locale

> [!IMPORTANT] Regola Antigravity
> Gli agenti Builder (`remotion-motion-craft`, `talking-head-cutter`, `nle-pro-bridge`) possono referenziare **solo** gli ID registrati in [`assets_index.json`](./assets_index.json) o asset forniti esplicitamente dal progetto in `05_PROJECTS/`. È vietato inventare path o scaricare clip/SFX arbitrari durante il build.

Collegamenti fondamentali: [[INDEX]] · [[Audio-And-Rhythm-Standards]] · [[Color-And-Texture-Science]] · [[Typography-And-SafeZones]].

---

## 1. Architettura a 30–40 Asset Curati (Zero Bloat)

L'editoria ad alta ritenzione non usa migliaia di file casuali: usa una cassetta degli attrezzi compatta, normalizzata e misurata (**30–40 SFX signature**, **5–10 tracce musicali taggate a BPM/drop/button**, **3–5 LUT .cube**, **texture grana/vignetta** e **2 famiglie tipografiche** per contesto).

```text
03_CURATED_ASSETS/
├── README.md                 # Questo protocollo operativo
├── assets_index.json         # Catalogo machine-readable interrogato da Director & Builder
├── sfx/                      # 30–40 WAV PCM 48kHz / 24-bit mono o stereo normalizzati (-18/-24 LUFS)
├── music/                    # Tracce con bpm, drop_sec, phrase_bars e button_hit_s mappati
├── overlays/                 # Film grain 4K prores/webm, paper texture, subtle dust (opacity <= 0.08)
├── luts/                     # .cube creative looks (applied AFTER exposure/WB balance)
└── fonts/                    # .woff2 / .ttf verificati (zero fallback di sistema)
```

---

## 2. Protocollo di Normalizzazione Audio (SFX & Musica)

Prima di registrare qualsiasi nuovo file audio in [`assets_index.json`](./assets_index.json):

### 2.1 Formato & Pulizia SFX (`sfx/`)
- **Formato canonico:** WAV PCM non compresso, **48.000 Hz**, **24-bit** (evita ricampionamenti e offset AAC nei transienti).
- **SFX Softening (anti-asprezza digitale, da `motion-video-kit`):** ogni whoosh, riser o impact sintetico deve avere un tilt/low-pass pulito intorno a `11–14 kHz` se contiene fischio metallico e un picco vero `<= -3.0 dBTP` prima di entrare in libreria, così da non triggherare il limiter master quando viene sommato alla voce.
- **Livello target in libreria vs mix finali** (dettagli completi in [[Audio-And-Rhythm-Standards]]):
  - **Swoosh / Whoosh / UI pop:** `-18 dB` rispetto allo 0 dBFS in file oppure attenuato `-14` a `-18 dB` nel mix voce.
  - **Sub-hit / Boom / Riser:** mai sopra `-12 dB` relativi alla voce; taglia sotto `35 Hz` (`highpass=f=35`) per evitare pompaggio sul limiter master (`-1.0 dBTP`).
  - **Micro-fades integrati:** `4 ms` fade-in/out sulle code tagliate manualmente per evitare click DC.

### 2.2 Tagging Musicale (`music/`)
Ogni brano in `assets_index.json` **deve** dichiarare i campi ritmici usati da `video-director` e `nle-pro-bridge`:
- `bpm`: battiti per minuto esatti (es. `124.0`).
- `beat_interval_s`: `60 / bpm`.
- `phrase_bars`: lunghezza frase canonica (`4` o `8` battute).
- `drop_sec`: timestamp esatto dell'ingresso/drop principale.
- `outro_strategy`: `"button_ending"` (colpo netto + coda naturale) oppure `"ring_out"` (`1.5–2.5 s` decay naturale).
- `button_hit_s` / `backtime_hit_offset_s`: offset del colpo finale per applicare il back-timing (`source_start = hit_time - end_card_time`).

---

## 3. Convenzione Nomi (`<categoria>_<descrittore>_<variante>.ext`)

Usa esclusivamente minuscolo `snake_case`, senza spazi né caratteri speciali:

| Categoria | Pattern file | ID in `assets_index.json` | Note |
| :--- | :--- | :--- | :--- |
| SFX transizione | `sfx/whoosh_airy_soft_01.wav` | `sfx_whoosh_airy_01` | Sotto i tagli B-roll / slide card |
| SFX UI / receipt | `sfx/ui_click_tactile_01.wav` | `sfx_ui_click_01` | Comparsa card, pill o timestamp |
| SFX enfasi / riser | `sfx/riser_sub_short_08s.wav` | `sfx_riser_sub_08s` | Pre-rivelazione da `0.8 s` prima del drop |
| SFX impatto | `sfx/hit_deep_soft_01.wav` | `sfx_hit_deep_01` | Anchor su Cambio Scena 1 o Stat Callout |
| Musica | `music/pulse_minimal_tech_122bpm.wav` | `mus_minimal_tech_122` | Loop/bed documentato per back-timing |
| LUT | `luts/clean_editorial_rec709_v1.cube` | `lut_clean_editorial` | Applicare al `0.50–0.65` max dopo WB/Expo |
| Overlay | `overlays/grain_35mm_fine_1080x1920.mp4` | `ovl_grain_35mm_fine` | Blend `overlay`/`soft-light`, op. `0.04–0.07` |

---

## 4. Schema Campi `assets_index.json` & Licensing

1. **Zero asset non tracciati:** ogni record in `assets_index.json` deve specificare `license` (`"custom-owned"`, `"royalty-free-commercial"`, `"cc0"`, `"ofl"`), `source_origin`, `checksum_verified` e `status` (`"active"` se il file esiste su disco, `"placeholder"` finché l'utente non deposita il file reale).
2. **Non-distruttività:** i file dell'utente salvati in `03_CURATED_ASSETS/` non vengono mai eliminati dagli script della Vault; aggiungi sempre nuove voci in coda alle categorie in [`assets_index.json`](./assets_index.json).
3. **Check rapido LUT & Color:** nessuna LUT deve includere correzioni di esposizione o bilanciamento del bianco ("bake exposure/WB = false" — vedi [[Color-And-Texture-Science]]).
