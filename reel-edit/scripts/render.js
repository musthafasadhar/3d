// Composites the motion-graphics layer over each base frame in headless Chromium.
// usage: node render.js BASE_DIR OUT_DIR FPS N_FRAMES [start] [end] [step]
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
const [,, BASE, OUT, FPS, NF, A, B, STEP] = process.argv;
const fps = +FPS, nf = +NF, a = +(A || 0), b = +(B || nf), step = +(STEP || 1);
fs.mkdirSync(OUT, { recursive: true });
(async () => {
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files', '--disable-web-security', '--force-color-profile=srgb'] });
  const P = 4, frames = [];
  for (let i = a; i < b; i += step) frames.push(i);
  let next = 0, done = 0; const t0 = Date.now();
  await Promise.all([...Array(P)].map(async () => {
    const ctx = await browser.newContext({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
    const page = await ctx.newPage();
    page.on('pageerror', e => console.error('PAGEERR', e.message));
    await page.goto('file://' + path.resolve(__dirname, 'overlay.html'));
    await page.waitForFunction(() => window.READY === true, null, { timeout: 30000 });
    await page.evaluate(() => document.fonts.ready);
    while (next < frames.length) {
      const i = frames[next++];
      const bg = 'file://' + path.resolve(BASE, String(i).padStart(5, '0') + '.png');
      await page.evaluate(([t, bg]) => window.renderFrame(t, bg), [i / fps, bg]);
      await page.screenshot({ path: path.join(OUT, String(i).padStart(5, '0') + '.png'), type: 'png' });
      if (++done % 60 === 0) console.log(`${done}/${frames.length} ${((Date.now() - t0) / 1000).toFixed(0)}s`);
    }
    await ctx.close();
  }));
  await browser.close();
  console.log('done', done);
})();
