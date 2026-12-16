const { chromium } = require('playwright'); const fs=require('fs');
(async()=>{ const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1440,height:900},deviceScaleFactor:2});
 await p.goto('https://avni-health-erp.vercel.app/',{waitUntil:'networkidle'});
 const r=await p.evaluate(()=>{ const out={};
   const em=[...document.querySelectorAll('h2 em, h2 i, h2 span, em, i')].slice(0,6).map(e=>{const s=getComputedStyle(e);return {t:e.innerText.slice(0,40),f:s.fontFamily,st:s.fontStyle,w:s.fontWeight,c:s.color}});
   out.em=em; out.imgs=[...document.querySelectorAll('img')].map(i=>i.src).slice(0,20);
   out.svgs=[...document.querySelectorAll('header svg, nav svg, a svg')].slice(0,3).map(s=>s.outerHTML.slice(0,300));
   out.fonts=[...document.fonts].map(f=>f.family+' '+f.style+' '+f.weight+' '+f.status);
   const cols=new Set(); document.querySelectorAll('*').forEach(e=>{const s=getComputedStyle(e); cols.add(s.backgroundColor); cols.add(s.color)}); out.cols=[...cols].slice(0,40);
   return out;});
 console.log(JSON.stringify(r,null,1));
 const logo=await p.$('header a, nav a'); if(logo){ await logo.screenshot({path:process.argv[2]+'/logo_home.png'}); }
 await p.goto('https://avni-health-erp.vercel.app/login',{waitUntil:'networkidle'});
 const l2=await p.$('aside a, a[href="/"], .brand'); if(l2) await l2.screenshot({path:process.argv[2]+'/logo_login.png'});
 await b.close();})();
