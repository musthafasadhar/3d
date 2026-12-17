// usage: node render.js OUTDIR start end [list:t1,t2,...] [shard k/n]
const { chromium } = require('playwright'); const fs=require('fs');
const [,,OUT,a,b,list,shard]=process.argv; fs.mkdirSync(OUT,{recursive:true});
(async()=>{ const br=await chromium.launch({args:['--disable-web-security','--font-render-hinting=none']});
  const p=await br.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
  p.on('console',m=>{ if(m.type()==='error') console.log('console:',m.text()); }); p.on('pageerror',e=>console.log('pageerror',e.message));
  await p.goto('http://127.0.0.1:8765/compose.html',{waitUntil:'networkidle'}); await p.evaluate(()=>window.ready);
  let times=[]; if(list&&list!=='-'){ times=list.split(',').map(Number);} else { for(let f=Math.round(+a*30); f<Math.round(+b*30); f++) times.push(f/30); }
  if(shard){ const [k,n]=shard.split('/').map(Number); const L=Math.ceil(times.length/n); times=times.slice(k*L,(k+1)*L); }
  const t0=Date.now();
  for(const t of times){ await p.evaluate(t=>window.renderFrame(t),t);
    const name= (list&&list!=='-')? `t_${t.toFixed(2)}.jpg` : `${String(Math.round(t*30)+1).padStart(5,'0')}.jpg`;
    await p.screenshot({path:`${OUT}/${name}`,type:'jpeg',quality:94}); }
  console.log('rendered',times.length,'in',((Date.now()-t0)/1000).toFixed(1),'s'); await br.close(); })();
