const S1=t=>t; const LEN=TOTALF/FPS;
// ---------- captions (times = seconds in the raw clip, converted with T) ----------
const CAPS=[], w=(s)=>s.map(([x,a,g])=>[x,T(a),g]);
const cap=(L,a,b,y,lines,o={})=>CAPS.push({L,t0:T(a),t1:T(b),y,lines:lines.map(l=>({...l,w:w(l.w),strike:l.strike?T(l.strike):0})),...o});
cap('front',0.36,2.76,1330,[{s:70,a:'left',p:26,w:[['Imagine',.37],['the',.6]]},{k:'key',s:206,mt:-12,w:[['Principal',.79]]},{s:66,a:'right',p:14,mt:-6,w:[['names',1.31],['one',1.55],['student',1.66]]}]);
cap('back',3.02,5.40,535,[{s:74,a:'left',p:10,w:[['about',3.02],['that',3.1],['student,',3.25],['I',3.74],['want',3.85]]},{k:'key',s:208,mt:-10,w:[['Everything',4.2]]}]);
cap('front',5.40,6.90,1330,[{s:70,a:'left',p:20,w:[['and',5.42],['I',5.5],['need',5.56],['it',5.62]]},{k:'key',s:206,mt:-12,w:[['Right',5.66],['now',5.80]]}]);
cap('front',7.14,8.27,1300,[{k:'key',s:214,w:[['How',7.16],['long',7.35]]},{s:70,a:'right',p:14,mt:-10,w:[['will',7.6],['it',7.68],['take?',7.75]]}]);
cap('back',8.59,11.02,530,[{s:78,a:'left',p:10,w:[['In',8.6],['Taara,',8.68,'lime'],['it',9.1],['takes',9.2]]},{k:'key',s:262,mt:-14,w:[['Seconds',9.60]]}]);
cap('front',17.88,18.82,1330,[{s:70,a:'left',p:20,w:[['inside',17.89],['that',18.0]]},{k:'key',s:226,mt:-12,w:[['Profile',18.12]]}]);
cap('front',30.65,32.56,1330,[{s:70,a:'left',p:16,w:[['for',30.66],['one',30.76],["student's",30.88]]},{k:'key',s:186,mt:-10,w:[['Information',31.40]]}]);
cap('front',35.04,35.79,1330,[{k:'key',s:226,w:[['No',35.05],['need',35.2]]}]);
cap('back',36.06,38.39,520,[{s:78,a:'left',p:10,w:[['Just',36.10],['one',36.71],['simple',36.93]]},{k:'key',s:300,mt:-18,w:[['Search',37.50]]}]);
cap('front',38.70,41.30,1330,[{s:70,a:'left',p:16,w:[["the",38.72],["student's",38.8]]},{k:'key',s:200,mt:-10,w:[['Full',39.0],['record',39.3]]},{s:66,a:'right',p:14,mt:-6,w:[['in',39.72],['one',39.85],['go',40.0]]}]);
cap('front',41.38,43.05,1300,[{s:70,a:'left',p:20,w:[['so,',41.4],['how',41.74],['does',41.95],['it',42.1]]},{k:'key',s:240,mt:-14,w:[['Work?',42.40]]}]);
cap('front',43.12,45.64,1330,[{s:70,a:'left',p:16,w:[['want',43.18],['to',43.35],['know?',43.5]]},{k:'key',s:222,mt:-12,w:[['Curious?',44.24]]}]);
// ---------- pills ----------
const PILLS=[]; const pl=(a,b,i,text,x,y,wd,o={})=>PILLS.push({t0:T(a),t1:T(b),i,text,x,y,w:wd,...o});
[[19.12,'user','Basic details'],[20.02,'phone','Parents’ info'],[21.10,'file','Academics'],[22.08,'rupee','Fee structure'],[23.10,'bus','Transport'],[24.12,'cal','Attendance']].forEach(([a,i,x],k)=>pl(a,24.85,i,x,290+(k%2)*468,1230+(k>>1)*128,446));
[[32.60,'Ask the office'],[33.08,'Check with accounts'],[33.55,'Call the exam cell']].forEach(([a,x],k)=>pl(a,35.02,'x',x,540,1220+k*134,760,{c:'redp',st:T(34.62)+k*.06}));
// ---------- B-roll 1 : search -> full profile ----------
const B1=[T(11.37),T(17.60)];
function broll1(t){
  const a=B1[0], ty0=T(12.05), ty1=T(12.80), name='Rahul Sharma', n=Math.floor(P(t,ty0,ty1-ty0)*name.length+1e-6);
  const click=T(13.55), go=T(14.18);
  const inU=oq(P(t,a,.5)), lift=ioc(P(t,go-.05,.5)), press=Math.sin(Math.PI*P(t,click,.22));
  let h=`<div class="paper"><div class="grid" style="transform:translateY(${f2(-(t-a)*14)}px)"></div>`;
  if(lift<1){
    h+=`<div class="abs" style="inset:0;opacity:${f2(1-lift)};transform:translateY(${f2(-lift*420)}px) scale(${f2(lerp(1.0,1.05,P(t,a,3))-lift*.12)});filter:blur(${f2(lift*14)}px)">`;
    h+=caption({t0:a+.02,t1:99,y:560,cls:'ink',lines:[{s:78,a:'left',p:10,w:[['Just',T(11.38)],['type',T(11.5)],['the',T(11.65)]]},{k:'key',g:'green',s:142,mt:-12,w:[['Student',T(11.97)],['name',T(12.2)]]}]},t);
    const caret=(t<ty1||Math.floor(t*2.4)%2===0)?'<i class="caret"></i>':'';
    h+=`<div class="search" style="top:${f2(800+(1-inU)*160)}px;opacity:${f2(inU)};filter:blur(${f2((1-inU)*12)}px)"><i class="mg">${ICON.search}</i><span>${n?esc(name.slice(0,n)):`<span style="color:#9fb0a8">Search student</span>`}${n?caret:''}</span><i class="go" style="transform:scale(${f2(1-press*.12)})">${ICON.search}</i></div>`;
    const r=oq(P(t,ty0+.3,.4)); if(r>0){ h+=`<div class="res" style="top:${f2(976-(1-r)*40)}px;opacity:${f2(r)};filter:blur(${f2((1-r)*8)}px)">`+
      [['RS','Rahul Sharma','Class 8-A  ·  SCH-8A-01','#d5f5e0']].map(([i,nm,s,c])=>`<div class="row" style="background:${`rgba(226,240,226,${f2(P(t,ty1,.15))})`};transform:scale(${f2(1-press*.025)})"><div class="av" style="background:${c}">${i}</div><div><b>${nm}</b><small>${s}</small></div><i class="ics" style="width:44px;margin-left:auto;color:#1c8a5e;opacity:${f2(P(t,click,.1))}">${ICON.check}</i></div>`).join('')+`</div>`; }
    h+='</div>';
  }
  const u=P(t,go,.95); if(u>0){
    const e=oq(u), sc=ioc(P(t,T(15.75),T(17.0)-T(15.75)));
    const cnt=(v,d,t0)=>(v*oc(P(t,t0,.6))).toFixed(d), c0=go+.30;
    const tile=(k,l,v,s,ic,am)=>{const q=back(P(t,c0+k*.075,.42),1.1);return `<div class="tile" style="opacity:${f2(P(t,c0+k*.075,.14))};transform:translateY(${f2((1-q)*70)}px) scale(${f2(lerp(.9,1,q))})"><em>${l}</em><h2>${v}</h2><small>${s}</small><i class="ics ${am?'am':''}">${ICON[ic]}</i></div>`};
    h+=`<div class="persp" style="-webkit-mask-image:linear-gradient(180deg,transparent 470px,#000 580px)"><div class="page" style="top:${f2(590)}px;transform:translateY(${f2((1-e)*1250-sc*840)}px) rotateX(${f2(lerp(62,0,oc(u)))}deg) scale(${f2(lerp(.86,1,e))})">
      <div class="hd"><div class="av">RS</div><div><h1>Rahul Sharma</h1><p><b>Class 8-A</b> · Roll No <b>SCH-8A-01</b><br>Class Teacher: <b>Prof. Vikram Singh</b></p></div></div>
      <div class="tiles">${tile(0,'Attendance',cnt(70.1,1,c0)+'%','47 of 67 periods','cal',1)}${tile(1,'Term 1',cnt(84.5,1,c0+.07)+'%','Grade A2 (Distinction)','cap')}${tile(2,'Fee dues','₹0','All fees settled','rupee')}${tile(3,'Transport','Route 04','Bus · North City','bus')}</div>
      <div class="charts"><img src="assets/traj.png"><img src="assets/radar.png"></div></div></div>`;
    h+=caption({t0:go+.12,t1:99,y:330,cls:'ink',lines:[{s:78,a:'left',p:10,w:[['the',T(14.74)],['complete',T(14.82)]]},{k:'key',g:'green',s:216,mt:-14,w:[['Profile',T(15.05)]]}]},t);
  }
  return h+'</div>';
}
// ---------- B-roll 2 : pin-1 style 3D website flythrough -> framed card ----------
const B2=[T(25.13),T(30.32)];
const CH=[['Admissions','user','#1c6a4e','#f1ffd0',-8,-40,.0],['Attendance','cal','#f2c14a','#2b2407',640,130,.10],['Fees','rupee','#d9714f','#fff4ee',30,1010,.16],['Exams','cap','#7d74c4','#f6f4ff',730,930,.22],['Transport','bus','#2f8f63','#efffe0',-20,520,.28],['Parents','users','#e9e2b0','#2b3a20',770,560,.34]];
function broll2(t){
  const x=t-B2[0], IH=1080*8552/2880;
  const s1=ioc(P(x,.05,1.95)), flat=ioc(P(x,1.75,.95)), rew=ioc(P(x,2.15,1.15)), set=oc(P(x,3.0,.6));
  const rx=lerp(54,0,flat), scroll=lerp(lerp(-120,2150,s1),0,rew);
  const sc=lerp(lerp(1.12,.60,ioc(P(x,1.6,.8))),.875,ioc(P(x,2.45,.9)));
  const dy=lerp(620,760,ioc(P(x,2.2,1.1))), clipB=lerp(0,IH-1130,ioc(P(x,2.55,.8)));
  let h=`<div class="paper"><div class="grid"></div><div class="persp"><div class="abs" style="left:0;top:0;width:1080px;height:${IH}px;transform-origin:50% 0;transform:translateY(${f2(dy)}px) rotateX(${f2(rx)}deg) scale(${f2(sc)}) translateY(${f2(-scroll)}px)"><div style="width:1080px;height:${IH}px;clip-path:inset(0 0 ${f2(clipB)}px 0 round 46px)"><img src="assets/home.jpg" style="width:1080px;height:${IH}px;display:block"></div></div></div>`;
  // title
  h=h+`<div class="tag" style="top:${f2(168+(1-set)*40)}px;opacity:${f2(set)};transform:translateX(-50%) scale(${f2(lerp(.9,1,set))})"><img src="assets/logo_full.png" style="height:50px"></div>`;
  h+=caption({t0:T(28.10),t1:99,y:488,cls:'ink',lines:[{s:92,a:'left',p:10,w:[['everything',T(28.12)],['in',T(28.22)],['one',T(28.30)]]},{k:'key',g:'green',s:192,mt:-16,w:[['Connected',T(28.42)]]},{s:92,a:'right',p:10,mt:-14,w:[['system',T(29.04)]]}]},t);
  // floating module chips = the reference's 3D props
  CH.forEach(([n,ic,bg,fg,cx,cy,d],i)=>{const q=P(x,2.55+d,.75); if(q<=0)return; const e=oq(q), near=i%3===0, fl=Math.sin(x*1.5+i*1.9)*9;
    h+=`<div class="chip" style="left:${cx+30}px;top:${f2(760+cy+fl+(1-e)*(i%2?700:-500))}px;background:linear-gradient(165deg,color-mix(in srgb,${bg} 78%,#fff),${bg} 60%);color:${fg};transform:rotate(${f2((i%2?6:-7)+(1-e)*40)}deg) scale(${f2(lerp(1.7,near?1.06:.94,e))});opacity:${f2(P(q,0,.25))};filter:blur(${f2((1-e)*16)}px)"><i class="ics">${ICON[ic]}</i>${n}</div>`;});
  return h+'</div>';
}
// ---------- CTA ----------
cap('front',45.89,49.10,1210,[{s:70,a:'left',p:16,w:[['just',45.92],['drop',46.05],['a',46.2]]},{k:'key',s:212,mt:-12,w:[['Comment',46.60]]}]);
cap('front',49.14,50.25,1330,[{s:70,a:'left',p:16,w:[['thanks',49.18],['for',49.4]]},{k:'key',s:200,mt:-12,w:[['Watching',49.5]]}]);
function commentBox(t){const a=T(46.95),b=T(49.10); if(t<a||t>=b+.1)return ''; const u=oq(P(t,a,.4)),o=P(t,b,.1); const s='I want a demo', n=Math.floor(P(t,a+.2,.7)*s.length+1e-6), r=oq(P(t,T(48.0),.4));
 return `<div class="abs" style="left:110px;top:${f2(1392+(1-u)*60)}px;width:820px;opacity:${f2(u*(1-o))};filter:blur(${f2((1-u)*10+o*10)}px)">
 <div class="cm"><div class="av">You</div><span>${esc(s.slice(0,n))}${n<s.length?'<i class="caret" style="height:44px;vertical-align:-8px;background:#d9ff55"></i>':''}</span></div>
 <div class="cm rp" style="opacity:${f2(r)};transform:translateY(${f2((1-r)*40)}px)"><div class="av" style="background:#fff"><img src="assets/logo_star.png" style="width:60px"></div><span>We’ll contact you</span><i class="ics" style="width:46px;color:#d9ff55;margin-left:auto">${ICON.check}</i></div></div>`;}
function redPills(t){return PILLS.map(o=>{let h=pill(o,t); if(h&&o.st){const s=ioc(P(t,o.st,.22)); if(s>0)h+=`<i class="abs" style="left:${540-330}px;top:${o.y+50}px;width:${f2(660*s)}px;height:11px;border-radius:9px;background:#fff;box-shadow:0 3px 12px rgba(40,0,0,.5)"></i>`; } return h;}).join('');}
function endcard(t){const a=VOICE_END/FPS, u=oq(P(t,a,.7)), v=oq(P(t,a+.18,.6)), z=oq(P(t,a+.42,.6)), g=1+0.03*P(t,a,2);
 return `<div class="paper"><div class="grid"></div><div class="abs" style="inset:0;transform:scale(${f2(g)})">
 <img class="abs" src="assets/logo_full.png" style="left:190px;top:${f2(640+(1-u)*70)}px;width:700px;opacity:${f2(u)};filter:blur(${f2((1-u)*12)}px)">
 <div class="abs ink" style="left:0;width:1080px;top:${f2(880+(1-v)*50)}px;opacity:${f2(v)};filter:blur(${f2((1-v)*10)}px);text-align:center;font:800 104px/1.02 IT;letter-spacing:-.045em;color:#1b3a2d">Your school.<br><span class="key green" style="display:inline-block"><span class="w">One connected ERP.</span></span></div>
 <div class="abs" style="left:50%;top:${f2(1175+(1-z)*40)}px;transform:translateX(-50%);opacity:${f2(z)};background:linear-gradient(165deg,#1f7552,#0b3f2e);color:#efffc4;font:700 54px/1 IT;letter-spacing:-.02em;padding:34px 60px;border-radius:60px;box-shadow:0 26px 60px rgba(14,75,56,.3)">taaraerp.com</div></div></div>`;}
// stripe wipe only on the big scene changes
const WIPES=[B1[0],B2[0],VOICE_END/FPS];
const QUICK=[B1[1],B2[1]];
function layers(t){const L=[]; const full=(t>=B1[0]&&t<B1[1])||(t>=B2[0]&&t<B2[1])||t>=VOICE_END/FPS; if(CAPS.some(c=>c.L==='back'&&t>=c.t0&&t<c.t1+.1)&&!full)L.push('back');
 if(full||CAPS.some(c=>c.L==='front'&&t>=c.t0&&t<c.t1+.1)||PILLS.some(o=>t>=o.t0&&t<o.t1+.1)||[...WIPES,...QUICK].some(x=>Math.abs(t-x)<.1))L.push('front'); return {L,full};}
function render(t,L){const {full}=layers(t); let h='';
 if(L==='back')h=CAPS.filter(c=>c.L==='back').map(c=>caption(c,t)).join('');
 else{ if(t>=B1[0]&&t<B1[1])h=broll1(t); else if(t>=B2[0]&&t<B2[1])h=broll2(t); else if(t>=VOICE_END/FPS)h=endcard(t);
  else h=CAPS.filter(c=>c.L==='front').map(c=>caption(c,t)).join('')+redPills(t)+commentBox(t);
  h+=[...WIPES,...QUICK].map(x=>stripes(t,x)).join(''); }
 document.getElementById('s').innerHTML=h;}
// motion-blur sub-frames where the camera really moves
function sub(t){const a=t-B1[0],g=T(14.18); if(t>=g&&t<g+.55)return 12; if(t>=B2[0]&&t<B2[0]+3.35)return 12; return 1;}
