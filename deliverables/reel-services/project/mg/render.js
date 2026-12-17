// usage: node render.js OUTDIR fps [t1,t2,...]  (no list = full timeline)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const out = process.argv[2], fps = +process.argv[3] || 30;
  const list = process.argv[4] ? process.argv[4].split(',').map(Number) : null;
  const cfg = fs.existsSync(path.join(__dirname, 'cfg.json')) ? fs.readFileSync(path.join(__dirname, 'cfg.json'), 'utf8') : '{}';
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await page.addInitScript(`window.CFG=${cfg};`);
  await page.goto('file://' + path.join(__dirname, 'index.html'));
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(300);
  const END = await page.evaluate(() => window.END);
  const times = list || Array.from({ length: Math.round(END * fps) }, (_, i) => i / fps);
  const meta = [];
  for (let i = 0; i < times.length; i++) {
    const t = times[i];
    const info = await page.evaluate(t => { document.body.className = 'fgpass'; return window.render(t); }, t);
    const tag = list ? `t${t.toFixed(2)}` : String(i).padStart(5, '0');
    await page.screenshot({ path: `${out}/fg_${tag}.png`, omitBackground: true });
    if (info.bg) {
      await page.evaluate(() => { document.body.className = 'bgpass'; });
      await page.screenshot({ path: `${out}/bg_${tag}.png`, omitBackground: true });
    }
    info.tag = tag; info.i = i; meta.push(info);
    if (i % 60 === 0) console.log('frame', i, '/', times.length, 't=', t.toFixed(2));
  }
  fs.writeFileSync(`${out}/meta.json`, JSON.stringify(meta));
  await browser.close();
})();
