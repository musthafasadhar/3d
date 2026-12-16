const { chromium } = require('playwright'); const OUT=process.argv[2]; const BASE='https://avni-health-erp.vercel.app';
(async()=>{ const b=await chromium.launch();
 const m=await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:3,isMobile:true,hasTouch:true}); const p=await m.newPage();
 await p.goto(BASE+'/patient',{waitUntil:'networkidle'}); await p.screenshot({path:OUT+'/m_patient_login.png'});
 await p.getByText('Continue as demo patient').click(); await p.waitForLoadState('networkidle'); await p.waitForTimeout(2500);
 await p.screenshot({path:OUT+'/m_patient_home.png'}); await p.screenshot({path:OUT+'/m_patient_full.png',fullPage:true});
 for (const label of ['My reports','Ask Avni','Doctors']) { try { await p.getByText(label,{exact:true}).first().click(); await p.waitForTimeout(2500);
   await p.screenshot({path:OUT+'/m_'+label.replace(/\W/g,'_')+'.png'}); console.log('ok',label, await p.evaluate(()=>document.body.innerText.slice(0,300).replace(/\n/g,' | '))); await p.goBack().catch(()=>{}); await p.waitForTimeout(1200);} catch(e){console.log('fail',label)} }
 const d=await b.newContext({viewport:{width:1440,height:900},deviceScaleFactor:2}); const q=await d.newPage();
 await q.goto(BASE+'/login',{waitUntil:'networkidle'}); await q.getByText('Hospital admin').first().click(); await q.waitForTimeout(400);
 await q.getByRole('button',{name:'Sign in securely'}).click(); await q.waitForTimeout(5000);
 await q.screenshot({path:OUT+'/d_admin.png'}); await q.screenshot({path:OUT+'/d_admin_full.png',fullPage:true});
 await q.mouse.wheel(0,700); await q.waitForTimeout(1200); await q.screenshot({path:OUT+'/d_admin_scroll.png'});
 await b.close();})();
