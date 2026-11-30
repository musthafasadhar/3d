const L = require('../lib');
const { icon, statusBar, productCard, packshot, P, photo, char, blob, bottomNav, viewCart, rupee, starFill, wordmark, sheet, avatar } = L;

/* ---------------------------------------------------------------- themes */
const T = {
  foryou: { g1: '#0040E6', g2: '#2F72FF', glow: '#8FDCFF', panel: '#E9F0FF', panel2: '#F5F7FB', accent: '#0050FF', dark: false },
  skin: { g1: '#00798A', g2: '#16B3BF', glow: '#A6F5E8', panel: '#E1F6F4', panel2: '#F5F7FB', accent: '#008896', dark: false },
  men: { g1: '#070F24', g2: '#16295A', glow: '#2F6BFF', panel: '#0E1A38', panel2: '#F5F7FB', accent: '#3D7BFF', dark: true },
  makeup: { g1: '#B3134F', g2: '#EE4F86', glow: '#FFB8D1', panel: '#FFECF2', panel2: '#FFF7FA', accent: '#D6336C', dark: false },
  hair: { g1: '#3F22C9', g2: '#7A5CFF', glow: '#CDBEFF', panel: '#EFEBFF', panel2: '#F7F5FF', accent: '#5B3DF5', dark: false },
  deals: { g1: '#E8430F', g2: '#FF8A2A', glow: '#FFE15A', panel: '#FFF1E6', panel2: '#FFF8F2', accent: '#E8430F', dark: false },
  xmas: { g1: '#0B3D2E', g2: '#136B4C', glow: '#FFD36B', panel: '#FFF6E8', panel2: '#FFFBF4', accent: '#C62F2F', dark: false },
};

const TABS = [
  ['foryou', 'For You', () => blob(34, 'happy', { cheeks: false })],
  ['skin', 'Skincare', () => packshot(P.niacin, 38)],
  ['men', 'Men', () => packshot(P.mBeardoil, 38)],
  ['makeup', 'Makeup', () => packshot(P.lip, 38)],
  ['hair', 'Hair', () => packshot(P.shampoo, 38)],
  ['deals', 'Deals', () => `<div style="width:30px;height:30px;border-radius:9px;background:linear-gradient(135deg,#FFE15A,#FF9A2A);display:flex;align-items:center;justify-content:center;transform:rotate(-8deg)">${icon('percent', 18, '#7A2A00', 3)}</div>`],
];

/* ---------------------------------------------------------------- header */
function header(t, o = {}) {
  const th = T[t];
  const eta = o.eta || '14 minutes';
  const tabs = TABS.map(([k, label, ic]) => {
    const on = k === t;
    return `<div class="ctab ${on ? 'on' : ''}" style="${on ? `--pn:${th.panel}` : ''}">
      <div class="ti">${ic()}</div><div class="tl" style="${on ? `color:${th.dark ? '#fff' : th.accent}` : ''}">${label}</div>
    </div>`;
  }).join('');
  return `<header style="position:relative;color:#fff">
  <div style="position:absolute;inset:0;background:linear-gradient(165deg,${th.g1} 0%,${th.g2} 100%);overflow:hidden">
    <div style="position:absolute;width:280px;height:280px;border-radius:50%;background:${th.glow};filter:blur(80px);opacity:.5;top:-140px;right:-60px"></div>
    <div style="position:absolute;width:200px;height:200px;border-radius:50%;background:${th.glow};filter:blur(70px);opacity:.22;top:120px;left:-80px"></div>
    ${o.deco || ''}
  </div>
  <div style="position:relative">
  ${statusBar(true)}
  <div class="px16 row between" style="align-items:flex-start;margin-top:2px;gap:10px">
    <div style="min-width:0;flex:1;white-space:nowrap">
      <div class="row gap6"><span class="f12 w7" style="opacity:.85;letter-spacing:.01em">${o.etaLabel || 'Glowvai in'}</span>${o.badge !== false ? `<span class="glass row gap4" style="height:20px;padding:0 7px;border-radius:999px;font-size:10px;font-weight:800;letter-spacing:.02em">${icon(o.badgeIcon || 'zap', 11, '#FFE15A', 2.8)}${o.badge || 'EXPRESS'}</span>` : ''}</div>
      <div class="w8 tnum" style="font-size:${eta.length > 12 ? 26 : 30}px;letter-spacing:-.045em;line-height:1.12;margin-top:1px">${eta}</div>
      <div class="row gap4 f13" style="margin-top:3px;opacity:.95"><span class="w8">HOME</span><span class="w5 ellipsis" style="max-width:190px">– A8 FF6, Vambay Colony, Vijayawada</span>${icon('chevron-down', 16, '#fff', 2.6)}</div>
    </div>
    <div class="row gap8" style="margin-top:4px">
      <div class="glass row gap6" style="height:40px;padding:0 12px 0 10px;border-radius:14px;white-space:nowrap">${icon('wallet', 17, '#fff', 2.2)}<span class="w8 f14 tnum">₹120</span></div>
      <div style="position:relative">${avatar(L.photo(o.avatar || 'w-white'), 44)}<span style="position:absolute;inset:0;border-radius:50%;box-shadow:inset 0 0 0 2px rgba(255,255,255,.65)"></span></div>
    </div>
  </div>
  <div class="px16 row gap8" style="margin-top:14px">
    <div class="row" style="flex:1;height:50px;background:#fff;border-radius:15px;padding:0 6px 0 14px;gap:10px;box-shadow:0 8px 20px -10px rgba(0,0,40,.45)">
      ${icon('search', 20, '#151A25', 2.3)}<span class="f14 w5 ellipsis" style="color:#6B7385;flex:1;min-width:0">Search <b style="color:#3A4152;font-weight:600">"${o.q || 'niacinamide serum'}"</b></span>
      <span style="width:1px;height:22px;background:#E6E9F0"></span><span style="padding:0 8px">${icon('mic', 20, th.accent === '#3D7BFF' ? '#0050FF' : th.accent, 2.2)}</span>
    </div>
    <div class="glass col center" style="width:56px;height:50px;border-radius:15px;gap:1px">${icon('scan-face', 20, '#fff', 2.2)}<span style="font-size:9.5px;font-weight:800;letter-spacing:.03em">SCAN</span></div>
  </div>
  <div class="ctabs" style="${t === 'deals' ? 'margin-left:-62px' : ''}">${tabs}</div>
  </div></header>`;
}

const css = `
.ctabs{display:flex;gap:2px;padding:14px 8px 0;margin-top:2px;width:max-content}
.ctab{width:70px;height:74px;display:flex;flex-direction:column;align-items:center;justify-content:flex-start;padding-top:8px;gap:5px;position:relative;border-radius:18px 18px 0 0}
.ctab .ti{height:38px;display:flex;align-items:flex-end;justify-content:center;opacity:.92}
.ctab .tl{font-size:12px;font-weight:700;color:rgba(255,255,255,.9);letter-spacing:-.01em}
.ctab.on{background:var(--pn);}
.ctab.on .ti{opacity:1}
.ctab.on .tl{font-weight:800}
.ctab.on::before,.ctab.on::after{content:"";position:absolute;bottom:0;width:18px;height:18px}
.ctab.on::before{left:-18px;background:radial-gradient(circle at 0 0,transparent 17.5px,var(--pn) 18px)}
.ctab.on::after{right:-18px;background:radial-gradient(circle at 100% 0,transparent 17.5px,var(--pn) 18px)}
.ctab:not(.on)+.ctab:not(.on)::before{content:"";position:absolute;left:-1px;top:22px;width:1px;height:28px;background:rgba(255,255,255,.22)}
.timer{display:inline-flex;gap:3px;align-items:center;font-weight:800;font-size:12px}
.timer b{min-width:24px;height:24px;border-radius:7px;background:#151A25;color:#fff;display:inline-flex;align-items:center;justify-content:center;font-size:12px}
.tile{border-radius:18px;position:relative;overflow:hidden}
.claimed{height:5px;border-radius:3px;background:#FFE3D9;overflow:hidden;margin-top:6px}
.claimed i{display:block;height:100%;background:linear-gradient(90deg,#FF7A45,#E5484D);border-radius:3px}
`;

/* ------------------------------------------------------------- sections */
function hero(o) {
  return `<div style="margin:6px 16px 0;height:${o.h || 176}px;border-radius:22px;overflow:hidden;position:relative;background:${o.bg};box-shadow:0 14px 30px -16px rgba(10,20,60,.35)">
    <img src="${o.img}" style="position:absolute;right:${o.imgR ?? 0}px;top:0;height:100%;width:${o.imgW || 230}px;object-fit:cover;object-position:${o.pos || 'center'}">
    <div style="position:absolute;inset:0;background:linear-gradient(90deg,${o.bg} 34%,${o.bg}00 72%)"></div>
    <div style="position:absolute;left:18px;top:18px;width:${o.tw || 200}px;color:${o.ink || '#151A25'}">
      <div class="row gap4" style="font-size:10.5px;font-weight:800;letter-spacing:.08em;opacity:.8">${o.kicker}</div>
      <div style="font-weight:800;font-size:${o.fs || 25}px;line-height:1.04;letter-spacing:-.045em;margin-top:6px">${o.title}</div>
      <div style="font-size:12.5px;font-weight:600;margin-top:7px;opacity:.82;line-height:1.35">${o.sub}</div>
      <div class="row gap6" style="margin-top:12px;height:34px;padding:0 14px;border-radius:999px;background:${o.ctaBg || '#151A25'};color:${o.ctaInk || '#fff'};font-size:12.5px;font-weight:800;width:max-content">${o.cta}${icon('arrow-right', 15, o.ctaInk || '#fff', 2.6)}</div>
    </div>
    ${o.badge || ''}
  </div>
  <div class="row center gap4" style="margin-top:10px">${[0, 1, 2, 3, 4].map((i) => `<i style="display:block;height:6px;border-radius:3px;width:${i === 0 ? 18 : 6}px;background:${i === 0 ? (o.dot || '#151A25') : 'rgba(21,26,37,.18)'}"></i>`).join('')}</div>`;
}

function lightning(o = {}) {
  const items = o.items || [[P.sheetmask, 99, 81], [P.lipbalm, 119, 64], [P.mist, 199, 88]];
  return `<div style="margin:16px 16px 0;background:#fff;border-radius:22px;padding:14px 14px 16px;box-shadow:0 1px 2px rgba(16,24,40,.05);position:relative;overflow:hidden">
    <div style="position:absolute;right:-30px;top:-40px;width:140px;height:140px;border-radius:50%;background:#FFE15A;filter:blur(50px);opacity:.45"></div>
    <div class="row between" style="position:relative">
      <div><div class="row gap6"><span style="width:26px;height:26px;border-radius:8px;background:linear-gradient(135deg,#FFD84D,#FF9A2A);display:flex;align-items:center;justify-content:center">${icon('zap', 15, '#6B2600', 2.8)}</span><span class="w8 f16" style="letter-spacing:-.02em">${o.title || 'Lightning deals'}</span></div>
      <div class="f12 muted w6" style="margin-top:3px">${o.sub || 'New drop every 3 hours · limited stock'}</div></div>
      <div class="col" style="align-items:flex-end"><span style="font-size:9.5px;font-weight:800;color:#E5484D;letter-spacing:.06em">ENDS IN</span><span class="timer tnum" style="margin-top:3px"><b>02</b>:<b>14</b>:<b>36</b></span></div>
    </div>
    <div class="row gap10" style="margin-top:12px;position:relative">
      ${items.map(([p, price, pct]) => `<div style="flex:1;min-width:0">
        <div style="height:98px;border-radius:14px;background:${p.tint};display:flex;align-items:flex-end;justify-content:center;position:relative;overflow:hidden">${packshot(p, 84)}
          <span style="position:absolute;top:6px;left:6px;background:#FFE15A;color:#151A25;border-radius:6px;padding:2px 6px;font-size:10.5px;font-weight:800">${rupee(price)}</span></div>
        <div class="f11 w6 ellipsis" style="margin-top:6px">${p.name}</div>
        <div class="claimed"><i style="width:${pct}%"></i></div>
        <div style="font-size:10px;font-weight:700;color:#E5484D;margin-top:3px">${pct}% claimed</div>
      </div>`).join('')}
    </div></div>`;
}

function shelf(title, sub, items, o = {}) {
  return `<div style="margin-top:${o.mt ?? 24}px">
    <div class="px16 row between" style="align-items:flex-end"><div><div class="sec-title" style="${o.ink ? `color:${o.ink}` : ''}">${title}</div>${sub ? `<div class="sec-sub" style="${o.ink ? 'color:rgba(255,255,255,.65)' : ''}">${sub}</div>` : ''}</div><span class="row f13 w8" style="color:${o.accent || '#0050FF'}">See all${icon('chevron-right', 16, o.accent || '#0050FF', 2.6)}</span></div>
    <div class="hscroll" style="margin-top:12px">${items.map((it) => productCard(it.p || it, { ...(o.card || {}), ...(it.o || {}) })).join('')}</div>
  </div>`;
}

function scanCard() {
  return `<div style="margin:24px 16px 0;border-radius:24px;padding:18px;position:relative;overflow:hidden;color:#fff;background:linear-gradient(140deg,#0A2B9C 0%,#0050FF 60%,#3A86FF 100%);box-shadow:0 18px 36px -18px rgba(0,60,220,.7)">
    <div style="position:absolute;right:-50px;top:-60px;width:220px;height:220px;border-radius:50%;background:#7FD4FF;filter:blur(60px);opacity:.45"></div>
    <div style="position:absolute;right:14px;top:22px">${blob(92, 'happy')}</div>
    <div style="position:relative;width:220px">
      <span class="glass row gap4" style="height:24px;padding:0 10px;border-radius:999px;font-size:10.5px;font-weight:800;letter-spacing:.06em;width:max-content">${icon('sparkles', 12, '#fff', 2.4)}FREE · 30 SECONDS</span>
      <div style="font-family:var(--f-display);font-weight:700;font-size:24px;line-height:1.05;letter-spacing:-.035em;margin-top:10px">Know your skin<br><span class="serif" style="font-family:var(--f-serif);font-weight:400;font-size:27px">before</span> you buy.</div>
      <div class="f12 w5" style="opacity:.85;margin-top:6px;line-height:1.4">A quick selfie maps hydration, texture, tone & clarity — then we match products to you.</div>
    </div>
    <div class="row gap6" style="margin-top:14px;position:relative">
      ${['Hydration', 'Texture', 'Tone', 'Clarity'].map((m) => `<span class="glass" style="height:28px;padding:0 10px;border-radius:999px;font-size:11.5px;font-weight:700;display:inline-flex;align-items:center">${m}</span>`).join('')}
    </div>
    <div class="row between" style="margin-top:14px;position:relative">
      <div class="row gap8" style="height:44px;padding:0 18px;border-radius:14px;background:#fff;color:#0050FF;font-weight:800;font-size:14px">${icon('scan-face', 19, '#0050FF', 2.3)}Start free scan</div>
      <span class="row gap4 f11 w6" style="opacity:.85">${icon('lock', 13, '#fff', 2.2)}Processed on your phone</span>
    </div>
  </div>`;
}

function concernGrid(o = {}) {
  const items = o.items || [
    ['Acne &<br>breakouts', P.salicylic, '#E4F6F1'], ['Dark spots', P.vitc, '#FFF0E0'], ['Dry, tight<br>skin', P.hydrator, '#E8F3FF'], ['Oily skin', P.niacin, '#EAF0FF'],
    ['Tan<br>removal', P.ubtan, '#FFF4DB'], ['Hair fall', P.shampoo, '#F0ECFF'], ['Beard care', P.mBeardoil, '#F6ECDF'], ['Lip care', P.lipbalm, '#FFEDF2'],
  ];
  return `<div style="margin-top:${o.mt ?? 26}px" class="px16">
    <div class="row"><span class="sec-title">${o.title || 'Shop by concern'}</span><span class="dash-line"></span></div>
    <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:10px 8px;margin-top:14px">
      ${items.map(([n, p, bg]) => `<div class="col" style="align-items:center"><div class="tile" style="width:80px;height:80px;background:${bg};display:flex;align-items:flex-end;justify-content:center">${packshot(p, 70)}</div><div class="f12 w7" style="text-align:center;margin-top:6px;line-height:1.2">${n}</div></div>`).join('')}
    </div></div>`;
}

function categoryTiles() {
  const c = [
    ['Face wash &<br>cleansers', [P.cleanser, P.ubtan], '#E6F6EF'], ['Serums', [P.niacin, P.vitc], '#EAF0FF'], ['Sunscreen', [P.spf, P.mSpf], '#FFF5E0'],
    ['Moisturisers', [P.ceramide, P.hydrator], '#EEF1FF'], ['Lipsticks', [P.lip, P.lip2], '#FBEAEE'], ['Men\'s<br>grooming', [P.mTrimmer, P.mFacewash], '#EBEEF4'],
  ];
  return `<div class="px16" style="margin-top:26px">
    <div class="row"><span class="sec-title">Explore categories</span><span class="dash-line"></span></div>
    <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:14px">
      ${c.map(([n, ps, bg]) => `<div class="tile" style="height:122px;background:${bg};padding:10px 10px 0">
        <div class="f13 w8" style="line-height:1.18;letter-spacing:-.01em">${n}</div>
        <div style="position:absolute;bottom:-4px;right:2px;display:flex;align-items:flex-end">${packshot(ps[1], 58)}<span style="margin-left:-22px">${packshot(ps[0], 72)}</span></div>
      </div>`).join('')}
    </div></div>`;
}

function routineCard() {
  const steps = [[P.cleanser, 'Cleanse'], [P.niacin, 'Treat'], [P.hydrator, 'Moisturise'], [P.spf, 'Protect']];
  return `<div style="margin:26px 16px 0;border-radius:24px;background:#fff;padding:16px;border:1px solid #E6E9F0;position:relative;overflow:hidden">
    <div class="row between"><div><div class="f11 w8" style="color:#0050FF;letter-spacing:.08em">ROUTINE BUNDLE</div><div class="w8 f18" style="letter-spacing:-.02em;margin-top:3px">Your 4-step winter routine</div></div>
    <span class="pill" style="background:#E7F8F0;color:#0E9F6E;height:24px;font-size:11.5px">SAVE 20%</span></div>
    <div class="row" style="margin-top:14px;gap:6px">
      ${steps.map(([p, s], i) => `<div class="col" style="flex:1;align-items:center"><div style="width:100%;height:84px;border-radius:14px;background:${p.tint};display:flex;align-items:flex-end;justify-content:center">${packshot(p, 74)}</div><div class="row gap4 f11 w7" style="margin-top:6px"><span style="width:16px;height:16px;border-radius:50%;background:#151A25;color:#fff;font-size:9px;display:inline-flex;align-items:center;justify-content:center">${i + 1}</span>${s}</div></div>`).join('')}
    </div>
    <div class="row between" style="margin-top:14px;padding-top:14px;border-top:1px dashed #E1E5EE">
      <div><span class="w8 f18">₹1,639</span> <span class="strike f13">₹2,046</span><div class="f11 muted w6">Free delivery · Beauty Protect included</div></div>
      <div class="btn btn-primary btn-sm" style="height:40px">Add all 4</div>
    </div></div>`;
}

function brands() {
  const b = [['Glowvai Lab', '#0050FF', '#E9F0FF'], ['Dermaroot', '#1B6B57', '#E4F6F1'], ['NORTHMAN', '#151A25', '#ECEFF4'], ['Velvetine', '#B8475F', '#FBEAEE'], ['Kesar & Co.', '#B1600F', '#FFF0DD']];
  return `<div style="margin-top:26px"><div class="px16 row"><span class="sec-title">Brands you'll love</span><span class="dash-line"></span></div>
  <div class="hscroll" style="margin-top:14px">${b.map(([n, c, bg]) => `<div style="width:96px;height:96px;flex:none;border-radius:20px;background:${bg};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;border:1px solid rgba(0,0,0,.03)"><span style="font-family:var(--f-display);font-weight:700;font-size:12.5px;color:${c};letter-spacing:-.02em;text-align:center;line-height:1.1;padding:0 6px">${n}</span><span style="font-size:10px;font-weight:800;color:${c};opacity:.7">UP TO 30% OFF</span></div>`).join('')}</div></div>`;
}

function trustStrip() {
  return `<div style="margin:26px 16px 0;display:grid;grid-template-columns:repeat(3,1fr);gap:8px">
    ${[['shield-check', '100% genuine', 'Sourced from brands'], ['rotate-ccw', '14-day promise', 'Skin satisfaction'], ['bike', 'Express delivery', 'Across Vijayawada']].map(([i, a, b]) => `<div style="background:#fff;border-radius:16px;padding:12px 10px;border:1px solid #E6E9F0"><span style="width:32px;height:32px;border-radius:10px;background:#E9F0FF;display:flex;align-items:center;justify-content:center">${icon(i, 17, '#0050FF', 2.2)}</span><div class="f12 w8" style="margin-top:8px">${a}</div><div class="f10 muted w6" style="margin-top:2px">${b}</div></div>`).join('')}
  </div>`;
}

function footer() {
  return `<div style="padding:34px 16px 190px;position:relative">
    <div style="font-family:var(--f-display);font-weight:800;font-size:64px;letter-spacing:-.06em;line-height:.9;color:#DDE3EE">glowvai</div>
    <div class="f15 w7" style="color:#AEB6C6;margin-top:10px">Beauty, understood.<br><span class="serif" style="font-size:20px">Made with love</span> in Vijayawada <span style="display:inline-block;vertical-align:-2px">${icon('heart', 15, '#E5484D', 2.4)}</span></div>
  </div>`;
}

/* ---------------------------------------------------------- theme bodies */
function bodyFor(t, o = {}) {
  const th = T[t];
  let top = '', rest = '';
  if (t === 'foryou') {
    const women = o.gender !== 'men';
    top = hero(women ? {
      bg: '#F7D9D6', img: photo('w-hero-pink'), imgW: 220, pos: '50% 20%', kicker: `${icon('snowflake', 12, '#151A25', 2.4)} WINTER SKIN RESET`,
      title: 'Dry skin?<br>We\'ve got you.', sub: 'Barrier-repair picks<br>from ₹199', cta: 'Shop the edit',
    } : {
      bg: '#DCE6F2', img: photo('m-hero'), imgW: 230, pos: '50% 18%', kicker: `${icon('snowflake', 12, '#151A25', 2.4)} WINTER GROOMING`,
      title: 'No more<br>flaky beard.', sub: 'Beard oils & face washes<br>from ₹249', cta: 'Shop men',
    }) + lightning(women ? {} : { items: [[P.mFacewash, 179, 77], [P.mDeo, 199, 62], [P.mSpf, 249, 85]] });
    rest = scanCard() +
      shelf(women ? 'Picked for your skin' : 'Picked for you', 'Based on your last scan · combination skin', (women ? [P.niacin, P.ceramide, P.spf, P.toner] : [P.mFacewash, P.mSpf, P.salicylic, P.mBeardoil]).map((p, i) => ({ p, o: { match: [96, 92, 90, 87][i], qty: i === 0 ? 1 : 0 } }))) +
      concernGrid() + categoryTiles() + routineCard() +
      shelf('Bestsellers in Vijayawada', 'Ordered 1,200+ times this week', [P.spf, P.kajal, P.lipbalm, P.cleanser].map((p) => ({ p, o: { showRating: true } }))) +
      brands() + trustStrip() + footer();
  }
  if (t === 'skin') {
    top = hero({ bg: '#CFEDEA', img: photo('p-dropper'), imgW: 210, pos: 'center', kicker: `${icon('droplet', 12, '#063B40', 2.4)} SERUM WEEK`, ink: '#063B40', title: 'Buy any 2 serums,<br>save 15%', sub: 'Niacinamide, Vitamin C,<br>Salicylic & more', cta: 'Build your pair', ctaBg: '#063B40', dot: '#063B40' }) +
      shelf('Top serums right now', null, [P.niacin, P.vitc, P.salicylic, P.kesar].map((p, i) => ({ p, o: { left: i === 1 ? 3 : 0 } })), { mt: 16, accent: '#008896' });
    rest = concernGrid({ title: 'Your skin type, sorted', items: [['Oily', P.niacin, '#E1F6F4'], ['Dry', P.hydrator, '#E8F3FF'], ['Combination', P.toner, '#F2EEFF'], ['Sensitive', P.ceramide, '#EEF1FF'], ['Acne-prone', P.salicylic, '#E4F6F1'], ['Dull', P.vitc, '#FFF0E0'], ['Ageing', P.kesar, '#FFF0DD'], ['Tanned', P.ubtan, '#FFF4DB']] }) + scanCard() + footer();
  }
  if (t === 'men') {
    top = hero({ bg: '#1A2647', img: photo('m-beardtrim'), imgW: 220, pos: '40% 40%', ink: '#fff', kicker: `${icon('scissors', 12, '#fff', 2.4)} THE GROOMING EDIT`, title: 'Sharp in<br>12 minutes.', sub: 'Trimmers, beard oils &<br>face washes for men', cta: 'Shop grooming', ctaBg: '#fff', ctaInk: '#0B1630', dot: '#fff' }) +
      `<div class="px16 row gap8" style="margin-top:16px">${[['Beard', P.mBeardoil], ['Face wash', P.mFacewash], ['Trimmers', P.mTrimmer], ['Hair styling', P.mWax]].map(([n, p]) => `<div style="flex:1;height:96px;border-radius:16px;background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.1);display:flex;flex-direction:column;align-items:center;justify-content:flex-end;overflow:hidden;padding-bottom:6px">${packshot(p, 60)}<span class="f11 w7" style="color:#fff;margin-top:4px">${n}</span></div>`).join('')}</div>` +
      shelf('Under ₹299 for him', null, [P.mFacewash, P.mDeo, P.lipbalm, P.mWax].map((p) => ({ p })), { mt: 22, ink: '#fff', accent: '#7FA8FF' }) + '<div style="height:22px"></div>';
    rest = scanCard() + footer();
  }
  if (t === 'makeup') {
    top = hero({ bg: '#F3D2CF', img: photo('w-redlip'), imgW: 210, pos: '50% 25%', kicker: `${icon('sparkles', 12, '#5A0F25', 2.4)} SHAADI SEASON GLAM`, ink: '#4A0B1F', title: 'Lipstick that<br>lasts the baraat.', sub: '16-hour matte shades<br>from ₹299', cta: 'Find your shade', ctaBg: '#4A0B1F', dot: '#4A0B1F' }) +
      `<div class="px16" style="margin-top:16px"><div class="row" style="gap:8px">${[['#B8475F', 'Chai Rose'], ['#A3261F', 'Brick Red'], ['#C76B5A', 'Nude Pecan'], ['#7D1E3C', 'Berry Wine'], ['#E06A7A', 'Guava']].map(([c, n], i) => `<div class="col" style="align-items:center;flex:1"><span style="width:52px;height:52px;border-radius:50%;background:radial-gradient(circle at 35% 30%,${L.shade(c, 35)},${c} 60%,${L.shade(c, -25)});${i === 0 ? 'box-shadow:0 0 0 3px #FFECF2,0 0 0 5px #D6336C' : ''}"></span><span class="f11 w7" style="margin-top:6px">${n}</span></div>`).join('')}</div></div>` +
      shelf('Bridal kit essentials', null, [P.lip, P.compact, P.kajal, P.tint].map((p) => ({ p, o: { showRating: true } })), { mt: 20, accent: '#D6336C' });
    rest = footer();
  }
  if (t === 'hair') {
    top = hero({ bg: '#E6DFFF', img: photo('p-hair'), imgW: 210, pos: '50% 30%', kicker: `${icon('leaf', 12, '#2A1670', 2.4)} 30-DAY HAIR RITUAL`, ink: '#2A1670', title: 'Hair fall?<br>Start tonight.', sub: 'Rosemary, onion & biotin<br>care from ₹299', cta: 'Start the ritual', ctaBg: '#2A1670', dot: '#2A1670' }) +
      shelf('Hair fall heroes', null, [P.shampoo, P.hairoil, P.serumHair, P.mWax].map((p) => ({ p })), { mt: 16, accent: '#5B3DF5' });
    rest = footer();
  }
  if (t === 'deals') {
    top = `<div class="px16" style="margin-top:6px"><div style="border-radius:22px;padding:16px;background:linear-gradient(135deg,#FFE15A,#FFB23F);position:relative;overflow:hidden;height:172px">
        <div style="font-size:10.5px;font-weight:800;letter-spacing:.08em;color:#6B2600">THE ₹99 STORE · TODAY ONLY</div>
        <div style="font-family:var(--f-display);font-weight:700;font-size:40px;line-height:.95;letter-spacing:-.05em;color:#3B1500;margin-top:8px">Everything<br>₹99.</div>
        <div class="row gap6" style="margin-top:12px"><span class="timer tnum"><b>05</b>:<b>42</b>:<b>18</b></span><span class="f11 w8" style="color:#6B2600">left</span></div>
        <div style="position:absolute;right:4px;bottom:-6px;display:flex;align-items:flex-end">${packshot(P.sheetmask, 108)}<span style="margin-left:-34px">${packshot(P.lipbalm, 86)}</span></div>
      </div></div>` + lightning({ title: 'Flash sale · 50% off', sub: 'Price drops every hour till 11 PM', items: [[P.toner, 175, 91], [P.vitc, 322, 74], [P.ceramide, 212, 69]] });
    rest = shelf('Bank & UPI offers', null, [P.spf, P.niacin, P.hydrator].map((p) => ({ p })), { mt: 22 }) + footer();
  }
  if (t === 'xmas') {
    top = hero({ bg: '#0F4A36', img: photo('p-spa'), imgW: 200, pos: 'center', ink: '#FFF6E8', kicker: `${icon('gift', 12, '#FFD36B', 2.4)} THE GLOW GIFT SHOP`, title: 'Gifts that<br>glow.', sub: 'Curated sets from ₹499 ·<br>free gift wrap', cta: 'Shop gift sets', ctaBg: '#FFD36B', ctaInk: '#0B3D2E', dot: '#C62F2F' }) +
      lightning({ title: '12 days of Glow', sub: 'A new surprise deal every day till 25 Dec', items: [[P.kesar, 499, 83], [P.lip, 249, 71], [P.bodylotion, 199, 66]] });
    rest = shelf('Gift sets under ₹999', null, [P.bodylotion, P.lip, P.kesar, P.mist].map((p) => ({ p })), { accent: '#C62F2F' }) + footer();
  }
  return `<section style="background:linear-gradient(180deg,${th.panel} 0%,${th.panel} 70%,${th.panel2} 100%);padding:8px 0 16px;margin-top:-1px;${th.dark ? 'color:#fff' : ''}">${top}</section><section style="background:${th.panel2}">${rest}</section>`;
}

function home(t, o = {}) {
  return `${header(t, o)}${bodyFor(t, o)}${o.noCart ? '' : viewCart({ bottom: o.long ? undefined : 100 })}${bottomNav('home')}`;
}

/* --------------------------------------------------------- extra pieces */
const xmasDeco = `${Array.from({ length: 26 }, (_, i) => `<i style="position:absolute;left:${(i * 37) % 390}px;top:${(i * 53) % 330}px;width:${3 + (i % 3)}px;height:${3 + (i % 3)}px;border-radius:50%;background:#fff;opacity:${0.25 + (i % 4) * 0.12}"></i>`).join('')}
<svg style="position:absolute;left:0;top:0" width="390" height="40" viewBox="0 0 390 40"><path d="M0 6 Q 48 30 97 8 T 195 8 T 292 8 T 390 8" stroke="#FFD36B" stroke-width="1.2" fill="none" opacity=".7"/>${Array.from({ length: 14 }, (_, i) => `<circle cx="${14 + i * 28}" cy="${12 + Math.abs(Math.sin(i * 1.1)) * 10}" r="3.4" fill="${['#FFD36B', '#FF6B6B', '#fff'][i % 3]}"/>`).join('')}</svg>`;

function addressSheet() {
  const addr = (ic, t, a, on, tag) => `<div class="row gap12" style="padding:14px;border-radius:18px;border:1.5px solid ${on ? '#0050FF' : '#E6E9F0'};background:${on ? '#F1F5FF' : '#fff'};margin-top:10px">
    <span style="width:40px;height:40px;border-radius:12px;background:${on ? '#0050FF' : '#F1F3F8'};display:flex;align-items:center;justify-content:center">${icon(ic, 19, on ? '#fff' : '#3A4152', 2.2)}</span>
    <div style="flex:1;min-width:0"><div class="row gap6"><span class="w8 f15">${t}</span>${tag || ''}</div><div class="f12 muted w5" style="margin-top:2px;line-height:1.4">${a}</div></div>
    ${on ? icon('circle-check', 22, '#0050FF', 2.4) : icon('ellipsis-vertical', 20, '#9AA1B2', 2)}</div>`;
  return sheet(home('foryou'), `
    <div class="w8 f20" style="letter-spacing:-.02em">Where should we deliver?</div>
    <div class="row gap8 input" style="margin-top:14px;height:50px">${icon('search', 19, '#6B7385', 2.2)}<span class="ph f14">Search area, street, landmark…</span></div>
    <div class="row gap10" style="margin-top:12px;padding:12px 14px;border-radius:16px;background:#F1F5FF;color:#0050FF"><span>${icon('locate-fixed', 20, '#0050FF', 2.3)}</span><div style="flex:1"><div class="w8 f14">Use my current location</div><div class="f12 w5" style="color:#3D6BD6">Benz Circle, Vijayawada · GPS on</div></div>${icon('chevron-right', 18, '#0050FF', 2.4)}</div>
    <div class="row between" style="margin-top:20px"><span class="f12 w8 muted" style="letter-spacing:.06em">SAVED ADDRESSES</span><span class="f13 w8 blue row gap4">${icon('plus', 15, '#0050FF', 2.8)}Add new</span></div>
    ${addr('house', 'Home', 'A8 FF6, Vambay Colony A Block, Vijayawada 520012', true, '<span class="pill" style="background:#E7F8F0;color:#0E9F6E">14 MINS</span>')}
    ${addr('building-2', 'Office', '3rd floor, Sri Sai Towers, MG Road, Labbipet', false, '<span class="pill" style="background:#E7F8F0;color:#0E9F6E">18 MINS</span>')}
    ${addr('graduation-cap', 'Hostel', 'Girls hostel B, KL University, Vaddeswaram', false, '<span class="pill" style="background:#FFF6E5;color:#B7791F">STANDARD · TOMORROW</span>')}
  `, { h: 560 });
}

function walletSheet() {
  return sheet(home('foryou'), `
    <div class="row between"><div><div class="f12 w8 muted" style="letter-spacing:.06em">GLOW CASH</div><div class="w8 tnum" style="font-size:36px;letter-spacing:-.04em;margin-top:2px">₹120</div></div>
    <div style="width:64px;height:64px;border-radius:20px;background:linear-gradient(135deg,#0050FF,#7FD4FF);display:flex;align-items:center;justify-content:center;box-shadow:var(--sh-blue)">${icon('wallet', 30, '#fff', 2)}</div></div>
    <div class="f13 muted w5" style="margin-top:4px">Use up to ₹50 on every order above ₹299</div>
    <div style="margin-top:16px;border-radius:18px;background:#F5F7FB;padding:4px 0">
      ${[['gift', 'Referral reward · Priya joined', '+₹50', 'Today', '#0E9F6E'], ['shopping-bag', 'Used on order #GV2841', '−₹50', '26 Nov', '#151A25'], ['badge-percent', 'Cashback · first scan bonus', '+₹100', '22 Nov', '#0E9F6E'], ['clock', 'Expired · welcome bonus', '−₹30', '20 Nov', '#9AA1B2']].map(([i, t, a, d, c]) => `<div class="list-row" style="padding:12px 14px"><span style="width:36px;height:36px;border-radius:11px;background:#fff;display:flex;align-items:center;justify-content:center">${icon(i, 17, '#3A4152', 2)}</span><div style="flex:1"><div class="f13 w7">${t}</div><div class="f11 muted w5">${d}</div></div><span class="w8 f14 tnum" style="color:${c}">${a}</span></div>`).join('')}
    </div>
    <div class="row gap10" style="margin-top:16px"><div class="btn btn-ghost btn-md" style="flex:1">How it works</div><div class="btn btn-primary btn-md" style="flex:1.3">${icon('users', 18, '#fff', 2.2)}Invite & earn ₹50</div></div>
  `, { h: 520 });
}

function fomoSheet() {
  return sheet(home('foryou'), `
    <div class="row gap12"><div style="width:96px;height:110px;border-radius:18px;background:${P.spf.tint};display:flex;align-items:flex-end;justify-content:center;flex:none">${packshot(P.spf, 100)}</div>
    <div style="flex:1"><span class="pill" style="background:#FDEDEE;color:#E5484D">${icon('flame', 11, '#E5484D', 2.6)} SELLING FAST</span><div class="w8 f16" style="margin-top:6px;line-height:1.3">${P.spf.name}</div><div class="f12 muted w5 mt4">${P.spf.size}</div>
    <div class="row gap6 mt8"><span class="w8 f20">₹449</span><span class="strike f13">₹749</span><span class="pill" style="background:#E7F8F0;color:#0E9F6E">40% OFF</span></div></div></div>
    <div style="margin-top:16px;border-radius:18px;padding:14px;background:linear-gradient(135deg,#FFF7D6,#FFE9C7)">
      <div class="row between"><span class="w8 f14">Deal price ends in</span><span class="timer tnum"><b>00</b>:<b>18</b>:<b>42</b></span></div>
      <div class="claimed" style="height:8px;margin-top:12px;background:#FFE1CC"><i style="width:86%"></i></div>
      <div class="row between f12 w7" style="margin-top:6px"><span style="color:#C2410C">86% claimed</span><span class="muted">Only 7 left near you</span></div>
    </div>
    <div class="row gap8" style="margin-top:14px">${avatar(photo('w-smile'), 26)}<span style="margin-left:-14px">${avatar(photo('m-glasses'), 26)}</span><span style="margin-left:-14px">${avatar(photo('w-denim'), 26)}</span><span class="f12 w6 muted">38 people in Benz Circle bought this today</span></div>
    <div class="row gap10" style="margin-top:18px"><div class="btn btn-ghost btn-md" style="width:56px;flex:none">${icon('heart', 20, '#151A25', 2.2)}</div><div class="btn btn-primary btn-md" style="flex:1">Add to cart · ₹449</div></div>
  `, { h: 470 });
}

function storeClosed() {
  return `${header('foryou', { eta: 'Tomorrow, 9 AM', etaLabel: 'Delivering', badge: 'CLOSED', badgeIcon: 'moon' })}
  <section style="background:#E9F0FF;padding:8px 0 16px">
    <div style="margin:6px 16px 0;border-radius:22px;background:linear-gradient(140deg,#0B1A4A,#1B3A8F);padding:18px;color:#fff;position:relative;overflow:hidden;height:170px">
      <div style="position:absolute;right:-40px;top:-50px;width:200px;height:200px;border-radius:50%;background:#7FA8FF;filter:blur(60px);opacity:.35"></div>
      ${Array.from({ length: 14 }, (_, i) => `<i style="position:absolute;left:${170 + (i * 47) % 200}px;top:${12 + (i * 29) % 140}px;width:3px;height:3px;border-radius:50%;background:#fff;opacity:${.3 + (i % 3) * .2}"></i>`).join('')}
      <div style="position:absolute;right:20px;top:34px">${blob(96, 'happy')}</div>
      <div style="position:relative;width:210px"><div class="row gap6 f11 w8" style="letter-spacing:.08em;opacity:.8">${icon('moon', 13, '#FFE15A', 2.4)} STORES CLOSED · 11 PM – 8 AM</div>
      <div style="font-weight:800;font-size:24px;line-height:1.08;letter-spacing:-.04em;margin-top:8px">Order now,<br>wake up to it.</div>
      <div class="f12 w5" style="opacity:.8;margin-top:6px">First slot tomorrow 9–10 AM. Your night routine can start today with a scan.</div></div>
    </div>
    <div class="px16 row gap10" style="margin-top:14px">
      ${[['calendar-clock', 'Schedule', 'Pick a morning slot'], ['scan-face', 'Scan tonight', 'Night is perfect light-free? No—use a lamp']].slice(0, 1).map(() => '').join('')}
      <div style="flex:1;background:#fff;border-radius:18px;padding:14px;border:1px solid #E6E9F0"><span style="width:34px;height:34px;border-radius:10px;background:#E9F0FF;display:flex;align-items:center;justify-content:center">${icon('calendar-clock', 18, '#0050FF', 2.2)}</span><div class="w8 f14" style="margin-top:8px">Schedule delivery</div><div class="f11 muted w6 mt4">9 AM · 10 AM · 11 AM slots</div></div>
      <div style="flex:1;background:#fff;border-radius:18px;padding:14px;border:1px solid #E6E9F0"><span style="width:34px;height:34px;border-radius:10px;background:#E9F0FF;display:flex;align-items:center;justify-content:center">${icon('bell-ring', 18, '#0050FF', 2.2)}</span><div class="w8 f14" style="margin-top:8px">Remind me at 8 AM</div><div class="f11 muted w6 mt4">When Express opens</div></div>
    </div>
  </section>
  <section style="background:#F5F7FB">${shelf('Night routine heroes', 'Delivered tomorrow morning', [P.kesar, P.ceramide, P.lipbalm, P.sheetmask].map((p) => ({ p, o: { eta: 'TMRW 9 AM' } })), { mt: 18 })}</section>
  ${bottomNav('home')}`;
}

module.exports = [
  { id: '030', slug: 'home-for-you-women', title: 'Home — For You (women)', html: home('foryou'), css },
  { id: '031', slug: 'home-for-you-full-scroll', title: 'Home — For You full scroll', html: home('foryou', { long: true }), css, long: true },
  { id: '032', slug: 'home-for-you-men', title: 'Home — For You (men)', html: home('foryou', { gender: 'men', avatar: 'm-glasses', q: 'beard oil' }), css },
  { id: '033', slug: 'home-tab-skincare', title: 'Home — Skincare tab', html: home('skin', { q: 'vitamin c serum' }), css },
  { id: '034', slug: 'home-tab-men', title: 'Home — Men tab', html: home('men', { avatar: 'm-glasses', q: 'trimmer', eta: '12 minutes' }), css },
  { id: '035', slug: 'home-tab-makeup', title: 'Home — Makeup tab', html: home('makeup', { q: 'matte lipstick' }), css },
  { id: '036', slug: 'home-tab-hair', title: 'Home — Hair tab', html: home('hair', { q: 'rosemary oil' }), css },
  { id: '037', slug: 'home-tab-deals', title: 'Home — Deals tab', html: home('deals', { q: '₹99 store' }), css },
  { id: '038', slug: 'home-christmas-theme', title: 'Home — Christmas theme (seasonal skin)', html: home('xmas', { deco: xmasDeco, q: 'gift sets', badge: 'Gift wrap free', badgeIcon: 'gift' }), css },
  { id: '039', slug: 'home-address-switcher', title: 'Home — Address switcher', html: addressSheet(), css },
  { id: '040', slug: 'home-glow-cash-sheet', title: 'Home — Glow Cash sheet', html: walletSheet(), css },
  { id: '041', slug: 'home-fomo-deal-sheet', title: 'Home — FOMO deal sheet', html: fomoSheet(), css },
  { id: '042', slug: 'home-store-closed', title: 'Home — Late night / store closed', html: storeClosed(), css },
];
module.exports.helpers = { header, home, hero, lightning, shelf, scanCard, concernGrid, categoryTiles, routineCard, css, T };
