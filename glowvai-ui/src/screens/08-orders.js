// Orders, live tracking, returns & support — IDs 105–119
const L = require('../lib');
const { icon, statusBar, homeInd, packshot, P, photo, char, blob, bottomNav, topBar, viewCart, rupee, starFill, avatar, productCard } = L;

/* ------------------------------------------------------------ map helper */
// One stylised Vijayawada map (390 wide). Pins are HTML overlays so we can use the icon set.
const ROUTE = [[92, 318], [166, 296], [159, 172], [300, 172], [300, 128]];
function routeLen(pts) { let d = 0; for (let i = 1; i < pts.length; i++) d += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); return d; }
function pointAt(t) {
  const total = routeLen(ROUTE); let target = total * t;
  for (let i = 1; i < ROUTE.length; i++) {
    const [x0, y0] = ROUTE[i - 1], [x1, y1] = ROUTE[i]; const seg = Math.hypot(x1 - x0, y1 - y0);
    if (target <= seg) { const f = target / seg; return { x: x0 + (x1 - x0) * f, y: y0 + (y1 - y0) * f, i }; }
    target -= seg;
  }
  const last = ROUTE[ROUTE.length - 1]; return { x: last[0], y: last[1], i: ROUTE.length - 1 };
}
const pts = (a) => a.map((p) => p.join(',')).join(' ');

function mapView(o = {}) {
  const h = o.h || 430;
  const t = o.t; // rider progress 0..1 (undefined = no rider)
  let routeSvg = '';
  if (o.mode === 'plan') {
    routeSvg = `<polyline points="${pts(ROUTE)}" fill="none" stroke="#fff" stroke-width="9" stroke-linejoin="round" stroke-linecap="round"/>
      <polyline points="${pts(ROUTE)}" fill="none" stroke="#0050FF" stroke-width="4" stroke-dasharray="2 8" stroke-linejoin="round" stroke-linecap="round" opacity=".75"/>`;
  } else if (t !== undefined) {
    const p = pointAt(t);
    const done = [...ROUTE.slice(0, p.i), [p.x, p.y]];
    const ahead = [[p.x, p.y], ...ROUTE.slice(p.i)];
    routeSvg = `<polyline points="${pts(done)}" fill="none" stroke="#fff" stroke-width="9" stroke-linejoin="round" stroke-linecap="round"/>
      <polyline points="${pts(done)}" fill="none" stroke="#9AA9C7" stroke-width="4.5" stroke-linejoin="round" stroke-linecap="round"/>
      <polyline points="${pts(ahead)}" fill="none" stroke="#fff" stroke-width="11" stroke-linejoin="round" stroke-linecap="round"/>
      <polyline points="${pts(ahead)}" fill="none" stroke="#0050FF" stroke-width="5.5" stroke-linejoin="round" stroke-linecap="round"/>`;
  }
  const blocks = [];
  for (let r = -2; r < 12; r++) for (let c = -2; c < 10; c++) {
    const x = c * 52 - 6 + (r % 2) * 8, y = r * 54 - 10;
    blocks.push(`<rect x="${x}" y="${y}" width="${40 + ((r * 7 + c * 3) % 9)}" height="${40 + ((r * 5 + c) % 8)}" rx="6" fill="#F4F6FA"/>`);
  }
  const trees = (cx, cy) => [[0, 0], [10, 6], [-8, 8], [4, 14], [16, -4]].map(([a, b]) => `<circle cx="${cx + a}" cy="${cy + b}" r="4" fill="#BFE3C7"/>`).join('');
  const svg = `<svg width="590" height="720" viewBox="-100 -100 590 720" style="position:absolute;left:-100px;top:-100px">
    <rect x="-100" y="-100" width="590" height="720" fill="#E8EDF5"/>
    ${blocks.join('')}
    <path d="M232 214 h70 a8 8 0 0 1 8 8 v40 a8 8 0 0 1 -8 8 h-70 a8 8 0 0 1 -8 -8 v-40 a8 8 0 0 1 8 -8z" fill="#D9EFDD"/>${trees(250, 236)}
    <path d="M20 380 h80 a10 10 0 0 1 10 10 v60 h-100 v-60 a10 10 0 0 1 10 -10z" fill="#D9EFDD"/>${trees(46, 408)}
    <path d="M-120 40 C -60 50, -40 80, -20 66 C 70 100, 150 52, 236 90 S 350 124, 410 92 S 480 80, 520 90" fill="none" stroke="#C9DEF6" stroke-width="26"/>
    <path d="M-120 40 C -60 50, -40 80, -20 66 C 70 100, 150 52, 236 90 S 350 124, 410 92 S 480 80, 520 90" fill="none" stroke="#B7D2F1" stroke-width="2" stroke-dasharray="6 8" opacity=".9"/>
    <g stroke="#DCE2EC" fill="none" stroke-linecap="round">
      <path d="M-100 172 H500 M300 -100 V620 M-100 238 H210 M230 360 H500 M60 130 V620 M240 120 V300 M-100 430 H500 M-40 -100 V620 M420 -100 V620 M-100 520 H500" stroke-width="10"/>
      <path d="M-100 352 L500 232" stroke-width="18"/><path d="M142 -100 L182 620" stroke-width="18"/>
    </g>
    <g stroke="#fff" fill="none" stroke-linecap="round">
      <path d="M-100 172 H500 M300 -100 V620 M-100 238 H210 M230 360 H500 M60 130 V620 M240 120 V300 M-100 430 H500 M-40 -100 V620 M420 -100 V620 M-100 520 H500" stroke-width="7"/>
      <path d="M-100 352 L500 232" stroke-width="14"/><path d="M142 -100 L182 620" stroke-width="14"/>
    </g>
    <path d="M-100 352 L500 232" stroke="#FFE8A3" stroke-width="2" opacity=".8"/>
    <g font-family="Plus Jakarta Sans" font-weight="700" fill="#8A94A8" font-size="9" letter-spacing=".4">
      <text transform="translate(236 287) rotate(-11.3)">MG ROAD</text>
      <text transform="translate(177 410) rotate(86.6)">ELURU ROAD</text>
      <text x="196" y="167">VAMBAY COLONY RD</text>
      <text x="52" y="60" fill="#7FA3CF" font-style="italic">Eluru Canal</text>
      <text x="246" y="250" fill="#6FAA7C" font-size="8">Raghavaiah Park</text>
      <text x="14" y="228">Benz Circle</text>
    </g>
    ${routeSvg}
  </svg>`;
  const pin = (x, y, html) => `<div style="position:absolute;left:${x}px;top:${y}px;transform:translate(-50%,-50%)">${html}</div>`;
  const store = pin(ROUTE[0][0], ROUTE[0][1], `<div style="width:40px;height:40px;border-radius:14px;background:#fff;box-shadow:0 6px 14px -4px rgba(10,30,80,.35);display:flex;align-items:center;justify-content:center;border:2px solid #fff">${icon('store', 20, '#0050FF', 2.2)}</div>`);
  const home = pin(ROUTE[4][0], ROUTE[4][1] - 22, `<div class="col" style="align-items:center"><div style="height:30px;padding:0 10px 0 6px;border-radius:999px;background:#151A25;color:#fff;display:flex;align-items:center;gap:6px;font-size:12px;font-weight:800;box-shadow:0 8px 16px -6px rgba(0,0,0,.4)"><span style="width:20px;height:20px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center">${icon('house', 12, '#151A25', 2.6)}</span>Home</div><i style="width:2px;height:12px;background:#151A25"></i><i style="width:10px;height:5px;border-radius:50%;background:rgba(0,0,0,.25)"></i></div>`);
  let rider = '';
  if (t !== undefined && o.mode !== 'plan') {
    const p = pointAt(t);
    rider = pin(p.x, p.y, `<div style="position:relative;width:46px;height:46px"><i style="position:absolute;inset:-14px;border-radius:50%;background:rgba(0,80,255,.14)"></i><i style="position:absolute;inset:-5px;border-radius:50%;background:rgba(0,80,255,.2)"></i>
      <div style="position:absolute;inset:0;border-radius:50%;background:linear-gradient(160deg,#2F72FF,#0040E6);border:3px solid #fff;box-shadow:0 8px 18px -6px rgba(0,60,220,.7);display:flex;align-items:center;justify-content:center">${icon('bike', 22, '#fff', 2.2)}</div></div>`);
  }
  const v = o.view; // {z,cx,cy,tx,ty}
  const zoom = v ? `transform:translate(${v.tx - v.z * v.cx}px,${v.ty - v.z * v.cy}px) scale(${v.z});transform-origin:0 0;` : '';
  return `<div style="position:absolute;left:0;top:0;width:390px;height:${h}px;overflow:hidden">
    <div style="position:absolute;inset:0;${zoom}">${svg}${store}${home}${rider}${o.extra || ''}</div>
    <div style="position:absolute;left:0;right:0;top:0;height:120px;background:linear-gradient(180deg,rgba(232,237,245,.95),rgba(232,237,245,0))"></div>
  </div>`;
}

/* -------------------------------------------------------------- helpers */
const floatBtn = (ic, x, extra = '') => `<div style="position:absolute;top:56px;${x};height:42px;min-width:42px;padding:${extra ? '0 14px 0 12px' : '0'};border-radius:14px;background:#fff;box-shadow:0 6px 16px -6px rgba(10,30,80,.3);display:flex;align-items:center;justify-content:center;gap:6px;font-size:13.5px;font-weight:800;z-index:6">${icon(ic, 20, '#151A25', 2.2)}${extra}</div>`;

function stepper(active, o = {}) {
  const steps = o.steps || ['Confirmed', 'Packing', 'On the way', 'Delivered'];
  return `<div class="row" style="margin-top:${o.mt ?? 16}px;align-items:flex-start">
    ${steps.map((s, i) => {
      const done = i < active, on = i === active;
      const dot = done ? `<span style="width:22px;height:22px;border-radius:50%;background:#0050FF;display:flex;align-items:center;justify-content:center">${icon('check', 13, '#fff', 3.2)}</span>`
        : on ? `<span style="width:22px;height:22px;border-radius:50%;background:#fff;border:2px solid #0050FF;display:flex;align-items:center;justify-content:center;box-shadow:0 0 0 5px rgba(0,80,255,.12)"><i style="width:8px;height:8px;border-radius:50%;background:#0050FF"></i></span>`
          : `<span style="width:22px;height:22px;border-radius:50%;background:#EEF1F6;border:2px solid #E1E5EE"></span>`;
      const line = i < steps.length - 1 ? `<i style="position:absolute;left:calc(50% + 15px);right:calc(-50% + 15px);top:10px;height:3px;border-radius:2px;background:${done ? '#0050FF' : '#E6E9F0'}"></i>` : '';
      return `<div class="col" style="flex:1;align-items:center;position:relative">${line}${dot}<span style="font-size:11px;font-weight:${on ? 800 : 600};color:${done || on ? '#151A25' : '#9AA1B2'};margin-top:6px;white-space:nowrap">${s}</span></div>`;
    }).join('')}
  </div>`;
}

const thumb = (p, s = 46, r = 12) => `<div style="width:${s}px;height:${s}px;border-radius:${r}px;background:${p.tint};display:flex;align-items:flex-end;justify-content:center;overflow:hidden;flex:none;border:1px solid rgba(0,0,0,.03)">${packshot(p, s * .9)}</div>`;
const ctaBar = (inner, o = {}) => `<div style="position:absolute;left:0;right:0;bottom:0;z-index:40;background:#fff;border-top:1px solid #E6E9F0;padding:12px 16px 34px;${o.style || ''}">${inner}</div>${homeInd()}`;
const card = (inner, o = {}) => `<div style="margin:${o.m || '12px 16px 0'};background:#fff;border-radius:${o.r || 20}px;padding:${o.p || '16px'};${o.b === false ? '' : 'border:1px solid #E6E9F0;'}${o.style || ''}">${inner}</div>`;
const secLabel = (t, o = {}) => `<div class="f12 w8 muted" style="letter-spacing:.06em;margin:${o.m || '22px 16px 0'}">${t}</div>`;
const iconTile = (ic, bg = '#E9F0FF', c = '#0050FF', s = 40, r = 12) => `<span style="width:${s}px;height:${s}px;border-radius:${r}px;background:${bg};display:flex;align-items:center;justify-content:center;flex:none">${icon(ic, s * .48, c, 2.2)}</span>`;
const protectRow = (txt = 'Beauty Protect active', sub = '14-day skin satisfaction promise on every item') => `<div class="row gap10" style="padding:12px 14px;border-radius:16px;background:linear-gradient(90deg,#EEF4FF,#F5F8FF);border:1px solid #DCE7FF">${iconTile('shield-check', '#0050FF', '#fff', 34, 11)}<div style="flex:1;min-width:0"><div class="f13 w8">${txt}</div><div class="f11 w6" style="color:#4B5A7A;margin-top:1px">${sub}</div></div>${icon('chevron-right', 18, '#0050FF', 2.4)}</div>`;

const ORDER = [P.niacin, P.spf];
const PAST = [P.salicylic, P.ceramide, P.lipbalm];

/* ---------------------------------------------------- 105 store packing */
function s105() {
  return `${mapView({ h: 420, mode: 'plan', view: { z: .82, cx: 196, cy: 220, tx: 190, ty: 224 }, extra: `<div style="position:absolute;left:${ROUTE[0][0] + 26}px;top:${ROUTE[0][1] - 13}px;background:#fff;border-radius:10px;padding:5px 9px;font-size:11px;font-weight:800;box-shadow:0 6px 14px -6px rgba(10,30,80,.35);white-space:nowrap">Sri Durga Beauty Store</div>` })}
  <div style="position:absolute;top:0;left:0;right:0;z-index:6">${statusBar(false)}</div>
  ${floatBtn('arrow-left', 'left:16px')}${floatBtn('headphones', 'right:16px', 'Help')}
  <div style="position:absolute;left:0;right:0;top:330px;bottom:0;background:#F5F7FB;border-radius:28px 28px 0 0;box-shadow:0 -10px 30px -12px rgba(10,30,80,.25);overflow:hidden;z-index:8">
    <div style="position:relative;padding:18px 18px 18px;color:#fff;background:linear-gradient(160deg,#0040E6,#2F72FF);overflow:hidden">
      <div style="position:absolute;width:220px;height:220px;border-radius:50%;background:#8FDCFF;filter:blur(70px);opacity:.5;top:-120px;right:-40px"></div>
      <div class="row between" style="position:relative">
        <div><div class="row gap6"><span class="f12 w7" style="opacity:.85">Packing your order</span><span class="glass row gap4" style="height:20px;padding:0 7px;border-radius:999px;font-size:10px;font-weight:800">${icon('zap', 11, '#FFE15A', 2.8)}EXPRESS</span></div>
        <div class="w8 tnum" style="font-size:30px;letter-spacing:-.045em;line-height:1.15;margin-top:2px">Arriving in 12 mins</div>
        <div class="f12 w6" style="opacity:.85;margin-top:2px">Order #GV2907 · 2 items · ${rupee(1108)}</div></div>
      </div>
      <div style="margin:14px -2px 0;padding:12px 6px 10px;border-radius:18px;background:rgba(255,255,255,.96);color:#151A25">${stepper(1, { mt: 0 })}</div>
    </div>
    <div style="margin:14px 16px 0;background:#fff;border-radius:20px;border:1px solid #E6E9F0;padding:14px">
      <div class="row gap12">${iconTile('store', '#E9F0FF', '#0050FF', 44, 14)}
        <div style="flex:1;min-width:0"><div class="w8 f15">Sri Durga Beauty Store</div><div class="f12 muted w6 mt4">Partner store · Benz Circle · 1.8 km</div></div>
        <div class="iconbtn bg" style="width:40px;height:40px">${icon('phone', 18, '#0050FF', 2.2)}</div></div>
      <div class="row between f12 w7" style="margin-top:14px"><span>Packing 1 of 2 items</span><span class="blue">Sealed & quality-checked</span></div>
      <div class="progress" style="margin-top:8px"><i style="width:55%"></i></div>
      <div class="row gap10" style="margin-top:14px">${ORDER.map((p) => thumb(p, 48)).join('')}<div style="flex:1"></div><span class="row f13 w8 blue">View items${icon('chevron-right', 16, '#0050FF', 2.6)}</span></div>
    </div>
    <div style="margin:12px 16px 0">${protectRow()}</div>
    <div class="row gap10" style="margin:14px 18px 0">${icon('map-pin-house', 18, '#6B7385', 2.2)}<span class="f12 w6 muted ellipsis">Delivering to <b style="color:#151A25">Home</b> · A8 FF6, Vambay Colony A Block</span></div>
  </div>`;
}

/* ------------------------------------------------------- 106 on the way */
function riderCard(o = {}) {
  return `<div class="row gap12">
    <div style="position:relative">${avatar(photo('m-smile'), 52)}<span style="position:absolute;right:-4px;bottom:-2px;width:22px;height:22px;border-radius:50%;background:#0050FF;border:2px solid #fff;display:flex;align-items:center;justify-content:center">${icon('bike', 12, '#fff', 2.4)}</span></div>
    <div style="flex:1;min-width:0"><div class="w8 f16">Ravi Teja</div>
      <div class="row gap6 f12 w6 muted mt4"><span class="rating">${starFill(12)}<b style="color:#151A25">4.9</b></span>· 1,240 deliveries</div>
      <div class="f11 w7 mt4" style="color:#3A4152">Electric bike · <span class="tnum" style="background:#F1F3F8;border-radius:5px;padding:1px 5px">AP 16 EV 4821</span></div></div>
    <div class="row gap8">${o.chat !== false ? `<div class="iconbtn bg">${icon('message-circle', 19, '#151A25', 2.2)}</div>` : ''}<div class="iconbtn" style="background:#0050FF;box-shadow:var(--sh-blue)">${icon('phone', 18, '#fff', 2.3)}</div></div>
  </div>`;
}
function s106() {
  const p = pointAt(0.52);
  return `${mapView({ h: 470, t: 0.52, view: { z: .92, cx: 196, cy: 220, tx: 192, ty: 236 }, extra: `<div style="position:absolute;left:${p.x}px;top:${p.y - 70}px;transform:translateX(-50%);background:#151A25;color:#fff;border-radius:12px;padding:7px 11px;font-size:12px;font-weight:800;white-space:nowrap;box-shadow:0 10px 20px -8px rgba(0,0,0,.5)">6 mins away<i style="position:absolute;left:50%;bottom:-5px;width:10px;height:10px;background:#151A25;transform:translateX(-50%) rotate(45deg)"></i></div>` })}
  <div style="position:absolute;top:0;left:0;right:0;z-index:6">${statusBar(false)}</div>
  ${floatBtn('arrow-left', 'left:16px')}${floatBtn('share-2', 'right:16px', 'Share')}
  <div style="position:absolute;right:16px;top:330px;width:42px;height:42px;border-radius:14px;background:#fff;box-shadow:0 6px 16px -6px rgba(10,30,80,.3);display:flex;align-items:center;justify-content:center;z-index:6">${icon('locate-fixed', 20, '#0050FF', 2.2)}</div>
  <div style="position:absolute;left:0;right:0;top:388px;bottom:0;background:#fff;border-radius:28px 28px 0 0;box-shadow:0 -10px 30px -12px rgba(10,30,80,.25);z-index:8;padding:10px 16px 0">
    <div class="grab" style="width:40px;height:5px;border-radius:3px;background:#D9DEE8;margin:0 auto 12px"></div>
    <div class="row between"><div><div class="f12 w8 blue" style="letter-spacing:.06em">ON THE WAY</div><div class="w8 tnum" style="font-size:26px;letter-spacing:-.04em;margin-top:2px">Arriving by 7:58 PM</div></div>
      <div class="col center" style="width:62px;height:62px;border-radius:20px;background:#E9F0FF;gap:0"><span class="w8 f22 blue tnum" style="line-height:1">6</span><span class="f10 w8 blue">MINS</span></div></div>
    <div class="f12 muted w6" style="margin-top:2px">Picked up from Sri Durga Beauty Store at 7:46 PM</div>
    ${stepper(2, { mt: 14 })}
    <div style="margin-top:16px;padding:14px;border-radius:20px;background:#F5F7FB">${riderCard()}</div>
    <div class="row between" style="margin-top:16px"><span class="w8 f14">Delivery instructions</span><span class="f12 w8 blue">Add note</span></div>
    <div class="row gap8" style="margin-top:10px;flex-wrap:wrap">
      ${[['door-open', 'Leave at door', 1], ['bell-off', "Don't ring bell", 1], ['phone-call', 'Call on arrival', 0], ['dog', 'Pet at home', 0]].map(([i, t, on]) => `<span class="chip ${on ? 'on-blue' : ''}" style="height:34px;font-size:12px">${icon(i, 14, on ? '#0050FF' : '#3A4152', 2.2)}${t}</span>`).join('')}
    </div>
  </div>${homeInd()}`;
}

/* ------------------------------------------------------- 107 arriving */
function s107() {
  return `${mapView({ h: 420, t: 0.915, view: { z: 1.5, cx: 300, cy: 140, tx: 220, ty: 214 } })}
  <div style="position:absolute;top:0;left:0;right:0;z-index:6">${statusBar(false)}</div>
  ${floatBtn('arrow-left', 'left:16px')}${floatBtn('headphones', 'right:16px', 'Help')}
  <div style="position:absolute;left:0;right:0;top:340px;bottom:0;background:#F5F7FB;border-radius:28px 28px 0 0;box-shadow:0 -10px 30px -12px rgba(10,30,80,.25);z-index:8;overflow:hidden">
    <div style="padding:18px 16px 16px;background:#fff;border-bottom:1px solid #E6E9F0">
      <div class="row gap10"><span style="width:10px;height:10px;border-radius:50%;background:#0E9F6E;box-shadow:0 0 0 5px rgba(14,159,110,.18)"></span><span class="f12 w8" style="color:#0E9F6E;letter-spacing:.06em">ARRIVED · 7:57 PM</span></div>
      <div class="w8" style="font-size:26px;letter-spacing:-.04em;margin-top:6px">Ravi is at your gate</div>
      <div class="f13 muted w5 mt4">A8 FF6, Vambay Colony A Block · 1st floor</div>
    </div>
    <div style="margin:14px 16px 0;border-radius:22px;padding:16px;background:linear-gradient(150deg,#0A2B9C,#0050FF 65%,#3A86FF);color:#fff;position:relative;overflow:hidden;box-shadow:0 18px 36px -18px rgba(0,60,220,.7)">
      <div style="position:absolute;right:-50px;top:-60px;width:200px;height:200px;border-radius:50%;background:#7FD4FF;filter:blur(60px);opacity:.45"></div>
      <div class="row between" style="position:relative"><span class="f13 w7" style="opacity:.9">Delivery code</span><span class="glass row gap4" style="height:24px;padding:0 9px;border-radius:999px;font-size:11px;font-weight:800">${icon('lock', 12, '#fff', 2.4)}Keeps your order safe</span></div>
      <div class="row gap10" style="margin-top:12px;position:relative">${'4827'.split('').map((d) => `<div style="flex:1;height:64px;border-radius:16px;background:rgba(255,255,255,.96);color:#0A2478;display:flex;align-items:center;justify-content:center;font-size:32px;font-weight:800" class="tnum">${d}</div>`).join('')}</div>
      <div class="f12 w6" style="opacity:.88;margin-top:12px;line-height:1.45;position:relative">Share this code with Ravi only after you have the sealed Glowvai bag in hand.</div>
    </div>
    <div style="margin:12px 16px 0;padding:14px;border-radius:20px;background:#fff;border:1px solid #E6E9F0">${riderCard({ chat: true })}</div>
    <div class="row gap10" style="margin:12px 16px 0;padding:12px 14px;border-radius:16px;background:#FFF6E5;color:#8A5A00">${icon('package-check', 18, '#B7791F', 2.2)}<span class="f12 w7" style="flex:1">Check the tamper seal before you share the code.</span></div>
  </div>${homeInd()}`;
}

/* -------------------------------------------------------- 108 delivered */
function s108() {
  const confetti = Array.from({ length: 34 }, (_, i) => {
    const c = ['#FFE15A', '#FF8FB1', '#8FDCFF', '#fff', '#7CF0C4'][i % 5];
    const x = i % 2 ? 10 + (i * 13) % 56 : 318 + (i * 11) % 56, y = 64 + (i * 61) % 140, r = (i * 37) % 180;
    return i % 3 === 0 ? `<i style="position:absolute;left:${x}px;top:${y}px;width:6px;height:6px;border-radius:50%;background:${c};opacity:.85"></i>` : `<i style="position:absolute;left:${x}px;top:${y}px;width:${5 + i % 4}px;height:${11 + i % 5}px;border-radius:2px;background:${c};transform:rotate(${r}deg);opacity:.9"></i>`;
  }).join('');
  const tips = [
    [P.niacin, 'Tonight · step 2', 'After cleansing, press 2–3 drops into damp skin. Start every other night for week 1.', 'PM'],
    [P.spf, 'Tomorrow · last step', 'Two finger-lengths for face & neck, 15 min before stepping out. Reapply after 3 hrs.', 'AM'],
  ];
  return `<div style="position:relative;height:372px;color:#fff;overflow:hidden;background:linear-gradient(165deg,#0040E6,#2F72FF)">
      <div style="position:absolute;width:300px;height:300px;border-radius:50%;background:#8FDCFF;filter:blur(80px);opacity:.55;top:-120px;right:-80px"></div>
      ${confetti}
      ${statusBar(true)}
      <div style="position:absolute;right:16px;top:56px" class="glass iconbtn">${icon('x', 20, '#fff', 2.4)}</div>
      <div class="col" style="align-items:center;position:relative;margin-top:22px">
        <div style="width:118px;height:118px;border-radius:50%;background:#fff;overflow:hidden;box-shadow:0 0 0 8px rgba(255,255,255,.18),0 20px 40px -12px rgba(0,20,90,.6)"><img src="${char('smile-man.jpg')}" style="width:118px;height:150px;object-fit:cover;object-position:50% 8%"></div>
        <div class="display" style="font-family:var(--f-display);font-weight:700;font-size:30px;letter-spacing:-.04em;margin-top:18px">Delivered in 11 mins</div>
        <div class="f13 w6" style="opacity:.88;margin-top:6px">Ravi dropped it at your door · 7:57 PM</div>
        <div class="glass row gap6" style="margin-top:14px;height:32px;padding:0 12px;border-radius:999px;font-size:12px;font-weight:800">${icon('timer', 14, '#FFE15A', 2.6)}3 mins earlier than promised</div>
      </div>
    </div>
    <div style="position:relative;margin-top:-26px;background:#F5F7FB;border-radius:28px 28px 0 0;padding:20px 0 140px">
      <div class="px16"><div class="w8 f18" style="letter-spacing:-.02em">Start your routine <span class="serif" style="font-size:22px">tonight</span></div><div class="sec-sub">Matched to your last scan · combination skin</div></div>
      ${tips.map(([p, k, d, t]) => `<div class="row gap12" style="margin:12px 16px 0;background:#fff;border-radius:20px;border:1px solid #E6E9F0;padding:12px">
        ${thumb(p, 72, 16)}<div style="flex:1;min-width:0"><div class="row between"><span class="f11 w8 blue" style="letter-spacing:.05em">${k.toUpperCase()}</span><span class="pill" style="background:${t === 'AM' ? '#FFF6E5' : '#EEF1FF'};color:${t === 'AM' ? '#B7791F' : '#3D4DB8'}">${icon(t === 'AM' ? 'sun' : 'moon', 11, t === 'AM' ? '#B7791F' : '#3D4DB8', 2.6)}${t}</span></div>
        <div class="w8 f13 ellipsis" style="margin-top:4px">${p.name}</div><div class="f12 muted w5" style="margin-top:3px;line-height:1.4">${d}</div></div></div>`).join('')}
      <div style="margin:12px 16px 0">${protectRow('Your 14-day promise has started', 'Not right for your skin? Claim till 14 Dec')}</div>
    </div>
    ${ctaBar(`<div class="row gap10"><div class="btn btn-ghost btn-md" style="flex:1">${icon('receipt-text', 18, '#151A25', 2.2)}Invoice</div><div class="btn btn-primary btn-md" style="flex:1.6">${icon('star', 18, '#fff', 2.2)}Rate your order</div></div>`)}`;
}

/* ------------------------------------------------------------- 109 rate */
function stars(n, s = 30, gap = 8) {
  return `<div class="row" style="gap:${gap}px">${[1, 2, 3, 4, 5].map((i) => i <= n ? starFill(s) : `<svg width="${s}" height="${s}" viewBox="0 0 24 24"><path fill="#E6E9F0" d="M12 2.5l2.9 6.1 6.6.8-4.9 4.6 1.3 6.6L12 17.3l-5.9 3.3 1.3-6.6L2.5 9.4l6.6-.8z"/></svg>`).join('')}</div>`;
}
function s109() {
  return `${statusBar()}${topBar('Rate your order', { sub: 'Order #GV2907 · delivered 7:57 PM', close: true })}
  <div style="height:688px;overflow:hidden">
  ${card(`<div class="row gap12">${avatar(photo('m-smile'), 52)}<div style="flex:1"><div class="f12 muted w6">How was your delivery with</div><div class="w8 f16">Ravi Teja</div></div><span class="pill" style="background:#E7F8F0;color:#0E9F6E;height:22px">ON TIME</span></div>
    <div class="row center" style="margin-top:16px">${stars(5, 36, 10)}</div>
    <div class="f13 w8" style="text-align:center;margin-top:8px;color:#B7791F">Loved it!</div>
    <div class="row gap8" style="margin-top:14px;flex-wrap:wrap;justify-content:center">
      ${[['Quick delivery', 1], ['Polite', 1], ['Careful with package', 1], ['Followed instructions', 0], ['Wore uniform', 0]].map(([t, on]) => `<span class="chip ${on ? 'on-blue' : ''}" style="height:32px;font-size:12px">${on ? icon('check', 13, '#0050FF', 3) : ''}${t}</span>`).join('')}
    </div>`, { m: '6px 16px 0' })}
  <div class="row gap12" style="margin:12px 16px 0;padding:12px 14px;border-radius:18px;background:#FFF0F4;border:1px solid #FFDCE6">${iconTile('hand-heart', '#fff', '#D6336C', 38, 12)}<div style="flex:1"><div class="f13 w8">Send Ravi a thank-you</div><div class="f11 w6" style="color:#8A4560;margin-top:2px">No tips needed — riders earn fair pay per order. A kind note goes a long way.</div></div><span class="toggle on" style="background:#D6336C"></span></div>
  ${secLabel('RATE YOUR PRODUCTS')}
  <div style="margin:10px 16px 0;background:#fff;border-radius:20px;border:1px solid #E6E9F0">
    ${[[P.niacin, 4, 'Too early? Rate after 7 days of use'], [P.spf, 0, 'Tap to rate · how does it feel on skin?']].map(([p, n, sub]) => `<div class="list-row" style="padding:14px">${thumb(p, 52, 14)}<div style="flex:1;min-width:0"><div class="f13 w7 ellipsis">${p.name}</div><div style="margin-top:6px">${stars(n, 20, 5)}</div><div class="f11 muted w6" style="margin-top:5px">${sub}</div></div></div>`).join('')}
  </div>
  </div>
  ${ctaBar(`<div class="btn btn-primary">Submit rating</div>`)}`;
}

/* ------------------------------------------------------ 110 orders list */
function s110() {
  const past = (id, date, status, sc, ps, total, acts) => `<div style="margin:12px 16px 0;background:#fff;border-radius:20px;border:1px solid #E6E9F0;padding:14px">
    <div class="row between"><div><div class="row gap6"><span class="w8 f14">${status}</span>${icon(sc[1], 15, sc[0], 2.6)}</div><div class="f12 muted w6 mt4">${date} · #${id}</div></div><span class="w8 f15 tnum">${total}</span></div>
    <div class="row gap8" style="margin-top:12px">${ps.map((p) => thumb(p, 46, 12)).join('')}${ps.length > 3 ? '' : ''}</div>
    <div class="row gap8" style="margin-top:12px;padding-top:12px;border-top:1px dashed #E1E5EE">${acts}</div>
  </div>`;
  const b = (t, ic, pri) => `<div class="btn btn-sm ${pri ? 'btn-soft' : 'btn-ghost'}" style="flex:1;height:38px">${icon(ic, 15, pri ? '#0050FF' : '#151A25', 2.3)}${t}</div>`;
  return `${statusBar()}
  <div class="row between px16" style="height:56px"><span class="w8" style="font-size:24px;letter-spacing:-.035em">Your orders</span><div class="row gap8"><div class="iconbtn bg">${icon('search', 20, '#151A25', 2.2)}</div><div class="iconbtn bg">${icon('headphones', 20, '#151A25', 2.2)}</div></div></div>
  <div class="row gap8 px16" style="margin-top:4px">${['All', 'Active · 1', 'Delivered', 'Returns'].map((t, i) => `<span class="chip ${i === 0 ? 'on' : ''}">${t}</span>`).join('')}</div>
  <div style="margin:14px 16px 0;border-radius:22px;padding:16px;color:#fff;position:relative;overflow:hidden;background:linear-gradient(150deg,#0040E6,#2F72FF);box-shadow:0 18px 36px -18px rgba(0,60,220,.7)">
    <div style="position:absolute;right:-40px;top:-60px;width:200px;height:200px;border-radius:50%;background:#8FDCFF;filter:blur(60px);opacity:.5"></div>
    <div class="row between" style="position:relative"><div><div class="row gap6"><span style="width:8px;height:8px;border-radius:50%;background:#7CF0C4;box-shadow:0 0 0 4px rgba(124,240,196,.25)"></span><span class="f12 w8" style="letter-spacing:.05em">ON THE WAY</span></div>
    <div class="w8 tnum" style="font-size:26px;letter-spacing:-.04em;margin-top:4px">Arriving in 6 mins</div><div class="f12 w6" style="opacity:.85">#GV2907 · Ravi Teja is 1.2 km away</div></div>
    <div class="row">${ORDER.map((p, i) => `<div style="width:48px;height:48px;border-radius:50%;background:#fff;display:flex;align-items:flex-end;justify-content:center;overflow:hidden;border:2px solid #4F86FF;margin-left:${i ? -16 : 0}px">${packshot(p, 42)}</div>`).join('')}</div></div>
    <div style="height:6px;border-radius:3px;background:rgba(255,255,255,.25);margin-top:14px;position:relative"><i style="position:absolute;left:0;top:0;bottom:0;width:68%;border-radius:3px;background:#fff"></i><i style="position:absolute;left:68%;top:50%;width:16px;height:16px;border-radius:50%;background:#fff;transform:translate(-50%,-50%);box-shadow:0 0 0 4px rgba(255,255,255,.3)"></i></div>
    <div class="row between" style="margin-top:14px;position:relative"><span class="f12 w6" style="opacity:.85">Delivery code <b class="tnum" style="opacity:1;letter-spacing:.12em">4827</b></span><div class="row gap6" style="height:38px;padding:0 16px;border-radius:12px;background:#fff;color:#0050FF;font-weight:800;font-size:13.5px">${icon('map-pin', 16, '#0050FF', 2.4)}Track order</div></div>
  </div>
  <div class="row between" style="margin:22px 16px 0"><span class="f12 w8 muted" style="letter-spacing:.06em">PAST ORDERS</span><span class="f12 w7 muted">Last 3 months</span></div>
  ${past('GV2841', '26 Nov, 7:42 PM', 'Delivered', ['#0E9F6E', 'circle-check'], PAST, '₹1,033', b('Rate', 'star') + b('Reorder', 'rotate-ccw', 1))}
  ${past('GV2716', '12 Nov, 1:15 PM', 'Refund to Glow Cash', ['#0050FF', 'badge-check'], [P.mist], '₹299', b('Details', 'receipt-text') + b('Reorder', 'rotate-ccw', 1))}
  ${bottomNav('orders')}`;
}

/* ---------------------------------------------------- 111 order details */
function billRow(a, b, o = {}) { return `<div class="row between" style="margin-top:${o.mt ?? 10}px;font-size:${o.fs || 13}px;font-weight:${o.w || 600};color:${o.c || '#3A4152'}"><span class="row gap6">${a}</span><span class="tnum" style="color:${o.vc || o.c || '#151A25'}">${b}</span></div>`; }
function s111() {
  return `${statusBar()}${topBar('Order #GV2841', { sub: 'Delivered · 26 Nov, 7:42 PM', actions: ['share-2'] })}
  <div style="padding-bottom:30px">
  <div class="row gap10" style="margin:6px 16px 0;padding:12px 14px;border-radius:16px;background:#E7F8F0">${icon('circle-check', 20, '#0E9F6E', 2.4)}<div style="flex:1"><div class="f13 w8" style="color:#0B7A55">Delivered in 11 minutes</div><div class="f11 w6" style="color:#2F7D60">From Sri Durga Beauty Store · by Ravi Teja</div></div></div>
  ${card(`<div class="row between"><span class="w8 f15">3 items</span><span class="f12 w7 muted">Sealed & genuine</span></div>
    ${PAST.map((p) => `<div class="row gap12" style="margin-top:14px">${thumb(p, 56, 14)}<div style="flex:1;min-width:0"><div class="f13 w7" style="line-height:1.3">${p.name}</div><div class="f11 muted w6 mt4">${p.size} · Qty 1</div></div><div class="col" style="align-items:flex-end"><span class="w8 f14 tnum">${rupee(p.price)}</span><span class="strike f11">${rupee(p.mrp)}</span></div></div>`).join('')}`)}
  ${card(`<div class="w8 f15">Bill details</div>
    ${billRow(`${icon('receipt-text', 14, '#6B7385', 2.2)}Item total`, '<span class="strike" style="font-weight:600;margin-right:6px">₹1,323</span>₹1,073')}
    ${billRow(`${icon('package', 14, '#6B7385', 2.2)}Packaging`, '₹10')}
    ${billRow(`${icon('bike', 14, '#6B7385', 2.2)}Delivery fee`, '<span class="strike" style="font-weight:600;margin-right:6px">₹30</span><b style="color:#0E9F6E">FREE</b>')}
    ${billRow(`${icon('wallet', 14, '#6B7385', 2.2)}Glow Cash used`, '−₹50', { vc: '#0E9F6E' })}
    <div class="divider" style="margin-top:12px"></div>
    ${billRow('Paid', '₹1,033', { fs: 16, w: 800, c: '#151A25', mt: 12 })}
    <div class="row gap6" style="margin-top:10px;padding:9px 12px;border-radius:12px;background:#E7F8F0;color:#0B7A55;font-size:12px;font-weight:800">${icon('badge-percent', 15, '#0E9F6E', 2.4)}You saved ₹330 on this order</div>`)}
  ${card(`<div class="row gap12">${iconTile('smartphone', '#F1F3F8', '#3A4152', 40, 12)}<div style="flex:1"><div class="f12 muted w6">Payment</div><div class="f13 w8 mt4">UPI · priya.k@okaxis</div></div><span class="pill" style="background:#E7F8F0;color:#0E9F6E">PAID</span></div>
    <div class="divider" style="margin:14px 0"></div>
    <div class="row gap12" style="align-items:flex-start">${iconTile('house', '#F1F3F8', '#3A4152', 40, 12)}<div style="flex:1"><div class="f12 muted w6">Delivered to · Home</div><div class="f13 w7 mt4" style="line-height:1.4">A8 FF6, Vambay Colony A Block, Vijayawada 520012</div></div></div>
    <div class="divider" style="margin:14px 0"></div>
    <div class="row between f12 w7"><span class="muted">Order ID</span><span class="row gap6">GV2841-VJA-2611${icon('copy', 14, '#0050FF', 2.2)}</span></div>`)}
  <div style="margin:12px 16px 0">${protectRow('Beauty Protect · claim till 10 Dec', 'Not suiting your skin? Return even if opened')}</div>
  <div class="row gap10" style="margin:14px 16px 0"><div class="btn btn-ghost btn-md" style="flex:1">${icon('download', 17, '#151A25', 2.2)}Invoice</div><div class="btn btn-ghost btn-md" style="flex:1">${icon('headphones', 17, '#151A25', 2.2)}Get help</div></div>
  <div style="margin:10px 16px 0" class="btn btn-primary">${icon('rotate-ccw', 18, '#fff', 2.3)}Reorder all 3 items</div>
  </div>${homeInd()}`;
}

/* ------------------------------------------------------- 112 order again */
function s112() {
  const items = [[P.spf, 'Bought 3×'], [P.niacin, 'Bought 2×'], [P.lipbalm, 'Bought 4×'], [P.ceramide, 'Bought 2×'], [P.salicylic, 'Last: 26 Nov'], [P.cleanser, 'Bought 2×']];
  return `${statusBar()}${topBar('Order again', { sub: 'Your staples, one tap away', actions: ['search'] })}
  <div class="row gap12" style="margin:4px 16px 0;padding:14px;border-radius:20px;background:linear-gradient(120deg,#FFF6DA,#FFEBC9);position:relative;overflow:hidden">
    <div style="width:64px;height:72px;border-radius:16px;background:#fff;display:flex;align-items:flex-end;justify-content:center;flex:none">${packshot(P.spf, 66)}</div>
    <div style="flex:1;min-width:0"><div class="row gap4 f11 w8" style="color:#B7791F;letter-spacing:.05em">${icon('hourglass', 12, '#B7791F', 2.6)}RUNNING LOW</div><div class="f14 w8" style="margin-top:4px;line-height:1.3">SPF 50 runs out in ~5 days</div><div class="f11 w6" style="color:#7A5A1A;margin-top:2px">Based on daily use since 2 Nov</div></div>
    <div class="col" style="align-items:flex-end;gap:6px"><span class="w8 f14">₹599</span><div style="height:32px;padding:0 12px;border-radius:10px;background:#151A25;color:#fff;font-size:12.5px;font-weight:800;display:flex;align-items:center">ADD</div></div>
  </div>
  <div class="row gap8 px16" style="margin-top:16px;overflow:hidden">${['All · 14', 'Skincare', 'Lip care', 'Sunscreen', 'Hair'].map((t, i) => `<span class="chip ${i === 0 ? 'on' : ''}" style="height:32px">${t}</span>`).join('')}</div>
  <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:16px 10px;padding:14px 16px 0">
    ${items.map(([p, tag], i) => `<div style="position:relative">${productCard(p, { w: 113, h: 100, qty: i === 1 ? 1 : 0, eta: '13 MINS' })}<span style="position:absolute;left:6px;top:110px;display:none"></span><div class="f10 w8" style="color:#0050FF;margin-top:4px;display:flex;align-items:center;gap:3px">${icon('history', 11, '#0050FF', 2.6)}${tag}</div></div>`).join('')}
  </div>
  ${viewCart({ bottom: 34, items: 1, ps: [P.niacin], total: '₹549' })}${homeInd()}`;
}

/* ---------------------------------------------------- 113 return step 1 */
function s113() {
  const reasons = [['Caused irritation or breakouts', 'Covered even if opened', 1], ['Not suitable for my skin type', 'Covered even if opened', 0], ['Damaged or leaking', 'Add a photo in next step', 0], ['Wrong item received', '', 0], ['Changed my mind', 'Unopened & sealed only', 0]];
  return `${statusBar()}${topBar('Return or refund', { sub: 'Order #GV2841 · Step 1 of 2' })}
  <div class="row gap6 px16" style="margin-top:2px"><i style="flex:1;height:4px;border-radius:2px;background:#0050FF"></i><i style="flex:1;height:4px;border-radius:2px;background:#E1E5EE"></i></div>
  <div style="height:640px;overflow:hidden">
  <div style="margin:14px 16px 0;padding:14px;border-radius:20px;background:linear-gradient(140deg,#0A2B9C,#0050FF 70%,#3A86FF);color:#fff;position:relative;overflow:hidden">
    <div style="position:absolute;right:-30px;top:-50px;width:160px;height:160px;border-radius:50%;background:#7FD4FF;filter:blur(50px);opacity:.45"></div>
    <div class="row gap10" style="position:relative">${iconTile('shield-check', 'rgba(255,255,255,.18)', '#fff', 38, 12)}<div style="flex:1"><div class="f14 w8">Covered by Beauty Protect</div><div class="f12 w6" style="opacity:.85;margin-top:2px">Eligible until 10 Dec · 10 days left</div></div></div>
  </div>
  ${secLabel('WHICH ITEM?', { m: '20px 16px 0' })}
  <div style="margin:10px 16px 0;background:#fff;border-radius:20px;border:1px solid #E6E9F0">
    ${PAST.map((p, i) => `<div class="list-row" style="padding:12px 14px;${i === 0 ? 'background:#F5F8FF;border-radius:20px 20px 0 0' : ''}">${thumb(p, 46, 12)}<div style="flex:1;min-width:0"><div class="f13 w7 ellipsis">${p.name}</div><div class="f11 muted w6 mt4">${p.size} · ${rupee(p.price)}${i === 2 ? ' · Lip care: unopened only' : ''}</div></div><span class="check ${i === 0 ? 'on' : ''}">${i === 0 ? icon('check', 14, '#fff', 3.2) : ''}</span></div>`).join('')}
  </div>
  ${secLabel('WHAT WENT WRONG?', { m: '20px 16px 0' })}
  <div style="margin:10px 16px 0;background:#fff;border-radius:20px;border:1px solid #E6E9F0">
    ${reasons.map(([t, s, on]) => `<div class="list-row" style="padding:12px 14px"><span class="radio ${on ? 'on' : ''}"></span><div style="flex:1"><div class="f13 ${on ? 'w8' : 'w6'}">${t}</div>${s ? `<div class="f11 w6 mt4" style="color:${on ? '#0E9F6E' : '#9AA1B2'}">${s}</div>` : ''}</div></div>`).join('')}
  </div>
  <div class="row gap10" style="margin:12px 16px 0;padding:12px 14px;border-radius:16px;background:#F1F3F8;align-items:flex-start">${icon('info', 16, '#6B7385', 2.2)}<span class="f11 w6 muted" style="line-height:1.45">Up to 2 claims every 6 months, max ₹1,000 per claim. Makeup shades & used devices aren't covered. A severe reaction? Please see a dermatologist.</span></div>
  </div>
  ${ctaBar(`<div class="row between" style="margin-bottom:10px"><span class="f12 w6 muted">Refund for 1 item</span><span class="w8 f15 tnum">₹499</span></div><div class="btn btn-primary">Continue</div>`)}`;
}

/* ---------------------------------------------------- 114 return step 2 */
function s114() {
  return `${statusBar()}${topBar('Return or refund', { sub: 'Order #GV2841 · Step 2 of 2' })}
  <div class="row gap6 px16" style="margin-top:2px"><i style="flex:1;height:4px;border-radius:2px;background:#0050FF"></i><i style="flex:1;height:4px;border-radius:2px;background:#0050FF"></i></div>
  <div style="height:620px;overflow:hidden">
  <div class="row gap12" style="margin:14px 16px 0;padding:12px;border-radius:18px;background:#fff;border:1px solid #E6E9F0">${thumb(P.salicylic, 46, 12)}<div style="flex:1;min-width:0"><div class="f13 w7 ellipsis">${P.salicylic.name}</div><div class="f11 w6 mt4" style="color:#E5484D">Caused irritation or breakouts</div></div><span class="f12 w8 blue">Edit</span></div>
  ${secLabel('ADD PHOTOS · OPTIONAL BUT FASTER', { m: '20px 16px 0' })}
  <div class="row gap10 px16" style="margin-top:10px">
    <div style="width:84px;height:84px;border-radius:16px;overflow:hidden;position:relative"><img src="${photo('p-dropper')}" style="width:100%;height:100%;object-fit:cover"><span style="position:absolute;top:5px;right:5px;width:22px;height:22px;border-radius:50%;background:rgba(10,15,30,.6);display:flex;align-items:center;justify-content:center">${icon('x', 13, '#fff', 2.8)}</span></div>
    <div style="width:84px;height:84px;border-radius:16px;background:${P.salicylic.tint};display:flex;align-items:flex-end;justify-content:center;position:relative;overflow:hidden">${packshot(P.salicylic, 76)}<span style="position:absolute;top:5px;right:5px;width:22px;height:22px;border-radius:50%;background:rgba(10,15,30,.6);display:flex;align-items:center;justify-content:center">${icon('x', 13, '#fff', 2.8)}</span></div>
    <div class="col center" style="width:84px;height:84px;border-radius:16px;border:1.5px dashed #B9CFFF;background:#F5F8FF;gap:4px">${icon('camera', 22, '#0050FF', 2.2)}<span class="f11 w8 blue">Add</span></div>
  </div>
  <div style="margin:12px 16px 0;border-radius:16px;background:#fff;border:1.5px solid #E6E9F0;padding:12px 14px;min-height:72px"><div class="f13 w5" style="line-height:1.45">Small red bumps on my cheeks after 3 nights of use. Stopped yesterday.</div><div class="f11 muted2 w6" style="text-align:right;margin-top:4px">72/300</div></div>
  ${secLabel('PICKUP FROM HOME', { m: '20px 16px 0' })}
  <div class="row gap8 px16" style="margin-top:10px">${[['Today', '6 – 8 PM', 0], ['Tomorrow', '9 – 11 AM', 1], ['Tomorrow', '5 – 7 PM', 0]].map(([d, t, on]) => `<div style="flex:1;padding:10px;border-radius:14px;border:1.5px solid ${on ? '#0050FF' : '#E6E9F0'};background:${on ? '#F1F5FF' : '#fff'}"><div class="f11 w7 ${on ? 'blue' : 'muted'}">${d}</div><div class="f13 w8 mt4" style="white-space:nowrap">${t}</div></div>`).join('')}</div>
  ${secLabel('REFUND TO', { m: '20px 16px 0' })}
  <div style="margin:10px 16px 0;display:flex;flex-direction:column;gap:10px">
    <div class="row gap12" style="padding:14px;border-radius:18px;border:1.5px solid #0050FF;background:#F1F5FF"><span class="radio on"></span>${iconTile('wallet', '#0050FF', '#fff', 36, 11)}<div style="flex:1"><div class="row gap6"><span class="f14 w8">Glow Cash</span><span class="pill" style="background:#E7F8F0;color:#0E9F6E">INSTANT</span></div><div class="f11 w6 muted mt4">Credited the moment Sai picks it up</div></div></div>
    <div class="row gap12" style="padding:14px;border-radius:18px;border:1.5px solid #E6E9F0;background:#fff"><span class="radio"></span>${iconTile('smartphone', '#F1F3F8', '#3A4152', 36, 11)}<div style="flex:1"><div class="f14 w7">Original payment · UPI</div><div class="f11 w6 muted mt4">2–5 working days after pickup</div></div></div>
  </div>
  </div>
  ${ctaBar(`<div class="btn btn-primary">Submit request · ₹499</div><div class="f11 w6 muted" style="text-align:center;margin-top:8px">Pack it in any bag — the rider brings a return pouch.</div>`, { style: 'padding-bottom:28px' })}`;
}

/* ------------------------------------------------------ 115 refund status */
function s115() {
  const tl = [
    ['Request raised', '30 Nov, 10:14 AM', 'done', ''],
    ['Approved under Beauty Protect', '30 Nov, 10:16 AM · no questions asked', 'done', ''],
    ['Pickup scheduled', 'Tomorrow, 9 – 11 AM · Sai Kiran', 'now', `<div class="row gap8" style="margin-top:10px;padding:10px;border-radius:14px;background:#F5F7FB">${avatar(photo('m-cap2'), 34)}<div style="flex:1"><div class="f12 w8">Sai Kiran</div><div class="f11 muted w6">Return rider · ★ 4.8</div></div><span class="f12 w8 blue">Reschedule</span></div>`],
    ['Picked up & checked', 'At your door, takes 2 minutes', 'next', ''],
    ['₹499 credited to Glow Cash', 'Instantly after pickup', 'next', ''],
  ];
  return `${statusBar()}${topBar('Refund status', { sub: 'Claim #BP-1182 · Order #GV2841', actions: ['headphones'] })}
  <div style="margin:6px 16px 0;border-radius:22px;padding:16px;background:linear-gradient(150deg,#0040E6,#2F72FF);color:#fff;position:relative;overflow:hidden">
    <div style="position:absolute;right:-40px;top:-60px;width:200px;height:200px;border-radius:50%;background:#8FDCFF;filter:blur(60px);opacity:.5"></div>
    <div class="row between" style="position:relative"><div><div class="f12 w7" style="opacity:.85">Refund amount</div><div class="w8 tnum" style="font-size:34px;letter-spacing:-.045em;line-height:1.1;margin-top:2px">₹499</div><div class="f12 w6" style="opacity:.85;margin-top:2px">To Glow Cash · instant on pickup</div></div>
    <div style="width:72px;height:80px;border-radius:18px;background:rgba(255,255,255,.95);display:flex;align-items:flex-end;justify-content:center">${packshot(P.salicylic, 74)}</div></div>
    <div class="glass row gap6" style="position:relative;margin-top:14px;height:30px;padding:0 12px;border-radius:999px;font-size:12px;font-weight:800;width:max-content">${icon('shield-check', 14, '#fff', 2.4)}Approved · Beauty Protect</div>
  </div>
  <div style="margin:14px 16px 0;background:#fff;border-radius:22px;border:1px solid #E6E9F0;padding:16px 16px 6px">
    ${tl.map(([t, s, st, extra], i) => `<div class="row gap12" style="align-items:flex-start;position:relative;padding-bottom:16px">
      ${i < tl.length - 1 ? `<i style="position:absolute;left:11px;top:26px;bottom:2px;width:2px;background:${st === 'done' ? '#0050FF' : '#E6E9F0'};${st === 'next' ? 'background:repeating-linear-gradient(#E1E5EE 0 4px,transparent 4px 8px)' : ''}"></i>` : ''}
      ${st === 'done' ? `<span style="width:24px;height:24px;border-radius:50%;background:#0050FF;display:flex;align-items:center;justify-content:center;flex:none">${icon('check', 14, '#fff', 3.2)}</span>` : st === 'now' ? `<span style="width:24px;height:24px;border-radius:50%;background:#fff;border:2px solid #0050FF;display:flex;align-items:center;justify-content:center;flex:none;box-shadow:0 0 0 5px rgba(0,80,255,.12)"><i style="width:9px;height:9px;border-radius:50%;background:#0050FF"></i></span>` : `<span style="width:24px;height:24px;border-radius:50%;background:#F1F3F8;border:2px solid #E1E5EE;flex:none"></span>`}
      <div style="flex:1;min-width:0"><div class="f14 ${st === 'next' ? 'w6 muted' : 'w8'}">${t}</div><div class="f12 w6 ${st === 'now' ? 'blue' : 'muted'} mt4">${s}</div>${extra}</div></div>`).join('')}
  </div>
  <div class="row between" style="margin:20px 16px 0"><span class="w8 f15">Gentler on sensitive skin</span><span class="f12 w8 blue">See all</span></div>
  <div class="row gap12" style="margin:10px 16px 0;padding:12px;border-radius:18px;background:#fff;border:1px solid #E6E9F0">${thumb(P.ceramide, 56, 14)}<div style="flex:1;min-width:0"><div class="f13 w7 ellipsis">${P.ceramide.name}</div><div class="row gap6 mt4"><span class="w8 f14">₹425</span><span class="strike f11">₹525</span><span class="pill" style="background:#E9F0FF;color:#0050FF">${icon('sparkles', 10, '#0050FF', 2.6)}94% match</span></div></div><div style="height:34px;padding:0 14px;border-radius:10px;border:1.5px solid #0050FF;color:#0050FF;font-weight:800;font-size:13px;display:flex;align-items:center">ADD</div></div>
  ${homeInd()}`;
}

/* ---------------------------------------------------- 116 help & support */
function s116() {
  const topics = [['package-search', 'Order status', '#E9F0FF', '#0050FF'], ['rotate-ccw', 'Returns & refunds', '#E7F8F0', '#0E9F6E'], ['credit-card', 'Payments', '#FFF6E5', '#B7791F'], ['shield-check', 'Beauty Protect', '#EEF1FF', '#3D4DB8'], ['scan-face', 'Glow Scan & reports', '#E1F6F4', '#008896'], ['user-round', 'Account & privacy', '#FFEDF2', '#D6336C']];
  return `<div style="position:relative;color:#fff;padding-bottom:64px;background:linear-gradient(165deg,#0040E6,#2F72FF);overflow:hidden">
    <div style="position:absolute;width:280px;height:280px;border-radius:50%;background:#8FDCFF;filter:blur(80px);opacity:.5;top:-140px;right:-60px"></div>
    ${statusBar(true)}${topBar('', { light: true, actions: ['history'] })}
    <div class="row between px16" style="position:relative;align-items:flex-end;margin-top:-4px">
      <div><div class="f13 w7" style="opacity:.85">Hi Priya 👋</div><div class="w8" style="font-size:28px;letter-spacing:-.04em;line-height:1.1;margin-top:4px">How can we<br>help you today?</div></div>
      <div style="margin-bottom:-6px">${blob(82, 'happy')}</div>
    </div>
  </div>
  <div style="position:relative;margin:-44px 16px 0;background:#fff;border-radius:18px;height:54px;display:flex;align-items:center;gap:10px;padding:0 14px;box-shadow:0 14px 30px -14px rgba(10,30,80,.4)">${icon('search', 20, '#151A25', 2.3)}<span class="f14 w5 muted">Search "refund not received"</span></div>
  <div style="margin:14px 16px 0;padding:14px;border-radius:20px;background:#fff;border:1px solid #E6E9F0">
    <div class="row between"><span class="f11 w8 muted" style="letter-spacing:.06em">NEED HELP WITH THIS ORDER?</span><span class="pill" style="background:#E9F0FF;color:#0050FF">LIVE</span></div>
    <div class="row gap12" style="margin-top:10px"><div class="row">${ORDER.map((p, i) => `<div style="margin-left:${i ? -14 : 0}px;border-radius:14px;border:2px solid #fff">${thumb(p, 44, 12)}</div>`).join('')}</div><div style="flex:1;min-width:0"><div class="f14 w8">#GV2907 · Arriving in 6 mins</div><div class="f12 muted w6 mt4">2 items · ₹1,108 · UPI</div></div>${icon('chevron-right', 20, '#9AA1B2', 2.2)}</div>
  </div>
  <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:14px 16px 0">
    ${topics.map(([i, t, bg, c]) => `<div style="background:#fff;border-radius:18px;border:1px solid #E6E9F0;padding:12px 10px;height:96px;display:flex;flex-direction:column;justify-content:space-between">${iconTile(i, bg, c, 36, 11)}<div class="f12 w8" style="line-height:1.25">${t}</div></div>`).join('')}
  </div>
  <div style="margin:14px 16px 0;padding:14px;border-radius:20px;background:linear-gradient(120deg,#E8FBEF,#F3FCF6);border:1px solid #CDEFD9" class="row gap12">
    <span style="width:44px;height:44px;border-radius:14px;background:#1FAF5A;display:flex;align-items:center;justify-content:center;flex:none">${icon('message-circle', 22, '#fff', 2.3)}</span>
    <div style="flex:1"><div class="f14 w8">Chat with us on WhatsApp</div><div class="f12 w6 mt4" style="color:#2F7D52">Real people · replies in ~2 mins</div></div>${icon('arrow-up-right', 20, '#1FAF5A', 2.4)}
  </div>
  <div class="row gap10" style="margin:10px 16px 0"><div class="btn btn-ghost btn-md" style="flex:1">${icon('messages-square', 17, '#151A25', 2.2)}Chat in app</div><div class="btn btn-ghost btn-md" style="flex:1">${icon('phone-incoming', 17, '#151A25', 2.2)}Request call</div></div>
  ${homeInd()}`;
}

/* ------------------------------------------------------ 117 support chat */
function s117() {
  const bot = (html, o = {}) => `<div class="row gap8" style="align-items:flex-end;margin-top:${o.mt ?? 10}px">${o.av || `<div style="width:30px;height:30px;flex:none">${blob(30, 'happy', { cheeks: false })}</div>`}<div style="max-width:258px;background:#fff;border:1px solid #E6E9F0;border-radius:18px 18px 18px 6px;padding:10px 12px;font-size:13.5px;font-weight:500;line-height:1.45">${html}</div></div>`;
  const me = (html, t) => `<div class="col" style="align-items:flex-end;margin-top:10px"><div style="max-width:262px;background:#0050FF;color:#fff;border-radius:18px 18px 6px 18px;padding:10px 12px;font-size:13.5px;font-weight:500;line-height:1.45">${html}</div><span class="f10 w6 muted2" style="margin-top:4px" >${t} · Read ${icon('check-check', 12, '#0050FF', 2.4)}</span></div>`;
  const agent = `<div style="width:30px;height:30px;flex:none">${avatar(photo('w-smile'), 30)}</div>`;
  return `${statusBar()}
  <div class="topbar" style="border-bottom:1px solid #E6E9F0;background:#fff">
    <div class="iconbtn">${icon('arrow-left', 22, '#151A25', 2.2)}</div>
    <div style="position:relative">${avatar(photo('w-smile'), 40)}<span style="position:absolute;right:0;bottom:0;width:11px;height:11px;border-radius:50%;background:#0E9F6E;border:2px solid #fff"></span></div>
    <div style="flex:1;margin-left:6px"><div class="w8 f15">Sravani · Glowvai Care</div><div class="f11 w6" style="color:#0E9F6E">Online · usually replies in 1 min</div></div>
    <div class="iconbtn">${icon('phone', 20, '#151A25', 2.2)}</div>
  </div>
  <div style="padding:6px 16px 0;height:600px;overflow:hidden;background:#F5F7FB">
    <div class="row center" style="margin-top:4px"><span class="f11 w7 muted" style="background:#EBEEF4;border-radius:999px;padding:4px 10px">Today, 10:08 AM</span></div>
    ${bot('Hi Priya! I\'m Glow. Which order do you need help with?', { mt: 12 })}
    <div style="margin:8px 0 0 38px;width:250px;background:#fff;border:1.5px solid #0050FF;border-radius:16px;padding:10px" class="row gap10">${thumb(P.salicylic, 40, 10)}<div style="flex:1;min-width:0"><div class="f12 w8">#GV2841 · 26 Nov</div><div class="f11 muted w6">3 items · ₹1,033</div></div>${icon('circle-check', 18, '#0050FF', 2.4)}</div>
    ${me('The salicylic serum is giving me small red bumps on my cheeks 😕', '10:09 AM')}
    ${bot('So sorry, Priya. Please pause it for now — connecting you to a skin advisor.')}
    <div class="row center" style="margin-top:12px"><span class="f11 w7" style="color:#0E9F6E;background:#E7F8F0;border-radius:999px;padding:4px 10px">Sravani joined the chat</span></div>
    ${bot('Done! Claim raised — a rider picks it up tomorrow. Refund on pickup.', { av: agent })}
    <div style="margin:8px 0 0 38px;width:250px;border-radius:16px;overflow:hidden;background:#fff;border:1px solid #E6E9F0">
      <div style="padding:10px 12px;background:linear-gradient(120deg,#0050FF,#3A86FF);color:#fff" class="row gap8">${icon('shield-check', 16, '#fff', 2.4)}<span class="f12 w8">Claim #BP-1182 approved</span></div>
      <div class="row between" style="padding:10px 12px"><div><div class="w8 f16 tnum">₹499</div><div class="f11 muted w6">to Glow Cash on pickup</div></div><span class="f12 w8 blue">Track</span></div>
    </div>
    <div class="row gap8" style="margin-top:12px;align-items:flex-end">${agent}<div style="background:#fff;border:1px solid #E6E9F0;border-radius:18px 18px 18px 6px;padding:12px 14px" class="row gap4">${[0.9, 0.6, 0.35].map((o) => `<i style="width:7px;height:7px;border-radius:50%;background:#9AA1B2;opacity:${o}"></i>`).join('')}</div></div>
  </div>
  <div style="position:absolute;left:0;right:0;bottom:0;background:#fff;border-top:1px solid #E6E9F0;padding:10px 12px 34px;z-index:20">
    <div class="row gap8" style="overflow:hidden;margin-bottom:10px">${['Thank you!', 'Suggest a gentler serum', 'Change pickup time'].map((t) => `<span class="chip" style="height:32px;font-size:12px;border-color:#CFDDFF;color:#0050FF;background:#F5F8FF">${t}</span>`).join('')}</div>
    <div class="row gap8"><div class="iconbtn bg" style="border-radius:50%">${icon('plus', 20, '#151A25', 2.3)}</div><div style="flex:1;height:44px;border-radius:22px;background:#F1F3F8;display:flex;align-items:center;padding:0 14px;gap:8px" class="f14 w5 muted"><span style="flex:1">Type a message…</span>${icon('camera', 19, '#6B7385', 2)}</div><div class="iconbtn" style="border-radius:50%;background:#0050FF;box-shadow:var(--sh-blue)">${icon('send-horizontal', 19, '#fff', 2.3)}</div></div>
  </div>${homeInd()}`;
}

/* ----------------------------------------------------- 118 cancelled */
function s118() {
  return `${statusBar()}${topBar('Order #GV2893', { sub: 'Cancelled · 29 Nov, 7:12 PM', actions: ['headphones'] })}
  <div style="margin:6px 16px 0;border-radius:24px;background:#fff;border:1px solid #E6E9F0;overflow:hidden">
    <div style="position:relative;height:150px;background:linear-gradient(160deg,#EEF2F9,#E1E8F5);overflow:hidden">
      <div style="position:absolute;left:18px;top:20px;width:190px"><span class="pill" style="background:#FDEDEE;color:#E5484D;height:22px">${icon('circle-x', 12, '#E5484D', 2.6)} CANCELLED</span>
        <div class="w8" style="font-size:22px;letter-spacing:-.035em;line-height:1.15;margin-top:10px">No worries, we've cancelled it.</div>
        <div class="f12 muted w6 mt4">You cancelled before packing</div></div>
      <img src="${char('hoodie-boy.png')}" style="position:absolute;right:-6px;top:12px;width:170px;height:auto">
    </div>
    <div style="padding:14px 16px" class="row gap12">${iconTile('wallet', '#E7F8F0', '#0E9F6E', 42, 13)}<div style="flex:1"><div class="f14 w8">₹1,004 refunded to Glow Cash</div><div class="f12 w6 mt4" style="color:#0E9F6E">Credited instantly · 7:12 PM</div></div></div>
    <div class="divider" style="margin:0 16px"></div>
    <div class="row gap10" style="padding:12px 16px;align-items:flex-start">${icon('info', 16, '#6B7385', 2.2)}<span class="f12 w6 muted" style="line-height:1.45">Paid by UPI? Choose "Move to bank" anytime — it reaches priya.k@okaxis in 2–5 working days.</span></div>
  </div>
  ${secLabel('CANCELLED ITEMS')}
  <div style="margin:10px 16px 0;background:#fff;border-radius:20px;border:1px solid #E6E9F0">
    ${[P.vitc, P.toner].map((p) => `<div class="list-row" style="padding:12px 14px"><div style="opacity:.55">${thumb(p, 46, 12)}</div><div style="flex:1;min-width:0"><div class="f13 w7 ellipsis" style="color:#6B7385">${p.name}</div><div class="f11 muted2 w6 mt4">${p.size} · Qty 1</div></div><span class="w7 f13 strike tnum">${rupee(p.price)}</span></div>`).join('')}
  </div>
  <div class="row gap10" style="margin:12px 16px 0;padding:12px 14px;border-radius:16px;background:#F1F5FF">${icon('message-square-text', 17, '#0050FF', 2.2)}<span class="f12 w7" style="flex:1;color:#2B4A9A">Reason: Ordered by mistake · Thanks for telling us</span></div>
  ${ctaBar(`<div class="row between" style="margin-bottom:10px"><span class="f13 w7">Changed your mind? Same prices held</span><span class="pill" style="background:#FFF6E5;color:#B7791F;height:22px">${icon('timer', 11, '#B7791F', 2.6)}1:58:20</span></div><div class="btn btn-primary">${icon('rotate-ccw', 18, '#fff', 2.3)}Reorder both · ₹994</div>`)}`;
}

/* ------------------------------------------------------- 119 delayed */
function s119() {
  return `${mapView({ h: 470, t: 0.3, view: { z: .92, cx: 196, cy: 220, tx: 192, ty: 250 } })}
  <div style="position:absolute;top:0;left:0;right:0;z-index:6">${statusBar(false)}</div>
  ${floatBtn('arrow-left', 'left:16px')}${floatBtn('headphones', 'right:16px', 'Help')}
  <div style="position:absolute;left:16px;right:16px;top:116px;z-index:6;border-radius:16px;background:#fff;box-shadow:0 10px 24px -10px rgba(10,30,80,.35);padding:10px 12px" class="row gap10">${iconTile('cloud-rain', '#FFF6E5', '#B7791F', 34, 11)}<div style="flex:1"><div class="f13 w8">Heavy rain near Benz Circle</div><div class="f11 w6 muted">Riders are taking it slow for safety</div></div></div>
  <div style="position:absolute;left:0;right:0;top:388px;bottom:0;background:#fff;border-radius:28px 28px 0 0;box-shadow:0 -10px 30px -12px rgba(10,30,80,.25);z-index:8;padding:10px 16px 0">
    <div style="width:40px;height:5px;border-radius:3px;background:#D9DEE8;margin:0 auto 12px"></div>
    <div class="row between"><div><div class="f12 w8" style="color:#B7791F;letter-spacing:.06em">RUNNING A LITTLE LATE</div><div class="w8 tnum" style="font-size:26px;letter-spacing:-.04em;margin-top:2px">Arriving by 8:09 PM</div><div class="f12 muted w6 mt4"><span class="strike">7:58 PM</span> · new ETA 11 mins</div></div>
      <div class="col center" style="width:62px;height:62px;border-radius:20px;background:#FFF6E5;gap:0"><span class="w8 f22 tnum" style="line-height:1;color:#B7791F">11</span><span class="f10 w8" style="color:#B7791F">MINS</span></div></div>
    ${stepper(2, { mt: 14 })}
    <div class="row gap12" style="margin-top:16px;padding:14px;border-radius:20px;background:linear-gradient(120deg,#EEF4FF,#F7F9FF);border:1px solid #DCE7FF">
      <div style="width:46px;height:46px;flex:none">${blob(46, 'sad', { cheeks: true })}</div>
      <div style="flex:1"><div class="f14 w8">Sorry for the wait, Priya</div><div class="f12 w6 mt4" style="color:#4B5A7A;line-height:1.4">We've added <b style="color:#0050FF">₹25 Glow Cash</b> to your wallet. No action needed.</div></div>
    </div>
    <div style="margin-top:12px;padding:14px;border-radius:20px;background:#F5F7FB">${riderCard()}</div>
  </div>${homeInd()}`;
}

module.exports = [
  { id: '105', slug: 'tracking-store-packing', title: 'Tracking — Store packing', html: s105() },
  { id: '106', slug: 'tracking-rider-on-the-way', title: 'Tracking — Rider on the way', html: s106() },
  { id: '107', slug: 'tracking-arriving-delivery-code', title: 'Tracking — Arriving, delivery code', html: s107() },
  { id: '108', slug: 'order-delivered', title: 'Order delivered', html: s108() },
  { id: '109', slug: 'rate-your-order', title: 'Rate your order', html: s109(), bg: '#F5F7FB' },
  { id: '110', slug: 'orders-list', title: 'Orders list', html: s110() },
  { id: '111', slug: 'order-details-invoice', title: 'Order details', html: s111(), long: true },
  { id: '112', slug: 'order-again', title: 'Order again', html: s112() },
  { id: '113', slug: 'return-select-item-reason', title: 'Return — select item & reason', html: s113() },
  { id: '114', slug: 'return-photos-pickup-refund', title: 'Return — photos, pickup, refund method', html: s114() },
  { id: '115', slug: 'refund-status', title: 'Refund status', html: s115() },
  { id: '116', slug: 'help-support', title: 'Help & support', html: s116() },
  { id: '117', slug: 'support-chat', title: 'Support chat', html: s117(), bg: '#F5F7FB' },
  { id: '118', slug: 'order-cancelled', title: 'Order cancelled', html: s118() },
  { id: '119', slug: 'tracking-delayed', title: 'Tracking — Running late', html: s119() },
];
