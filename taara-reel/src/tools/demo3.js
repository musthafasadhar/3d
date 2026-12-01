const { chromium } = require('playwright');
const fs=require('fs');
const out=process.argv[2];
(async () => {
  const b = await chromium.launch();
  for (const vp of [{n:'d',w:1440,h:900,s:2},{n:'m',w:430,h:932,s:2.5}]) {
  const ctx = await b.newContext({viewport:{width:vp.w,height:vp.h}, deviceScaleFactor:vp.s});
  const p = await ctx.newPage();
  await p.goto('https://www.taaraerp.com/login',{waitUntil:'networkidle'});
  await p.waitForTimeout(1200);
  await p.getByText('Explore a demo campus').click(); await p.waitForTimeout(800);
  await p.getByRole('button',{name:/Principal/}).first().click();
  await p.waitForTimeout(4000);
  const hrefs = await p.$$eval('a[href^="/app"]', els=>[...new Set(els.map(e=>e.getAttribute('href')))]);
  console.log(vp.n,'links',hrefs.join(' '));
  await p.screenshot({path:`${out}/site/app/${vp.n}_desk.png`});
  if(vp.n==='d') fs.writeFileSync(`${out}/site/app/txt_desk.txt`, await p.evaluate(()=>document.body.innerText));
  for (const r of hrefs){
    try{
      await p.evaluate(r=>{window.history.pushState({},'',r); window.dispatchEvent(new PopStateEvent('popstate'));}, r);
      await p.waitForTimeout(2500);
      const nm=r.replace(/\//g,'_');
      await p.screenshot({path:`${out}/site/app/${vp.n}${nm}.png`});
      if(vp.n==='d') fs.writeFileSync(`${out}/site/app/txt${nm}.txt`, (await p.evaluate(()=>document.body.innerText)).slice(0,2500));
      console.log(vp.n, r, p.url());
    }catch(e){console.log('ERR',r,e.message.slice(0,80));}
  }
  await ctx.close();}
  await b.close();
})();
