// node render.js OUT f0 f1 step workers [preview]
const {chromium}=require('playwright'),fs=require('fs');const [O,a,b,st,wk]=process.argv.slice(2);
(async()=>{for(const l of ['front','back'])fs.mkdirSync(`${O}/${l}`,{recursive:true});
const br=await chromium.launch({args:['--allow-file-access-from-files']});const fr=[];if(a.includes(','))fr.push(...a.split(',').map(Number));else for(let f=+a;f<+b;f+=+st)fr.push(f);let i=0,err=[];
await Promise.all([...Array(+wk)].map(async()=>{const p=await br.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>err.push(e.message));await p.goto('file://'+__dirname+'/index.html');await p.waitForFunction('window.READY===1');const c=await p.context().newCDPSession(p);await c.send('Emulation.setDefaultBackgroundColorOverride',{color:{r:0,g:0,b:0,a:0}});
const shot=async(t,L,fn)=>{await p.evaluate(([t,L])=>render(t,L),[t,L]);const r=await c.send('Page.captureScreenshot',{format:'png',optimizeForSpeed:true});fs.writeFileSync(fn,Buffer.from(r.data,'base64'));};
while(i<fr.length){const f=fr[i++],t=f/30;const q=await p.evaluate(t=>({...layers(t),n:sub(t)}),t);for(const L of q.L){const n=(L==='front'&&(+st===1||process.env.MB))?q.n:1;for(let k=0;k<n;k++)await shot(t+(n>1?(k/n)*0.55/30:0),L,`${O}/${L}/${String(f).padStart(5,'0')}${n>1?'_'+k:''}.png`);}}}));
await br.close();console.log('ok',fr.length,err.slice(0,3));})();
