const { chromium } = require('playwright');
(async()=>{ const b=await chromium.launch({args:['--disable-web-security']}); const p=await b.newPage({viewport:{width:1080,height:1920}});
 p.on('console',m=>console.log('console:',m.text()));
 await p.goto('http://127.0.0.1:8765/compose.html',{waitUntil:'networkidle'}); await p.evaluate(()=>window.ready);
 await p.evaluate(t=>window.renderFrame(t),0.8);
 console.log(await p.evaluate(()=>{const f=document.getElementById('fg'); const s=getComputedStyle(f); return JSON.stringify({disp:s.display,mask:s.webkitMaskImage||s.maskImage,maskSize:s.webkitMaskSize, doc:getComputedStyle(document.getElementById('aDoctor')).display, docOp:getComputedStyle(document.getElementById('aDoctor')).opacity})}));
 await p.waitForTimeout(500); await p.screenshot({path:process.argv[2]+'/dbg_a.jpg',type:'jpeg'});
 await p.evaluate(()=>document.getElementById('fg').style.display='none'); await p.screenshot({path:process.argv[2]+'/dbg_b.jpg',type:'jpeg'});
 await b.close();})();
