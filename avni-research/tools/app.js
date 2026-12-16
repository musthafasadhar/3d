const { chromium } = require('playwright');
const OUT = process.argv[2], BASE='https://avni-health-erp.vercel.app';
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport:{width:1440,height:900}, deviceScaleFactor:1 });
  const p = await ctx.newPage();
  const dump = async (tag) => { await p.waitForTimeout(2000);
    const t = await p.evaluate(()=>({url:location.href,title:document.title,text:document.body.innerText.slice(0,2500),links:[...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href')),btns:[...document.querySelectorAll('button')].map(x=>x.innerText.trim()).filter(Boolean).slice(0,40)}));
    console.log('#####',tag,JSON.stringify(t)); await p.screenshot({path:`${OUT}/${tag}.png`}); return t; };
  // patient demo
  await p.goto(BASE+'/patient',{waitUntil:'networkidle'});
  await p.getByText('Continue as demo patient').click(); await p.waitForLoadState('networkidle');
  const t1 = await dump('patient_home');
  const plinks=[...new Set(t1.links.filter(l=>l&&l.startsWith('/')))];
  for (const l of []) { try { await p.goto(BASE+l,{waitUntil:'networkidle',timeout:30000}); await dump('p'+l.replace(/\W+/g,'_')); } catch(e){console.log('ERR',l)} }
  // admin
  const p2 = await ctx.newPage(); 
  await p2.goto(BASE+'/login',{waitUntil:'networkidle'});
  await p2.getByText('Hospital admin',{exact:false}).first().click(); await p2.waitForTimeout(500);
  await p2.getByRole('button',{name:'Sign in securely'}).click(); await p2.waitForTimeout(4000);
  const pp=p; 
  const t2 = await p2.evaluate(()=>({url:location.href,text:document.body.innerText.slice(0,2500),links:[...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href'))}));
  console.log('##### admin_home', JSON.stringify(t2)); await p2.screenshot({path:`${OUT}/admin_home.png`});
  const alinks=[...new Set(t2.links.filter(l=>l&&l.startsWith('/')))];
  for (const l of alinks.slice(0,14)) { try { await p2.goto(BASE+l,{waitUntil:'networkidle',timeout:30000}); await p2.waitForTimeout(2000);
     const t=await p2.evaluate(()=>({url:location.href,text:document.body.innerText.slice(0,1500)})); console.log('##### a'+l, JSON.stringify(t)); await p2.screenshot({path:`${OUT}/a${l.replace(/\W+/g,'_')}.png`}); } catch(e){console.log('ERR',l)} }
  await b.close();
})();
