// Renders each B-roll scene in scenes.html frame by frame (deterministic, 30 fps)
// and encodes 1080x1920 H.264 MP4s into ../out.
// Usage: node render.mjs [B01 B02 ...] [--phone "+91 98765 43210"]
import { createRequire } from 'node:module';
import { spawn, execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { fileURLToPath, pathToFileURL } from 'node:url';

const { chromium } = createRequire(import.meta.url)('playwright');

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, '..');
const OUT = path.join(ROOT, 'out');
const STOCK = path.join(ROOT, 'stock');
const CACHE = process.env.BROLL_CACHE || path.join(os.tmpdir(), 'omax-broll-frames');
const FPS = 30;

// Stock background per scene: clip id, start second, horizontal crop focus (0..1)
const BG = {
  B01: { id: '41856', ss: 4.9, fx: 0.22 },
  B05: { id: '43270', ss: 0.0, vertical: true },
  B06: { id: '4385', ss: 1.0, fx: 0.6 },
  B07: { id: '41222', ss: 0.0, fx: 0.2 },
  B12: { id: '4043', ss: 2.0, fx: 0.35 },
};

const args = process.argv.slice(2);
let phone = null;
const ids = [];
for (let i = 0; i < args.length; i++) {
  if (args[i] === '--phone') phone = args[++i];
  else ids.push(args[i]);
}

function extractBg(id, dur) {
  const b = BG[id];
  const dir = path.join(CACHE, `${id}_${b.id}`);
  if (fs.existsSync(path.join(dir, 'done'))) return dir;
  fs.mkdirSync(dir, { recursive: true });
  const vf = b.vertical
    ? `fps=${FPS},scale=1188:2112`
    : `fps=${FPS},scale=-2:2112,crop=1188:2112:'(in_w-1188)*${b.fx}':0`;
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-ss', String(b.ss), '-i', path.join(STOCK, `${b.id}.mp4`),
    '-t', String(dur + 0.3), '-vf', vf, '-q:v', '2', path.join(dir, '%04d.jpg')]);
  fs.writeFileSync(path.join(dir, 'done'), '');
  return dir;
}

async function renderScene(browser, id) {
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  const q = new URLSearchParams({ scene: id });
  if (phone) q.set('phone', phone);
  await page.goto(pathToFileURL(path.join(HERE, 'scenes.html')).href + '?' + q);
  await page.evaluate(() => window.ready);
  const meta = await page.evaluate((id) => window.SCENES[id], id);
  const frames = Math.round(meta.dur * FPS);
  const bgDir = meta.bg ? extractBg(id, meta.dur) : null;
  const avail = bgDir ? fs.readdirSync(bgDir).filter((f) => f.endsWith('.jpg')).length : 0;
  const file = path.join(OUT, `${id}_${meta.name}.mp4`);

  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
    '-vf', 'noise=alls=4:allf=t,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-maxrate', '24M', '-bufsize', '48M',
    '-profile:v', 'high', '-r', String(FPS), '-movflags', '+faststart', file], { stdio: ['pipe', 'inherit', 'inherit'] });
  const done = new Promise((res, rej) => ff.on('close', (c) => (c ? rej(new Error(`ffmpeg ${c} on ${id}`)) : res())));

  for (let f = 0; f < frames; f++) {
    const t = f / FPS;
    if (bgDir) {
      const n = Math.min(f + 1, avail);
      await page.evaluate((src) => window.setBg(src), pathToFileURL(path.join(bgDir, String(n).padStart(4, '0') + '.jpg')).href);
    }
    await page.evaluate((t) => window.renderAt(t), t);
    const buf = await page.screenshot({ type: 'jpeg', quality: 96 });
    if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await done;
  await page.close();
  console.log(`✓ ${path.basename(file)}  (${meta.dur}s, ${frames} frames)`);
  return file;
}

fs.mkdirSync(OUT, { recursive: true });
const browser = await chromium.launch();
const probe = await browser.newPage();
await probe.goto(pathToFileURL(path.join(HERE, 'scenes.html')).href);
const all = Object.keys(await probe.evaluate(() => window.SCENES));
await probe.close();
const queue = ids.length ? ids : all;
const CONC = Number(process.env.CONC || 3);
let next = 0;
await Promise.all(Array.from({ length: Math.min(CONC, queue.length) }, async () => {
  while (next < queue.length) await renderScene(browser, queue[next++]);
}));
await browser.close();
