// Usage: node render.js <startFrame> <endFrameExclusive> <outDir> [step]
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
let [a, b, out, step] = [parseInt(process.argv[2]), parseInt(process.argv[3]), process.argv[4], parseInt(process.argv[5] || '1')];
const LIST = process.argv[2].includes(',') ? process.argv[2].split(',').map(Number) : null;
(async () => {
  const br = await chromium.launch({ args: ['--disable-gpu', '--force-color-profile=srgb'] });
  const ctx = await br.newContext({ viewport: { width: 1080, height: 3840 }, deviceScaleFactor: 1 });
  const pg = await ctx.newPage();
  pg.on('pageerror', e => console.error('PAGEERR', e.message));
  pg.on('console', m => { if (m.type() === 'error') console.error('CONSOLE', m.text()); });
  await pg.goto('file://' + path.resolve(__dirname, 'index.html'));
  await pg.evaluate(async () => { await document.fonts.ready; await Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; }))); });
  const cdp = await ctx.newCDPSession(pg);
  await cdp.send('Emulation.setDefaultBackgroundColorOverride', { color: { r: 0, g: 0, b: 0, a: 0 } });
  fs.mkdirSync(out, { recursive: true });
  const frames = LIST || Array.from({length: Math.ceil((b - a) / step)}, (_, k) => a + k * step);
  for (const f of frames) {
    await pg.evaluate(t => window.render(t), f / 30);
    const r = await cdp.send('Page.captureScreenshot', { format: 'png', optimizeForSpeed: true });
    fs.writeFileSync(path.join(out, String(f).padStart(5, '0') + '.png'), Buffer.from(r.data, 'base64'));
  }
  if (!LIST && a === 0) fs.writeFileSync(path.join(out, 'sfx.json'), JSON.stringify(await pg.evaluate(() => window.SFX)));
  await br.close();
})();
