const { chromium } = require('playwright');
const fs = require('fs');
const OUT = process.argv[2], BASE = 'https://avni-health-erp.vercel.app';
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1440, height: 900 } });
  const seen = new Set(), queue = ['/'], report = [];
  while (queue.length && seen.size < 30) {
    const path = queue.shift(); if (seen.has(path)) continue; seen.add(path);
    try { await p.goto(BASE + path, { waitUntil: 'networkidle', timeout: 45000 }); } catch (e) { report.push({path, error: String(e)}); continue; }
    await p.waitForTimeout(1500);
    // scroll to trigger lazy animations
    for (let y = 0; y < 20; y++) { await p.mouse.wheel(0, 900); await p.waitForTimeout(250); }
    await p.waitForTimeout(800);
    const info = await p.evaluate(() => {
      const t = s => [...document.querySelectorAll(s)].map(e => e.innerText.trim()).filter(Boolean);
      const links = [...document.querySelectorAll('a[href]')].map(a => a.getAttribute('href'));
      const cs = getComputedStyle(document.body);
      const h1 = document.querySelector('h1'); const h1s = h1 ? getComputedStyle(h1) : null;
      return { title: document.title, h1: t('h1'), h2: t('h2'), h3: t('h3'), buttons: t('button, a[class*=btn], a[class*=button]').slice(0, 40), links,
        text: document.body.innerText, bodyFont: cs.fontFamily, bodyBg: cs.backgroundColor, bodyColor: cs.color,
        h1Font: h1s && h1s.fontFamily, h1Weight: h1s && h1s.fontWeight, h1Color: h1s && h1s.color,
        metaTheme: (document.querySelector('meta[name=theme-color]')||{}).content };
    });
    const slug = path.replace(/[^a-z0-9]+/gi, '_') || 'home';
    await p.evaluate(() => window.scrollTo(0, 0)); await p.waitForTimeout(600);
    await p.screenshot({ path: `${OUT}/shot_${slug}.png`, fullPage: true });
    await p.screenshot({ path: `${OUT}/hero_${slug}.png` });
    report.push({ path, ...info, links: undefined });
    for (const l of info.links) { if (!l) continue; let u = l;
      if (u.startsWith(BASE)) u = u.slice(BASE.length);
      if (u.startsWith('/') && !u.startsWith('//')) { u = u.split('#')[0].split('?')[0] || '/'; if (!seen.has(u) && !queue.includes(u)) queue.push(u); } }
  }
  fs.writeFileSync(`${OUT}/report.json`, JSON.stringify(report, null, 1));
  console.log([...seen].join('\n'));
  await b.close();
})();
