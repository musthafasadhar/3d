const L = require('../lib');
const { icon, statusBar, homeInd, P, photo, char, blob, wordmark, sheet, avatar, packshot, rupee, starFill } = L;

/* ------------------------------------------------------------ helpers */
const ME = { name: 'Sravani Reddy', phone: '+91 98480 12345', email: 'sravani.reddy@gmail.com' };

const tileIc = (ic, c = '#0050FF', bg = '#E9F0FF', s = 36) => `<span style="width:${s}px;height:${s}px;border-radius:${s * .32}px;background:${bg};display:flex;align-items:center;justify-content:center;flex:none">${icon(ic, s * .5, c, 2.2)}</span>`;

function group(rows, o = {}) {
  return `<div style="margin:${o.m || '0 16px'};background:#fff;border-radius:20px;border:1px solid #E6E9F0;overflow:hidden">
    ${o.title ? `<div class="f11 w8 muted" style="letter-spacing:.07em;padding:14px 16px 2px">${o.title}</div>` : ''}
    ${rows.map((r) => `<div class="list-row" style="padding:13px 14px;gap:12px">
      ${r.ic ? tileIc(r.ic, r.c, r.bg, 34) : ''}
      <div style="flex:1;min-width:0"><div class="f14 w7" style="${r.red ? 'color:#E5484D' : ''}">${r.t}</div>${r.s ? `<div class="f12 muted w5 ellipsis" style="margin-top:2px">${r.s}</div>` : ''}</div>
      ${r.right !== undefined ? r.right : icon('chevron-right', 18, '#9AA1B2', 2.2)}
    </div>`).join('')}
  </div>`;
}
const secLabel = (t, mt = 22) => `<div class="px16 f11 w8 muted" style="letter-spacing:.07em;margin-top:${mt}px;margin-bottom:10px">${t}</div>`;
const page = (title, o = {}) => `${statusBar(o.light)}${L.topBar(title, { backBg: !o.light, ...o })}`;
const bottomCta = (inner, o = {}) => `<div style="position:absolute;left:0;right:0;bottom:0;padding:14px 16px 34px;background:linear-gradient(180deg,rgba(245,247,251,0) 0%,${o.bg || '#F5F7FB'} 28%);z-index:40">${inner}</div>${homeInd()}`;
const tag = (t, c, bg) => `<span class="pill" style="background:${bg};color:${c}">${t}</span>`;

// deterministic QR-like code
function qr(size = 150, fg = '#151A25') {
  const n = 25, c = size / n; let s = '';
  const finder = (x, y) => `<rect x="${x * c}" y="${y * c}" width="${7 * c}" height="${7 * c}" rx="${c * 1.4}" fill="${fg}"/><rect x="${(x + 1) * c}" y="${(y + 1) * c}" width="${5 * c}" height="${5 * c}" rx="${c}" fill="#fff"/><rect x="${(x + 2) * c}" y="${(y + 2) * c}" width="${3 * c}" height="${3 * c}" rx="${c * .6}" fill="${fg}"/>`;
  let seed = 7;
  const rnd = () => (seed = (seed * 9301 + 49297) % 233280) / 233280;
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    const inF = (x < 8 && y < 8) || (x > n - 9 && y < 8) || (x < 8 && y > n - 9);
    const mid = x > 9 && x < 15 && y > 9 && y < 15;
    if (!inF && !mid && rnd() > .5) s += `<rect x="${x * c + .3}" y="${y * c + .3}" width="${c - .6}" height="${c - .6}" rx="${c * .3}" fill="${fg}"/>`;
  }
  return `<svg width="${size}" height="${size}" viewBox="0 0 ${size} ${size}">${s}${finder(0, 0)}${finder(n - 7, 0)}${finder(0, n - 7)}
  <rect x="${10 * c}" y="${10 * c}" width="${5 * c}" height="${5 * c}" rx="${c * 1.2}" fill="#0050FF"/><text x="${12.5 * c}" y="${13.2 * c}" text-anchor="middle" font-family="Syne" font-weight="800" font-size="${c * 2.4}" fill="#fff">g</text></svg>`;
}

/* -------------------------------------------------------- 120 profile */
function profileBody() {
  return `<div style="position:relative;padding-bottom:28px;color:#fff">
    <div style="position:absolute;inset:0;background:linear-gradient(165deg,#0040E6 0%,#2F72FF 100%);border-radius:0 0 30px 30px;overflow:hidden">
      <div style="position:absolute;width:280px;height:280px;border-radius:50%;background:#8FDCFF;filter:blur(80px);opacity:.5;top:-140px;right:-60px"></div>
      <div style="position:absolute;width:200px;height:200px;border-radius:50%;background:#8FDCFF;filter:blur(70px);opacity:.2;bottom:-90px;left:-70px"></div>
    </div>
    <div style="position:relative">
      ${statusBar(true)}
      <div class="topbar">${'<div class="iconbtn glass" style="border-radius:13px">' + icon('arrow-left', 21, '#fff', 2.2) + '</div>'}<div class="t white" style="text-align:center">Account</div><div class="iconbtn glass" style="border-radius:13px">${icon('settings', 20, '#fff', 2)}</div></div>
      <div class="px16 row gap12" style="margin-top:6px">
        <div style="position:relative">${avatar(photo('w-white'), 68)}<span style="position:absolute;inset:0;border-radius:50%;box-shadow:inset 0 0 0 2.5px rgba(255,255,255,.75)"></span>
          <span style="position:absolute;right:-2px;bottom:-2px;width:24px;height:24px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center;box-shadow:0 2px 6px rgba(0,0,0,.2)">${icon('pencil', 12, '#0050FF', 2.6)}</span></div>
        <div style="flex:1;min-width:0">
          <div class="w8" style="font-size:22px;letter-spacing:-.03em">${ME.name}</div>
          <div class="f13 w5" style="opacity:.85;margin-top:1px">${ME.phone}</div>
          <div class="row gap6" style="margin-top:8px">
            <span class="glass row gap4" style="height:26px;padding:0 10px;border-radius:999px;font-size:11.5px;font-weight:700">${icon('droplets', 13, '#fff', 2.2)}Combination skin</span>
            <span class="row gap4" style="height:26px;padding:0 10px;border-radius:999px;font-size:11.5px;font-weight:800;background:#fff;color:#0050FF">${icon('sparkles', 13, '#0050FF', 2.4)}Glow 78 <span style="color:#0E9F6E">↑4</span></span>
          </div>
        </div>
      </div>
      <div class="px16" style="display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-top:20px">
        ${[['package', 'Orders', '2 active'], ['wallet', 'Glow Cash', '₹120'], ['scan-face', 'Reports', '6 scans'], ['heart', 'Wishlist', '9 items']].map(([i, t, s]) => `<div class="glass col" style="align-items:center;border-radius:18px;padding:12px 4px 10px">${icon(i, 22, '#fff', 2)}<div class="f12 w8" style="margin-top:7px">${t}</div><div style="font-size:10.5px;font-weight:600;opacity:.8;margin-top:1px">${s}</div></div>`).join('')}
      </div>
    </div>
  </div>
  <div style="margin:16px 16px 0;border-radius:22px;padding:16px;position:relative;overflow:hidden;background:linear-gradient(120deg,#0B1A4A 0%,#15307F 100%);color:#fff">
    <div style="position:absolute;right:-30px;top:-40px;width:160px;height:160px;border-radius:50%;background:#FFE15A;filter:blur(60px);opacity:.3"></div>
    <div class="row between" style="position:relative">
      <div><div class="row gap6 f11 w8" style="letter-spacing:.08em;color:#FFE15A">${icon('crown', 14, '#FFE15A', 2.4)}GLOW PASS</div>
        <div class="w8 f16" style="margin-top:5px;letter-spacing:-.02em">Free delivery on every order</div>
        <div class="f12 w5" style="opacity:.75;margin-top:2px">+ extra 5% off · ₹99/month</div></div>
      <div class="row center" style="height:38px;padding:0 14px;border-radius:12px;background:#FFE15A;color:#2A1A00;font-weight:800;font-size:13px">Join</div>
    </div>
  </div>
  ${secLabel('YOUR INFORMATION')}
  ${group([{ ic: 'map-pin', t: 'Saved addresses', s: 'Home, Office, Hostel' }, { ic: 'credit-card', t: 'Payments & UPI', s: 'GPay UPI · HDFC card •• 4821' }, { ic: 'receipt-indian-rupee', t: 'Refunds', s: '1 refund processing · ₹399' }, { ic: 'shield-check', t: 'Beauty Protect', s: '2 orders protected', c: '#0E9F6E', bg: '#E7F8F0' }])}
  ${secLabel('PREFERENCES')}
  ${group([{ ic: 'bell', t: 'Notifications', s: 'Orders, offers, scan reminders' }, { ic: 'languages', t: 'Language', right: `<span class="row gap4 f13 w7 muted">English${icon('chevron-right', 18, '#9AA1B2', 2.2)}</span>` }, { ic: 'lock', t: 'Privacy & data', s: 'Scan photos, downloads, deletion' }])}
  ${secLabel('MORE')}
  ${group([{ ic: 'headphones', t: 'Help & support', s: 'Chat on WhatsApp · 8 AM – 11 PM' }, { ic: 'users', t: 'Refer & earn', s: 'Give ₹50, get ₹50', right: tag('₹50', '#0E9F6E', '#E7F8F0') }, { ic: 'info', t: 'About Glowvai' }])}
  <div class="col" style="align-items:center;padding:26px 0 40px">
    <div class="row gap8 center" style="height:46px;padding:0 22px;border-radius:14px;border:1.5px solid #F3C9CB;color:#E5484D;font-weight:800;font-size:14.5px;background:#fff">${icon('log-out', 18, '#E5484D', 2.3)}Log out</div>
    <div style="margin-top:22px">${wordmark(22, '#C9D2E3', '#C9D2E3')}</div>
    <div class="f11 w6 muted2" style="margin-top:6px">Version 2.4.0 (318) · Made in Vijayawada</div>
  </div>${homeInd()}`;
}

/* -------------------------------------------------------- 121 edit */
function editProfile() {
  const field = (lab, val, o = {}) => `<div style="margin-top:16px"><div class="label">${lab}</div><div class="input ${o.focus ? 'focus' : ''}">${o.pre || ''}<span style="flex:1;${o.ph ? 'color:#9AA1B2;font-weight:500' : ''}">${val}</span>${o.right || ''}</div>${o.hint ? `<div class="f11 w6 muted" style="margin-top:6px">${o.hint}</div>` : ''}</div>`;
  return `${page('Edit profile')}
  <div class="col" style="align-items:center;margin-top:6px">
    <div style="position:relative">${avatar(photo('w-white'), 96)}<span style="position:absolute;right:0;bottom:2px;width:32px;height:32px;border-radius:50%;background:#0050FF;display:flex;align-items:center;justify-content:center;border:3px solid #F5F7FB">${icon('camera', 15, '#fff', 2.3)}</span></div>
    <div class="f13 w7 blue" style="margin-top:10px">Change photo</div>
  </div>
  <div class="px16">
    ${field('Full name', ME.name, { focus: true, right: icon('circle-check', 19, '#0E9F6E', 2.3) })}
    ${field('Mobile number', '98480 12345', { pre: `<span class="w7" style="color:#3A4152">+91</span><span style="width:1px;height:22px;background:#E6E9F0"></span>`, right: tag('VERIFIED', '#0E9F6E', '#E7F8F0') })}
    ${field('Email (for invoices)', ME.email)}
    <div style="margin-top:16px"><div class="label">Shopping experience</div>
      <div class="row gap8">${[['Her', true], ['Him', false], ['Everyone', false]].map(([t, on]) => `<div class="row center gap6" style="flex:1;height:46px;border-radius:14px;font-size:14px;font-weight:700;${on ? 'background:#E9F0FF;border:1.5px solid #0050FF;color:#0050FF' : 'background:#fff;border:1.5px solid #E6E9F0;color:#3A4152'}">${on ? icon('check', 16, '#0050FF', 3) : ''}${t}</div>`).join('')}</div>
      <div class="f11 w6 muted" style="margin-top:6px">Changes which campaigns & categories you see first on Home.</div></div>
    ${field('Birthday', '14 March', { pre: icon('cake', 19, '#6B7385', 2), right: icon('chevron-down', 18, '#6B7385', 2.2), hint: '🎁 We send a birthday treat — a ₹150 Glow Cash gift on the day.' })}
  </div>
  ${bottomCta('<div class="btn btn-primary">Save changes</div>')}`;
}

/* -------------------------------------------------------- 122 addresses */
function addresses() {
  const card = (ic, t, a, meta, on, extra = '') => `<div style="margin:0 16px 12px;background:#fff;border-radius:20px;border:1.5px solid ${on ? '#0050FF' : '#E6E9F0'};padding:14px;${on ? 'box-shadow:0 8px 20px -12px rgba(0,80,255,.5)' : ''}">
    <div class="row gap12" style="align-items:flex-start">${tileIc(ic, on ? '#fff' : '#3A4152', on ? '#0050FF' : '#F1F3F8', 40)}
      <div style="flex:1;min-width:0"><div class="row gap6"><span class="w8 f15">${t}</span>${on ? tag('DEFAULT', '#0050FF', '#E9F0FF') : ''}</div>
      <div class="f13 w5" style="color:#3A4152;margin-top:4px;line-height:1.45">${a}</div>
      <div class="row gap6" style="margin-top:8px">${meta}</div></div>
      ${icon('ellipsis-vertical', 20, '#9AA1B2', 2)}</div>
    ${extra}
    <div class="row gap8" style="margin-top:12px;padding-top:12px;border-top:1px dashed #E1E5EE">
      <span class="row gap6 f13 w7" style="color:#3A4152">${icon('pencil', 15, '#3A4152', 2.2)}Edit</span><span style="width:1px;height:16px;background:#E6E9F0;margin:0 6px"></span>
      <span class="row gap6 f13 w7" style="color:#3A4152">${icon('share-2', 15, '#3A4152', 2.2)}Share</span>
    </div></div>`;
  const mini = `<div style="margin-top:12px;height:92px;border-radius:14px;overflow:hidden;position:relative;background:#E8EEF6">
    <svg width="100%" height="92" viewBox="0 0 330 92" preserveAspectRatio="none"><rect width="330" height="92" fill="#EAF0F6"/>
    <path d="M-10 60 Q 80 40 160 58 T 340 40" stroke="#fff" stroke-width="12" fill="none"/><path d="M110 -10 L 140 100" stroke="#fff" stroke-width="9"/><path d="M240 -10 L 220 100" stroke="#fff" stroke-width="7"/>
    <rect x="20" y="8" width="70" height="38" rx="5" fill="#DDE6F0"/><rect x="160" y="68" width="50" height="22" rx="5" fill="#DDE6F0"/><rect x="255" y="6" width="60" height="30" rx="5" fill="#D6EBDD"/>
    <path d="M-10 84 Q 100 74 200 88 T 340 78" stroke="#BFE0F5" stroke-width="8" fill="none"/></svg>
    <div style="position:absolute;left:50%;top:38%;transform:translate(-50%,-50%)"><svg width="30" height="38" viewBox="0 0 30 38"><path d="M15 37s13-12.5 13-22A13 13 0 0 0 2 15c0 9.5 13 22 13 22z" fill="#0050FF"/><circle cx="15" cy="15" r="5" fill="#fff"/></svg></div>
    <span style="position:absolute;right:8px;bottom:8px;height:24px;padding:0 8px;border-radius:8px;background:#fff;font-size:11px;font-weight:700;display:flex;align-items:center;gap:4px;color:#3A4152">${icon('navigation', 12, '#0050FF', 2.4)}2.1 km from store</span>
  </div>`;
  return `${page('Saved addresses', { actions: ['search'] })}
  <div class="px16" style="margin:4px 0 14px"><div class="row gap10" style="height:54px;border-radius:16px;border:1.5px dashed #B9CFFF;background:#F1F5FF;padding:0 14px;color:#0050FF">${icon('plus', 20, '#0050FF', 2.6)}<span class="w8 f15" style="flex:1">Add a new address</span>${icon('locate-fixed', 19, '#0050FF', 2.2)}</div></div>
  ${card('house', 'Home', 'A8 FF6, Vambay Colony A Block, near Ramalayam, Vijayawada 520012', `${tag('EXPRESS · 14 MINS', '#0E9F6E', '#E7F8F0')}<span class="f11 w6 muted">Ring the bell twice</span>`, true, mini)}
  ${card('building-2', 'Office', '3rd floor, Sri Sai Towers, MG Road, Labbipet, Vijayawada 520010', `${tag('EXPRESS · 18 MINS', '#0E9F6E', '#E7F8F0')}`, false)}
  ${card('graduation-cap', 'Hostel', 'Girls hostel B, KL University, Vaddeswaram, Guntur 522302', `${tag('STANDARD · TOMORROW', '#B7791F', '#FFF6E5')}`, false)}
  ${homeInd()}`;
}

/* -------------------------------------------------------- 123 wallet */
function wallet() {
  const tx = [['gift', 'Referral reward · Priya joined', 'Today, 11:42 AM', '+₹50', '#0E9F6E', '#E7F8F0'], ['shopping-bag', 'Used on order #GV2841', '26 Nov, 7:10 PM', '−₹50', '#151A25', '#F1F3F8'], ['scan-face', 'First scan bonus', '22 Nov, 9:05 PM', '+₹100', '#0E9F6E', '#E9F0FF'], ['rotate-ccw', 'Refund · Beauty Protect', '18 Nov, 4:30 PM', '+₹40', '#0E9F6E', '#E7F8F0'], ['clock', 'Welcome bonus expired', '15 Nov', '−₹20', '#9AA1B2', '#F1F3F8']];
  return `<div style="position:relative;padding-bottom:22px;color:#fff">
    <div style="position:absolute;inset:0;background:linear-gradient(165deg,#0040E6 0%,#2F72FF 100%);overflow:hidden;border-radius:0 0 30px 30px">
      <div style="position:absolute;width:300px;height:300px;border-radius:50%;background:#8FDCFF;filter:blur(80px);opacity:.5;top:-150px;right:-80px"></div></div>
    <div style="position:relative">${statusBar(true)}${L.topBar('Glow Cash', { light: true, actions: ['circle-help'] })}
      <div style="margin:8px 16px 0;border-radius:24px;padding:18px;position:relative;overflow:hidden" class="glass">
        <div style="position:absolute;right:-16px;top:-18px;opacity:.95">${blob(110, 'happy')}</div>
        <div class="f12 w7" style="opacity:.85">Available balance</div>
        <div class="w8 tnum" style="font-size:44px;letter-spacing:-.05em;line-height:1.1;margin-top:2px">₹120</div>
        <div class="f12 w6" style="opacity:.85;margin-top:2px">₹20 expires on 31 Dec · use it soon</div>
        <div class="row gap8" style="margin-top:16px">
          <div class="row center gap6" style="flex:1;height:42px;border-radius:13px;background:#fff;color:#0050FF;font-weight:800;font-size:13.5px">${icon('shopping-bag', 16, '#0050FF', 2.4)}Shop now</div>
          <div class="row center gap6 glass" style="flex:1;height:42px;border-radius:13px;font-weight:800;font-size:13.5px">${icon('users', 16, '#fff', 2.3)}Earn ₹50</div>
        </div>
      </div></div></div>
  <div style="margin:16px 16px 0;border-radius:20px;background:#fff;border:1px solid #E6E9F0;padding:14px 16px">
    <div class="w8 f15">How Glow Cash works</div>
    <div class="row" style="margin-top:12px;gap:8px;align-items:flex-start">
      ${[['scan-face', 'Earn', 'Scans, referrals & refunds'], ['badge-percent', 'Use', 'Up to ₹50 per order above ₹299'], ['calendar-clock', 'Valid', '90 days from credit']].map(([i, t, s]) => `<div style="flex:1">${tileIc(i, '#0050FF', '#E9F0FF', 32)}<div class="f13 w8" style="margin-top:8px">${t}</div><div class="f11 w5 muted" style="margin-top:2px;line-height:1.35">${s}</div></div>`).join('')}
    </div></div>
  <div class="px16 row between" style="margin-top:22px"><span class="sec-title">History</span><span class="row gap4 f13 w7 muted">All${icon('chevron-down', 16, '#6B7385', 2.4)}</span></div>
  <div style="margin:10px 16px 0;background:#fff;border-radius:20px;border:1px solid #E6E9F0">
    ${tx.map(([i, t, d, a, c, bg]) => `<div class="list-row" style="padding:12px 14px">${tileIc(i, '#3A4152', bg, 38)}<div style="flex:1;min-width:0"><div class="f13 w7 ellipsis">${t}</div><div class="f11 muted w5" style="margin-top:2px">${d}</div></div><span class="w8 f15 tnum" style="color:${c}">${a}</span></div>`).join('')}
  </div>${homeInd()}`;
}

/* -------------------------------------------------------- 124 refer */
function refer() {
  const friends = [['w-smile', 'Priya K.', 'Joined · ordered', '+₹50', true], ['m-glasses', 'Rahul V.', 'Joined · first order pending', 'Pending', false], ['w-denim', 'Divya M.', 'Invite sent 2 days ago', 'Remind', false]];
  return `<div style="position:relative;padding-bottom:20px;color:#fff;overflow:hidden">
    <div style="position:absolute;inset:0;background:linear-gradient(165deg,#0040E6 0%,#3A7DFF 100%)">
      <div style="position:absolute;width:260px;height:260px;border-radius:50%;background:#FFE15A;filter:blur(90px);opacity:.28;top:40px;right:-90px"></div></div>
    <div style="position:relative">${statusBar(true)}${L.topBar('', { light: true, actions: ['circle-help'] })}
      <div class="px16" style="position:relative;height:190px">
        <div style="position:absolute;right:-6px;top:-4px;width:170px;height:200px;overflow:hidden"><img src="${char('hoodie-boy.png')}" style="width:170px;transform:scaleX(-1)"></div>
        <div style="position:relative;width:220px">
          <span class="glass row gap4" style="height:24px;padding:0 10px;border-radius:999px;font-size:10.5px;font-weight:800;letter-spacing:.06em;width:max-content">${icon('gift', 12, '#FFE15A', 2.5)}REFER & EARN</span>
          <div style="font-weight:800;font-size:32px;line-height:1.02;letter-spacing:-.05em;margin-top:10px">Give ₹50.<br>Get ₹50.</div>
          <div class="f13 w5" style="opacity:.88;margin-top:8px;line-height:1.4">Your friend gets ₹50 off their first order. You get ₹50 Glow Cash once it's delivered.</div>
        </div></div>
      <div style="margin:4px 16px 0;border-radius:20px;padding:14px" class="glass">
        <div class="f11 w8" style="opacity:.8;letter-spacing:.07em">YOUR CODE</div>
        <div class="row between" style="margin-top:6px"><span class="w8 tnum" style="font-size:24px;letter-spacing:.06em">SRAVANI50</span><span class="row gap6 f13 w8" style="height:34px;padding:0 12px;border-radius:11px;background:rgba(255,255,255,.2)">${icon('copy', 15, '#fff', 2.3)}Copy</span></div>
        <div class="f12 w5" style="opacity:.8;margin-top:4px">glowvai.in/r/sravani50</div>
      </div></div></div>
  <div class="px16 row gap8" style="margin-top:16px">
    <div class="btn" style="flex:1;height:50px;border-radius:15px;background:#25D366;color:#fff;font-size:15px">${icon('message-circle', 19, '#fff', 2.3)}Share on WhatsApp</div>
    <div class="iconbtn bg" style="width:50px;height:50px;border-radius:15px">${icon('share-2', 20, '#151A25', 2.2)}</div>
    <div class="iconbtn bg" style="width:50px;height:50px;border-radius:15px">${icon('qr-code', 20, '#151A25', 2.2)}</div>
  </div>
  <div style="margin:16px 16px 0;background:#fff;border-radius:20px;border:1px solid #E6E9F0;padding:14px 16px">
    <div class="row between"><span class="w8 f15">This month</span><span class="f13 w8 green">₹50 earned</span></div>
    <div class="row" style="margin-top:12px;gap:6px">${[1, 2, 3, 4, 5].map((i) => `<div style="flex:1;height:8px;border-radius:4px;background:${i <= 1 ? 'linear-gradient(90deg,#0050FF,#4D8DFF)' : i === 2 ? '#B9CFFF' : '#E6EAF2'}"></div>`).join('')}</div>
    <div class="row between f12 w6 muted" style="margin-top:8px"><span>1 of 5 friends ordered</span><span>Up to ₹250/month</span></div>
  </div>
  <div class="px16 row between" style="margin-top:20px"><span class="sec-title">Your invites</span><span class="f13 w7 muted">3</span></div>
  <div style="margin:10px 16px 0;background:#fff;border-radius:20px;border:1px solid #E6E9F0">
    ${friends.map(([p, n, s, r, done]) => `<div class="list-row" style="padding:12px 14px">${avatar(photo(p), 40)}<div style="flex:1"><div class="f14 w7">${n}</div><div class="f11 muted w5" style="margin-top:2px">${s}</div></div>${done ? `<span class="w8 f14 green">${r}</span>` : r === 'Pending' ? tag('PENDING', '#B7791F', '#FFF6E5') : `<span class="f13 w8 blue">${r}</span>`}</div>`).join('')}
  </div>${homeInd()}`;
}

/* -------------------------------------------------------- 125 campus */
function campus() {
  const lb = [['w-smile', 'Keerthi S.', 'SRK Engg. College', 142, 1], ['m-glasses', 'Arjun P.', 'Siddhartha Arts', 118, 2], ['w-white', 'You', 'KL University', 64, 7]];
  return `<div style="position:relative;color:#fff;padding-bottom:18px">
    <div style="position:absolute;inset:0;background:linear-gradient(165deg,#3F22C9 0%,#0050FF 100%);overflow:hidden;border-radius:0 0 30px 30px">
      <div style="position:absolute;width:260px;height:260px;border-radius:50%;background:#8FDCFF;filter:blur(80px);opacity:.45;top:-120px;right:-60px"></div></div>
    <div style="position:relative">${statusBar(true)}${L.topBar('Campus Ambassador', { light: true, actions: ['circle-help'] })}
      <div class="px16 row gap12" style="margin-top:4px">${avatar(photo('w-white'), 52)}<div style="flex:1"><div class="row gap6"><span class="w8 f16">Sravani Reddy</span><span class="pill" style="background:#FFE15A;color:#3B2A00">${icon('graduation-cap', 11, '#3B2A00', 2.6)} AMBASSADOR</span></div><div class="f12 w5" style="opacity:.82;margin-top:2px">KL University · Rank #7 in Vijayawada</div></div></div>
      <div class="px16 row gap8" style="margin-top:16px">
        ${[['64', 'Verified this month'], ['₹640', 'Earned · Dec'], ['36', 'To ₹1,000 bonus']].map(([a, b]) => `<div class="glass" style="flex:1;border-radius:16px;padding:12px"><div class="w8 tnum" style="font-size:21px;letter-spacing:-.03em">${a}</div><div style="font-size:10.5px;font-weight:600;opacity:.82;margin-top:2px">${b}</div></div>`).join('')}
      </div></div></div>
  <div style="margin:16px 16px 0;background:#fff;border-radius:20px;border:1px solid #E6E9F0;padding:14px 16px">
    <div class="row between"><span class="w8 f15">₹1,000 monthly bonus</span><span class="f12 w8" style="color:#5B3DF5">64 / 100</span></div>
    <div class="progress" style="height:10px;border-radius:5px;margin-top:10px"><i style="width:64%;background:linear-gradient(90deg,#5B3DF5,#0050FF)"></i></div>
    <div class="row between f11 w6 muted" style="margin-top:8px"><span>₹10 per verified referral</span><span>Resets 1 Jan</span></div>
  </div>
  <div class="px16 row gap10" style="margin-top:12px">
    <div style="flex:1;background:#fff;border-radius:20px;border:1px solid #E6E9F0;padding:12px;display:flex;gap:10px;align-items:center">
      <div style="padding:6px;border-radius:12px;border:1px solid #E6E9F0">${qr(70)}</div>
      <div><div class="f13 w8">Your QR</div><div class="f11 w5 muted" style="margin-top:2px;line-height:1.35">Print for notice boards & fests</div><div class="f12 w8 blue" style="margin-top:6px">Download</div></div></div>
    <div style="width:120px;background:#fff;border-radius:20px;border:1px solid #E6E9F0;padding:12px">${tileIc('landmark', '#0E9F6E', '#E7F8F0', 32)}<div class="f13 w8" style="margin-top:8px">UPI payout</div><div class="f11 w5 muted" style="margin-top:2px">sravani@okhdfc<br>Every Monday</div></div>
  </div>
  <div class="px16 row between" style="margin-top:20px"><span class="sec-title">Leaderboard · Dec</span><span class="f13 w7 blue">View all</span></div>
  <div style="margin:10px 16px 0;background:#fff;border-radius:20px;border:1px solid #E6E9F0">
    ${lb.map(([p, n, c, v, r]) => `<div class="list-row" style="padding:11px 14px;${n === 'You' ? 'background:#F1F5FF' : ''}"><span class="w8 f14 tnum" style="width:20px;color:${r === 1 ? '#F5A524' : '#6B7385'}">#${r}</span>${avatar(photo(p), 36)}<div style="flex:1"><div class="f14 w7">${n}</div><div class="f11 muted w5">${c}</div></div><span class="w8 f14 tnum">${v}</span></div>`).join('')}
  </div>
  <div class="px16" style="margin-top:14px"><div class="btn" style="height:50px;border-radius:15px;background:#25D366;color:#fff;font-size:15px">${icon('message-circle', 19, '#fff', 2.3)}Share your link on WhatsApp</div></div>
  ${homeInd()}`;
}

/* -------------------------------------------------------- 126 auto driver */
function autoDriver() {
  return `${page('Auto Partner', { actions: ['languages'] })}
  <div style="margin:4px 16px 0;border-radius:24px;overflow:hidden;position:relative;height:196px;background:#FFD43B">
    <img src="${photo('m-cap2')}" style="position:absolute;right:0;top:0;height:100%;width:190px;object-fit:cover;object-position:50% 20%">
    <div style="position:absolute;inset:0;background:linear-gradient(90deg,#FFD43B 42%,rgba(255,212,59,0) 70%)"></div>
    <div style="position:absolute;left:18px;top:18px;width:200px;color:#231A00">
      <div class="f11 w8" style="letter-spacing:.08em;opacity:.75">GLOWVAI AUTO PARTNER</div>
      <div class="w8" style="font-size:26px;line-height:1.05;letter-spacing:-.04em;margin-top:6px">Earn while<br>you drive.</div>
      <div class="f13 w6" style="margin-top:8px;line-height:1.4">₹10 for every passenger who scans your QR & orders.</div>
    </div>
  </div>
  <div style="margin:14px 16px 0;background:#fff;border-radius:22px;border:1px solid #E6E9F0;padding:16px">
    <div class="row between"><div><div class="f12 w7 muted">Earned in December</div><div class="w8 tnum" style="font-size:32px;letter-spacing:-.04em;margin-top:2px">₹470</div></div>
    <div class="col" style="align-items:flex-end"><span class="pill" style="background:#E7F8F0;color:#0E9F6E;height:24px;font-size:11px">${icon('trending-up', 12, '#0E9F6E', 2.6)} 47 VERIFIED</span><span class="f11 w6 muted" style="margin-top:6px">53 more for ₹1,000 bonus</span></div></div>
    <div class="row" style="margin-top:14px;gap:6px;align-items:flex-end;height:56px">${[18, 30, 22, 40, 34, 48, 26, 52, 44, 36, 56, 42].map((h, i) => `<div style="flex:1;height:${h}px;border-radius:5px;background:${i === 11 ? '#0050FF' : '#D6E2FF'}"></div>`).join('')}</div>
    <div class="row between f11 w6 muted" style="margin-top:6px"><span>1 Dec</span><span>Today</span></div>
  </div>
  <div class="px16 row gap10" style="margin-top:12px">
    <div style="flex:1;background:#fff;border-radius:20px;border:1px solid #E6E9F0;padding:12px;display:flex;gap:10px;align-items:center">
      <div style="padding:4px;border-radius:12px;background:#FFD43B;flex:none">${qr(54, '#231A00')}</div>
      <div style="min-width:0"><div class="f13 w8">Auto sticker</div><div class="f11 w5 muted" style="margin-top:2px;white-space:nowrap">AP16 TB 4521</div><div class="f12 w8 blue" style="margin-top:6px">Reprint</div></div></div>
    <div style="flex:1;background:#fff;border-radius:20px;border:1px solid #E6E9F0;padding:12px">${tileIc('landmark', '#0E9F6E', '#E7F8F0', 32)}<div class="f13 w8" style="margin-top:8px">Next payout</div><div class="f11 w5 muted" style="margin-top:2px">₹470 → PhonePe UPI<br>Monday, 8 Dec</div></div>
  </div>
  <div style="margin:12px 16px 0;border-radius:18px;background:#F1F5FF;padding:12px 14px" class="row gap10">${tileIc('phone-call', '#fff', '#0050FF', 34)}<div style="flex:1"><div class="f13 w8">Need help? Call Ravi anna</div><div class="f11 w6 muted">Partner support · Telugu & Hindi</div></div>${icon('chevron-right', 18, '#0050FF', 2.4)}</div>
  ${bottomCta('<div class="row gap10"><div class="btn btn-ghost btn-md" style="width:54px;flex:none;height:54px">' + icon('qr-code', 20, '#151A25', 2.2) + '</div><div class="btn btn-primary" style="flex:1">Register another auto</div></div>')}`;
}

/* -------------------------------------------------------- 127 notifications */
function notifications() {
  const n = (ic, c, bg, t, s, time, unread, extra = '') => `<div class="row gap12" style="padding:14px 16px;align-items:flex-start;${unread ? 'background:#F7F9FF' : ''}">
    <div style="position:relative">${tileIc(ic, c, bg, 42)}${unread ? '<i style="position:absolute;top:-2px;right:-2px;width:10px;height:10px;border-radius:50%;background:#0050FF;border:2px solid #fff"></i>' : ''}</div>
    <div style="flex:1;min-width:0"><div class="row between gap8"><span class="f14 w8">${t}</span><span class="f11 w6 muted2" style="flex:none">${time}</span></div><div class="f13 w5" style="color:#4A5163;margin-top:3px;line-height:1.42">${s}</div>${extra}</div></div>`;
  const pthumb = (p) => `<div class="row gap10" style="margin-top:10px;padding:8px;border-radius:14px;background:#fff;border:1px solid #E6E9F0"><div style="width:44px;height:48px;border-radius:10px;background:${p.tint};display:flex;align-items:flex-end;justify-content:center">${packshot(p, 44)}</div><div style="flex:1;min-width:0"><div class="f12 w7 ellipsis">${p.name}</div><div class="row gap6" style="margin-top:3px"><span class="w8 f13">₹449</span><span class="strike f11">₹549</span></div></div><span class="f12 w8 blue" style="padding-right:4px">ADD</span></div>`;
  return `${page('Notifications', { right: '<span class="f13 w8 blue" style="padding-right:6px">Mark all read</span>' })}
  <div class="row gap8 px16" style="margin:2px 0 12px">${[['All', true], ['Orders', false], ['Offers', false], ['Skin', false]].map(([t, on]) => `<span class="chip ${on ? 'on' : ''}">${t}${t === 'All' ? ' · 3' : ''}</span>`).join('')}</div>
  <div style="background:#fff;border-top:1px solid #E6E9F0">
    <div class="px16 f11 w8 muted" style="letter-spacing:.07em;padding-top:12px">TODAY</div>
    ${n('bike', '#0050FF', '#E9F0FF', 'Your order is on the way', 'Kiran picked up order #GV2856 from Lakshmi Beauty Store. Arriving in 9 mins.', '2m', true, `<div class="row gap6" style="margin-top:8px"><span class="row gap4 f12 w8" style="height:30px;padding:0 12px;border-radius:10px;background:#0050FF;color:#fff">${icon('map-pin', 13, '#fff', 2.4)}Track order</span></div>`)}
    ${n('trending-down', '#0E9F6E', '#E7F8F0', 'Price drop on your wishlist', 'Clarity Pop Niacinamide Serum is now ₹100 cheaper.', '1h', true, pthumb(P.niacin))}
    ${n('scan-face', '#5B3DF5', '#EFEBFF', 'Day 14 — time for a re-scan', 'See how your hydration changed since your routine started. Takes 30 seconds.', '9:00 AM', true)}
    <div class="px16 f11 w8 muted" style="letter-spacing:.07em;padding-top:14px;border-top:1px solid #F0F2F6">EARLIER</div>
    ${n('gift', '#E8430F', '#FFF1E6', 'Priya used your invite 🎉', '₹50 Glow Cash added to your wallet.', 'Yesterday', false)}
    ${n('package-check', '#3A4152', '#F1F3F8', 'Delivered in 13 minutes', 'Order #GV2841 · 3 items. How did your new SPF feel?', '26 Nov', false)}
    ${n('zap', '#B7791F', '#FFF6E5', 'Lightning deal ends at midnight', 'Sheet masks at ₹99 — only a few left near Benz Circle.', '25 Nov', false)}
  </div>${homeInd()}`;
}

/* -------------------------------------------------------- 128 settings */
function settings() {
  const t = (on) => `<span class="toggle ${on ? 'on' : ''}"></span>`;
  return `${page('Settings')}
  <div style="margin-top:4px"></div>
  ${group([{ ic: 'package', t: 'Order updates', s: 'Push + WhatsApp', right: t(true) }, { ic: 'badge-percent', t: 'Offers & price drops', s: 'Max 1 a day, never after 9 PM', right: t(true) }, { ic: 'scan-face', t: 'Scan reminders', s: 'Every 14 days', right: t(true) }, { ic: 'message-circle', t: 'WhatsApp updates', s: '+91 98480 12345', right: t(false), c: '#128C4A', bg: '#E5F7EC' }], { title: 'NOTIFICATIONS' })}
  <div style="height:14px"></div>
  ${group([{ ic: 'languages', t: 'App language', right: `<span class="row gap4 f13 w7 muted">English${icon('chevron-right', 18, '#9AA1B2', 2.2)}</span>` }, { ic: 'moon', t: 'Dark mode', right: `<span class="row gap4 f13 w7 muted">System${icon('chevron-right', 18, '#9AA1B2', 2.2)}</span>` }, { ic: 'ruler', t: 'Show prices with', right: `<span class="row gap4 f13 w7 muted">MRP + offer${icon('chevron-right', 18, '#9AA1B2', 2.2)}</span>` }], { title: 'APP' })}
  <div style="height:14px"></div>
  ${group([{ ic: 'camera', t: 'Camera', s: 'Used only for Glow Scan', right: tag('ALLOWED', '#0E9F6E', '#E7F8F0') }, { ic: 'map-pin', t: 'Location', s: 'For delivery time & stores', right: tag('WHILE USING', '#0E9F6E', '#E7F8F0') }, { ic: 'image', t: 'Photos', s: 'For review photos', right: tag('ASK', '#6B7385', '#F1F3F8') }], { title: 'PERMISSIONS' })}
  <div class="f11 w6 muted2" style="text-align:center;margin-top:18px">Manage permissions anytime in phone Settings</div>
  ${homeInd()}`;
}

/* -------------------------------------------------------- 129 privacy */
function privacy() {
  return `${page('Privacy & data')}
  <div style="margin:4px 16px 0;border-radius:22px;padding:16px;background:linear-gradient(140deg,#0A2B9C,#0050FF);color:#fff;position:relative;overflow:hidden">
    <div style="position:absolute;right:-40px;top:-50px;width:180px;height:180px;border-radius:50%;background:#7FD4FF;filter:blur(60px);opacity:.45"></div>
    <div class="row gap12" style="position:relative">${`<span class="glass" style="width:46px;height:46px;border-radius:15px;display:flex;align-items:center;justify-content:center">${icon('shield-check', 24, '#fff', 2)}</span>`}
    <div style="flex:1"><div class="w8 f16">Your face stays yours.</div><div class="f12 w5" style="opacity:.85;margin-top:3px;line-height:1.4">Scans are analysed on your phone. Photos are saved only if you save a report — and you can delete them anytime.</div></div></div>
  </div>
  ${secLabel('SCAN PHOTOS')}
  <div style="margin:0 16px;background:#fff;border-radius:20px;border:1px solid #E6E9F0;padding:14px">
    <div class="row gap12">${tileIc('images', '#5B3DF5', '#EFEBFF', 38)}<div style="flex:1"><div class="f14 w7">6 scan photos saved</div><div class="f12 muted w5" style="margin-top:2px">Encrypted · Mumbai region · 18.4 MB</div></div></div>
    <div class="row gap6" style="margin-top:12px">${['m-smile', 'w-white', 'w-white', 'w-white', 'w-white'].slice(1).map((p, i) => `<img src="${photo('w-white')}" style="width:56px;height:56px;border-radius:12px;object-fit:cover;object-position:50% ${20 + i * 3}%;filter:blur(${i ? 3 : 0}px) saturate(.9)">`).join('')}<div style="width:56px;height:56px;border-radius:12px;background:#F1F3F8;display:flex;align-items:center;justify-content:center" class="f13 w8 muted">+2</div></div>
    <div class="row between" style="margin-top:14px;padding-top:12px;border-top:1px solid #F0F2F6"><div><div class="f13 w7">Save future scan photos</div><div class="f11 muted w5">Needed for 14-day comparisons</div></div><span class="toggle on"></span></div>
  </div>
  ${secLabel('YOUR DATA')}
  ${group([{ ic: 'download', t: 'Download my data', s: 'Orders, reports & profile as a ZIP' }, { ic: 'trash-2', t: 'Delete all scan photos', s: 'Reports keep scores, photos go', c: '#E5484D', bg: '#FDEDEE' }, { ic: 'file-text', t: 'Privacy policy', s: 'Updated 12 Nov 2026' }, { ic: 'user-x', t: 'Delete account', red: true, c: '#E5484D', bg: '#FDEDEE' }])}
  <div class="px16 f11 w5 muted" style="margin-top:14px;line-height:1.5;text-align:center">Glow Scan gives cosmetic insights, not medical advice. We never sell your data or share photos with brands.</div>
  ${homeInd()}`;
}

/* -------------------------------------------------------- 130 glow pass */
function glowPass() {
  const perk = (ic, t, s) => `<div class="row gap12" style="padding:12px 0">${`<span class="glass" style="width:40px;height:40px;border-radius:13px;display:flex;align-items:center;justify-content:center;flex:none">${icon(ic, 19, '#FFE15A', 2.2)}</span>`}<div style="flex:1"><div class="f14 w8">${t}</div><div class="f12 w5" style="opacity:.72;margin-top:2px">${s}</div></div>${icon('check', 18, '#7FD4FF', 3)}</div>`;
  return `<div style="position:absolute;inset:0;background:linear-gradient(170deg,#050B22 0%,#0A1E5C 45%,#0040E6 100%);overflow:hidden">
    <div style="position:absolute;width:320px;height:320px;border-radius:50%;background:#3D7BFF;filter:blur(90px);opacity:.55;top:120px;right:-140px"></div>
    <div style="position:absolute;width:240px;height:240px;border-radius:50%;background:#FFE15A;filter:blur(100px);opacity:.18;top:-60px;left:-60px"></div></div>
  <div style="position:relative;color:#fff">
    ${statusBar(true)}${L.topBar('', { light: true, close: true })}
    <div class="col" style="align-items:center;margin-top:-6px">
      <div style="position:relative;width:250px;height:150px;border-radius:22px;padding:16px;background:linear-gradient(135deg,rgba(255,255,255,.22),rgba(255,255,255,.06));border:1px solid rgba(255,255,255,.35);backdrop-filter:blur(20px);transform:rotate(-4deg);box-shadow:0 30px 50px -20px rgba(0,0,0,.6)">
        <div class="row between">${wordmark(20, '#fff', '#FFE15A')}<span class="row gap4 f11 w8" style="color:#FFE15A;letter-spacing:.08em">${icon('crown', 13, '#FFE15A', 2.4)}PASS</span></div>
        <div style="position:absolute;right:14px;bottom:12px">${blob(58, 'happy')}</div>
        <div style="position:absolute;left:16px;bottom:14px"><div class="f11 w6" style="opacity:.7">Member</div><div class="w8 f15">Sravani Reddy</div></div>
      </div>
      <div style="font-family:var(--f-display);font-weight:700;font-size:30px;letter-spacing:-.04em;margin-top:26px;text-align:center;line-height:1.05">Glow Pass</div>
      <div class="f14 w5" style="opacity:.8;margin-top:6px;text-align:center">Members saved <b style="color:#FFE15A">₹312 a month</b> on average</div>
    </div>
    <div style="margin:16px 20px 0">
      ${perk('bike', 'Free delivery, always', 'Express and Standard · no minimum')}
      ${perk('badge-percent', 'Extra 5% off', 'On top of every deal, every day')}
      ${perk('zap', 'Priority Express', 'Your orders get packed first')}
      ${perk('chart-line', 'Monthly progress report', 'A deeper look at your 4 skin markers')}
    </div>
    <div class="row gap10" style="margin:10px 16px 0">
      <div style="flex:1;border-radius:18px;padding:14px;border:1.5px solid rgba(255,255,255,.25);background:rgba(255,255,255,.06)"><div class="f12 w7" style="opacity:.75">Monthly</div><div class="w8 f20 tnum" style="margin-top:4px">₹99<span class="f12 w6" style="opacity:.7">/mo</span></div></div>
      <div style="flex:1;border-radius:18px;padding:14px;border:2px solid #FFE15A;background:rgba(255,225,90,.1);position:relative"><span class="pill" style="position:absolute;top:-10px;right:10px;background:#FFE15A;color:#2A1A00">SAVE 33%</span><div class="f12 w7" style="opacity:.85">Yearly</div><div class="w8 f20 tnum" style="margin-top:4px">₹799<span class="f12 w6" style="opacity:.7">/yr</span></div><div class="f11 w6" style="opacity:.7;margin-top:1px">₹67 a month</div></div>
    </div>
  </div>
  <div style="position:absolute;left:16px;right:16px;bottom:34px">
    <div class="btn" style="background:#FFE15A;color:#2A1A00;box-shadow:0 14px 30px -10px rgba(255,225,90,.55)">Join for ₹799/year</div>
    <div class="f11 w6" style="text-align:center;color:rgba(255,255,255,.6);margin-top:10px">Cancel anytime · Auto-renews · Terms apply</div>
  </div>${homeInd(true)}`;
}

/* -------------------------------------------------------- 131 beauty protect */
function beautyProtect() {
  const step = (n, t, s) => `<div class="row gap12" style="align-items:flex-start"><span style="width:28px;height:28px;border-radius:50%;background:#0E9F6E;color:#fff;font-weight:800;font-size:13px;display:flex;align-items:center;justify-content:center;flex:none">${n}</span><div style="flex:1;padding-bottom:14px"><div class="f14 w8">${t}</div><div class="f12 w5 muted" style="margin-top:2px;line-height:1.4">${s}</div></div></div>`;
  return `<div style="position:relative;padding-bottom:18px">
    <div style="position:absolute;inset:0;background:linear-gradient(170deg,#DDF6EA 0%,#F5F7FB 100%)"></div>
    <div style="position:relative">${statusBar()}${L.topBar('Beauty Protect', { backBg: true, actions: ['share-2'], actBg: true })}
      <div class="px16 row gap14" style="margin-top:6px;gap:14px">
        <div style="width:76px;height:84px;flex:none;position:relative"><svg width="76" height="84" viewBox="0 0 76 84"><defs><linearGradient id="bpg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3DD69A"/><stop offset="1" stop-color="#0A8A5E"/></linearGradient></defs><path d="M38 3 70 14v26c0 20-14 34-32 41C20 74 6 60 6 40V14z" fill="url(#bpg)"/><path d="M38 3 70 14v26c0 20-14 34-32 41" fill="#fff" opacity=".12"/><path d="M25 42l9 9 17-19" stroke="#fff" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg></div>
        <div style="flex:1"><div class="f11 w8" style="color:#0A7A52;letter-spacing:.08em">14-DAY SKIN SATISFACTION GUARANTEE</div>
          <div class="w8" style="font-size:22px;letter-spacing:-.035em;line-height:1.1;margin-top:5px">Didn't suit your skin? Get your money back.</div></div>
      </div></div></div>
  <div style="margin:4px 16px 0;background:#fff;border-radius:20px;border:1px solid #E6E9F0;padding:14px 16px">
    <div class="row between"><span class="w8 f15">Protected orders</span><span class="f12 w7 muted">2 active</span></div>
    ${[[P.niacin, '#GV2856', '13 days left', 92], [P.spf, '#GV2841', '9 days left', 64]].map(([p, id, d, w]) => `<div class="row gap10" style="margin-top:12px"><div style="width:44px;height:48px;border-radius:12px;background:${p.tint};display:flex;align-items:flex-end;justify-content:center">${packshot(p, 44)}</div><div style="flex:1;min-width:0"><div class="f13 w7 ellipsis">${p.name}</div><div class="row gap6" style="margin-top:5px"><div class="progress" style="flex:1;height:5px"><i style="width:${w}%;background:linear-gradient(90deg,#0E9F6E,#3DD69A)"></i></div><span class="f11 w7" style="color:#0A7A52;flex:none">${d}</span></div></div></div>`).join('')}
  </div>
  <div style="margin:12px 16px 0;background:#fff;border-radius:20px;border:1px solid #E6E9F0;padding:16px 16px 4px">
    <div class="w8 f15" style="margin-bottom:12px">How it works</div>
    ${step(1, 'Buy a product we recommended', 'Matched from your Glow Scan · marked with the shield')}
    ${step(2, 'Use it for at least 3 days', 'Patch-test first; follow the routine card')}
    ${step(3, 'Not happy? Claim within 14 days', 'Share a photo — refund to UPI or Glow Cash in 48 hrs')}
  </div>
  <div class="px16 row gap10" style="margin-top:12px">
    <div style="flex:1;background:#fff;border-radius:18px;border:1px solid #E6E9F0;padding:12px"><div class="row gap6 f12 w8 green">${icon('circle-check', 15, '#0E9F6E', 2.4)}Covered</div><div class="f11 w5 muted" style="margin-top:6px;line-height:1.5">Skincare matched by scan · Up to ₹1,000 per order · 1 claim/product</div></div>
    <div style="flex:1;background:#fff;border-radius:18px;border:1px solid #E6E9F0;padding:12px"><div class="row gap6 f12 w8 red">${icon('circle-x', 15, '#E5484D', 2.4)}Not covered</div><div class="f11 w5 muted" style="margin-top:6px;line-height:1.5">Makeup shades · Devices · Products bought without a scan</div></div>
  </div>
  <div class="px16 f12 w7 blue" style="text-align:center;margin-top:14px">Read full terms</div>
  ${bottomCta('<div class="btn btn-primary">Start a claim</div>')}`;
}

/* -------------------------------------------------------- 132 help */
function help() {
  const acc = (q, a, open) => `<div style="padding:14px 16px;border-top:1px solid #F0F2F6"><div class="row between gap10"><span class="f14 w7" style="flex:1">${q}</span>${icon(open ? 'chevron-up' : 'chevron-down', 18, '#6B7385', 2.3)}</div>${open ? `<div class="f13 w5" style="color:#4A5163;margin-top:8px;line-height:1.5">${a}</div>` : ''}</div>`;
  return `${page('Help & support')}
  <div class="px16"><div class="input" style="height:50px">${icon('search', 19, '#6B7385', 2.2)}<span class="ph f14">Search "refund", "delivery time"…</span></div></div>
  <div style="margin:14px 16px 0;border-radius:20px;padding:14px;background:#fff;border:1px solid #E6E9F0" class="row gap12">
    <div style="position:relative">${avatar(photo('w-smile'), 46)}<i style="position:absolute;right:0;bottom:0;width:12px;height:12px;border-radius:50%;background:#0E9F6E;border:2px solid #fff"></i></div>
    <div style="flex:1"><div class="f14 w8">Ongoing order #GV2856</div><div class="f12 w5 muted" style="margin-top:2px">Arriving in 9 mins · need help with it?</div></div>
    <div class="btn btn-soft btn-sm">Get help</div>
  </div>
  <div class="px16" style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:14px">
    ${[['package', 'Orders &<br>delivery'], ['rotate-ccw', 'Returns &<br>refunds'], ['credit-card', 'Payments &<br>Glow Cash'], ['scan-face', 'Glow<br>Scan'], ['shield-check', 'Beauty<br>Protect'], ['user', 'Account &<br>privacy']].map(([i, t]) => `<div style="background:#fff;border-radius:18px;border:1px solid #E6E9F0;padding:12px">${tileIc(i, '#0050FF', '#E9F0FF', 32)}<div class="f12 w7" style="margin-top:8px;line-height:1.25">${t}</div></div>`).join('')}
  </div>
  <div class="px16 sec-title" style="margin-top:20px;font-size:16px">Popular questions</div>
  <div style="margin:10px 16px 0;background:#fff;border-radius:20px;border:1px solid #E6E9F0;overflow:hidden">
    ${acc('Is the Glow Scan a medical diagnosis?', 'No. It gives cosmetic insights on hydration, texture, tone & clarity from a photo. For skin conditions, please see a dermatologist.', true).replace('border-top:1px solid #F0F2F6', '')}
    ${acc('Why does delivery time change?')}
    ${acc('How do I return a product?')}
  </div>
  <div style="position:absolute;left:0;right:0;bottom:0;padding:14px 16px 34px;background:linear-gradient(180deg,rgba(245,247,251,0),#F5F7FB 30%)" class="row gap10">
    <div class="btn btn-ghost btn-md" style="flex:1;height:52px">${icon('phone', 18, '#151A25', 2.2)}Call us</div>
    <div class="btn" style="flex:1.5;height:52px;border-radius:15px;background:#25D366;color:#fff;font-size:15px">${icon('message-circle', 19, '#fff', 2.3)}Chat on WhatsApp</div>
  </div>${homeInd()}`;
}

/* -------------------------------------------------------- 133 about */
function about() {
  return `${statusBar()}${L.topBar('', { backBg: true })}
  <div class="px16" style="margin-top:2px">
    ${wordmark(40)}
    <div style="font-family:var(--f-display);font-weight:700;font-size:30px;letter-spacing:-.04em;line-height:1.06;margin-top:16px">Don't just buy beauty.<br><span class="serif" style="font-family:var(--f-serif);font-weight:400;font-size:36px;color:#0050FF">Understand</span> it.</div>
    <div class="f14 w5" style="color:#4A5163;margin-top:10px;line-height:1.55">Glowvai helps every Indian understand their skin before spending on it — then gets the right products to their door from stores nearby.</div>
  </div>
  <div style="margin:18px 16px 0;border-radius:22px;background:#fff;border:1px solid #E6E9F0;padding:6px 16px">
    ${[['scan-face', 'Scan', 'A 30-second selfie maps 4 skin markers'], ['sparkles', 'Match', 'Products picked for your skin, with reasons'], ['bike', 'Deliver', 'From partner stores near you, in minutes'], ['shield-check', 'Protect', '14-day Skin Satisfaction Guarantee']].map(([i, t, s], k) => `<div class="row gap12" style="padding:12px 0;${k ? 'border-top:1px solid #F0F2F6' : ''}">${tileIc(i, '#0050FF', '#E9F0FF', 38)}<div style="flex:1"><div class="f14 w8">${t}</div><div class="f12 w5 muted" style="margin-top:2px">${s}</div></div></div>`).join('')}
  </div>
  <div style="margin:12px 16px 0;border-radius:22px;overflow:hidden;position:relative;height:120px;background:linear-gradient(135deg,#0A2B9C,#0050FF)">
    <svg style="position:absolute;right:0;bottom:0" width="200" height="120" viewBox="0 0 200 120"><path d="M0 120 L0 92 L20 92 L20 70 L34 70 L34 84 L52 84 L52 52 L70 52 L70 76 L88 76 L88 40 L104 40 L104 64 L124 64 L124 80 L140 80 L140 58 L160 58 L160 86 L182 86 L182 72 L200 72 L200 120z" fill="#fff" opacity=".12"/><path d="M0 120 Q 60 96 120 108 T 200 98 L200 120z" fill="#7FD4FF" opacity=".35"/></svg>
    <div style="position:absolute;left:16px;top:16px;color:#fff;width:200px"><div class="f11 w8" style="letter-spacing:.08em;opacity:.8">${icon('map-pin', 12, '#fff', 2.4)} BORN IN VIJAYAWADA</div><div class="w8 f18" style="margin-top:6px;line-height:1.2;letter-spacing:-.02em">Serving AP & Telangana, built for all of India.</div></div>
  </div>
  <div style="margin-top:14px">${group([{ ic: 'globe', t: 'glowvai.in', s: 'Terms · Privacy · Returns policy · v2.4.0' }])}</div>
  ${homeInd()}`;
}

/* -------------------------------------------------------- 134 logout sheet */
function logout() {
  return sheet(profileBody(), `
    <div class="col" style="align-items:center;text-align:center;padding-top:6px">
      ${blob(84, 'think')}
      <div class="w8 f20" style="margin-top:14px;letter-spacing:-.02em">Log out of Glowvai?</div>
      <div class="f13 w5 muted" style="margin-top:6px;line-height:1.5;max-width:290px">Your cart, scan reports and Glow Cash ₹120 stay safe. Just log in with +91 98480 12345 to pick up where you left off.</div>
    </div>
    <div class="col gap10" style="margin-top:22px">
      <div class="btn btn-primary">Stay logged in</div>
      <div class="btn" style="background:#FDEDEE;color:#E5484D">Log out</div>
    </div>`, { h: 400, x: false });
}

/* -------------------------------------------------------- 135 delete account */
function deleteAccount() {
  const li = (ic, t) => `<div class="row gap10" style="padding:9px 0">${icon(ic, 18, '#E5484D', 2.2)}<span class="f13 w6" style="color:#3A4152;flex:1">${t}</span></div>`;
  return `${page('Delete account')}
  <div class="px16">
    <div class="row gap12" style="margin-top:4px;align-items:flex-start">
      <div style="width:56px;height:56px;border-radius:18px;background:#FDEDEE;display:flex;align-items:center;justify-content:center;flex:none">${icon('user-x', 26, '#E5484D', 2.1)}</div>
      <div><div class="w8 f20" style="letter-spacing:-.025em;line-height:1.2">We'll be sad to see you go, Sravani</div><div class="f13 w5 muted" style="margin-top:4px">This can't be undone after 14 days.</div></div>
    </div>
    <div style="margin-top:16px;background:#fff;border-radius:20px;border:1px solid #E6E9F0;padding:6px 16px">
      <div class="f11 w8 muted" style="letter-spacing:.07em;padding:8px 0 2px">YOU WILL LOSE</div>
      ${li('wallet', '₹120 Glow Cash (non-refundable)')}${li('scan-face', '6 scan reports & your 14-day progress')}${li('shield-check', 'Beauty Protect on 2 active orders')}${li('receipt', 'Order history & invoices')}
    </div>
    <div class="row gap10" style="margin-top:12px;padding:12px 14px;border-radius:16px;background:#FFF6E5">${icon('clock', 18, '#B7791F', 2.3)}<span class="f12 w6" style="color:#7A4E0A;line-height:1.45;flex:1">14-day cooling-off: log in anytime before <b>14 Dec</b> to cancel the deletion.</span></div>
    <div style="margin-top:18px"><div class="label">Type DELETE to confirm</div><div class="input focus" style="border-color:#E5484D;box-shadow:0 0 0 4px rgba(229,72,77,.1)"><span class="w8" style="letter-spacing:.12em">DELET</span><span style="width:2px;height:22px;background:#E5484D;margin-left:-8px"></span></div></div>
    <div class="row gap8" style="margin-top:12px">${['Too many notifications', 'Moving out of area', 'Other'].map((t, i) => `<span class="chip ${i === 1 ? 'on-blue' : ''}" style="font-size:12px;height:32px;padding:0 11px">${t}</span>`).join('')}</div>
  </div>
  <div style="position:absolute;left:16px;right:16px;bottom:34px" class="col gap10">
    <div class="btn btn-disabled">Delete my account</div>
    <div class="btn" style="background:transparent;color:#0050FF;height:40px;font-size:15px">Keep my account</div>
  </div>${homeInd()}`;
}

/* -------------------------------------------------------- 136 payments */
function payments() {
  const upiLogo = (t, c1, c2) => `<span style="width:40px;height:40px;border-radius:12px;background:linear-gradient(135deg,${c1},${c2});display:flex;align-items:center;justify-content:center;color:#fff;font-weight:800;font-size:13px;flex:none">${t}</span>`;
  const row = (logo, t, s, right) => `<div class="list-row" style="padding:13px 14px">${logo}<div style="flex:1;min-width:0"><div class="f14 w7">${t}</div><div class="f12 muted w5" style="margin-top:2px">${s}</div></div>${right}</div>`;
  return `${page('Payments & UPI')}
  <div style="margin:4px 16px 0;height:176px;border-radius:24px;padding:18px;color:#fff;position:relative;overflow:hidden;background:linear-gradient(135deg,#0B1A4A 0%,#0050FF 100%);box-shadow:0 20px 36px -18px rgba(0,50,200,.7)">
    <div style="position:absolute;right:-50px;top:-60px;width:200px;height:200px;border-radius:50%;background:#7FD4FF;filter:blur(60px);opacity:.4"></div>
    <div class="row between" style="position:relative"><span class="f12 w7" style="opacity:.8">HDFC Bank · Credit</span><svg width="40" height="26" viewBox="0 0 40 26"><circle cx="14" cy="13" r="12" fill="#EB001B" opacity=".9"/><circle cx="26" cy="13" r="12" fill="#F79E1B" opacity=".9"/></svg></div>
    <div style="position:relative;margin-top:16px;width:42px;height:30px;border-radius:7px;background:linear-gradient(135deg,#F3D98B,#C9A34B)"></div>
    <div class="w7 tnum" style="position:relative;font-size:19px;letter-spacing:.14em;margin-top:16px">•••• •••• •••• 4821</div>
    <div class="row between f12 w6" style="position:relative;margin-top:8px;opacity:.85"><span>SRAVANI REDDY</span><span>09/29</span></div>
  </div>
  ${secLabel('UPI')}
  <div style="margin:0 16px;background:#fff;border-radius:20px;border:1px solid #E6E9F0">
    ${row(upiLogo('G', '#4285F4', '#34A853'), 'Google Pay', 'sravani.reddy@okhdfc', tag('PREFERRED', '#0050FF', '#E9F0FF'))}
    ${row(upiLogo('Pe', '#5F259F', '#7B3FC4'), 'PhonePe', 'sravani@ybl', icon('ellipsis-vertical', 18, '#9AA1B2', 2))}
    ${row(`<span style="width:40px;height:40px;border-radius:12px;border:1.5px dashed #B9CFFF;display:flex;align-items:center;justify-content:center">${icon('plus', 18, '#0050FF', 2.6)}</span>`, '<span class="blue">Add UPI ID</span>', 'Pay with any UPI app', '')}
  </div>
  ${secLabel('CARDS & MORE')}
  <div style="margin:0 16px;background:#fff;border-radius:20px;border:1px solid #E6E9F0">
    ${row(upiLogo('VISA', '#1A1F71', '#2B3A9C').replace('font-size:13px', 'font-size:10px'), 'SBI Debit card', '•••• 0917 · expires 03/28', icon('ellipsis-vertical', 18, '#9AA1B2', 2))}
    ${row(`<span style="width:40px;height:40px;border-radius:12px;background:#E7F8F0;display:flex;align-items:center;justify-content:center">${icon('banknote', 20, '#0E9F6E', 2.2)}</span>`, 'Cash / UPI on delivery', 'Available on orders under ₹2,000', `<span class="toggle on"></span>`)}
  </div>
  <div class="row gap8 center f11 w6 muted" style="margin-top:16px">${icon('lock', 13, '#6B7385', 2.3)}Cards are tokenised as per RBI rules. We never store your CVV.</div>
  ${bottomCta(`<div class="btn btn-ghost">${icon('plus', 19, '#151A25', 2.6)}Add a new card</div>`)}`;
}

module.exports = [
  { id: '120', slug: 'profile-account', title: 'Profile — Account', html: profileBody(), long: false },
  { id: '121', slug: 'profile-edit', title: 'Profile — Edit profile', html: editProfile() },
  { id: '122', slug: 'profile-saved-addresses', title: 'Profile — Saved addresses', html: addresses() },
  { id: '123', slug: 'profile-glow-cash-wallet', title: 'Profile — Glow Cash wallet', html: wallet() },
  { id: '124', slug: 'profile-refer-earn', title: 'Profile — Refer & earn', html: refer() },
  { id: '125', slug: 'profile-campus-ambassador', title: 'Profile — Campus ambassador', html: campus() },
  { id: '126', slug: 'profile-auto-partner', title: 'Profile — Auto partner program', html: autoDriver() },
  { id: '127', slug: 'profile-notifications-inbox', title: 'Profile — Notifications inbox', html: notifications() },
  { id: '128', slug: 'profile-settings', title: 'Profile — Settings', html: settings() },
  { id: '129', slug: 'profile-privacy-data', title: 'Profile — Privacy & data', html: privacy() },
  { id: '130', slug: 'profile-glow-pass', title: 'Profile — Glow Pass membership', html: glowPass(), bg: '#050B22' },
  { id: '131', slug: 'profile-beauty-protect', title: 'Profile — Beauty Protect', html: beautyProtect() },
  { id: '132', slug: 'profile-help-center', title: 'Profile — Help center', html: help() },
  { id: '133', slug: 'profile-about', title: 'Profile — About Glowvai', html: about() },
  { id: '134', slug: 'profile-logout-sheet', title: 'Profile — Log out sheet', html: logout() },
  { id: '135', slug: 'profile-delete-account', title: 'Profile — Delete account', html: deleteAccount() },
  { id: '136', slug: 'profile-payments-upi', title: 'Profile — Payments & UPI', html: payments() },
];
