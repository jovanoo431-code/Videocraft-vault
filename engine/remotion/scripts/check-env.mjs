#!/usr/bin/env node
/**
 * Copyright (c) 2026 kajisho5 & VideoCraft-Vault Contributors
 * Licensed under the MIT License (adapted from remotion-ffmpeg-skill patterns).
 *
 * Environment preflight for remotion-motion-craft (Node, FFmpeg, ffprobe, Python, Chromium).
 * Cross-platform Windows safe (avoids DEP0190 shell:true argument warnings).
 */
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const isWin = process.platform === 'win32';
const jsonFlag = process.argv.includes('--json');

function execCmd(bin, args = []) {
  if (isWin) {
    return spawnSync('cmd.exe', ['/d', '/s', '/c', bin, ...args], {
      encoding: 'utf8',
      windowsHide: true,
    });
  }
  return spawnSync(bin, args, { encoding: 'utf8' });
}

function firstLine(str) {
  return (str || '').split(/\r?\n/).map((s) => s.trim()).find(Boolean) || '';
}

function findChrome() {
  const candidates = [
    process.env.PUPPETEER_EXECUTABLE_PATH,
    process.env.CHROME_PATH,
    'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
    'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/usr/bin/google-chrome',
    '/usr/bin/chromium',
    '/usr/bin/chromium-browser',
  ].filter(Boolean);
  for (const p of candidates) {
    if (fs.existsSync(p)) return p;
  }
  return null;
}

const nodeVer = process.version;
const nodeMajor = Number(nodeVer.replace(/^v/, '').split('.')[0] || 0);

const ffRes = execCmd('ffmpeg', ['-version']);
const ffpRes = execCmd('ffprobe', ['-version']);
const pyRes = execCmd('python', ['--version']);
const npxRes = execCmd('npx', ['--version']);
const chromePath = findChrome();

let hasLibx264 = false;
let hasEbur128 = false;
if (ffRes.status === 0) {
  const enc = execCmd('ffmpeg', ['-hide_banner', '-encoders']);
  hasLibx264 = /\blibx264\b/.test(enc.stdout || '');
  const flt = execCmd('ffmpeg', ['-hide_banner', '-filters']);
  hasEbur128 = /\bebur128\b/.test(flt.stdout || '');
}

const hasLocalRemotion = fs.existsSync(path.join(process.cwd(), 'node_modules', '.bin', isWin ? 'remotion.cmd' : 'remotion'));

const report = {
  status: ffRes.status === 0 && ffpRes.status === 0 && nodeMajor >= 18 ? 'ok' : 'failed',
  platform: process.platform,
  node: { ok: nodeMajor >= 18, version: nodeVer, recommended: '>=20 (Node 24+ per mcp-aftereffects)' },
  npx: { ok: npxRes.status === 0, version: firstLine(npxRes.stdout) },
  ffmpeg: {
    ok: ffRes.status === 0 && hasLibx264 && hasEbur128,
    version: firstLine(ffRes.stdout),
    libx264: hasLibx264,
    ebur128: hasEbur128,
  },
  ffprobe: { ok: ffpRes.status === 0, version: firstLine(ffpRes.stdout) },
  python: { ok: pyRes.status === 0, version: firstLine(pyRes.stdout || pyRes.stderr) },
  chrome: { ok: Boolean(chromePath), path: chromePath },
  remotion_local_bin: hasLocalRemotion,
};

if (jsonFlag) {
  console.log(JSON.stringify(report, null, 2));
} else {
  console.log('=== Remotion Motion Craft Environment Check ===');
  console.log(`Node.js     : ${report.node.ok ? 'OK' : 'MISSING'} (${report.node.version})`);
  console.log(`npx         : ${report.npx.ok ? 'OK' : 'MISSING'} (${report.npx.version || 'n/a'})`);
  console.log(`ffmpeg      : ${report.ffmpeg.ok ? 'OK' : 'FAIL'} (${report.ffmpeg.version || 'n/a'}) [libx264=${hasLibx264}, ebur128=${hasEbur128}]`);
  console.log(`ffprobe     : ${report.ffprobe.ok ? 'OK' : 'FAIL'}`);
  console.log(`python      : ${report.python.ok ? 'OK' : 'WARN'} (${report.python.version || 'n/a'})`);
  console.log(`Chrome/Edge : ${report.chrome.ok ? 'OK' : 'WARN (headless Remotion installerà Chromium)'} (${chromePath || 'not found'})`);
  console.log(`Status      : ${report.status.toUpperCase()}`);
}

process.exit(report.status === 'ok' ? 0 : 1);
