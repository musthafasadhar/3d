// node render.js OUTDIR f0 f1 [step]   renders overlay layers for output frames [f0,f1)
const {chromium}=require('playwright');const fs=require('fs');const [,,D,A,B,ST]=process.argv;
const tl=JSON.parse(fs.readFileSync(__dirname+'/timeline.json'));fs.mkdirSync(D,{recursive:true});
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files','--force-color-profile=srgb']});const p=await b.newPage({viewport:{width:1080,height:1920}});
p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file://'+__dirname+'/gfx.html');await p.evaluate(k=>init(k),tl.keep);
const z=n=>String(n).padStart(5,'0'),N=Math.round(tl.dur*30);
for(let f=+A;f<Math.min(+B,N);f+=+(ST||1)){const t=f/30+1e-4,full=tl.full.some(([a,b])=>t>=a-1e-3&&t<b-1e-3);
 if(full){const[,mb]=await p.evaluate(([t])=>seek(t,'full'),[t]);
  if(mb){for(let s=0;s<12;s++){await p.evaluate(([t])=>seek(t,'full'),[t+(s-5.5)/12*.012]);await p.screenshot({path:`${D}/m${s}_${z(f)}.jpg`,type:'jpeg',quality:92})}}
  else await p.screenshot({path:`${D}/f_${z(f)}.jpg`,type:'jpeg',quality:97})}
 else for(const l of['back','front']){const[n]=await p.evaluate(([t,l])=>seek(t,l),[t,l]);if(n)await p.screenshot({path:`${D}/${l[0]}_${z(f)}.png`,omitBackground:true})}
}await b.close();console.log('ok',A,B)})()
