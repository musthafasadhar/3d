const { chromium } = require('playwright'); const OUT=process.argv[2]; const BASE='https://avni-health-erp.vercel.app';
(async()=>{ const b=await chromium.launch();
 // mobile patient app
 const m=await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:3,isMobile:true,hasTouch:true}); const p=await m.newPage();
 await p.goto(BASE+'/patient',{waitUntil:'networkidle'});
 await p.getByText('Continue as demo patient').click(); await p.waitForLoadState('networkidle'); await p.waitForTimeout(2500);
 await p.screenshot({path:OUT+'/m_home.png'});
 const links=await p.evaluate(()=>[...document.querySelectorAll('a[href],button')].map(a=>(a.innerText||'').trim()).filter(Boolean));
 console.log('patient nav:',JSON.stringify(links.slice(0,40)));
 for (const label of ['My reports','Reports','Doctors','Ask Avni','Appointments']) { try { await p.getByText(label,{exact:true}).first().click({timeout:4000}); await p.waitForTimeout(2500);
   await p.screenshot({path:OUT+'/m_'+label.replace(/\W/g,'_')+'.png'}); console.log('ok',label, p.url(), await p.evaluate(()=>document.body.innerText.slice(0,500).replace(/\n/g,' | '))); await p.goBack().catch(()=>{}); await p.waitForTimeout(1500);} catch(e){console.log('fail',label)} }
 // staff roles
 for (const role of ['Hospital admin','Management staff','Doctor','Nurse']) {
  const d=await b.newContext({viewport:{width:1440,height:900},deviceScaleFactor:2}); const q=await d.newPage();
  try { await q.goto(BASE+'/login',{waitUntil:'networkidle'}); await q.getByText(role,{exact:true}).first().click(); await q.waitForTimeout(400);
  await q.getByRole('button',{name:'Sign in securely'}).click(); await q.waitForTimeout(5000);
  const tag=role.replace(/\W/g,'_'); await q.screenshot({path:OUT+'/d_'+tag+'.png'});
  const t=await q.evaluate(()=>({url:location.href,text:document.body.innerText.slice(0,1800).replace(/\n/g,' | '),nav:[...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href')+'='+a.innerText.trim())}));
  console.log('#####',role,JSON.stringify(t));
  const navs=[...new Set(t.nav.map(x=>x.split('=')[0]).filter(l=>l&&l.startsWith('/')&&l!=='/'))].slice(0,8);
  for (const l of navs){ try{ await q.goto(BASE+l,{waitUntil:'networkidle',timeout:30000}); await q.waitForTimeout(2500); await q.screenshot({path:OUT+'/d_'+tag+l.replace(/\W+/g,'_')+'.png'});
     console.log('  page',l, await q.evaluate(()=>document.body.innerText.slice(0,600).replace(/\n/g,' | '))); }catch(e){console.log('  ERR',l)} }
  } catch(e){ console.log('role fail',role,String(e).slice(0,200)); }
  await d.close(); }
 await b.close();})();
