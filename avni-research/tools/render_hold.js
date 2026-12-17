const { chromium } = require('playwright'); const fs=require('fs');
const OUT=process.argv[2]; fs.mkdirSync(OUT,{recursive:true});
(async()=>{ const br=await chromium.launch({args:['--disable-web-security','--font-render-hinting=none']});
  const p=await br.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
  p.on('pageerror',e=>console.log('pageerror',e.message));
  await p.goto('http://127.0.0.1:8765/compose2.html',{waitUntil:'networkidle'}); await p.evaluate(()=>window.ready);
  for(let k=468;k<=514;k++){ const T=k/30; await p.evaluate(T=>window.renderFrame(window.warpT(T)),T);
    await p.screenshot({path:`${OUT}/${String(k+1).padStart(5,'0')}.jpg`,type:'jpeg',quality:93}); }
  console.log('done'); await br.close(); })();
