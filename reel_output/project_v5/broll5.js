// ===== v4 retention layer: B-roll cutaways over every cut, MG scenes, hook, progress bar, punch-ins =====
const BR4 = window.BR4.br;
const CARD = { x: 40, y: 980, w: 1000, h: 620 };
function buildBR4() {
  const root = document.getElementById('B');
  BR4.forEach((b, i) => {
    b.prev = BR4.find(x => Math.abs(x.t1 - b.t0) < .05) || ((Math.abs(b.t0 - T(25.33)) < .05 || Math.abs(b.t0 - T(32.46)) < .05) ? {} : undefined);
    b.next = BR4.find(x => Math.abs(x.t0 - b.t1) < .05);
    const e = $(`<div class="br4"><div class="bbg"><img></div><div class="bshade"></div>
      <div class="bcard"><img class="bimg"><div class="bcs"></div><i class="cn tl"></i><i class="cn tr"></i><i class="cn bl"></i><i class="cn br2"></i></div>
      <div class="blab"><span class="dot"></span><span>${b.label}</span></div></div>`);
    if (b.k === 'c4') e.insertAdjacentHTML('beforeend', `<div class="bpin"><div class="pr"></div><div class="pr"></div><div class="pd"></div><div class="pl">${ic('pin', 32, 2.2)}<span>Hyderabad</span></div></div>`);
    root.appendChild(e); b.el = e; b.card = e.querySelector('.bcard'); b.img = e.querySelector('.bimg'); b.bg = e.querySelector('.bbg img'); b.lab = e.querySelector('.blab'); b.pin = e.querySelector('.bpin');
  });
}
async function srcBR4(t) {
  const ps = [];
  for (const b of BR4) {
    const on = t >= b.t0 - .001 && t <= b.t1 + .001; b.el.style.display = on ? '' : 'none'; if (!on) continue;
    const n = Math.min(b.n, Math.max(1, Math.floor((t - b.t0) * 30) + 1)); const src = `../v4/fr/${b.k}/${String(n).padStart(5, '0')}.jpg`;
    if (b.img.getAttribute('src') !== src) { b.img.src = src; b.bg.src = src; ps.push(b.img.decode().catch(() => {}), b.bg.decode().catch(() => {})); }
  }
  await Promise.all(ps);
}
function updBR4(t) {
  let anyFull = false;
  for (const b of BR4) {
    if (t < b.t0 - .001 || t > b.t1 + .001) continue;
    anyFull = anyFull || (t > b.t0 + (b.prev ? -.01 : .2) && t < b.t1 - (b.next ? -.01 : .2));
    const e = eOut(prog(t, b.t0, b.t0 + .28)), x = eIn(prog(t, b.t1 - .2, b.t1)), p = prog(t, b.t0, b.t1);
    const inX = b.prev ? (1 - e) * 1150 : 0, outX = b.next ? -x * 1150 : 0;
    b.el.style.opacity = ((b.prev ? 1 : e) * (b.next ? 1 : 1 - x)).toFixed(3);
    setT(b.card, { x: inX + outX, s: b.prev ? 1 : lerp(1.16, 1, e) * (b.next ? 1 : 1 + .06 * x), b: (1 - e) * 16 + x * 12 });
    const kb = lerp(1.04, 1.15, eIO(p)); b.img.style.transform = `scale(${kb.toFixed(4)})`;
    const gr = b.grade === 'storm' ? 'saturate(.6) contrast(1.15) brightness(.82)' : 'contrast(1.07) saturate(1.15)';
    b.img.style.filter = gr; b.bg.style.filter = `blur(44px) brightness(.5) saturate(1.3)`; b.bg.style.transform = `scale(${(1.25 + .06 * p).toFixed(4)})`;
    const q = eBack(prog(t, b.t0 + .1, b.t0 + .45)); setT(b.lab, { x: (1 - clamp(q)) * -60 + outX * .6, s: clamp(lerp(.8, 1, q), 0, 1.1), o: prog(t, b.t0 + .1, b.t0 + .2) * (b.next ? 1 : 1 - x), b: (1 - clamp(q)) * 8 });
    if (b.pin) { // track Hyderabad on the earth clip (clip-native px)
      const n = (t - b.t0) * 30, nx = 422 + 50 * (n * 25 / 30) / 30, ny = 477 - 2 * (n * 25 / 30) / 30;
      const sc = Math.max(CARD.w / 1280, CARD.h / 720) * kb, px = CARD.w / 2 + (nx - 640) * sc, py = CARD.h / 2 + (ny - 360) * sc;
      b.pin.style.left = (CARD.x + px) + 'px'; b.pin.style.top = (CARD.y + py) + 'px'; b.pin.style.opacity = prog(t, b.t0 + .1, b.t0 + .18) * (1 - x);
      b.pin.querySelectorAll('.pr').forEach((r, k) => { const ph = ((t - b.t0) * 1.7 + k * .5) % 1; r.style.transform = `translate(-50%,-50%) scale(${.3 + ph * 2.3})`; r.style.opacity = (1 - ph) * .9; });
      b.pin.querySelector('.pd').style.transform = `translate(-50%,-50%) scale(${clamp(eBack(prog(t, b.t0 + .08, b.t0 + .35)), 0, 1.3)})`;
      b.pin.querySelector('.pl').style.transform = `translate(-50%,0) scale(${clamp(eBack(prog(t, b.t0 + .15, b.t0 + .5)), 0, 1.2)})`;
    }
  }
  return anyFull;
}
// ---- light-studio motion-graphics scenes
let MGA, MGB;
function buildMG4() {
  const m = document.getElementById('M');
  m.innerHTML = `
  <div id="mgA" class="mg"><div class="mgg"></div>
    <svg class="mgrings" width="1080" height="1920"><circle cx="540" cy="860" r="300"/><circle cx="540" cy="860" r="420"/><circle cx="540" cy="860" r="560"/></svg>
    <div style="position:absolute;left:0;top:640px;width:1080px;text-align:center">
      <div id="aEb" class="sm" style="font-size:44px;display:inline-block">all in one</div>
      <div id="aW" style="font-weight:800;font-size:250px;letter-spacing:-.055em;line-height:1;color:#111;margin-top:6px"></div>
      <div id="aLine" style="height:8px;width:0;background:#111;border-radius:6px;margin:18px auto 0"></div>
    </div>
    <div id="aPills" style="position:absolute;left:0;top:1110px;width:1080px;display:flex;flex-direction:column;align-items:center;gap:22px"></div>
    <div id="aLoc" class="glass" style="position:absolute;top:1480px;left:50%;height:80px;border-radius:999px;display:flex;align-items:center;gap:14px;padding:0 34px 0 10px;font-weight:700;font-size:34px;white-space:nowrap"><span style="width:60px;height:60px;border-radius:50%;background:#111;color:#fff;display:flex;align-items:center;justify-content:center">${ic('pin', 32, 2.2)}</span>Built in Hyderabad</div>
  </div>
  <div id="mgB" class="mg"><div class="mgg"></div>
    <svg width="1080" height="1920" style="position:absolute;left:0;top:0"><circle cx="540" cy="900" r="380" stroke="rgba(17,17,17,.08)" stroke-width="22" fill="none"/>
      <circle id="bRing" cx="540" cy="900" r="380" stroke="#111" stroke-width="22" fill="none" stroke-linecap="round" stroke-dasharray="2388" stroke-dashoffset="2388" transform="rotate(-90 540 900)"/></svg>
    <div style="position:absolute;left:0;top:640px;width:1080px;text-align:center">
      <div id="bEb" class="glass" style="display:inline-flex;align-items:center;gap:12px;height:76px;border-radius:999px;padding:0 30px 0 10px;font-weight:800;font-size:32px;letter-spacing:.06em"><span style="width:58px;height:58px;border-radius:50%;background:#111;color:#fff;display:flex;align-items:center;justify-content:center;font-size:22px">FY</span>FY25 REVENUE</div>
      <div id="bNum" style="font-weight:800;font-size:300px;letter-spacing:-.06em;line-height:1;color:#111;margin-top:10px">₹8</div>
      <div id="bCr" style="font-weight:800;font-size:110px;letter-spacing:-.04em;line-height:1;color:#111;margin-top:-6px">Crore</div>
      <div id="bRev" class="sm" style="font-size:44px;margin-top:20px;display:inline-block">revenue reported</div>
    </div>
  </div>`;
  const w = m.querySelector('#aW'); MGA = { el: m.querySelector('#mgA'), L: 'Kheyti'.split('').map(c => { const s = document.createElement('span'); s.textContent = c; s.style.display = 'inline-block'; w.appendChild(s); return s; }) };
  MGA.P = ['Affordable greenhouses', 'Farming guidance', 'Finance access'].map(tx => { const p = $(`<div class="glass" style="display:flex;align-items:center;gap:18px;height:92px;border-radius:999px;padding:0 38px 0 14px;font-weight:700;font-size:40px"><span style="width:64px;height:64px;border-radius:50%;background:#111;color:#fff;display:flex;align-items:center;justify-content:center">${ic('check', 34, 3)}</span>${tx}</div>`); m.querySelector('#aPills').appendChild(p); return p; });
  MGB = { el: m.querySelector('#mgB') };
}
function updMG4(t) {
  const A0 = T(22.75), A1 = T(25.33), B0 = T(30.05), B1 = T(32.46);
  const onA = t >= A0 && t <= A1; MGA.el.style.display = onA ? '' : 'none';
  if (onA) { const e = eOut(prog(t, A0, A0 + .35)), x = prog(t, A1 - .22, A1);
    MGA.el.style.clipPath = `circle(${(e * 130).toFixed(2)}% at 50% 45%)`; MGA.el.style.opacity = 1;
    MGA.el.style.transform = `translateX(${(-eIn(x) * 1150).toFixed(1)}px)`;   // whips out into the next B-roll
    MGA.el.querySelector('.mgrings').style.transform = `rotate(${t * 20}deg) scale(${1 + .03 * Math.sin(t * 2)})`;
    setT(MGA.el.querySelector('#aEb'), { y: (1 - eOut(prog(t, T(22.78), T(22.78) + .3))) * 20, o: eOut(prog(t, T(22.78), T(22.78) + .3)) });
    MGA.L.forEach((l, i) => { const t0 = T(23.52) + i * .05, p = prog(t, t0, t0 + .32); setT(l, { y: (1 - eOut(p)) * 120, o: eOut(prog(t, t0, t0 + .12)), b: (1 - eOut(p)) * 14, s: lerp(1.35, 1, eBack(p)) }); });
    MGA.el.querySelector('#aLine').style.width = (eOut(prog(t, T(23.9), T(23.9) + .4)) * 620) + 'px';
    MGA.P.forEach((p, i) => { const t0 = T(24.0) + i * .13, q = eBack(prog(t, t0, t0 + .38)); setT(p, { x: (1 - clamp(q)) * (i % 2 ? 160 : -160), s: clamp(lerp(.8, 1, q), 0, 1.1), o: prog(t, t0, t0 + .1), b: (1 - clamp(q)) * 10 }); });
    const lc = eBack(prog(t, T(24.5), T(24.5) + .4)), loc = MGA.el.querySelector('#aLoc'); loc.style.marginLeft = (-loc.offsetWidth / 2) + 'px'; setT(loc, { y: (1 - clamp(lc)) * 30, s: clamp(lerp(.8, 1, lc), 0, 1.1), o: prog(t, T(24.5), T(24.5) + .1) }); }
  const onB = t >= B0 && t <= B1; MGB.el.style.display = onB ? '' : 'none';
  if (onB) { const e = eOut(prog(t, B0, B0 + .32)), x = prog(t, B1 - .22, B1);
    MGB.el.style.clipPath = `inset(${((1 - e) * 50).toFixed(2)}% 0 ${((1 - e) * 50).toFixed(2)}% 0 round ${((1 - e) * 90).toFixed(0)}px)`; MGB.el.style.transform = `translateX(${(-eIn(x) * 1150).toFixed(1)}px)`;
    setT(MGB.el.querySelector('#bEb'), { s: clamp(lerp(.6, 1, eBack(prog(t, B0 + .05, B0 + .4))), 0, 1.12), o: prog(t, B0 + .05, B0 + .15) });
    const c0 = T(30.12), n = eOut5(prog(t, c0, c0 + .85)), num = MGB.el.querySelector('#bNum'); num.textContent = '₹' + Math.max(1, Math.round(n * 8));
    const pop = Math.sin(prog(t, c0 + .82, c0 + 1.1) * Math.PI); setT(num, { s: lerp(.7, 1, eOut(prog(t, c0 - .02, c0 + .35))) * (1 + pop * .08), o: eOut(prog(t, c0 - .02, c0 + .1)), b: (1 - eOut(prog(t, c0, c0 + .3))) * 14 });
    MGB.el.querySelector('#bRing').setAttribute('stroke-dashoffset', (2388 * (1 - eOut5(prog(t, c0, c0 + .9)))).toFixed(1));
    const cr = eOut(prog(t, c0 + .3, c0 + .6)); setT(MGB.el.querySelector('#bCr'), { y: (1 - cr) * 40, o: cr, b: (1 - cr) * 10 });
    const rv = eOut(prog(t, T(30.92), T(30.92) + .3)); setT(MGB.el.querySelector('#bRev'), { y: (1 - rv) * 20, o: rv }); }
  return (t > A0 + .3 && t < A1 - .25) || (t > B0 + .3 && t < B1 - .25);
}
// ---- hook pill + progress bar
let HOOK, PBAR;
function buildHook() {
  HOOK = $(`<div class="glass" style="position:absolute;left:90px;top:300px;width:900px;border-radius:34px;padding:26px 34px;text-align:center">
    <div style="font-weight:800;font-size:46px;letter-spacing:-.03em;line-height:1.1">One farming problem → <span style="background:#111;color:#fff;padding:0 14px;border-radius:12px">₹8 Crore</span></div>
    <div class="sm" style="font-size:32px;margin-top:12px;color:#4a4443">stay till the end — there’s a business idea for you</div></div>`);
  document.getElementById('H').appendChild(HOOK);
  PBAR = $(`<div style="position:absolute;left:0;top:0;height:9px;width:0;background:#111;border-radius:0 6px 6px 0"></div>`); document.getElementById('H').appendChild(PBAR);
}
function updHook(t, total) {
  const e = eBack(prog(t, 0, .45)), x = eIn(prog(t, 2.2, 2.5)); HOOK.style.display = t < 2.5 ? '' : 'none';
  setT(HOOK, { y: (1 - clamp(e)) * -50 - x * 30, s: clamp(lerp(.85, 1, e), 0, 1.06), o: clamp(e * 2) * (1 - x), b: x * 10 });
  PBAR.style.width = (clamp(t / (total - .5)) * 1080).toFixed(1) + 'px';
}
// ---- punch-ins on the speaker (output-time keyword hits)
const PUNCH4 = [[6.62, .10, true], [9.64, .07], [12.02, .08], [13.6, .05], [15.5, .07], [19.3, .05], [20.92, .05], [21.8, .05], [28.1, .07], [37.08, .07], [38.82, .05]];
function punch(t) { let s = 1, sx = 0; for (const [o, a, shake] of PUNCH4) { const k = T(o); const up = eOut(prog(t, k - .02, k + .12)), dn = eIO(prog(t, k + .55, k + .9)); s += a * up * (1 - dn); if (shake && t > k && t < k + .45) { const d = 1 - prog(t, k, k + .45); sx = Math.sin(t * 90) * 12 * d; } } return [s, sx]; }
