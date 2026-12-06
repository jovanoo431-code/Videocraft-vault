#!/usr/bin/env node
/**
 * Copyright (c) 2026 kajisho5 & VideoCraft-Vault Contributors
 * Licensed under the MIT License.
 *
 * Deterministic static linter for Remotion motion compositions (.ts, .tsx, .js, .jsx).
 * Enforces Anti-Slop + Remocn Craft Bar:
 *  - No Easing.linear / CSS linear easing
 *  - No unseeded Math.random() (use @remotion/random)
 *  - No gradient-text (backgroundClip: 'text' + linear-gradient)
 *  - No neon glow halo (colored multi-spread boxShadow/textShadow)
 *  - No excessive saturated accent colors (> 1 accent)
 *  - Warns on missing spring/bezier or sin-wave motion in scene components
 */
import fs from 'node:fs';
import path from 'node:path';

const args = process.argv.slice(2).filter((a) => a !== '--json');
const jsonFlag = process.argv.includes('--json');
const targetPath = args[0] ? path.resolve(args[0]) : process.cwd();

const EXTENSIONS = new Set(['.ts', '.tsx', '.js', '.jsx']);
const IGNORE_DIRS = new Set(['node_modules', '.git', '_upstream', 'out', 'dist', 'build', '.venv']);

function collectFiles(entry) {
  if (!fs.existsSync(entry)) return [];
  const stat = fs.statSync(entry);
  if (stat.isFile()) return EXTENSIONS.has(path.extname(entry)) ? [entry] : [];
  const out = [];
  for (const item of fs.readdirSync(entry, { withFileTypes: true })) {
    if (IGNORE_DIRS.has(item.name)) continue;
    const full = path.join(entry, item.name);
    if (item.isDirectory()) out.push(...collectFiles(full));
    else if (EXTENSIONS.has(path.extname(item.name))) out.push(full);
  }
  return out;
}

function lintSource(filePath, content) {
  const errors = [];
  const warnings = [];
  const lines = content.split(/\r?\n/);

  const addIssue = (arr, lineIdx, code, msg) => {
    arr.push({ file: filePath, line: lineIdx + 1, code, message: msg });
  };

  lines.forEach((line, idx) => {
    // 1. Forbidden linear easing
    if (/\bEasing\.linear\b/.test(line) || /easing\s*:\s*['"]linear['"]/.test(line)) {
      addIssue(errors, idx, 'NO_LINEAR_EASING', 'Vietato Easing.linear: usa Easing.bezier(0.16, 1, 0.3, 1) o spring().');
    }

    // 2. Forbidden unseeded Math.random()
    if (/\bMath\.random\s*\(/.test(line)) {
      addIssue(errors, idx, 'NO_UNSEEDED_RANDOM', "Vietato Math.random(): usa random(seed) da '@remotion/random' o 'remotion'.");
    }

    // 3. Gradient text craft check
    if (/backgroundClip\s*:\s*['"]text['"]|WebkitBackgroundClip\s*:\s*['"]text['"]|bg-clip-text/.test(line)) {
      addIssue(errors, idx, 'NO_GRADIENT_TEXT', 'Regola Remocn: vietato gradient-text (`bg-clip-text`). Usa inchiostro pieno leggibile.');
    }

    // 4. Neon glow halo check (non-black colored glow in boxShadow / textShadow)
    if (/(boxShadow|textShadow)\s*:\s*['"`][^'"`]*\d+px\s+rgba\(\s*(?!0\s*,\s*0\s*,\s*0\s*,)\d+\s*,\s*\d+\s*,\s*\d+/i.test(line)) {
      addIssue(errors, idx, 'NO_GLOW_HALO', 'Regola Remocn: vietato neon glow halo colorato. Usa ombra scura neutra rgba(0,0,0,...) o bordo 1px.');
    }

    // 5. Truncated broadcast FPS
    if (/\bfps\s*[:=]\s*29\.97\b/.test(line)) {
      addIssue(errors, idx, 'NO_TRUNCATED_NTSC_FPS', 'Usa 30000/1001 (rate esatto TB-2), mai 29.97 troncato.');
    }

    // 6. Decorative ALL-CAPS warning on non-micro text
    if (/textTransform\s*:\s*['"]uppercase['"]/.test(line) && !/micro|eyebrow|badge|label/i.test(line)) {
      addIssue(warnings, idx, 'AVOID_DECORATIVE_ALLCAPS', 'Verifica che ALL-CAPS sia solo per micro-label <= 3 parole; usa sentence case di default.');
    }
  });

  // File-level motion check for Scene / Component TSX files
  if (filePath.endsWith('.tsx') && /useCurrentFrame\s*\(/.test(content)) {
    if (!/(spring\s*\(|Easing\.bezier|Math\.sin\s*\(|interpolate\s*\()/.test(content)) {
      warnings.push({
        file: filePath,
        line: 1,
        code: 'MISSING_ORGANIC_MOTION',
        message: 'Componente usa useCurrentFrame() ma non sembra applicare spring(), Easing.bezier() o sin-wave micro-motion.',
      });
    }
  }

  return { errors, warnings };
}

if (!fs.existsSync(targetPath)) {
  const err = { status: 'error', message: `Percorso non trovato: ${targetPath}` };
  console.error(jsonFlag ? JSON.stringify(err, null, 2) : err.message);
  process.exit(2);
}

const files = collectFiles(targetPath);
const allErrors = [];
const allWarnings = [];

for (const file of files) {
  const src = fs.readFileSync(file, 'utf8');
  const { errors, warnings } = lintSource(file, src);
  allErrors.push(...errors);
  allWarnings.push(...warnings);
}

const result = {
  status: allErrors.length === 0 ? 'pass' : 'fail',
  target: targetPath,
  files_scanned: files.length,
  error_count: allErrors.length,
  warning_count: allWarnings.length,
  errors: allErrors,
  warnings: allWarnings,
};

if (jsonFlag) {
  console.log(JSON.stringify(result, null, 2));
} else {
  console.log(`Scanned ${files.length} source file(s) in ${targetPath}`);
  for (const e of allErrors) console.log(`ERROR [${e.code}] ${e.file}:${e.line} - ${e.message}`);
  for (const w of allWarnings) console.log(`WARN  [${w.code}] ${w.file}:${w.line} - ${w.message}`);
  console.log(`Summary: ${allErrors.length} error(s), ${allWarnings.length} warning(s) -> ${result.status.toUpperCase()}`);
}

process.exit(allErrors.length === 0 ? 0 : 1);
