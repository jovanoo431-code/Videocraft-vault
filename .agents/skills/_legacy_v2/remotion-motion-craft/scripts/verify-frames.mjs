#!/usr/bin/env node
/**
 * Copyright (c) 2026 kajisho5 & VideoCraft-Vault Contributors
 * Licensed under the MIT License (adapted from remotion-ffmpeg-skill patterns).
 *
 * Frame extraction & visual verification helper for 3-frame beat inspection
 * (opening, entry, settled, end-of-hold, safe final frame) + CFR / BT.709 gate.
 *
 * Clamps the tail sample to Math.max(0, Math.floor(duration * fps) - 3)
 * to avoid Windows FFmpeg AAC container-tail seek failures.
 */
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const isWin = process.platform === 'win32';
const rawArgs = process.argv.slice(2);
const jsonFlag = rawArgs.includes('--json');
const strictCfr = rawArgs.includes('--strict-cfr');
const posArgs = rawArgs.filter((a) => !a.startsWith('--'));

function runBin(bin, args) {
  if (isWin) {
    return spawnSync('cmd.exe', ['/d', '/s', '/c', bin, ...args], {
      encoding: 'utf8',
      windowsHide: true,
    });
  }
  return spawnSync(bin, args, { encoding: 'utf8' });
}

function parseFrac(fracStr) {
  if (!fracStr || !fracStr.includes('/')) return Number(fracStr || 0);
  const [n, d] = fracStr.split('/').map(Number);
  return d ? n / d : 0;
}

if (posArgs.length < 1) {
  console.error('Uso: node verify-frames.mjs <video.mp4> [out_dir] [--strict-cfr] [--json]');
  process.exit(2);
}

const videoPath = path.resolve(posArgs[0]);
const outDir = path.resolve(posArgs[1] || path.join(path.dirname(videoPath), 'verify_frames'));

if (!fs.existsSync(videoPath)) {
  const err = { status: 'error', message: `Video non trovato: ${videoPath}` };
  console.error(jsonFlag ? JSON.stringify(err, null, 2) : err.message);
  process.exit(2);
}

const probe = runBin('ffprobe', [
  '-v', 'error',
  '-show_format',
  '-show_streams',
  '-of', 'json',
  videoPath,
]);

if (probe.status !== 0) {
  const err = { status: 'error', message: `ffprobe fallito: ${probe.stderr}` };
  console.error(jsonFlag ? JSON.stringify(err, null, 2) : err.message);
  process.exit(1);
}

const meta = JSON.parse(probe.stdout);
const vStream = (meta.streams || []).find((s) => s.codec_type === 'video');
if (!vStream) {
  console.error('Nessuno stream video trovato.');
  process.exit(1);
}

const duration = Number(vStream.duration || meta.format?.duration || 0);
const rFps = parseFrac(vStream.r_frame_rate);
const avgFps = parseFrac(vStream.avg_frame_rate);
const fps = rFps > 0 ? rFps : 30;
const cfrOk = Math.abs(rFps - avgFps) < 0.05;
const colorOk = !vStream.color_space || vStream.color_space === 'bt709' || vStream.color_space === 'unknown';

fs.mkdirSync(outDir, { recursive: true });

// Clamped safe tail frame avoids AAC container offset seek failure on Windows
const safeTailFrame = Math.max(0, Math.floor(duration * fps) - 3);
const safeTailSec = Number((safeTailFrame / fps).toFixed(3));

const checkpoints = [
  { label: '01_opening_0s', sec: 0.0 },
  { label: '02_first_change_0p8s', sec: Math.min(0.8, Math.max(0, duration * 0.25)) },
  { label: '03_beat_entry', sec: Number((duration * 0.18).toFixed(3)) },
  { label: '04_beat_settled', sec: Number((duration * 0.50).toFixed(3)) },
  { label: '05_beat_end_of_hold', sec: Number((duration * 0.85).toFixed(3)) },
  { label: '06_tail_safe', sec: safeTailSec },
];

const extracted = [];
const failed = [];

for (const cp of checkpoints) {
  const outFile = path.join(outDir, `${cp.label}.jpg`);
  const res = runBin('ffmpeg', [
    '-y',
    '-ss', String(cp.sec),
    '-i', videoPath,
    '-frames:v', '1',
    '-q:v', '2',
    outFile,
  ]);
  const ok = res.status === 0 && fs.existsSync(outFile) && fs.statSync(outFile).size > 0;
  if (ok) extracted.push({ ...cp, path: outFile, bytes: fs.statSync(outFile).size });
  else failed.push({ ...cp, path: outFile, error: (res.stderr || '').slice(-200) });
}

const okOverall = failed.length === 0 && (!strictCfr || cfrOk);
const report = {
  status: okOverall ? 'pass' : 'fail',
  video: videoPath,
  stream: {
    width: vStream.width,
    height: vStream.height,
    r_frame_rate: vStream.r_frame_rate,
    avg_frame_rate: vStream.avg_frame_rate,
    cfr_ok: cfrOk,
    color_space: vStream.color_space || 'unspecified',
    color_ok: colorOk,
    duration_s: Number(duration.toFixed(3)),
  },
  extracted_count: extracted.length,
  failed_count: failed.length,
  extracted,
  failed,
};

if (jsonFlag) {
  console.log(JSON.stringify(report, null, 2));
} else {
  console.log(`Video: ${vStream.width}x${vStream.height}, r_fps=${vStream.r_frame_rate}, avg_fps=${vStream.avg_frame_rate} (CFR=${cfrOk}), dur=${duration.toFixed(2)}s`);
  console.log(`Frames extracted: ${extracted.length}, failed: ${failed.length} -> ${outDir}`);
  if (failed.length > 0) {
    for (const f of failed) console.log(`FAIL ${f.label} (${f.sec}s): ${f.error}`);
  }
}

process.exit(okOverall ? 0 : 1);
