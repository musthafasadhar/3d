const L = require('../lib');
const { icon, statusBar, homeInd, productCard, packshot, P, photo, blob, rupee, starFill, sheet, avatar, off, topBar, shade } = L;

/* -------------------------------------------------------------- local css */
const css = `
.gbtn{width:42px;height:42px;border-radius:14px;display:flex;align-items:center;justify-content:center;flex:none}
.stage{position:relative;overflow:hidden}
.pd{position:relative;background:#fff;border-radius:28px 28px 0 0;margin-top:-26px;padding:20px 16px 0;z-index:3}
.szp{height:58px;border-radius:14px;border:1.5px solid #E6E9F0;padding:0 12px;display:flex;flex-direction:column;justify-content:center;flex:1;min-width:0}
.szp.on{border-color:#0050FF;background:#F1F5FF}
.szp .a{font-size:13.5px;font-weight:800}
.szp .b{font-size:11px;font-weight:600;color:#6B7385;margin-top:2px;white-space:nowrap}
.bbar{position:absolute;left:0;right:0;bottom:0;z-index:40;background:rgba(255,255,255,.97);backdrop-filter:blur(20px);border-top:1px solid #E6E9F0;padding:12px 16px 34px;display:flex;align-items:center;gap:12px}
.stepper{height:54px;border-radius:16px;background:#0050FF;color:#fff;display:flex;align-items:center;justify-content:space-between;padding:0 16px;font-weight:800;font-size:17px;box-shadow:var(--sh-blue)}
.sect{padding:22px 16px 0}
.ingc{width:150px;flex:none;border-radius:18px;padding:14px;border:1px solid #E6E9F0;background:#fff}
.tag{display:inline-flex;align-items:center;height:22px;padding:0 8px;border-radius:7px;font-size:10.5px;font-weight:800;letter-spacing:.02em}
.hbar{flex:1;height:7px;border-radius:4px;background:#EEF1F6;overflow:hidden}
.hbar i{display:block;height:100%;border-radius:4px}
.rv{background:#fff;border-radius:20px;padding:14px;border:1px solid #E6E9F0;margin-top:10px}
`;

/* ------------------------------------------------------------- helpers */
const gl = (ic, o = {}) => `<div class="gbtn ${o.dark ? 'glass' : 'glass-light'}" style="${o.style || ''}">${icon(ic, 20, o.dark ? '#fff' : '#151A25', 2.2)}</div>`;
const SHORT = { 'Glowvai Lab': 'glowvai', 'Kesar & Co.': 'KESAR', Dermaroot: 'derma' };
const ps = (p, h) => packshot(SHORT[p.brand] ? { ...p, brand: SHORT[p.brand] } : p, h);
const stars = (n, s = 12) => Array.from({ length: 5 }, (_, i) => starFill(s, i < Math.round(n) ? '#F5A524' : '#DDE2EC')).join('');

function stage(p, o = {}) {
  const h = o.h || 392;
  const bg = o.bg || p.tint;
  return `<div class="stage" style="height:${h}px;background:radial-gradient(120% 80% at 50% 70%,#fff 0%,${bg} 55%,${shade(bg, -6)} 100%)">
    <div style="position:absolute;width:260px;height:260px;border-radius:50%;left:65px;top:${h * .28}px;background:${o.glow || p.c2};filter:blur(70px);opacity:.28"></div>
    <div style="position:absolute;left:50%;bottom:${o.shotB ?? 42}px;transform:translateX(-50%)">${ps(p, o.shotH || 262)}</div>
    ${statusBar(!!o.dark)}
    <div class="row between px16" style="position:relative;z-index:4;margin-top:4px">
      ${gl('arrow-left', o)}
      <div class="row gap8">${gl('search', o)}${gl('share-2', o)}${gl('heart', o)}</div>
    </div>
    ${o.match !== false ? `<div class="glass-light row gap6" style="position:absolute;left:16px;bottom:44px;height:34px;padding:0 12px 0 6px;border-radius:999px;z-index:4">
      <span style="width:24px;height:24px;border-radius:50%;background:linear-gradient(135deg,#0050FF,#4D8DFF);display:flex;align-items:center;justify-content:center">${icon('sparkles', 13, '#fff', 2.4)}</span>
      <span class="f12 w8" style="color:#0034AA">${o.match || 92}% match for your skin</span></div>` : ''}
    ${o.thumbs !== false ? `<div class="col gap6" style="position:absolute;right:14px;bottom:40px;z-index:4">
      ${[0, 1, 2].map((i) => `<div style="width:44px;height:44px;border-radius:12px;background:${i === 0 ? '#fff' : 'rgba(255,255,255,.6)'};border:1.5px solid ${i === 0 ? '#0050FF' : 'rgba(255,255,255,.9)'};overflow:hidden;display:flex;align-items:flex-end;justify-content:center">${i === 2 ? `<img src="${photo(o.thumbPhoto || 'p-dropper')}" style="width:100%;height:100%;object-fit:cover">` : packshot(p, i === 0 ? 40 : 52)}</div>`).join('')}
      <div style="width:44px;height:44px;border-radius:12px;background:rgba(21,26,37,.55);color:#fff;font-size:12px;font-weight:800;display:flex;align-items:center;justify-content:center">+3</div>
    </div>` : ''}
    <div class="row center gap4" style="position:absolute;left:0;right:0;bottom:${o.dotsB || 36}px;z-index:3;display:${o.dots === false ? 'none' : 'flex'}">${[0, 1, 2, 3, 4, 5].map((i) => `<i style="display:block;height:6px;border-radius:3px;width:${i === 0 ? 16 : 6}px;background:${i === 0 ? '#151A25' : 'rgba(21,26,37,.2)'}"></i>`).join('')}</div>
  </div>`;
}

function titleBlock(p, o = {}) {
  const pct = off(p);
  return `<div class="row between"><span class="row gap6 f13 w8" style="color:${o.accent || '#0050FF'}">${p.brand}${icon('badge-check', 15, o.accent || '#0050FF', 2.4)}<span class="muted w6 f12">· Visit store</span></span>
    <span class="row gap4 f11 w7" style="color:#E5484D">${icon('flame', 13, '#E5484D', 2.4)}${o.hot || '1.2k bought this week'}</span></div>
  <div class="w8" style="font-size:20px;letter-spacing:-.03em;line-height:1.22;margin-top:6px;${o.dark ? 'color:#fff' : ''}">${p.name}</div>
  <div class="row gap8" style="margin-top:8px">
    <span class="row gap4" style="height:24px;padding:0 8px;border-radius:7px;background:#0E9F6E;color:#fff;font-size:12px;font-weight:800">${p.rating}${starFill(11, '#fff')}</span>
    <span class="f12 w6 muted">${p.reviews} ratings · ${o.revCount || '812'} reviews</span>
    <span class="f12 w6 muted">·</span><span class="f12 w6 muted">${p.size}</span>
  </div>
  <div class="row gap8" style="margin-top:12px;align-items:baseline">
    <span class="w8 tnum" style="font-size:26px;letter-spacing:-.03em;${o.dark ? 'color:#fff' : ''}">${rupee(o.price || p.price)}</span>
    <span class="f14 strike tnum">MRP ${rupee(p.mrp)}</span>
    <span class="tag" style="background:#E7F8F0;color:#0E9F6E">${pct}% OFF</span>
  </div>
  <div class="f11 muted w5" style="margin-top:2px">Inclusive of all taxes</div>`;
}

function etaStrip(o = {}) {
  return `<div class="row gap10" style="margin-top:14px;padding:11px 12px;border-radius:16px;background:${o.bg || '#E7F8F0'}">
    <span style="width:34px;height:34px;border-radius:11px;background:#fff;display:flex;align-items:center;justify-content:center">${icon(o.icon || 'bike', 18, o.c || '#0E9F6E', 2.2)}</span>
    <div style="flex:1;min-width:0"><div class="f13 w8" style="color:${o.c || '#0A7D57'}">${o.t || 'Delivered in 14 mins'}</div><div class="f11 w6 ellipsis" style="color:#4B5565;margin-top:1px">${o.s || 'from Partner store, Benz Circle · 2.1 km away'}</div></div>
    ${icon('chevron-right', 18, '#6B7385', 2.2)}
  </div>`;
}

function bottomBar(p, o = {}) {
  if (o.stepper) return `<div class="bbar"><div class="col" style="flex:none"><span class="f11 muted w7">${o.stepper} in cart</span><span class="w8 f18 tnum">${rupee(p.price * o.stepper)}</span></div>
    <div class="stepper" style="flex:1">${icon('minus', 20, '#fff', 3)}<span class="tnum">${o.stepper}</span>${icon('plus', 20, '#fff', 3)}</div>
    <div class="btn btn-dark" style="width:auto;padding:0 16px;height:54px">${icon('shopping-bag', 18, '#fff', 2.2)}Cart</div></div>`;
  return `<div class="bbar" style="${o.dark ? 'background:rgba(9,17,40,.96);border-top-color:rgba(255,255,255,.08)' : ''}">
    <div class="col" style="flex:none"><span class="row gap4 f11 w7" style="color:${o.dark ? 'rgba(255,255,255,.6)' : '#6B7385'}">${icon('timer', 12, o.dark ? '#7FA8FF' : '#0E9F6E', 2.6)}${o.eta || '14 MINS'}</span><span class="w8 f18 tnum" style="${o.dark ? 'color:#fff' : ''}">${rupee(o.price || p.price)}</span></div>
    <div class="btn btn-primary" style="flex:1">${icon('shopping-bag', 19, '#fff', 2.2)}${o.cta || 'Add to cart'}</div></div>${homeInd(!!o.dark)}`;
}

/* ------------------------------------------------------------- 058 PDP top */
function pdpTop(p, o = {}) {
  const sizes = o.sizes || [['15 ml', '₹329', false], ['30 ml', '₹549 · ₹18/ml', true], ['2 × 30 ml', '₹999 · save ₹99', false]];
  return `${stage(p, o.stage || {})}
  <div class="pd">
    ${titleBlock(p, o.title || {})}
    <div class="row gap8" style="margin-top:14px">${sizes.map(([a, b, on]) => `<div class="szp ${on ? 'on' : ''}"><span class="a" style="${on ? 'color:#0050FF' : ''}">${a}</span><span class="b">${b}</span></div>`).join('')}</div>
    ${etaStrip()}
    <div class="row gap10" style="margin-top:10px;padding:11px 12px;border-radius:16px;background:#F1F5FF">
      <span style="width:34px;height:34px;border-radius:11px;background:#fff;display:flex;align-items:center;justify-content:center">${icon('shield-check', 18, '#0050FF', 2.2)}</span>
      <div style="flex:1"><div class="f13 w8" style="color:#0034AA">Beauty Protect included</div><div class="f11 w6" style="color:#4B5565;margin-top:1px">Doesn't suit you in 14 days? Easy refund.</div></div>
      <span class="f12 w8 blue">Details</span>
    </div>
    <div class="row gap8" style="margin-top:10px">
      ${[['ticket-percent', 'Extra 10% off', 'on UPI above ₹499'], ['wallet', 'Use ₹50 Glow Cash', 'on this order']].map(([i, a, b]) => `<div class="row gap8" style="flex:1;padding:10px;border-radius:14px;border:1px dashed #C9D6F5;min-width:0">${icon(i, 18, '#0050FF', 2.2)}<div style="min-width:0"><div class="f12 w8 ellipsis">${a}</div><div class="f10 muted w6 ellipsis">${b}</div></div></div>`).join('')}
    </div>
  </div>
  ${o.bottom || bottomBar(p, o.bar || {})}`;
}

/* -------------------------------------------------------- 059 PDP scrolled */
function compactTop(p, o = {}) {
  return `<div style="background:rgba(255,255,255,.97);backdrop-filter:blur(20px);border-bottom:1px solid #E6E9F0;position:relative;z-index:20">${statusBar()}
    <div class="row gap10" style="padding:4px 12px 10px">
      <div class="iconbtn">${icon('arrow-left', 22, '#151A25', 2.2)}</div>
      <div style="width:40px;height:40px;border-radius:11px;background:${p.tint};display:flex;align-items:flex-end;justify-content:center;overflow:hidden;flex:none">${packshot(p, 38)}</div>
      <div style="flex:1;min-width:0"><div class="f13 w8 ellipsis">${p.name}</div><div class="f12 w6 muted"><b style="color:#151A25">${rupee(p.price)}</b> · ${p.size} · ${starFill(10)} ${p.rating}</div></div>
      <div class="iconbtn">${icon('share-2', 20, '#151A25', 2)}</div><div class="iconbtn">${icon('heart', 20, '#151A25', 2)}</div>
    </div>
    ${o.tabs !== false ? `<div class="row" style="padding:0 16px;gap:22px">${['Overview', 'Why for you', 'Ingredients', 'How to use', 'Reviews'].map((t, i) => `<span class="f13 ${i === (o.tab ?? 1) ? 'w8' : 'w6 muted'}" style="padding:8px 0 10px;white-space:nowrap;${i === (o.tab ?? 1) ? 'border-bottom:2.5px solid #0050FF;color:#151A25' : ''}">${t}</span>`).join('')}</div>` : ''}
  </div>`;
}

function pdpScrolled() {
  const p = P.niacin;
  const ing = [['Niacinamide', '10%', 'Minimises the look of pores & evens tone', '#EAF0FF', '#0050FF', 'flask-conical'], ['Zinc PCA', '1%', 'Balances oil through the day', '#E7F8F0', '#0E9F6E', 'droplets'], ['Panthenol', '0.5%', 'Calms & supports barrier', '#FFF6E5', '#B7791F', 'leaf']];
  return `${compactTop(p)}
  <div style="position:absolute;top:150px;left:0;right:0;bottom:0;overflow:hidden">
    <div class="sect" style="padding-top:16px">
      <div style="border-radius:24px;padding:16px;background:linear-gradient(140deg,#0A2B9C 0%,#0050FF 62%,#3A86FF 100%);color:#fff;position:relative;overflow:hidden">
        <div style="position:absolute;right:-40px;top:-50px;width:180px;height:180px;border-radius:50%;background:#7FD4FF;filter:blur(55px);opacity:.45"></div>
        <div class="row between" style="position:relative"><div class="row gap8">${blob(36, 'happy')}<div><div class="f11 w8" style="letter-spacing:.08em;opacity:.85">WHY GLOW PICKED THIS</div><div style="font-family:var(--f-display);font-weight:700;font-size:18px;letter-spacing:-.03em;margin-top:2px;white-space:nowrap">Made for <span class="serif" style="font-size:21px">your</span> T&#8209;zone</div></div></div>
          <span class="glass" style="height:28px;padding:0 10px;border-radius:999px;font-size:12px;font-weight:800;display:inline-flex;align-items:center;white-space:nowrap;flex:none">92% match</span></div>
        <div style="margin-top:14px;position:relative;display:grid;grid-template-columns:1fr 1fr;gap:8px">
          ${[['Texture', 62, 'Visible pores on nose & cheeks', '#FFD36B'], ['Clarity', 71, 'Mild oiliness on T-zone', '#7FD4FF']].map(([m, v, d, c]) => `<div class="glass" style="border-radius:16px;padding:10px 12px">
            <div class="row between"><span class="f12 w7" style="opacity:.9">${m}</span><span class="w8 f18 tnum">${v}<span class="f11" style="opacity:.6">/100</span></span></div>
            <div style="height:5px;border-radius:3px;background:rgba(255,255,255,.2);margin-top:6px"><i style="display:block;height:100%;width:${v}%;border-radius:3px;background:${c}"></i></div>
            <div class="f11 w5" style="opacity:.82;margin-top:6px;line-height:1.3">${d}</div></div>`).join('')}
        </div>
        <div class="row gap6 f12 w6" style="margin-top:12px;position:relative;opacity:.9">${icon('scan-face', 14, '#fff', 2.2)}From your scan on 24 Nov · combination skin</div>
      </div>
    </div>
    <div class="sect"><div class="row between"><span class="sec-title">Key ingredients</span><span class="f13 w8 blue row">Full list${icon('chevron-right', 16, '#0050FF', 2.6)}</span></div>
      <div class="row gap10" style="margin-top:12px;overflow:hidden;margin-right:-16px">
        ${ing.map(([n, pc, d, bg, c, ic]) => `<div class="ingc"><div class="row between"><span style="width:34px;height:34px;border-radius:11px;background:${bg};display:flex;align-items:center;justify-content:center">${icon(ic, 18, c, 2.2)}</span><span class="w8 f16" style="color:${c}">${pc}</span></div><div class="f14 w8" style="margin-top:10px">${n}</div><div class="f11 muted w5" style="margin-top:3px;line-height:1.4">${d}</div></div>`).join('')}
      </div></div>
    <div class="sect"><div class="sec-title">How to use</div>
      <div class="row gap8" style="margin-top:12px">
        ${[['sun', 'AM', 'After cleanser, 2–3 drops. Follow with SPF 50.', '#FFF6E5', '#B7791F'], ['moon', 'PM', 'Pat onto dry skin, then moisturiser. Skip with retinol.', '#EEF1FF', '#4F46E5']].map(([i, t, d, bg, c]) => `<div style="flex:1;border-radius:18px;background:${bg};padding:12px"><div class="row gap6">${icon(i, 17, c, 2.4)}<span class="w8 f14" style="color:${c}">${t}</span></div><div class="f12 w5" style="margin-top:6px;line-height:1.4;color:#3A4152">${d}</div></div>`).join('')}
      </div></div>
    <div class="sect"><div class="row between"><span class="f14 w8">Suits skin types</span></div>
      <div class="row gap6" style="margin-top:8px;flex-wrap:wrap">${[['Oily', 1], ['Combination', 1], ['Acne-prone', 1], ['Normal', 1], ['Very dry', 0]].map(([t, ok]) => `<span class="chip" style="height:30px;font-size:12px;${ok ? '' : 'color:#9AA1B2;text-decoration:line-through'}">${ok ? icon('check', 13, '#0E9F6E', 3) : ''}${t}</span>`).join('')}</div>
      <div class="row gap6" style="margin-top:12px;flex-wrap:wrap">${['Fragrance-free', 'Alcohol-free', 'Non-comedogenic', 'Vegan'].map((t) => `<span class="tag" style="background:#F1F3F8;color:#3A4152;height:26px;font-size:11px">${icon('leaf', 12, '#0E9F6E', 2.4)}&nbsp;${t}</span>`).join('')}</div>
      <div class="row gap8 f11 muted w5" style="margin-top:14px;line-height:1.4;align-items:flex-start">${icon('info', 14, '#9AA1B2', 2.2)}<span>Match scores are cosmetic insights from your selfie scan, not medical advice. Patch test before first use.</span></div>
    </div>
  </div>
  ${bottomBar(p)}`;
}

/* --------------------------------------------------- 060 ingredients sheet */
function ingredientsSheet() {
  const list = [['Aqua', 'Base', '#F1F3F8', '#3A4152'], ['Niacinamide', 'Active · 10%', '#EAF0FF', '#0050FF'], ['Pentylene Glycol', 'Hydrator', '#E8F3FF', '#1D6FD6'], ['Zinc PCA', 'Active · 1%', '#E7F8F0', '#0E9F6E'], ['Glycerin', 'Humectant', '#E8F3FF', '#1D6FD6'], ['Panthenol', 'Soothing', '#FFF6E5', '#B7791F'], ['Tamarindus Indica Seed Gum', 'Texture', '#F2EEFF', '#6B4EFF'], ['Xanthan Gum', 'Texture', '#F2EEFF', '#6B4EFF'], ['Sodium Hyaluronate', 'Hydrator', '#E8F3FF', '#1D6FD6'], ['Ethylhexylglycerin', 'Preservative', '#F1F3F8', '#3A4152'], ['Phenoxyethanol', 'Preservative · 0.9%', '#F1F3F8', '#3A4152']];
  return sheet(pdpScrolled(), `
    <div class="row between"><div><div class="w8 f20" style="letter-spacing:-.02em">Full ingredients</div><div class="f12 muted w6" style="margin-top:2px">11 ingredients · INCI order, highest first</div></div>
    <span class="chip" style="height:32px">${icon('copy', 14, '#3A4152', 2.2)}Copy</span></div>
    <div class="row gap6" style="margin-top:14px;flex-wrap:wrap">
      ${[['circle-check', 'Fragrance-free'], ['circle-check', 'No essential oils'], ['circle-check', 'Alcohol-free'], ['circle-check', 'Safe in pregnancy*']].map(([i, t]) => `<span class="tag" style="background:#E7F8F0;color:#0A7D57;height:28px;font-size:11.5px">${icon(i, 13, '#0E9F6E', 2.6)}&nbsp;${t}</span>`).join('')}
    </div>
    <div style="margin-top:14px;border-radius:18px;border:1px solid #E6E9F0;overflow:hidden">
      ${list.map(([n, t, bg, c], i) => `<div class="row between" style="padding:10px 14px;${i ? 'border-top:1px solid #EEF1F6' : ''}"><span class="row gap10"><span class="f11 w7 muted2 tnum" style="width:16px">${String(i + 1).padStart(2, '0')}</span><span class="f13 w7">${n}</span></span><span class="tag" style="background:${bg};color:${c}">${t}</span></div>`).join('')}
    </div>
    <div class="row gap8 f11 muted w5" style="margin-top:12px;line-height:1.4;align-items:flex-start">${icon('info', 14, '#9AA1B2', 2.2)}<span>*Check with your doctor. Ingredient list as printed by the brand; batches may vary.</span></div>
  `, { h: 700 });
}

/* ----------------------------------------------------------- 061 reviews */
function reviews() {
  const hist = [[5, 72], [4, 18], [3, 6], [2, 2], [1, 2]];
  const rv = (img, name, place, skin, n, title, body, days, help, ph) => `<div class="rv">
    <div class="row gap10">${avatar(photo(img), 38)}<div style="flex:1;min-width:0"><div class="row gap6"><span class="f14 w8">${name}</span>${icon('badge-check', 14, '#0050FF', 2.4)}</div><div class="f11 muted w6">${place} · ${days}</div></div>
    <span class="row gap4" style="height:22px;padding:0 7px;border-radius:6px;background:${n >= 4 ? '#0E9F6E' : '#F5A524'};color:#fff;font-size:11.5px;font-weight:800">${n}${starFill(10, '#fff')}</span></div>
    <div class="row gap6" style="margin-top:10px"><span class="tag" style="background:#F1F5FF;color:#0050FF">${skin}</span><span class="tag" style="background:#F1F3F8;color:#3A4152">Used 4 weeks</span><span class="tag" style="background:#E7F8F0;color:#0E9F6E">Verified buyer</span></div>
    <div class="f14 w8" style="margin-top:10px">${title}</div>
    <div class="f13 w5" style="margin-top:4px;line-height:1.45;color:#3A4152">${body}</div>
    ${ph ? `<div class="row gap6" style="margin-top:10px">${ph.map((x) => `<img src="${photo(x)}" style="width:64px;height:64px;border-radius:12px;object-fit:cover">`).join('')}</div>` : ''}
    <div class="row gap16 f12 w7 muted" style="margin-top:12px"><span class="row gap4">${icon('thumbs-up', 14, '#6B7385', 2.2)}Helpful (${help})</span><span>Report</span></div>
  </div>`;
  return `<div style="background:#fff">${statusBar()}${topBar('Ratings & reviews', { sub: 'Clarity Pop 10% Niacinamide Serum', actions: ['search'] })}</div>
  <div style="padding:12px 16px 0">
    <div class="card-b row gap16" style="padding:16px">
      <div class="col" style="align-items:center;flex:none;width:96px"><span class="w8 tnum" style="font-size:42px;letter-spacing:-.05em;line-height:1">4.7</span><span class="row" style="margin-top:6px">${stars(4.7, 13)}</span><span class="f11 muted w6" style="margin-top:6px;text-align:center">3,412 ratings<br>812 reviews</span></div>
      <div style="flex:1">${hist.map(([s, pc]) => `<div class="row gap8" style="margin:4px 0"><span class="f12 w7 tnum" style="width:10px">${s}</span>${starFill(10, '#C9CFDB')}<div class="hbar"><i style="width:${pc}%;background:${s >= 4 ? '#0E9F6E' : s === 3 ? '#F5A524' : '#E5484D'}"></i></div><span class="f11 muted w6 tnum" style="width:28px;text-align:right">${pc}%</span></div>`).join('')}</div>
    </div>
    <div class="row gap8" style="margin-top:12px;padding:10px 12px;border-radius:16px;background:#F1F5FF">${blob(30, 'happy', { cheeks: false })}<span class="f12 w6" style="color:#0034AA;line-height:1.35"><b>89% of people with combination skin</b> like you rated this 4★ or more</span></div>
    <div class="row gap8" style="margin-top:14px;overflow:hidden;margin-right:-16px">${['All', 'Combination', 'Oily', 'Dry', 'Sensitive', 'With photos'].map((t, i) => `<span class="chip ${i === 1 ? 'on' : ''}" style="height:32px">${t}</span>`).join('')}</div>
    <div class="row between" style="margin-top:16px"><span class="f14 w8">Customer photos</span><span class="f12 w8 blue">See all 146</span></div>
    <div class="row gap8" style="margin-top:8px">${['w-smile', 'p-dropper', 'w-denim', 'p-serumwhite', 'w-dark'].map((x, i) => `<div style="position:relative;flex:1;height:64px;border-radius:12px;overflow:hidden"><img src="${photo(x)}" style="width:100%;height:100%;object-fit:cover">${i === 4 ? '<div style="position:absolute;inset:0;background:rgba(21,26,37,.55);color:#fff;font-weight:800;font-size:13px;display:flex;align-items:center;justify-content:center">+141</div>' : ''}</div>`).join('')}</div>
    <div class="row between" style="margin-top:16px"><span class="f14 w8">Most helpful</span><span class="row gap4 f12 w7 muted">${icon('arrow-up-down', 14, '#6B7385', 2.2)}Sort</span></div>
    ${rv('w-smile', 'Sravani K.', 'Vijayawada', 'Combination', 5, 'Pores look smaller in 3 weeks', 'Bought after my Glow scan said texture 58. Light, no stickiness, layers well under sunscreen. Delivered in 12 minutes, still sealed.', '2 days ago', 214, ['p-serumwhite', 'w-denim'])}
    ${rv('m-glasses', 'Harsha Vardhan', 'Guntur', 'Oily', 4, 'Good, mild tingling first 2 days', 'Oil control is real by evening. Tingled a little at first, settled after day 3.', '1 week ago', 87)}
  </div>`;
}

/* -------------------------------------------------- 062 shade selector */
function shadeSheet() {
  const p = P.lip;
  const shades = [['#B8475F', 'Chai Rose', 'Pink-nude'], ['#A3261F', 'Brick Red', 'Classic red'], ['#C76B5A', 'Nude Pecan', 'Warm nude'], ['#7D1E3C', 'Berry Wine', 'Deep berry'], ['#E06A7A', 'Guava', 'Coral pink'], ['#8E3B2E', 'Cinnamon', 'Brown nude'], ['#D2546B', 'Gulab', 'Rose pink'], ['#5E1A2A', 'Mulberry', 'Plum'], ['#C2412F', 'Kesari', 'Orange red']];
  const under = pdpTop(p, { stage: { match: 88, thumbPhoto: 'w-redlip' }, sizes: [['4.2 g', 'Single', true], ['Duo', '₹699', false], ['Mini', '₹199', false]], title: { accent: '#D6336C', hot: '3.1k bought this week' } });
  const tones = [['#F1C7A5', 'Fair'], ['#C98B5E', 'Medium'], ['#7A4A2C', 'Deep']];
  return sheet(under, `
    <div class="row between"><div><div class="w8 f20" style="letter-spacing:-.02em">Pick your shade</div><div class="f12 muted w6" style="margin-top:2px">Velvetine Matte Bullet · 16-hour wear</div></div>
    <span class="chip on-blue" style="height:32px">${icon('scan-face', 14, '#0050FF', 2.2)}Try on</span></div>
    <div style="margin-top:14px;border-radius:20px;background:linear-gradient(135deg,#FBEAEE,#FFF7FA);padding:14px;position:relative;overflow:hidden">
      <div class="row gap12">
        <div style="width:84px;height:96px;border-radius:16px;background:#fff;display:flex;align-items:flex-end;justify-content:center;flex:none">${packshot(p, 90)}</div>
        <div style="flex:1"><div class="row gap6"><span style="width:14px;height:14px;border-radius:50%;background:#B8475F"></span><span class="w8 f16">Chai Rose</span></div>
          <div class="f12 w6 muted" style="margin-top:2px">Pink-nude · cool undertone</div>
          <div class="f11 w8" style="margin-top:10px;color:#4A0B1F;letter-spacing:.04em">HOW IT LOOKS ON</div>
          <div class="row gap6" style="margin-top:6px">${tones.map(([t, n]) => `<div class="col" style="align-items:center;flex:1"><div style="width:100%;height:30px;border-radius:9px;background:${t};position:relative;overflow:hidden"><i style="position:absolute;left:16%;right:16%;top:9px;height:12px;border-radius:50%;background:${shade('#B8475F', t === '#7A4A2C' ? -18 : 0)};opacity:.95"></i></div><span class="f10 w7 muted" style="margin-top:3px">${n}</span></div>`).join('')}</div>
        </div>
      </div>
    </div>
    <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:14px">
      ${shades.map(([c, n, d], i) => `<div style="border-radius:16px;border:1.5px solid ${i === 0 ? '#D6336C' : '#E6E9F0'};background:${i === 0 ? '#FFF5F8' : '#fff'};padding:10px;position:relative">
        <span style="display:block;width:38px;height:38px;border-radius:50%;background:radial-gradient(circle at 35% 30%,${shade(c, 35)},${c} 60%,${shade(c, -25)})"></span>
        <div class="f12 w8" style="margin-top:8px">${n}</div><div class="f10 muted w6">${d}</div>
        ${i === 0 ? `<span style="position:absolute;top:8px;right:8px">${icon('circle-check', 18, '#D6336C', 2.6)}</span>` : ''}
        ${i === 3 ? `<span class="tag" style="position:absolute;top:8px;right:8px;height:18px;font-size:9px;background:#FDEDEE;color:#E5484D">2 LEFT</span>` : ''}
        ${i === 7 ? `<span class="tag" style="position:absolute;top:8px;right:8px;height:18px;font-size:9px;background:#F1F3F8;color:#9AA1B2">SOLD OUT</span>` : ''}
      </div>`).join('')}
    </div>
    <div class="btn btn-primary" style="margin-top:16px;background:linear-gradient(180deg,#E0457B,#C2185B);box-shadow:0 12px 28px -8px rgba(194,24,91,.45)">Add Chai Rose · ₹399</div>
  `, { h: 704 });
}

/* ------------------------------------------------------- 063 out of stock */
function outOfStock() {
  const p = P.vitc;
  return `<div style="filter:grayscale(.15)">${stage(p, { h: 330, shotH: 220, match: false, thumbs: false, shotB: 30, dotsB: 20 })}</div>
  <div style="position:absolute;top:104px;left:16px;z-index:5" class="row gap6"><span class="tag" style="background:#151A25;color:#fff;height:28px;font-size:11.5px">${icon('package-x', 13, '#fff', 2.4)}&nbsp;Out of stock near you</span></div>
  <div class="pd">
    <div class="row gap6 f13 w8" style="color:#C2410C">${p.brand}${icon('badge-check', 15, '#C2410C', 2.4)}</div>
    <div class="w8" style="font-size:20px;letter-spacing:-.03em;line-height:1.22;margin-top:6px">${p.name}</div>
    <div class="row gap8" style="margin-top:8px;align-items:baseline"><span class="w8 tnum f22" style="color:#9AA1B2">${rupee(p.price)}</span><span class="f13 strike">MRP ${rupee(p.mrp)}</span><span class="f12 muted w6">· ${p.size}</span></div>
    <div style="margin-top:14px;border-radius:20px;border:1.5px solid #0050FF;background:#F1F5FF;padding:14px">
      <div class="row gap10"><span style="width:38px;height:38px;border-radius:12px;background:#0050FF;display:flex;align-items:center;justify-content:center">${icon('truck', 19, '#fff', 2.2)}</span>
      <div style="flex:1"><div class="f14 w8">Get it tomorrow by 7 PM</div><div class="f12 w6 muted" style="margin-top:1px">Standard delivery from our Vijayawada warehouse · free</div></div></div>
      <div class="btn btn-primary btn-md" style="margin-top:12px">Order with Standard delivery</div>
    </div>
    <div class="row gap10" style="margin-top:10px;padding:12px 14px;border-radius:16px;border:1px solid #E6E9F0">
      ${icon('bell-ring', 20, '#151A25', 2.2)}<div style="flex:1"><div class="f13 w8">Notify me when it's back in 14 mins</div><div class="f11 muted w6">Usually restocked in 2 days · 214 waiting</div></div><span class="toggle on"></span>
    </div>
  </div>
  <div style="background:#fff;padding-bottom:120px">
    <div class="px16 row between" style="margin-top:20px"><div><div class="sec-title">Available in 14 mins instead</div><div class="sec-sub">Same Vitamin C benefits, in stock near you</div></div></div>
    <div class="hscroll" style="margin-top:12px">${[[P.kesar, 84], [P.niacin, 92], [P.toner, 81]].map(([q, m]) => productCard(q, {})).join('')}</div>
  </div>
  ${homeInd()}`;
}

/* ------------------------------------------------------------ 064 gallery */
function gallery() {
  const p = P.niacin;
  return `<div style="position:absolute;inset:0;background:radial-gradient(90% 60% at 50% 45%,#1E2A4A 0%,#0A0F1C 70%)"></div>
  <div style="position:absolute;width:300px;height:300px;border-radius:50%;left:45px;top:230px;background:#3D7BFF;filter:blur(90px);opacity:.35"></div>
  ${statusBar(true)}
  <div class="row between px16" style="position:relative;margin-top:4px">
    <div class="gbtn glass">${icon('x', 22, '#fff', 2.4)}</div>
    <span class="glass" style="height:32px;padding:0 14px;border-radius:999px;color:#fff;font-size:13px;font-weight:800;display:inline-flex;align-items:center">1 / 6</span>
    <div class="gbtn glass">${icon('share-2', 20, '#fff', 2.2)}</div>
  </div>
  <div style="position:absolute;left:50%;top:150px;transform:translateX(-50%) scale(1)">${ps(p, 470)}</div>
  <div class="glass row gap6" style="position:absolute;left:50%;transform:translateX(-50%);top:640px;height:32px;padding:0 12px;border-radius:999px;color:#fff;font-size:12px;font-weight:700;white-space:nowrap">${icon('zoom-in', 14, '#fff', 2.2)}Pinch or double-tap to zoom</div>
  <div class="row center gap8" style="position:absolute;left:0;right:0;bottom:44px">
    ${[0, 1, 2, 3, 4, 5].map((i) => `<div style="width:50px;height:50px;border-radius:13px;overflow:hidden;border:2px solid ${i === 0 ? '#fff' : 'rgba(255,255,255,.18)'};background:${i < 2 ? '#EAF0FF' : '#222'};opacity:${i === 0 ? 1 : .7};display:flex;align-items:flex-end;justify-content:center">${i < 2 ? packshot(p, i ? 60 : 46) : `<img src="${photo(['p-dropper', 'p-serumwhite', 'w-smile', 'p-oilhand'][i - 2])}" style="width:100%;height:100%;object-fit:cover">`}</div>`).join('')}
  </div>
  ${homeInd(true)}`;
}

/* ------------------------------------------------------- 065 write review */
function writeReview() {
  const p = P.niacin;
  return `<div style="background:#fff">${statusBar()}${topBar('Write a review', { close: true, right: '<span class="f14 w8 muted2" style="padding-right:6px">Save draft</span>' })}</div>
  <div style="padding:8px 16px 0">
    <div class="row gap12" style="padding:12px;border-radius:18px;background:#fff;border:1px solid #E6E9F0">
      <div style="width:54px;height:54px;border-radius:14px;background:${p.tint};display:flex;align-items:flex-end;justify-content:center;flex:none">${packshot(p, 52)}</div>
      <div style="flex:1;min-width:0"><div class="f13 w8 ellipsis">${p.name}</div><div class="f11 muted w6">Delivered 26 Nov · Order #GV2841</div></div>
    </div>
    <div class="col" style="align-items:center;margin-top:14px">
      <div class="f15 w8">How would you rate it?</div>
      <div class="row gap10" style="margin-top:12px">${[1, 2, 3, 4, 5].map((i) => starFill(36, i <= 4 ? '#F5A524' : '#DDE2EC')).join('')}</div>
      <div class="f13 w8" style="margin-top:8px;color:#B7791F">Really good</div>
    </div>
    <div class="label" style="margin-top:14px">What did you notice?</div>
    <div class="row gap8" style="flex-wrap:wrap">${[['Smaller-looking pores', 1], ['Less oily', 1], ['Lightweight', 1], ['Glow', 0], ['Tingling', 0]].map(([t, on]) => `<span class="chip ${on ? 'on-blue' : ''}" style="height:32px;font-size:12.5px">${on ? icon('check', 13, '#0050FF', 3) : ''}${t}</span>`).join('')}</div>
    <div class="label" style="margin-top:14px">Your skin type</div>
    <div class="row gap8">${['Oily', 'Combination', 'Dry', 'Sensitive'].map((t, i) => `<span class="chip ${i === 1 ? 'on' : ''}" style="height:32px;font-size:12.5px">${t}</span>`).join('')}</div>
    <div class="label" style="margin-top:14px">Add photos <span class="muted w6">· earn ₹20 Glow Cash</span></div>
    <div class="row gap8">
      <div style="width:76px;height:76px;border-radius:16px;overflow:hidden;position:relative"><img src="${photo('p-serumwhite')}" style="width:100%;height:100%;object-fit:cover"><span style="position:absolute;top:5px;right:5px;width:20px;height:20px;border-radius:50%;background:rgba(21,26,37,.7);display:flex;align-items:center;justify-content:center">${icon('x', 12, '#fff', 3)}</span></div>
      <div style="width:76px;height:76px;border-radius:16px;overflow:hidden;position:relative"><img src="${photo('w-smile')}" style="width:100%;height:100%;object-fit:cover"><span style="position:absolute;top:5px;right:5px;width:20px;height:20px;border-radius:50%;background:rgba(21,26,37,.7);display:flex;align-items:center;justify-content:center">${icon('x', 12, '#fff', 3)}</span></div>
      ${[0, 1].map(() => `<div style="width:76px;height:76px;border-radius:16px;border:1.5px dashed #B9CFFF;background:#F7F9FF;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px">${icon('image-plus', 22, '#0050FF', 2)}<span class="f10 w7 blue">Add</span></div>`).join('')}
    </div>
    <div class="label" style="margin-top:14px">Tell others more</div>
    <div style="border-radius:16px;border:1.5px solid #0050FF;box-shadow:0 0 0 4px rgba(0,80,255,.1);padding:10px 14px;height:84px;position:relative">
      <div class="f14 w5" style="line-height:1.45">Week 3 and my nose pores look visibly smaller. Absorbs fast, no white cast under sunscreen<span style="display:inline-block;width:2px;height:17px;background:#0050FF;vertical-align:-3px;margin-left:1px"></span></div>
      <span class="f11 muted2 w6" style="position:absolute;right:12px;bottom:8px">96 / 500</span>
    </div>
  </div>
  <div style="position:absolute;left:0;right:0;bottom:0;padding:12px 16px 34px;background:#fff;border-top:1px solid #E6E9F0"><div class="btn btn-primary">Post review · earn ₹20</div></div>
  ${homeInd()}`;
}

/* ----------------------------------------------- 066 added + FBT sheet */
function addedFbt() {
  const p = P.niacin;
  const under = pdpTop(p, { bar: {}, bottom: bottomBar(p, { stepper: 1 }) });
  const items = [[P.niacin, true, 'This item'], [P.ceramide, true, 'Moisturise'], [P.spf, true, 'Protect']];
  return sheet(under, `
    <div class="row gap10" style="padding:10px 12px;border-radius:14px;background:#E7F8F0">${icon('circle-check', 20, '#0E9F6E', 2.6)}<span class="f13 w8" style="color:#0A7D57;flex:1">Added to cart</span><span class="f12 w8" style="color:#0A7D57">View cart</span></div>
    <div class="row between" style="margin-top:16px"><div><div class="w8 f18" style="letter-spacing:-.02em">Frequently bought together</div><div class="f12 muted w6" style="margin-top:2px">Niacinamide works best between these two</div></div></div>
    <div class="row" style="margin-top:14px;gap:4px;align-items:stretch">
      ${items.map(([q, on, l], i) => `${i ? `<div style="display:flex;align-items:center">${icon('plus', 16, '#9AA1B2', 2.6)}</div>` : ''}<div style="flex:1;min-width:0;border-radius:16px;border:1.5px solid ${on ? '#0050FF' : '#E6E9F0'};padding:8px;position:relative;background:#fff">
        <span class="check on" style="position:absolute;top:7px;left:7px;width:20px;height:20px;border-radius:6px">${icon('check', 12, '#fff', 3.4)}</span>
        <div style="height:80px;border-radius:12px;background:${q.tint};display:flex;align-items:flex-end;justify-content:center">${packshot(q, 74)}</div>
        <div class="f10 w8 blue" style="margin-top:6px;letter-spacing:.04em">${l.toUpperCase()}</div>
        <div class="f11 w7" style="line-height:1.25;height:28px;overflow:hidden;margin-top:2px">${q.name}</div>
        <div class="f13 w8 tnum" style="margin-top:4px">${rupee(q.price)}</div>
      </div>`).join('')}
    </div>
    <div class="row between" style="margin-top:16px;padding:12px 14px;border-radius:16px;background:#F5F7FB">
      <div><div class="f12 muted w6">Bundle price for 3</div><div class="row gap6" style="align-items:baseline"><span class="w8 f20 tnum">₹1,399</span><span class="strike f13 tnum">₹1,573</span></div></div>
      <span class="tag" style="background:#E7F8F0;color:#0E9F6E;height:26px;font-size:12px">You save ₹174</span>
    </div>
    <div class="btn btn-primary" style="margin-top:14px">Add 2 more · ₹850</div>
  `, { h: 510 });
}

/* --------------------------------------------------- 067 men's PDP */
function menPdp() {
  const p = P.mTrimmer;
  const specs = [['battery-charging', 'Runtime', '120 min · USB-C'], ['ruler', 'Lengths', '0.5–10 mm · 20 steps'], ['droplets', 'Washable', 'IPX7 waterproof'], ['shield-check', 'Warranty', '2 yrs · doorstep swap']];
  return `<div class="stage" style="height:380px;background:radial-gradient(90% 70% at 50% 70%,#24396F 0%,#0E1A38 55%,#070F24 100%)">
      <div style="position:absolute;width:240px;height:240px;border-radius:50%;left:75px;top:110px;background:#2F6BFF;filter:blur(80px);opacity:.4"></div>
      <div style="position:absolute;left:50%;bottom:40px;transform:translateX(-50%)">${packshot(p, 270)}</div>
      ${statusBar(true)}
      <div class="row between px16" style="position:relative;z-index:4;margin-top:4px">${gl('arrow-left', { dark: true })}<div class="row gap8">${gl('search', { dark: true })}${gl('share-2', { dark: true })}${gl('heart', { dark: true })}</div></div>
      <div class="glass row gap6" style="position:absolute;left:16px;bottom:44px;height:34px;padding:0 12px 0 8px;border-radius:999px;z-index:4;color:#fff">${icon('award', 16, '#FFE15A', 2.4)}<span class="f12 w8">#1 trimmer in Vijayawada</span></div>
      <div class="col gap6" style="position:absolute;right:14px;bottom:40px;z-index:4">${['m-beardtrim', 'm-barber', 'm-cap'].map((x, i) => `<div style="width:44px;height:44px;border-radius:12px;overflow:hidden;border:1.5px solid ${i === 0 ? '#3D7BFF' : 'rgba(255,255,255,.2)'}"><img src="${photo(x)}" style="width:100%;height:100%;object-fit:cover"></div>`).join('')}</div>
  </div>
  <div class="pd" style="background:#0E1A38;color:#fff">
    <div class="row between"><span class="row gap6 f13 w8" style="color:#7FA8FF">${p.brand}${icon('badge-check', 15, '#7FA8FF', 2.4)}</span><span class="row gap4 f11 w7" style="color:#FF8A80">${icon('flame', 13, '#FF8A80', 2.4)}640 bought this week</span></div>
    <div class="w8" style="font-size:20px;letter-spacing:-.03em;line-height:1.22;margin-top:6px">${p.name}</div>
    <div class="row gap8" style="margin-top:8px"><span class="row gap4" style="height:24px;padding:0 8px;border-radius:7px;background:#0E9F6E;color:#fff;font-size:12px;font-weight:800">${p.rating}${starFill(11, '#fff')}</span><span class="f12 w6" style="color:rgba(255,255,255,.6)">${p.reviews} ratings · 1 unit</span></div>
    <div class="row gap8" style="margin-top:12px;align-items:baseline"><span class="w8 tnum" style="font-size:26px;letter-spacing:-.03em">${rupee(p.price)}</span><span class="f14 tnum" style="color:rgba(255,255,255,.4);text-decoration:line-through">MRP ${rupee(p.mrp)}</span><span class="tag" style="background:rgba(14,159,110,.2);color:#4ADE9F">48% OFF</span></div>
    <div style="margin-top:14px;border-radius:18px;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.08)">
      ${specs.map(([i, a, b], k) => `<div class="row gap12" style="padding:11px 14px;${k ? 'border-top:1px solid rgba(255,255,255,.07)' : ''}"><span style="width:32px;height:32px;border-radius:10px;background:rgba(61,123,255,.16);display:flex;align-items:center;justify-content:center">${icon(i, 16, '#7FA8FF', 2.2)}</span><span class="f12 w6" style="color:rgba(255,255,255,.6);width:84px">${a}</span><span class="f13 w7" style="flex:1">${b}</span></div>`).join('')}
    </div>
    <div class="row gap10" style="margin-top:10px;padding:11px 12px;border-radius:16px;background:rgba(14,159,110,.14)">${icon('bike', 18, '#4ADE9F', 2.2)}<div style="flex:1"><div class="f13 w8" style="color:#4ADE9F">Delivered in 12 mins</div><div class="f11 w6" style="color:rgba(255,255,255,.55)">Sealed box · open-box check on delivery</div></div></div>
  </div>
  ${bottomBar(p, { dark: true, eta: '12 MINS' })}`;
}

/* ------------------------------------------------------ 068 share sheet */
function shareSheet() {
  const p = P.niacin;
  const apps = [['#25D366', 'message-circle', 'WhatsApp'], ['linear-gradient(135deg,#F9CE34,#EE2A7B,#6228D7)', 'instagram', 'Stories'], ['#0050FF', 'send', 'Messages'], ['#151A25', 'link', 'Copy link'], ['#EEF1F6', 'ellipsis', 'More']];
  return sheet(pdpTop(p), `
    <div class="w8 f20" style="letter-spacing:-.02em">Share with a friend</div>
    <div class="f12 muted w6" style="margin-top:2px">They get ₹50 off their first order. You earn ₹50 Glow Cash.</div>
    <div style="margin-top:16px;border-radius:24px;overflow:hidden;position:relative;background:linear-gradient(150deg,#0A2B9C 0%,#0050FF 60%,#3A86FF 100%);padding:16px;color:#fff;height:206px">
      <div style="position:absolute;right:-40px;top:-50px;width:200px;height:200px;border-radius:50%;background:#7FD4FF;filter:blur(55px);opacity:.5"></div>
      <div style="position:absolute;right:16px;bottom:-6px;width:130px;height:180px;display:flex;align-items:flex-end;justify-content:center">${ps(p, 176)}</div>
      <div style="position:relative;width:190px">
        ${L.wordmark(20, '#fff')}
        <div class="row gap8" style="margin-top:14px">${avatar(photo('w-white'), 28)}<span class="f12 w7" style="opacity:.9">Ananya recommends</span></div>
        <div class="w8 f15" style="margin-top:8px;line-height:1.3">${p.name}</div>
        <div class="row gap6" style="margin-top:8px;align-items:baseline"><span class="w8 f20">₹499</span><span class="f12" style="opacity:.6;text-decoration:line-through">₹549</span></div>
        <span class="glass" style="display:inline-flex;align-items:center;height:26px;padding:0 10px;border-radius:999px;font-size:11px;font-weight:800;margin-top:10px">₹50 OFF · code ANANYA50</span>
      </div>
    </div>
    <div class="row between" style="margin-top:18px">
      ${apps.map(([bg, ic, n]) => `<div class="col" style="align-items:center;gap:6px;width:62px"><span style="width:54px;height:54px;border-radius:18px;background:${bg};display:flex;align-items:center;justify-content:center">${icon(ic, 24, ic === 'ellipsis' ? '#151A25' : '#fff', 2.2)}</span><span class="f11 w7">${n}</span></div>`).join('')}
    </div>
    <div class="row gap10" style="margin-top:18px;height:50px;border-radius:14px;border:1.5px dashed #B9CFFF;background:#F7F9FF;padding:0 8px 0 14px">
      <span class="f13 w6 muted ellipsis" style="flex:1">glowvai.in/p/clarity-pop?ref=ANANYA50</span>
      <span class="btn btn-sm btn-primary" style="height:36px">${icon('copy', 14, '#fff', 2.4)}Copy</span>
    </div>
  `, { h: 520 });
}

/* ------------------------------------------- 069 not ideal for your skin */
function notIdeal() {
  const p = P.kesar;
  return `${stage(p, { h: 262, shotH: 176, match: false, thumbs: false, shotB: 26, dotsB: 16, glow: '#E07A1F' })}
  <div class="glass-light row gap6" style="position:absolute;left:16px;top:208px;height:32px;padding:0 12px 0 8px;border-radius:999px;z-index:5">${icon('triangle-alert', 15, '#B45309', 2.4)}<span class="f12 w8" style="color:#92400E">48% match for your skin</span></div>
  <div class="pd">
    <div class="row gap6 f13 w8" style="color:#B1600F">${p.brand}${icon('badge-check', 15, '#B1600F', 2.4)}</div>
    <div class="row between" style="margin-top:4px;align-items:flex-end"><div class="w8" style="font-size:19px;letter-spacing:-.03em;line-height:1.22">${p.name}</div><span class="w8 f20 tnum" style="flex:none;margin-left:10px">${rupee(p.price)}</span></div>
    <div style="margin-top:14px;border-radius:22px;background:linear-gradient(160deg,#FFF7E6,#FFEFD6);border:1px solid #FCD9A0;padding:14px;position:relative;overflow:hidden">
      <div class="row gap10" style="align-items:flex-start">${blob(44, 'think')}<div style="flex:1"><div class="w8 f16" style="color:#7A3E00">Heads up — this may not suit you</div><div class="f12 w5" style="color:#7A4A12;margin-top:3px;line-height:1.4">Better we tell you now than you waste ₹699.</div></div></div>
      <div style="margin-top:12px;background:rgba(255,255,255,.7);border-radius:14px">
        ${[['flask-conical', 'Added fragrance + saffron oils', 'Common trigger for sensitive skin'], ['scan-face', 'Your scan: Clarity 54 · cheek redness', 'Scanned 24 Nov · sensitive tendency'], ['droplet', 'Rich, heavy oil texture', 'May feel greasy on your oily T-zone']].map(([i, a, b], k) => `<div class="row gap10" style="padding:10px 12px;align-items:flex-start;${k ? 'border-top:1px solid #FBE3BC' : ''}">${icon(i, 16, '#B45309', 2.2)}<div><div class="f12 w8" style="color:#3B2300">${a}</div><div class="f11 w6" style="color:#9A6A2E;margin-top:1px">${b}</div></div></div>`).join('')}
      </div>
    </div>
    <div class="row between" style="margin-top:18px"><div><div class="sec-title" style="font-size:16px">Better matches for you</div><div class="sec-sub">Same night-glow goal, gentler on redness</div></div></div>
    <div class="row gap10" style="margin-top:10px">
      ${[[P.ceramide, 94, 'Fragrance-free · calming'], [P.niacin, 92, 'Evens tone · lightweight']].map(([q, m, d]) => `<div class="row gap10" style="flex:1;min-width:0;border-radius:18px;border:1px solid #E6E9F0;padding:8px;background:#fff">
        <div style="width:58px;height:70px;border-radius:12px;background:${q.tint};display:flex;align-items:flex-end;justify-content:center;flex:none;position:relative">${packshot(q, 64)}</div>
        <div style="min-width:0"><span class="tag" style="background:linear-gradient(90deg,#0050FF,#3D7BFF);color:#fff;height:19px;font-size:9.5px">${m}% MATCH</span><div class="f12 w8 ellipsis" style="margin-top:5px">${q.brand}</div><div class="f10 muted w6 ellipsis">${d}</div><div class="f13 w8 tnum" style="margin-top:3px">${rupee(q.price)}</div></div>
      </div>`).join('')}
    </div>
  </div>
  <div class="bbar"><div class="btn btn-ghost" style="flex:1;font-size:15px">Buy anyway</div><div class="btn btn-primary" style="flex:1.4;font-size:15px">${icon('sparkles', 18, '#fff', 2.2)}See safer picks</div></div>${homeInd()}`;
}

/* ---------------------------------------------------------------- export */
module.exports = [
  { id: '058', slug: 'pdp-top', title: 'Product — detail top', html: pdpTop(P.niacin), css, bg: '#fff' },
  { id: '059', slug: 'pdp-why-for-you', title: 'Product — why it suits you', html: pdpScrolled(), css, bg: '#fff' },
  { id: '060', slug: 'pdp-ingredients-sheet', title: 'Product — full ingredients sheet', html: ingredientsSheet(), css, bg: '#fff' },
  { id: '061', slug: 'pdp-reviews', title: 'Product — ratings & reviews', html: reviews(), css, bg: '#F5F7FB' },
  { id: '062', slug: 'pdp-shade-selector', title: 'Product — lipstick shade selector', html: shadeSheet(), css, bg: '#fff' },
  { id: '063', slug: 'pdp-out-of-stock', title: 'Product — out of stock nearby', html: outOfStock(), css, bg: '#fff' },
  { id: '064', slug: 'pdp-gallery-zoom', title: 'Product — full-screen gallery', html: gallery(), css, bg: '#0A0F1C' },
  { id: '065', slug: 'pdp-write-review', title: 'Product — write a review', html: writeReview(), css, bg: '#F5F7FB' },
  { id: '066', slug: 'pdp-added-frequently-bought', title: 'Product — added + frequently bought together', html: addedFbt(), css, bg: '#fff' },
  { id: '067', slug: 'pdp-men-trimmer', title: 'Product — men (trimmer)', html: menPdp(), css, bg: '#0E1A38' },
  { id: '068', slug: 'pdp-share-sheet', title: 'Product — share with friend', html: shareSheet(), css, bg: '#fff' },
  { id: '069', slug: 'pdp-not-ideal-for-you', title: 'Product — honest not-a-match warning', html: notIdeal(), css, bg: '#fff' },
];
