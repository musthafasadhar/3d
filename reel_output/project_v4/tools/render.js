// Deterministic frame renderer: loads reel.html, for each frame sets source frame + time, screenshots.
// usage: node render.js <reel.html> <srcFramesDir> <outDir> <start> <end> [step]
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [html, srcDir, outDir, s, e, st] = process.argv.slice(2);
  const list = s.includes(',') ? s.split(',').map(Number) : null; const start = +s, end = +e, step = +(st || 1);
  const b = await chromium.launch({ args: ['--disable-gpu-vsync', '--force-color-profile=srgb'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  p.on('console', m => { if (m.type() === 'error') console.log('PAGE ERR', m.text()); });
  p.on('pageerror', e => console.log('PAGE EXC', e.message));
  await p.goto('file://' + path.resolve(html));
  await p.evaluate(() => document.fonts.ready);
  await p.waitForFunction(() => window.__ready === true, null, { timeout: 30000 });
  const frames = list || (() => { const a = []; for (let f = start; f <= end; f += step) a.push(f); return a; })();
  for (const f0 of frames) { const f = f0; const srcIdx = Math.min(f, +(process.env.MAXF || 1257));
    const src = 'file://' + path.resolve(srcDir, String(srcIdx).padStart(5, '0') + '.jpg');
    await p.evaluate(async ([src, f]) => { await window.renderFrame(src, f); }, [src, f]);
    await p.screenshot({ path: path.join(outDir, String(f).padStart(5, '0') + '.png'), type: 'png' });
    if (f % 100 === 0) console.log('frame', f);
  }
  await b.close();
})();
