// ================= B-ROLL + MOTION GRAPHICS (v2) =================
// mode 'full' = cutaway (speaker hidden), 'head' = floating card above speaker
const BR = [
  { i: 0, t0: .85, t1: 2.42, mode: 'full', eb: 'Months of hard work', kb: [1.04, 1.14], fx: [0, -20] },
  { i: 1, t0: 2.42, t1: 3.95, mode: 'head', eb: 'Growing the crop', kb: [1.02, 1.10], progress: true },
  { i: 2, t0: 3.95, t1: 5.5, mode: 'full', eb: 'One heavy rain', kb: [1.05, 1.16], grade: 'storm', fx: [0, 10] },
  { i: 3, t0: 5.5, t1: 7.25, mode: 'full', eb: 'The entire crop', kb: [1.1, 1.02], grade: 'storm', stamp: ['Crop lost', 6.62] },
  { i: 4, t0: 7.45, t1: 9.52, mode: 'head', eb: 'The protection', kb: [1.04, 1.12], icon: 'sprout' },
  { i: 5, t0: 12.68, t1: 13.58, mode: 'full', eb: 'Hyderabad, India', kb: [1.0, 1.32], pin: true, grade: 'space' },
  { i: 6, t0: 17.5, t1: 18.72, mode: 'head', eb: 'For small farmers', kb: [1.03, 1.10], icon: 'users' },
  { i: 7, t0: 18.72, t1: 20.32, mode: 'head', chip: 'Affordable greenhouses', num: '01', kb: [1.06, 1.14] },
  { i: 8, t0: 20.32, t1: 21.77, mode: 'head', chip: 'Farming guidance', num: '02', kb: [1.04, 1.12] },
  { i: 9, t0: 21.77, t1: 22.82, mode: 'head', chip: 'Finance access', num: '03', kb: [1.05, 1.13] },
  { i: 10, t0: 25.42, t1: 27.87, mode: 'head', eb: 'Greenhouse systems for farmers', kb: [1.03, 1.12], icon: 'check' },
  { i: 11, t0: 32.5, t1: 33.87, mode: 'full', eb: 'Our villages', kb: [1.04, 1.14], fx: [-20, 0] },
  { i: 12, t0: 33.87, t1: 36.0, mode: 'full', eb: 'Farm equipment', kb: [1.12, 1.03], icon: 'tractor' },
  { i: 14, t0: 27.87, t1: 30.05, mode: 'head', eb: 'FY25', kb: [1.03, 1.12], icon: 'trend' },
  { i: 13, t0: 39.62, t1: 41.75, mode: 'full', eb: 'The opportunity', kb: [1.05, 1.16], icon: 'trend', fx: [20, 0] },
];
const MG1 = [22.78, 25.36], MG2 = [30.05, 32.45];
const brSrc = (b, t) => { const n = Math.max(1, Math.floor((t - b.t0) * 30) + 1); return `../broll/fr/b${b.i}/${String(n).padStart(5, '0')}.jpg`; };
const brAt = t => BR.filter(b => t >= b.t0 - .001 && t <= b.t1 + .001);
const fullActive = t => BR.some(b => b.mode === 'full' && t >= b.t0 && t <= b.t1);
const mgActive = t => (t >= MG1[0] && t <= MG1[1]) || (t >= MG2[0] && t <= MG2[1]);

function buildBroll() {
  const root = document.getElementById('broll');
  for (const b of BR) {
    const prev = BR.find(x => Math.abs(x.t1 - b.t0) < .06 && x.mode === b.mode); const next = BR.find(x => Math.abs(x.t0 - b.t1) < .06 && x.mode === b.mode);
    b.adjIn = !!prev; b.adjOut = !!next;
    const el = $(`<div class="br ${b.mode}"></div>`);
    if (b.mode === 'full') {
      el.innerHTML = `<div class="brBg"><img></div><div class="brShade"></div>
        <div class="brCard"><img class="brImg"><div class="brCardShade"></div>
          <i class="cn tl"></i><i class="cn tr"></i><i class="cn bl"></i><i class="cn br2"></i></div>
        <div class="brEb">${b.icon ? `<span class="ic" style="width:46px;height:46px;background:rgba(255,255,255,.16);color:#fff">${svgI(b.icon, 26, 2)}</span>` : '<span class="dot"></span>'}<span>${b.eb}</span></div>`;
    } else {
      el.innerHTML = `<div class="brCard"><img class="brImg"><div class="brCardShade"></div></div>
        ${b.eb ? `<div class="brEb">${b.icon ? `<span class="ic" style="width:46px;height:46px;background:var(--g);color:#fff">${svgI(b.icon, 26, 2.2)}</span>` : '<span class="dot"></span>'}<span>${b.eb}</span></div>` : ''}
        ${b.chip ? `<div class="brChip"><span class="ic" style="width:66px;height:66px;background:var(--g);color:#fff"><svg width="38" height="38" viewBox="0 0 24 24" style="fill:none;stroke:currentColor;stroke-width:2.8;stroke-linecap:round;stroke-linejoin:round"><path d="M20 6 9 17l-5-5" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/></svg></span><span>${b.chip}</span><em>${b.num}</em></div>` : ''}
        ${b.progress ? `<div class="brProg"><div class="brProgFill"></div><div class="brProgLab"><span>Sowing</span><span>Growing</span><span>Harvest</span></div></div>` : ''}`;
    }
    if (b.stamp) el.insertAdjacentHTML('beforeend', `<div class="brStamp">${b.stamp[0]}</div>`);
    if (b.pin) el.insertAdjacentHTML('beforeend', `<div class="brPin"><div class="pinRing"></div><div class="pinRing r2"></div><div class="pinDot"></div><div class="pinLab"><span class="ic" style="width:56px;height:56px;background:var(--g);color:#fff">${svgI('pin', 32, 2.2)}</span>Hyderabad</div></div>`);
    root.appendChild(el);
    b.el = el; b.card = el.querySelector('.brCard'); b.img = el.querySelector('.brImg'); b.bg = el.querySelector('.brBg img');
    b.ebEl = el.querySelector('.brEb'); b.chipEl = el.querySelector('.brChip'); b.prog = el.querySelector('.brProgFill'); b.stampEl = el.querySelector('.brStamp'); b.pinEl = el.querySelector('.brPin');
  }
}
async function setBrollSrc(t) {
  const ps = [];
  for (const b of BR) {
    const on = t >= b.t0 - .001 && t <= b.t1 + .001; b.el.style.display = on ? '' : 'none'; if (!on) continue;
    const src = brSrc(b, t);
    if (b.img.getAttribute('src') !== src) { b.img.src = src; ps.push(b.img.decode().catch(() => {})); if (b.bg) { b.bg.src = src; ps.push(b.bg.decode().catch(() => {})); } }
  }
  await Promise.all(ps);
}
function updBroll(t) {
  for (const b of BR) {
    if (t < b.t0 - .001 || t > b.t1 + .001) continue;
    const din = b.mode === 'full' ? .26 : .34, dout = .2;
    const e = eOut(prog(t, b.t0, b.t0 + din)), x = eIn(prog(t, b.t1 - dout, b.t1));
    const p = prog(t, b.t0, b.t1);
    const kb = lerp(b.kb[0], b.kb[1], eIO(p)); const [fx, fy] = b.fx || [0, 0];
    b.img.style.transform = `scale(${kb.toFixed(4)}) translate(${(fx * p).toFixed(2)}px,${(fy * p).toFixed(2)}px)`;
    const grade = b.grade === 'storm' ? 'saturate(.62) contrast(1.16) brightness(.82)' : b.grade === 'space' ? 'contrast(1.08) saturate(1.1)' : 'contrast(1.07) saturate(1.14) brightness(1.02)';
    b.img.style.filter = grade;
    if (b.mode === 'full') {
      // layer fade, card push-in; adjacent full shots whip sideways
      const inX = b.adjIn ? (1 - e) * 1100 : 0, outX = b.adjOut ? -x * 1100 : 0;
      const layerO = (b.adjIn ? 1 : e) * (b.adjOut ? 1 : 1 - x);
      b.el.style.opacity = layerO.toFixed(3);
      setT(b.card, { x: inX + outX, s: b.adjIn ? 1 : lerp(1.14, 1, e), b: (b.adjIn ? (1 - e) * 16 : (1 - e) * 18) + (b.adjOut ? x * 16 : x * 8), r: 0 });
      b.bg.style.filter = `blur(42px) brightness(.52) saturate(1.35) ${b.grade === 'storm' ? 'hue-rotate(10deg)' : ''}`;
      b.bg.style.transform = `scale(${(1.25 + .05 * p).toFixed(4)})`;
      if (b.ebEl) { const q = eOut(prog(t, b.t0 + .12, b.t0 + .45)); setT(b.ebEl, { x: (1 - q) * -40 + outX * .6, o: q * (1 - (b.adjOut ? 0 : x)), b: (1 - q) * 8 }); }
    } else {
      const inX = b.adjIn ? (1 - e) * 160 : 0, outX = b.adjOut ? -x * 160 : 0;
      setT(b.card, { x: inX + outX, y: b.adjIn ? 0 : (1 - e) * -34 - x * 20, s: (b.adjIn ? lerp(.94, 1, e) : lerp(.84, 1, e)) * (1 - .06 * x), r: b.adjIn ? 0 : lerp(-3, 0, e), o: e * (1 - x), b: (1 - e) * 14 + x * 10 });
      if (b.ebEl) { const q = eBack(prog(t, b.t0 + .16, b.t0 + .5)); setT(b.ebEl, { y: (1 - clamp(q)) * 30, s: clamp(lerp(.7, 1, q), 0, 1.15), o: prog(t, b.t0 + .16, b.t0 + .26) * (1 - x), b: x * 8 }); }
      if (b.chipEl) {
        const q = eBack(prog(t, b.t0 + .05, b.t0 + .42)); setT(b.chipEl, { x: (1 - clamp(q)) * 120 + outX * .8, s: clamp(lerp(.8, 1, q), 0, 1.12), o: prog(t, b.t0 + .05, b.t0 + .15) * (1 - x), b: (1 - clamp(q)) * 10 });
        b.chipEl.querySelector('path').setAttribute('stroke-dashoffset', (1 - eOut(prog(t, b.t0 + .3, b.t0 + .6))).toFixed(3));
      }
      if (b.prog) { b.prog.style.width = (eIO(prog(t, b.t0 + .2, b.t1 - .1)) * 100).toFixed(2) + '%'; }
    }
    if (b.stampEl) { const s0 = b.stamp[1]; const q = eOut(prog(t, s0, s0 + .22)); setT(b.stampEl, { s: lerp(2.4, 1, q), r: -7, o: eOut(prog(t, s0, s0 + .08)), b: (1 - q) * 12 });
      if (t >= s0 && t < s0 + .45) { const k = 1 - prog(t, s0 + .08, s0 + .45); b.card.style.transform += ` translate(${(Math.sin(t * 90) * 14 * k).toFixed(1)}px,${(Math.cos(t * 77) * 8 * k).toFixed(1)}px)`; }
      if (t >= s0) b.img.style.filter += ` saturate(${lerp(1, .35, eOut(prog(t, s0, s0 + .4)))})`; }
    if (b.pinEl) { // pin tracks India in the earth clip (native px -> card px)
      const n = (t - b.t0) * 30, nx = 422 + 50 * (n * 25 / 30) / 30, ny = 477 - 2 * (n * 25 / 30) / 30; // clip-native coordinates
      const cw = 1000, ch = 620, sc = Math.max(cw / 1280, ch / 720) * kb; // object-fit cover + ken burns (centered)
      const px = cw / 2 + (nx - 640) * sc, py = ch / 2 + (ny - 360) * sc;
      const q = eBack(prog(t, b.t0 + .12, b.t0 + .45));
      b.pinEl.style.left = (40 + px) + 'px'; b.pinEl.style.top = (500 + py) + 'px';
      b.pinEl.style.opacity = prog(t, b.t0 + .12, b.t0 + .2) * (1 - x); b.pinEl.querySelector('.pinLab').style.transform = `translate(-50%,0) scale(${clamp(q, 0, 1.2)})`;
      b.pinEl.querySelectorAll('.pinRing').forEach((r, k) => { const ph = ((t - b.t0) * 1.6 + k * .5) % 1; r.style.transform = `translate(-50%,-50%) scale(${.3 + ph * 2.2})`; r.style.opacity = (1 - ph) * .9; });
      b.pinEl.querySelector('.pinDot').style.transform = `translate(-50%,-50%) scale(${clamp(eBack(prog(t, b.t0 + .1, b.t0 + .35)), 0, 1.3)})`;
    }
  }
  // video hidden behind full cutaways for clean compositing
  document.getElementById('vid').style.visibility = (BR.some(b => b.mode === 'full' && t >= b.t0 + .3 && t <= b.t1 - .25) || (t > MG1[0] + .4 && t < MG1[1] - .3) || (t > MG2[0] + .4 && t < MG2[1] - .3)) ? 'hidden' : 'visible';
  // light leak sweep on full-cut entries
  const lk = document.getElementById('leak'); let lo = 0, lx = 0;
  for (const b of BR) if (b.mode === 'full' && !b.adjIn) { const p = prog(t, b.t0 - .05, b.t0 + .45); if (p > 0 && p < 1) { lo = Math.sin(p * Math.PI) * .55; lx = lerp(-600, 900, p); } }
  for (const m of [MG1, MG2]) { const p = prog(t, m[0] - .05, m[0] + .45); if (p > 0 && p < 1) { lo = Math.sin(p * Math.PI) * .45; lx = lerp(-600, 900, p); } }
  lk.style.opacity = lo.toFixed(3); lk.style.transform = `translateX(${lx.toFixed(1)}px) rotate(18deg)`;
}

// ---------- MG1: Kheyti title scene ----------
function buildMG() {
  const mg = document.getElementById('mg');
  mg.innerHTML = `
  <div id="mg1" class="mgScene" style="background:radial-gradient(ellipse 90% 70% at 50% 42%,#1d6a50 0%,#0e4b38 55%,#0a3528 100%)">
    <div class="mgGrid"></div>
    <div id="m1Star" style="position:absolute;left:540px;top:820px;width:1300px;height:1300px;margin:-650px 0 0 -650px;opacity:.07">${starSvg(1300, '#fbfbfa')}</div>
    <div id="m1Rays" style="position:absolute;left:50%;top:820px;width:2200px;height:2200px;margin:-1100px 0 0 -1100px;background:repeating-conic-gradient(from 0deg,rgba(229,184,63,.07) 0deg 6deg,rgba(0,0,0,0) 6deg 18deg);border-radius:50%;-webkit-mask:radial-gradient(circle,#000 0%,transparent 60%);mask:radial-gradient(circle,#000 0%,transparent 60%)"></div>
    <div style="position:absolute;left:0;top:500px;width:1080px;text-align:center">
      <div id="m1Eb" class="mgEb"><span class="dot" style="background:#e5b83f"></span>All in one</div>
      <div id="m1Word" style="font-family:'News';font-style:italic;font-weight:600;font-size:250px;line-height:1.05;color:#fbfbfa;letter-spacing:-.03em;margin-top:24px;text-shadow:0 20px 60px rgba(0,0,0,.35)"></div>
      <svg id="m1Sw" width="640" height="40" viewBox="0 0 400 34" preserveAspectRatio="none" style="display:block;margin:-6px auto 0;overflow:visible"><path d="M4 22 C 90 8, 250 6, 396 14" stroke="#e5b83f" stroke-width="7" fill="none" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/></svg>
    </div>
    <div id="m1Pills" style="position:absolute;left:0;top:1010px;width:1080px;display:flex;flex-direction:column;align-items:center;gap:20px"></div>
    <div id="m1Loc" class="mgEb" style="position:absolute;left:0;width:1080px;top:1480px;text-align:center;display:flex;justify-content:center;align-items:center;gap:14px"><span class="ic" style="width:52px;height:52px;background:#e5b83f;color:#0e4b38">${svgI('pin', 30, 2.2)}</span>Built in Hyderabad</div>
    <div id="m1S1" style="position:absolute;left:150px;top:470px">${starSvg(60, '#e5b83f')}</div>
    <div id="m1S2" style="position:absolute;left:880px;top:880px">${starSvg(40, '#a3c585')}</div>
    <div id="m1S3" style="position:absolute;left:860px;top:430px">${starSvg(30, '#fbfbfa')}</div>
  </div>
  <div id="mg2" class="mgScene" style="background:radial-gradient(ellipse 90% 70% at 50% 45%,#fbfbfa 0%,#f2f7f4 55%,#e2ece6 100%)">
    <div class="mgGrid light"></div>
    <div id="m2Rings" style="position:absolute;left:540px;top:900px"></div>
    <div style="position:absolute;left:0;top:520px;width:1080px;text-align:center">
      <div id="m2Eb" style="display:inline-flex;align-items:center;gap:14px;padding:16px 34px 16px 16px;border-radius:999px;background:#0e4b38;color:#fbfbfa;font-weight:800;font-size:34px;letter-spacing:.12em"><span class="ic" style="width:56px;height:56px;background:#e5b83f;color:#0e4b38">${svgI('trend', 32, 2.4)}</span>FY25</div>
      <div style="display:flex;justify-content:center;align-items:flex-end;gap:18px;margin-top:40px">
        <div id="m2Num" style="font-family:'News';font-weight:600;font-size:430px;line-height:.82;color:#0e4b38;letter-spacing:-.04em">₹8</div>
      </div>
      <div id="m2Cr" style="font-family:'News';font-style:italic;font-weight:500;font-size:170px;line-height:1;color:#5f7f3a;margin-top:10px">Crore</div>
      <svg id="m2Sw" width="560" height="40" viewBox="0 0 400 34" preserveAspectRatio="none" style="display:block;margin:6px auto 0;overflow:visible"><path d="M4 22 C 90 8, 250 6, 396 14" stroke="#e5b83f" stroke-width="7" fill="none" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/></svg>
      <div id="m2Rev" style="margin-top:34px;font-weight:800;font-size:46px;color:#14241e;letter-spacing:.01em">revenue reported</div>
    </div>
    <div id="m2Stars"></div>
  </div>`;
  const w = mg.querySelector('#m1Word'); S.m1L = 'Kheyti'.split('').map(c => { const s = document.createElement('span'); s.textContent = c; s.style.display = 'inline-block'; w.appendChild(s); return s; });
  const pills = mg.querySelector('#m1Pills');
  S.m1P = ['Affordable greenhouses', 'Farming guidance', 'Finance access'].map((tx, i) => { const p = $(`<div class="mgPill"><span class="ic" style="width:58px;height:58px;background:#e5b83f;color:#0e4b38">${svgI('check', 32, 2.8)}</span>${tx}</div>`); pills.appendChild(p); return p; });
  const rings = mg.querySelector('#m2Rings'); S.m2R = [0, 1, 2, 3].map(k => { const r = $(`<div style="position:absolute;left:0;top:0;width:900px;height:900px;margin:-450px 0 0 -450px;border-radius:50%;border:3px solid rgba(14,75,56,.14)"></div>`); rings.appendChild(r); return r; });
  const st = mg.querySelector('#m2Stars'); S.m2S = [[140, 600, 64, '#e5b83f'], [900, 560, 42, '#5f7f3a'], [880, 1330, 56, '#e5b83f'], [170, 1300, 36, '#5f7f3a'], [960, 960, 26, '#e5b83f'], [90, 960, 24, '#e5b83f']].map(([x, y, s, c]) => { const e = $(`<div style="position:absolute;left:${x}px;top:${y}px">${starSvg(s, c)}</div>`); st.appendChild(e); return e; });
  S.mg1 = mg.querySelector('#mg1'); S.mg2 = mg.querySelector('#mg2');
}
function updMG(t) {
  // MG1
  const on1 = t >= MG1[0] && t <= MG1[1]; S.mg1.style.display = on1 ? '' : 'none';
  if (on1) {
    const e = eOut(prog(t, MG1[0], MG1[0] + .38)), x = eIn(prog(t, MG1[1] - .22, MG1[1]));
    S.mg1.style.clipPath = `circle(${(e * 140).toFixed(2)}% at 50% 45%)`; S.mg1.style.opacity = (1 - x).toFixed(3);
    S.mg1.style.transform = `scale(${(1 + .04 * x).toFixed(4)})`;
    S.mg1.querySelector('#m1Star').style.transform = `rotate(${(t * 12).toFixed(2)}deg) scale(${(1 + .05 * Math.sin(t)).toFixed(3)})`;
    S.mg1.querySelector('#m1Rays').style.transform = `rotate(${(-t * 8).toFixed(2)}deg)`;
    const eb = eOut(prog(t, MG1[0] + .1, MG1[0] + .4)); setT(S.mg1.querySelector('#m1Eb'), { y: (1 - eb) * 30, o: eb, b: (1 - eb) * 8 });
    S.m1L.forEach((l, i) => { const t0 = 23.52 + i * .055; const p = prog(t, t0, t0 + .34); setT(l, { y: (1 - eOut(p)) * 90, o: eOut(prog(t, t0, t0 + .14)), b: (1 - eOut(p)) * 14, s: lerp(1.3, 1, eOut(p)) }); });
    S.mg1.querySelector('#m1Word').style.transform = `scale(${(1 + .03 * prog(t, 23.9, MG1[1])).toFixed(4)})`;
    S.mg1.querySelector('#m1Sw path').setAttribute('stroke-dashoffset', (1 - eOut(prog(t, 23.85, 24.3))).toFixed(3));
    S.m1P.forEach((p, i) => { const t0 = 23.95 + i * .14; const q = eBack(prog(t, t0, t0 + .36)); setT(p, { x: (1 - clamp(q)) * (i % 2 ? 140 : -140), s: clamp(lerp(.8, 1, q), 0, 1.1), o: prog(t, t0, t0 + .12), b: (1 - clamp(q)) * 10 }); });
    const lc = eOut(prog(t, 24.45, 24.75)); setT(S.mg1.querySelector('#m1Loc'), { y: (1 - lc) * 30, o: lc });
    ['#m1S1', '#m1S2', '#m1S3'].forEach((id, i) => { const t0 = 23.7 + i * .12; const q = eBack(prog(t, t0, t0 + .4)); S.mg1.querySelector(id).style.transform = `scale(${(clamp(q, 0, 1.3) * (1 + .14 * Math.sin(t * 4 + i * 2))).toFixed(3)}) rotate(${(t * 40 + i * 25).toFixed(1)}deg)`; });
  }
  // MG2
  const on2 = t >= MG2[0] && t <= MG2[1]; S.mg2.style.display = on2 ? '' : 'none';
  if (on2) {
    const e = eOut(prog(t, MG2[0], MG2[0] + .34)), x = eIn(prog(t, MG2[1] - .22, MG2[1]));
    S.mg2.style.clipPath = `inset(${((1 - e) * 50).toFixed(2)}% 0 ${((1 - e) * 50).toFixed(2)}% 0 round ${((1 - e) * 80).toFixed(1)}px)`; S.mg2.style.opacity = (1 - x).toFixed(3);
    const eb = eBack(prog(t, MG2[0] + .08, MG2[0] + .4)); setT(S.mg2.querySelector('#m2Eb'), { s: clamp(lerp(.6, 1, eb), 0, 1.15), o: prog(t, MG2[0] + .08, MG2[0] + .18) });
    const n = eOut5(prog(t, 30.12, 30.95)); const num = S.mg2.querySelector('#m2Num'); num.textContent = '₹' + Math.max(1, Math.round(n * 8));
    const pop = Math.sin(prog(t, 30.92, 31.22) * Math.PI); setT(num, { s: lerp(.7, 1, eOut(prog(t, 30.1, 30.45))) * (1 + pop * .07), o: eOut(prog(t, 30.08, 30.2)), b: (1 - eOut(prog(t, 30.1, 30.4))) * 14 });
    const cr = eOut(prog(t, 30.35, 30.7)); setT(S.mg2.querySelector('#m2Cr'), { y: (1 - cr) * 50, o: cr, b: (1 - cr) * 10 });
    S.mg2.querySelector('#m2Sw path').setAttribute('stroke-dashoffset', (1 - eOut(prog(t, 30.75, 31.2))).toFixed(3));
    const rv = eOut(prog(t, 31.0, 31.35)); setT(S.mg2.querySelector('#m2Rev'), { y: (1 - rv) * 30, o: rv, b: (1 - rv) * 8 });
    S.m2R.forEach((r, k) => { const ph = ((t - 30.9) * .7 + k * .25); const v = ph < 0 ? 0 : ph % 1; r.style.transform = `scale(${(.25 + v * 1.4).toFixed(3)})`; r.style.opacity = t < 30.9 ? 0 : ((1 - v) * .9).toFixed(3); });
    S.m2S.forEach((s, i) => { const t0 = 30.95 + i * .07; const q = eBack(prog(t, t0, t0 + .4)); s.style.transform = `scale(${(clamp(q, 0, 1.3) * (1 + .15 * Math.sin(t * 4 + i * 2))).toFixed(3)}) rotate(${(t * 40 + i * 30).toFixed(1)}deg)`; s.style.opacity = prog(t, t0, t0 + .1); });
  }
}
