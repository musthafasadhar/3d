// Cart, checkout & payment flow (090–104)
const L = require('../lib');
const { icon, statusBar, homeInd, productCard, packshot, P, photo, char, blob, topBar, rupee, sheet, avatar, glowBg } = L;

/* ------------------------------------------------------------ cart model */
// 2 items — matches the home "View cart" pill (2 items · ₹1,148)
const ITEMS = [{ p: P.niacin, q: 1 }, { p: P.spf, q: 1 }];
const MRP = ITEMS.reduce((s, i) => s + i.p.mrp * i.q, 0); // 1448
const ITEM_TOTAL = ITEMS.reduce((s, i) => s + i.p.price * i.q, 0); // 1148
const PACK = 10, DELIVERY_FEE = 30, GLOW = 50, COUPON = 100;
const pay = (o = {}) => ITEM_TOTAL + PACK - (o.glow === false ? 0 : GLOW) - (o.coupon ? COUPON : 0);
const saved = (o = {}) => (MRP - ITEM_TOTAL) + DELIVERY_FEE + (o.glow === false ? 0 : GLOW) + (o.coupon ? COUPON : 0);
// 090: pay 1108 / saved 380 · after GLOW100: pay 1008 / saved 480

/* --------------------------------------------------------------- helpers */
const css = `
.ckcard{background:#fff;border-radius:20px;margin:12px 16px 0;border:1px solid #EBEEF4}
.ckrow{display:flex;align-items:center;gap:12px;padding:13px 14px}
.ckrow+.ckrow{border-top:1px solid #F0F2F7}
.ic-sq{width:38px;height:38px;border-radius:12px;display:flex;align-items:center;justify-content:center;flex:none}
.thumb{border-radius:14px;display:flex;align-items:flex-end;justify-content:center;overflow:hidden;flex:none;border:1px solid rgba(0,0,0,.03)}
.step{height:32px;border-radius:10px;background:#0050FF;color:#fff;display:flex;align-items:center;justify-content:space-between;padding:0 7px;width:80px;font-weight:800;font-size:14px;box-shadow:0 6px 14px -6px rgba(0,80,255,.6)}
.bill .r{display:flex;justify-content:space-between;align-items:center;font-size:13px;font-weight:500;color:#3A4152;padding:5px 0}
.bill .r b{font-weight:700;color:#151A25}
.sticky{position:absolute;left:0;right:0;bottom:0;background:#fff;border-radius:24px 24px 0 0;box-shadow:0 -10px 30px -12px rgba(16,36,94,.22);padding:12px 16px 34px;z-index:40}
.paybar{height:58px;border-radius:16px;display:flex;align-items:center;overflow:hidden;background:linear-gradient(180deg,#1A63FF 0%,#0050FF 55%,#0046E6 100%);color:#fff;box-shadow:0 12px 28px -8px rgba(0,80,255,.45),inset 0 1px 0 rgba(255,255,255,.25)}
.upi{width:36px;height:36px;border-radius:11px;display:flex;align-items:center;justify-content:center;color:#fff;font-weight:800;font-size:12.5px;flex:none;letter-spacing:-.02em}
.coupon{display:flex;background:#fff;border-radius:18px;border:1px solid #E6E9F0;overflow:hidden;position:relative}
.coupon .l{width:56px;display:flex;align-items:center;justify-content:center;flex:none;position:relative}
.coupon .l span{transform:rotate(-90deg);white-space:nowrap;font-weight:800;font-size:12.5px;letter-spacing:.06em;color:#fff}
.coupon .notch{position:absolute;left:49px;width:14px;height:14px;border-radius:50%;background:#F5F7FB;border:1px solid #E6E9F0}
.sec-h{font-size:12px;font-weight:800;color:#6B7385;letter-spacing:.07em;margin:22px 16px 0}
.slot{height:38px;padding:0 12px;border-radius:12px;border:1.5px solid #E6E9F0;display:inline-flex;align-items:center;justify-content:center;font-size:12.5px;font-weight:700;color:#3A4152;background:#fff;white-space:nowrap}
.slot.on{border-color:#0050FF;background:#F1F5FF;color:#0050FF}
.slot.off{background:#F3F5F9;color:#AEB4C2;border-color:#F3F5F9;text-decoration:line-through}
`;

const thumb = (p, s = 64) => `<div class="thumb" style="width:${s}px;height:${s}px;background:${p.tint}">${packshot(p, s * 0.9)}</div>`;
const stepper = (n) => `<div class="step">${icon('minus', 15, '#fff', 3)}<span class="tnum">${n}</span>${icon('plus', 15, '#fff', 3)}</div>`;
const upiBadge = (k, s = 36) => {
  const m = { gpay: ['G', 'conic-gradient(from 200deg,#4285F4 0 25%,#34A853 0 50%,#FBBC05 0 75%,#EA4335 0)'], phonepe: ['Pe', '#5F259F'], paytm: ['Pt', '#0B2D6B'], bhim: ['B', 'linear-gradient(135deg,#F57F17,#1B5E20)'], upi: ['UPI', '#151A25'] }[k];
  return `<span class="upi" style="width:${s}px;height:${s}px;background:${m[1]};font-size:${k === 'upi' ? 9.5 : 12.5}px">${k === 'gpay' ? `<span style="width:${s - 10}px;height:${s - 10}px;border-radius:8px;background:#fff;color:#4285F4;display:flex;align-items:center;justify-content:center;font-size:14px">G</span>` : m[0]}</span>`;
};

function itemRow(it, o = {}) {
  const { p, q } = it;
  return `<div class="row gap12" style="padding:12px 14px;${o.border ? 'border-top:1px solid #F0F2F7' : ''}">
    ${thumb(p, 64)}
    <div style="flex:1;min-width:0">
      <div class="f13 w7" style="line-height:1.3;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden">${p.name}</div>
      <div class="f11 muted w6 mt4">${p.size}${o.match ? ` · <span style="color:#0050FF;font-weight:800">${o.match}% match</span>` : ''}</div>
      <div class="row gap6" style="margin-top:4px">${icon('rotate-ccw', 11, '#0E9F6E', 2.6)}<span style="font-size:10.5px;font-weight:700;color:#0E9F6E">Beauty Protect · 14 days</span></div>
    </div>
    <div class="col" style="align-items:flex-end;gap:8px">${stepper(q)}<div class="row gap4" style="align-items:baseline"><span class="f11 strike">${rupee(p.mrp * q)}</span><span class="w8 f14">${rupee(p.price * q)}</span></div></div>
  </div>`;
}

function billCard(o = {}) {
  const c = !!o.coupon, g = o.glow !== false;
  const r = (l, v, extra = '') => `<div class="r"><span class="row gap4">${l}</span><span class="row gap6">${extra}${v}</span></div>`;
  return `<div class="ckcard bill" style="padding:14px 16px 12px;${o.style || ''}">
    <div class="w8 f15" style="margin-bottom:6px">Bill details</div>
    ${r(`${icon('receipt-text', 14, '#6B7385', 2.2)}MRP total`, `<b>${rupee(MRP)}</b>`)}
    ${r(`${icon('badge-percent', 14, '#6B7385', 2.2)}Product discount`, `<b style="color:#0E9F6E">−${rupee(MRP - ITEM_TOTAL)}</b>`)}
    ${r(`${icon('package', 14, '#6B7385', 2.2)}Packaging charge ${icon('info', 12, '#9AA1B2', 2.2)}`, `<b>${rupee(PACK)}</b>`)}
    ${r(`${icon('bike', 14, '#6B7385', 2.2)}Delivery fee`, `<b style="color:#0050FF">FREE</b>`, `<span class="strike f12">${rupee(DELIVERY_FEE)}</span>`)}
    ${r(`${icon('shield-check', 14, '#6B7385', 2.2)}Beauty Protect`, `<b style="color:#0050FF">FREE</b>`)}
    ${c ? r(`${icon('ticket-percent', 14, '#6B7385', 2.2)}Coupon <span class="pill" style="background:#E7F8F0;color:#0E9F6E;height:18px">GLOW100</span>`, `<b style="color:#0E9F6E">−${rupee(COUPON)}</b>`) : ''}
    ${g ? r(`${icon('wallet', 14, '#6B7385', 2.2)}Glow Cash`, `<b style="color:#0E9F6E">−${rupee(GLOW)}</b>`) : ''}
    <div style="border-top:1.5px dashed #E1E5EE;margin:8px 0 6px"></div>
    <div class="r" style="font-size:15px"><span class="w8" style="color:#151A25">To pay</span><span class="w8 f16 tnum" style="color:#151A25">${rupee(pay({ coupon: c, glow: g }))}</span></div>
    <div class="row gap6" style="margin-top:8px;padding:9px 12px;border-radius:12px;background:#E7F8F0;color:#0B7A55;font-size:12px;font-weight:700">${icon('party-popper', 15, '#0B7A55', 2.2)}You're saving ${rupee(saved({ coupon: c, glow: g }))} on this order</div>
  </div>`;
}

function stickyPay(o = {}) {
  const amt = rupee(o.amount ?? pay());
  return `<div class="sticky">
    <div class="row gap10" style="padding:2px 2px 12px">
      <span class="ic-sq" style="width:34px;height:34px;border-radius:11px;background:#F1F5FF">${icon('house', 17, '#0050FF', 2.3)}</span>
      <div style="flex:1;min-width:0"><div class="f13 w8">Delivering to Home</div><div class="f12 muted w5 ellipsis">A8 FF6, Vambay Colony A Block, Vijayawada</div></div>
      <span class="f13 w8 blue">Change</span>
    </div>
    <div class="row gap10">
      <div class="col" style="flex:none;width:96px">
        <span class="row gap4 f10 w8 muted" style="letter-spacing:.06em">PAY USING ${icon('chevron-up', 12, '#6B7385', 2.6)}</span>
        <span class="row gap6" style="margin-top:4px">${upiBadge('gpay', 24)}<span class="f13 w8">GPay UPI</span></span>
      </div>
      <div class="paybar" style="flex:1">
        <div class="col" style="padding:0 14px;flex:1"><span class="w8 f16 tnum">${amt}</span><span class="f10 w7" style="opacity:.8;letter-spacing:.06em">TOTAL</span></div>
        <div class="row gap4" style="padding:0 16px;height:100%;border-left:1px solid rgba(255,255,255,.22);font-weight:800;font-size:15px">${o.label || 'Pay'} ${icon('chevron-right', 18, '#fff', 2.8)}</div>
      </div>
    </div>
  </div>${homeInd()}`;
}

function cartTop(sub = 'Home · A8 FF6, Vambay Colony') {
  return `${statusBar()}${topBar('Your cart', { sub, right: `<span class="row gap4 f13 w8 blue" style="padding-right:6px">${icon('share-2', 17, '#0050FF', 2.3)}Share</span>` })}`;
}

/* ------------------------------------------------------------- 090 cart */
function cart() {
  return `${cartTop()}
  <div style="margin:2px 16px 0;padding:10px 14px;border-radius:14px;background:linear-gradient(90deg,#E7F8F0,#F1FBF6);display:flex;align-items:center;gap:10px">
    <span class="ic-sq" style="width:30px;height:30px;border-radius:10px;background:#0E9F6E">${icon('badge-percent', 16, '#fff', 2.4)}</span>
    <div style="flex:1"><div class="f13 w8" style="color:#0B7A55">You saved ${rupee(saved())} on this order</div><div class="f11 w6" style="color:#3E8E6E">Including ₹30 free delivery & ₹50 Glow Cash</div></div>
  </div>
  <div class="ckcard" style="margin-top:12px">
    <div class="row gap10" style="padding:14px 14px 4px">
      <span class="ic-sq" style="background:linear-gradient(135deg,#0050FF,#4D8DFF);box-shadow:0 6px 14px -6px rgba(0,80,255,.6)">${icon('bike', 19, '#fff', 2.2)}</span>
      <div style="flex:1"><div class="w8 f16" style="letter-spacing:-.02em">Delivery in 14 mins</div><div class="f12 muted w6">Shipment of 2 items · Glowvai Store, Benz Circle</div></div>
    </div>
    ${itemRow(ITEMS[0], { match: 96 })}${itemRow(ITEMS[1], { match: 90, border: true })}
    <div class="row between" style="padding:12px 14px;border-top:1px solid #F0F2F7"><span class="row gap6 f13 w7">${icon('circle-plus', 17, '#0050FF', 2.2)}Missed something?</span><span class="f13 w8 blue">+ Add more items</span></div>
  </div>
  <div class="ckcard">
    <div class="ckrow"><span class="ic-sq" style="background:#EAF0FF">${icon('shield-check', 19, '#0050FF', 2.2)}</span><div style="flex:1"><div class="row gap6"><span class="f14 w8">Beauty Protect included</span><span class="pill" style="background:#E3ECFF;color:#0050FF">FREE</span></div><div class="f11 muted w6 mt4">14-day Skin Satisfaction Guarantee · T&C</div></div>${icon('chevron-right', 18, '#9AA1B2', 2.4)}</div>
    <div class="ckrow"><span class="ic-sq" style="background:#FFF6E5">${icon('ticket-percent', 19, '#D97706', 2.2)}</span><div style="flex:1"><div class="f14 w8">Apply coupon</div><div class="f11 w7 mt4" style="color:#0E9F6E">GLOW100 can save you ₹100 more</div></div><span class="f13 w8 blue row gap4">View all${icon('chevron-right', 16, '#0050FF', 2.6)}</span></div>
    <div class="ckrow"><span class="ic-sq" style="background:#EAF0FF">${icon('wallet', 19, '#0050FF', 2.2)}</span><div style="flex:1"><div class="f14 w8">Use Glow Cash</div><div class="f11 muted w6 mt4">₹50 of ₹120 applied · max ₹50/order</div></div><span class="toggle on"></span></div>
  </div>
  ${billCard({ style: 'margin-bottom:200px' })}
  ${stickyPay()}`;
}

/* -------------------------------------------------- 091 cart scrolled */
function cartScrolled() {
  const gap = 1299 - ITEM_TOTAL; // ₹151
  return `${cartTop()}
  <div class="ckcard" style="margin-top:2px;padding:14px;background:linear-gradient(135deg,#FFF7D6,#FFF0DE);border-color:#FBE7B8;position:relative;overflow:hidden">
    <div style="position:absolute;right:-6px;bottom:-12px">${packshot(P.sheetmask, 96)}</div>
    <div style="width:240px"><span class="pill" style="background:#151A25;color:#FFE15A;height:22px">${icon('gift', 11, '#FFE15A', 2.6)} FREE GIFT</span>
    <div class="w8 f16" style="margin-top:8px;letter-spacing:-.02em;line-height:1.25">Add ₹${gap} more for a free Hyaluronic sheet mask</div>
    <div class="claimed" style="height:8px;margin-top:12px;background:#FFE1B8;border-radius:4px;overflow:hidden"><i style="display:block;height:100%;width:${Math.round(ITEM_TOTAL / 1299 * 100)}%;background:linear-gradient(90deg,#FFB020,#FF7A45);border-radius:4px"></i></div>
    <div class="row between f11 w7" style="margin-top:6px;color:#8A5A00"><span>${rupee(ITEM_TOTAL)}</span><span>₹1,299</span></div></div>
  </div>
  <div style="margin-top:20px" class="px16 row between"><div><div class="sec-title">Complete your routine</div><div class="sec-sub row gap4">${icon('scan-face', 13, '#0050FF', 2.2)}Matched to your last scan · combination skin</div></div></div>
  <div class="hscroll" style="margin-top:12px">${[[P.cleanser, 94], [P.hydrator, 91], [P.sheetmask, 0], [P.toner, 88]].map(([p, m]) => productCard(p, { match: m, w: 124, h: 104 })).join('')}</div>
  ${billCard({ style: 'margin-top:20px' })}
  <div class="ckcard" style="padding:14px 16px">
    <div class="w8 f14">Cancellation policy</div>
    <div class="f12 muted w5" style="line-height:1.5;margin-top:4px">Orders can be cancelled free until the store starts packing (usually within 2 mins). After that, Beauty Protect covers you if a product doesn't suit your skin.</div>
  </div>
  <div class="px16 row gap8" style="margin-top:12px;margin-bottom:200px">
    ${[['badge-check', '100% genuine', 'Brand-sourced'], ['lock', 'Secure payments', 'UPI · cards · COD'], ['rotate-ccw', 'Easy returns', 'Within 14 days']].map(([i, a, b]) => `<div style="flex:1;padding:10px;border-radius:14px;background:#fff;border:1px solid #EBEEF4" class="col"><span>${icon(i, 17, '#0050FF', 2.2)}</span><span class="f12 w8 mt8">${a}</span><span class="f10 muted w6">${b}</span></div>`).join('')}
  </div>
  ${stickyPay()}`;
}

/* ------------------------------------------------------- 092 empty cart */
function emptyCart() {
  return `${statusBar()}${topBar('Your cart', { sub: 'Home · A8 FF6, Vambay Colony' })}
  <div style="position:relative;height:330px;margin-top:4px">
    <div style="position:absolute;left:50%;top:18px;transform:translateX(-50%);width:270px;height:270px;border-radius:50%;background:radial-gradient(circle at 50% 40%,#E3ECFF,#EEF3FF 60%,#F5F7FB 72%)"></div>
    <div style="position:absolute;left:58px;top:52px;width:46px;height:46px;border-radius:15px;transform:rotate(-12deg)" class="glass-light row center">${icon('shopping-bag', 22, '#0050FF', 2.2)}</div>
    <div style="position:absolute;right:56px;top:96px;width:40px;height:40px;border-radius:14px;transform:rotate(10deg)" class="glass-light row center">${icon('sparkles', 19, '#7A5CFF', 2.2)}</div>
    <img src="${char('hoodie-boy.png')}" style="position:absolute;left:50%;bottom:0;transform:translateX(-50%);height:312px;-webkit-mask-image:linear-gradient(180deg,#000 82%,transparent 100%)">
  </div>
  <div class="px16" style="text-align:center;margin-top:6px">
    <div class="w8" style="font-size:24px;letter-spacing:-.04em">Your cart is feeling <span class="serif" style="font-size:29px">light</span></div>
    <div class="f13 muted w5" style="margin-top:6px;line-height:1.5">Not sure what to buy? A 30-second scan tells us<br>what your skin actually needs.</div>
  </div>
  <div class="px16 col gap10" style="margin-top:18px">
    <div class="btn btn-primary">${icon('scan-face', 20, '#fff', 2.2)}Start a free skin scan</div>
    <div class="btn btn-ghost">Browse bestsellers</div>
  </div>
  <div class="px16 row between" style="margin-top:22px"><span class="sec-title" style="font-size:16px">Recently viewed</span><span class="f13 w8 blue">See all</span></div>
  <div class="hscroll" style="margin-top:10px">${[P.niacin, P.lipbalm, P.spf, P.kajal].map((p) => productCard(p, { w: 124, h: 104 })).join('')}</div>
  ${homeInd()}`;
}

/* ------------------------------------------------------------ 093 coupons */
function couponCard(o) {
  return `<div class="coupon" style="margin:10px 16px 0;${o.off ? 'opacity:.62' : ''}">
    <div class="l" style="background:${o.c}"><span>${o.tag}</span></div>
    <span class="notch" style="top:-8px"></span><span class="notch" style="bottom:-8px"></span>
    <div style="flex:1;padding:13px 14px 12px 16px;border-left:1.5px dashed #E1E5EE">
      <div class="row between"><span class="w8 f15" style="letter-spacing:.02em">${o.code}</span>${o.off ? `<span class="f12 w8 muted">LOCKED</span>` : `<span class="f13 w8 blue">APPLY</span>`}</div>
      <div class="f13 w7" style="margin-top:3px;color:${o.off ? '#6B7385' : '#0E9F6E'}">${o.save}</div>
      <div class="f12 muted w5" style="margin-top:4px;line-height:1.45">${o.desc}</div>
      ${o.progress ? `<div class="progress" style="margin-top:8px"><i style="width:${o.progress}%"></i></div>` : ''}
      <div style="border-top:1px dashed #E6E9F0;margin-top:9px;padding-top:7px" class="f11 w7 muted row gap4">${icon('plus', 12, '#6B7385', 2.6)}More details</div>
    </div>
  </div>`;
}
function coupons() {
  return `${statusBar()}${topBar('Coupons & offers', { sub: `Cart value ${rupee(ITEM_TOTAL)} · 2 items` })}
  <div class="px16 row gap8" style="margin-top:4px">
    <div class="input" style="flex:1;height:50px">${icon('ticket-percent', 19, '#6B7385', 2.2)}<span class="ph f14">Enter coupon code</span></div>
    <div class="btn btn-soft btn-md" style="width:auto;height:50px">Apply</div>
  </div>
  <div class="sec-h">BEST FOR THIS CART</div>
  ${couponCard({ c: 'linear-gradient(180deg,#0050FF,#3D7BFF)', tag: 'FLAT ₹100', code: 'GLOW100', save: 'Save ₹100 on this order', desc: 'Flat ₹100 off on orders above ₹999. Once per user per month.' })}
  ${couponCard({ c: 'linear-gradient(180deg,#7A5CFF,#A08CFF)', tag: '15% OFF', code: 'SCANMATCH', save: 'Save ₹82 on Clarity Pop serum', desc: '15% off up to ₹150 on products with 90%+ scan match. Valid 7 days after a scan.' })}
  <div class="sec-h">BANK & UPI OFFERS</div>
  <div class="ckcard" style="margin-top:10px">
    <div class="ckrow">${upiBadge('phonepe')}<div style="flex:1"><div class="f13 w8">Flat ₹40 cashback with PhonePe UPI</div><div class="f11 muted w6 mt4">On orders above ₹799 · applied at payment</div></div></div>
    <div class="ckrow"><span class="upi" style="background:#97144D">AX</span><div style="flex:1"><div class="f13 w8">10% off up to ₹150 on Axis Bank cards</div><div class="f11 muted w6 mt4">Credit & debit cards · min order ₹999</div></div></div>
  </div>
  <div class="sec-h">UNLOCK WITH A FEW MORE ITEMS</div>
  ${couponCard({ off: true, c: '#AEB4C2', tag: '20% OFF', code: 'SERUM2', save: 'Add 1 more serum to unlock', desc: '20% off when you buy any 2 serums. Max discount ₹200.', progress: 50 })}
  ${homeInd()}`;
}

/* ---------------------------------------------------- 094 coupon applied */
function couponApplied() {
  const conf = Array.from({ length: 34 }, (_, i) => {
    const cols = ['#0050FF', '#FFE15A', '#FF6B9A', '#3DDC97', '#7A5CFF', '#FF9A2A'];
    const x = 12 + ((i * 71) % 366), y = 20 + ((i * 47) % 520), r = (i * 37) % 180;
    return `<i style="position:absolute;left:${x}px;top:${y}px;width:${i % 3 ? 7 : 5}px;height:${i % 3 ? 12 : 5}px;border-radius:${i % 3 ? 2 : 50}px;background:${cols[i % 6]};transform:rotate(${r}deg);opacity:.95"></i>`;
  }).join('');
  return `${coupons()}<div class="scrim"></div>
  <div style="position:absolute;left:0;right:0;top:40px;height:560px;z-index:84">${conf}</div>
  <div style="position:absolute;left:28px;right:28px;top:190px;z-index:85;background:#fff;border-radius:28px;padding:0 22px 22px;text-align:center;box-shadow:0 30px 60px -20px rgba(0,0,0,.4);overflow:visible">
    <div style="width:92px;height:92px;border-radius:30px;margin:-46px auto 0;background:linear-gradient(140deg,#0A2B9C,#0050FF 60%,#3A86FF);display:flex;align-items:center;justify-content:center;box-shadow:0 18px 30px -10px rgba(0,80,255,.6),inset 0 1px 0 rgba(255,255,255,.35);position:relative">${icon('ticket-percent', 42, '#fff', 2)}
      <span style="position:absolute;right:-8px;top:-8px;width:30px;height:30px;border-radius:50%;background:#0E9F6E;border:3px solid #fff;display:flex;align-items:center;justify-content:center">${icon('check', 16, '#fff', 3.4)}</span></div>
    <div class="f13 w8" style="margin-top:16px;color:#0050FF;letter-spacing:.08em">GLOW100 APPLIED</div>
    <div class="w8 tnum" style="font-size:40px;letter-spacing:-.05em;margin-top:2px">You saved ₹100</div>
    <div class="f13 muted w5" style="line-height:1.5;margin-top:4px">Your new total is <b style="color:#151A25">${rupee(pay({ coupon: true }))}</b>.<br>That's ${rupee(saved({ coupon: true }))} saved on this order in all.</div>
    <div class="btn btn-primary" style="margin-top:18px">Woohoo! Thanks</div>
  </div>`;
}

/* --------------------------------------------------- 095 delivery options */
function deliveryOptions() {
  const opt = (on, ic, t, s, right, body = '', dis) => `<div class="ckcard" style="padding:14px;${on ? 'border:1.5px solid #0050FF;background:#FBFCFF;box-shadow:0 0 0 4px rgba(0,80,255,.07)' : ''}${dis ? ';opacity:.98' : ''}">
    <div class="row gap12" style="align-items:flex-start"><span class="radio ${on ? 'on' : ''}" style="margin-top:9px"></span>
      <span class="ic-sq" style="background:${on ? 'linear-gradient(135deg,#0050FF,#4D8DFF)' : '#F1F3F8'}">${icon(ic, 19, on ? '#fff' : '#3A4152', 2.2)}</span>
      <div style="flex:1;min-width:0"><div class="row between"><span class="w8 f15">${t}</span>${right}</div><div class="f12 muted w5" style="margin-top:3px;line-height:1.45">${s}</div></div></div>
    ${body}</div>`;
  return `${statusBar()}${topBar('Delivery options', { sub: 'Home · A8 FF6, Vambay Colony' })}
  <div class="px16" style="margin-top:2px">
    <div class="row gap10" style="padding:11px 14px;border-radius:14px;background:#E7F8F0;color:#0B7A55">${icon('package-check', 18, '#0B7A55', 2.2)}<span class="f12 w7">All 2 items are in stock at a store 2.1 km away</span></div>
  </div>
  ${opt(true, 'zap', 'Express', 'Packed by Glowvai Store, Benz Circle · rider assigned on payment', `<span class="row gap4"><span class="w8 f15">14 mins</span></span>`,
    `<div class="row gap10" style="margin:12px 0 0 34px;padding:10px 12px;border-radius:14px;background:#F1F5FF"><span class="row" style="flex:none">${avatar(photo('m-smile'), 28)}</span><div style="flex:1" class="f12 w6"><b class="w8">Ravi</b> and 3 other riders are nearby</div><span class="pill" style="background:#0050FF;color:#fff;height:22px">FREE</span></div>`)}
  ${opt(false, 'calendar-clock', 'Schedule a slot', 'Pick a time that suits you · same store, same price', '<span class="pill" style="background:#E7F8F0;color:#0E9F6E;height:22px">FREE</span>',
    `<div style="margin:12px 0 0 34px"><div class="f11 w8 muted" style="letter-spacing:.06em">TODAY</div><div class="row gap6" style="margin-top:6px;flex-wrap:wrap">${['6–7 PM', '7–8 PM'].map((t) => `<span class="slot">${t}</span>`).join('')}<span class="slot off">8–9 PM</span></div>
    <div class="f11 w8 muted" style="letter-spacing:.06em;margin-top:10px">TOMORROW</div><div class="row gap6" style="margin-top:6px">${['9–10 AM', '10–11 AM', '12–1 PM'].map((t) => `<span class="slot">${t}</span>`).join('')}</div></div>`)}
  ${opt(false, 'truck', 'Standard delivery', 'By tomorrow, 7 PM · from our Vijayawada warehouse', '<span class="w8 f13 muted">Tomorrow</span>')}
  <div class="sec-h" style="margin-top:18px">DELIVERY INSTRUCTIONS</div>
  <div class="hscroll" style="margin-top:10px;gap:8px">${[['bell-off', 'Don\'t ring bell', true], ['door-open', 'Leave at door', false], ['phone', 'Call on arrival', false], ['dog', 'Pet at home', false]].map(([i, t, on]) => `<span class="chip ${on ? 'on-blue' : ''}" style="height:38px;flex:none">${icon(i, 16, on ? '#0050FF' : '#3A4152', 2.2)}${t}</span>`).join('')}</div>
  <div class="sticky" style="padding-top:14px"><div class="btn btn-primary">Continue to payment ${icon('arrow-right', 19, '#fff', 2.4)}</div></div>${homeInd()}`;
}

/* ---------------------------------------------- 096 checkout address sheet */
function addressSheet() {
  const a = (ic, t, ad, on, eta, ok = true) => `<div class="row gap12" style="padding:13px 14px;border-radius:18px;border:1.5px solid ${on ? '#0050FF' : '#E6E9F0'};background:${on ? '#F1F5FF' : '#fff'};margin-top:10px;align-items:flex-start">
    <span class="radio ${on ? 'on' : ''}" style="margin-top:2px"></span>
    <div style="flex:1;min-width:0"><div class="row gap6"><span class="w8 f15">${t}</span>${icon(ic, 15, '#6B7385', 2.2)}</div>
      <div class="f12 muted w5" style="margin-top:3px;line-height:1.45">${ad}</div>
      <div class="row gap6" style="margin-top:7px">${ok ? `<span class="pill" style="background:#E7F8F0;color:#0E9F6E;height:22px">${icon('zap', 11, '#0E9F6E', 2.6)}EXPRESS · ${eta}</span>` : `<span class="pill" style="background:#FFF6E5;color:#B7791F;height:22px">${icon('truck', 11, '#B7791F', 2.6)}STANDARD ONLY · TOMORROW</span>`}</div>
      ${ok ? '' : `<div class="f11 w6" style="margin-top:6px;color:#B7791F">Express doesn't reach Vaddeswaram yet</div>`}
    </div>${icon('pencil', 16, '#9AA1B2', 2.2)}</div>`;
  return sheet(cart(), `
    <div class="row between"><div class="w8 f20" style="letter-spacing:-.02em">Deliver this order to</div></div>
    <div class="f12 muted w5 mt4">Delivery time & charges update with the address</div>
    ${a('house', 'Home', 'A8 FF6, Vambay Colony A Block, near Ramalayam, Vijayawada 520012 · 98480 •••21', true, '14 MINS')}
    ${a('building-2', 'Office', '3rd floor, Sri Sai Towers, MG Road, Labbipet, Vijayawada 520010', false, '18 MINS')}
    ${a('graduation-cap', 'Hostel', 'Girls hostel B, KL University, Green Fields, Vaddeswaram 522302', false, '', false)}
    <div class="row gap10" style="margin-top:12px;padding:13px 14px;border-radius:16px;border:1.5px dashed #B9CFFF;color:#0050FF">${icon('plus', 18, '#0050FF', 2.6)}<span class="w8 f14" style="flex:1">Add a new address</span>${icon('chevron-right', 18, '#0050FF', 2.4)}</div>
    <div class="btn btn-primary" style="margin-top:16px">Deliver here</div>
  `, { h: 640 });
}

/* --------------------------------------------- 097 Beauty Protect sheet */
function protectSheet() {
  const cov = (i, t, s) => `<div class="row gap12" style="align-items:flex-start;margin-top:12px"><span class="ic-sq" style="width:34px;height:34px;border-radius:11px;background:#E7F8F0">${icon(i, 17, '#0E9F6E', 2.3)}</span><div style="flex:1"><div class="f13 w8">${t}</div><div class="f12 muted w5" style="margin-top:2px;line-height:1.4">${s}</div></div></div>`;
  return sheet(cart(), `
    <div style="margin:-10px -16px 0;padding:22px 18px 18px;border-radius:28px 28px 0 0;background:linear-gradient(140deg,#0A2B9C 0%,#0050FF 60%,#3A86FF 100%);color:#fff;position:relative;overflow:hidden">
      <div style="position:absolute;right:-40px;top:-60px;width:200px;height:200px;border-radius:50%;background:#7FD4FF;filter:blur(60px);opacity:.5"></div>
      <div style="position:absolute;right:20px;top:20px">${blob(78, 'happy')}</div>
      <span class="glass row gap4" style="height:24px;padding:0 10px;border-radius:999px;font-size:10.5px;font-weight:800;letter-spacing:.06em;width:max-content;position:relative">${icon('shield-check', 12, '#fff', 2.4)}INCLUDED FREE</span>
      <div style="font-family:var(--f-display);font-weight:700;font-size:26px;letter-spacing:-.035em;margin-top:10px;position:relative">Beauty Protect</div>
      <div class="f13 w5" style="opacity:.88;margin-top:2px;position:relative;width:250px;line-height:1.4">Our 14-day Skin Satisfaction Guarantee on products we recommend for you.</div>
    </div>
    <div class="f12 w8 muted" style="letter-spacing:.07em;margin-top:16px">WHAT'S COVERED</div>
    ${cov('smile', 'Doesn\'t suit your skin', 'Breakouts, redness or dryness within 14 days of delivery from a scan-matched product.')}
    ${cov('package-x', 'Damaged, leaking or expired', 'Report within 48 hours with a photo of the pack.')}
    <div class="f12 w8 muted" style="letter-spacing:.07em;margin-top:18px">HOW A CLAIM WORKS</div>
    <div class="row" style="margin-top:12px;gap:6px">${[['1', 'Raise it from Orders'], ['2', 'Share a photo of skin & pack'], ['3', 'Refund in 48 hrs to Glow Cash or source']].map(([n, t], i) => `<div style="flex:1;padding:10px;border-radius:14px;background:#F5F7FB"><span style="width:22px;height:22px;border-radius:50%;background:#0050FF;color:#fff;font-size:11px;font-weight:800;display:inline-flex;align-items:center;justify-content:center">${n}</span><div class="f11 w7" style="margin-top:6px;line-height:1.3">${t}</div></div>`).join('')}</div>
    <div style="margin-top:14px;padding:12px 14px;border-radius:14px;background:#FFF6E5" class="f11 w6"><div class="row gap6 w8 f12" style="color:#92590B">${icon('info', 14, '#B7791F', 2.4)}Not covered</div><div style="color:#7A5A20;line-height:1.5;margin-top:4px">Makeup shade preference · products more than 30% used · claims after 14 days · items not matched by a scan. 1 claim per product, up to ₹1,500 a month.</div></div>
    <div class="row gap10" style="margin-top:14px"><div class="btn btn-ghost btn-md" style="flex:1">Full T&C</div><div class="btn btn-primary btn-md" style="flex:1.4">Got it</div></div>
  `, { h: 652, x: false, style: 'padding-top:10px' });
}

/* ------------------------------------------------- 098 payment methods */
function payRow(badge, t, s, on, o = {}) {
  return `<div class="ckrow" style="${on ? 'background:#F7F9FF' : ''};flex-wrap:wrap">
    ${badge}<div style="flex:1;min-width:0"><div class="row gap6"><span class="f14 w8">${t}</span>${o.tag || ''}</div>${s ? `<div class="f11 muted w6 mt4">${s}</div>` : ''}</div>${o.right || `<span class="radio ${on ? 'on' : ''}"></span>`}
    ${o.body || ''}</div>`;
}
function payment() {
  const amt = rupee(pay({ coupon: true }));
  return `${statusBar()}${topBar('Payment', { sub: `To pay ${amt} · 2 items · Express 14 mins` })}
  <div class="ckcard" style="margin-top:2px">
    ${payRow(`<span class="ic-sq" style="background:#EAF0FF">${icon('wallet', 19, '#0050FF', 2.2)}</span>`, 'Glow Cash', '₹50 applied · ₹70 left after this order', false, { right: '<span class="toggle on"></span>' })}
  </div>
  <div class="sec-h" style="margin-top:18px">RECOMMENDED</div>
  <div class="ckcard" style="margin-top:10px;border:1.5px solid #0050FF;box-shadow:0 0 0 4px rgba(0,80,255,.07)">
    ${payRow(upiBadge('gpay'), 'Google Pay UPI', 'sravani.reddy@okhdfc · used last time', true, { tag: '<span class="pill" style="background:#E3ECFF;color:#0050FF">FASTEST</span>' })}
  </div>
  <div class="sec-h" style="margin-top:18px">PAY BY ANY UPI APP</div>
  <div class="ckcard" style="margin-top:10px">
    ${payRow(upiBadge('phonepe'), 'PhonePe', '₹40 cashback above ₹799', false, { tag: '<span class="pill" style="background:#E7F8F0;color:#0E9F6E">OFFER</span>' })}
    ${payRow(upiBadge('paytm'), 'Paytm UPI', '', false)}
    ${payRow(upiBadge('bhim'), 'BHIM UPI', '', false)}
    ${payRow(upiBadge('upi'), 'Pay with UPI ID', 'yourname@bank', false, { right: icon('chevron-right', 18, '#9AA1B2', 2.4) })}
  </div>
  <div class="sec-h" style="margin-top:18px">CARDS & MORE</div>
  <div class="ckcard" style="margin-top:10px;margin-bottom:180px">
    ${payRow(`<span class="ic-sq" style="background:linear-gradient(135deg,#1B2236,#3A4466);color:#fff;font-size:10px;font-weight:800">VISA</span>`, 'Visa •••• 4821', 'Saved card · CVV needed', false)}
    ${payRow(`<span class="ic-sq" style="background:#F1F3F8">${icon('credit-card', 19, '#3A4152', 2.1)}</span>`, 'Add credit or debit card', 'Visa, Mastercard, RuPay', false, { right: icon('chevron-right', 18, '#9AA1B2', 2.4) })}
    ${payRow(`<span class="ic-sq" style="background:#F1F3F8">${icon('landmark', 19, '#3A4152', 2.1)}</span>`, 'Netbanking', 'All major Indian banks', false, { right: icon('chevron-right', 18, '#9AA1B2', 2.4) })}
    ${payRow(`<span class="ic-sq" style="background:#F1F3F8">${icon('banknote', 19, '#3A4152', 2.1)}</span>`, 'Cash on delivery', 'Cash or UPI to rider · orders up to ₹2,000', false)}
  </div>
  <div class="sticky" style="padding-top:12px">
    <div class="row between f12 w6" style="padding:0 2px 10px"><span class="muted row gap4">${icon('lock', 13, '#6B7385', 2.3)}100% secure · RBI-compliant gateway</span><span class="w8" style="color:#0E9F6E">Saving ${rupee(saved({ coupon: true }))}</span></div>
    <div class="btn btn-primary">Pay ${amt} with Google Pay</div>
  </div>${homeInd()}`;
}

/* ------------------------------------------------------- 099 UPI waiting */
function upiWaiting() {
  const amt = rupee(pay({ coupon: true }));
  const R = 78, C = 2 * Math.PI * R, frac = 272 / 300;
  return `${statusBar()}${topBar('Complete payment', { close: true, sub: 'Order #GV2903 · held for you' })}
  <div class="col" style="align-items:center;margin-top:10px">
    <div style="position:relative;width:190px;height:190px">
      <svg width="190" height="190" viewBox="0 0 190 190" style="position:absolute;inset:0"><circle cx="95" cy="95" r="${R}" stroke="#E6ECFA" stroke-width="10" fill="none"/><circle cx="95" cy="95" r="${R}" stroke="url(#gw)" stroke-width="10" fill="none" stroke-linecap="round" stroke-dasharray="${C * frac} ${C}" transform="rotate(-90 95 95)"/><defs><linearGradient id="gw" x1="0" x2="1"><stop offset="0" stop-color="#0050FF"/><stop offset="1" stop-color="#7FD4FF"/></linearGradient></defs></svg>
      <div style="position:absolute;inset:26px;border-radius:50%;background:#fff;box-shadow:0 14px 30px -14px rgba(0,60,200,.35);display:flex;flex-direction:column;align-items:center;justify-content:center">
        ${upiBadge('gpay', 34)}<span class="w8 tnum" style="font-size:30px;letter-spacing:-.04em;margin-top:6px">04:32</span><span class="f11 muted w7">time left</span>
      </div>
    </div>
    <div class="w8" style="font-size:22px;letter-spacing:-.03em;margin-top:18px">Approve ${amt} in Google Pay</div>
    <div class="f13 muted w5 mt4">We've sent a collect request to <b style="color:#151A25">sravani.reddy@okhdfc</b></div>
  </div>
  <div class="ckcard" style="margin-top:20px;padding:6px 16px">
    ${[['smartphone', 'Open Google Pay on this phone', 'Check notifications or the Requests tab'], ['circle-check', `Approve the request of ${amt}`, 'Payee: Glowvai Beauty Pvt Ltd · glowvai@axisbank'], ['corner-down-left', 'Come back here', 'We\'ll confirm automatically']].map(([i, t, s], k) => `<div class="row gap12" style="padding:12px 0;${k ? 'border-top:1px solid #F0F2F7' : ''}"><span class="ic-sq" style="width:34px;height:34px;border-radius:11px;background:${k === 0 ? '#0050FF' : '#F1F3F8'}">${icon(i, 17, k === 0 ? '#fff' : '#3A4152', 2.2)}</span><div style="flex:1"><div class="f13 w8">${t}</div><div class="f11 muted w6 mt4">${s}</div></div></div>`).join('')}
  </div>
  <div class="px16" style="margin-top:14px"><div class="row gap10" style="padding:11px 14px;border-radius:14px;background:#FFF6E5;color:#92590B">${icon('triangle-alert', 17, '#B7791F', 2.3)}<span class="f12 w7">Please don't press back or close Glowvai</span></div>
    <div class="row between" style="margin-top:14px;padding:0 4px"><span class="f13 w6 muted">Didn't get the request?</span><span class="row gap12 f13 w8 blue"><span>Resend</span><span style="width:1px;height:14px;background:#D9DEE8"></span><span>Switch UPI app</span></span></div></div>
  <div class="sticky" style="padding-top:14px;box-shadow:none;background:transparent">
    <div class="btn btn-primary">Open Google Pay ${icon('external-link', 18, '#fff', 2.4)}</div>
    <div class="f14 w8 muted" style="text-align:center;margin-top:14px">Cancel payment</div>
  </div>${homeInd()}`;
}

/* ------------------------------------------------------------ 100 add card */
function addCard() {
  const amt = rupee(pay({ coupon: true }));
  const field = (label, val, o = {}) => `<div style="flex:${o.flex || 1}"><div class="label">${label}</div><div class="input ${o.focus ? 'focus' : ''}" style="height:52px">${val}${o.right || ''}</div></div>`;
  return `${statusBar()}${topBar('Add a card', { sub: `To pay ${amt}` })}
  <div class="px16" style="margin-top:4px">
    <div style="height:200px;border-radius:24px;position:relative;overflow:hidden;color:#fff;padding:20px;background:linear-gradient(135deg,#061647 0%,#0034AA 45%,#0050FF 80%,#3D7BFF 100%);box-shadow:0 22px 40px -18px rgba(0,50,200,.7)">
      <div style="position:absolute;right:-60px;top:-70px;width:230px;height:230px;border-radius:50%;background:#7FD4FF;filter:blur(60px);opacity:.45"></div>
      <div style="position:absolute;left:-40px;bottom:-90px;width:220px;height:220px;border-radius:50%;border:1px solid rgba(255,255,255,.12)"></div>
      <div style="position:absolute;left:10px;bottom:-110px;width:260px;height:260px;border-radius:50%;border:1px solid rgba(255,255,255,.08)"></div>
      <div class="row between" style="position:relative">${L.wordmark(20, '#fff', '#7FD4FF')}<span style="font-style:italic;font-weight:800;font-size:20px;letter-spacing:-.02em">VISA</span></div>
      <div style="position:relative;margin-top:22px;width:42px;height:32px;border-radius:7px;background:linear-gradient(135deg,#F7E08A,#C9A23C);box-shadow:inset 0 0 0 1px rgba(0,0,0,.15)"></div>
      <div class="tnum w7" style="position:relative;font-size:21px;letter-spacing:.12em;margin-top:16px">4821  7300  1199  <span style="opacity:.5">••••</span></div>
      <div class="row between" style="position:relative;margin-top:12px;font-size:11px;font-weight:700;letter-spacing:.06em"><div><div style="opacity:.6;font-size:9px">CARD HOLDER</div><div>SRAVANI REDDY</div></div><div><div style="opacity:.6;font-size:9px">EXPIRES</div><div>MM / YY</div></div></div>
    </div>
  </div>
  <div class="px16 col gap16" style="margin-top:22px">
    ${field('Card number', `<span class="tnum" style="letter-spacing:.06em">4821 7300 1199 0</span><span style="width:2px;height:22px;background:#0050FF;margin-left:-8px"></span><span style="flex:1"></span>`, { focus: true, right: '<span class="pill" style="background:#EAF0FF;color:#0034AA;height:24px;font-style:italic;font-size:12px">VISA</span>' })}
    ${field('Name on card', 'Sravani Reddy')}
    <div class="row gap12">${field('Expiry', '<span class="ph">MM / YY</span>')}${field('CVV', '<span class="ph" style="flex:1">•••</span>', { right: icon('info', 18, '#9AA1B2', 2.2) })}</div>
  </div>
  <div class="px16" style="margin-top:18px"><div class="row gap12" style="padding:14px;border-radius:16px;background:#fff;border:1px solid #E6E9F0">
    <span class="check on">${icon('check', 14, '#fff', 3.4)}</span>
    <div style="flex:1"><div class="f13 w8">Save card securely for future</div><div class="f11 muted w5 mt4" style="line-height:1.45">Tokenised as per RBI guidelines. We never store your full card number or CVV.</div></div>
  </div></div>
  <div class="sticky" style="padding-top:12px">
    <div class="row center gap6 f11 w7 muted" style="padding-bottom:10px">${icon('lock', 12, '#6B7385', 2.4)}PCI-DSS secured · 3D Secure OTP from your bank</div>
    <div class="btn btn-disabled">Pay ${amt}</div>
  </div>${homeInd()}`;
}

/* ------------------------------------------------------- 101 processing */
function processing() {
  const amt = rupee(pay({ coupon: true }));
  const st = (state, t, s) => `<div class="row gap12" style="padding:12px 0">
    <span style="width:28px;height:28px;border-radius:50%;flex:none;display:flex;align-items:center;justify-content:center;${state === 'done' ? 'background:#3DDC97' : state === 'now' ? 'border:2.5px solid rgba(255,255,255,.25);border-top-color:#fff' : 'border:2px dashed rgba(255,255,255,.35)'}">${state === 'done' ? icon('check', 15, '#063B2A', 3.2) : ''}</span>
    <div style="flex:1"><div class="f14 w8" style="${state === 'next' ? 'opacity:.6' : ''}">${t}</div><div class="f11 w6" style="opacity:.65;margin-top:2px">${s}</div></div></div>`;
  return `${glowBg('#0034C8', '#2F72FF', '#8FDCFF')}<div style="position:relative;color:#fff;height:100%">
  ${statusBar(true)}
  <div class="col" style="align-items:center;margin-top:62px">
    <div style="position:relative;width:200px;height:200px;display:flex;align-items:center;justify-content:center">
      <div style="position:absolute;inset:0;border-radius:50%;border:1.5px dashed rgba(255,255,255,.35)"></div>
      <div style="position:absolute;inset:22px;border-radius:50%;background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.18)"></div>
      <svg width="200" height="200" style="position:absolute;inset:0"><circle cx="100" cy="100" r="99" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round" stroke-dasharray="120 600" transform="rotate(-40 100 100)"/></svg>
      ${blob(118, 'think', { look: 2 })}
      <span class="glass row center" style="position:absolute;right:16px;bottom:22px;width:42px;height:42px;border-radius:14px">${icon('lock', 19, '#fff', 2.3)}</span>
    </div>
    <div class="w8" style="font-size:24px;letter-spacing:-.035em;margin-top:26px">Confirming your payment…</div>
    <div class="f13 w6" style="opacity:.8;margin-top:6px">${amt} · Google Pay UPI · Order #GV2903</div>
  </div>
  <div class="glass" style="margin:30px 20px 0;border-radius:22px;padding:6px 18px">
    ${st('done', 'Payment request approved', 'sravani.reddy@okhdfc → glowvai@axisbank')}
    <div style="height:1px;background:rgba(255,255,255,.14)"></div>
    ${st('now', 'Waiting for bank confirmation', 'Usually takes 3–5 seconds')}
    <div style="height:1px;background:rgba(255,255,255,.14)"></div>
    ${st('next', 'Sending order to the store', 'Glowvai Store, Benz Circle')}
  </div>
  <div class="glass row gap12" style="margin:14px 20px 0;border-radius:18px;padding:10px 14px">
    <div class="row">${thumb(P.niacin, 40)}<span style="margin-left:-14px">${thumb(P.spf, 40)}</span></div>
    <div style="flex:1"><div class="f13 w8">2 items · Express</div><div class="f11 w6" style="opacity:.7">Arriving ~14 mins after payment</div></div>
    <span class="w8 f15 tnum">${amt}</span></div>
  <div class="row center gap6 f12 w7" style="position:absolute;left:0;right:0;bottom:46px;opacity:.85">${icon('shield-check', 15, '#fff', 2.3)}Secured with 256-bit encryption · please don't close the app</div>
  </div>${homeInd(true)}`;
}

/* --------------------------------------------------------- 102 failed */
function failed() {
  const amt = rupee(pay({ coupon: true }));
  return `${statusBar()}${topBar('', { close: true, right: `<span class="row gap4 f13 w8 blue" style="padding-right:8px">${icon('headphones', 16, '#0050FF', 2.3)}Help</span>` })}
  <div class="col" style="align-items:center;margin-top:6px">
    <div style="position:relative;width:150px;height:150px;display:flex;align-items:center;justify-content:center">
      <div style="position:absolute;inset:0;border-radius:50%;background:radial-gradient(circle,#FDEDEE 0%,#FDEDEE 55%,rgba(253,237,238,0) 72%)"></div>
      <span style="position:relative">${blob(104, 'think')}</span>
      <span style="position:absolute;right:16px;bottom:18px;width:36px;height:36px;border-radius:50%;background:#E5484D;border:3px solid #fff;display:flex;align-items:center;justify-content:center">${icon('x', 18, '#fff', 3.2)}</span>
    </div>
    <div class="w8" style="font-size:24px;letter-spacing:-.04em;margin-top:8px">Payment didn't go through</div>
    <div class="f13 muted w5" style="margin-top:6px;text-align:center;line-height:1.5">${amt} via Google Pay UPI · your bank's server timed out.<br>It happens — let's try once more.</div>
  </div>
  <div class="ckcard" style="margin-top:20px;padding:14px;background:#F1FBF6;border-color:#CDEFDD">
    <div class="row gap12" style="align-items:flex-start"><span class="ic-sq" style="width:34px;height:34px;border-radius:11px;background:#0E9F6E">${icon('shield-check', 18, '#fff', 2.3)}</span>
    <div style="flex:1"><div class="f13 w8" style="color:#0B5E42">Money debited? It's safe.</div><div class="f12 w5" style="color:#2E6E55;margin-top:3px;line-height:1.45">Any amount deducted is auto-refunded to your bank in 3–5 working days. No action needed.</div></div></div>
  </div>
  <div class="ckcard" style="padding:12px 14px">
    <div class="row gap12">${thumb(P.niacin, 46)}<span style="margin-left:-26px">${thumb(P.spf, 46)}</span>
      <div style="flex:1"><div class="f13 w8">We're holding your 2 items</div><div class="f11 muted w6 mt4">Express 14 mins · Glowvai Store, Benz Circle</div></div>
      <span class="col" style="align-items:flex-end"><span class="f10 w8" style="color:#E5484D;letter-spacing:.06em">HELD FOR</span><span class="w8 f15 tnum">09:41</span></span></div>
  </div>
  <div class="f11 muted w6" style="text-align:center;margin-top:14px">Transaction ID: GV-TXN-20261130-7781 ${icon('copy', 12, '#9AA1B2', 2.2)}</div>
  <div class="sticky" style="padding-top:14px">
    <div class="btn btn-primary">${icon('refresh-cw', 18, '#fff', 2.4)}Retry with Google Pay</div>
    <div class="row gap10" style="margin-top:10px"><div class="btn btn-ghost btn-md" style="flex:1">Other method</div><div class="btn btn-ghost btn-md" style="flex:1">${icon('banknote', 17, '#151A25', 2.2)}Pay on delivery</div></div>
  </div>${homeInd()}`;
}

/* ---------------------------------------------------- 103 order placed */
function placed() {
  const conf = Array.from({ length: 40 }, (_, i) => {
    const cols = ['#FFE15A', '#FF8FB8', '#7FD4FF', '#FFFFFF', '#3DDC97', '#B9A6FF'];
    const x = (i * 83) % 380, y = 60 + ((i * 59) % 280);
    if (x > 50 && x < 340 && y > 70 && y < 250) return '';
    return `<i style="position:absolute;left:${x}px;top:${y}px;width:${i % 3 ? 7 : 5}px;height:${i % 3 ? 13 : 5}px;border-radius:${i % 3 ? 2 : 50}px;background:${cols[i % 6]};transform:rotate(${(i * 41) % 180}deg);opacity:${i % 4 ? .95 : .6}"></i>`;
  }).join('');
  return `<div style="position:relative;height:350px;overflow:hidden;color:#fff">
    ${glowBg('#0040E6', '#2F72FF', '#8FDCFF')}${conf}
    <div style="position:relative">${statusBar(true)}
      <div class="col" style="align-items:center;margin-top:16px;text-align:center">
        <span class="glass row gap6" style="height:28px;padding:0 12px;border-radius:999px;font-size:11.5px;font-weight:800;letter-spacing:.06em">${icon('circle-check', 14, '#3DDC97', 2.6)}PAID ${rupee(pay({ coupon: true }))} · ORDER #GV2903</span>
        <div style="font-family:var(--f-display);font-weight:700;font-size:34px;letter-spacing:-.04em;line-height:1.02;margin-top:14px">Yay! Your glow<br>is on its way.</div>
        <div class="row gap8" style="margin-top:14px"><span class="f14 w6" style="opacity:.85">Arriving in</span><span class="w8 tnum" style="font-size:28px;letter-spacing:-.04em">14 mins</span></div>
      </div>
    </div>
  </div>
  <div style="position:absolute;left:50%;top:262px;transform:translateX(-50%);width:168px;height:168px;border-radius:50%;background:#fff;box-shadow:0 20px 40px -18px rgba(0,40,140,.55);overflow:hidden;border:5px solid #fff;z-index:3">
    <img src="${char('smile-man.jpg')}" style="width:100%;height:100%;object-fit:cover;object-position:50% 12%">
  </div>
  <div style="height:82px"></div>
  <div class="ckcard" style="margin-top:12px;padding:14px">
    <div class="row gap12"><div class="row">${thumb(P.niacin, 46)}<span style="margin-left:-18px">${thumb(P.spf, 46)}</span></div>
      <div style="flex:1"><div class="f13 w8">Packing your 2 items</div><div class="f11 muted w6 mt4">Glowvai Store, Benz Circle → Home</div></div>
      <span class="pill" style="background:#E7F8F0;color:#0E9F6E;height:24px">SAVED ${rupee(saved({ coupon: true }))}</span></div>
    <div class="progress" style="margin-top:12px"><i style="width:22%"></i></div>
  </div>
  <div class="ckcard" style="padding:14px;background:linear-gradient(135deg,#F1F5FF,#FFFFFF);border-color:#DCE6FF">
    <div class="row gap12"><span style="flex:none">${blob(48, 'happy')}</span><div style="flex:1"><div class="f13 w8">While you wait — scan your skin</div><div class="f11 muted w5 mt4" style="line-height:1.4">Get your AM/PM routine for these products in 30 seconds.</div></div><span class="btn btn-soft btn-sm" style="height:34px">Scan</span></div>
  </div>
  <div class="px16 row gap10" style="margin-top:12px">
    <div style="flex:1;padding:12px;border-radius:16px;background:#fff;border:1px solid #EBEEF4" class="row gap10"><span class="ic-sq" style="width:34px;height:34px;border-radius:11px;background:#E7F8F0">${icon('wallet', 17, '#0E9F6E', 2.3)}</span><div><div class="f13 w8" style="color:#0E9F6E">+₹20</div><div class="f11 muted w6">Glow Cash on delivery</div></div></div>
    <div style="flex:1;padding:12px;border-radius:16px;background:#fff;border:1px solid #EBEEF4" class="row gap10"><span class="ic-sq" style="width:34px;height:34px;border-radius:11px;background:#EAF0FF">${icon('share-2', 17, '#0050FF', 2.3)}</span><div><div class="f13 w8">Share</div><div class="f11 muted w6">Live tracking link</div></div></div>
  </div>
  <div class="sticky" style="box-shadow:none;background:transparent;padding-top:0"><div class="btn btn-primary">${icon('map-pin', 19, '#fff', 2.3)}Track order</div></div>${homeInd()}`;
}

/* -------------------------------------------------- 104 COD confirmation */
function codConfirm() {
  const amt = rupee(pay({ coupon: true }));
  const r = (l, v, c = '#151A25') => `<div class="row between f13" style="padding:4px 0"><span class="muted w5">${l}</span><span class="w7" style="color:${c}">${v}</span></div>`;
  return sheet(payment(), `
    <div class="row gap12"><span class="ic-sq" style="width:46px;height:46px;border-radius:15px;background:#FFF6E5">${icon('banknote', 24, '#B7791F', 2.1)}</span>
      <div style="flex:1"><div class="w8 f20" style="letter-spacing:-.02em">Confirm cash on delivery</div><div class="f12 muted w5 mt4">Pay the rider by cash or UPI QR</div></div></div>
    <div style="margin-top:16px;border-radius:18px;background:#F5F7FB;padding:12px 14px">
      <div class="row gap10">${icon('house', 17, '#0050FF', 2.3)}<div style="flex:1;min-width:0"><div class="f13 w8">Home</div><div class="f11 muted w5 ellipsis">A8 FF6, Vambay Colony A Block, Vijayawada</div></div><span class="pill" style="background:#E7F8F0;color:#0E9F6E;height:22px">${icon('zap', 11, '#0E9F6E', 2.6)}14 MINS</span></div>
      <div style="border-top:1px solid #E6E9F0;margin:10px 0"></div>
      ${ITEMS.map(({ p, q }) => `<div class="row gap10" style="padding:4px 0">${thumb(p, 38)}<span class="f12 w6 ellipsis" style="flex:1">${p.name}</span><span class="f12 muted w6">×${q}</span><span class="f13 w8">${rupee(p.price * q)}</span></div>`).join('')}
    </div>
    <div style="margin-top:12px;padding:0 2px">
      ${r('Item total', rupee(ITEM_TOTAL))}${r('Packaging', rupee(PACK))}${r('Delivery', 'FREE', '#0050FF')}${r('Coupon GLOW100', '−₹100', '#0E9F6E')}${r('Glow Cash', '−₹50', '#0E9F6E')}
      <div style="border-top:1.5px dashed #E1E5EE;margin:8px 0"></div>
      <div class="row between"><span class="w8 f15">Pay on delivery</span><span class="w8 f20 tnum">${amt}</span></div>
    </div>
    <div class="row gap8" style="margin-top:12px;padding:10px 12px;border-radius:12px;background:#FFF6E5;color:#7A5A20" >${icon('info', 15, '#B7791F', 2.3)}<span class="f11 w6" style="line-height:1.4">Keep ${amt} ready or scan the rider's UPI QR. COD is available on orders up to ₹2,000.</span></div>
    <div class="btn btn-primary" style="margin-top:14px">Place order · ${amt}</div>
  `, { h: 640 });
}

module.exports = [
  { id: '090', slug: 'cart', title: 'Cart', html: cart(), css },
  { id: '091', slug: 'cart-upsell-bill', title: 'Cart — scrolled, upsell & bill', html: cartScrolled(), css },
  { id: '092', slug: 'cart-empty', title: 'Cart — empty', html: emptyCart(), css },
  { id: '093', slug: 'coupons-offers', title: 'Coupons & offers', html: coupons(), css },
  { id: '094', slug: 'coupon-applied', title: 'Coupon applied', html: couponApplied(), css },
  { id: '095', slug: 'delivery-options', title: 'Delivery options', html: deliveryOptions(), css },
  { id: '096', slug: 'checkout-address-sheet', title: 'Checkout — choose address', html: addressSheet(), css },
  { id: '097', slug: 'beauty-protect-sheet', title: 'Beauty Protect explainer', html: protectSheet(), css },
  { id: '098', slug: 'payment-methods', title: 'Payment methods', html: payment(), css },
  { id: '099', slug: 'upi-waiting', title: 'UPI — waiting for approval', html: upiWaiting(), css },
  { id: '100', slug: 'add-card', title: 'Add card', html: addCard(), css },
  { id: '101', slug: 'payment-processing', title: 'Payment processing', html: processing(), css, bg: '#0040E6' },
  { id: '102', slug: 'payment-failed', title: 'Payment failed', html: failed(), css, bg: '#fff' },
  { id: '103', slug: 'order-placed', title: 'Order placed', html: placed(), css },
  { id: '104', slug: 'cod-confirm-sheet', title: 'Cash on delivery confirmation', html: codConfirm(), css },
];
