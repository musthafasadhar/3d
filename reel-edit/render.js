const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const [pass, outDir, list] = process.argv.slice(2); fs.mkdirSync(outDir, { recursive: true });
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  p.on('console', m => { if (m.type() === 'error') console.log('ERR', m.text()); }); p.on('pageerror', e => console.log('PAGEERR', e.message));
  await p.goto(`http://localhost:8765/index.html?pass=${pass}`); await p.waitForFunction(() => window.ready === true, null, { timeout: 120000 });
  let frames;
  if (list && list.startsWith('r:')) { frames = []; for (const r of list.slice(2).split(',')) { const [a, b] = r.split('-').map(Number); for (let i = a; i <= b; i++) if (!fs.existsSync(`${outDir}/${String(i).padStart(5, '0')}.jpg`)) frames.push(i); } }
  else if (list) frames = list.split(',').map(Number);
  else { frames = []; for (let i = 0; i < 1901; i++) frames.push(i); }
  let n = 0, t0 = Date.now();
  for (const i of frames) {
    const isT = list && !list.startsWith('r:'); const t = isT ? i : i / 30; const vis = await p.evaluate(t => window.renderAt(t), t); if (!vis) continue;
    const name = isT ? `test_${i}` : String(i).padStart(5, '0');
    await p.screenshot({ path: `${outDir}/${name}.${pass === 'g' ? 'jpg' : 'png'}`, type: pass === 'g' ? 'jpeg' : 'png', quality: pass === 'g' ? 93 : undefined, omitBackground: pass === 't' });
    if (++n % 100 === 0) console.log(pass, n, 'frames', ((Date.now() - t0) / n).toFixed(0), 'ms/frame');
  }
  console.log('done', pass, n); await b.close();
})();
