// Original 10s short. draw(t) is deterministic; characters move on twos (12fps), camera on ones (24fps).
const W=1080,H=1920,cv=document.getElementById('c');let x=cv.getContext('2d');const main=x;
const INK='#1a1638',TAU=Math.PI*2;
const cl=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),mix=(a,b,k)=>a+(b-a)*k;
const ss=(a,b,t)=>{t=cl((t-a)/(b-a));return t*t*(3-2*t)};
const rnd=i=>{const s=Math.sin(i*127.1+311.7)*43758.5453;return s-Math.floor(s)};
const hex=h=>[1,3,5].map(i=>parseInt(h.substr(i,2),16));
const col=(a,b,k)=>{a=hex(a);b=hex(b);return`rgb(${a.map((v,i)=>Math.round(mix(v,b[i],k)))})`};
function kf(t,ks){if(t<=ks[0][0])return ks[0][1];for(let i=1;i<ks.length;i++)if(t<=ks[i][0]){
  const k=ss(ks[i-1][0],ks[i][0],t),a=ks[i-1][1],b=ks[i][1];return Array.isArray(a)?a.map((v,j)=>mix(v,b[j],k)):mix(a,b,k)}return ks[ks.length-1][1]}
const P=d=>new Path2D(d);
function sh(p,fill,shade,lw=5){x.fillStyle=fill;x.fill(p);if(shade){x.save();x.clip(p);shade();x.restore()}if(lw){x.lineWidth=lw;x.strokeStyle=INK;x.lineJoin=x.lineCap='round';x.stroke(p)}}
function ln(d,w,c=INK){x.lineWidth=w;x.strokeStyle=c;x.lineCap=x.lineJoin='round';x.stroke(P(d))}
function circ(a,b,r,f,lw=0,r2){x.beginPath();x.ellipse(a,b,r,r2||r,0,0,TAU);x.fillStyle=f;x.fill();if(lw){x.lineWidth=lw;x.strokeStyle=INK;x.stroke()}}
function curve(pts,n=26){const o=[];const q=[pts[0],...pts,pts[pts.length-1]];const m=pts.length-1;
  for(let i=0;i<=n;i++){let u=i/n*m,j=Math.min(Math.floor(u),m-1);u-=j;const[a,b,c,d]=[q[j],q[j+1],q[j+2],q[j+3]];
   o.push([0,1].map(k=>.5*(2*b[k]+(c[k]-a[k])*u+(2*a[k]-5*b[k]+4*c[k]-d[k])*u*u+(3*b[k]-a[k]-3*c[k]+d[k])*u*u*u)))}return o}
// tapered ribbon through points
function limb(pts,ws){const c=curve(pts),L=[],R=[],n=c.length;for(let i=0;i<n;i++){const a=c[Math.max(0,i-1)],b=c[Math.min(n-1,i+1)];let dx=b[0]-a[0],dy=b[1]-a[1],l=Math.hypot(dx,dy)||1;
  const u=i/(n-1)*(ws.length-1),j=Math.min(Math.floor(u),ws.length-2),w=mix(ws[j],ws[j+1],u-j)/2;L.push([c[i][0]-dy/l*w,c[i][1]+dx/l*w]);R.push([c[i][0]+dy/l*w,c[i][1]-dx/l*w])}
  const p=new Path2D();const cap=[];{const[a,b]=[L[0],R[0]],cx=(a[0]+b[0])/2,cy=(a[1]+b[1])/2,q=Math.atan2(b[1]-cy,b[0]-cx),rr=Math.hypot(b[0]-cx,b[1]-cy);for(let i=1;i<9;i++){const z=q-Math.PI*i/9;cap.push([cx+Math.cos(z)*rr,cy+Math.sin(z)*rr])}}
  L.concat(R.reverse(),cap).forEach((q,i)=>i?p.lineTo(...q):p.moveTo(...q));p.closePath();return p}
function at(a,b,r,s,f){x.save();x.translate(a,b);x.rotate(r);x.scale(s,s);f();x.restore()}
function marigold(a,b,r,s=1,sq=1){at(a,b,r,s,()=>{x.scale(1/sq,sq);
  for(const[R,n,c]of[[30,11,'#e8730c'],[21,9,'#ff9d1c'],[11,6,'#ffc94a']])for(let i=0;i<n;i++){const q=i/n*TAU;circ(Math.cos(q)*R*.7,Math.sin(q)*R*.7,R*.42,c,R==30?3:0)}circ(0,0,8,'#ffdf7e')})}

/* ---------- SHIVA ---------- */
const SK='#aab4d6',SKD='#7681b6',SKL='#d3daf0',HAIR='#33284f',HAIRL='#59467c';
function dread(pts,w,t,i){pts=pts.map((p,k)=>[p[0]+Math.sin(t*1.9+i*1.7+k*.9)*k*6,p[1]]);const p=limb(pts,[w,w*1.05,w*.85,w*.3]);sh(p,i%2?HAIR:'#3d3060',null,4);
  const c=curve(pts,14);for(let k=1;k<13;k++){const[a,b]=c[k];ln(`M${a-w*.28},${b-3} q${w*.28},9 ${w*.5},-2`,2.5,HAIRL)}}
function shiva(t,o){const br=Math.sin(t*2.1)*4;
  // trident and damaru
  sh(P('M-412,60 L-398,60 L-398,-1010 L-412,-1010Z'),'#c98a2e',()=>{x.fillStyle='#8d5420';x.fillRect(-406,-1020,20,1100)},4);
  sh(P('M-405,-1220 C-385,-1160 -385,-1110 -396,-1050 C-350,-1050 -335,-1100 -345,-1190 C-300,-1100 -310,-1000 -396,-1000 L-414,-1000 C-500,-1000 -510,-1100 -465,-1190 C-475,-1100 -460,-1050 -414,-1050 C-425,-1110 -425,-1160 -405,-1220Z'),'#f1bf55',()=>{x.fillStyle='#b87328';x.fillRect(-404,-1230,14,200);x.fillRect(-325,-1230,20,260)},5);
  at(-405,-880,Math.sin(t*1.7)*.09-.15,1,()=>{ln('M0,-60 L0,0',5,'#d94f3a');sh(P('M-48,-38 L48,38 L48,-38 L-48,38Z'),'#a8442f',null,5);for(const s of[-1,1])sh(P(`M${s*48},-42 q${s*16},42 0,84 q${-s*14},-42 0,-84Z`),'#f3dfb5',null,4);ln('M0,0 Q30,50 12,72',4,'#f3dfb5');circ(12,74,8,'#e9a63a',3)});
  // hair behind
  [[-60,-900,-190,-760,-235,-560,-250,-360],[60,-900,190,-760,240,-560,262,-370],[-70,-880,-150,-740,-190,-520,-175,-300],[70,-880,150,-740,195,-520,185,-310],[-80,-900,-215,-800,-290,-620,-320,-470],[80,-900,215,-800,295,-620,335,-480]]
   .forEach((d,i)=>dread([[d[0],d[1]],[d[2],d[3]],[d[4],d[5]],[d[6],d[7]]],46,t,i));
  // torso
  x.save();x.translate(0,br*.4);
  const torso=P('M-52,-700 C-60,-650 -120,-640 -190,-622 C-245,-605 -262,-560 -235,-500 C-205,-420 -150,-330 -140,-120 L140,-120 C150,-330 205,-420 235,-500 C262,-560 245,-605 190,-622 C120,-640 60,-650 52,-700Z');
  sh(torso,SK,()=>{x.fillStyle=SKD;x.fill(P('M300,-720 L90,-720 C70,-640 160,-600 170,-520 C150,-400 80,-330 90,-100 L300,-100Z'));
    x.fillStyle='#4d63c4';x.globalAlpha=.75;x.fill(P('M-56,-700 L56,-700 C52,-655 30,-628 0,-622 C-30,-628 -52,-655 -56,-700Z'));x.globalAlpha=1;
    ln('M-165,-470 Q-90,-420 -12,-455 M165,-470 Q90,-420 12,-455 M0,-450 L0,-250',4,'#626da5');ln('M-70,-370 Q-40,-350 -14,-362 M70,-370 Q40,-350 14,-362 M-62,-290 Q-38,-275 -14,-285 M62,-290 Q38,-275 14,-285',3,'#626da5');ln('M-150,-610 Q-80,-590 -30,-598 M150,-610 Q80,-590 30,-598',4,'#626da5')});
  x.restore();
  // legs: tiger-hide wrap, crossed shins
  const hide=P('M-150,-190 C-280,-200 -440,-150 -462,-70 C-470,-10 -400,12 -300,8 L300,8 C400,12 470,-10 462,-70 C440,-150 280,-200 150,-190 Q0,-160 -150,-190Z');
  sh(hide,'#eda33d',()=>{x.fillStyle='#bd6a28';x.fill(P('M-480,20 L480,20 L480,-60 Q200,-20 0,-60 Q-200,-20 -480,-60Z'));
    for(const s of[-1,1])for(let i=0;i<8;i++){const a=s*(120+i*43),b=-190+i*i*1.6;x.fillStyle='#3a2140';x.fill(P(`M${a},${b-8} q${s*24},50 ${-s*4},${96} q${-s*2},-50 ${-s*14},-94Z`))}});
  for(const s of[1,-1]){const shin=limb([[s*400,-52],[s*230,-6],[s*20,-18],[-s*150,-34]],[86,92,66,40]);sh(shin,s>0?SKD:SK,()=>{x.fillStyle=SKD;x.fillRect(-420,-6,840,70)});
    const f=P(`M${-s*110},-62 q${-s*70},-22 ${-s*118},8 q${-s*14},26 ${s*14},34 q${s*50},10 ${s*110},-4Z`);sh(f,s>0?SKD:SK,null);for(let i=0;i<3;i++)ln(`M${-s*(206-i*4)},${-46+i*10} l${s*14},2`,3)
    ln(`M${-s*92},-64 q${s*12},20 4,42`,9,'#e9b44c')}
  // arms on knees
  for(const s of[-1,1]){const a=limb([[s*205,-572+br*.4],[s*292,-440],[s*300,-330],[s*318,-160]],[104,98,82,46]);
    sh(a,SK,()=>{x.fillStyle=SKD;x.fill(P(s>0?'M260,-600 L420,-600 L420,-100 L322,-100 C300,-250 300,-420 240,-600Z':'M-210,-560 L-240,-420 C-262,-300 -280,-240 -310,-150 L-180,-150 L-180,-560Z'))});
    x.save();x.translate(0,br*.4);x.fillStyle=SK;x.fill(P(`M${s*120},-632 L${s*196},-617 Q${s*214},-560 ${s*196},-520 L${s*150},-500Z`));x.restore();
    for(let i=0;i<5;i++){circ(s*(258+i*18),-444+Math.abs(i-2)*-3,12,i%2?'#7a3b2c':'#9a4c33',3.5)}
    for(let i=0;i<4;i++)circ(s*(297+i*13),-190,10,i%2?'#7a3b2c':'#9a4c33',3);
    // gyan mudra
    x.save();x.translate(s*324,-158);x.scale(s,1);
    for(let i=0;i<3;i++)sh(limb([[2+i*4,6],[24+i*10,38-i*4],[26+i*15,78-i*12]],[22,20,13]),SK,null,4);
    sh(P('M-24,-14 Q0,-26 24,-12 Q34,18 18,38 Q-8,44 -22,24Z'),SK,null,4);sh(limb([[-10,18],[-26,40],[-14,60]],[18,16,11]),SK,null,4);sh(limb([[8,28],[4,50],[-14,60]],[18,16,11]),SK,null,4);x.restore()}
  // beads
  for(const[w,d,n,r]of[[112,190,23,12],[84,105,17,11]])for(let i=0;i<=n;i++){const u=i/n*2-1;circ(u*w,-628+(1-u*u)*d+br*.4,r,i%2?'#7a3b2c':'#9a4c33',3.5);circ(u*w-3,-631+(1-u*u)*d+br*.4,3,'#d38a5b')}
  // serpent
  const sway=Math.sin(t*1.5)*8,hx=-150+sway,hy=-790;
  const sn=limb([[118,-610],[60,-655],[-20,-640],[-95,-652],[-165,-640],[-190,-700],[hx,hy+30]],[14,34,40,40,38,32,26]);
  sh(sn,'#6b57b8',()=>{ln('M118,-598 Q50,-630 -20,-622 Q-130,-622 -172,-622',12,'#e9c46a')});
  at(hx,hy,.12+sway*.01+o.snakeNod,1,()=>{sh(P('M-14,52 C-58,20 -52,-34 -20,-50 Q0,-60 20,-50 C52,-34 58,20 14,52Z'),'#6b57b8',()=>{x.fillStyle='#e9c46a';x.fill(P('M-16,56 C-28,20 -22,-4 0,-6 C22,-4 28,20 16,56Z'));ln('M-20,14 h40 M-20,30 h40',3,'#b9812f')});
    for(const s of[-1,1])if(o.snakeBlink)ln(`M${s*16-8},-26 q8,7 16,0`,4);else{circ(s*16,-27,9,'#ffe9a8',3);circ(s*16+3,-27,4.5,INK)}
    ln('M-10,-8 Q0,-3 10,-8',3);if(o.sflower)marigold(6,-68,.3,.85)});
  // head
  at(0,-800+br*.6,o.tilt||0,1,()=>head(t,o));
}
function head(t,o){
  // bun
  sh(P('M-52,-150 C-110,-190 -104,-262 -48,-292 C-20,-330 40,-326 60,-288 C112,-256 104,-186 52,-150Z'),HAIR,()=>{ln('M-84,-190 Q0,-150 88,-196 M-92,-232 Q0,-186 94,-236 M-62,-272 Q4,-236 72,-274 M-20,-300 Q20,-284 44,-300',6,HAIRL)});
  ln('M-62,-158 Q0,-132 62,-158',17);ln('M-62,-158 Q0,-132 62,-158',9,'#e0a53c');
  // crescent
  at(92,-222,.45,1,()=>{x.save();x.shadowColor='#fff3c4';x.shadowBlur=40;const m=P('M0,-46 A46,46 0 1 1 -30,36 A40,40 0 1 0 0,-46Z');x.fillStyle='#fff3cf';x.fill(m);x.restore();ln('M0,-46 A46,46 0 1 1 -30,36 A40,40 0 1 0 0,-46Z',3,'#c9a45c')});
  for(const s of[-1,1]){sh(P(`M${s*82},-22 q${s*30},-14 ${s*26},18 q${-s*4},34 ${-s*28},30Z`),s>0?SKD:SK,null,4);x.beginPath();x.arc(s*100,44,17,0,TAU);x.lineWidth=11;x.strokeStyle=INK;x.stroke();x.lineWidth=5;x.strokeStyle='#f0bf56';x.stroke()}
  const face=P('M-88,-90 C-93,0 -88,42 -66,78 Q-42,116 -18,124 Q0,129 18,124 Q42,116 66,78 C88,42 93,0 88,-90 C70,-160 -70,-160 -88,-90Z');
  sh(face,SK,()=>{x.fillStyle=SKD;x.fill(P('M100,-160 L50,-160 C78,-70 74,10 58,60 Q40,104 0,130 L100,140Z'));x.fillStyle=SKL;x.globalAlpha=.6;x.fill(P('M-60,34 Q-40,28 -26,44 Q-40,60 -58,52Z'));x.globalAlpha=1});
  // hair cap & locks at temple
  sh(P('M-100,-8 C-116,-110 -80,-176 0,-178 C80,-176 116,-110 100,-8 C92,-60 74,-92 40,-108 Q0,-122 -40,-108 C-74,-92 -92,-60 -100,-8Z'),HAIR,()=>{for(let i=-4;i<=4;i++)ln(`M${i*22},-105 Q${i*17},-150 ${i*8},-180`,3.5,HAIRL)});
  // ash lines
  for(let i=0;i<3;i++){const y=-84+i*15;ln(`M-46,${y+3} Q-30,${y} -14,${y} M46,${y+3} Q30,${y} 14,${y}`,6.5,'#f7f4ff')}
  // third eye
  const e=o.third;if(e>0){x.save();x.globalCompositeOperation='lighter';const g=x.createRadialGradient(0,-68,2,0,-68,190);g.addColorStop(0,`rgba(255,190,90,${.95*e})`);g.addColorStop(.25,`rgba(255,96,20,${.55*e})`);g.addColorStop(1,'rgba(255,40,0,0)');x.fillStyle=g;x.fillRect(-200,-270,400,400);x.restore()}
  const w=mix(3,13,e);sh(P(`M0,-94 Q${w*1.5},-68 0,-42 Q${-w*1.5},-68 0,-94Z`),e>.05?'#fff2b8':'#6a74ab',()=>{if(e>.05)circ(0,-68,w*.62,'#ff5a12',0,w*1.05)},3.5);
  // brows, eyes, nose, mouth
  const f=o.frown,sm=o.smile;
  for(const s of[-1,1]){x.fillStyle=INK;x.fill(P(`M${s*16},${-20+f*8} Q${s*44},${-38+f*4-sm*5} ${s*76},${-20-sm*3} Q${s*44},${-27+f*4-sm*5} ${s*17},${-11+f*8}Z`));
    const op=s>0?o.eyeR:o.eyeL;
    if(op>.05){const h=17*op;const p=P(`M${s*20},12 Q${s*42},${12-h*1.5} ${s*68},9 Q${s*44},${12+h} ${s*20},12Z`);x.fillStyle='#fffaf0';x.fill(p);x.save();x.clip(p);circ(s*44+9,9,11.5,'#5a3410');circ(s*44+9,9,6,INK);circ(s*44+5,5,3,'#fff');x.restore();ln(`M${s*18},12 Q${s*42},${12-h*1.5} ${s*70},8`,6);ln(`M${s*26},15 Q${s*44},${12+h} ${s*64},12`,2.5)}
    else ln(`M${s*19},9 Q${s*43},${23-sm*3} ${s*70},6 M${s*66},10 l${s*9},4`,6)}
  ln('M-8,-8 Q-6,26 -17,48 Q-10,58 0,56 Q10,58 15,49',4,'#4b4f88');
  ln(`M${-26-sm*3},${84-sm*3} Q${2},${84+sm*14} ${26+sm*8},${84-sm*9}`,5.5);if(sm>.3)ln(`M${32+sm*4},${71-sm*4} q5,4 3,9`,3.5);
  ln('M-13,102 Q0,107 13,102',3.5,'#626da5');
  if(o.flower)marigold(o.fx||-14,-172+(o.fy||0),-.2,1.25,o.fsq||1);
}
/* ---------- PARVATI ---------- */
const PS='#c07a4c',PSD='#96532f';
// bent arm: overlapping tapered discs, outline pass then fill pass, so tight elbows stay clean
function arm(a,e,h){for(const[g,c]of[[5,INK],[0,PS]])for(let i=0;i<=60;i++){const u=i/30,k=u<1?u:u-1,A=u<1?a:e,B=u<1?e:h;circ(mix(A[0],B[0],k),mix(A[1],B[1],k),mix(25,14,i/60)+g/2+(g?0:-2.5),c)}}
function parvati(t,o){const b=Math.sin(t*2.6)*2,sl=o.slump;
  const hx=o.lean*-34,hy=-468+sl*42+b;
  // braid
  sh(limb([[hx+30,hy-20],[120,hy+110],[142,-210],[122+Math.sin(t*2)*8,-80]],[66,48,40,20]),'#2a1730',null,5);for(let i=0;i<5;i++)ln(`M${106+i*6},${hy+118+i*42} q16,16 30,-4`,5,'#5c3558');circ(124,-92,14,'#ffb52e',4);
  // skirt
  sh(P('M-96,-190 C-180,-150 -262,-70 -250,-14 Q-240,14 -160,14 L190,14 Q262,8 240,-46 C214,-120 140,-170 92,-190Z'),'#13a39c',()=>{x.fillStyle='#0b716f';x.fill(P('M280,30 L20,30 Q150,-60 90,-200 L280,-200Z'));ln('M-60,-180 Q-150,-90 -170,10 M-20,-176 Q-70,-80 -60,10 M40,-176 Q60,-80 40,10',4,'#0b716f');ln('M-256,-10 Q-60,-26 250,-14',20,'#f4b83c');ln('M-256,-10 Q-60,-26 250,-14',4,'#c04a3a')});
  // far arm (rests / supports cheek)
  const fa=o.farHand,fe=o.farElbow;
  const farArm=()=>{arm([74,-322+sl*26],fe,fa);for(let i=0;i<3;i++){const u=.1+i*.07;circ(mix(fa[0],fe[0],u+.12),mix(fa[1],fe[1],u+.12),15-i*0,'#f4bf4a',3.5,7)}sh(P(`M${fa[0]-20},${fa[1]+8} q-4,-30 14,-36 q26,-4 26,18 q-4,24 -40,18Z`),PS,null,4)};
  if(sl<.5)farArm();
  // torso
  x.save();x.translate(0,sl*22);
  sh(P('M-24,-400 L24,-400 L30,-352 Q90,-344 100,-306 L84,-170 L-84,-170 L-100,-306 Q-90,-344 -30,-352Z'),PS,()=>{x.fillStyle='#ff8a3c';x.fill(P('M-120,-330 Q-50,-350 -42,-318 Q0,-286 42,-318 Q50,-350 120,-330 L110,-236 L-110,-236Z'));x.fillStyle='#14b0a8';x.fill(P('M40,-362 L112,-330 L30,-160 L-110,-150 L-100,-216Z'));ln('M36,-356 L-106,-212',11,'#f4b83c')});
  ln('M-40,-346 Q0,-306 40,-346',7,'#f4bf4a');circ(0,-322,8,'#d5344a',3);x.restore();
  // head
  at(hx,hy+8,o.tilt,.83,()=>{const L=o.look*17;
    sh(P('M-104,10 C-122,-92 -60,-134 0,-134 C66,-134 122,-90 106,20 C104,70 60,84 0,84 C-60,84 -100,70 -104,10Z'),'#2a1730',null);
    for(const s of[-1,1]){const ex=s*82-L*.6;circ(ex,18,13,PS,4,17);circ(ex,44,9,'#f4bf4a',3.5);circ(ex,60,5,'#d5344a',2.5)}
    sh(P('M-82,-30 C-86,30 -64,64 -26,86 Q0,96 26,86 C64,64 86,30 82,-30 C70,-96 -70,-96 -82,-30Z'),PS,()=>{x.fillStyle=PSD;x.globalAlpha=.55;x.fill(P('M100,-100 L62,-80 C80,0 54,60 0,96 L100,100Z'));x.globalAlpha=1;x.fillStyle='#e0674f';x.globalAlpha=.4;circ(-48+L,42,17,'#e0674f');circ(48+L,42,17,'#e0674f');x.globalAlpha=1});
    sh(P(`M-92,2 C-104,-84 -54,-120 0,-120 C54,-120 104,-84 92,2 C84,-40 50,-72 ${L},-86 C-50,-72 -84,-40 -92,2Z`),'#2a1730',()=>{ln(`M${L},-88 Q${L*.5},-110 0,-124`,3,'#6b4166');ln('M-70,-60 Q-50,-100 -14,-112 M70,-60 Q50,-100 20,-112',4,'#5c3558')});
    ln(`M${L*.6},-116 L${L},-84`,4,'#f4bf4a');circ(L,-76,8,'#f4bf4a',3);circ(L*1.1,-42,6,'#d5344a');
    // lotus
    at(72,-92,.6,1,()=>{for(const r of[-.95,.95,-.5,.5,0]){x.save();x.rotate(r);sh(P('M0,10 Q-20,-18 0,-46 Q20,-18 0,10Z'),r?'#ffd4c2':'#fff0e6',null,3.5);x.restore()}});
    for(const s of[-1,1]){const ex=s*36+L,op=o.eye;ln(`M${ex-20},${-24-o.brow*(s>0?1:1)*9+(s<0?0:0)} Q${ex},${-36-o.brow*10} ${ex+20},${-24-o.brow*9}`,5.5);
      if(op<.12)ln(`M${ex-21},8 Q${ex},${o.happy?-12:20} ${ex+21},8`,6);
      else{const h=23*op;circ(ex,6,20,'#fffaf0',0,h);x.save();x.beginPath();x.ellipse(ex,6,20,h,0,0,TAU);x.clip();const px=ex+o.look*6.5,py=6+o.lookY*6;circ(px,py,13.5,'#6b2f12');circ(px,py,8,INK);circ(px+5,py-6,4.5,'#fff');x.restore();ln(`M${ex-22},${6-h*.3} Q${ex},${6-h*1.65} ${ex+22},${6-h*.3}`,7);ln(`M${ex+s*21},${6-h*.35} l${s*9},-7`,5)}}
    ln(`M${L*1.35-3},22 q-8,12 6,14`,4,'#7a3d22');circ(L*1.35+9,34,3.5,'#f4bf4a');
    const m=o.mouth;if(m>.35){const p=P(`M${L-23},50 Q${L},56 ${L+23},50 Q${L+16},${56+m*24} ${L},${57+m*24} Q${L-16},${56+m*24} ${L-23},50Z`);sh(p,'#7c1f36',()=>{x.fillStyle='#fff';x.fillRect(L-30,46,60,11)},4.5)}else ln(`M${L-15},${60-m*18} Q${L},${60+m*32} ${L+15},${60-m*18}`,5.5,'#5b1c2e');
  });
  if(sl>=.5)farArm();
  // flower bowl
  sh(P('M-196,-52 Q-190,20 -120,22 Q-50,20 -44,-52Z'),'#e2a43a',()=>{x.fillStyle='#a8642a';x.fillRect(-100,-60,80,90)});if(o.bowl)for(let i=0;i<5;i++)marigold(-176+i*28,-60-(i%2)*14,i,.72);ln('M-198,-52 L-42,-52',9);ln('M-198,-52 L-42,-52',4,'#ffd274');
  // near arm
  const h=o.hand,e=o.elbow;arm([-80,-322+sl*26],e,h);for(let i=0;i<3;i++)circ(mix(h[0],e[0],.2+i*.08),mix(h[1],e[1],.2+i*.08),15,'#f4bf4a',3.5,7);
  sh(P(`M${h[0]-19},${h[1]+10} q-6,-34 8,-46 q10,-2 12,12 q24,-6 24,14 q0,28 -44,20Z`),PS,null,4);if(o.hold)marigold(h[0]-6,h[1]-38,t,1);
}
/* ---------- WORLD ---------- */
const CUT=[0,2.2,4.8,6.9,8.5];
function cam(t){let c;if(t<2.2){const k=t/2.2;c=[0,mix(-900,-760,k),mix(.4,.6,k*k*(3-2*k))]}
 else if(t<4.8){const k=(t-2.2)/2.6;c=[0,-856,mix(2.1,2.55,ss(0,.8,k))]}
 else if(t<6.9){const k=(t-4.8)/2.1;c=[135,-660,mix(.75,.79,k)]}
 else if(t<8.5){const k=(t-6.9)/1.6;c=[mix(235,220,k),mix(-660,-690,k),mix(1.02,1.12,ss(0,1,k))]}
 else{const k=ss(8.5,9.5,t);c=[mix(135,90,k),mix(-660,-850,k),mix(.76,.6,k)]}
 const R=red(t);if(R>0){c[0]+=Math.sin(t*83)*3.2*R;c[1]+=Math.cos(t*71)*3.2*R}
 const im=t>4.18&&t<4.5?Math.exp(-(t-4.18)*14)*14*Math.cos((t-4.18)*60):0;c[1]+=im;return c}
const red=t=>ss(2.9,3.9,t)*(1-ss(4.18,4.34,t));
const off=new OffscreenCanvas(W,H),ox=off.getContext('2d'),sil=new OffscreenCanvas(W,H),sx=sil.getContext('2d');
const nz=new OffscreenCanvas(540,960);{const c=nz.getContext('2d'),d=c.createImageData(540,960);for(let i=0;i<d.data.length;i+=4){const v=90+rnd(i*.37)*150;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=255}c.putImageData(d,0,0)}
function peak(px,by,w,h,c1,c2,c3,seed){const n=9,rg=[],l=[[px,by-h]],r=[[px,by-h]];for(let i=1;i<=n;i++){const u=i/n;l.push([px-w*u+(rnd(seed+i)-.5)*w*.09,by-h+h*Math.pow(u,1.12)]);r.push([px+w*u*.95+(rnd(seed+i+50)-.5)*w*.09,by-h+h*Math.pow(u,1.05)]);rg.push([px+(i%2?1:-1)*w*.07*(1+u)+w*.12*u,by-h+h*u])}
  const po=(a,f)=>{x.beginPath();a.forEach((q,i)=>i?x.lineTo(...q):x.moveTo(...q));x.closePath();x.fillStyle=f;x.fill()};po([...l,...r.slice().reverse()],c1);po([[px,by-h],...rg,...r.slice().reverse()],c2);
  for(let s=0;s<4;s++){const u=.16+s*.13,a=px-w*u*.75,b=by-h+h*u;x.globalAlpha=.45;po([[a,b],[a+w*.09,b-h*.05],[a+w*.13,b+h*.13],[a+w*.05,b+h*.2]],c3);x.globalAlpha=1}}
function cloud(px,py,s,c,a){x.globalAlpha=a;x.fillStyle=c;x.beginPath();for(const[u,v,r]of[[-190,0,70],[-105,-34,92],[0,-58,118],[112,-26,96],[200,4,66]]){x.moveTo(px+u*s+r*s,py+v*s);x.arc(px+u*s,py+v*s,r*s,0,TAU)}const cg=x.createLinearGradient(0,py-170*s,0,py+75*s);const cc=c.startsWith('#')?hex(c):c.match(/\d+/g);cg.addColorStop(0,`rgba(${cc},1)`);cg.addColorStop(1,`rgba(${cc},0)`);x.fillStyle=cg;x.fill();x.globalAlpha=1}
function draw(t){x=main;const tc=Math.floor(t*12+1e-4)/12,[cx,cy,s]=cam(t),R=red(t),sc=CUT.filter(c=>t>=c-1e-6).length-1;
  const X=a=>540+(a-cx)*s,Y=b=>960+(b-cy)*s;x.setTransform(1,0,0,1,0,0);
  let g=x.createLinearGradient(0,0,0,H);g.addColorStop(0,col('#0c0b2e','#24040c',R));g.addColorStop(.5,col('#2b2a78','#7c1612',R));g.addColorStop(1,col('#5f63b5','#d2501c',R));x.fillStyle=g;x.fillRect(0,0,W,H);
  for(let i=0;i<150;i++){const a=.35+.6*Math.abs(Math.sin(tc*2+i));x.globalAlpha=a;circ(rnd(i)*W,(rnd(i+500)*1500+cy*.04+1500)%1500,1.2+rnd(i+900)*2.8,'#fff4d8')}x.globalAlpha=1;
  // moon halo tracks the head
  const mx=X(0),my=Y(-840),mr=300*Math.pow(s/.5,.62);
  g=x.createRadialGradient(mx,my,mr*.8,mx,my,mr*2.1);g.addColorStop(0,R>.5?'rgba(255,120,40,.6)':'rgba(255,226,170,.45)');g.addColorStop(1,'rgba(255,200,150,0)');x.globalCompositeOperation='screen';x.fillStyle=g;x.fillRect(0,0,W,H);x.globalCompositeOperation='source-over';
  circ(mx,my,mr,col('#ffe9b8','#ff7a2c',R));for(let i=0;i<9;i++){x.globalAlpha=.32;const q=rnd(i+20)*TAU,d=mr*(.35+rnd(i+30)*.5);circ(mx+Math.cos(q)*d,my+Math.sin(q)*d,mr*(.05+rnd(i+40)*.12),col('#eec789','#d9401a',R))}x.globalAlpha=1;
  // mandala rays, slow turn
  x.save();x.translate(mx,my);x.rotate(t*.06);x.globalAlpha=.5;for(let i=0;i<36;i++){x.rotate(TAU/36);x.fillStyle=col('#ffd98f','#ffb04a',R);const a=mr*1.09;x.beginPath();if(i%3){x.arc(0,-a-8,mr*.013+1,0,TAU)}else{x.moveTo(-mr*.028,-a);x.lineTo(0,-a-mr*.13);x.lineTo(mr*.028,-a)}x.fill()}x.restore();x.globalAlpha=1;
  // ranges
  for(const[d,by,ps,c]of[[.45,0,[[-900,900,820],[-420,560,520],[520,620,600],[980,900,900]],['#6f74c6','#4c4fa3','#a9aee6']],[.7,110,[[-1050,700,700],[-560,460,470],[640,520,520],[1120,700,760]],['#4d509f','#33357c','#c9cef5']]]){const k=.5*Math.pow(s/.5,d);const m=c.map((v,i)=>col(v,['#a83320','#5c1420','#ffa04e'][i],R));ps.forEach((p,i)=>peak(540+(p[0]-cx*d)*k*1.05,Y(by*1.2)+90,p[1]*k,p[2]*k*1.25,...m,i*7+d*10));x.fillStyle=m[1];x.fillRect(0,Y(by*1.2)+89,W,H)}
  for(let i=0;i<5;i++)cloud(((i*330+t*26)%1650)-280,Y(190)+i%2*40+60,.9+rnd(i)*.5,col('#8e93d6','#c4452a',R),.55);
  // summit
  x.setTransform(s,0,0,s,X(0),Y(0));
  sh(P('M-700,30 L-560,-8 L840,-8 L930,60 L1040,420 L1330,900 L1500,2800 L-1500,2800 L-1230,1000 L-980,560 L-860,200Z'),'#474a92',()=>{x.fillStyle='#2f3070';x.fill(P('M300,40 L420,500 L200,900 L520,2800 L1600,2800 L1300,800 L900,0Z'));x.fillStyle='#5b5fae';x.fill(P('M-860,160 L-520,120 L-600,520 L-420,900 L-900,1300 L-1300,1100Z M-200,120 L60,200 L-80,620 L-300,420Z'));ln('M-420,160 L-340,520 L-460,980 M180,180 L120,560 L260,900 M620,160 L700,520',7,'#2b2a66')});
  sh(P('M-740,60 L-600,-20 Q0,-46 860,-20 L960,80 Q880,150 820,70 Q720,40 660,130 Q600,190 540,84 Q380,60 300,140 Q230,200 170,90 Q0,70 -90,150 Q-170,210 -230,96 Q-360,70 -430,130 Q-520,190 -560,92 Q-680,150 -740,60Z'),'#e8ecff',()=>{x.fillStyle='#b4bbec';x.fill(P('M-800,300 L1000,300 L1000,50 Q400,10 0,44 Q-400,20 -800,60Z'))});
  // characters on their own layer
  const so={third:cl(R*1.15),frown:R,smile:ss(7.65,7.95,tc),eyeL:0,eyeR:ss(7.4,7.55,tc),tilt:.05*ss(7.6,8,tc),flower:0,snakeNod:0,snakeBlink:(tc%2.6)<.1,sflower:tc>=5.75};
  if(t>=8.5){so.eyeL=0;so.eyeR=0}
  so.snakeNod=tc>5.7&&tc<6.2?Math.exp(-(tc-5.75)*6)*.3:0;if(tc>5.7&&tc<6.1)so.snakeBlink=true;
  if(t>=3.92){so.flower=1;const k=cl((t-3.92)/.26);so.fy=-420*(1-k*k);const z=t-4.18;so.fsq=z>0&&z<.4?1-.35*Math.exp(-z*9)*Math.cos(z*30):1}
  x=ox;x.setTransform(1,0,0,1,0,0);x.clearRect(0,0,W,H);x.setTransform(s,0,0,s,X(0),Y(0));shiva(tc,so);
  if(t>=4.8){const u=tc;
   const o={slump:ss(6.95,7.25,u)*(1-ss(8.0,8.2,u)),lean:kf(u,[[4.8,.5],[5.9,.2],[6.35,1],[6.9,1],[7.2,-.1],[8,-.1],[8.25,.7]]),look:kf(u,[[4.8,-1],[6.95,-1],[7.2,.8],[7.95,.8],[8.12,-1]]),lookY:kf(u,[[4.8,-.6],[6.95,-.6],[7.2,.7],[7.95,.7],[8.12,-.6]]),
    tilt:kf(u,[[4.8,-.06],[6.3,-.14],[6.9,-.14],[7.2,.16],[7.95,.16],[8.2,-.1]]),eye:kf(u,[[4.8,1],[6.95,1],[7.15,.42],[7.95,.42],[8.08,1.12],[8.4,1],[8.6,1],[8.75,0]]),brow:kf(u,[[4.8,.5],[6.3,1],[6.9,1],[7.15,-.2],[7.95,-.2],[8.1,1.2]]),mouth:kf(u,[[4.8,.9],[6,.9],[6.4,.3],[6.75,.05],[7.1,-.3],[7.95,-.3],[8.12,1]]),happy:1,bowl:u<6.15,hold:(u>5.0&&u<5.36),
    hand:kf(u,[[4.8,[-190,-420]],[5.05,[-120,-200]],[5.25,[-90,-230]],[5.38,[-215,-470]],[5.6,[-200,-380]],[5.95,[-120,-70]],[6.1,[-120,-80]],[6.25,[-225,-480]],[6.7,[-170,-200]],[7.1,[-110,-70]],[8,[-110,-70]],[8.2,[-50,-300]]]),
    elbow:kf(u,[[4.8,[-160,-300]],[5.2,[-150,-220]],[5.38,[-165,-320]],[5.9,[-150,-200]],[6.25,[-170,-330]],[6.7,[-150,-220]],[8,[-150,-190]],[8.2,[-135,-215]]]),
    farHand:kf(u,[[4.8,[120,-160]],[6.95,[120,-160]],[7.2,[74,-352]],[7.95,[74,-352]],[8.2,[44,-298]]]),farElbow:kf(u,[[4.8,[132,-236]],[6.95,[132,-236]],[7.2,[128,-236]],[7.95,[128,-236]],[8.2,[126,-215]]])};
   const jump=u>8.05&&u<8.35?Math.sin((u-8.05)/.3*Math.PI)*22:0;x.save();x.translate(500,50-jump);x.scale(1.24,1.24);parvati(u,o);x.restore()
   // thrown flower
   if(u>=5.36&&u<5.75){const k=(u-5.36)/.39;marigold(mix(235,-146,k),mix(-545,-856,k)-Math.sin(k*Math.PI)*190,k*9,1.05)}
  }
  // scatter from the emptied bowl, settling on lap and snow
  if(t>=6.22)for(let i=0;i<34;i++){const v=tc-6.22-rnd(i)*.1;if(v<0)continue;const tx=mix(-440,240,rnd(i+7)),T=.75+rnd(i+3)*.45,k=cl(v/T),lap=Math.abs(tx)<400?-70-rnd(i+5)*70:-4,yy=mix(-540,lap,k)-Math.sin(k*Math.PI)*(420+rnd(i+9)*330);
    if(i%3)at(mix(230,tx,k),yy,k*7+i,1,()=>sh(P('M-13,0 Q0,-15 15,0 Q0,12 -13,0Z'),i%2?'#ff9d1c':'#ffc94a',null,2.5));else marigold(mix(230,tx,k),yy,k*6+i,.62)}
  // grade characters
  x.setTransform(1,0,0,1,0,0);x.globalCompositeOperation='source-atop';
  const dk=t<2.2?mix(.86,.45,ss(.3,2.1,t)):t<4.8?.16:.1;x.fillStyle=`rgba(22,18,74,${dk*(1-R*.5)})`;x.fillRect(0,0,W,H);
  if(R>0){const fy=Y(-868);g=x.createRadialGradient(X(0),fy,10,X(0),fy,760);g.addColorStop(0,`rgba(255,130,40,${.55*R})`);g.addColorStop(1,`rgba(90,0,30,${.5*R})`);x.fillStyle=g;x.fillRect(0,0,W,H)}
  x.globalCompositeOperation='source-over';
  sx.globalCompositeOperation='copy';sx.drawImage(off,0,0);sx.globalCompositeOperation='source-in';sx.fillStyle=col('#ffeec2','#ffb04a',R);sx.fillRect(0,0,W,H);
  x=main;x.setTransform(1,0,0,1,0,0);const rw=t<2.2?3:4;x.save();x.shadowColor=col('#ffe2a0','#ff6a1a',R);x.shadowBlur=26;for(const[a,b]of[[-rw,-rw],[rw,-rw],[0,-rw*1.3]])x.drawImage(sil,a,b);x.restore();x.drawImage(off,0,0);
  // smoke when the eye is put out
  if(t>4.18&&t<4.8)for(let i=0;i<6;i++){const v=tc-4.18-i*.04;if(v>0){x.globalAlpha=.5*(1-v/.62);circ(X(Math.sin(v*9+i)*16),Y(-885-v*190-i*8),(12+v*50),'#e9e4f5')}}x.globalAlpha=1;
  // mist in front
  for(let i=0;i<7;i++){const k=t<2.2?1:1.15;cloud(((i*260+t*(t<2.2?70:34))%1800)-330,Math.max(Y(470),1700)+(i%3)*70,(1+rnd(i+4)*.5)*k,i%2?'#c7cbf4':'#a7ace6',R>0?.25:.72)}
  g=x.createLinearGradient(0,Math.max(Y(200),1420),0,Math.max(Y(200),1420)+420);const mc=hex('#a7ace6').map((v,i)=>Math.round(mix(v,[120,30,40][i],R)));g.addColorStop(0,`rgba(${mc},0)`);g.addColorStop(1,`rgba(${mc},.92)`);if(!(t>=2.2&&t<4.8)){x.fillStyle=g;x.fillRect(0,0,W,H)}
  // snow or embers
  for(let i=0;i<70;i++){const z=.5+rnd(i+77);if(R>.05){x.globalAlpha=R*.9;circ((rnd(i)*W+Math.sin(t*3+i)*40+W)%W,H-((rnd(i+11)*H+t*430*z)%H),2+z*4,i%2?'#ffb347':'#ff5a1f')}else{x.globalAlpha=.65;circ((rnd(i)*W+t*34*z+Math.sin(t+i)*22)%W,(rnd(i+11)*H+t*130*z)%H,1.5+z*3,'#fff')}}x.globalAlpha=1;
  // finish
  x.globalCompositeOperation='overlay';x.globalAlpha=.09;x.drawImage(nz,-(tc*7919%200),-(tc*6101%200),W+220,H+220);x.globalAlpha=1;x.globalCompositeOperation='source-over';
  g=x.createRadialGradient(540,960,620,540,960,1240);g.addColorStop(0,'rgba(8,4,34,0)');g.addColorStop(1,'rgba(8,4,34,.6)');x.fillStyle=g;x.fillRect(0,0,W,H);
  x.textAlign='center';
  if(t<2.2){x.globalAlpha=ss(.45,.95,t)*(1-ss(1.95,2.18,t));x.fillStyle='#ffe9b8';x.font='82px Y';x.shadowColor='#0c0b2e';x.shadowBlur=24;x.fillText('He who ends worlds',540,370);x.shadowBlur=0;x.globalAlpha=1}
  if(t>=8.9){const k=ss(8.95,9.3,t),pop=1+.12*Math.exp(-(t-8.95)*8);x.save();x.globalAlpha=k;x.translate(540,400);x.scale(pop,pop);x.shadowColor='#0c0b2e';x.shadowBlur=34;x.fillStyle='#ffd57e';x.font='250px YD';x.fillText('शिव',0,0);x.font='86px Y';x.fillStyle='#fff5dc';x.fillText('Shiva, the Destroyer',0,122);x.restore()}
  // cut flashes / fades
  const fl=(t>=2.2&&t<2.42)?1-(t-2.2)/.22:0;if(fl){x.fillStyle=`rgba(255,240,205,${fl*.8})`;x.fillRect(0,0,W,H)}
  const bk=1-ss(0,.45,t);if(bk>0){x.fillStyle=`rgba(6,4,24,${bk})`;x.fillRect(0,0,W,H)}
}
window.ready=Promise.all([document.fonts.load('80px Y','Shiva'),document.fonts.load('80px YD','शिव')]);
