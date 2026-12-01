// Deterministic frame engine: every component exposes update(t) and is fully
// re-evaluated per frame, so any frame renders identically in isolation.
const FPS = 30;
const E = {
  lin: x => x,
  out2: x => 1 - (1 - x) * (1 - x),
  out3: x => 1 - Math.pow(1 - x, 3),
  out5: x => 1 - Math.pow(1 - x, 5),
  in2: x => x * x,
  in3: x => x * x * x,
  io3: x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2,
  back: x => { const c1 = 1.55, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); },
  expo: x => x >= 1 ? 1 : 1 - Math.pow(2, -10 * x),
};
const cl = x => Math.max(0, Math.min(1, x));
const pr = (t, t0, d) => cl((t - t0) / d);
const L = (a, b, x) => a + (b - a) * x;
const K = (t, t0, d, a, b, e = 'out3') => L(a, b, E[e](pr(t, t0, d)));
const $ = s => document.querySelector(s);
const LAYERS = { back: $('#back'), front: $('#front') };
const DEFS = document.querySelector('#defs defs');
let _fid = 0;

function el(tag, cls, parent, html) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (html !== undefined) e.innerHTML = html;
  if (parent) parent.appendChild(e);
  return e;
}

// transform/opacity/blur setter. bx/by = directional motion blur (px), b = uniform blur.
function S(e, o) {
  const tr = [];
  if (o.persp) tr.push(`perspective(${o.persp}px)`);
  if (o.x || o.y || o.z) tr.push(`translate3d(${o.x || 0}px,${o.y || 0}px,${o.z || 0}px)`);
  if (o.rx) tr.push(`rotateX(${o.rx}deg)`);
  if (o.ry) tr.push(`rotateY(${o.ry}deg)`);
  if (o.r) tr.push(`rotate(${o.r}deg)`);
  if (o.s !== undefined || o.sx !== undefined || o.sy !== undefined) {
    const s = o.s === undefined ? 1 : o.s;
    tr.push(`scale(${s * (o.sx === undefined ? 1 : o.sx)},${s * (o.sy === undefined ? 1 : o.sy)})`);
  }
  e.style.transform = tr.join(' ');
  if (o.o !== undefined) e.style.opacity = Math.max(0, Math.min(1, o.o));
  const bx = Math.max(0, o.bx || 0) + Math.max(0, o.b || 0), by = Math.max(0, o.by || 0) + Math.max(0, o.b || 0);
  let f = '';
  if (bx > 0.3 || by > 0.3) {
    if (!e._fid) {
      e._fid = 'f' + (++_fid);
      const fl = document.createElementNS('http://www.w3.org/2000/svg', 'filter');
      fl.setAttribute('id', e._fid);
      fl.setAttribute('x', '-60%'); fl.setAttribute('y', '-60%');
      fl.setAttribute('width', '220%'); fl.setAttribute('height', '220%');
      fl.setAttribute('color-interpolation-filters', 'sRGB');
      const g = document.createElementNS('http://www.w3.org/2000/svg', 'feGaussianBlur');
      fl.appendChild(g); DEFS.appendChild(fl); e._blur = g;
    }
    e._blur.setAttribute('stdDeviation', `${bx.toFixed(2)} ${by.toFixed(2)}`);
    f = `url(#${e._fid})`;
  }
  if (o.extra) f += ' ' + o.extra;
  e.style.filter = f || 'none';
  if (o.clip !== undefined) e.style.clipPath = o.clip;
}
function vis(e, on) { e.classList.toggle('hide', !on); }

const COMPONENTS = [];
function add(c) { COMPONENTS.push(c); return c; }

// --- Caption stack (kinetic typography, Ref 2 style) -------------------------
// lines: [{txt, st:'sm'|'big'|'mid'|'serif', cls, at, from:'l'|'r'|'u'|'d'|'z', size, dx, dy}]
function Stack(cfg) {
  const root = el('div', 'stack', LAYERS[cfg.layer || 'front']);
  root.style.top = '0px';
  const lines = cfg.lines.map(l => {
    const d = el('div', `ln ${l.st} ${l.cls || ''}`, root);
    if (l.size) d.style.fontSize = l.size + 'px';
    const glow = l.st !== 'sm' && !cfg.noGlow;
    d.innerHTML = `<span class="sh">${l.txt}</span>${glow ? `<span class="gl">${l.txt}</span>` : ''}<span class="t">${l.txt}</span>`;
    return { ...l, d };
  });
  const c = {
    t0: cfg.t0, t1: cfg.t1,
    update(t) {
      const on = t >= cfg.t0 - 0.01 && t < cfg.t1 + 0.25;
      vis(root, on); if (!on) return;
      // gentle push over life (Ref 2)
      const life = pr(t, cfg.t0, cfg.t1 - cfg.t0);
      const push = 1 + 0.035 * E.lin(life);
      root.style.transform = `translateY(${cfg.y}px) translateY(-50%) translateX(${(cfg.x || 540) - 540}px) scale(${push})`;
      const outDir = cfg.out || 'l';
      lines.forEach((l, i) => {
        const a = l.at === undefined ? cfg.t0 : l.at;
        const dIn = l.dur || 0.2;
        const p = pr(t, a, dIn), e = E.out5(p);
        let x = 0, y = 0, s = 1, bx = 0, by = 0, b = 0, o = cl((t - a) / 0.07);
        const from = l.from || (i % 2 ? 'r' : 'l');
        const amp = l.st === 'big' ? 260 : 200;
        if (from === 'l') { x = -amp * (1 - e); bx = 38 * (1 - e); }
        if (from === 'r') { x = amp * (1 - e); bx = 38 * (1 - e); }
        if (from === 'u') { y = -120 * (1 - e); by = 30 * (1 - e); }
        if (from === 'd') { y = 120 * (1 - e); by = 30 * (1 - e); }
        if (from === 'z') { s = L(1.55, 1, e); b = 16 * (1 - e); }
        if (from === 'pop') { s = L(0.4, 1, E.back(p)); b = 10 * (1 - e); }
        // exit swipe
        const xo = pr(t, cfg.t1 + i * 0.018, 0.16), xe = E.in3(xo);
        if (xo > 0) {
          if (outDir === 'l') { x += -620 * xe; bx += 60 * xe; }
          if (outDir === 'r') { x += 620 * xe; bx += 60 * xe; }
          if (outDir === 'u') { y += -300 * xe; by += 50 * xe; }
          if (outDir === 'blur') { s *= 1 + 0.25 * xe; b += 20 * xe; }
          o *= 1 - cl(xo * 1.25);
        }
        if (t < a) o = 0;
        S(l.d, { x: x + (l.dx || 0), y: y + (l.dy || 0), s, bx, by, b, o });
      });
    }
  };
  return add(c);
}

// Full-screen scene container with enter/exit transitions
function Scene(cfg) {
  const root = el('div', 'abs', LAYERS[cfg.layer || 'front']);
  root.style.cssText = 'left:0;top:0;width:1080px;height:1920px;overflow:hidden';
  const c = {
    root, t0: cfg.t0, t1: cfg.t1,
    update(t) {
      const on = t >= cfg.t0 && t < cfg.t1 + (cfg.outDur || 0.18);
      vis(root, on); if (!on) return;
      const pin = pr(t, cfg.t0, cfg.inDur || 0.22), ein = E.out5(pin);
      const pout = pr(t, cfg.t1, cfg.outDur || 0.18), eout = E.in3(pout);
      const o = { x: 0, y: 0, s: 1, bx: 0, by: 0, b: 0, o: 1, clip: 'none' };
      switch (cfg.enter) {
        case 'right': o.x += 1080 * (1 - ein); o.bx += 70 * (1 - ein); break;
        case 'left': o.x -= 1080 * (1 - ein); o.bx += 70 * (1 - ein); break;
        case 'up': o.y += 1920 * (1 - ein); o.by += 70 * (1 - ein); break;
        case 'down': o.y -= 1920 * (1 - ein); o.by += 70 * (1 - ein); break;
        case 'zoom': o.s *= L(0.55, 1, ein); o.b += 22 * (1 - ein); o.o *= cl(pin * 3); break;
        case 'card': {
          const r = L(48, 0, ein), ix = L(18, 0, ein), iy = L(24, 0, ein);
          o.clip = `inset(${iy}% ${ix}% ${iy}% ${ix}% round ${r}px)`; o.s *= L(0.92, 1, ein); break;
        }
        case 'stripes': o.clip = 'none'; break;
      }
      switch (cfg.exit) {
        case 'left': o.x -= 1080 * eout; o.bx += 80 * eout; break;
        case 'right': o.x += 1080 * eout; o.bx += 80 * eout; break;
        case 'up': o.y -= 1920 * eout; o.by += 80 * eout; break;
        case 'down': o.y += 1920 * eout; o.by += 80 * eout; break;
        case 'zoom': o.s *= L(1, 2.4, eout); o.b += 30 * eout; o.o *= 1 - eout; break;
        case 'fade': o.o *= 1 - eout; break;
      }
      S(root, o);
      if (cfg.update) cfg.update(t, t - cfg.t0);
    }
  };
  return add(c);
}

// Stripe wipe (Ref 1 transition) - vertical bars sweeping in
function Stripes(cfg) {
  const root = el('div', 'abs', LAYERS.front);
  root.style.cssText = 'left:0;top:0;width:1080px;height:1920px;pointer-events:none;z-index:50';
  const n = 12, bars = [];
  for (let i = 0; i < n; i++) {
    const b = el('div', 'abs', root);
    b.style.cssText = `left:${i * 90}px;top:0;width:91px;height:1920px;background:${cfg.color || '#f7f8f3'};transform-origin:50% ${i % 2 ? 0 : 100}%`;
    bars.push(b);
  }
  return add({
    update(t) {
      const on = t >= cfg.t - 0.3 && t < cfg.t + 0.3;
      vis(root, on); if (!on) return;
      bars.forEach((b, i) => {
        const pi = pr(t, cfg.t - 0.22 + i * 0.012, 0.16);
        const po = pr(t, cfg.t + 0.0 + i * 0.012, 0.16);
        const sy = E.out3(pi) * (1 - E.in3(po));
        b.style.transformOrigin = `50% ${(po > 0 ? (i % 2 ? 100 : 0) : (i % 2 ? 0 : 100))}%`;
        b.style.transform = `scaleY(${sy})`;
      });
    }
  });
}

function render(t) {
  for (const c of COMPONENTS) c.update(t);
  return true;
}
window.render = render;
