// node shoot.js still t1 t2 ...   |  node shoot.js part i n outdir
const {chromium}=require('playwright'),fs=require('fs');const FPS=30,DUR=69;
// scroll / door / impact windows get 4 sub-frames for true motion blur
const MB=[[3.72,4.7],[7.72,8.7],[17.72,18.7],[30.42,31.4],[34.4,35.3],[37.1,38.0],[38.5,39.0],[47.72,48.7],[54.6,55.5],[61.72,62.7]];
// fastest part of each full-screen scroll gets 12
const FAST=[3.72,7.72,17.72,30.42,47.72,54.6,61.72].map(a=>[a+.2,a+.78]);
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files','--force-color-profile=srgb']});const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('console',m=>console.log(m.text()));p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+__dirname+'/film.html');await p.evaluate(()=>window.ready);const c=await p.context().newCDPSession(p);
const snap=async(t,f,q=96)=>{await p.evaluate(t=>{render(t);return new Promise(r=>requestAnimationFrame(()=>r()))},t);const s=await c.send('Page.captureScreenshot',{format:'jpeg',quality:q,optimizeForSpeed:true});fs.writeFileSync(f,Buffer.from(s.data,'base64'))};
const[,,m,...a]=process.argv;if(m=='still'){for(const t of a)await snap(+t,`${process.env.OUT||'/tmp'}/s_${t}.jpg`,90)}else{const[i,n,d]=[+a[0],+a[1],a[2]];const from=+(a[3]||0),to=+(a[4]||DUR*FPS);let k=0;const t0=Date.now();for(let f=from;f<to;f++){if(Math.floor(f/8)%n!=i)continue;const t=f/FPS,o=`${d}/f${String(f).padStart(5,'0')}`;if(fs.existsSync(o+'.jpg')||fs.existsSync(o+(FAST.some(w=>t>=w[0]&&t<w[1])?'_11.jpg':'_3.jpg')))continue;if(MB.some(w=>t>=w[0]&&t<w[1])){const n4=FAST.some(w=>t>=w[0]&&t<w[1])?12:4;for(let s=0;s<n4;s++)await snap(t+s*.6/FPS/n4,`${o}_${s}.jpg`)}else await snap(t,o+'.jpg');if(++k%40==0)console.log(i,k,((Date.now()-t0)/k|0)+'ms')}}
await b.close()})()
