const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
(async () => {
  const srv = http.createServer((q, s) => { const p = path.join(__dirname, decodeURIComponent(q.url.split('?')[0])); if (!fs.existsSync(p)) { s.writeHead(404); return s.end(); }
    s.writeHead(200, { 'Content-Type': p.endsWith('.js') ? 'text/javascript' : 'text/html' }); fs.createReadStream(p).pipe(s); }).listen(8765);
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const pg = await b.newPage({ viewport: { width: 1600, height: 2000 } });
  pg.on('console', m => console.log('console', m.text())); pg.on('pageerror', e => console.log('err', e.message));
  await pg.goto('http://localhost:8765/chair.html' + (process.argv[2] || ''));
  await pg.waitForFunction(() => window.__ready, null, { timeout: 120000 });
  console.log(JSON.stringify(await pg.evaluate(() => window.__info)));
  await pg.screenshot({ path: process.argv[3] || 'chair.png', omitBackground: true });
  await b.close(); srv.close();
})();
