#!/usr/bin/env node
/**
 * VideoCraft-Vault v2.0 Environment & Dependencies Diagnostic
 * Windows-safe (no DEP0190 shell:true args warnings).
 */
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';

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

function firstLine(s) {
  return (s || '').split(/\r?\n/).map((x) => x.trim()).find(Boolean) || '';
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
  return candidates.find((p) => fs.existsSync(p)) || null;
}

const nodeVer = process.version;
const nodeMajor = Number(nodeVer.replace(/^v/, '').split('.')[0] || 0);
const npxRes = execCmd('npx', ['--version']);
const gitRes = execCmd('git', ['--version']);
const uvxRes = execCmd('uvx', ['--version']);
const ffRes = execCmd('ffmpeg', ['-version']);
const ffpRes = execCmd('ffprobe', ['-version']);
const pwRes = execCmd('npx', ['--no-install', 'playwright', '--version']);

// Try python / python3
let pyCmd = 'python';
let pyRes = execCmd('python', ['--version']);
if (pyRes.status !== 0) {
  pyCmd = 'python3';
  pyRes = execCmd('python3', ['--version']);
}

const requiredFfmpegFilters = ['ebur128', 'loudnorm', 'afftdn', 'tblend', 'signalstats', 'blackdetect', 'zscale'];
const filterStatus = {};
let hasLibx264 = false;

if (ffRes.status === 0) {
  const fltOut = execCmd('ffmpeg', ['-hide_banner', '-filters']).stdout || '';
  for (const f of requiredFfmpegFilters) {
    filterStatus[f] = new RegExp(`\\b${f}\\b`).test(fltOut);
  }
  const encOut = execCmd('ffmpeg', ['-hide_banner', '-encoders']).stdout || '';
  hasLibx264 = /\blibx264\b/.test(encOut);
}

// Check Python optional packages in one subprocess
const pyPkgMap = {
  scenedetect: { pip: 'scenedetect[opencv]', installed: false },
  faster_whisper: { pip: 'faster-whisper', installed: false },
  librosa: { pip: 'librosa', installed: false },
  PIL: { pip: 'Pillow', installed: false },
  numpy: { pip: 'numpy', installed: false },
};

if (pyRes.status === 0) {
  const probeScript =
    'import importlib.util, json; ' +
    `mods = ${JSON.stringify(Object.keys(pyPkgMap))}; ` +
    'print(json.dumps({m: importlib.util.find_spec(m) is not None for m in mods}))';
  const pkgProbe = execCmd(pyCmd, ['-c', probeScript]);
  if (pkgProbe.status === 0) {
    try {
      const parsed = JSON.parse(pkgProbe.stdout.trim());
      for (const [k, v] of Object.entries(parsed)) {
        if (pyPkgMap[k]) pyPkgMap[k].installed = Boolean(v);
      }
    } catch {
      // ignore parse failure
    }
  }
}

const missingPipPkgs = Object.values(pyPkgMap)
  .filter((p) => !p.installed)
  .map((p) => p.pip);

const pipInstallCmd =
  missingPipPkgs.length > 0 ? `pip install ${missingPipPkgs.join(' ')}` : null;

const chromePath = findChrome();
const coreOk =
  nodeMajor >= 18 &&
  ffRes.status === 0 &&
  ffpRes.status === 0 &&
  hasLibx264 &&
  pyRes.status === 0 &&
  gitRes.status === 0;

const report = {
  status: coreOk ? 'ok' : 'failed',
  platform: process.platform,
  core: {
    node: { ok: nodeMajor >= 18, version: nodeVer, note: nodeMajor >= 24 ? 'Node 24+ (After Effects MCP ready)' : 'Node 24+ raccomandato per mcp-aftereffects' },
    npx: { ok: npxRes.status === 0, version: firstLine(npxRes.stdout) },
    python: { ok: pyRes.status === 0, cmd: pyCmd, version: firstLine(pyRes.stdout || pyRes.stderr) },
    ffmpeg: { ok: ffRes.status === 0 && hasLibx264, version: firstLine(ffRes.stdout), libx264: hasLibx264, filters: filterStatus },
    ffprobe: { ok: ffpRes.status === 0, version: firstLine(ffpRes.stdout) },
    git: { ok: gitRes.status === 0, version: firstLine(gitRes.stdout) },
    uvx: { ok: uvxRes.status === 0, version: firstLine(uvxRes.stdout) },
  },
  browser: {
    chrome: { ok: Boolean(chromePath), path: chromePath },
    playwright_local: { ok: pwRes.status === 0, version: firstLine(pwRes.stdout) || null },
  },
  python_optional_packages: pyPkgMap,
  recommended_pip_install: pipInstallCmd,
};

if (jsonFlag) {
  console.log(JSON.stringify(report, null, 2));
} else {
  console.log('=== VideoCraft-Vault v2.0 Environment Check ===');
  console.log(`Node.js     : ${report.core.node.ok ? 'OK' : 'FAIL'} (${nodeVer})`);
  console.log(`npx         : ${report.core.npx.ok ? 'OK' : 'FAIL'} (${report.core.npx.version || 'n/a'})`);
  console.log(`Python      : ${report.core.python.ok ? 'OK' : 'FAIL'} (${report.core.python.version || 'n/a'}, cmd=${pyCmd})`);
  console.log(`FFmpeg      : ${report.core.ffmpeg.ok ? 'OK' : 'FAIL'} (${report.core.ffmpeg.version || 'n/a'}, libx264=${hasLibx264})`);
  console.log(`FFmpeg Filt : ${Object.entries(filterStatus).map(([k, v]) => `${k}=${v ? 'OK' : 'MISS'}`).join(', ')}`);
  console.log(`ffprobe     : ${report.core.ffprobe.ok ? 'OK' : 'FAIL'}`);
  console.log(`git / uvx   : git=${report.core.git.ok ? 'OK' : 'FAIL'} (${report.core.git.version || 'n/a'}) | uvx=${report.core.uvx.ok ? 'OK' : 'WARN'} (${report.core.uvx.version || 'n/a'})`);
  console.log(`Chrome/Edge : ${report.browser.chrome.ok ? 'OK' : 'WARN'} (${chromePath || 'not found'})`);
  console.log(`Playwright  : ${report.browser.playwright_local.ok ? `OK (${report.browser.playwright_local.version})` : 'NOT INSTALLED GLOBALLY (Remotion / local npx on-demand)'}`);
  console.log('Python Optional ML/CV/Audio:');
  for (const [mod, info] of Object.entries(pyPkgMap)) {
    console.log(`  - ${mod.padEnd(15)}: ${info.installed ? 'INSTALLED' : 'MISSING (fallback puro FFmpeg attivo)'}`);
  }
  if (pipInstallCmd) {
    console.log(`\nComando suggerito per installare tutte le estensioni Python opzionali:\n  ${pipInstallCmd}`);
  }
  console.log(`\nOverall Core Status: ${report.status.toUpperCase()}`);
}

process.exit(coreOk ? 0 : 1);
