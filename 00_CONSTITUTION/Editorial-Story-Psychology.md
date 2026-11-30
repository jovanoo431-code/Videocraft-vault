---
title: "Editorial Story Psychology — Walter Murch, J/L-Cut e Struttura Narrativa"
type: constitution
category: constitution
status: active
tags: [videocraft, constitution, story-psychology, murch, j-cut, l-cut, pacing]
updated: 2026-11-27
---

# Editorial Story Psychology (Psicologia del Montaggio Umano)

La differenza fra una timeline generata da un algoritmo e un montaggio firmato da un top editor umano non è la velocità dei tagli: è **il motivo psicologico per cui ogni taglio esiste**. Questa nota integra la *Rule of Six* di Walter Murch, le regole di ritmo narrativo (`Ultimate-Video-Editing-Skills`) e le tecniche di montaggio invisibile (`unofficial-davinci-mcp`).

---

## 1. La "Rule of Six" di Walter Murch Adattata allo Short-Form (9:16)

Quando due regole entrano in conflitto su dove mettere un taglio, vince sempre la voce più alta in classifica:

| Priorità | Peso | Criterio | Applicazione Pratica in `VideoCraft-Vault` |
|---|---:|---|---|
| **1. Emozione / Tensione** | **51%** | Il taglio amplifica curiosità, sorpresa, urgenza o empatia? | Non tagliare mai via una micro-reazione facciale o un respiro carico prima del payoff solo per guadagnare `0.2s` |
| **2. Storia / Causa→Effetto** | **23%** | Ogni nuovo shot fa avanzare la tesi di uno scatto concreto? | Ogni B-roll/card deve aggiungere prova o spiegazione che la voce da sola non mostra (`[[Retention-Physics]]`) |
| **3. Ritmo** | **10%** | Il taglio arriva al momento percettivamente "giusto"? | Su moto: taglia **1–2 frame prima del beat**; su parlato: taglia prima di consonanti dure (`t, k, p, b`), mai dentro vocali tenute |
| **4. Eye-Trace** | **7%** | Dove guarda lo spettatore alla fine di A coincide con il punto focale di B? | Mantieni `EYE_LINE = 0.38` coerente fra `a-roll` e `punch-115`, e usa un **Persistent Actor** nelle transizioni motion |
| **5. Piano 2D / Composizione** | **5%** | I soggetti rispettano la Safe Box `1080×1920` senza scatti bruschi? | Non saltare da un soggetto in alto a sinistra a uno in basso a destra senza ponte visivo |
| **6. Continuità Spazio 3D** | **4%** | Direzione del moto e luce restano coerenti? | Se l'elemento esce a destra, il successivo entra da sinistra seguendo lo stesso flusso vettoriale |

---

## 2. J-Cut & L-Cut Funzionali (Cucire le Scene sul Suono)

Il montaggio AI taglia quasi sempre video e audio esattamente sullo stesso frame (*L-butt hard cut*), creando l'effetto "blocchi LEGO incollati". I tagli umani usano asincronia controllata:

- **J-Cut (`Audio Lead`: `2–6 frame` / `0.15–0.50 s` prima del video)**:
  - L'audio della scena B (o il respiro/prima parola dello speaker B, o il click d'ingresso di un B-roll) **entra sotto gli ultimi frame di A**.
  - *Funzione psicologica*: tira in avanti lo spettatore eliminando il micro-vuoto cognitivo sul cambio scena; micidiale nei podcast dialogati (*pre-lap*) per dare sensazione di botta e risposta vivo.
- **L-Cut (`Audio Lag`: `0.20–0.50 s` oltre il taglio video)**:
  - Il video taglia su B (es. reaction shot o B-roll illustrativo), mentre la coda della frase o del suono ambiente di A **scorre sotto i primi frame di B**.
  - *Funzione psicologica*: rende fluido il passaggio dal volto alla prova visiva (`a-roll -> b-roll-card`) mostrando la reazione o l'ambiente prima che la frase cambi.
- **Regola di Sicurezza**: in un export verso NLE o `join.py`, assicurati di avere almeno `0.5 s` di handle su entrambe le estremità della clip per poter scivolare `J/L` senza restare a corto di frame.

---

## 3. Pattern Interrupt con Funzione Narrativa

Un "pattern interrupt" ogni 2 secondi senza scopo genera stanchezza sensoriale (*scroll fatigue*). Ogni interrupt deve svolgere uno dei 4 ruoli narrativi:

1. **Evidenza (`Proof Interrupt`)**: passa a `split-receipt` con highlight animato esattamente quando il parlato formula una tesi verificabile.
2. **Enfasi Emotiva (`Punch Interrupt`)**: `a-roll -> punch-115` quando la voce cambia registro (da spiegazione neutra a verità scomoda o numero chiave).
3. **Escalation (`Build Interrupt`)**: `card:` cumulativa che aggiunge righe mentre lo speaker enumera 3 punti (1 riga = 1 battito).
4. **Reset Attentivo (`Re-Hook Interrupt`)**: ogni `8–12s`, cambio di scala radicale (`kinetic-callout` full frame o inversione dark/light controllata) legato a un cambio di sotto-argomento.

---

## 4. Curva Tension-Release & Varianza ASL

- **Trappola della Monotonia**: tagliare 10 shot consecutivi tutti a `2.0s` addormenta il cervello anche se il ritmo sembra veloce (`2.0 - 2.0 - 2.0` = metronomo).
- **Golden Varianza (`Ultimate-Video-Editing-Skills`)**: alterna compressione ed espansione (`0.9s -> 2.1s -> 3.8s -> 1.4s -> 1.1s -> 2.6s -> 1.5s`).
- **Regola della Pausa Conservata (`unofficial-davinci-mcp`)**: nei talking-head/podcast, **preserva 1 pausa naturale ogni 3–4 tagliate** e proteggi le respirazioni *alla fine* delle frasi (taglia il respiro *prima* dell'attacco se è un sospiro lungo, mai il respiro finale di scarico che dà umanità).
- **Struttura 3 Atti Compressa in Short-Form (`24–55 s`)**:
  1. **Atto 1 — Hook & Conflitto (`0 – 3s`, ~10%)**: payoff o contrasto + Mute-Test + Open Loop.
  2. **Atto 2 — Escalation & Prove (`3s – 80%`)**: sviluppo a micro-archi crescenti intervallati da Re-Hooks ogni `8–12s` (ogni sezione leggermente più incisiva della precedente).
  3. **Atto 3 — Climax, Risoluzione & Chiusura Circolare (`80% – 100%`)**: chiusura dell'open loop iniziale + 1–2 beat di respiro sul payoff + CTA nitida su button ending musicale.
