const { chromium } = require('playwright');
const out=process.argv[2];
(async () => {
  const b = await chromium.launch();
  for (const vp of [{n:'d',w:1440,h:900,s:2},{n:'m',w:400,h:860,s:3}]) {
  const ctx = await b.newContext({viewport:{width:vp.w,height:vp.h}, deviceScaleFactor:vp.s});
  const p = await ctx.newPage();
  await p.goto('https://www.taaraerp.com/login',{waitUntil:'networkidle'});
  await p.waitForTimeout(1200);
  await p.getByText('Explore a demo campus').click(); await p.waitForTimeout(800);
  await p.getByRole('button',{name:/Principal/}).first().click();
  await p.waitForTimeout(4000);
  for (const r of ['/app/desk','/app/attendance','/app/reports','/app/students']){
    await p.evaluate(r=>{window.history.pushState({},'',r); window.dispatchEvent(new PopStateEvent('popstate'));}, r);
    await p.waitForTimeout(2500);
    await p.addStyleTag({content:'.fixed{display:none !important}'});
    await p.evaluate(()=>window.scrollTo(0,0)); await p.waitForTimeout(300);
    await p.screenshot({path:`${out}/ui/${vp.n}${r.replace(/\//g,'_')}_full.png`, fullPage:true});
    console.log(vp.n,r);
  }
  await ctx.close();}
  await b.close();
})();
