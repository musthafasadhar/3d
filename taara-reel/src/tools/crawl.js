const { chromium } = require('playwright');
const fs = require('fs');
const out = process.argv[2];
(async () => {
  const b = await chromium.launch();
  const pages = ['/', '/pricing', '/contact', '/login', '/app', '/app/fees', '/app/attendance', '/app/students', '/app/desk', '/app/exams-grades','/app/timetable','/app/reports'];
  for (const vp of [{n:'desk',w:1440,h:900},{n:'mob',w:390,h:844}]) {
    const ctx = await b.newContext({viewport:{width:vp.w,height:vp.h}, deviceScaleFactor:1});
    const p = await ctx.newPage();
    for (const path of pages) {
      if (vp.n==='mob' && path.startsWith('/app')) continue;
      try {
        await p.goto('https://www.taaraerp.com'+path, {waitUntil:'networkidle', timeout:45000});
        await p.waitForTimeout(2500);
        // scroll to trigger reveals
        const H = await p.evaluate(()=>document.body.scrollHeight);
        for (let y=0;y<H;y+=600){ await p.evaluate(y=>window.scrollTo(0,y),y); await p.waitForTimeout(150);} 
        await p.evaluate(()=>window.scrollTo(0,0)); await p.waitForTimeout(800);
        const name = (path==='/'?'home':path.replace(/\//g,'_').slice(1));
        await p.screenshot({path:`${out}/shots/${vp.n}_${name}.png`, fullPage:true});
        if (vp.n==='desk') { const t = await p.evaluate(()=>document.body.innerText); fs.writeFileSync(`${out}/text_${name}.txt`, p.url()+'\n'+t); }
        console.log(vp.n, path, '->', p.url());
      } catch(e) { console.log('ERR', path, e.message.slice(0,100)); }
    }
    await ctx.close();
  }
  await b.close();
})();
