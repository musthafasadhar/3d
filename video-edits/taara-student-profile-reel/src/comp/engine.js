// deterministic motion helpers — every value is a pure function of t
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)), lerp=(a,b,u)=>a+(b-a)*u;
const P=(t,a,d)=>clamp((t-a)/d);
const oc=u=>1-Math.pow(1-u,3), oq=u=>1-Math.pow(1-u,5), ox=u=>u>=1?1:1-Math.pow(2,-10*u), ic=u=>u*u*u, ioc=u=>u<.5?4*u*u*u:1-Math.pow(-2*u+2,3)/2;
const back=(u,s=1.2)=>1+(s+1)*Math.pow(u-1,3)+s*Math.pow(u-1,2);
const f2=x=>(+x).toFixed(3);
const esc=s=>s.replace(/&/g,'&amp;').replace(/</g,'&lt;');
// ---- reference caption: small white lead / huge gradient key / small white sub, tucked together
// word anim (ref-02 measured): 3 frames, opacity ramp + blur, key also 1.12->1 then slow settle
function word(w,t0,t,kind){
  const d=kind==='k'?0.16:0.13, u=oc(P(t,t0,d)); if(t<t0) return `<span class="w" style="opacity:0">${esc(w)}</span>`;
  const bl=(1-u)*(kind==='k'?14:7), sc=kind==='k'?lerp(1.14,1,u):1, y=kind==='k'?0:(1-u)*12;
  return `<span class="w" style="opacity:${f2(u)};${u<1?`filter:blur(${f2(bl)}px);`:''}transform:translateY(${f2(y)}px) scale(${f2(sc)})">${esc(w)}</span>`;
}
function caption(c,t){
  if(t<c.t0||t>=c.t1+0.1) return '';
  const out=P(t,c.t1-0.02,0.1), life=P(t,c.t0,Math.max(.8,c.t1-c.t0));
  const sc=lerp(1.035,1,oc(life))*(1+0.03*out);
  let h=`<div class="cap ${c.cls||''}" style="top:${c.y}px;left:${c.x??540}px;transform:translate(-50%,-50%) scale(${f2(sc)});opacity:${f2(1-out)};${out>0?`filter:blur(${f2(out*12)}px)`:''}">`;
  for(const L of c.lines){
    const st=`text-align:${L.a||'center'};font-size:${L.s}px;margin-top:${L.mt||0}px;padding:0 ${L.p||0}px`;
    if(L.k==='key'){ h+=`<div class="ln key ${L.g||'lime'}" style="${st}">`+L.w.map(([w,a])=>word(w,a,t,'k')).join(' ')+(L.strike?strike(L.strike,t):'')+`</div>`; }
    else h+=`<div class="ln sm" style="${st}">`+L.w.map(([w,a,g])=>g?`<span class="key ${g}">${word(w,a,t,'s')}</span>`:word(w,a,t,'s')).join(' ')+`</div>`;
  }
  return h+`</div>`;
}
function strike(t0,t){const u=ioc(P(t,t0,.28)); return u<=0?'':`<i class="strike" style="width:${f2(u*106)}%"></i>`;}
// ref-02 stripe wipe, 4.42-4.58s in the pin: thin vertical blinds flash over the cut
function stripes(t,tc){const d=t-tc; if(d<-0.1||d>=0.1) return ''; const a=1-Math.abs(d)/0.1; const w=lerp(3,9.5,a);
  return `<div class="abs" style="inset:0;opacity:${f2(Math.min(1,a*1.25))};background:repeating-linear-gradient(90deg,#f7f8ee 0 ${f2(w)}px,rgba(20,40,30,.25) ${f2(w)}px 12px)"></div>`;}
// dark glass pill with coloured glow (ref-02 "what to say?")
function pill(o,t){ if(t<o.t0||t>=o.t1+.1) return ''; const u=oq(P(t,o.t0,.36)), out=P(t,o.t1,.1);
  const chars=[...o.text]; const ty=chars.map((c,i)=>{const v=oc(P(t,o.t0+.08+i*.016,.1));return `<span style="opacity:${f2(v)}">${c===' '?'&nbsp;':esc(c)}</span>`}).join('');
  return `<div class="pill ${o.c||''}" style="left:${o.x}px;top:${o.y+(1-u)*46}px;width:${o.w}px;opacity:${f2(u*(1-out))};filter:blur(${f2((1-u)*9+out*10)}px);transform:translateX(-50%) scale(${f2(lerp(.94,1,u))})"><b class="ic">${ICON[o.i]}</b><span>${ty}</span></div>`;}
const sv=(d,w=2)=>`<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round">${d}</svg>`;
const ICON={user:sv('<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 3.6-7 8-7s8 3 8 7"/>'),users:sv('<circle cx="9" cy="8" r="4"/><path d="M2 21c0-4 3-7 7-7s7 3 7 7"/><path d="M16 4a4 4 0 0 1 0 8M18.500 14.500c2.200 1 3.500 3.300 3.500 6.500"/>'),
 cap:sv('<path d="M2 9.500 12 5l10 4.500L12 14z"/><path d="M6 11.500V16c0 1.700 2.700 3 6 3s6-1.300 6-3v-4.500M22 9.500V15"/>'),rupee:sv('<path d="M6 4h12M6 9h12M6 4h4a5 5 0 0 1 0 10H6l8 7"/>'),
 cal:sv('<rect x="3" y="5" width="18" height="16" rx="3"/><path d="M3 10h18M8 3v4M16 3v4M9 15.500l2 2 4-4"/>'),search:sv('<circle cx="11" cy="11" r="7"/><path d="m21 21-4.700-4.700"/>',2.2),check:sv('<path d="m5 12.500 4.500 4.500L19 7.500"/>',2.6),
 clock:sv('<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.500 2"/>'),file:sv('<path d="M6 2h8l5 5v15H6z"/><path d="M14 2v5h5M9 13h7M9 17h5"/>'),bus:sv('<rect x="3" y="5" width="18" height="12" rx="2.500"/><path d="M3 11h18M8 5v6M16 5v6"/><circle cx="7.500" cy="18.500" r="1.500"/><circle cx="16.500" cy="18.500" r="1.500"/>'),phone:sv('<path d="M5 3h4l2 5-2.500 1.500a11 11 0 0 0 6 6L16 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 5a2 2 0 0 1 2-2z"/>'),x:sv('<path d="M6 6l12 12M18 6 6 18"/>',2.4)};
