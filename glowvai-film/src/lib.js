'use strict';
const A='../assets/',cam=document.getElementById('cam'),$=(id)=>document.getElementById(id);
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),P=(t,a,d)=>cl((t-a)/d),mix=(a,b,k)=>a+(b-a)*k;
const out=k=>1-(1-k)**4,io=k=>k<.5?8*k**4:1-(-2*k+2)**4/2,inn=k=>k**3,back=k=>k<=0?0:k>=1?1:1+2.9*(k-1)**3+1.9*(k-1)**2;
const spr=(t,a,f=2.4,z=5.5)=>{const x=t-a;return x<=0?0:1-Math.exp(-z*x)*Math.cos(2*Math.PI*f*x)};
const step=(t,f=12)=>Math.floor(t*f+1e-6)/f,rnd=s=>{const x=Math.sin(s*127.1+11.7)*43758.5453;return x-Math.floor(x)};
const E=(p,tag,css,cls)=>{const e=document.createElement(tag);if(cls)e.className=cls;if(css)Object.assign(e.style,css);p.appendChild(e);return e};
const I=(p,src,css,cls)=>{const e=E(p,'img',css,cls);e.src=A+src;return e};
const px=o=>{const r=('left' in o||'top' in o)?{position:'absolute'}:{};for(const k in o)r[k]=typeof o[k]=='number'&&!/opacity|zIndex|fontWeight|lineHeight/.test(k)?o[k]+'px':o[k];return r};
const U=[];const on=f=>U.push(f);            // updaters
/* ---- scenes: [in,out] visibility, each moves by itself ---- */
const scenes=[];
function scene(a,b,css){const e=E(cam,'div',css,'sc');const s={a,b,e,ups:[]};scenes.push(s);s.on=f=>s.ups.push(f);return s}
const tr=(e,x,y,s=1,r=0,extra='')=>{e.style.transform=`translate(${x.toFixed(2)}px,${y.toFixed(2)}px) rotate(${r.toFixed(3)}deg) scale(${s.toFixed(4)}) ${extra}`};
/* ---- founders ---- */
function founder(s,n,o){ // o:{x,foot,h,seed,dark}
  const m=META[n],k=o.h/m.H,w=m.W*k,root=E(s.e,'div',{},'ch');Object.assign(root.style,px({left:o.x-w/2,top:o.foot-m.foot*k,width:w,height:m.H*k}));
  const pad=160*k,sh=I(root,`cut/${n}_shadow.png`,px({left:-pad,top:-pad}));sh.style.width=(w+2*pad)+'px';sh.style.transformOrigin=`50% ${(m.foot*k+pad)}px`;sh.style.transform=o.flat?'none':`skewX(${o.skew??-52}deg) scaleY(${o.sy??.30})`;sh.style.opacity=o.so??.5;
  const con=E(root,'div',{position:'absolute',left:'8%',width:'84%',height:'70px',top:(m.foot*k-40)+'px',background:'radial-gradient(closest-side,rgba(0,0,10,.62),transparent)'});
  const b=I(root,`cut/${n}_body_s.png`),h=I(root,`cut/${n}_head_s.png`,{},'hd');h.style.width=m.hw*k+'px';h.style.left=m.hx*k+'px';h.style.top=m.hy*k+'px';h.style.setProperty('--px',m.px*k+'px');h.style.setProperty('--py',m.py*k+'px');
  if(o.z)root.style.zIndex=o.z;const sd=o.seed??n.length;
  s.on(t=>{const q=step(t,12),e=o.en??1;                         // stop-motion bobble, like a hand-animated cutout
    const r=Math.sin(q*3.3+sd*2.1)*2.4+Math.sin(q*7.1+sd)*1.1,by=Math.abs(Math.sin(q*Math.PI*2+sd))*-5;h.style.transform=`translateY(${by*.7*e}px) rotate(${r*e}deg)`;
    b.style.transform=`scaleY(${1+.004*Math.sin(q*6.28+sd)})`;b.style.transformOrigin='50% 100%'});
  return{root,b,h,sh,con,k,w,m}}
const pose=(f,x=0,y=0,s=1,r=0,op=1)=>{tr(f.root,x,y,s,r);f.root.style.opacity=op};
/* ---- type ---- */
function hero(s,txt,o){ // letters fly in with open tracking then lock tight behind the head
  const e=E(s.e,'div',px({fontSize:o.size,top:o.y,zIndex:o.z??1}),'t');e.style.fontFamily=o.font||'Pop,Tel';e.style.fontWeight=o.w??400;if(/[\u0c00-\u0c7f]/.test(txt)){e.style.letterSpacing='-.02em';e.style.fontWeight=600;o={...o,ls:o.ls||'-.02em',lh:o.lh||1.25,stag:.09}}e.style.left='0';e.style.width='1080px';e.style.textAlign=o.align||'center';if(o.ls)e.style.letterSpacing=o.ls;if(o.lh)e.style.lineHeight=o.lh;
  const TE=/[\u0c00-\u0c7f]/.test(txt);const L=(TE?txt.split(/( )/):[...txt]).map(c=>{const q=E(e,'span',{},o.g?'gt '+o.g:'');q.textContent=c==' '?'\u00a0':c;if(o.g){q.style.backgroundSize='100% 100%'}return q});const n=L.length;
  if(o.shadow!==0)e.style.filter='drop-shadow(0 10px 18px rgba(0,8,50,.35))';
  s.on(t=>{const O=o.out?1-P(t,o.out,.22):1;e.style.visibility=(t<o.at-.02||O<=0)?'hidden':'visible';if(t<o.at-.05||O<=0)return;e.style.opacity=O;
    L.forEach((q,i)=>{const d=(o.stag??.035)*(o.rnd?rnd(i+3)*n:i),k=out(P(t,o.at+d,.55)),c=i-(n-1)/2;const m=o.mode||'track';
      if(m=='track')q.style.transform=`translate(${c*(1-k)*46}px,${(1-k)*70}px) rotate(${(1-k)*c*3}deg)`;else if(m=='slam')q.style.transform=`scale(${mix(2.3,1,k)})`;else q.style.transform=`translateX(${(1-k)*420}px)`;
      q.style.opacity=cl(k*1.6);q.style.filter=k<.98?`blur(${(1-k)*9}px)`:'none'});
    const dr=1+.02*P(t,o.at,4);e.style.transform=`translate(${o.dx||0}px,${O<1?-(1-O)*26:0}px) rotate(${o.r||0}deg) scale(${dr})`});return e}
function words(s,txt,o){ // staircase word-by-word captions
  const e=E(s.e,'div',px({fontSize:o.size??62,top:o.y,left:o.x??0,width:o.wd??1080,zIndex:o.z??20}),'t');e.style.textAlign=o.align||'center';e.style.fontWeight=o.w??400;e.style.lineHeight=/[\u0c00-\u0c7f]/.test(txt)?'1.22':'1.0';if(/[\u0c00-\u0c7f]/.test(txt))e.style.letterSpacing='-.02em';if(o.c)e.style.color=o.c;e.style.textShadow=o.sh??'0 4px 22px rgba(0,8,40,.55)';
  const L=[];txt.split('\n').forEach((ln,j)=>{const d=E(e,'div');ln.split(' ').forEach(w=>{const q=E(d,'span',{marginRight:'.22em'});q.textContent=w;L.push(q)});d.lastChild.style.marginRight='0'});
  s.on(t=>{const O=o.out?1-P(t,o.out,.18):1;e.style.opacity=O;e.style.visibility=t<o.at||O<=0?'hidden':'visible';if(t<o.at||O<=0)return;L.forEach((q,i)=>{const k=out(P(t,o.at+i*(o.stag??.13),.42));q.style.opacity=cl(k*1.4);q.style.transform=`translateY(${(1-k)*54}px)`})});return e}
const pop=(e,t,a,x,y,r,o={})=>{const k=spr(t,a,o.f??1.9,o.z??6.5),O=o.out?1-P(t,o.out,.25):1;tr(e,x+(o.fx??0)*(1-k)+Math.sin(step(t)*1.7+a)*4,y+(o.fy??120)*(1-k)+Math.sin(step(t)*2.1+a*3)*5,Math.max(.001,k*(o.s??1)),r+(1-k)*(o.fr??-22)+Math.sin(step(t)*1.3+a)*1.2);e.style.opacity=t<a?0:O};
const grade=(e,css)=>e.style.filter=css;
/* ================= 1 · SKY hook ================= */
function skyset(s,gy=1430){I(s.e,'tex/sky.jpg',{},'bg');const c=[[0,640,-60,250,.9],[1,560,560,640,.7],[2,700,-330,820,.8],[0,420,760,980,.55]].map((q,i)=>{const e=I(s.e,`sets/cloud${q[0]}.png`,px({position:'absolute',left:q[2],top:q[3],width:q[1]*1.28}));e.style.filter='contrast(1.12) drop-shadow(0 16px 22px rgba(0,30,90,.28))';return{e,v:(i%2?-1:1)*(10+i*5)}});
  s.on(t=>c.forEach((q,i)=>tr(q.e,q.v*(t-s.a),Math.sin(step(t)*.9+i)*4)));const g=I(s.e,'sets/grass.png',px({position:'absolute',left:-240,top:gy-411,width:1560}));return g}
function setbg(s,f,flt){const b=I(s.e,`sets/${f}.png`,{},'bg');if(flt)b.style.filter=flt;return b}
function rings(s,y){for(let i=0;i<4;i++){const r=E(s.e,'div',px({position:'absolute',left:540-(300+i*120),top:y-(78+i*31),width:600+i*240,height:156+i*62,borderRadius:'50%',border:`${i?2:4}px solid rgba(255,255,255,${i?.32-i*.07:.85})`}));if(!i)r.style.background='rgba(0,120,220,.35)';s.on(t=>{r.style.transform=`scale(${1+.02*Math.sin(t*3-i)})`})}}
function grid(s,c1,c2,l){const w=E(s.e,'div',{position:'absolute',left:'0',top:'0',width:'1080px',height:'1290px',background:`linear-gradient(${l} 3px,transparent 3px) 0 0/72px 72px,linear-gradient(90deg,${l} 3px,transparent 3px) 0 0/72px 72px,radial-gradient(ellipse at 40% 20%,${c1},${c2})`});const f=E(s.e,'div',{position:'absolute',left:'0',top:'1290px',width:'1080px',height:'630px',background:`linear-gradient(${c2},${c1})`,overflow:'hidden'});return{w,f}}
