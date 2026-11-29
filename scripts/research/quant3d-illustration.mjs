// Illustration only (graphical abstract of the CMS paper; never a protocol run). Re-runs the registered lambda = 4
// width-ladder anchor (w40-anchor, raw eps4 = 0.0171, dx/W0 = 0.8) with the unchanged solver sources and the same
// fixture path and checkpoint schedule, compares its terminal tip with the archived 2026-11-07 run, and saves the
// terminal stored phase psi (quantized to 8 bits) for rendering.
//   npx vite --port 5199 --strictPort   (repository root, separate shell)
//   node scripts/research/quant3d-illustration.mjs D:/solidify/cms-illustration 5199
import puppeteer from 'puppeteer-core';
import { writeFileSync, mkdirSync, openSync, writeSync, closeSync, readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { execFileSync } from 'node:child_process';
import { closeBrowser } from '../browser-cleanup.mjs';
import { installIllustrationDriver } from './quant3d-illustration-driver.mjs';
import { localTip } from '../fixtures/quant3d-tip-analysis.mjs';
import { fixedTerminalSchedule } from '../fixtures/quant3d-tip-protocol.mjs';
import { LADDER_ARMS } from './quant3d-width-ladder-model.mjs';

const ROOT = fileURLToPath(new URL('../../', import.meta.url));
const OUT = resolve(process.argv[2] ?? 'verify-out/illustration'), PORT = process.argv[3] ?? '5199';
mkdirSync(OUT, { recursive: true });
const arm = LADDER_ARMS.find(a => a.name === 'w40-anchor');
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const sources = ['src/sim3d.ts', 'src/shaders3d.ts', 'src/shaders3d-quant.ts', 'scripts/fixtures/quant3d-tip-driver.mjs',
  'scripts/fixtures/rect3d-specialize.mjs', 'scripts/research/quant3d-illustration-driver.mjs'];
const meta = { purpose: 'illustration only (graphical abstract); not a protocol run', arm, started: new Date().toISOString(),
  source: execFileSync('git', ['rev-parse', 'HEAD'], { cwd: ROOT, encoding: 'utf8' }).trim(),
  sourceHashes: Object.fromEntries(sources.map(p => [p, sha(readFileSync(resolve(ROOT, p)))])) };
const save = () => writeFileSync(resolve(OUT, 'illustration-meta.json'), JSON.stringify(meta, null, 2));
save();
let browser = null, page = null;
try {
  browser = await puppeteer.launch({ executablePath: process.env.CHROME_PATH ?? 'C:/Program Files/Google/Chrome/Application/chrome.exe',
    headless: true, protocolTimeout: 3_600_000, args: ['--enable-unsafe-webgpu', '--enable-gpu'] });
  page = await browser.newPage();
  page.on('pageerror', e => console.error('PAGEERROR', e.message));
  await page.goto(`http://localhost:${PORT}/app/`, { waitUntil: 'networkidle0' });
  await page.waitForFunction(() => !!window.__solidify);
  await page.evaluate(installIllustrationDriver, { latticeKinetics: true });
  meta.adapter = await page.evaluate(() => {
    const a = window.__solidifyTipAdapter;
    return a?.info ? { vendor: a.info.vendor, architecture: a.info.architecture, description: a.info.description } : null;
  });
  meta.setup = await page.evaluate(c => window.__q3vis.stage(c), arm); save();
  const plan = fixedTerminalSchedule({ dt: arm.dt, physicalTimeScale: arm.physicalTimeScale });
  let observed = 0; const t0 = Date.now();
  for (const checkpoint of plan.checkpoints) {
    await page.evaluate(n => window.__q3vis.advance(n), checkpoint.steps - observed);
    observed = checkpoint.steps;
    console.log('ILLUSTRATION-PROGRESS', JSON.stringify({ steps: observed, of: plan.terminalSteps,
      minutes: +((Date.now() - t0) / 60000).toFixed(1) }));
  }
  const raw = await page.evaluate(() => window.__q3vis.sample());
  if (raw.steps !== plan.terminalSteps) throw new Error('terminal step mismatch');
  meta.wallMinutes = (Date.now() - t0) / 60000;
  meta.terminal = { steps: raw.steps, time: raw.time, ...localTip(raw.points, arm.dx) };
  delete meta.terminal.windows;
  save();
  // terminal psi, z-slab by z-slab
  const [nx, ny, nz] = arm.dims, slab = 32, file = resolve(OUT, 'psi_u8.bin');
  const fd = openSync(file, 'w');
  try {
    for (let z0 = 0; z0 < nz; z0 += slab) {
      const k = Math.min(slab, nz - z0);
      const b64 = await page.evaluate((a, b) => window.__q3vis.phase(a, b), z0, k);
      const bytes = Buffer.from(b64, 'base64');
      if (bytes.length !== nx * ny * k) throw new Error('slab size mismatch');
      writeSync(fd, bytes);
    }
  } finally { closeSync(fd); }
  meta.field = { file: 'psi_u8.bin', layout: 'x fastest, then y, then z (C order [z][y][x])', dims: arm.dims, dx: arm.dx,
    quantity: 'stored phase psi = (1 + phi)/2, rounded to round(255 psi)', sha256: sha(readFileSync(file)) };
  meta.deviceErrors = await page.evaluate(() => [...(window.__solidifyTipDeviceErrors ?? [])]);
  meta.finished = new Date().toISOString(); save();
  console.log('ILLUSTRATION-DONE', JSON.stringify({ terminal: { tip: meta.terminal.tip, rho: meta.terminal.rho },
    minutes: +meta.wallMinutes.toFixed(1), deviceErrors: meta.deviceErrors.length }));
} catch (error) {
  meta.exception = error.stack ?? String(error); save(); console.error(meta.exception); process.exitCode = 1;
} finally {
  if (page) { try { await page.evaluate(async () => { await window.__q3vis?.destroy(); window.__solidifyTipDevice?.destroy(); }); } catch {} }
  if (browser) { try { await closeBrowser(browser); } catch {} }
}
