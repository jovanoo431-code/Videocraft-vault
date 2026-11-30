#!/usr/bin/env node
/**
 * VideoCraft-Vault v2.0 — Pre-Render Deterministic Plan, Token & Craft Linter
 * Usage:
 *   node scripts/lint_edit.mjs <project_dir | golden_root | edit-plan.md | style-tokens.json | component.tsx> [--json]
 */
import fs from 'node:fs';
import path from 'node:path';

const rawArgs = process.argv.slice(2);
const jsonFlag = rawArgs.includes('--json');
const targetArg = rawArgs.find((a) => !a.startsWith('--'));

if (!targetArg) {
  console.error('Uso: node scripts/lint_edit.mjs <dir_o_file> [--json]');
  process.exit(2);
}

const rootTarget = path.resolve(targetArg);
if (!fs.existsSync(rootTarget)) {
  console.error(`Percorso non trovato: ${rootTarget}`);
  process.exit(2);
}

const IGNORE_DIRS = new Set(['node_modules', '.git', '_upstream', 'out', 'dist', '.venv']);
const TALKING_HEAD_STYLES = new Set(['tight', 'youtube', 'podcast', 'podcast-clip', 'talking-head']);
const SPEAKER_TYPES = new Set(['a-roll', 'punch', 'split']);
const REQUIRED_FM_KEYS = ['type', 'category', 'status', 'tags', 'updated'];

const errors = [];
const warnings = [];
let unitsChecked = 0;

function addErr(file, code, msg) {
  errors.push({ file, code, message: msg });
}

function addWarn(file, code, msg) {
  warnings.push({ file, code, message: msg });
}

function parseFrontmatter(mdText) {
  const m = mdText.match(/^---\r?\n([\s\S]*?)\r?\n---/);
  if (!m) return null;
  const fm = {};
  for (const line of m[1].split(/\r?\n/)) {
    const kv = line.match(/^([a-zA-Z0-9_-]+)\s*:\s*(.*)$/);
    if (kv) fm[kv[1]] = kv[2].trim().replace(/^["']|["']$/g, '');
  }
  return fm;
}

function stripCell(s) {
  return s.replace(/`/g, '').replace(/\*\*/g, '').replace(/\s*s$/i, '').trim();
}

function checkStyleTokens(filePath) {
  unitsChecked++;
  let data;
  try {
    data = JSON.parse(fs.readFileSync(filePath, 'utf8').replace(/^\uFEFF/, ''));
  } catch (e) {
    addErr(filePath, 'INVALID_JSON', `style-tokens.json malformato: ${e.message}`);
    return null;
  }

  const accents = data?.colors?.accents;
  const singleAccent = data?.colors?.accent;
  if (Array.isArray(accents)) {
    if (accents.length > 1) {
      addErr(filePath, 'TOO_MANY_ACCENTS', `colors.accents contiene ${accents.length} accenti; massimo consentito: 1.`);
    }
    if (accents.length === 0 && !singleAccent) {
      addWarn(filePath, 'MISSING_ACCENT', 'Nessun accent color esplicito configurato.');
    }
  } else if (!singleAccent) {
    addWarn(filePath, 'MISSING_ACCENT', 'Specifica colors.accent e colors.accents ([1]).');
  }

  const guards = data?.craft_guards || {};
  if (guards.maxAccentColors !== undefined && guards.maxAccentColors > 1) {
    addErr(filePath, 'GUARD_MAX_ACCENTS', 'craft_guards.maxAccentColors deve essere <= 1.');
  }
  if (guards.allowGlowHalo === true) addErr(filePath, 'GUARD_GLOW_HALO', 'craft_guards.allowGlowHalo deve essere false.');
  if (guards.allowGradientText === true) addErr(filePath, 'GUARD_GRADIENT_TEXT', 'craft_guards.allowGradientText deve essere false.');
  if (guards.allowDecorativeAllCaps === true) addErr(filePath, 'GUARD_ALL_CAPS', 'craft_guards.allowDecorativeAllCaps deve essere false.');
  if (guards.allowLinearEasing === true) addErr(filePath, 'GUARD_LINEAR_EASING', 'craft_guards.allowLinearEasing deve essere false.');

  if (data?.safeZones?.caption_max_y_px > 1480) {
    addErr(filePath, 'UNSAFE_CAPTION_Y', `caption_max_y_px=${data.safeZones.caption_max_y_px} supera 1480px.`);
  }
  if (data?.audio) {
    if (data.audio.target_lufs < -16.5 || data.audio.target_lufs > -12.5) {
      addErr(filePath, 'AUDIO_LUFS_RANGE', `target_lufs=${data.audio.target_lufs} fuori finestra [-16.5, -12.5].`);
    }
    if (data.audio.max_true_peak_dbtp > -1.0) {
      addErr(filePath, 'AUDIO_TRUE_PEAK', `max_true_peak_dbtp=${data.audio.max_true_peak_dbtp} deve essere <= -1.0.`);
    }
    if (data.audio.cut_fade_ms !== undefined && data.audio.cut_fade_ms < 4) {
      addErr(filePath, 'AUDIO_FADE_MS', `cut_fade_ms=${data.audio.cut_fade_ms}ms < 4ms minimo anti-click.`);
    }
  }
  return data;
}

function checkEditPlan(filePath, siblingTokens) {
  unitsChecked++;
  const text = fs.readFileSync(filePath, 'utf8');
  const fm = parseFrontmatter(text);
  if (!fm) {
    addErr(filePath, 'MISSING_FRONTMATTER', 'Manca frontmatter YAML standard Obsidian.');
  } else {
    for (const k of REQUIRED_FM_KEYS) {
      if (!(k in fm)) addErr(filePath, 'MISSING_FM_KEY', `Chiave frontmatter mancante: ${k}`);
    }
  }

  // Detect style
  const styleMatch = text.match(/\*\*Stile:\*\*\s*`?([a-z0-9_-]+)`?/i);
  const style = (fm?.style || styleMatch?.[1] || siblingTokens?.style || 'podcast-clip').toLowerCase();

  // Extract timeline table (header containing Start and End)
  const lines = text.split(/\r?\n/);
  let headerCols = null;
  const rows = [];

  for (let i = 0; i < lines.length; i++) {
    const line = lines[i].trim();
    if (!line.startsWith('|')) {
      if (rows.length > 0) break;
      continue;
    }
    const cells = line.split('|').slice(1, -1).map((c) => c.trim());
    if (!headerCols) {
      const lower = cells.map((c) => c.toLowerCase());
      if (lower.some((c) => c.includes('start')) && lower.some((c) => c.includes('end'))) {
        headerCols = lower;
        i++; // skip separator --- line
      }
      continue;
    }
    if (cells.every((c) => /^[:\s-]+$/.test(c))) continue;
    if (cells.length >= 4) rows.push(cells);
  }

  if (!headerCols || rows.length === 0) {
    addErr(filePath, 'MISSING_TIMELINE_TABLE', 'Tabella timeline Start/End non trovata o vuota in edit-plan.md.');
    return;
  }

  const idxStart = headerCols.findIndex((c) => c.includes('start'));
  const idxEnd = headerCols.findIndex((c) => c.includes('end'));
  const idxTipo = headerCols.findIndex((c) => c.includes('tipo') || c.includes('type') || c.includes('layout'));
  const idxVisual = headerCols.findIndex((c) => c.includes('visual') || c.includes('source') || c.includes('crop'));
  const idxMotion = headerCols.findIndex((c) => c.includes('motion'));
  const idxFunzione = headerCols.findIndex((c) => c.includes('retention') || c.includes('funzione'));

  if (idxFunzione === -1) {
    addErr(filePath, 'MISSING_RETENTION_COLUMN', "La tabella edit-plan.md deve contenere la colonna 'Funzione Retention'.");
  }
  if (idxTipo === -1) {
    addErr(filePath, 'MISSING_TYPE_COLUMN', "La tabella edit-plan.md deve contenere la colonna 'Tipo'.");
  }

  let prevEnd = 0;
  let totalDur = 0;
  let speakerDur = 0;
  let maxBroll = 0;

  rows.forEach((cells, rIdx) => {
    const start = parseFloat(stripCell(cells[idxStart] || ''));
    const end = parseFloat(stripCell(cells[idxEnd] || ''));
    const tipo = stripCell(cells[idxTipo] || '').toLowerCase();
    const visual = idxVisual !== -1 ? (cells[idxVisual] || '').trim() : '';
    const motion = idxMotion !== -1 ? (cells[idxMotion] || '').trim() : '';
    const funzione = idxFunzione !== -1 ? (cells[idxFunzione] || '').trim() : '';

    if (Number.isNaN(start) || Number.isNaN(end) || end <= start) {
      addErr(filePath, 'INVALID_TIMESTAMPS', `Riga ${rIdx + 1}: intervallo invalido (${cells[idxStart]} -> ${cells[idxEnd]}).`);
      return;
    }
    if (rIdx === 0 && Math.abs(start - 0) > 0.01) {
      addErr(filePath, 'NON_ZERO_START', `La timeline deve iniziare a 0.00s (trovato ${start}s).`);
    }
    if (rIdx > 0 && Math.abs(start - prevEnd) > 0.02) {
      addErr(filePath, 'TIMELINE_GAP_OR_OVERLAP', `Riga ${rIdx + 1}: gap o sovrapposizione (${prevEnd}s -> ${start}s).`);
    }
    if (rIdx === 0 && end > 1.05) {
      addErr(filePath, 'FIRST_CHANGE_TOO_LATE', `Primo blocco apertura lungo ${end}s (> 1.0s): viola la regola cambio visivo entro 1s.`);
    }
    if (idxFunzione !== -1 && funzione.length < 3) {
      addErr(filePath, 'EMPTY_RETENTION_FUNCTION', `Riga ${rIdx + 1}: colonna Funzione Retention vuota.`);
    }

    const dur = end - start;
    totalDur += dur;
    if (SPEAKER_TYPES.has(tipo)) speakerDur += dur;
    if (tipo === 'b-roll') maxBroll = Math.max(maxBroll, dur);

    if (/\bstatico\b|\bstatica\b|ferma immobile/i.test(motion) && !/zero static|zero immagini static/i.test(motion)) {
      addErr(filePath, 'STATIC_ELEMENT', `Riga ${rIdx + 1}: movimento statico non ammesso.`);
    }

    const hasGraphicCard = /card:|receipt:|number:|page:|overlay\s+card|grafica/i.test(`${visual} ${motion}`);
    if (TALKING_HEAD_STYLES.has(style) && (tipo === 'a-roll' || tipo === 'punch') && !hasGraphicCard) {
      if (dur >= 10.0) {
        addErr(
          filePath,
          'STATIC_CAMERA_10S',
          `Riga ${rIdx + 1}: shot talking-head statico per ${dur.toFixed(2)}s (>= 10.0s) senza card grafica o punch-in compensativo.`
        );
      } else if (dur > 7.5) {
        addWarn(
          filePath,
          'LONG_STATIC_SHOT_OVER_7S',
          `Riga ${rIdx + 1}: shot talking-head di ${dur.toFixed(2)}s (> 7.5s) senza card grafica o punch-in 110-114%.`
        );
      }
    }

    prevEnd = end;
  });

  if (TALKING_HEAD_STYLES.has(style) && totalDur > 0) {
    const speakerShare = speakerDur / totalDur;
    if (speakerShare < 0.5) {
      addErr(filePath, 'LOW_SPEAKER_SHARE', `Stile '${style}' richiede >= 50% presenza speaker (trovato ${(speakerShare * 100).toFixed(1)}%).`);
    }
    if (maxBroll > 3.55) {
      addErr(filePath, 'BROLL_TOO_LONG', `Stile '${style}' ha un blocco b-roll continuo di ${maxBroll.toFixed(2)}s (> 3.5s).`);
    }
  }
}

function checkCodeSource(filePath) {
  unitsChecked++;
  const lines = fs.readFileSync(filePath, 'utf8').split(/\r?\n/);
  lines.forEach((line, idx) => {
    const ln = idx + 1;
    if (/\bEasing\.linear\b/.test(line) || /easing\s*:\s*['"]linear['"]/.test(line)) {
      addErr(filePath, 'NO_LINEAR_EASING', `Riga ${ln}: vietato Easing.linear.`);
    }
    if (/\bMath\.random\s*\(/.test(line)) {
      addErr(filePath, 'NO_UNSEEDED_RANDOM', `Riga ${ln}: vietato Math.random(), usa random(seed).`);
    }
    if (/backgroundClip\s*:\s*['"]text['"]|WebkitBackgroundClip\s*:\s*['"]text['"]|bg-clip-text/.test(line)) {
      addErr(filePath, 'NO_GRADIENT_TEXT', `Riga ${ln}: vietato gradient-text.`);
    }
    if (/(boxShadow|textShadow)\s*:\s*['"`][^'"`]*\d+px\s+rgba\(\s*(?!0\s*,\s*0\s*,\s*0\s*,)\d+\s*,\s*\d+\s*,\s*\d+/i.test(line)) {
      addErr(filePath, 'NO_GLOW_HALO', `Riga ${ln}: vietato glow halo neon.`);
    }
    if (/\bfps\s*[:=]\s*29\.97\b/.test(line)) {
      addErr(filePath, 'NO_TRUNCATED_NTSC_FPS', `Riga ${ln}: usa 30000/1001, mai 29.97 troncato.`);
    }
  });
}

function scanPath(target) {
  const stat = fs.statSync(target);
  if (stat.isFile()) {
    const name = path.basename(target);
    if (name === 'style-tokens.json') checkStyleTokens(target);
    else if (name === 'edit-plan.md') {
      const sibling = path.join(path.dirname(target), 'style-tokens.json');
      let parsedTok = null;
      if (fs.existsSync(sibling)) {
        try { parsedTok = JSON.parse(fs.readFileSync(sibling, 'utf8')); } catch {}
      }
      checkEditPlan(target, parsedTok);
    } else if (/\.(ts|tsx|js|jsx)$/i.test(name)) {
      checkCodeSource(target);
    }
    return;
  }

  // Directory scan: pair style-tokens.json + edit-plan.md inside same dir cleanly
  const entries = fs.readdirSync(target, { withFileTypes: true });
  let dirTokens = null;
  const tokPath = path.join(target, 'style-tokens.json');
  const planPath = path.join(target, 'edit-plan.md');
  if (fs.existsSync(tokPath)) dirTokens = checkStyleTokens(tokPath);
  if (fs.existsSync(planPath)) checkEditPlan(planPath, dirTokens);

  for (const item of entries) {
    if (IGNORE_DIRS.has(item.name)) continue;
    const full = path.join(target, item.name);
    if (item.isDirectory()) scanPath(full);
    else if (/\.(ts|tsx|js|jsx)$/i.test(item.name) && item.name !== 'lint-rules.mjs') {
      checkCodeSource(full);
    }
  }
}

scanPath(rootTarget);

if (unitsChecked === 0) {
  addErr(rootTarget, 'NOTHING_TO_LINT', 'Nessun style-tokens.json, edit-plan.md o sorgente TS/JS trovato nel percorso.');
}

const report = {
  status: errors.length === 0 ? 'pass' : 'fail',
  target: rootTarget,
  units_checked: unitsChecked,
  error_count: errors.length,
  warning_count: warnings.length,
  errors,
  warnings,
};

if (jsonFlag) {
  console.log(JSON.stringify(report, null, 2));
} else {
  console.log(`VideoCraft Linter: checked ${unitsChecked} artifact(s) in ${rootTarget}`);
  for (const e of errors) console.log(`ERROR [${e.code}] ${e.file}: ${e.message}`);
  for (const w of warnings) console.log(`WARN  [${w.code}] ${w.file}: ${w.message}`);
  console.log(`Result: ${errors.length} error(s), ${warnings.length} warning(s) -> ${report.status.toUpperCase()}`);
}

process.exit(errors.length === 0 ? 0 : 1);
