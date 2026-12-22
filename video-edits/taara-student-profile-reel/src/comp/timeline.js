const S1=t=>t; const LEN=TOTALF/FPS;
// ---------- captions (times = seconds in the raw clip, converted with T) ----------
const CAPS=[], w=(s)=>s.map(([x,a,g])=>[x,T(a),g]);
const cap=(L,a,b,y,lines,o={})=>CAPS.push({L,t0:T(a),t1:T(b),y,lines:lines.map(l=>({...l,w:w(l.w),strike:l.strike?T(l.strike):0})),...o});
cap('front',0.36,1.45,1330,[{s:70,a:'left',p:26,w:[['Imagine',.37],['the',.6]]},{k:'key',s:206,mt:-12,w:[['Principal',.79]]}]);
cap('back',3.02,4.15,520,[{s:76,a:'left',p:10,w:[['about',3.02],['that',3.1],['student',3.25]]},{k:'key',s:270,mt:-14,w:[['I',3.62],['want',3.74]]}]);
cap('front',5.40,6.90,1330,[{s:70,a:'left',p:20,w:[['and',5.42],['I',5.5],['need',5.56],['it',5.62]]},{k:'key',s:206,mt:-12,w:[['Right',5.66],['now',5.80]]}]);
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
// ================= v2: hook b-rolls =================
const NB=[[T(1.45),T(2.76)+.001,brA],[T(4.15),T(5.40),brB],[T(7.14),T(8.27)+.001,brC]];
const nb=t=>NB.find(b=>t>=b[0]&&t<b[1]);
// whip in: slide + blur over 5 frames
function whip(t,a,dir,inner){const u=oq(P(t,a-.034,.20));return `<div class="abs" style="inset:0;transform:translate(${dir==='x'?f2((1-u)*1080):0}px,${dir==='y'?f2((1-u)*1920):0}px);${u<.995?`filter:blur(${f2((1-u)*30)}px)`:''}">${inner}</div>`;}
const PPL=['Ananya R','Kavita D','Diya B','Sneha P','Rahul S','Amit K','Pooja G','Rohit J','Sanya J','Varun S','Arjun M','Meera N'];
function brA(t){const a=T(1.45),x=t-a,pk=T(1.80),q=oq(P(t,pk,.38)),TC=['#f1ddd0','#dee6cc','#e3e0ee','#f5e7b7'];let g='';
 for(let i=0;i<32;i++){const c=i%4,ro=i>>2,n=PPL[(i*5+3)%12],hit=i===17; if(hit)continue; const u=oc(P(x,(c+ro)*.022,.22));
  g+=`<div class="sc" style="left:${c*330}px;top:${ro*350}px;opacity:${f2(u*lerp(1,.28,q))}"><div class="av" style="background:${TC[(i*3+ro)%4]}">${n.split(' ').map(k=>k[0]).join('')}</div><b>${n}</b><u></u></div>`;}
 return whip(t,a,'x',`<div class="abs" style="inset:0;background:radial-gradient(900px 900px at 50% 58%,#1f7a55,#0d4634 60%,#082c21)"><div class="persp"><div class="abs" style="left:-110px;top:180px;width:1300px;height:2700px;transform:rotateX(34deg) rotateZ(-9deg) translateY(${f2(-x*260)}px) scale(${f2(1.02+x*.05)})">${g}</div></div>
 <div class="abs" style="inset:0;background:linear-gradient(180deg,rgba(6,34,25,.92) 12%,rgba(6,34,25,0) 48%)"></div>
 <div class="sc big" style="left:290px;top:880px;opacity:${f2(P(t,pk,.08))};transform:scale(${f2(lerp(.45,1.18+x*.03,back(P(t,pk,.38),1.4)))}) rotate(${f2(lerp(-9,-3,q))}deg)"><div class="av" style="background:#d5f5e0">RS</div><b>Rahul Sharma</b><small>Class 8-A</small></div>
 ${caption({t0:a,t1:99,y:430,lines:[{s:78,a:'left',p:12,w:[['names',a+.06],['just',a+.14]]},{k:'key',s:176,mt:-12,w:[['One',T(1.66)],['student',T(1.80)]]}]},t)}</div>`);}
const DOC=[['Attendance','70.1%','cal',160,150],['Marks','84.5%','cap',640,100],['Fees','₹0 due','rupee',60,1080],['Transport','Route 04','bus',650,1070],['Parents','Contact','phone',110,1420],['Reports','Term 1','file',620,1435]];
function brB(t){const a=T(4.15),x=t-a;return whip(t,a,'y',`<div class="paper"><div class="grid"></div>
 ${DOC.map(([n,v,ic,dx,dy],i)=>{const e=back(P(x,.10+i*.055,.42),1.25),o=P(x,.10+i*.055,.08),fl=Math.sin(x*3+i*1.7)*10;const cx=360,cy=800;
  return `<div class="doc" style="left:${f2(lerp(cx,dx,e))}px;top:${f2(lerp(cy,dy+130,e)+fl)}px;opacity:${o};transform:rotate(${f2(lerp(i%2?60:-60,[-8,7,6,-7,-5,8][i],e))}deg) scale(${f2(lerp(.4,1,e))})"><i class="ics">${ICON[ic]}</i><em>${n}</em><h2>${v}</h2></div>`}).join('')}
 ${caption({t0:a,t1:99,y:930,cls:'ink',lines:[{s:78,a:'left',p:12,w:[['every',a+.05],['single',a+.12],['detail',a+.2]]},{k:'key',g:'green',s:206,mt:-12,w:[['Everything',a+.2]]}]},t)}</div>`);}
function brC(t){const a=T(7.14),x=t-a,spin=x*900+Math.pow(x,2)*260;const tk=[...Array(60)].map((_,i)=>`<i style="transform:rotate(${i*6}deg) translateY(-372px);height:${i%5?22:50}px;width:${i%5?5:11}px;background:${i%5?'#c99a9a':'#5c1018'}"></i>`).join('');
 const hand=(d,h,w,c)=>[0,1,2,3].map(k=>`<i class="hd2" style="height:${h}px;width:${w}px;margin-left:${-w/2}px;margin-top:${-h}px;background:${c};opacity:${[1,.28,.16,.08][k]};transform:rotate(${f2(d-k*(h>300?13:3))}deg)"></i>`).join('');
 return whip(t,a,'x',`<div class="abs" style="inset:0;background:radial-gradient(800px 800px at 50% 62%,#a3182b,#570a17 60%,#2a040b)"><div class="clock" style="transform:scale(${f2(lerp(.82,1.06,oq(P(x,0,1.1))))}) rotate(${f2(Math.sin(x*42)*1.1)}deg)">${tk}${hand(spin/12+40,220,24,'#3b0a10')}${hand(spin,320,14,'#d5121c')}<b></b></div>
 ${caption({t0:a,t1:99,y:440,lines:[{k:'key',g:'gold',s:226,w:[['How',a+.03],['long',T(7.35)]]},{s:80,a:'right',p:12,mt:-8,w:[['will',T(7.6)],['it',T(7.68)],['take?',T(7.75)]]}]},t)}</div>`);}
// ================= v2: one effect per talking-head shot =================
const H3=[[150,430],[900,400],[110,760],[940,730],[290,215],[770,195]];
function chips(t,a,b,L,o={}){if(t<a||t>=b+.12)return '';return L.map((ic,i)=>{const [px,py]=(o.pos||H3)[i],s=a+i*(o.gap??.07),u=P(t,s,.42);if(u<=0)return '';const e=back(u,1.5),out=P(t,b,.12),fl=Math.sin((t-a)*2.2+i*1.8)*13,sz=(o.sz||128);
 return `<div class="fx ${o.c||''}" style="left:${f2(lerp(510,px,e)-sz/2)}px;top:${f2(lerp(640,py,e)+fl-sz/2)}px;width:${sz}px;height:${sz}px;opacity:${f2(P(u,0,.2)*(1-out))};${u<1||out?`filter:blur(${f2((1-Math.min(1,e))*8+out*9)}px);`:''}transform:rotate(${f2((i%2?9:-9)+Math.sin((t-a)*1.7+i)*4)}deg) scale(${f2(e)})">${ic.length===1?`<b>${ic}</b>`:ICON[ic]||GL[ic]}</div>`}).join('');}
const GL={gear:sv('<circle cx="12" cy="12" r="3.200"/><path d="M12 2.500v3M12 18.500v3M2.500 12h3M18.500 12h3M5.300 5.300l2.100 2.100M16.600 16.600l2.100 2.100M5.300 18.700l2.100-2.100M16.600 7.400l2.100-2.100"/><circle cx="12" cy="12" r="6.800"/>'),chat:sv('<path d="M4 4h16a1.500 1.500 0 0 1 1.500 1.500v10A1.500 1.500 0 0 1 20 17h-8l-5 4v-4H4a1.500 1.500 0 0 1-1.500-1.500v-10A1.500 1.500 0 0 1 4 4z"/><path d="M7.500 9h9M7.500 12.500h6"/>'),heart:'<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 21C5 15.500 2 12 2 8a5 5 0 0 1 10-1.500A5 5 0 0 1 22 8c0 4-3 7.500-10 13z"/></svg>'};
const inn=(t,a,b)=>t>=T(a)&&t<T(b);
function fxBack(t){let h='';
 if(inn(t,5.40,6.90)||inn(t,32.60,35.04)){const a=inn(t,5.4,6.9)?T(5.4):T(32.6),x=t-a;h=`<div class="abs" style="inset:0;box-shadow:inset 0 0 210px 30px rgba(196,8,26,${f2((.5+.24*Math.sin(x*9))*P(x,0,.15))})"></div>`;}
 if(inn(t,8.59,11.02)){const x=t-T(9.55),o=x>0?.55*(1-.6*P(x,0,.9)):0; h+=`<div class="rays" style="opacity:${f2(o)};transform:rotate(${f2(x*16)}deg) scale(${f2(1+x*.12)})"></div>`;}
 if(inn(t,17.88,18.82)){const a=T(17.88),q=oq(P(t,a,.35)),g=lerp(130,0,q);h+=`<div class="scan" style="inset:${f2(170-g)}px ${f2(110-g)}px ${f2(880-g)}px;opacity:${f2(q)}"><i></i><i></i><i></i><i></i><s style="top:${f2(100*P(t,a+.1,.7))}%"></s></div>`;}
 const LT=[19.12,20.02,21.10,22.08,23.10,24.12];
 if(inn(t,19.12,25.0)){let k=0;LT.forEach((s,i)=>{if(t>=T(s))k=i;});const a=T(LT[k]),u=P(t,a,.3),e=back(u,1.8),o=k===5&&t>T(24.85)?0:1;h+=`<div class="abs cnt" style="left:0;width:1080px;top:${f2(255+(1-e)*110)}px;opacity:${f2(P(u,0,.25)*o)};transform:scale(${f2(lerp(.75,1,e))})"><span class="key green"><span class="w">${k+1}</span></span><small>/6</small></div>`;}
 h+=chips(t,T(30.75),T(32.50),['file','user','cap','rupee','cal','bus']);
 if(inn(t,36.06,38.39)){const a=T(37.45),x=t-a;if(x>0){const u=oc(P(x,0,.55)),p=u*Math.PI;h+=`<div class="fx pl" style="width:170px;height:170px;left:${f2(lerp(1120,850,u))}px;top:${f2(1000-Math.sin(p*.5)*270)}px;transform:rotate(${f2(lerp(120,0,u)+Math.sin(x*5)*6)}deg)">${ICON.search}</div>`;}}
 h+=chips(t,T(38.95),T(41.25),['file','cap','cal','rupee','phone','bus'],{gap:.1});
 if(inn(t,41.38,43.08)){const a=T(41.6),x=t-a;if(x>0){[[215,430,300,1],[850,360,380,-1],[905,790,210,1]].forEach(([X,Y,z,d],i)=>{const e=back(P(x,i*.09,.45),1.3);h+=`<div class="gr" style="left:${X-z/2}px;top:${Y-z/2}px;width:${z}px;height:${z}px;opacity:${f2(P(x,i*.09,.1))};transform:scale(${f2(e)}) rotate(${f2(d*x*95)}deg)">${GL.gear}</div>`});}}
 h+=chips(t,T(44.05),T(45.58),['?','?','?','?','?','?'],{c:'q',sz:150,gap:.08});
 if(t>=T(46.60)&&t<T(49.10)){const x=t-T(46.60);for(let i=0;i<11;i++){const s=i*.17,v=(x-s)/1.9;if(v<=0||v>=1)continue;const X=[120,930,240,840,70,990,330,760,170,900,60][i]+Math.sin(v*7+i)*26,z=84+(i*37%50);h+=`<div class="fx ${i%2?'hrt':'pl'}" style="width:${z}px;height:${z}px;left:${f2(X-z/2)}px;top:${f2(1150-v*1150)}px;opacity:${f2(Math.min(1,v*8)*(1-P(v,.7,.3)))};transform:rotate(${f2(Math.sin(v*8+i)*14)}deg)">${i%2?GL.heart:GL.chat}</div>`;}}
 if(t>=T(49.30)&&t<VOICE_END/FPS){const x=t-T(49.30);for(let i=0;i<56;i++){const r=k=>((Math.sin(i*127.1+k*311.7)*43758.5453)%1+1)%1,an=(r(1)*2-1)*1.5,sp=900+r(2)*1300,X=540+Math.sin(an)*sp*x*.75,Y=760-Math.cos(an)*sp*x+1500*x*x;h+=`<i class="abs" style="left:${f2(X)}px;top:${f2(Y)}px;width:${f2(14+r(3)*16)}px;height:${f2(24+r(4)*18)}px;border-radius:5px;background:${['#d9ff55','#0e5a41','#f2c14a','#fff','#2f8f63'][i%5]};transform:rotate(${f2(r(5)*360+x*500*(r(6)-.5))}deg) scaleY(${f2(Math.cos(x*9+i))})"></i>`;}}
 return h;}
function fxFront(t){let h='';
 // burst ring from the keyword + 2-frame flash on the hardest beats
 [[.79,1310],[5.66,1330],[35.05,1330],[39.0,1330],[46.60,1200]].forEach(([s,y])=>{const x=t-T(s);if(x>=0&&x<.45){const u=oc(x/.45);h+=`<div class="abs" style="left:540px;top:${y}px;width:0;height:0">${[...Array(14)].map((_,i)=>`<i class="abs" style="left:-4px;top:-4px;width:8px;height:${f2(70*(1-u)+4)}px;border-radius:5px;background:#e6ff5c;opacity:${f2(1-u*u)};transform:rotate(${i*360/14}deg) translateY(${f2(-(250+u*270))}px)"></i>`).join('')}</div>`;}});
 [5.40,35.05].forEach(s=>{const x=t-T(s);if(x>=0&&x<.12)h+=`<div class="abs" style="inset:0;background:#fffdf0;opacity:${f2(.55*(1-x/.12))}"></div>`;});
 return h;}
function layers(t){const L=[]; const full=(t>=B1[0]&&t<B1[1])||(t>=B2[0]&&t<B2[1])||t>=VOICE_END/FPS; const B=nb(t); if(!full&&!(B&&t>B[0]+.2)&&(CAPS.some(c=>c.L==='back'&&t>=c.t0&&t<c.t1+.1)||fxBack(t)))L.push('back');
 if(full||B||fxFront(t)||CAPS.some(c=>c.L==='front'&&t>=c.t0&&t<c.t1+.1)||PILLS.some(o=>t>=o.t0&&t<o.t1+.1)||[...WIPES,...QUICK].some(x=>Math.abs(t-x)<.1))L.push('front'); return {L,full};}
function render(t,L){const {full}=layers(t); let h='';
 if(L==='back')h=CAPS.filter(c=>c.L==='back').map(c=>caption(c,t)).join(''),h=fxBack(t)+h;
 else{ if(t>=B1[0]&&t<B1[1])h=broll1(t); else if(t>=B2[0]&&t<B2[1])h=broll2(t); else if(t>=VOICE_END/FPS)h=endcard(t);
  else if(nb(t))h=nb(t)[2](t);
  else h=fxFront(t)+CAPS.filter(c=>c.L==='front').map(c=>caption(c,t)).join('')+redPills(t)+commentBox(t);
  h+=[...WIPES,...QUICK].map(x=>stripes(t,x)).join(''); }
 document.getElementById('s').innerHTML=h;}
// motion-blur sub-frames where the camera really moves
function sub(t){const a=t-B1[0],g=T(14.18); if(t>=g&&t<g+.55)return 12; if(t>=B2[0]&&t<B2[0]+3.35)return 12; return 1;}
