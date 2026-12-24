// node render.js out.mp4 | node render.js stills DIR t1 t2 ...
const {chromium}=require('playwright'),{spawn}=require('child_process'),fs=require('fs'),path=require('path');
(async()=>{const b=await chromium.launch(),p=await b.newPage();p.on('pageerror',e=>{console.error(e);process.exit(1)});
await p.goto('file://'+path.join(__dirname,'scene.html'));await p.evaluate(()=>ready.then(()=>0));
const fr=async t=>Buffer.from((await p.evaluate(t=>{draw(t);return document.getElementById('c').toDataURL('image/jpeg',.96)},t)).split(',')[1],'base64');
const a=process.argv.slice(2);
if(a[0]=='stills'){for(const t of a.slice(2))fs.writeFileSync(`${a[1]}/${(+t).toFixed(2).padStart(5,'0')}.jpg`,await fr(+t))}
else{const f=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate','24','-c:v','mjpeg','-i','-','-i',path.join(__dirname,'music.wav'),'-vf','scale=in_range=pc:out_range=tv,format=yuv420p','-c:v','libx264','-crf','16','-preset','slow','-color_range','tv','-c:a','aac','-b:a','192k','-t','10','-movflags','+faststart',a[0]],{stdio:['pipe','inherit','inherit']});
for(let i=0;i<240;i++)if(!f.stdin.write(await fr(i/24)))await new Promise(r=>f.stdin.once('drain',r));f.stdin.end();await new Promise(r=>f.on('close',r))}
await b.close()})()
