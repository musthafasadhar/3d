const L = require('../lib');
const { icon, statusBar, productCard, packshot, P, photo, char, blob, bottomNav, viewCart, rupee, starFill, sheet, avatar, homeInd, topBar, off } = L;

const css = `
.sbar{height:48px;flex:1;background:#fff;border-radius:15px;border:1.5px solid #E6E9F0;display:flex;align-items:center;gap:10px;padding:0 12px;font-size:14.5px;font-weight:600}
.sbar.focus{border-color:#0050FF;box-shadow:0 0 0 4px rgba(0,80,255,.1)}
.caret{display:inline-block;width:2px;height:19px;background:#0050FF;border-radius:1px;margin-left:1px;vertical-align:-4px}
.rchip{display:inline-flex;align-items:center;gap:6px;height:34px;padding:0 12px;border-radius:12px;background:#fff;border:1px solid #E6E9F0;font-size:13px;font-weight:600;color:#3A4152;white-space:nowrap}
.fchip{display:inline-flex;align-items:center;gap:5px;height:34px;padding:0 12px;border-radius:999px;background:#fff;border:1px solid #E1E5EE;font-size:12.5px;font-weight:700;color:#3A4152;white-space:nowrap;flex:none}
.fchip.on{background:#E9F0FF;border-color:#B9CFFF;color:#0050FF}
.sh{font-size:12px;font-weight:800;color:#6B7385;letter-spacing:.07em}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:16px 12px;padding:0 16px}
.grid2 .pc .shot{height:160px}
.timer{display:inline-flex;gap:3px;align-items:center;font-weight:800;font-size:12px}
.timer b{min-width:24px;height:24px;border-radius:7px;background:#151A25;color:#fff;display:inline-flex;align-items:center;justify-content:center;font-size:12px}
.claimed{height:5px;border-radius:3px;background:#FFE3D9;overflow:hidden;margin-top:6px}
.claimed i{display:block;height:100%;background:linear-gradient(90deg,#FF7A45,#E5484D);border-radius:3px}
.tile{border-radius:18px;position:relative;overflow:hidden}

.pc .add{white-space:nowrap}
`;

const searchTop = (q, o = {}) => `${statusBar()}
  <div class="row gap8" style="padding:4px 16px 0 8px">
    <div class="iconbtn">${icon('arrow-left', 22, '#151A25', 2.2)}</div>
    <div class="sbar ${o.focus ? 'focus' : ''}">${icon('search', 19, '#151A25', 2.3)}
      <span class="ellipsis" style="flex:1;${q ? '' : 'color:#9AA1B2;font-weight:500'}">${q || 'Search "niacinamide serum"'}${o.caret ? '<i class="caret"></i>' : ''}</span>
      ${q && o.clear !== false ? `<span style="width:22px;height:22px;border-radius:50%;background:#E6E9F0;display:flex;align-items:center;justify-content:center">${icon('x', 13, '#3A4152', 2.8)}</span>` : ''}
      <span style="width:1px;height:22px;background:#E6E9F0"></span>${icon('mic', 19, '#0050FF', 2.2)}
    </div>
  </div>`;

const thumb = (p, s = 48, r = 12) => `<div style="width:${s}px;height:${s}px;border-radius:${r}px;background:${p.tint};display:flex;align-items:flex-end;justify-content:center;flex:none;overflow:hidden">${packshot(p, s * 0.92)}</div>`;

/* 043 search landing */
function s043() {
  const recent = ['niacinamide serum', 'sunscreen for oily skin', 'kajal', 'beard oil'];
  const trend = [['Vitamin C serum', '+42%'], ['Lip tint', '+31%'], ['Ceramide cream', '+28%'], ['Rosemary oil', '+24%'], ['Matte SPF', '+19%'], ['Ubtan wash', '+15%']];
  const concerns = [['droplets', 'Acne'], ['sun', 'Tan'], ['circle-dot', 'Spots'], ['snowflake', 'Dry skin'], ['flame', 'Oily skin'], ['wind', 'Hair fall']];
  return `${searchTop('', { focus: true, caret: false })}
  <div class="px16" style="margin-top:18px">
    <div class="row between"><span class="sh">RECENT SEARCHES</span><span class="f12 w7 muted">Clear</span></div>
    <div class="row" style="flex-wrap:wrap;gap:8px;margin-top:10px">${recent.map((r) => `<span class="rchip">${icon('history', 14, '#9AA1B2', 2.2)}${r}</span>`).join('')}</div>
  </div>
  <div style="margin:18px 16px 0;border-radius:20px;padding:14px;background:linear-gradient(135deg,#0A2B9C,#0050FF 70%,#3A86FF);color:#fff;position:relative;overflow:hidden">
    <div style="position:absolute;right:-30px;top:-40px;width:160px;height:160px;border-radius:50%;background:#7FD4FF;filter:blur(50px);opacity:.45"></div>
    <div class="row gap12" style="position:relative">${blob(52, 'happy')}
      <div style="flex:1"><div class="w8 f15">Not sure what to search?</div><div class="f12 w5" style="opacity:.85;margin-top:2px">Scan your face — we'll search for you.</div></div>
      <span class="glass row center" style="width:38px;height:38px;border-radius:12px">${icon('scan-face', 19, '#fff', 2.2)}</span></div>
  </div>
  <div class="px16" style="margin-top:20px">
    <div class="sh">SEARCH BY CONCERN</div>
    <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:10px">${concerns.map(([i, t]) => `<div class="row gap8" style="height:46px;padding:0 10px;border-radius:14px;background:#fff;border:1px solid #E6E9F0"><span style="width:28px;height:28px;border-radius:9px;background:#E9F0FF;display:flex;align-items:center;justify-content:center">${icon(i, 15, '#0050FF', 2.3)}</span><span class="f12 w7">${t}</span></div>`).join('')}</div>
  </div>
  <div class="px16" style="margin-top:20px">
    <div class="row gap6"><span class="sh">TRENDING IN VIJAYAWADA</span>${icon('trending-up', 14, '#E5484D', 2.6)}</div>
    <div style="margin-top:8px;background:#fff;border-radius:18px;border:1px solid #E6E9F0;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr)">
      ${trend.map(([t, d], i) => `<div class="row gap8" style="padding:12px;${i % 2 ? '' : 'border-right:1px solid #EEF1F6;'}${i > 1 ? 'border-top:1px solid #EEF1F6' : ''}"><span class="w8 f13" style="color:#B9CFFF;width:14px">${i + 1}</span><span class="f12 w7 ellipsis" style="flex:1;min-width:0">${t}</span><span style="font-size:10px;font-weight:800;color:#0E9F6E;flex:none">${d}</span></div>`).join('')}
    </div>
  </div>
  <div class="px16" style="margin-top:20px">
    <div class="sh">POPULAR BRANDS</div>
    <div class="row gap8" style="margin-top:10px">${[['Glowvai Lab', '#0050FF', '#E9F0FF'], ['Dermaroot', '#1B6B57', '#E4F6F1'], ['NORTHMAN', '#151A25', '#ECEFF4'], ['Velvetine', '#B8475F', '#FBEAEE']].map(([n, c, bg]) => `<div style="flex:1;height:54px;border-radius:14px;background:${bg};display:flex;align-items:center;justify-content:center;font-family:var(--f-display);font-weight:700;font-size:11.5px;color:${c};text-align:center;line-height:1.05;padding:0 4px">${n}</div>`).join('')}</div>
  </div>
  <div class="px16" style="margin-top:20px"><div class="sh">RECENTLY VIEWED</div>
    <div class="row gap10" style="margin-top:10px">${[P.vitc, P.ceramide, P.lip, P.mist, P.spf].map((p) => `<div style="width:64px;flex:none">${thumb(p, 64, 16)}<div style="font-size:11px;font-weight:800;margin-top:5px">${rupee(p.price)}</div></div>`).join('')}</div>
  </div>
  ${homeInd()}`;
}

/* 044 typing */
function qwerty() {
  const rows = ['qwertyuiop', 'asdfghjkl', 'zxcvbnm'];
  const k = (c, w = 33) => `<div style="width:${w}px;height:42px;border-radius:6px;background:#fff;box-shadow:0 1px 0 rgba(0,0,0,.28);display:flex;align-items:center;justify-content:center;font-size:21px;font-weight:400;color:#111">${c}</div>`;
  const fn = (c, w) => `<div style="width:${w}px;height:42px;border-radius:6px;background:#ABB1BC;box-shadow:0 1px 0 rgba(0,0,0,.28);display:flex;align-items:center;justify-content:center;font-size:15px;font-weight:500;color:#111">${c}</div>`;
  return `<div style="position:absolute;left:0;right:0;bottom:0;background:#D3D7DF;padding:8px 3px 38px;z-index:60">
    <div class="row" style="gap:5px;justify-content:center">${rows[0].split('').map((c) => k(c)).join('')}</div>
    <div class="row" style="gap:5px;justify-content:center;margin-top:11px">${rows[1].split('').map((c) => k(c)).join('')}</div>
    <div class="row" style="gap:5px;justify-content:center;margin-top:11px">${fn(icon('arrow-big-up', 20, '#111', 1.8), 44)}<span style="width:4px"></span>${rows[2].split('').map((c) => k(c)).join('')}<span style="width:4px"></span>${fn(icon('delete', 20, '#111', 1.8), 44)}</div>
    <div class="row" style="gap:5px;justify-content:center;margin-top:11px">${fn('123', 88)}<div style="flex:1;max-width:190px;height:42px;border-radius:6px;background:#fff;box-shadow:0 1px 0 rgba(0,0,0,.28);display:flex;align-items:center;justify-content:center;font-size:15px">space</div>${fn('<span style="color:#fff">search</span>', 88).replace('#ABB1BC', '#0050FF')}</div>
  </div>`;
}
function s044() {
  const hl = (t) => t.replace(/(Niaci)/i, '<b style="color:#151A25;font-weight:800">$1</b>');
  const rows = [
    [P.niacin, 'Clarity Pop 10% Niacinamide Serum', 'Glowvai Lab · 30 ml', '96% match'],
    [Object.assign({}, P.niacin, { tint: '#F1F3F8', c2: '#B3C4E6', cap: '#2B3245' }), 'Niacinamide 5% + Zinc Face Toner', 'Aqualis · 150 ml'],
    [P.ceramide, 'Niacinamide & Ceramide Moisturiser', 'CeraCalm · 80 g'],
  ];
  return `${searchTop('niaci', { focus: true, caret: true })}
  <div style="margin-top:10px">
    ${['niacinamide serum', 'niacinamide for oily skin', 'niacinamide 10% zinc'].map((s) => `<div class="row gap12" style="padding:11px 18px"><span style="width:32px;height:32px;border-radius:10px;background:#F1F3F8;display:flex;align-items:center;justify-content:center">${icon('search', 15, '#6B7385', 2.3)}</span><span class="f14 w5 muted" style="flex:1">${hl(s)}</span>${icon('arrow-up-left', 18, '#9AA1B2', 2)}</div>`).join('')}
    <div style="height:1px;background:#EEF1F6;margin:6px 16px"></div>
    <div class="px16 sh" style="margin-top:10px">PRODUCTS</div>
    ${rows.map(([p, n, b, m]) => `<div class="row gap12" style="padding:9px 16px">${thumb(p, 52, 14)}<div style="flex:1;min-width:0"><div class="f13 w7 ellipsis">${hl(n)}</div><div class="f11 muted w6" style="margin-top:2px">${b}</div><div class="row gap6" style="margin-top:4px"><span class="w8 f13">${rupee(p.price)}</span><span class="strike f11">${rupee(p.mrp)}</span>${m ? `<span class="pill" style="background:#E9F0FF;color:#0050FF;height:18px">${icon('sparkles', 10, '#0050FF', 2.5)}${m}</span>` : ''}</div></div><div style="height:30px;padding:0 12px;border-radius:9px;border:1.5px solid #0050FF;color:#0050FF;font-size:12px;font-weight:800;display:flex;align-items:center">ADD</div></div>`).join('')}
    <div class="px16 row gap8" style="margin-top:8px"><span class="fchip">${icon('layout-grid', 14, '#3A4152', 2.2)}in Serums</span><span class="fchip">${icon('badge-check', 14, '#3A4152', 2.2)}Brand: Dermaroot</span><span class="fchip">${icon('flask-conical', 14, '#3A4152', 2.2)}Ingredient</span></div>
  </div>
  ${qwerty()}`;
}

/* 045 results */
const resultsList = [[P.niacin, { match: 96, qty: 1 }], [P.salicylic, { match: 91 }], [P.vitc, { left: 4 }], [P.toner, {}], [P.ceramide, { match: 88 }], [P.kesar, {}]];
function filterRow(active = []) {
  return `<div class="row gap8" style="padding:12px 16px 0;overflow:hidden">
    <span class="fchip">${icon('sliders-horizontal', 14, '#3A4152', 2.3)}Filters${active.length ? `<span style="width:18px;height:18px;border-radius:50%;background:#0050FF;color:#fff;font-size:10px;display:inline-flex;align-items:center;justify-content:center">${active.length}</span>` : ''}</span>
    <span class="fchip">Sort${icon('chevron-down', 14, '#3A4152', 2.4)}</span>
    <span class="fchip ${active.includes('skin') ? 'on' : ''}">${active.includes('skin') ? 'Oily skin' : 'Skin type'}${icon('chevron-down', 14, active.includes('skin') ? '#0050FF' : '#3A4152', 2.4)}</span>
    <span class="fchip">Concern${icon('chevron-down', 14, '#3A4152', 2.4)}</span>
    <span class="fchip">Price</span><span class="fchip">Brand</span>
  </div>`;
}
function s045(o = {}) {
  return `<div style="background:#fff;padding-bottom:12px;box-shadow:0 6px 16px -14px rgba(16,36,94,.4);position:relative;z-index:3">${searchTop('niacinamide serum', { clear: true })}${filterRow(['skin'])}</div>
  <div class="px16 row between" style="margin-top:12px"><span class="f13 w6 muted"><b style="color:#151A25">24 results</b> for oily skin</span><span class="row gap4 f12 w7" style="color:#0E9F6E">${icon('zap', 13, '#0E9F6E', 2.6)}All in 14 mins</span></div>
  <div style="margin:10px 16px 14px;border-radius:16px;padding:10px 12px;background:#E9F0FF;display:flex;align-items:center;gap:10px">${blob(34, 'happy', { cheeks: false })}<span class="f12 w6" style="flex:1;color:#0A2478">Sorted by your scan — <b>combination, oily T-zone</b></span>${icon('x', 15, '#6B7385', 2.4)}</div>
  <div class="grid2">${resultsList.map(([p, oo]) => productCard(p, { w: 171, h: 140, ...oo })).join('')}</div>
  ${viewCart({ items: 1, total: '₹549', ps: [P.niacin, P.niacin] }).replace('1 items', '1 item')}${bottomNav('home')}`;
}

/* 046 voice */
function s046() {
  const bars = Array.from({ length: 34 }, (_, i) => 10 + Math.abs(Math.sin(i * 0.55) * Math.cos(i * 0.21)) * 70 + (i % 5) * 3);
  const under = s045();
  return `${under}
  <div style="position:absolute;inset:0;z-index:70;background:linear-gradient(180deg,rgba(6,22,71,.55),rgba(0,40,170,.82));backdrop-filter:blur(16px) saturate(140%)"></div>
  <div style="position:absolute;inset:0;z-index:71;color:#fff">
    ${statusBar(true)}
    <div class="row between" style="padding:6px 16px"><span class="glass row center" style="width:40px;height:40px;border-radius:13px">${icon('x', 20, '#fff', 2.4)}</span><span class="glass row gap6" style="height:32px;padding:0 12px;border-radius:999px;font-size:12px;font-weight:700">${icon('languages', 14, '#fff', 2.2)}English · తెలుగు</span></div>
    <div style="position:absolute;top:150px;left:0;right:0;text-align:center">
      <div class="f13 w7" style="opacity:.7;letter-spacing:.04em">LISTENING…</div>
      <div style="font-size:30px;font-weight:800;letter-spacing:-.04em;line-height:1.15;margin-top:14px;padding:0 30px">sunscreen for <span style="opacity:.55">oily skin</span><i class="caret" style="background:#fff;height:28px;vertical-align:-3px"></i></div>
      <div class="f13 w5" style="opacity:.7;margin-top:12px">Try "something for tan under ₹400"</div>
    </div>
    <div class="row center" style="position:absolute;top:400px;left:0;right:0;gap:4px;height:100px">${bars.map((h, i) => `<i style="display:block;width:5px;height:${h}px;border-radius:3px;background:rgba(255,255,255,${0.35 + (h / 110)})"></i>`).join('')}</div>
    <div style="position:absolute;left:50%;top:560px;transform:translateX(-50%)">
      <div style="width:150px;height:150px;border-radius:50%;background:rgba(255,255,255,.08);display:flex;align-items:center;justify-content:center"><div style="width:112px;height:112px;border-radius:50%;background:rgba(255,255,255,.14);display:flex;align-items:center;justify-content:center"><div style="width:78px;height:78px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center;box-shadow:0 12px 30px rgba(0,0,0,.25)">${icon('mic', 32, '#0050FF', 2.3)}</div></div></div>
    </div>
    <div class="f12 w6" style="position:absolute;bottom:44px;left:0;right:0;text-align:center;opacity:.7">Tap to stop · Speak in English, Telugu or Hindi</div>
  </div>${homeInd(true)}`;
}

/* 047 no results */
function s047() {
  return `<div style="background:#fff;padding-bottom:12px">${searchTop('snail mucin essence')}</div>
  <div style="position:relative;height:300px;margin-top:6px">
    <div style="position:absolute;left:50%;top:20px;transform:translateX(-50%);width:250px;height:250px;border-radius:50%;background:radial-gradient(circle,#DCE8FF 0%,#EEF3FF 60%,rgba(245,247,251,0) 72%)"></div>
    <img src="${char('hoodie-boy.png')}" style="position:absolute;left:50%;transform:translateX(-50%);top:14px;height:290px">
    <div style="position:absolute;left:0;right:0;bottom:0;height:60px;background:linear-gradient(180deg,rgba(245,247,251,0),#F5F7FB)"></div>
  </div>
  <div style="text-align:center;padding:0 30px">
    <div class="w8 f22" style="letter-spacing:-.03em">Hmm, we don't stock that <span class="serif" style="font-size:26px">yet</span></div>
    <div class="f13 muted w5" style="margin-top:6px;line-height:1.45">No results for "snail mucin essence" in Vijayawada. Tell us and we'll try to bring it in.</div>
  </div>
  <div class="px16" style="margin-top:16px"><div class="btn btn-primary btn-md">${icon('message-square-plus', 18, '#fff', 2.2)}Request this product</div></div>
  <div class="px16" style="margin-top:18px"><div class="sh">TRY INSTEAD</div>
    <div class="row" style="flex-wrap:wrap;gap:8px;margin-top:10px">${['hydrating essence', 'hyaluronic serum', 'glass skin toner', 'ceramide cream'].map((r) => `<span class="rchip">${icon('search', 13, '#9AA1B2', 2.3)}${r}</span>`).join('')}</div>
  </div>
  <div style="margin:16px 16px 0;background:#fff;border-radius:18px;border:1px solid #E6E9F0;padding:12px" class="row gap12">${thumb(P.toner, 52, 14)}<div style="flex:1"><div class="f11 w8 blue" style="letter-spacing:.05em">CLOSEST MATCH</div><div class="f13 w7 mt4">${P.toner.name}</div><div class="row gap6 mt4"><span class="w8 f13">${rupee(P.toner.price)}</span><span class="strike f11">${rupee(P.toner.mrp)}</span></div></div><div style="height:30px;padding:0 12px;border-radius:9px;border:1.5px solid #0050FF;color:#0050FF;font-size:12px;font-weight:800;display:flex;align-items:center">ADD</div></div>
  ${homeInd()}`;
}

/* 048 filters */
function s048() {
  const rail = [['Skin type', 1], ['Concern', 2], ['Price', 0], ['Brand', 0], ['Free from', 1], ['Rating', 0], ['Discount', 0], ['Delivery', 0]];
  const opts = [['Oily', 48, true], ['Combination', 36, true], ['Dry', 29, false], ['Normal', 41, false], ['Sensitive', 18, false], ['Acne-prone', 22, false], ['All skin types', 64, false]];
  return sheet(s045(), `
    <div class="row between" style="padding:0 2px"><span class="w8 f20" style="letter-spacing:-.02em">Filters</span><span class="f13 w8" style="color:#E5484D">Clear all</span></div>
    <div class="row" style="margin:14px -16px 0;border-top:1px solid #EEF1F6;height:470px;align-items:stretch">
      <div style="width:122px;background:#F5F7FB;flex:none">${rail.map(([t, n], i) => `<div class="row between" style="height:54px;padding:0 12px 0 14px;font-size:13px;font-weight:${i === 0 ? 800 : 600};color:${i === 0 ? '#0050FF' : '#3A4152'};background:${i === 0 ? '#fff' : 'transparent'};border-left:3px solid ${i === 0 ? '#0050FF' : 'transparent'}">${t}${n ? `<span style="min-width:18px;height:18px;border-radius:9px;background:${i === 0 ? '#0050FF' : '#DDE3EE'};color:${i === 0 ? '#fff' : '#3A4152'};font-size:10px;font-weight:800;display:inline-flex;align-items:center;justify-content:center">${n === 1 && i === 0 ? 2 : n}</span>` : ''}</div>`).join('')}</div>
      <div style="flex:1;padding:6px 16px">
        <div class="row gap8" style="padding:10px 12px;border-radius:12px;background:#E9F0FF;margin:6px 0 4px">${icon('sparkles', 15, '#0050FF', 2.4)}<span class="f12 w7" style="color:#0A2478;flex:1">From your scan: Combination</span></div>
        ${opts.map(([t, n, on]) => `<div class="row gap12" style="height:48px;border-bottom:1px solid #F1F3F8"><span class="check ${on ? 'on' : ''}">${on ? icon('check', 14, '#fff', 3.2) : ''}</span><span class="f14 w6" style="flex:1">${t}</span><span class="f12 muted w6">${n}</span></div>`).join('')}
      </div>
    </div>
    <div class="row gap10" style="margin:0 -16px;padding:12px 16px 0;border-top:1px solid #EEF1F6"><div style="flex:1"><div class="w8 f16">24 products</div><div class="f11 muted w6">match 3 filters</div></div><div class="btn btn-primary btn-md" style="width:180px">Apply filters</div></div>
  `, { h: 640, x: false });
}

/* 049 sort */
function s049() {
  const opts = [['sparkles', 'Best match for my skin', 'Uses your latest scan', true], ['trending-up', 'Popularity', '', false], ['arrow-down-narrow-wide', 'Price: low to high', '', false], ['arrow-up-wide-narrow', 'Price: high to low', '', false], ['badge-percent', 'Discount', '', false], ['star', 'Customer rating', '', false], ['timer', 'Fastest delivery', '', false]];
  return sheet(s045(), `
    <div class="w8 f20" style="letter-spacing:-.02em">Sort by</div>
    <div style="margin-top:8px">${opts.map(([i, t, s, on]) => `<div class="row gap12" style="height:${s ? 62 : 52}px;border-bottom:1px solid #F1F3F8"><span style="width:34px;height:34px;border-radius:11px;background:${on ? '#E9F0FF' : '#F5F7FB'};display:flex;align-items:center;justify-content:center">${icon(i, 17, on ? '#0050FF' : '#3A4152', 2.2)}</span><div style="flex:1"><div class="f14 ${on ? 'w8' : 'w6'}" style="${on ? 'color:#0050FF' : ''}">${t}</div>${s ? `<div class="f11 muted w6" style="margin-top:2px">${s}</div>` : ''}</div><span class="radio ${on ? 'on' : ''}"></span></div>`).join('')}</div>
  `, { h: 470 });
}

/* 050 categories */
function s050() {
  const sec = (title, sub, items, bg) => `<div class="px16" style="margin-top:22px"><div class="row"><span class="sec-title" style="font-size:17px">${title}</span><span class="dash-line"></span></div>${sub ? `<div class="sec-sub">${sub}</div>` : ''}
    <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:12px 8px;margin-top:12px">${items.map(([n, p, b]) => `<div class="col" style="align-items:center"><div class="tile" style="width:80px;height:84px;background:${b || bg};display:flex;align-items:flex-end;justify-content:center">${packshot(p, 72)}</div><div class="f11 w7" style="text-align:center;margin-top:6px;line-height:1.2">${n}</div></div>`).join('')}</div></div>`;
  return `<div style="background:#fff;padding-bottom:12px;position:relative;z-index:2;box-shadow:0 6px 16px -14px rgba(16,36,94,.4)">${statusBar()}
    <div class="row between px16" style="margin-top:4px"><span class="w8 f24" style="letter-spacing:-.035em">Categories</span><div class="row gap8"><span class="iconbtn bg">${icon('heart', 19, '#151A25', 2)}</span><span class="iconbtn bg">${icon('shopping-bag', 19, '#151A25', 2)}</span></div></div>
    <div class="px16" style="margin-top:12px"><div class="sbar" style="height:46px;background:#F5F7FB;border-color:#F5F7FB">${icon('search', 18, '#6B7385', 2.3)}<span class="f14 w5" style="color:#9AA1B2">Search 2,400+ beauty products</span></div></div></div>
  <div style="height:${844 - 150}px;overflow:hidden">
  <div style="margin:16px 16px 0;border-radius:20px;height:86px;background:linear-gradient(135deg,#0A2B9C,#0050FF 65%,#3A86FF);position:relative;overflow:hidden;color:#fff;padding:14px 16px">
    <div style="position:absolute;right:-20px;top:-40px;width:150px;height:150px;border-radius:50%;background:#7FD4FF;filter:blur(45px);opacity:.5"></div>
    <div style="position:absolute;right:16px;top:12px">${blob(62, 'happy')}</div>
    <div class="f11 w8" style="letter-spacing:.07em;opacity:.8;position:relative">PERSONALISED AISLE</div><div class="w8 f16" style="margin-top:4px;position:relative">Made for combination skin</div><div class="f12 w5" style="opacity:.85;position:relative">42 products matched from your scan</div></div>
  ${sec('Skincare', null, [['Face wash', P.cleanser, '#E6F6EF'], ['Serums', P.niacin, '#EAF0FF'], ['Moisturisers', P.ceramide, '#EEF1FF'], ['Sunscreen', P.spf, '#FFF5E0'], ['Toners & mists', P.toner, '#F2EEFF'], ['Face oils', P.kesar, '#FFF0DD'], ['Masks', P.sheetmask, '#E6F2FF'], ['Ayurveda', P.ubtan, '#FFF4DB']])}
  ${sec('Makeup', null, [['Lipstick', P.lip, '#FBEAEE'], ['Kajal & eyes', P.kajal, '#EDEEF2'], ['Face powder', P.compact, '#F8EEE6'], ['Tints', P.tint, '#FFECEF']])}
  ${sec("Men's grooming", null, [['Beard care', P.mBeardoil, '#F6ECDF'], ['Trimmers', P.mTrimmer, '#EBEEF4'], ['Face wash', P.mFacewash, '#E9ECF2'], ['Styling', P.mWax, '#ECEFF4']])}
  </div>
  ${bottomNav('cat')}`;
}

/* 051 category listing with left rail */
function s051() {
  const subs = [['All', P.cleanser], ['Serums', P.niacin], ['Face wash', P.ubtan], ['Moisturiser', P.hydrator], ['Sunscreen', P.spf], ['Toners', P.toner], ['Face oils', P.kesar], ['Masks', P.sheetmask]];
  const prods = [[P.niacin, { match: 96 }], [P.vitc, { left: 3 }], [P.salicylic, { match: 91 }], [P.kesar, {}]];
  return `<div style="background:#fff;position:relative;z-index:3;border-bottom:1px solid #EEF1F6">${statusBar()}
    <div class="topbar" style="padding-right:8px"><div class="iconbtn">${icon('arrow-left', 22, '#151A25', 2.2)}</div><div class="col" style="flex:1"><div class="t" style="flex:none">Serums</div><div class="f11 muted w6">Skincare · 86 items</div></div><div class="iconbtn">${icon('search', 21, '#151A25', 2)}</div><div class="iconbtn">${icon('heart', 21, '#151A25', 2)}</div></div>
    <div class="row gap8" style="padding:2px 0 10px 104px;overflow:hidden"><span class="fchip">${icon('sliders-horizontal', 14, '#3A4152', 2.3)}Filters</span><span class="fchip">Sort${icon('chevron-down', 14, '#3A4152', 2.4)}</span><span class="fchip on">${icon('sparkles', 13, '#0050FF', 2.4)}For my skin</span><span class="fchip">Brand</span></div>
  </div>
  <div class="row" style="align-items:stretch;height:${844 - 156}px">
    <div style="width:88px;flex:none;background:#fff;border-right:1px solid #EEF1F6;padding-top:6px">${subs.map(([n, p], i) => `<div class="col" style="align-items:center;padding:8px 0 10px;position:relative">${i === 1 ? '<i style="position:absolute;right:-1px;top:10px;bottom:10px;width:4px;border-radius:4px 0 0 4px;background:#0050FF"></i>' : ''}<div style="width:56px;height:56px;border-radius:50%;background:${i === 1 ? '#E9F0FF' : '#F5F7FB'};display:flex;align-items:flex-end;justify-content:center;overflow:hidden">${packshot(p, 50)}</div><span style="font-size:11px;font-weight:${i === 1 ? 800 : 600};color:${i === 1 ? '#0050FF' : '#3A4152'};margin-top:5px;text-align:center">${n}</span></div>`).join('')}</div>
    <div style="flex:1;padding:12px 10px 0;overflow:hidden">
      <div style="border-radius:16px;padding:10px 12px;background:linear-gradient(135deg,#FFF7D6,#FFE9C7);margin-bottom:12px" class="row gap8">${icon('badge-percent', 18, '#C2410C', 2.3)}<span class="f12 w7" style="color:#7A2E0B;flex:1">Buy any 2 serums, <b>save 15%</b></span>${icon('chevron-right', 16, '#C2410C', 2.4)}</div>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:14px 10px">${prods.map(([p, o]) => productCard(p, { w: 137, h: 116, ...o })).join('')}</div>
    </div>
  </div>
  ${viewCart({ bottom: 40 })}${homeInd()}`;
}

/* 052 brand store */
function s052() {
  return `<div style="position:relative;height:330px;overflow:hidden;color:#fff">
    <div style="position:absolute;inset:0;background:linear-gradient(160deg,#0034AA,#0050FF 55%,#3D7BFF)"></div>
    <div style="position:absolute;width:300px;height:300px;border-radius:50%;background:#8FDCFF;filter:blur(80px);opacity:.5;top:-120px;right:-80px"></div>
    <div style="position:absolute;right:-26px;bottom:-4px;display:flex;align-items:flex-end">${packshot(P.hydrator, 96)}<span style="margin-left:-36px">${packshot(P.niacin, 168)}</span><span style="margin-left:-46px">${packshot(P.spf, 128)}</span></div>
    <div style="position:relative">${statusBar(true)}
      <div class="row between" style="padding:4px 12px"><span class="glass row center" style="width:40px;height:40px;border-radius:13px">${icon('arrow-left', 21, '#fff', 2.3)}</span><div class="row gap8"><span class="glass row center" style="width:40px;height:40px;border-radius:13px">${icon('search', 19, '#fff', 2.2)}</span><span class="glass row center" style="width:40px;height:40px;border-radius:13px">${icon('share-2', 19, '#fff', 2.2)}</span></div></div>
      <div style="padding:18px 18px 0;position:relative;z-index:2">
        <span class="glass row gap4" style="height:24px;padding:0 10px;border-radius:999px;font-size:10.5px;font-weight:800;letter-spacing:.06em;width:max-content">${icon('badge-check', 12, '#fff', 2.4)}HOUSE LABEL</span>
        <div style="font-family:var(--f-display);font-weight:700;font-size:34px;letter-spacing:-.04em;line-height:1;margin-top:12px">Glowvai Lab</div>
        <div class="f13 w5" style="opacity:.85;margin-top:8px;width:190px;line-height:1.45">Simple formulas built from 6,000+ scans of Indian skin.</div>
        <div class="row gap16" style="margin-top:16px;width:190px">${[['4.7', 'rating'], ['18', 'products'], ['42k', 'orders']].map(([a, b]) => `<div><div class="w8 f18 tnum">${a}</div><div class="f11 w6" style="opacity:.75">${b}</div></div>`).join('')}</div>
      </div>
    </div>
  </div>
  <div style="margin-top:-18px;position:relative;background:#F5F7FB;border-radius:24px 24px 0 0;padding-top:16px">
    <div class="hscroll">${[['leaf', 'Fragrance-free', '#E7F8F0', '#0E9F6E'], ['flask-conical', 'Derm-tested', '#E9F0FF', '#0050FF'], ['sun', 'Made for humidity', '#FFF6E5', '#B7791F'], ['heart', 'Cruelty-free', '#FDEDEE', '#E5484D']].map(([i, t, bg, c]) => `<span class="row gap6" style="height:36px;padding:0 12px;border-radius:12px;background:${bg};color:${c};font-size:12px;font-weight:800;white-space:nowrap;flex:none">${icon(i, 15, c, 2.3)}${t}</span>`).join('')}</div>
    <div class="px16 row gap8" style="margin-top:16px">${['Bestsellers', 'Serums', 'Moisturisers', 'Sunscreen', 'Sets'].map((t, i) => `<span class="fchip ${i === 0 ? 'on' : ''}" style="${i === 0 ? 'background:#151A25;border-color:#151A25;color:#fff' : ''}">${t}</span>`).join('')}</div>
    <div class="hscroll" style="margin-top:14px">${[P.niacin, P.spf, P.hydrator, P.cleanser].map((p, i) => productCard(p, { showRating: true, qty: i === 1 ? 1 : 0 })).join('')}</div>
    <div style="margin:20px 16px 0;border-radius:20px;background:#fff;border:1px solid #E6E9F0;padding:14px" class="row gap12">
      <img src="${photo('p-serumwhite')}" style="width:70px;height:70px;border-radius:14px;object-fit:cover">
      <div style="flex:1"><div class="f11 w8 blue" style="letter-spacing:.06em">THE LAB STORY</div><div class="f14 w8 mt4" style="line-height:1.3">Why we stopped adding fragrance to everything</div><div class="f11 muted w6 mt4">3 min read</div></div>
    </div>
  </div>
  ${viewCart({ items: 1, total: '₹599', ps: [P.spf, P.spf], bottom: 36 }).replace('1 items', '1 item')}${homeInd()}`;
}

/* 053 concern page */
function s053() {
  return `<div style="position:relative;background:linear-gradient(180deg,#FFF0E0,#F5F7FB);padding-bottom:4px">
    ${statusBar()}
    ${topBar('', { actions: ['share-2'] })}
    <div style="padding:0 18px;position:relative">
      <div style="position:absolute;right:16px;top:8px;width:128px;height:128px;border-radius:50%;overflow:hidden;box-shadow:0 0 0 6px #fff,0 16px 30px -14px rgba(120,60,0,.4)"><img src="${photo('w-smile')}" style="width:100%;height:100%;object-fit:cover;object-position:50% 25%"></div>
      <div class="f11 w8" style="letter-spacing:.08em;color:#B1600F">CONCERN GUIDE</div>
      <div style="font-weight:800;font-size:30px;letter-spacing:-.045em;line-height:1.05;margin-top:6px">Dark spots</div>
      <div class="f13 w5" style="color:#5A4A3A;margin-top:8px;line-height:1.5;width:196px">Leftover marks from acne, sun or <span class="serif" style="font-size:16px">a little</span> picking. Common, harmless — and they fade with patience.</div>
    </div>
  </div>
  <div class="px16" style="margin-top:14px"><div class="row gap8">${[['clock', '6–8 weeks', 'to see fading'], ['sun', 'SPF daily', 'non-negotiable'], ['users', '1 in 2', 'Indians have them']].map(([i, a, b]) => `<div style="flex:1;background:#fff;border-radius:16px;padding:10px;border:1px solid #E6E9F0">${icon(i, 17, '#B1600F', 2.2)}<div class="w8 f13 mt4">${a}</div><div class="f10 muted w6">${b}</div></div>`).join('')}</div></div>
  <div class="px16" style="margin-top:18px"><div class="sh">INGREDIENTS THAT HELP</div>
    <div class="row gap8" style="margin-top:10px;flex-wrap:wrap">${[['Vitamin C', '#FFF0E0', '#B1600F'], ['Niacinamide', '#EAF0FF', '#0050FF'], ['Alpha arbutin', '#F2EEFF', '#5B3DF5'], ['Kojic acid', '#E4F6F1', '#1B6B57']].map(([t, bg, c]) => `<span class="row gap6" style="height:34px;padding:0 12px;border-radius:999px;background:${bg};color:${c};font-size:12.5px;font-weight:800">${icon('flask-conical', 14, c, 2.3)}${t}</span>`).join('')}</div></div>
  <div style="margin:16px 16px 0;border-radius:20px;padding:14px;background:linear-gradient(135deg,#0A2B9C,#0050FF 70%,#3A86FF);color:#fff;position:relative;overflow:hidden" class="row gap12">
    <div style="position:absolute;right:-30px;top:-40px;width:150px;height:150px;border-radius:50%;background:#7FD4FF;filter:blur(45px);opacity:.45"></div>
    ${blob(54, 'think')}<div style="flex:1;position:relative"><div class="w8 f15">How visible are yours?</div><div class="f12 w5" style="opacity:.85;margin-top:2px">Scan to track tone over 14 days</div></div>
    <div style="height:38px;padding:0 14px;border-radius:12px;background:#fff;color:#0050FF;font-weight:800;font-size:13px;display:flex;align-items:center;gap:6px;position:relative">${icon('scan-face', 16, '#0050FF', 2.3)}Scan</div>
  </div>
  <div class="px16 row between" style="margin-top:20px"><span class="sec-title">Spot-fading picks</span><span class="row f13 w8 blue">See all${icon('chevron-right', 16, '#0050FF', 2.6)}</span></div>
  <div class="hscroll" style="margin-top:12px">${[P.vitc, P.niacin, P.spf, P.kesar].map((p, i) => productCard(p, { match: [94, 92, 0, 0][i] })).join('')}</div>
  ${homeInd()}`;
}

/* 054 editorial */
function s054() {
  const look = (img, pos, title, ps) => `<div style="margin:16px 16px 0;background:#fff;border-radius:22px;overflow:hidden;border:1px solid #F0E2E6">
    <div class="row" style="align-items:stretch;height:150px"><img src="${photo(img)}" style="width:132px;object-fit:cover;object-position:${pos}">
      <div style="flex:1;padding:14px"><div class="f11 w8" style="letter-spacing:.07em;color:#B8475F">SHOP THE LOOK</div><div class="w8 f16 mt4" style="line-height:1.25">${title}</div>
      <div class="row" style="margin-top:12px">${ps.map((p, i) => `<div style="width:42px;height:42px;border-radius:50%;background:${p.tint};border:2px solid #fff;margin-left:${i ? -10 : 0}px;display:flex;align-items:flex-end;justify-content:center;overflow:hidden">${packshot(p, 40)}</div>`).join('')}<span class="f12 w7 muted" style="margin-left:8px">${ps.length} items</span></div></div></div>
    <div class="row between" style="padding:12px 14px;border-top:1px solid #F5EAEE"><div><span class="w8 f15">${rupee(ps.reduce((a, p) => a + p.price, 0))}</span> <span class="strike f12">${rupee(ps.reduce((a, p) => a + p.mrp, 0))}</span></div><div class="btn btn-sm" style="background:#4A0B1F;color:#fff;height:36px">Add look</div></div>
  </div>`;
  return `<div style="position:relative;height:420px;overflow:hidden">
    <img src="${photo('w-redlip')}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 20%">
    <div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(40,5,15,.45) 0%,rgba(40,5,15,0) 30%,rgba(60,8,25,.15) 55%,rgba(74,11,31,.92) 100%)"></div>
    <div style="position:relative">${statusBar(true)}
      <div class="row between" style="padding:4px 12px"><span class="glass row center" style="width:40px;height:40px;border-radius:13px">${icon('arrow-left', 21, '#fff', 2.3)}</span><span class="glass row center" style="width:40px;height:40px;border-radius:13px">${icon('share-2', 19, '#fff', 2.2)}</span></div></div>
    <div style="position:absolute;left:18px;right:18px;bottom:22px;color:#fff">
      <span class="glass row gap4" style="height:24px;padding:0 10px;border-radius:999px;font-size:10.5px;font-weight:800;letter-spacing:.06em;width:max-content">${icon('sparkles', 12, '#fff', 2.4)}THE EDIT · NOV–FEB</span>
      <div style="font-family:var(--f-display);font-weight:700;font-size:34px;letter-spacing:-.04em;line-height:1;margin-top:10px">Shaadi Season<br>Glam</div>
      <div class="f13 w5" style="opacity:.88;margin-top:8px;line-height:1.45">From haldi to reception — long-wear looks that survive dancing, flash photos and Vijayawada humidity.</div>
    </div>
  </div>
  <div style="background:#FFF7FA;margin-top:-1px;padding-bottom:30px">
  <div class="hscroll" style="padding-top:16px">${['Haldi', 'Mehendi', 'Sangeet', 'Wedding', 'Reception'].map((t, i) => `<span class="fchip" style="${i === 0 ? 'background:#4A0B1F;border-color:#4A0B1F;color:#fff' : 'background:#fff'}">${t}</span>`).join('')}</div>
  ${look('p-brushes', 'center', 'Sunshine haldi: dewy skin, peach lips', [P.tint, P.compact, P.mist])}
  ${look('p-palette', 'center', 'Sangeet night: bold eyes, berry pout', [P.kajal, P.lip2, P.compact, P.lip])}
  </div>${homeInd()}`;
}

/* 055 deals */
function s055() {
  const offer = (bg, ink, t, s, ic) => `<div style="width:262px;flex:none;height:96px;border-radius:18px;background:${bg};color:${ink};padding:14px;position:relative;overflow:hidden">
    <div style="position:absolute;right:-20px;bottom:-30px;width:110px;height:110px;border-radius:50%;background:rgba(255,255,255,.18)"></div>
    <div class="row gap8"><span style="width:30px;height:30px;border-radius:50%;background:rgba(255,255,255,.95);display:flex;align-items:center;justify-content:center;font-weight:800;font-size:11px;color:#151A25">${ic}</span><span class="f11 w8" style="letter-spacing:.06em;opacity:.85">UPI OFFER</span></div>
    <div class="w8 f16" style="margin-top:8px;letter-spacing:-.02em">${t}</div><div class="f11 w6" style="opacity:.8;margin-top:2px">${s}</div></div>`;
  return `<header style="position:relative;color:#fff;padding-bottom:18px">
    <div style="position:absolute;inset:0;background:linear-gradient(165deg,#E8430F,#FF8A2A);overflow:hidden"><div style="position:absolute;width:260px;height:260px;border-radius:50%;background:#FFE15A;filter:blur(80px);opacity:.5;top:-120px;right:-60px"></div></div>
    <div style="position:relative">${statusBar(true)}
    <div class="px16 row between" style="margin-top:4px"><div><div class="w8" style="font-size:28px;letter-spacing:-.045em">Deals</div><div class="f12 w6" style="opacity:.88">Prices refresh every hour · Vijayawada</div></div><span class="glass row gap6" style="height:38px;padding:0 12px;border-radius:13px;font-size:13px;font-weight:800">${icon('bell-ring', 16, '#fff', 2.2)}Alerts</span></div>
    <div class="hscroll" style="margin-top:14px">${offer('linear-gradient(135deg,#1A73E8,#4C8DF6)', '#fff', 'Flat ₹75 off via GPay', 'On orders above ₹499', 'G')}${offer('linear-gradient(135deg,#5F259F,#8B4FD1)', '#fff', '10% cashback · PhonePe', 'Up to ₹100 · once a week', 'Pe')}</div></div>
  </header>
  <div style="background:#FFF8F2;margin-top:-10px;border-radius:22px 22px 0 0;position:relative;padding-top:16px;height:620px">
    <div class="px16" style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px">${[['199', '#E9F0FF', '#0050FF', P.lipbalm], ['299', '#E4F6F1', '#1B6B57', P.cleanser], ['499', '#FBEAEE', '#B8475F', P.niacin]].map(([n, bg, c, p]) => `<div class="tile" style="height:112px;background:${bg};padding:10px"><div class="f10 w8" style="color:${c};letter-spacing:.06em">UNDER</div><div class="w8" style="font-size:24px;letter-spacing:-.04em;color:${c};line-height:1">₹${n}</div><div style="position:absolute;right:2px;bottom:-4px">${packshot(p, 66)}</div></div>`).join('')}</div>
    <div style="margin:14px 16px 0;border-radius:20px;padding:14px;background:linear-gradient(135deg,#FFE15A,#FFB23F);position:relative;overflow:hidden;height:104px">
      <div class="f11 w8" style="letter-spacing:.07em;color:#6B2600">THE ₹99 STORE</div><div class="w8" style="font-size:24px;letter-spacing:-.04em;color:#3B1500;margin-top:2px">Minis & masks</div>
      <div class="row gap6" style="margin-top:8px"><span class="timer tnum"><b>05</b>:<b>42</b>:<b>18</b></span><span class="f11 w8" style="color:#6B2600">left</span></div>
      <div style="position:absolute;right:8px;bottom:-6px;display:flex;align-items:flex-end">${packshot(P.sheetmask, 90)}<span style="margin-left:-30px">${packshot(P.mist, 74)}</span></div></div>
    <div style="margin:14px 16px 0;background:#fff;border-radius:20px;padding:14px">
      <div class="row between"><div class="row gap6"><span style="width:26px;height:26px;border-radius:8px;background:linear-gradient(135deg,#FFD84D,#FF9A2A);display:flex;align-items:center;justify-content:center">${icon('zap', 15, '#6B2600', 2.8)}</span><span class="w8 f16">Lightning deals</span></div><span class="timer tnum"><b>00</b>:<b>42</b>:<b>09</b></span></div>
      <div class="row gap10" style="margin-top:12px">${[[P.vitc, 322, 74], [P.ceramide, 212, 69], [P.kajal, 99, 92]].map(([p, pr, c]) => `<div style="flex:1;min-width:0"><div style="height:86px;border-radius:14px;background:${p.tint};display:flex;align-items:flex-end;justify-content:center;position:relative">${packshot(p, 76)}<span style="position:absolute;top:6px;left:6px;background:#FFE15A;border-radius:6px;padding:2px 6px;font-size:10.5px;font-weight:800">${rupee(pr)}</span></div><div class="f11 w6 ellipsis" style="margin-top:6px">${p.name}</div><div class="claimed"><i style="width:${c}%"></i></div><div style="font-size:10px;font-weight:700;color:#E5484D;margin-top:3px">${c}% claimed</div></div>`).join('')}</div>
    </div>
    <div style="margin:14px 16px 0;background:#fff;border-radius:18px;padding:12px 14px" class="row gap12"><span style="width:38px;height:38px;border-radius:12px;background:#E7F8F0;display:flex;align-items:center;justify-content:center">${icon('trending-down', 19, '#0E9F6E', 2.4)}</span><div style="flex:1"><div class="f13 w8">2 wishlist items dropped in price</div><div class="f11 muted w6">Vitamin C serum now ₹645 (was ₹799)</div></div>${icon('chevron-right', 18, '#6B7385', 2.4)}</div>
  </div>
  ${bottomNav('deals')}`;
}

/* 056 compare */
function s056() {
  const A = P.niacin, B = P.vitc;
  const row = (label, a, b, win) => `<div style="border-top:1px solid #EEF1F6;padding:12px 0"><div class="f11 w8 muted" style="text-align:center;letter-spacing:.06em">${label}</div><div class="row" style="margin-top:6px">${[a, b].map((v, i) => `<div style="flex:1;text-align:center;font-size:13.5px;font-weight:${win === i ? 800 : 600};color:${win === i ? '#0050FF' : '#151A25'}">${v}${win === i ? ` <span style="display:inline-block;vertical-align:-2px">${icon('circle-check', 14, '#0050FF', 2.6)}</span>` : ''}</div>`).join('<span style="width:1px;background:#EEF1F6"></span>')}</div></div>`;
  return `${statusBar()}${topBar('Compare', { sub: '2 serums', actions: ['share-2'] })}
  <div class="px16" style="margin-top:4px"><div class="card-b" style="padding:14px 14px 4px">
    <div class="row gap10">${[A, B].map((p, i) => `<div style="flex:1;text-align:center;position:relative"><div style="height:130px;border-radius:16px;background:${p.tint};display:flex;align-items:flex-end;justify-content:center;position:relative">${packshot(p, 118)}<span style="position:absolute;top:8px;right:8px;width:24px;height:24px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center">${icon('x', 13, '#6B7385', 2.6)}</span></div><div class="f11 muted w7" style="margin-top:8px">${p.brand}</div><div class="f13 w7" style="line-height:1.3;margin-top:2px;height:34px">${p.name.replace(' Serum', '')}</div></div>`).join('')}</div>
    <div style="position:absolute;left:50%;top:194px;transform:translateX(-50%);width:34px;height:34px;border-radius:50%;background:#151A25;color:#fff;font-size:11px;font-weight:800;display:flex;align-items:center;justify-content:center;border:3px solid #fff">VS</div>
    <div style="margin-top:10px;border-radius:14px;background:#E9F0FF;padding:10px" class="row gap8">${blob(30, 'happy', { cheeks: false })}<span class="f12 w6" style="color:#0A2478;flex:1"><b>Clarity Pop</b> fits your oily T-zone better. Use Vitamin C on alternate mornings.</span></div>
    ${row('SKIN MATCH', '96%', '84%', 0)}
    ${row('PRICE', '₹549', '₹645', 0)}
    ${row('PRICE PER ML', '₹18.3', '₹21.5', 0)}
    ${row('KEY ACTIVE', 'Niacinamide 10%', 'Vitamin C 15%')}
    ${row('BEST FOR', 'Oil & pores', 'Dullness & spots')}
    ${row('FRAGRANCE-FREE', 'Yes', 'No', 0)}
    ${row('RATING', '4.7 · 3.4k', '4.4 · 980', 0)}
  </div></div>
  <div style="position:absolute;left:0;right:0;bottom:0;background:#fff;border-top:1px solid #E6E9F0;padding:12px 16px 34px" class="row gap10"><div class="btn btn-ghost btn-md" style="flex:1">Add Vitamin C</div><div class="btn btn-primary btn-md" style="flex:1.2">Add Clarity Pop</div></div>
  ${homeInd()}`;
}

/* 057 wishlist */
function s057() {
  const items = [[P.vitc, '₹154 drop', true], [P.kesar, null], [P.lip, 'Back in stock', true], [P.bodylotion, null], [P.hairoil, 'Only 2 left', false]];
  return `${statusBar()}${topBar('Wishlist', { sub: '5 saved · 2 price drops', actions: ['share-2'] })}
  <div class="px16 row gap8" style="margin-top:2px"><span class="fchip" style="background:#151A25;border-color:#151A25;color:#fff">All 5</span><span class="fchip">${icon('trending-down', 14, '#0E9F6E', 2.4)}Price drops</span><span class="fchip">In stock</span></div>
  <div class="px16" style="margin-top:12px">${items.map(([p, tag, good]) => `<div class="row gap12" style="background:#fff;border-radius:18px;padding:10px;margin-bottom:10px;border:1px solid #EEF1F6">
    <div style="width:84px;height:92px;border-radius:14px;background:${p.tint};display:flex;align-items:flex-end;justify-content:center;flex:none">${packshot(p, 84)}</div>
    <div style="flex:1;min-width:0"><div class="f11 muted w7">${p.brand}</div><div class="f13 w7 ellipsis" style="margin-top:1px">${p.name}</div>
      <div class="row gap6" style="margin-top:4px"><span class="w8 f15">${rupee(p.price)}</span><span class="strike f11">${rupee(p.mrp)}</span><span class="f11 w8 green">${off(p)}% off</span></div>
      <div class="row between" style="margin-top:8px">${tag ? `<span class="pill" style="background:${good ? '#E7F8F0' : '#FDEDEE'};color:${good ? '#0E9F6E' : '#E5484D'};height:22px">${icon(good ? 'trending-down' : 'flame', 11, good ? '#0E9F6E' : '#E5484D', 2.6)}${tag}</span>` : `<span class="f11 muted w6">${p.size}</span>`}
      <span class="row gap4" style="height:30px;padding:0 10px;border-radius:9px;background:#0050FF;color:#fff;font-size:11.5px;font-weight:800;white-space:nowrap;flex:none">${icon('shopping-bag', 13, '#fff', 2.4)}Move to cart</span></div>
    </div>
    <span style="align-self:flex-start">${icon('heart', 18, '#E5484D', 2.4).replace('fill="none"', 'fill="#E5484D"')}</span>
  </div>`).join('')}</div>
  ${homeInd()}`;
}

module.exports = [
  { id: '043', slug: 'search-landing', title: 'Search — landing', html: s043(), css, bg: '#F5F7FB' },
  { id: '044', slug: 'search-typing', title: 'Search — autocomplete', html: s044(), css, bg: '#fff' },
  { id: '045', slug: 'search-results', title: 'Search — results', html: s045(), css },
  { id: '046', slug: 'search-voice', title: 'Search — voice listening', html: s046(), css },
  { id: '047', slug: 'search-no-results', title: 'Search — no results', html: s047(), css },
  { id: '048', slug: 'filters-sheet', title: 'Filters sheet', html: s048(), css },
  { id: '049', slug: 'sort-sheet', title: 'Sort sheet', html: s049(), css },
  { id: '050', slug: 'categories', title: 'Categories', html: s050(), css },
  { id: '051', slug: 'category-listing-serums', title: 'Category listing — Serums', html: s051(), css },
  { id: '052', slug: 'brand-store-glowvai-lab', title: 'Brand store — Glowvai Lab', html: s052(), css },
  { id: '053', slug: 'concern-dark-spots', title: 'Concern — Dark spots', html: s053(), css },
  { id: '054', slug: 'editorial-shaadi-glam', title: 'Editorial — Shaadi Season Glam', html: s054(), css },
  { id: '055', slug: 'deals-zone', title: 'Deals zone', html: s055(), css },
  { id: '056', slug: 'compare-serums', title: 'Compare products', html: s056(), css },
  { id: '057', slug: 'wishlist', title: 'Wishlist', html: s057(), css },
];
