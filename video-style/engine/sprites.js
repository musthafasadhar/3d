const {chromium}=require('playwright');const fs=require('fs');const G=JSON.parse(fs.readFileSync('edit/groups.json'));
const css=`@font-face{font-family:ID;src:local("Inter Display Bold"),local("InterDisplay-Bold")}
*{margin:0}body{background:transparent;width:1240px;height:1920px;position:relative;font-family:"Inter Display",Inter;font-weight:800;letter-spacing:-.052em}
.l{position:absolute;white-space:nowrap;left:620px;transform:translateX(-50%);line-height:1}
.w{display:inline-block;padding:.12em .06em .24em;margin:-.12em -.06em -.24em}
.s .w{color:#fff;filter:drop-shadow(0 3px 14px rgba(0,0,0,.45)) drop-shadow(0 0 12px rgba(255,255,255,.18))}
.d .w{color:#14352a}
.b .w,.w.h{color:transparent;background:linear-gradient(180deg,#F7FF9C 8%,#DBFF45 42%,#A6EE1C 88%);-webkit-background-clip:text;background-clip:text;filter:drop-shadow(0 4px 16px rgba(0,0,0,.35)) drop-shadow(0 0 26px rgba(196,255,60,.42))}
.g .w{color:transparent;background:linear-gradient(180deg,#2FBF71 5%,#138a4e 45%,#0b4a35 92%);-webkit-background-clip:text;background-clip:text;filter:drop-shadow(0 8px 22px rgba(20,120,70,.22))}
.ui{position:absolute;left:80px;top:80px;font-weight:600;letter-spacing:-.02em;display:flex;align-items:center;box-sizing:border-box}`;
(async()=>{const b=await chromium.launch();const meta=[];
const work=async gs=>{const p=await b.newPage({viewport:{width:1240,height:1920}});for(const g of gs){let y=g.y,h='';
for(const [sz,c,dx,ws,gap] of g.lines){h+=`<div class="l ${c}" style="top:${y}px;font-size:${sz}px;margin-left:${dx}px">`+ws.map(([t],i)=>`<span class="w ${t[0]=='#'?'h':''}">${t.replace('#','')}</span>`).join(gap?`<span style="display:inline-block;width:${gap}px"></span>`:' ')+'</div>';y+=sz*(c=='s'||c=='d'?0.84:0.93)}
await p.setContent(`<style>${css}</style>${h}`);await p.evaluate(()=>document.fonts.ready);
await p.evaluate(()=>{for(const l of document.querySelectorAll('.l')){const ws=[...l.querySelectorAll('.w')];const ext=()=>{const a=ws[0].getBoundingClientRect(),b=ws.at(-1).getBoundingClientRect(),f=parseFloat(getComputedStyle(l).fontSize);return[a.x+.06*f-80,b.right-.06*f-80]};
let [a,b]=ext();if(b-a>950){const f=parseFloat(l.style.fontSize),k=950/(b-a);l.style.fontSize=f*k+'px';l.style.top=parseFloat(l.style.top)+f*(1-k)*.6+'px';[a,b]=ext()}
let d=0;if(a<62)d=62-a;if(b>1018)d=1018-b;l.style.marginLeft=parseFloat(l.style.marginLeft)+d+'px'}});
const ts=g.lines.flatMap(l=>l[3].map(w=>[w[1],l[0],l[1]]));
const bb=await p.evaluate(()=>[...document.querySelectorAll('.w')].map(e=>{const r=e.getBoundingClientRect();return[r.x,r.y,r.width,r.height]}));
for(let i=0;i<bb.length;i++){await p.evaluate(i=>document.querySelectorAll('.w').forEach((e,k)=>e.style.visibility=k==i?'visible':'hidden'),i);
const pad=70,[x,Y,w,hh]=bb[i];const x0=Math.max(0,Math.floor(x-pad)),y0=Math.max(0,Math.floor(Y-pad));const clip={x:x0,y:y0,width:Math.min(1240-x0,Math.ceil(w+2*pad)),height:Math.ceil(hh+2*pad)};
const f=`edit/sp/${g.id}_${i}.png`;await p.screenshot({path:f,clip,omitBackground:true});meta.push({g:g.id,z:g.z,f,x:x0-80,y:y0,w:clip.width,h:clip.height,t:ts[i][0],size:ts[i][1],c:ts[i][2],t1:g.t1,bb:[x-80,Y,w,hh]})}}};
const n=4;await Promise.all([...Array(n)].map((_,k)=>work(G.filter((_,i)=>i%n==k))));
// UI sprites
const p=await b.newPage({viewport:{width:1240,height:700},deviceScaleFactor:1.5});
const ui={pillbad:`<div class=ui style="width:760px;height:112px;border-radius:30px;justify-content:center;padding:0 40px;gap:28px;color:#fff;font-size:46px;background:radial-gradient(120% 160% at 55% 100%,rgba(190,14,34,.92),rgba(60,6,14,.9) 55%,rgba(18,8,12,.92));box-shadow:0 18px 50px rgba(120,0,20,.45),inset 0 1px 0 rgba(255,255,255,.16)"><svg width=48 height=48 viewBox="0 0 48 48"><circle cx=24 cy=24 r=24 fill="#ff3b4e"/><path d="M15 15L33 33M33 15L15 33" stroke="#fff" stroke-width=5 stroke-linecap=round /></svg>ekkuva options undadam</div>`,
comment:`<div class=ui style="width:820px;height:124px;border-radius:62px;padding:0 20px 0 22px;gap:24px;color:#14352a;font-size:44px;background:#fff;box-shadow:0 24px 60px rgba(0,0,0,.35)"><div style="width:84px;height:84px;border-radius:50%;background:linear-gradient(160deg,#2FBF71,#0b4a35);flex:none"></div><span style="flex:1;color:#8b9a93">Add a comment…</span><div style="width:84px;height:84px;border-radius:50%;background:linear-gradient(180deg,#DBFF45,#A6EE1C);display:flex;align-items:center;justify-content:center"><svg width=40 height=40 viewBox="0 0 24 24" fill=none stroke="#14352a" stroke-width=2.8 stroke-linecap=round stroke-linejoin=round><path d="M12 19V5M5 12l7-7 7 7"/></svg></div></div>`,
site:`<div class=ui style="width:620px;height:124px;border-radius:62px;justify-content:center;gap:20px;color:#14352a;font-size:54px;font-weight:700;letter-spacing:-.035em;background:#fff;box-shadow:0 24px 60px rgba(0,0,0,.35)"><svg width=46 height=46 viewBox="0 0 24 24" fill=none stroke="#138a4e" stroke-width=2.2><circle cx=12 cy=12 r=9.5 /><path d="M2.5 12h19M12 2.5c3.4 3 3.4 16 0 19M12 2.5c-3.4 3-3.4 16 0 19"/></svg>taaraerp.com</div>`,
cursor:`<svg class=ui width=110 height=110 viewBox="0 0 24 24" style="filter:drop-shadow(0 8px 14px rgba(0,0,0,.35))"><path d="M5 3l14 8.2-6.3 1.5L9.4 19z" fill="#14241e" stroke="#fff" stroke-width=1.3 stroke-linejoin=round /></svg>`};
const um={};for(const k in ui){await p.setContent(`<style>${css}</style>${ui[k]}`);const r=await p.evaluate(()=>{const r=document.querySelector('.ui').getBoundingClientRect();return[r.width,r.height]});await p.screenshot({path:`edit/sp/ui_${k}.png`,clip:{x:0,y:0,width:r[0]+160,height:r[1]+160},omitBackground:true});um[k]=r}
fs.writeFileSync('edit/sprites.json',JSON.stringify({words:meta,ui:um}));for(const m of meta)if(m.bb[0]<30||m.bb[0]+m.bb[2]>1050)console.log('WIDE',m.f,m.bb.map(Math.round));console.log(meta.length);await b.close()})()
