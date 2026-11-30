// Renders every screen module in src/screens to html/ + screens/ (PNG @2x).
// usage: node src/render.js [moduleFilter] [idFilter]
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const ROOT = path.join(__dirname, '..');
const OUT_HTML = path.join(ROOT, 'html');
const OUT_PNG = path.join(ROOT, 'screens');
fs.mkdirSync(OUT_HTML, { recursive: true });
fs.mkdirSync(OUT_PNG, { recursive: true });

const css = fs.readFileSync(path.join(__dirname, 'styles.css'), 'utf8');
const page = (s) => `<!doctype html><html><head><meta charset="utf-8"><title>${s.title}</title>
<link rel="stylesheet" href="../assets/fonts/fonts.css"><style>${css}${s.css || ''}</style></head>
<body><div class="screen ${s.long ? 'long' : ''}" style="${s.bg ? `background:${s.bg};` : ''}${s.height ? `height:${s.height}px;` : ''}">${s.html}</div></body></html>`;

(async () => {
  const [modFilter, idFilter] = process.argv.slice(2);
  const dir = path.join(__dirname, 'screens');
  const mods = fs.readdirSync(dir).filter((f) => f.endsWith('.js') && (!modFilter || modFilter === 'all' || f.includes(modFilter))).sort();
  const screens = [];
  for (const m of mods) {
    delete require.cache[require.resolve(path.join(dir, m))];
    for (const s of require(path.join(dir, m))) screens.push({ ...s, module: m });
  }
  const todo = screens.filter((s) => !idFilter || idFilter.split(',').some((f) => s.id.startsWith(f) || s.slug.includes(f)));
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  const run = async (s) => {
    const file = `${s.id}-${s.slug}`;
    fs.writeFileSync(path.join(OUT_HTML, file + '.html'), page(s));
    const p = await ctx.newPage();
    await p.goto('file://' + path.join(OUT_HTML, file + '.html'));
    await p.evaluate(() => document.fonts.ready);
    await p.waitForLoadState('networkidle');
    await p.waitForTimeout(150);
    const el = await p.$('.screen');
    await el.screenshot({ path: path.join(OUT_PNG, file + '.png') });
    await p.close();
    return file;
  };
  const q = [...todo];
  const workers = Array.from({ length: 6 }, async () => { while (q.length) { const s = q.shift(); try { await run(s); } catch (e) { console.error('FAIL', s.id, e.message); } } });
  await Promise.all(workers);
  await browser.close();
  console.log(`rendered ${todo.length} screen(s) from ${mods.join(', ')}`);
})();
