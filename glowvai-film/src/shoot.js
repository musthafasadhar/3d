// node shoot.js info | still t1 t2 ... | part i n outdir
const {chromium}=require('playwright'),fs=require('fs');const FPS=30;
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files','--force-color-profile=srgb']});const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('console',m=>console.log(m.text()));p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+__dirname+'/film.html');await p.evaluate(()=>window.ready);const c=await p.context().newCDPSession(p),N=await p.evaluate(()=>INFO());
const snap=async(t,f,q=96)=>{await p.evaluate(async t=>{await render(t);await new Promise(r=>requestAnimationFrame(()=>r()))},t);const s=await c.send('Page.captureScreenshot',{format:'jpeg',quality:q,optimizeForSpeed:true});fs.writeFileSync(f,Buffer.from(s.data,'base64'))};
const[,,m,...a]=process.argv;if(m=='info'){fs.writeFileSync(__dirname+'/info.json',JSON.stringify(N));console.log(N.dur,JSON.stringify(N.marks))}else if(m=='still'){for(const t of a)await snap(+t,`${process.env.OUT||'/tmp'}/s_${t}.jpg`,90)}
else{const[i,n,d]=[+a[0],+a[1],a[2]];let k=0;for(let f=0;f<Math.round(N.dur*FPS);f++){if(Math.floor(f/8)%n!=i)continue;const t=f/FPS,o=`${d}/f${String(f).padStart(5,'0')}`;const M=Math.max(1,...N.mbw.filter(w=>t>=w[0]&&t<w[1]).map(w=>w[2]));if(M>1){if(fs.existsSync(`${o}_${M-1}.jpg`))continue;for(let s=0;s<M;s++)await snap(t+s*.6/FPS/M,`${o}_${s}.jpg`)}else if(!fs.existsSync(o+'.jpg'))await snap(t,o+'.jpg');if(++k%60==0)console.log(i,k)}}
await b.close()})()
