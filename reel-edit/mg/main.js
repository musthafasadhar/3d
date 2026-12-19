import * as THREE from 'three';
const PASS = new URLSearchParams(location.search).get('pass') || 'g';
const RED = '#E3122B', CREAM = '#F4EDE1', YEL = '#FFE014', D = Math.PI / 180;
const W = 1080, H = 1920;
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const E = {
  outCubic: p => 1 - Math.pow(1 - p, 3), inCubic: p => p * p * p,
  inOut: p => p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2,
  outExpo: p => p >= 1 ? 1 : 1 - Math.pow(2, -10 * p),
  outBack: p => { const c = 1.6; return 1 + (c + 1) * Math.pow(p - 1, 3) + c * Math.pow(p - 1, 2); },
};
const lerp = (a, b, p) => a + (b - a) * p;
await document.fonts.load('100px Anton'); await document.fonts.load('100px Archivo'); await document.fonts.load('italic 100px Serif');

// ---------- text system ----------
const UI = document.getElementById('ui');
function el(cls, html, st = {}) { const d = document.createElement('div'); d.className = cls; d.innerHTML = html; Object.assign(d.style, st); UI.appendChild(d); return d; }
function anim(d, t, ti, to, o = {}) {
  const din = o.din ?? .3, dout = o.dout ?? .2;
  if (t < ti || t > to + dout) { d.style.display = 'none'; return false; }
  d.style.display = 'block';
  let a, b, s;
  const s0 = o.s0 ?? 1.16;
  if (t < ti + din) { const p = E.outCubic((t - ti) / din); a = p; b = (1 - p) * (o.blur ?? 24); s = lerp(s0, 1, p); }
  else if (t > to) { const p = E.inCubic((t - to) / dout); a = 1 - p; b = p * 16; s = 1 - .06 * p; }
  else { a = 1; b = 0; s = 1 + (o.drift ?? .012) * (t - ti - din); }
  d.style.opacity = a; d.style.filter = b > .05 ? `blur(${b.toFixed(2)}px)` : 'none';
  d.style.transform = `scale(${s.toFixed(4)})`;
  return true;
}
// two-tier title: small word(s) above, big condensed word below (reference layout)
function two(sm, big, ts, tb, te, o = {}) {
  const y = o.y ?? 250, c1 = o.c1 ?? RED, c2 = o.c2 ?? RED, bs = o.bs ?? 228;
  const a = el('tx sm sh', sm, { top: y + 'px', color: c1, fontSize: (o.ss ?? 74) + 'px' });
  const b = el('tx bg sh', big, { top: (y + (o.gap ?? 78)) + 'px', color: c2, fontSize: bs + 'px', textTransform: o.tt ?? 'uppercase' });
  let it = null; if (o.it) it = el('tx it sh', o.it[0], { top: (y + (o.gap ?? 78) + bs * 1.02) + 'px', color: o.it[2] ?? CREAM });
  return t => { let v = anim(a, t, ts, te, o); v = anim(b, t, tb, te, o) || v; if (it) v = anim(it, t, o.it[1], te, o) || v; return v; };
}

// ======================= TITLE PASS (over A-roll) =======================
if (PASS === 't') {
  const T = [
    two('Valentino', 'ROSSI', 3.25, 4.05, 5.55),
    two('in 2023', 'INDIA', 14.8, 13.95, 15.8),
    two('MotoGP weekend', '4 STAGES', 21.3, 21.95, 23.5),
    two('learn the', 'TRACK', 26.35, 26.6, 28.9),
    two('the fastest', 'LAP', 33.65, 34.05, 35.8),
    two('short race', 'FEWER LAPS', 43.6, 44.6, 45.25),
    two('Sunday', 'MAIN RACE', 49.3, 49.45, 51.7),
    two('the Formula 1', 'OF BIKES?', 56.4, 57.55, 58.75),
    two('it\u2019s', 'MotoGP', 58.8, 58.95, 60.4, { tt: 'none' }),
    two('follow', 'FOR MORE', 61.0, 61.2, 63.4, { c1: YEL, c2: YEL }),
  ];
  window.renderAt = t => { let v = false; for (const f of T) v = f(t) || v; return v; };
  window.ready = true;
} else {
// ======================= GRAPHICS PASS (3D B-roll) =======================
const glc = document.getElementById('gl'), out = document.getElementById('out'), octx = out.getContext('2d');
const R = new THREE.WebGLRenderer({ canvas: glc, antialias: true, preserveDrawingBuffer: true });
R.setPixelRatio(1); R.setSize(W, H, false);
const MAXA = R.capabilities.getMaxAnisotropy();
function cv(w, h, f) { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), c); return c; }
function tex(c, rep) { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = MAXA; if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep[0], rep[1]); } return t; }
function noise(x, w, h, base, amt) { const im = x.createImageData(w, h); for (let i = 0; i < w * h; i++) { const v = base + (Math.random() - .5) * amt; im.data[i * 4] = v; im.data[i * 4 + 1] = v; im.data[i * 4 + 2] = v + 2; im.data[i * 4 + 3] = 255; } x.putImageData(im, 0, 0); }
function gradBG(top, mid, bot, glow) { return tex(cv(16, 512, x => { const g = x.createLinearGradient(0, 0, 0, 512); g.addColorStop(0, top); g.addColorStop(.55, mid); g.addColorStop(1, bot); x.fillStyle = g; x.fillRect(0, 0, 16, 512); })); }
const asphaltC = cv(512, 512, (x) => { noise(x, 512, 512, 78, 30); });

// ---------------- TRACK scene (hook + finish line) ----------------
const trk = { s: new THREE.Scene(), c: new THREE.PerspectiveCamera(58, W / H, .1, 900) };
{
  const s = trk.s; s.background = gradBG('#0a0a0d', '#1e1717', '#4a2a22'); s.fog = new THREE.Fog(0x3a2620, 40, 300);
  s.add(new THREE.HemisphereLight(0xfff2e6, 0x2a2420, 1.8)); const dl = new THREE.DirectionalLight(0xffe2c8, 1.6); dl.position.set(-30, 40, -60); s.add(dl);
  const P = [[0, 0], [140, -170], [70, -420], [-170, -520], [-400, -360], [-330, -60], [-130, 90]].map(p => new THREE.Vector3(p[0], 0, p[1]));
  const curve = new THREE.CatmullRomCurve3(P, true, 'centripetal'); trk.curve = curve; trk.L = curve.getLength();
  const Wd = 7;
  function ribbon(o0, o1, y, vs, N = 1600) {
    const pos = [], uv = [], idx = [];
    for (let i = 0; i <= N; i++) { const u = i / N, p = curve.getPointAt(u % 1), tg = curve.getTangentAt(u % 1), sd = new THREE.Vector3(-tg.z, 0, tg.x).normalize();
      for (const [k, o] of [[0, o0], [1, o1]]) { pos.push(p.x + sd.x * o, y, p.z + sd.z * o); uv.push(k, u * trk.L / vs); }
      if (i < N) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals(); return g;
  }
  function wall(o, h, vs, N = 1600) {
    const pos = [], uv = [], idx = [];
    for (let i = 0; i <= N; i++) { const u = i / N, p = curve.getPointAt(u % 1), tg = curve.getTangentAt(u % 1), sd = new THREE.Vector3(-tg.z, 0, tg.x).normalize();
      for (const [k, y] of [[0, 0], [1, h]]) { pos.push(p.x + sd.x * o, y, p.z + sd.z * o); uv.push(u * trk.L / vs, k); }
      if (i < N) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals(); return g;
  }
  const roadC = cv(512, 512, x => { x.drawImage(asphaltC, 0, 0); x.fillStyle = '#e9e4da'; x.fillRect(14, 0, 10, 512); x.fillRect(488, 0, 10, 512); });
  const road = new THREE.Mesh(ribbon(-Wd, Wd, 0, 24), new THREE.MeshStandardMaterial({ map: tex(roadC), roughness: .82, metalness: .05, side: THREE.DoubleSide }));
  road.material.map.wrapT = THREE.RepeatWrapping; s.add(road);
  const kerbC = cv(64, 128, x => { x.fillStyle = '#d8101f'; x.fillRect(0, 0, 64, 64); x.fillStyle = '#efe9df'; x.fillRect(0, 64, 64, 64); });
  for (const [a, b] of [[-Wd - 1.8, -Wd], [Wd, Wd + 1.8]]) { const m = new THREE.Mesh(ribbon(a, b, .03, 4), new THREE.MeshStandardMaterial({ map: tex(kerbC), roughness: .6, side: THREE.DoubleSide })); m.material.map.wrapT = THREE.RepeatWrapping; s.add(m); }
  const fenceC = cv(256, 64, x => { x.fillStyle = '#16161a'; x.fillRect(0, 0, 256, 64); x.fillStyle = '#c8101c'; x.fillRect(0, 0, 128, 64); x.fillStyle = 'rgba(255,255,255,.85)'; x.fillRect(0, 50, 256, 4); });
  for (const o of [-Wd - 9, Wd + 9]) { const m = new THREE.Mesh(wall(o, 1.3, 10), new THREE.MeshStandardMaterial({ map: tex(fenceC), roughness: .9, side: THREE.DoubleSide })); m.material.map.wrapS = THREE.RepeatWrapping; s.add(m); }
  const gnd = new THREE.Mesh(new THREE.PlaneGeometry(4000, 4000), new THREE.MeshStandardMaterial({ color: 0x24252a, map: tex(cv(256, 256, x => noise(x, 256, 256, 150, 90)), [300, 300]), roughness: 1 }));
  gnd.rotation.x = -Math.PI / 2; gnd.position.y = -.02; s.add(gnd);
  // light poles for parallax / speed
  const poleG = new THREE.BoxGeometry(.18, 7, .18), headG = new THREE.BoxGeometry(1.6, .22, .5);
  const poleM = new THREE.MeshStandardMaterial({ color: 0x2b2b30, roughness: .7 }), headM = new THREE.MeshBasicMaterial({ color: 0xfff1dc });
  for (let d = 0; d < trk.L; d += 22) { const u = d / trk.L, p = curve.getPointAt(u), tg = curve.getTangentAt(u), sd = new THREE.Vector3(-tg.z, 0, tg.x).normalize();
    for (const sg of [-1, 1]) { const q = p.clone().addScaledVector(sd, sg * (Wd + 12)); const pl = new THREE.Mesh(poleG, poleM); pl.position.copy(q).setY(3.5); s.add(pl); const hd = new THREE.Mesh(headG, headM); hd.position.copy(q).setY(7).addScaledVector(sd, -sg * .6); hd.lookAt(hd.position.clone().add(sd)); s.add(hd); } }
  // finish line + gantry
  trk.uf = .62; const pf = curve.getPointAt(trk.uf), tf = curve.getTangentAt(trk.uf);
  const fin = new THREE.Group(); fin.position.copy(pf); fin.lookAt(pf.clone().add(tf)); s.add(fin);
  const chkC = cv(256, 64, x => { for (let i = 0; i < 16; i++) for (let j = 0; j < 4; j++) { x.fillStyle = (i + j) % 2 ? '#111' : '#f2eee6'; x.fillRect(i * 16, j * 16, 16, 16); } });
  const band = new THREE.Mesh(new THREE.PlaneGeometry(Wd * 2, 1.8), new THREE.MeshStandardMaterial({ map: tex(chkC), roughness: .7 })); band.rotation.x = -Math.PI / 2; band.position.y = .04; fin.add(band);
  const gm = new THREE.MeshStandardMaterial({ color: 0x1d1d22, roughness: .6 });
  for (const sg of [-1, 1]) { const p = new THREE.Mesh(new THREE.BoxGeometry(.6, 7, .6), gm); p.position.set(sg * (Wd + 1.5), 3.5, 0); fin.add(p); }
  const beam = new THREE.Mesh(new THREE.BoxGeometry(Wd * 2 + 3.6, 1.4, .5), [gm, gm, gm, gm, new THREE.MeshBasicMaterial({ map: tex(chkC) }), new THREE.MeshBasicMaterial({ map: tex(chkC) })]); beam.position.set(0, 6.6, 0); fin.add(beam);
}
function trackCam(u, h, look = .014) {
  const c = trk.c, cu = trk.curve, a = ((u % 1) + 1) % 1, b = (a + look) % 1;
  c.position.copy(cu.getPointAt(a)).setY(h); const tgt = cu.getPointAt(b).setY(h * .62); c.up.set(0, 1, 0); c.lookAt(tgt);
  const t1 = cu.getTangentAt(a), t2 = cu.getTangentAt((a + .02) % 1); const k = t1.x * t2.z - t1.z * t2.x; c.rotateZ(-k * 0.9);
}

// ---------------- GLOBE scene ----------------
const glb = { s: new THREE.Scene(), c: new THREE.PerspectiveCamera(30, W / H, .1, 100), g: new THREE.Group() };
{
  const s = glb.s; s.background = gradBG('#0b0b0e', '#0d0c0f', '#1a0f0f'); s.add(glb.g); glb.g.rotation.order = 'XYZ';
  s.add(new THREE.AmbientLight(0xffffff, .55)); const dl = new THREE.DirectionalLight(0xffeedd, 1.4); dl.position.set(-3, 3, 4); s.add(dl);
  const topo = await (await fetch('node_modules/world-atlas/countries-110m.json')).json();
  const fc = topojson.feature(topo, topo.objects.countries);
  const MW = 2048, MH = 1024; const mc = cv(MW, MH, () => {}); const mx = mc.getContext('2d', { willReadFrequently: true });
  const ids = {}; fc.features.forEach((f, i) => {
    ids[f.properties.name] = i + 1; mx.fillStyle = `rgb(${i + 1},0,0)`;
    const polys = f.geometry.type === 'Polygon' ? [f.geometry.coordinates] : f.geometry.coordinates;
    for (const off of [-MW, 0, MW]) { mx.beginPath(); for (const poly of polys) for (const ring of poly) { let pl = null; ring.forEach(([lo, la], k) => { if (pl !== null) { while (lo - pl > 180) lo -= 360; while (lo - pl < -180) lo += 360; } pl = lo; const X = (lo + 180) / 360 * MW + off, Y = (90 - la) / 180 * MH; k ? mx.lineTo(X, Y) : mx.moveTo(X, Y); }); mx.closePath(); } mx.fill('evenodd'); }
  });
  const md = mx.getImageData(0, 0, MW, MH).data;
  const N = 120000, pos = [], cid = [], ga = Math.PI * (3 - Math.sqrt(5));
  for (let i = 0; i < N; i++) { const y = 1 - 2 * (i + .5) / N, r = Math.sqrt(1 - y * y), th = i * ga, x = Math.cos(th) * r, z = Math.sin(th) * r;
    const la = Math.asin(y) / D, lo = Math.atan2(x, z) / D; const px = Math.min(MW - 1, ((lo + 180) / 360 * MW) | 0), py = Math.min(MH - 1, ((90 - la) / 180 * MH) | 0), o = (py * MW + px) * 4;
    if (md[o + 3] > 120) { pos.push(x * 1.002, y * 1.002, z * 1.002); cid.push(md[o]); } }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  const col = new Float32Array(pos.length); geo.setAttribute('color', new THREE.BufferAttribute(col, 3)); glb.cid = cid; glb.col = col; glb.geo = geo; glb.ids = ids;
  const dot = tex(cv(64, 64, x => { x.fillStyle = '#fff'; x.beginPath(); x.arc(32, 32, 28, 0, 7); x.fill(); }));
  glb.pm = new THREE.PointsMaterial({ size: .042, map: dot, vertexColors: true, alphaTest: .5, sizeAttenuation: true });
  glb.g.add(new THREE.Points(geo, glb.pm));
  glb.g.add(new THREE.Mesh(new THREE.SphereGeometry(.996, 96, 64), new THREE.MeshStandardMaterial({ color: 0x1b1b21, roughness: 1 })));
  // thin orbit ring for depth
  const ring = new THREE.Mesh(new THREE.TorusGeometry(1.28, .0016, 8, 256), new THREE.MeshBasicMaterial({ color: 0x5a3a36 })); ring.rotation.x = 1.25; ring.rotation.y = .25; glb.orbit = ring; s.add(ring);
  glb.pins = {};
}
function ll(lon, lat, r = 1) { return new THREE.Vector3(Math.cos(lat * D) * Math.sin(lon * D) * r, Math.sin(lat * D) * r, Math.cos(lat * D) * Math.cos(lon * D) * r); }
function pin(key, lon, lat, label, idx) {
  const g = new THREE.Group(), p = ll(lon, lat); g.position.copy(p); g.lookAt(p.clone().multiplyScalar(2));
  const m = new THREE.MeshBasicMaterial({ color: 0xE3122B });
  const stem = new THREE.Mesh(new THREE.CylinderGeometry(.0035, .0035, .16, 8), m); stem.rotation.x = Math.PI / 2; stem.position.z = .08; g.add(stem);
  const head = new THREE.Mesh(new THREE.SphereGeometry(.017, 24, 16), m); head.position.z = .16; g.add(head);
  const rm = new THREE.MeshBasicMaterial({ color: 0xE3122B, transparent: true, side: THREE.DoubleSide, depthWrite: false });
  const ring = new THREE.Mesh(new THREE.RingGeometry(.018, .024, 48), rm); ring.position.z = .003; g.add(ring);
  glb.g.add(g); const lb = el('lbl', (idx ? `<b>${idx}</b>` : '') + label);
  glb.pins[key] = { g, head, ring, rm, lb };
}
pin('ITA', 12.5, 42.5, 'ITALY', '01'); pin('JPN', 138.5, 36.5, 'JAPAN', '02'); pin('MYS', 101.7, 3.5, 'MALAYSIA', '03'); pin('USA', -97.6, 30.1, 'USA', '04');
pin('IND', 77.53, 28.35, '', '');
const PIN_T = { ITA: 8.7, JPN: 9.7, MYS: 10.25, USA: 11.15, IND: 16.75 };
const CTRY = { ITA: 'Italy', JPN: 'Japan', MYS: 'Malaysia', USA: 'United States of America', IND: 'India' };
function globeColors(t, list) {
  const act = {}; for (const k of list) act[glb.ids[CTRY[k]]] = cl((t - PIN_T[k] + .1) / .35);
  const c = glb.col, cid = glb.cid;
  for (let i = 0; i < cid.length; i++) { const a = act[cid[i]] || 0; c[i * 3] = lerp(.905, .768, a); c[i * 3 + 1] = lerp(.846, .006, a); c[i * 3 + 2] = lerp(.753, .024, a); }
  glb.geo.attributes.color.needsUpdate = true;
}
function globePins(t, list, labels) {
  const cam = glb.c; cam.updateMatrixWorld(); glb.g.updateMatrixWorld(true);
  for (const [k, P] of Object.entries(glb.pins)) {
    const on = list.includes(k), p = on ? cl((t - PIN_T[k]) / .45) : 0;
    P.g.visible = p > 0; P.g.scale.setScalar(Math.max(.001, E.outBack(p)));
    const ph = ((t - PIN_T[k]) % 1.3) / 1.3; P.ring.scale.setScalar(1 + ph * 3.2); P.rm.opacity = p > 0 ? (1 - ph) * .9 : 0;
    const wp = new THREE.Vector3(); P.head.getWorldPosition(wp); const n = wp.clone().sub(glb.g.position).normalize(), vd = cam.position.clone().sub(wp).normalize(); const facing = n.dot(vd);
    if (labels && on && p > 0 && facing > .15) {
      const v = wp.clone().project(cam); const sx = (v.x + 1) / 2 * W, sy = (1 - v.y) / 2 * H;
      const lp = E.outCubic(cl((t - PIN_T[k] - .08) / .35)), fade = cl((facing - .15) / .25);
      Object.assign(P.lb.style, { display: 'block', left: (sx + 34) + 'px', top: (sy - 52) + 'px', opacity: lp * fade, filter: lp < 1 ? `blur(${(1 - lp) * 14}px)` : 'none', transform: `translateX(${(1 - lp) * -30}px)` });
    } else P.lb.style.display = 'none';
  }
}
const GKEY = [[6.3, -15, 22], [8.45, 12.5, 40], [9.5, 138.5, 34], [10.05, 101.7, 8], [10.95, 262.4, 35], [12.2, 250, 32]];
function globeRot(t) {
  let i = 0; while (i < GKEY.length - 2 && t > GKEY[i + 1][0]) i++;
  const a = GKEY[i], b = GKEY[i + 1], p = E.inOut(cl((t - a[0]) / (b[0] - a[0])));
  return [lerp(a[1], b[1], p), lerp(a[2], b[2], p)];
}

// ---------------- CARDS scene (4 stages) ----------------
const crd = { s: new THREE.Scene(), c: new THREE.PerspectiveCamera(32, W / H, .1, 50), cards: [] };
{
  crd.s.background = tex(cv(270, 480, x => { x.fillStyle = '#0c0c0e'; x.fillRect(0, 0, 270, 480); const g = x.createRadialGradient(135, 520, 10, 135, 520, 360); g.addColorStop(0, 'rgba(227,18,43,.30)'); g.addColorStop(1, 'rgba(227,18,43,0)'); x.fillStyle = g; x.fillRect(0, 0, 270, 480); }));
  const ST = [['01', 'PRACTICE', 'stage one', ''], ['02', 'QUALIFYING', 'stage two', ''], ['03', 'SPRINT RACE', 'stage three', 'SATURDAY'], ['04', 'GRAND PRIX', 'stage four', 'SUNDAY']];
  function rr(x, a, b, w, h, r) { x.beginPath(); x.moveTo(a + r, b); x.arcTo(a + w, b, a + w, b + h, r); x.arcTo(a + w, b + h, a, b + h, r); x.arcTo(a, b + h, a, b, r); x.arcTo(a, b, a + w, b, r); x.closePath(); }
  function face([n, ti, sub, day], showDay) {
    return tex(cv(720, 1000, x => {
      rr(x, 0, 0, 720, 1000, 54); x.save(); x.clip(); const g = x.createLinearGradient(0, 0, 0, 1000); g.addColorStop(0, '#222228'); g.addColorStop(1, '#121215'); x.fillStyle = g; x.fillRect(0, 0, 720, 1000);
      const im = x.getImageData(0, 0, 720, 1000); for (let i = 0; i < im.data.length; i += 4) { const v = (Math.random() - .5) * 10; im.data[i] += v; im.data[i + 1] += v; im.data[i + 2] += v; } x.putImageData(im, 0, 0); x.restore();
      rr(x, 1.5, 1.5, 717, 997, 53); x.strokeStyle = 'rgba(255,255,255,.10)'; x.lineWidth = 3; x.stroke();
      x.fillStyle = RED; x.font = '330px Anton'; x.textBaseline = 'alphabetic'; x.fillText(n, 52, 380);
      x.fillStyle = 'rgba(244,237,225,.55)'; x.font = 'italic 54px Serif'; x.fillText(sub, 58, 470);
      let fs = 132; x.font = fs + 'px Anton'; while (x.measureText(ti).width > 610) { fs -= 4; x.font = fs + 'px Anton'; }
      x.fillStyle = CREAM; x.fillText(ti, 54, 860);
      x.fillStyle = RED; x.fillRect(58, 900, 90, 10);
      if (showDay && day) { x.fillStyle = CREAM; x.font = '46px Archivo'; x.fillText(day, 172, 918); }
    }));
  }
  ST.forEach((d, i) => {
    const m = new THREE.MeshBasicMaterial({ map: face(d, false), transparent: true, side: THREE.DoubleSide });
    const mesh = new THREE.Mesh(new THREE.PlaneGeometry(.9, 1.25), m); crd.s.add(mesh);
    crd.cards.push({ mesh, m, f0: m.map, f1: d[3] ? face(d, true) : null });
  });
  crd.stack = i => ({ p: new THREE.Vector3(-.42 + i * .3, -.16 + i * .16, -i * .75), r: new THREE.Euler(-.06, .62, .04) });
}
const CARD_SEG = [[23.55, 0], [31.2, 1], [39.45, 2], [45.3, 3]];
const DAY_T = { 2: 41.5, 3: 48.55 };

// ---------------- GRID scene (qualifying) ----------------
const grd = { s: new THREE.Scene(), c: new THREE.PerspectiveCamera(45, W / H, .1, 400) };
{
  const s = grd.s; s.background = gradBG('#08080b', '#110e0f', '#1f1412'); s.fog = new THREE.Fog(0x141012, 12, 70);
  s.add(new THREE.HemisphereLight(0xfff2e6, 0x1a1a1a, 1.2)); const dl = new THREE.DirectionalLight(0xffe2c8, 1.3); dl.position.set(-10, 20, -20); s.add(dl);
  const gnd = new THREE.Mesh(new THREE.PlaneGeometry(26, 120), new THREE.MeshStandardMaterial({ map: tex(asphaltC, [3, 14]), roughness: .85 })); gnd.rotation.x = -Math.PI / 2; gnd.position.z = -20; s.add(gnd);
  const side = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), new THREE.MeshStandardMaterial({ color: 0x0f1012, roughness: 1 })); side.rotation.x = -Math.PI / 2; side.position.y = -.03; s.add(side);
  const slot = (r, j) => [-4.5 + j * 4.5, -12 + r * 7 + j * 1.6];
  const mk = cv(1024, 2048, x => {
    x.clearRect(0, 0, 1024, 2048); const P = (X, Z) => [(X + 8) * 64, (Z + 16) * 64];
    for (let r = 0; r < 4; r++) for (let j = 0; j < 3; j++) { const [X, Z] = slot(r, j), [a, b] = P(X, Z), n = r * 3 + j + 1;
      x.strokeStyle = 'rgba(240,236,228,.92)'; x.lineWidth = 9; x.beginPath(); x.moveTo(a - 52, b + 44); x.lineTo(a - 52, b); x.lineTo(a + 52, b); x.lineTo(a + 52, b + 44); x.stroke();
      x.fillStyle = 'rgba(240,236,228,.75)'; x.font = '74px Anton'; x.textAlign = 'center'; x.fillText(String(n), a, b + 120); }
    x.fillStyle = 'rgba(240,236,228,.9)'; x.fillRect(0, P(0, -14.2)[1], 1024, 10);
  });
  const marks = new THREE.Mesh(new THREE.PlaneGeometry(16, 32), new THREE.MeshStandardMaterial({ map: tex(mk), transparent: true, roughness: .7 })); marks.rotation.x = -Math.PI / 2; marks.position.y = .01; s.add(marks);
  const [hx, hz] = slot(0, 0);
  grd.hl = new THREE.Mesh(new THREE.PlaneGeometry(1.62, 2.6), new THREE.MeshBasicMaterial({ color: 0xE3122B, transparent: true, opacity: 0 })); grd.hl.rotation.x = -Math.PI / 2; grd.hl.position.set(hx, .005, hz + 1.3); s.add(grd.hl);
  grd.p1 = new THREE.Vector3(hx, 0, hz + 1);
}

// ---------------- text for graphics scenes ----------------
const GT = [
  two('what is', 'MotoGP', 0.05, 0.12, 2.25, { y: 700, c1: CREAM, bs: 300, tt: 'none', gap: 84 }),
  two('raced across', 'THE WORLD', 6.75, 6.95, 11.85, { y: 200, c2: CREAM, bs: 200 }),
  two('Buddh International Circuit', 'GREATER NOIDA', 16.3, 17.15, 20.7, { y: 200, c2: CREAM, bs: 158, ss: 52, gap: 62, it: ['Uttar Pradesh \u00b7 India', 18.05] }),
  two('lap time decides', 'GRID POSITION', 35.95, 36.55, 38.3, { y: 220, c2: CREAM, bs: 176 }),
  two('first across', 'THE LINE', 53.3, 54.15, 55.95, { y: 260, c2: CREAM, bs: 240 }),
];
const G = [[0, 2.3, 'hook'], [6.55, 11.95, 'world'], [15.85, 20.85, 'india'], [23.55, 26.35, 'card'], [31.2, 33.65, 'card'], [35.85, 38.45, 'grid'], [39.45, 42.35, 'card'], [45.3, 49.25, 'card'], [52.9, 56.1, 'finish']];
window.G = G;

function setup(t, kind, s0) {
  if (kind === 'hook') { const h = lerp(4.2, 1.05, E.outCubic(cl(t / 1.0))); trackCam(.03 + 58 * t / trk.L, h); return [trk.s, trk.c]; }
  if (kind === 'finish') { const v = 44; const h = lerp(2.6, 1.15, E.outCubic(cl((t - 52.8) / 1.2))); trackCam(trk.uf + v * (t - 54.2) / trk.L, h, .02); return [trk.s, trk.c]; }
  if (kind === 'world' || kind === 'india') {
    const c = glb.c; let lon, lat, z, gy;
    if (kind === 'world') { [lon, lat] = globeRot(t); z = lerp(9.2, 7.5, E.outCubic(cl((t - 6.4) / 1.1))); gy = -.27; globeColors(t, ['ITA', 'JPN', 'MYS', 'USA']); glb.pm.size = .042; }
    else { lon = 78.5 + (t - 15.8) * 1.2; lat = 24 + (t - 15.8) * .4; const p = E.inOut(cl((t - 15.9) / 1.35)); z = lerp(7.6, 3.05, p); gy = lerp(-.27, -.12, p); globeColors(t, ['IND']); glb.pm.size = lerp(.042, .016, p); }
    glb.g.rotation.set(lat * D, -lon * D, 0); glb.g.position.y = gy; glb.orbit.position.y = gy; glb.orbit.rotation.z = t * .08;
    c.position.set(0, 0, z); c.lookAt(0, gy * .35, 0);
    globePins(t, kind === 'world' ? ['ITA', 'JPN', 'MYS', 'USA'] : ['IND'], kind === 'world');
    return [glb.s, c];
  }
  if (kind === 'card') {
    const seg = CARD_SEG.find(c => Math.abs(c[0] - s0) < .01), k = seg[1], st = seg[0], c = crd.c;
    c.position.set(0, 0, lerp(5.0, 4.3, E.outCubic(cl((t - st + .15) / .9))) - (t - st) * .05); c.lookAt(0, 0, 0);
    const p = E.outExpo(cl((t - st - .12) / .75));
    crd.cards.forEach((cd, i) => {
      const S = crd.stack(i); let pos = S.p.clone(), r = S.r.clone();
      if (i === k) { pos.lerp(new THREE.Vector3(0, -.02, 1.0), p); r.set(lerp(S.r.x, 0, p), lerp(S.r.y, 0, p) + .05 * Math.sin((t - st) * 1.1) * p, lerp(S.r.z, 0, p)); }
      cd.mesh.position.copy(pos); cd.mesh.rotation.copy(r);
      const dim = i === k ? 1 : (i < k ? .32 : .55); cd.m.color.setScalar(dim);
      if (cd.f1) cd.m.map = (DAY_T[i] && t >= DAY_T[i] && i === k) ? cd.f1 : cd.f0;
    });
    return [crd.s, c];
  }
  if (kind === 'grid') {
    const p = E.inOut(cl((t - 35.7) / 2.8)), c = grd.c;
    c.position.set(lerp(3.5, grd.p1.x + .6, p), lerp(6.5, 3.1, p), lerp(14, grd.p1.z + 5.2, p));
    c.lookAt(lerp(0, grd.p1.x, p), 0, lerp(-6, grd.p1.z, p));
    grd.hl.material.opacity = .85 * E.outCubic(cl((t - 36.7) / .4));
    return [grd.s, c];
  }
}
const SUB = 4, SHUT = 1 / 60;
window.renderAt = t => {
  for (const l of document.querySelectorAll('.lbl')) l.style.display = 'none';
  const seg = G.find(g => t >= g[0] - .16 && t <= g[1] + .16); if (!seg) return false;
  octx.globalAlpha = 1; octx.clearRect(0, 0, W, H);
  for (let i = 0; i < SUB; i++) { const ts = t + (i / (SUB - 1) - .5) * SHUT; const [s, c] = setup(ts, seg[2], seg[0]); R.render(s, c); octx.globalAlpha = 1 / (i + 1); octx.drawImage(glc, 0, 0); }
  setup(t, seg[2], seg[0]);
  for (const f of GT) f(t);
  return true;
};
window.ready = true;
}
