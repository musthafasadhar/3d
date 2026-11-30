// AI Skin Scan flow — 070–089
const L = require('../lib');
const { icon, statusBar, homeInd, topBar, blob, packshot, productCard, P, photo, avatar, sheet, rupee, wordmark } = L;

/* ------------------------------------------------------------ local kit */
const M = {
  hydration: { name: 'Hydration', c: '#3D7BFF', bg: '#E9F0FF', ic: 'droplet' },
  texture: { name: 'Texture', c: '#7B5CFF', bg: '#F0ECFF', ic: 'waves' },
  tone: { name: 'Tone', c: '#F08A24', bg: '#FFF1E2', ic: 'sun' },
  clarity: { name: 'Clarity', c: '#12A594', bg: '#E2F6F3', ic: 'sparkles' },
};

const css = `
.scan-bg{position:absolute;inset:0;background:linear-gradient(170deg,#0A2B9C 0%,#0050FF 48%,#3A86FF 100%);overflow:hidden}
.orb{position:absolute;border-radius:50%;filter:blur(70px)}
.cta-dock{position:absolute;left:0;right:0;bottom:0;padding:14px 16px 40px;z-index:40}
.cta-dock.fade{background:linear-gradient(180deg,rgba(245,247,251,0) 0%,#F5F7FB 26%)}
.cta-dock.white{background:#fff;border-top:1px solid #EDF0F5}
.mk-ic{width:34px;height:34px;border-radius:11px;display:flex;align-items:center;justify-content:center;flex:none}
.bar{height:8px;border-radius:4px;background:#EEF1F6;overflow:hidden}
.bar i{display:block;height:100%;border-radius:4px}
.gchip{display:inline-flex;align-items:center;gap:6px;height:32px;padding:0 12px;border-radius:999px;font-size:12px;font-weight:700;color:#fff;background:rgba(15,22,40,.42);border:1px solid rgba(255,255,255,.22);backdrop-filter:blur(16px) saturate(140%)}
.gchip .ok{width:16px;height:16px;border-radius:50%;background:#2BD38A;display:flex;align-items:center;justify-content:center}
.soft-card{background:#fff;border-radius:22px;border:1px solid #E9ECF3}
.seg{display:flex;padding:4px;border-radius:14px;background:#EEF1F6}
.seg > span{flex:1;height:36px;border-radius:11px;display:flex;align-items:center;justify-content:center;gap:6px;font-size:13.5px;font-weight:700;color:#6B7385}
.seg > span.on{background:#fff;color:#151A25;box-shadow:0 2px 6px rgba(16,24,40,.08)}
.bubble{max-width:268px;padding:11px 14px;border-radius:18px;font-size:13.5px;line-height:1.45;font-weight:500}
.bubble.ai{background:#fff;border:1px solid #E9ECF3;border-top-left-radius:6px;color:#151A25}
.bubble.me{background:linear-gradient(180deg,#1A63FF,#0050FF);color:#fff;border-top-right-radius:6px;margin-left:auto}
`;

function dock(inner, kind = 'fade') {
  return `<div class="cta-dock ${kind}">${inner}</div>${homeInd()}`;
}
function primary(label, ic) {
  return `<div class="btn btn-primary">${ic ? icon(ic, 20, '#fff', 2.3) : ''}${label}</div>`;
}
function ring(score, size = 150, sw = 12, o = {}) {
  const r = (size - sw) / 2, c = 2 * Math.PI * r, d = c * (score / 100);
  const id = 'rg' + Math.random().toString(36).slice(2, 7);
  return `<svg width="${size}" height="${size}" viewBox="0 0 ${size} ${size}" style="display:block">
    <defs><linearGradient id="${id}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="${o.c1 || '#7FD4FF'}"/><stop offset=".55" stop-color="${o.c2 || '#3D7BFF'}"/><stop offset="1" stop-color="${o.c3 || '#0050FF'}"/></linearGradient></defs>
    <circle cx="${size / 2}" cy="${size / 2}" r="${r}" fill="none" stroke="${o.track || '#E6ECF8'}" stroke-width="${sw}"/>
    <circle cx="${size / 2}" cy="${size / 2}" r="${r}" fill="none" stroke="url(#${id})" stroke-width="${sw}" stroke-linecap="round" stroke-dasharray="${d} ${c}" transform="rotate(-90 ${size / 2} ${size / 2})"/>
  </svg>`;
}
function markerRow(key, score, desc, delta) {
  const m = M[key];
  return `<div class="row gap12" style="padding:13px 0">
    <span class="mk-ic" style="background:${m.bg}">${icon(m.ic, 17, m.c, 2.3)}</span>
    <div style="flex:1;min-width:0">
      <div class="row between"><span class="w8 f14">${m.name}</span><span class="row gap6"><span class="w8 f15 tnum">${score}</span><span class="f11 w8 tnum" style="color:${delta >= 0 ? '#0E9F6E' : '#E5484D'}">${delta >= 0 ? '+' : ''}${delta}</span></span></div>
      <div class="bar" style="margin-top:7px"><i style="width:${score}%;background:linear-gradient(90deg,${L.shade(m.c, 40)},${m.c})"></i></div>
      <div class="f12 muted w5" style="margin-top:6px">${desc}</div>
    </div></div>`;
}
// full-bleed "camera feed" photo, face centred around y≈330
function feed(o = {}) {
  return `<img src="${photo('w-denim')}" style="position:absolute;left:${o.left ?? -172}px;top:${o.top ?? -10}px;height:${o.h || 1120}px;width:auto;${o.filter ? `filter:${o.filter}` : ''}">`;
}
// dim everything outside the face oval
function ovalMask(o = {}) {
  const cx = 195, cy = o.cy || 330, rx = o.rx || 128, ry = o.ry || 168;
  return `<svg width="390" height="844" style="position:absolute;inset:0;z-index:3">
    <defs><mask id="om"><rect width="390" height="844" fill="#fff"/><ellipse cx="${cx}" cy="${cy}" rx="${rx}" ry="${ry}" fill="#000"/></mask></defs>
    <rect width="390" height="844" fill="${o.dim || 'rgba(6,14,40,.62)'}" mask="url(#om)"/>
    <ellipse cx="${cx}" cy="${cy}" rx="${rx}" ry="${ry}" fill="none" stroke="${o.stroke || 'rgba(255,255,255,.9)'}" stroke-width="${o.sw || 2.5}" ${o.dash ? 'stroke-dasharray="6 8" stroke-linecap="round"' : ''}/>
    ${o.extra || ''}
  </svg>`;
}
function camTop(o = {}) {
  return `<div style="position:absolute;left:0;right:0;top:0;z-index:10">${statusBar(true)}
    <div class="row between px16" style="margin-top:4px">
      <div class="iconbtn" style="background:rgba(15,22,40,.4);border:1px solid rgba(255,255,255,.2);backdrop-filter:blur(14px)">${icon('x', 22, '#fff', 2.3)}</div>
      <div class="gchip" style="height:36px">${icon('lock', 14, '#fff', 2.3)}On-device · nothing uploaded</div>
      <div class="iconbtn" style="background:rgba(15,22,40,.4);border:1px solid rgba(255,255,255,.2);backdrop-filter:blur(14px)">${icon(o.flash ? 'zap' : 'refresh-ccw', 20, '#fff', 2.2)}</div>
    </div></div>`;
}
function camBottom(inner) {
  return `<div style="position:absolute;left:0;right:0;bottom:0;z-index:10;padding:0 16px 40px">${inner}</div>${homeInd(true)}`;
}
function shutter(o = {}) {
  return `<div class="row between" style="margin-top:18px;padding:0 18px">
    <div style="width:46px;height:46px;border-radius:14px;overflow:hidden;border:2px solid rgba(255,255,255,.7)"><img src="${photo('w-denim')}" style="width:100%;height:100%;object-fit:cover;object-position:50% 25%"></div>
    <div style="width:78px;height:78px;border-radius:50%;border:4px solid ${o.ring || '#fff'};display:flex;align-items:center;justify-content:center"><div style="width:62px;height:62px;border-radius:50%;background:${o.fill || '#fff'};display:flex;align-items:center;justify-content:center">${o.inner || ''}</div></div>
    <div class="col center" style="width:46px;height:46px;border-radius:14px;background:rgba(15,22,40,.4);border:1px solid rgba(255,255,255,.2)">${icon('circle-help', 20, '#fff', 2.2)}</div>
  </div>`;
}
const meshDots = (cy = 330) => {
  const pts = [];
  for (let i = 0; i < 70; i++) {
    const a = (i * 137.5) * Math.PI / 180, rr = Math.sqrt(i / 70);
    pts.push([195 + Math.cos(a) * rr * 98, cy + 6 + Math.sin(a) * rr * 132]);
  }
  return pts.map(([x, y], i) => `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${i % 5 === 0 ? 2 : 1.3}" fill="#BFE6FF" opacity="${i % 3 === 0 ? .95 : .55}"/>`).join('') +
    pts.slice(0, 40).map(([x, y], i) => { const [x2, y2] = pts[(i * 7 + 3) % 40]; return Math.hypot(x - x2, y - y2) < 60 ? `<line x1="${x.toFixed(1)}" y1="${y.toFixed(1)}" x2="${x2.toFixed(1)}" y2="${y2.toFixed(1)}" stroke="#BFE6FF" stroke-width=".6" opacity=".35"/>` : ''; }).join('');
};

/* ------------------------------------------------------------- screens */

// 070 — intro
const s070 = `
<div style="position:absolute;left:0;right:0;top:0;height:470px;background:linear-gradient(170deg,#0A2B9C 0%,#0050FF 55%,#3A86FF 100%);overflow:hidden;border-radius:0 0 34px 34px">
  <div class="orb" style="width:300px;height:300px;background:#8FDCFF;opacity:.5;top:-120px;right:-90px"></div>
  <div class="orb" style="width:220px;height:220px;background:#0050FF;opacity:.7;bottom:-80px;left:-60px"></div>
</div>
<div style="position:relative;color:#fff">
  ${statusBar(true)}
  ${topBar('', { light: true, close: true, right: `<span class="glass row gap4" style="height:32px;padding:0 12px;border-radius:999px;font-size:12px;font-weight:700;color:#fff">${icon('history', 14, '#fff', 2.3)}My scans</span>` })}
  <div class="px16" style="margin-top:4px">
    <div class="row between" style="align-items:flex-end">
      <div>
        <span class="glass row gap4" style="height:26px;padding:0 10px;border-radius:999px;font-size:10.5px;font-weight:800;letter-spacing:.06em;width:max-content">${icon('sparkles', 12, '#fff', 2.4)}FREE · 30 SECONDS</span>
        <div style="font-family:var(--f-display);font-weight:700;font-size:34px;line-height:1.02;letter-spacing:-.04em;margin-top:12px">Let's get to<br>know your <span style="font-family:var(--f-serif);font-style:italic;font-weight:400;font-size:40px">skin.</span></div>
      </div>
      <div style="margin-bottom:-6px">${blob(104, 'happy')}</div>
    </div>
    <div class="f14 w5" style="opacity:.86;margin-top:10px;line-height:1.45;max-width:320px">One selfie. Glow reads four markers and matches a routine to you — before you spend a rupee.</div>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:18px">
      ${[['hydration', 'How well skin holds water'], ['texture', 'Smoothness & pores'], ['tone', 'Evenness & spots'], ['clarity', 'Redness & calm']].map(([k, d]) => `<div class="glass" style="border-radius:18px;padding:12px;display:flex;gap:10px;align-items:center">
        <span style="width:34px;height:34px;border-radius:11px;background:rgba(255,255,255,.95);display:flex;align-items:center;justify-content:center;flex:none">${icon(M[k].ic, 17, M[k].c, 2.4)}</span>
        <div style="min-width:0"><div class="w8 f14">${M[k].name}</div><div class="f11 w5" style="opacity:.8;margin-top:1px">${d}</div></div></div>`).join('')}
    </div>
  </div>
</div>
<div class="px16" style="margin-top:18px">
  <div class="soft-card row gap12" style="padding:14px">
    <div style="position:relative;width:56px;height:56px;flex:none">${ring(68, 56, 6)}<span class="w8 f16 tnum" style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center">68</span></div>
    <div style="flex:1"><div class="f11 w8 muted" style="letter-spacing:.06em">LAST SCAN · 16 NOV</div><div class="w8 f15" style="margin-top:2px">Glow score 68 · Combination</div><div class="f12 w6" style="color:#0050FF;margin-top:2px">14 days later — time to check progress</div></div>
    ${icon('chevron-right', 20, '#9AA1B2', 2.4)}
  </div>
  <div class="soft-card" style="margin-top:12px;padding:14px">
    <div class="f11 w8 muted" style="letter-spacing:.06em">HOW IT WORKS</div>
    <div class="row" style="margin-top:12px;align-items:flex-start">
      ${[['scan-face', 'Take a selfie', '10 sec'], ['sparkles', 'Get 4 markers', 'on-device'], ['shopping-bag', 'Matched routine', 'from ₹199']].map(([i, a, b], k) => `<div class="col" style="flex:1;align-items:center;text-align:center;position:relative">${k ? '<span style="position:absolute;left:-14px;top:15px;width:28px;border-top:1.5px dashed #C9D6F5"></span>' : ''}<span style="width:36px;height:36px;border-radius:12px;background:#E9F0FF;display:flex;align-items:center;justify-content:center">${icon(i, 18, '#0050FF', 2.2)}</span><span class="f12 w8" style="margin-top:7px">${a}</span><span class="f11 muted w6">${b}</span></div>`).join('')}
    </div>
  </div>

</div>
${dock(`${primary('Start my scan', 'scan-face')}<div class="f11 muted w5" style="text-align:center;margin-top:10px">Cosmetic insights, not medical advice. For skin conditions, see a dermatologist.</div>`)}`;

// 071 — camera permission
const s071 = `
<div style="position:absolute;inset:0;background:linear-gradient(180deg,#EAF1FF 0%,#F5F7FB 60%)"></div>
<div style="position:relative">
  ${statusBar()}
  ${topBar('', {})}
  <div class="col" style="align-items:center;margin-top:18px">
    <div style="position:relative;width:250px;height:250px">
      <div style="position:absolute;inset:0;border-radius:50%;background:radial-gradient(circle,#CFE0FF 0%,rgba(207,224,255,0) 70%)"></div>
      <div style="position:absolute;left:45px;top:20px;width:160px;height:210px;border-radius:34px;background:#fff;box-shadow:0 30px 50px -20px rgba(0,60,200,.35);border:1px solid #E3EAF8;overflow:hidden">
        <div style="position:absolute;left:50%;top:10px;transform:translateX(-50%);width:44px;height:12px;border-radius:7px;background:#0b0d12"></div>
        <div style="position:absolute;left:30px;top:44px;width:100px;height:130px;border-radius:50%;border:2.5px dashed #0050FF;opacity:.6"></div>
        <div style="position:absolute;left:34px;top:58px">${blob(92, 'happy')}</div>
      </div>
      <div style="position:absolute;right:6px;top:36px;width:56px;height:56px;border-radius:18px;background:linear-gradient(135deg,#1A63FF,#0050FF);display:flex;align-items:center;justify-content:center;box-shadow:var(--sh-blue)">${icon('camera', 26, '#fff', 2.2)}</div>
      <div style="position:absolute;left:0;bottom:30px" class="glass-light row gap6"><span class="row gap6" style="padding:8px 12px;border-radius:14px;background:#fff;box-shadow:var(--sh-2);font-size:12px;font-weight:800">${icon('shield-check', 15, '#0E9F6E', 2.4)}Stays on device</span></div>
    </div>
    <div class="px16" style="text-align:center;margin-top:16px">
      <div style="font-family:var(--f-display);font-weight:700;font-size:28px;line-height:1.08;letter-spacing:-.035em">Glow needs your<br>camera for a moment</div>
      <div class="f14 muted w5" style="margin-top:10px;line-height:1.5;padding:0 18px">We only use the front camera while you scan. Your photo is analysed right here on your phone.</div>
    </div>
  </div>
  <div class="px16" style="margin-top:22px">
    <div class="soft-card" style="padding:4px 0">
      ${[['camera', 'Front camera only', 'Never in the background'], ['cpu', 'On-device analysis', 'Your face never leaves the phone'], ['trash-2', 'You stay in control', 'Delete scans anytime in Profile']].map(([i, a, b]) => `<div class="list-row" style="padding:12px 14px"><span class="mk-ic" style="background:#E9F0FF">${icon(i, 17, '#0050FF', 2.2)}</span><div style="flex:1"><div class="w7 f14">${a}</div><div class="f12 muted w5">${b}</div></div></div>`).join('')}
    </div>
  </div>
</div>
${dock(`${primary('Allow camera')}<div class="f14 w7" style="text-align:center;margin-top:14px;color:#3A4152">Not now</div>`)}`;

// 072 — prep checklist
function prepTile(t, d, art, done) {
  return `<div class="soft-card" style="padding:12px;position:relative;overflow:hidden">
    <div style="height:104px;border-radius:16px;background:${art.bg};position:relative;overflow:hidden;display:flex;align-items:center;justify-content:center">${art.html}</div>
    <div class="row between" style="margin-top:10px"><span class="w8 f14">${t}</span><span class="check ${done ? 'on' : ''}" style="width:20px;height:20px;border-radius:6px">${done ? icon('check', 13, '#fff', 3.2) : ''}</span></div>
    <div class="f11 muted w5" style="margin-top:3px;line-height:1.35">${d}</div></div>`;
}
const s072 = `
${statusBar()}
${topBar('Before you scan', { sub: 'Takes 10 seconds — better light, better results' })}
<div class="px16" style="margin-top:6px">
  <div class="row gap10" style="padding:12px 14px;border-radius:18px;background:#E9F0FF">
    <div style="flex:none">${blob(44, 'happy')}</div>
    <div class="f13 w6" style="color:#0A2B9C;line-height:1.4">Tip from Glow: stand facing a window in daylight. Ring lights make skin look smoother than it is.</div>
  </div>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:14px">
    ${prepTile('Soft, even light', 'Face a window. Avoid light from behind.', { bg: 'linear-gradient(160deg,#FFF4D6,#FFE2A8)', html: `<div style="position:absolute;left:14px;top:14px;width:58px;height:74px;border-radius:8px;background:#fff;border:3px solid #F3C66B;display:grid;grid-template-columns:1fr 1fr;gap:3px;padding:3px"><i style="background:#CFE9FF;border-radius:3px"></i><i style="background:#CFE9FF;border-radius:3px"></i><i style="background:#CFE9FF;border-radius:3px"></i><i style="background:#CFE9FF;border-radius:3px"></i></div><div style="position:absolute;right:12px;bottom:-4px">${blob(66, 'happy', { cheeks: true })}</div><div style="position:absolute;left:70px;top:30px;width:50px;height:46px;background:linear-gradient(90deg,rgba(255,236,170,.9),rgba(255,236,170,0));clip-path:polygon(0 0,100% 30%,100% 70%,0 100%)"></div>` }, true)}
    ${prepTile('Bare skin', 'No makeup or sunscreen tint.', { bg: 'linear-gradient(160deg,#FFE9EF,#FFD3DF)', html: `<div style="position:absolute;left:12px;top:22px">${packshot(P.compact, 58)}</div><span style="position:absolute;left:58px;top:18px;width:26px;height:26px;border-radius:50%;background:#E5484D;border:2.5px solid #fff;display:flex;align-items:center;justify-content:center">${icon('x', 14, '#fff', 3.2)}</span><div style="position:absolute;right:12px;bottom:-4px">${blob(62, 'happy')}</div>` }, true)}
    ${prepTile('Hair off your face', 'Clip or tie it back.', { bg: 'linear-gradient(160deg,#EFEAFF,#DCD2FF)', html: `<div style="position:relative">${blob(78, 'happy')}<div style="position:absolute;left:4px;top:-6px;width:70px;height:26px;border-radius:30px 30px 6px 6px;background:#5A3A22"></div><div style="position:absolute;right:-6px;top:-2px;width:18px;height:12px;border-radius:4px;background:#FF7FA3;transform:rotate(20deg)"></div></div>` }, false)}
    ${prepTile('Glasses off', 'Reflections hide your T-zone.', { bg: 'linear-gradient(160deg,#E2F6F3,#C7EEE7)', html: `<div style="position:relative">${blob(78, 'think')}<svg style="position:absolute;left:7px;top:22px;transform:rotate(-6deg)" width="64" height="26" viewBox="0 0 64 26"><circle cx="14" cy="13" r="10" fill="rgba(255,255,255,.5)" stroke="#151A25" stroke-width="2.4"/><circle cx="46" cy="13" r="10" fill="rgba(255,255,255,.5)" stroke="#151A25" stroke-width="2.4"/><path d="M24 12h12" stroke="#151A25" stroke-width="2.4"/></svg></div>` }, false)}
  </div>
  <div class="row gap10" style="margin-top:14px;padding:12px 14px;border-radius:16px;background:#fff;border:1px solid #E9ECF3">
    ${icon('smile', 20, '#0050FF', 2.2)}<span class="f13 w6" style="flex:1">Keep a relaxed, neutral expression</span><span class="toggle on"></span>
  </div>
</div>
${dock(`${primary("I'm ready")}`)}`;

// 073 — camera live
const s073 = `
<div style="position:absolute;inset:0;background:#0b0f1a">${feed()}</div>
${ovalMask({ extra: `<path d="M${195 - 128} 330 A128 168 0 0 1 195 162" fill="none" stroke="#2BD38A" stroke-width="4" stroke-linecap="round"/><path d="M195 162 A128 168 0 0 1 ${195 + 128} 330" fill="none" stroke="#2BD38A" stroke-width="4" stroke-linecap="round"/>` })}
${camTop()}
<div style="position:absolute;top:110px;left:0;right:0;z-index:6;display:flex;justify-content:center;gap:8px">
  <span class="gchip"><span class="ok">${icon('check', 11, '#fff', 3.4)}</span>Lighting</span>
  <span class="gchip"><span class="ok">${icon('check', 11, '#fff', 3.4)}</span>Centered</span>
  <span class="gchip"><span class="ok">${icon('check', 11, '#fff', 3.4)}</span>Neutral face</span>
</div>
${camBottom(`
  <div style="text-align:center;color:#fff">
    <div class="w8 f20" style="letter-spacing:-.02em">Perfect. Hold it right there.</div>
    <div class="f13 w5" style="opacity:.78;margin-top:4px">Auto-capturing when you're steady</div>
  </div>
  <div class="row center gap6" style="margin-top:14px">
    ${['Daylight', 'Indoor', 'Low light'].map((t, i) => `<span style="height:28px;padding:0 12px;border-radius:999px;display:inline-flex;align-items:center;font-size:11.5px;font-weight:700;${i === 0 ? 'background:#fff;color:#151A25' : 'color:rgba(255,255,255,.75);background:rgba(15,22,40,.35)'}">${t}</span>`).join('')}
  </div>
  ${shutter({ inner: icon('scan-face', 26, '#0050FF', 2.2) })}
`)}`;

// 074 — too dark
const s074 = `
<div style="position:absolute;inset:0;background:#05070d">${feed({ filter: 'brightness(.38) contrast(.9) saturate(.7)' })}</div>
${ovalMask({ stroke: '#FFB020', dash: true, sw: 3, dim: 'rgba(4,8,20,.66)' })}
${camTop({ flash: true })}
<div style="position:absolute;top:110px;left:0;right:0;z-index:6;display:flex;justify-content:center;gap:8px">
  <span class="gchip" style="background:rgba(255,176,32,.22);border-color:rgba(255,196,80,.5)">${icon('sun-dim', 14, '#FFC44D', 2.4)}Too dark</span>
  <span class="gchip"><span class="ok">${icon('check', 11, '#fff', 3.4)}</span>Centered</span>
  <span class="gchip"><span class="ok">${icon('check', 11, '#fff', 3.4)}</span>Neutral face</span>
</div>
${camBottom(`
  <div style="border-radius:22px;padding:14px;background:rgba(255,255,255,.96);display:flex;gap:12px;align-items:center;box-shadow:0 20px 40px -20px rgba(0,0,0,.6)">
    <div style="width:52px;height:52px;border-radius:16px;background:linear-gradient(135deg,#FFE7A8,#FFB020);display:flex;align-items:center;justify-content:center;flex:none">${icon('sun', 26, '#6B3B00', 2.3)}</div>
    <div style="flex:1"><div class="w8 f15">It's a little dark here</div><div class="f12 muted w5" style="margin-top:2px;line-height:1.4">Turn towards a window or switch on a white room light. Dim light hides texture and tone.</div></div>
  </div>
  <div class="row center gap8" style="margin-top:12px">
    <div class="row gap6" style="height:40px;padding:0 16px;border-radius:999px;background:rgba(15,22,40,.45);border:1px solid rgba(255,255,255,.22);color:#fff;font-size:13px;font-weight:700">${icon('zap', 15, '#FFE15A', 2.4)}Use screen light</div>
  </div>
  ${shutter({ ring: 'rgba(255,255,255,.4)', fill: 'rgba(255,255,255,.35)', inner: icon('scan-face', 26, 'rgba(255,255,255,.8)', 2.2) })}
`)}`;

// 075 — capturing
const C = 2 * Math.PI * 150;
const s075 = `
<div style="position:absolute;inset:0;background:#0b0f1a">${feed()}</div>
${ovalMask({ stroke: 'rgba(255,255,255,.35)', extra: `<g>${meshDots()}</g>
  <ellipse cx="195" cy="330" rx="140" ry="180" fill="none" stroke="rgba(255,255,255,.18)" stroke-width="6"/>
  <ellipse cx="195" cy="330" rx="140" ry="180" fill="none" stroke="url(#capg)" stroke-width="6" stroke-linecap="round" stroke-dasharray="${(C * 1.07 * .72).toFixed(0)} 2000" transform="rotate(-90 195 330)"/>
  <defs><linearGradient id="capg" x1="0" x2="1"><stop offset="0" stop-color="#7FD4FF"/><stop offset="1" stop-color="#3D7BFF"/></linearGradient></defs>` })}
${camTop()}
<div style="position:absolute;top:110px;left:0;right:0;z-index:6;display:flex;justify-content:center">
  <span class="gchip" style="height:36px;padding:0 14px;font-size:13px"><span style="width:8px;height:8px;border-radius:50%;background:#FF5A5A;box-shadow:0 0 0 4px rgba(255,90,90,.25)"></span>Capturing · 72%</span>
</div>
${camBottom(`
  <div style="text-align:center;color:#fff">
    <div class="w8" style="font-size:26px;letter-spacing:-.03em">Hold still…</div>
    <div class="f13 w5" style="opacity:.78;margin-top:4px">Reading 4 zones · forehead, cheeks, nose, chin</div>
  </div>
  <div class="row center gap8" style="margin-top:16px">
    ${['Forehead', 'Cheeks', 'Nose', 'Chin'].map((t, i) => `<span class="gchip" style="height:30px;font-size:11.5px;${i < 3 ? '' : 'opacity:.55'}">${i < 3 ? `<span class="ok">${icon('check', 10, '#fff', 3.4)}</span>` : icon('loader', 12, '#fff', 2.4)}${t}</span>`).join('')}
  </div>
  ${shutter({ fill: '#FF5A5A', inner: '<span style="width:22px;height:22px;border-radius:6px;background:#fff"></span>' })}
`)}`;

// 076 — analyzing
const steps = [['Mapping your face zones', 'done'], ['Reading hydration', 'done'], ['Checking texture & pores', 'now'], ['Measuring tone evenness', 'todo'], ['Looking at clarity & redness', 'todo']];
const s076 = `
<div class="scan-bg"><div class="orb" style="width:320px;height:320px;background:#8FDCFF;opacity:.45;top:-100px;right:-120px"></div><div class="orb" style="width:260px;height:260px;background:#7B5CFF;opacity:.35;bottom:120px;left:-120px"></div></div>
<div style="position:relative;color:#fff">
  ${statusBar(true)}
  <div class="col" style="align-items:center;margin-top:34px">
    <div style="position:relative;width:220px;height:220px;display:flex;align-items:center;justify-content:center">
      <div style="position:absolute;inset:0;border-radius:50%;border:1.5px solid rgba(255,255,255,.18)"></div>
      <div style="position:absolute;inset:22px;border-radius:50%;border:1.5px solid rgba(255,255,255,.26)"></div>
      <div style="position:absolute;inset:44px;border-radius:50%;background:radial-gradient(circle,rgba(255,255,255,.28),rgba(255,255,255,0) 70%)"></div>
      <div style="position:absolute;left:8px;top:40px;width:44px;height:44px;border-radius:50%;overflow:hidden;border:2px solid rgba(255,255,255,.8)"><img src="${photo('w-denim')}" style="width:100%;height:100%;object-fit:cover;object-position:50% 25%"></div>
      ${[['droplet', '#3D7BFF', 'right:2px;top:46px'], ['waves', '#7B5CFF', 'right:18px;bottom:22px'], ['sun', '#F08A24', 'left:24px;bottom:18px']].map(([i, c, pos]) => `<span style="position:absolute;${pos};width:36px;height:36px;border-radius:12px;background:#fff;display:flex;align-items:center;justify-content:center;box-shadow:0 8px 20px -8px rgba(0,0,0,.4)">${icon(i, 17, c, 2.4)}</span>`).join('')}
      ${blob(128, 'think', { look: 3 })}
    </div>
    <div style="font-family:var(--f-display);font-weight:700;font-size:28px;letter-spacing:-.035em;margin-top:22px;text-align:center;line-height:1.08">Glow is reading<br>your skin</div>
    <div class="f13 w5" style="opacity:.82;margin-top:8px">Usually takes about 8 seconds</div>
  </div>
  <div class="px16" style="margin-top:24px">
    <div class="glass" style="border-radius:24px;padding:6px 16px">
      ${steps.map(([t, s]) => `<div class="row gap12" style="padding:12px 0;${t !== steps[0][0] ? 'border-top:1px solid rgba(255,255,255,.14)' : ''}">
        <span style="width:24px;height:24px;border-radius:50%;display:flex;align-items:center;justify-content:center;flex:none;${s === 'done' ? 'background:#2BD38A' : s === 'now' ? 'background:#fff' : 'border:1.5px solid rgba(255,255,255,.4)'}">${s === 'done' ? icon('check', 14, '#fff', 3.2) : s === 'now' ? icon('loader-circle', 15, '#0050FF', 2.6) : ''}</span>
        <span class="f14 ${s === 'todo' ? 'w5' : 'w7'}" style="flex:1;${s === 'todo' ? 'opacity:.6' : ''}">${t}</span>${s === 'done' ? '<span class="f11 w7" style="opacity:.7">Done</span>' : s === 'now' ? '<span class="f11 w8" style="color:#BFE6FF">Reading…</span>' : ''}
      </div>`).join('')}
    </div>
    <div style="margin-top:18px"><div class="row between f12 w7" style="opacity:.9"><span>Analysing on your phone</span><span class="tnum">58%</span></div>
      <div style="height:6px;border-radius:3px;background:rgba(255,255,255,.2);margin-top:8px;overflow:hidden"><i style="display:block;width:58%;height:100%;background:#fff;border-radius:3px"></i></div></div>
    <div class="row gap6 f12 w6" style="justify-content:center;margin-top:20px;opacity:.75">${icon('lock', 13, '#fff', 2.3)}Your photo hasn't left this phone</div>
  </div>
</div>
${homeInd(true)}`;

// 077 — report summary
const s077 = `
<div style="position:absolute;left:0;right:0;top:0;height:360px;background:linear-gradient(170deg,#0A2B9C 0%,#0050FF 60%,#3A86FF 100%);overflow:hidden"><div class="orb" style="width:280px;height:280px;background:#8FDCFF;opacity:.45;top:-120px;right:-80px"></div></div>
<div style="position:relative">
  ${statusBar(true)}
  ${topBar('Your skin report', { light: true, sub: '', actions: ['share-2'] }).replace('<div class="f12 muted w6 ellipsis" style="margin-top:1px"></div>', '')}
  <div class="px16 row gap16" style="color:#fff;margin-top:2px;align-items:center">
    <div style="position:relative;width:138px;height:138px;flex:none">
      ${ring(74, 138, 12, { track: 'rgba(255,255,255,.2)', c1: '#FFFFFF', c2: '#BFE6FF', c3: '#7FD4FF' })}
      <div class="col center" style="position:absolute;inset:0"><span class="w8 tnum" style="font-size:44px;letter-spacing:-.05em;line-height:1">74</span><span class="f11 w7" style="opacity:.8;margin-top:2px">GLOW SCORE</span></div>
    </div>
    <div style="flex:1;min-width:0">
      <span class="row gap4" style="height:24px;padding:0 9px;border-radius:999px;background:#2BD38A;font-size:11px;font-weight:800;width:max-content">${icon('trending-up', 13, '#fff', 2.6)}+6 since 16 Nov</span>
      <div style="font-family:var(--f-display);font-weight:700;font-size:23px;line-height:1.08;letter-spacing:-.03em;margin-top:8px">Combination skin, doing well</div>
      <div class="f12 w5" style="opacity:.82;margin-top:6px;line-height:1.4">Oilier T-zone, drier cheeks. Hydration is your biggest win this winter.</div>
    </div>
  </div>
  <div class="px16 row gap8" style="margin-top:16px">
    ${[['Skin type', 'Combination'], ['Scan', '30 Nov · 9:41'], ['Light', 'Daylight ✓']].map(([a, b]) => `<div class="glass" style="flex:1;border-radius:14px;padding:9px 10px;color:#fff"><div class="f10 w7" style="opacity:.75;letter-spacing:.04em">${a.toUpperCase()}</div><div class="f13 w8" style="margin-top:2px">${b}</div></div>`).join('')}
  </div>
  <div class="px16" style="margin-top:16px">
    <div class="soft-card" style="padding:4px 16px 6px;box-shadow:0 18px 40px -24px rgba(0,40,140,.35)">
      <div class="row between" style="padding-top:12px"><span class="w8 f16">Your 4 markers</span><span class="f12 w7 muted">out of 100</span></div>
      ${markerRow('hydration', 62, 'Cheeks feel tight — barrier needs support', 9)}
      <div class="divider"></div>${markerRow('texture', 71, 'Visible pores on nose & inner cheeks', 3)}
      <div class="divider"></div>${markerRow('tone', 78, 'Mostly even, light tan on forehead', 5)}
      <div class="divider"></div>${markerRow('clarity', 84, 'Calm skin, minimal redness', 2)}
    </div>
  </div>
</div>
${dock(`<div class="row gap10"><div class="btn btn-ghost btn-md" style="width:54px;flex:none;height:54px">${icon('message-circle-heart', 21, '#0050FF', 2.2)}</div>${primary('See my routine')}</div><div class="f11 muted w5" style="text-align:center;margin-top:9px">Cosmetic insights from your photo — not a medical diagnosis.</div>`)}`;

// 078 — marker detail texture
const s078 = `
${statusBar()}
${topBar('Texture', { sub: 'Smoothness & pore visibility', actions: ['info'] })}
<div class="px16">
  <div style="height:262px;border-radius:24px;overflow:hidden;position:relative;background:#F2C9C4">
    <img src="${photo('w-pinkbg')}" style="position:absolute;left:-24px;top:-118px;width:430px;height:auto">
    <svg width="358" height="262" style="position:absolute;inset:0">
      <path d="M150 74 Q179 60 208 74 L204 112 Q200 150 196 176 L162 176 Q158 150 154 112 Z" fill="rgba(123,92,255,.28)" stroke="#fff" stroke-width="1.6" stroke-dasharray="4 4"/>
      <ellipse cx="118" cy="212" rx="34" ry="26" fill="rgba(123,92,255,.42)" stroke="#fff" stroke-width="1.6" stroke-dasharray="4 4"/>
      <ellipse cx="240" cy="212" rx="34" ry="26" fill="rgba(123,92,255,.22)" stroke="#fff" stroke-width="1.6" stroke-dasharray="4 4"/>
      
    </svg>
    ${[['T-zone', '64', 'left:196px;top:58px'], ['Left cheek', '61', 'left:16px;top:172px'], ['Right cheek', '73', 'right:14px;top:172px']].map(([n, v, pos]) => `<span class="gchip" style="position:absolute;${pos};height:28px;padding:0 10px;font-size:11px;background:rgba(20,16,50,.5)">${n}<b style="font-weight:800">${v}</b></span>`).join('')}
    <div style="position:absolute;left:12px;top:12px" class="gchip">${icon('scan-face', 13, '#fff', 2.3)}Your scan · 30 Nov</div>
  </div>
  <div class="row gap12" style="margin-top:14px">
    <div class="soft-card" style="flex:1;padding:14px"><div class="f11 w8 muted" style="letter-spacing:.06em">SCORE</div><div class="row gap6" style="margin-top:4px;align-items:baseline"><span class="w8 tnum" style="font-size:30px;letter-spacing:-.04em;color:#7B5CFF">71</span><span class="f12 w8 green">+3</span></div><div class="bar" style="margin-top:6px"><i style="width:71%;background:linear-gradient(90deg,#B9A6FF,#7B5CFF)"></i></div></div>
    <div class="soft-card" style="flex:1.3;padding:14px"><div class="f11 w8 muted" style="letter-spacing:.06em">WHAT THIS MEANS</div><div class="f13 w6" style="margin-top:6px;line-height:1.4">Pores look most visible on your nose & left cheek — common for combination skin.</div></div>
  </div>
  <div class="soft-card" style="margin-top:12px;padding:14px">
    <div class="w8 f15">What helps</div>
    ${[['Gentle exfoliation 2×/week', 'Salicylic acid keeps pores clear'], ['Niacinamide daily', 'Visibly refines pores & oil']].map(([a, b], i) => `<div class="row gap10" style="margin-top:12px"><span style="width:22px;height:22px;border-radius:50%;background:#F0ECFF;color:#7B5CFF;font-size:11px;font-weight:800;display:flex;align-items:center;justify-content:center;flex:none">${i + 1}</span><div><div class="f13 w7">${a}</div><div class="f12 muted w5">${b}</div></div></div>`).join('')}
    <div class="row gap6" style="margin-top:12px;flex-wrap:wrap">${['Niacinamide', 'Salicylic acid', 'Zinc PCA'].map((t) => `<span class="chip" style="height:30px;font-size:12px;background:#F7F5FF;border-color:#E4DCFF;color:#5B3DF5">${t}</span>`).join('')}</div>
  </div>
</div>
${dock(`<div class="btn btn-primary">${icon('sparkles', 19, '#fff', 2.3)}Shop texture picks · 3 matches</div>`)}`;

// 079 — routine
function routineStep(n, label, when, p, match, note) {
  return `<div class="soft-card row gap12" style="padding:12px;margin-top:10px">
    <div style="width:80px;height:92px;border-radius:16px;background:${p.tint};display:flex;align-items:flex-end;justify-content:center;flex:none;position:relative">${packshot(p, 82)}
      <span class="row gap4" style="position:absolute;left:6px;bottom:6px;height:18px;padding:0 5px;border-radius:5px;background:linear-gradient(90deg,#0050FF,#3D7BFF);color:#fff;font-size:9.5px;font-weight:800">${icon('sparkles', 9, '#fff', 2.6)}${match}%</span></div>
    <div style="flex:1;min-width:0">
      <div class="row gap6"><span style="width:20px;height:20px;border-radius:50%;background:#151A25;color:#fff;font-size:10.5px;font-weight:800;display:flex;align-items:center;justify-content:center">${n}</span><span class="f12 w8" style="letter-spacing:.04em">${label.toUpperCase()}</span><span class="f11 muted w6">· ${when}</span></div>
      <div class="f13 w7" style="margin-top:6px;line-height:1.3">${p.name}</div>
      <div class="f11 w6" style="color:#0050FF;margin-top:3px">${note}</div>
      <div class="row between" style="margin-top:7px"><span><span class="w8 f15">${rupee(p.price)}</span> <span class="strike f11">${rupee(p.mrp)}</span></span>${n === 1 ? `<div class="row" style="height:30px;border-radius:9px;background:#0050FF;color:#fff;font-weight:800;font-size:12.5px;gap:12px;padding:0 9px">${icon('minus', 13, '#fff', 3)}1${icon('plus', 13, '#fff', 3)}</div>` : '<div style="height:30px;padding:0 14px;border-radius:9px;border:1.5px solid #0050FF;color:#0050FF;font-weight:800;font-size:12.5px;display:flex;align-items:center">ADD</div>'}</div>
    </div></div>`;
}
const s079 = `
${statusBar()}
${topBar('Your routine', { sub: 'Focused on hydration & texture · 30 Nov scan', actions: ['bookmark'] })}
<div class="px16">
  <div class="seg"><span class="on">${icon('sun', 15, '#F08A24', 2.4)}Morning</span><span>${icon('moon', 15, '#6B7385', 2.4)}Night</span></div>

  ${routineStep(1, 'Cleanse', '60 sec', P.cleanser, 94, 'Low-foam — won\'t strip dry cheeks')}
  ${routineStep(2, 'Treat', '3 drops', P.niacin, 96, 'Targets pores on your T-zone')}
  ${routineStep(3, 'Moisturise', 'pea-size', P.hydrator, 92, 'Fixes hydration · your lowest marker')}
  ${routineStep(4, 'Protect', '2 fingers', P.spf, 90, 'Keeps tone even in Vijayawada sun')}
</div>
${dock(`<div class="row between" style="margin-bottom:10px"><span class="f12 w6 muted">4 products · Beauty Protect included</span><span class="f12 w8 green">You save ₹407</span></div>${primary('Add routine · ₹1,639')}`, 'white')}`;

// 080 — Glow card
const s080 = `
<div style="position:absolute;inset:0;background:#0B1024"></div>
<div class="orb" style="width:320px;height:320px;background:#3D7BFF;opacity:.5;top:80px;left:-100px"></div>
<div class="orb" style="width:280px;height:280px;background:#FF7FC0;opacity:.35;top:330px;right:-120px"></div>
<div style="position:relative">
  ${statusBar(true)}
  ${topBar('Your Glow Card', { light: true, close: true })}
  <div style="margin:10px 22px 0;height:520px;border-radius:30px;position:relative;overflow:hidden;background:linear-gradient(155deg,#2F72FF 0%,#7A5CFF 55%,#FF8FC8 100%);box-shadow:0 40px 70px -30px rgba(80,120,255,.7);color:#fff">
    <div class="orb" style="width:240px;height:240px;background:#BFE6FF;opacity:.55;top:-90px;right:-70px"></div>
    <div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(255,255,255,.18),rgba(255,255,255,0) 40%)"></div>
    <div style="position:relative;padding:22px">
      <div class="row between">${wordmark(22, '#fff', '#BFE6FF')}<span class="glass" style="height:26px;padding:0 10px;border-radius:999px;font-size:11px;font-weight:800;display:inline-flex;align-items:center">NOV 2026</span></div>
      <div class="col center" style="margin-top:22px">${blob(118, 'happy')}</div>
      <div class="f11 w8" style="letter-spacing:.14em;opacity:.85;text-align:center;margin-top:14px">YOUR SKIN PERSONA</div>
      <div style="font-family:var(--f-display);font-weight:700;font-size:34px;line-height:1;letter-spacing:-.04em;text-align:center;margin-top:8px">The Dewy<br><span style="font-family:var(--f-serif);font-style:italic;font-weight:400;font-size:42px">Optimist</span></div>
      <div class="f13 w5" style="text-align:center;opacity:.88;margin-top:10px;line-height:1.4;padding:0 10px">Calm, clear skin that's thirsty for winter moisture.</div>
      <div class="glass" style="margin-top:18px;border-radius:20px;padding:12px;display:grid;grid-template-columns:repeat(4,1fr);gap:4px">
        ${[['Hydr.', 62], ['Texture', 71], ['Tone', 78], ['Clarity', 84]].map(([n, v]) => `<div class="col center"><span class="w8 tnum f20">${v}</span><span class="f10 w7" style="opacity:.8">${n}</span></div>`).join('')}
      </div>
      <div class="row between f11 w7" style="margin-top:14px;opacity:.85"><span>Glow score 74 · Combination</span><span>glowvai.in</span></div>
    </div>
  </div>
  <div class="row center gap8" style="margin-top:14px">${['#2F72FF', '#0E9F6E', '#F08A24', '#151A25'].map((c, i) => `<span style="width:28px;height:28px;border-radius:50%;background:${c};${i === 0 ? 'box-shadow:0 0 0 2px #0B1024,0 0 0 4px #fff' : 'border:2px solid rgba(255,255,255,.3)'}"></span>`).join('')}</div>
</div>
<div class="cta-dock" style="padding-bottom:40px"><div class="row gap10">
  <div class="btn btn-md" style="flex:1;height:54px;background:rgba(255,255,255,.12);color:#fff;border:1px solid rgba(255,255,255,.2)">${icon('download', 19, '#fff', 2.3)}Save</div>
  <div class="btn btn-md" style="flex:1.6;height:54px;background:#fff;color:#151A25">${icon('share-2', 19, '#151A25', 2.3)}Share to WhatsApp</div>
</div></div>${homeInd(true)}`;

// 081 — 14-day progress
const s081 = `
${statusBar()}
${topBar('14-day progress', { sub: '16 Nov → 30 Nov · same light, same time', actions: ['share-2'] })}
<div class="px16">
  <div class="row gap10">
    ${[['16 NOV', 'brightness(.95) saturate(.85) contrast(.95)', 68], ['30 NOV', 'brightness(1.04) saturate(1.05)', 74]].map(([d, f, s], i) => `<div style="flex:1;height:196px;border-radius:22px;overflow:hidden;position:relative">
      <img src="${photo('w-pinkbg')}" style="position:absolute;left:-50px;top:-56px;width:280px;filter:${f}">
      <div style="position:absolute;inset:auto 0 0 0;height:90px;background:linear-gradient(180deg,rgba(0,0,0,0),rgba(0,0,0,.55))"></div>
      <span class="gchip" style="position:absolute;left:10px;top:10px;height:26px;font-size:11px">${d}</span>
      <div style="position:absolute;left:12px;bottom:10px;color:#fff"><div class="f10 w7" style="opacity:.8">GLOW SCORE</div><div class="w8 tnum" style="font-size:28px;letter-spacing:-.04em;line-height:1">${s}</div></div>
      ${i === 1 ? `<span style="position:absolute;right:10px;bottom:12px;height:24px;padding:0 8px;border-radius:999px;background:#2BD38A;color:#fff;font-size:11px;font-weight:800;display:flex;align-items:center;gap:3px">${icon('trending-up', 12, '#fff', 2.8)}+6</span>` : ''}
    </div>`).join('')}
  </div>
  <div class="row gap10" style="margin-top:12px;padding:12px 14px;border-radius:18px;background:linear-gradient(135deg,#E7F8F0,#E9F0FF)">
    ${blob(40, 'happy')}<div style="flex:1"><div class="w8 f14">Your cheeks are 9 points more hydrated</div><div class="f12 muted w5" style="margin-top:2px">The Dew Barrier cream is working. Keep going.</div></div>
  </div>
  <div class="soft-card" style="margin-top:12px;padding:6px 14px">
    ${[['hydration', 53, 62], ['texture', 68, 71], ['tone', 73, 78], ['clarity', 82, 84]].map(([k, a, b], i) => `<div class="row gap12" style="padding:8px 0;${i ? 'border-top:1px solid #EEF1F6' : ''}">
      <span class="mk-ic" style="background:${M[k].bg};width:32px;height:32px">${icon(M[k].ic, 16, M[k].c, 2.3)}</span>
      <span class="w7 f14" style="width:78px">${M[k].name}</span>
      <div style="flex:1;position:relative;height:8px;border-radius:4px;background:#EEF1F6"><i style="position:absolute;left:0;top:0;height:8px;border-radius:4px;width:${a}%;background:${L.shade(M[k].c, 60)}"></i><i style="position:absolute;left:${a}%;top:0;height:8px;border-radius:0 4px 4px 0;width:${b - a}%;background:${M[k].c}"></i></div>
      <span class="f13 w8 tnum" style="width:58px;text-align:right">${a}<span class="muted w6">→</span>${b}</span>
    </div>`).join('')}
  </div>
</div>
<div class="px16"><div class="soft-card" style="margin-top:12px;padding:14px">
  <div class="row between"><span class="w8 f14">Routine kept</span><span class="f12 w8 blue">12 of 14 days</span></div>
  <div class="row" style="gap:5px;margin-top:10px">${Array.from({ length: 14 }, (_, i) => `<i style="flex:1;height:22px;border-radius:6px;background:${[4, 9].includes(i) ? '#E6EAF2' : 'linear-gradient(180deg,#3D7BFF,#0050FF)'}"></i>`).join('')}</div>
  <div class="row between f11 w6 muted" style="margin-top:6px"><span>16 Nov</span><span>30 Nov</span></div>
</div></div>
${dock(`<div class="row gap10"><div class="btn btn-ghost btn-md" style="flex:1;height:54px">Full report</div><div class="btn btn-primary" style="flex:1.4">${icon('calendar-plus', 19, '#fff', 2.3)}Next scan 14 Dec</div></div>`)}`;

// 082 — monthly report chart
const pts = [58, 61, 60, 64, 63, 68, 70, 74];
const cw = 326, ch = 150;
const px = (i) => 8 + i * ((cw - 16) / (pts.length - 1)), py = (v) => ch - ((v - 50) / 30) * ch;
const line = pts.map((v, i) => `${i ? 'L' : 'M'}${px(i).toFixed(1)} ${py(v).toFixed(1)}`).join(' ');
const s082 = `
${statusBar()}
${topBar('November report', { sub: '8 scans · your best month yet', actions: ['download'] })}
<div class="px16">
  <div class="seg"><span>Week</span><span class="on">Month</span><span>3 months</span></div>
  <div class="soft-card" style="margin-top:12px;padding:16px">
    <div class="row between"><div><div class="f11 w8 muted" style="letter-spacing:.06em">AVERAGE GLOW SCORE</div><div class="row gap8" style="align-items:baseline;margin-top:4px"><span class="w8 tnum" style="font-size:34px;letter-spacing:-.04em">66</span><span class="row gap4 f12 w8 green">${icon('trending-up', 14, '#0E9F6E', 2.6)}+16 pts</span></div></div>
    <div class="col" style="align-items:flex-end"><span class="pill" style="background:#E9F0FF;color:#0050FF;height:24px;font-size:11px">${icon('flame', 12, '#0050FF', 2.6)}21-day routine streak</span></div></div>
    <svg width="${cw}" height="${ch + 26}" style="margin-top:12px;display:block;overflow:visible">
      <defs><linearGradient id="ar" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#3D7BFF" stop-opacity=".28"/><stop offset="1" stop-color="#3D7BFF" stop-opacity="0"/></linearGradient></defs>
      ${[0, 1, 2, 3].map((i) => `<line x1="0" x2="${cw}" y1="${i * ch / 3}" y2="${i * ch / 3}" stroke="#EEF1F6"/>`).join('')}
      <path d="${line} L${px(pts.length - 1)} ${ch} L${px(0)} ${ch} Z" fill="url(#ar)"/>
      <path d="${line}" fill="none" stroke="#0050FF" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
      ${pts.map((v, i) => `<circle cx="${px(i)}" cy="${py(v)}" r="${i === pts.length - 1 ? 6 : 3.5}" fill="#fff" stroke="#0050FF" stroke-width="${i === pts.length - 1 ? 3 : 2}"/>`).join('')}
      <g transform="translate(${px(7) - 44},${py(74) - 40})"><rect width="50" height="26" rx="8" fill="#151A25"/><text x="25" y="17" text-anchor="middle" font-family="Plus Jakarta Sans" font-weight="800" font-size="12" fill="#fff">74</text></g>
      ${['2 Nov', '9 Nov', '16 Nov', '23 Nov', '30 Nov'].map((d, i) => `<text x="${8 + i * (cw - 16) / 4}" y="${ch + 20}" text-anchor="${i === 0 ? 'start' : i === 4 ? 'end' : 'middle'}" font-family="Plus Jakarta Sans" font-weight="600" font-size="11" fill="#9AA1B2">${d}</text>`).join('')}
    </svg>
  </div>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:12px">
    ${[['hydration', 62, '+9', 'M0 22 L14 20 L28 18 L42 14 L56 12 L70 6'], ['texture', 71, '+3', 'M0 16 L14 15 L28 16 L42 12 L56 11 L70 10'], ['tone', 78, '+5', 'M0 18 L14 16 L28 14 L42 15 L56 10 L70 8'], ['clarity', 84, '+2', 'M0 12 L14 12 L28 10 L42 11 L56 9 L70 9']].map(([k, v, d, path]) => `<div class="soft-card" style="padding:12px">
      <div class="row between"><span class="row gap6"><span class="mk-ic" style="width:26px;height:26px;border-radius:8px;background:${M[k].bg}">${icon(M[k].ic, 14, M[k].c, 2.4)}</span><span class="f13 w7">${M[k].name}</span></span><span class="f11 w8 green">${d}</span></div>
      <div class="row between" style="margin-top:8px;align-items:flex-end"><span class="w8 tnum f22">${v}</span><svg width="72" height="26"><path d="${path}" fill="none" stroke="${M[k].c}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg></div>
    </div>`).join('')}
  </div>
</div>
${dock(`<div class="row gap10" style="padding:12px 14px;border-radius:18px;background:#151A25;color:#fff">${icon('lightbulb', 20, '#FFE15A', 2.3)}<span class="f13 w6" style="flex:1;line-height:1.35">Your scores jump on days you use SPF. Keep it in your bag.</span>${icon('chevron-right', 18, '#fff', 2.4)}</div>`)}`;

// 083 — history
const hist = [['30 Nov', 'Today · 9:41 AM', 74, 6, 'Daylight'], ['16 Nov', 'Sunday · 8:20 AM', 68, 4, 'Daylight'], ['2 Nov', 'Sunday · 7:55 PM', 64, 3, 'Indoor'], ['19 Oct', 'Sunday · 9:02 AM', 61, -1, 'Daylight'], ['5 Oct', 'Sunday · 6:40 PM', 62, 0, 'Indoor'], ['21 Sep', 'First scan', 58, 0, 'Daylight']];
const s083 = `
${statusBar()}
${topBar('My scans', { sub: '6 scans · every 14 days', actions: ['sliders-horizontal'] })}
<div class="px16">
  <div class="row gap10" style="padding:14px;border-radius:20px;background:linear-gradient(135deg,#0A2B9C,#0050FF 60%,#3A86FF);color:#fff;position:relative;overflow:hidden">
    <div class="orb" style="width:160px;height:160px;background:#8FDCFF;opacity:.45;top:-70px;right:-40px"></div>
    <div style="position:relative;flex:1"><div class="f11 w8" style="opacity:.8;letter-spacing:.06em">SINCE YOUR FIRST SCAN</div><div class="row gap8" style="align-items:baseline;margin-top:4px"><span class="w8 tnum" style="font-size:30px;letter-spacing:-.04em">58 → 74</span></div><div class="f12 w6" style="opacity:.85">+16 points in 10 weeks</div></div>
    <div style="position:relative">${blob(62, 'happy')}</div>
  </div>
  <div class="f12 w8 muted" style="letter-spacing:.06em;margin-top:18px">ALL SCANS</div>
  <div class="soft-card" style="margin-top:10px;padding:2px 0">
    ${hist.map(([d, t, s, dl, l], i) => `<div class="row gap12" style="padding:12px 14px;${i ? 'border-top:1px solid #EEF1F6' : ''}">
      <div style="width:48px;height:56px;border-radius:14px;overflow:hidden;flex:none;position:relative"><img src="${photo('w-pinkbg')}" style="position:absolute;left:-28px;top:-6px;width:104px;filter:saturate(${.8 + i * 0.02})"></div>
      <div style="flex:1;min-width:0"><div class="w8 f14">${d}</div><div class="f12 muted w5">${t} · ${l}</div></div>
      <div class="col" style="align-items:flex-end"><span class="w8 f18 tnum">${s}</span><span class="f11 w8 tnum" style="color:${dl > 0 ? '#0E9F6E' : dl < 0 ? '#E5484D' : '#9AA1B2'}">${dl > 0 ? '+' + dl : dl < 0 ? dl : i === 5 ? 'start' : '±0'}</span></div>
      ${icon('chevron-right', 18, '#C3C9D6', 2.4)}
    </div>`).join('')}
  </div>
</div>
${dock(`${primary('New scan', 'scan-face')}`)}`;

// 084 — failed
const s084 = `
${statusBar()}
${topBar('', { close: true })}
<div class="px16 col" style="align-items:center">
  <div style="position:relative;width:220px;height:260px;border-radius:30px;overflow:hidden;margin-top:6px">
    <img src="${photo('w-denim')}" style="position:absolute;left:-40px;top:-24px;width:300px;filter:blur(7px) brightness(.9)">
    <div style="position:absolute;inset:0;background:rgba(10,16,36,.15)"></div>
    <svg width="220" height="260" style="position:absolute;inset:0"><ellipse cx="110" cy="118" rx="70" ry="92" fill="none" stroke="#fff" stroke-width="2.5" stroke-dasharray="6 7" stroke-linecap="round"/></svg>
    <span class="gchip" style="position:absolute;left:50%;bottom:14px;transform:translateX(-50%);background:rgba(229,72,77,.85);border-color:rgba(255,255,255,.3)">${icon('triangle-alert', 14, '#fff', 2.4)}<span style="white-space:nowrap">Photo too blurry</span></span>
  </div>
  <div style="position:absolute;right:44px;top:92px;z-index:3">${blob(66, 'think', { look: -3 })}</div>
  <div style="text-align:center;margin-top:22px">
    <div style="font-family:var(--f-display);font-weight:700;font-size:27px;letter-spacing:-.035em;line-height:1.08">Let's try that again</div>
    <div class="f14 muted w5" style="margin-top:8px;line-height:1.5;padding:0 14px">The photo moved a little, so Glow couldn't read your texture clearly. Nothing was saved.</div>
  </div>
  <div class="soft-card" style="width:100%;margin-top:18px;padding:4px 0">
    ${[['hand', 'Rest your phone on something', 'Or hold it with both hands'], ['sun', 'Face the light', 'A window is perfect'], ['timer', 'Stay still for 3 seconds', 'We auto-capture when steady']].map(([i, a, b]) => `<div class="list-row" style="padding:12px 14px"><span class="mk-ic" style="background:#E9F0FF">${icon(i, 17, '#0050FF', 2.2)}</span><div style="flex:1"><div class="w7 f14">${a}</div><div class="f12 muted w5">${b}</div></div></div>`).join('')}
  </div>
</div>
${dock(`${primary('Retake scan', 'rotate-ccw')}<div class="f14 w7" style="text-align:center;margin-top:14px;color:#3A4152">Upload a photo instead</div>`)}`;

// 085 — Ask Glow chat
const s085 = `
<div style="position:absolute;inset:0;background:linear-gradient(180deg,#EAF1FF 0%,#F5F7FB 40%)"></div>
<div style="position:relative">
  ${statusBar()}
  <div class="topbar"><div class="iconbtn">${icon('arrow-left', 22, '#151A25', 2.2)}</div>
    <div class="row gap10" style="flex:1">${blob(40, 'happy')}<div><div class="w8 f16">Glow</div><div class="row gap4 f11 w6" style="color:#0E9F6E"><span style="width:7px;height:7px;border-radius:50%;background:#0E9F6E"></span>Knows your 30 Nov scan</div></div></div>
    <div class="iconbtn">${icon('ellipsis-vertical', 21, '#151A25', 2)}</div></div>
  <div class="px16" style="margin-top:6px">
    <div class="f11 w7 muted" style="text-align:center">Today · 9:46 AM</div>
    <div class="bubble me" style="margin-top:12px">My cheeks feel tight after washing. Am I using the wrong face wash?</div>
    <div class="row gap8" style="margin-top:12px;align-items:flex-start">
      <div style="flex:none;margin-top:2px">${blob(28, 'happy', { cheeks: false })}</div>
      <div class="col gap8">
        <div class="bubble ai">Probably! Your hydration is <b>62</b> — the lowest of your four markers. Foaming washes with SLS can strip dry cheeks in winter. 🙂</div>
        <div class="bubble ai">Try a low-foam gel cleanser, and wash with lukewarm water, not hot. This one matches you best:</div>
        <div class="soft-card row gap10" style="padding:10px;width:268px">
          <div style="width:64px;height:72px;border-radius:12px;background:${P.cleanser.tint};display:flex;align-items:flex-end;justify-content:center;flex:none">${packshot(P.cleanser, 66)}</div>
          <div style="flex:1;min-width:0"><span class="pill" style="background:#E9F0FF;color:#0050FF">${icon('sparkles', 9, '#0050FF', 2.6)}94% MATCH</span><div class="f12 w7" style="margin-top:4px;line-height:1.3">${P.cleanser.name}</div>
          <div class="row between" style="margin-top:5px"><span class="w8 f14">₹399</span><span style="height:28px;padding:0 12px;border-radius:8px;border:1.5px solid #0050FF;color:#0050FF;font-weight:800;font-size:12px;display:flex;align-items:center">ADD</span></div></div>
        </div>
      </div>
    </div>
    <div class="bubble me" style="margin-top:12px">Can I use it with my niacinamide serum?</div>
    <div class="row gap8" style="margin-top:12px;align-items:center">
      <div style="flex:none">${blob(28, 'think', { cheeks: false })}</div>
      <div class="bubble ai row gap4" style="padding:12px 16px">${[0, 1, 2].map((i) => `<i style="width:7px;height:7px;border-radius:50%;background:#9AB8FF;opacity:${1 - i * .25}"></i>`).join('')}</div>
    </div>
  </div>
</div>
<div style="position:absolute;left:0;right:0;bottom:0;padding:10px 12px 38px;background:linear-gradient(180deg,rgba(245,247,251,0),#F5F7FB 22%);z-index:40">
  <div class="row gap8" style="overflow:hidden;padding:0 4px">${['Morning routine order?', 'Is it safe for acne?', 'Cheaper option'].map((t) => `<span class="chip" style="height:32px;font-size:12px;flex:none;background:#fff">${t}</span>`).join('')}</div>
  <div class="row gap8" style="margin-top:10px">
    <div class="row" style="flex:1;height:50px;border-radius:25px;background:#fff;border:1.5px solid #E6E9F0;padding:0 8px 0 16px;gap:10px"><span class="f14 w5" style="color:#9AA1B2;flex:1">Ask about your skin…</span>${icon('image-plus', 20, '#6B7385', 2)}${icon('mic', 20, '#6B7385', 2)}</div>
    <div style="width:50px;height:50px;border-radius:50%;background:linear-gradient(180deg,#1A63FF,#0050FF);display:flex;align-items:center;justify-content:center;box-shadow:var(--sh-blue)">${icon('send-horizontal', 20, '#fff', 2.3)}</div>
  </div>
  <div class="f10 muted w5" style="text-align:center;margin-top:8px">Glow gives cosmetic guidance, not medical advice.</div>
</div>${homeInd()}`;

// 086 — routine tracker
const days = ['M', 'T', 'W', 'T', 'F', 'S', 'S'];
const s086 = `
${statusBar()}
${topBar('Today\'s routine', { sub: 'Sunday, 30 November', actions: ['bell'] })}
<div class="px16">
  <div class="row gap12" style="padding:14px;border-radius:22px;background:linear-gradient(135deg,#FFF3D6,#FFE2C2)">
    <div style="width:54px;height:54px;border-radius:18px;background:#fff;display:flex;align-items:center;justify-content:center;flex:none">${icon('flame', 28, '#F08A24', 2.2)}</div>
    <div style="flex:1"><div class="w8 f20" style="letter-spacing:-.02em">21-day streak</div><div class="f12 w6" style="color:#8A4B00">Best yet. 9 more days to unlock ₹50 Glow Cash.</div></div>
  </div>
  <div class="soft-card" style="margin-top:12px;padding:14px">
    <div class="row between"><span class="w8 f14">This week</span><span class="f12 w7 muted">Nov 24 – 30</span></div>
    <div class="row between" style="margin-top:12px">
      ${days.map((d, i) => `<div class="col center gap6"><span class="f11 w7 muted">${d}</span><span style="width:36px;height:36px;border-radius:12px;display:flex;align-items:center;justify-content:center;${i < 6 ? 'background:#0050FF' : 'border:2px dashed #3D7BFF;background:#F1F5FF'}">${i < 6 ? icon('check', 16, '#fff', 3) : `<span class="f12 w8 blue">30</span>`}</span></div>`).join('')}
    </div>
  </div>
  ${[['Morning', 'sun', '#F08A24', '7:30 AM', [[P.cleanser, 'Cleanse', true], [P.niacin, 'Treat', true], [P.hydrator, 'Moisturise', true], [P.spf, 'Protect', false]]]].map(([n, ic, c, t, items]) => `
  <div class="soft-card" style="margin-top:12px;padding:6px 14px 8px">
    <div class="row between" style="padding:8px 0"><span class="row gap8"><span class="mk-ic" style="width:30px;height:30px;border-radius:10px;background:${L.shade(c, 85)}">${icon(ic, 16, c, 2.4)}</span><span class="w8 f15">${n}</span></span><span class="row gap4 f12 w7 muted">${icon('alarm-clock', 13, '#6B7385', 2.3)}${t}</span></div>
    ${items.map(([p, s, done]) => `<div class="row gap12" style="padding:7px 0;border-top:1px solid #EEF1F6">
      <div style="width:38px;height:42px;border-radius:10px;background:${p.tint};display:flex;align-items:flex-end;justify-content:center;flex:none">${packshot(p, 38)}</div>
      <div style="flex:1;min-width:0"><div class="f13 w7 ${done ? '' : ''}" style="${done ? 'color:#9AA1B2;text-decoration:line-through' : ''}">${s}</div><div class="f11 muted w5 ellipsis">${p.name}</div></div>
      <span class="check ${done ? 'on' : ''}" style="border-radius:50%">${done ? icon('check', 13, '#fff', 3.2) : ''}</span></div>`).join('')}
  </div>`).join('')}
  <div class="soft-card row gap12" style="margin-top:12px;padding:14px">
    <span class="mk-ic" style="width:40px;height:40px;border-radius:12px;background:#EFEBFF">${icon('moon', 19, '#5B3DF5', 2.3)}</span>
    <div style="flex:1"><div class="w8 f15">Night routine</div><div class="f12 muted w5">3 steps · reminder at 10:00 PM</div></div>
    <div class="row">${[P.cleanser, P.kesar, P.hydrator].map((p, i) => `<span style="width:34px;height:34px;border-radius:50%;background:${p.tint};border:2px solid #fff;margin-left:${i ? -10 : 0}px;display:flex;align-items:flex-end;justify-content:center;overflow:hidden">${packshot(p, 30)}</span>`).join('')}</div>
  </div>
</div>
${dock(`${primary('Mark Protect as done', 'check')}`)}`;

// 087 — save report
const s087 = `
${statusBar()}
${topBar('', { close: true })}
<div class="px16">
  <div class="row gap12" style="padding:14px;border-radius:22px;background:linear-gradient(140deg,#0A2B9C,#0050FF 60%,#3A86FF);color:#fff;position:relative;overflow:hidden">
    <div class="orb" style="width:160px;height:160px;background:#8FDCFF;opacity:.45;top:-60px;right:-40px"></div>
    <div style="position:relative;width:70px;height:70px;flex:none">${ring(74, 70, 7, { track: 'rgba(255,255,255,.2)', c1: '#fff', c2: '#BFE6FF', c3: '#7FD4FF' })}<span class="w8 f22 tnum" style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center">74</span></div>
    <div style="position:relative;flex:1"><div class="w8 f16">Your report is ready</div><div class="f12 w5" style="opacity:.85;margin-top:3px;line-height:1.4">Combination skin · routine matched · 4 markers</div></div>
  </div>
  <div style="font-family:var(--f-display);font-weight:700;font-size:27px;letter-spacing:-.035em;line-height:1.08;margin-top:22px">Where should we<br>send your report?</div>
  <div class="f13 muted w5" style="margin-top:8px;line-height:1.5">We'll WhatsApp your report and a reminder for your next scan in 14 days. No password, no spam.</div>
  <div class="label" style="margin-top:20px">Your name</div>
  <div class="input">${icon('user-round', 19, '#6B7385', 2)}<span>Ananya Reddy</span></div>
  <div class="label" style="margin-top:14px">WhatsApp number</div>
  <div class="input focus"><span class="row gap6" style="padding-right:10px;border-right:1px solid #E6E9F0"><span style="width:20px;height:14px;border-radius:2px;background:linear-gradient(180deg,#FF9933 33%,#fff 33% 66%,#138808 66%)"></span>+91</span><span class="tnum" style="letter-spacing:.04em">98490 12</span><span style="width:2px;height:22px;background:#0050FF;margin-left:-8px"></span></div>
  <div class="row gap10" style="margin-top:14px;align-items:flex-start"><span class="check on" style="margin-top:1px">${icon('check', 13, '#fff', 3.2)}</span><span class="f12 w5" style="color:#3A4152;line-height:1.45">Send scan reminders & routine tips on WhatsApp</span></div>
  <div class="row gap10" style="margin-top:10px;align-items:flex-start"><span class="check" style="margin-top:1px"></span><span class="f12 w5" style="color:#3A4152;line-height:1.45">Save my photo privately to compare progress later</span></div>
</div>
${dock(`<div class="btn btn-disabled">Send my report</div><div class="row gap4 center f11 muted w5" style="margin-top:10px">${icon('lock', 12, '#6B7385', 2.3)}Your number is never shared with brands or stores</div>`)}`;

// 088 — data & consent
function optCard(on, ic, title, desc, tags) {
  return `<div style="border-radius:22px;padding:16px;border:2px solid ${on ? '#0050FF' : '#E6E9F0'};background:${on ? '#F4F7FF' : '#fff'};margin-top:12px;position:relative">
    <div class="row gap12" style="align-items:flex-start">
      <span style="width:44px;height:44px;border-radius:14px;background:${on ? '#0050FF' : '#F1F3F8'};display:flex;align-items:center;justify-content:center;flex:none">${icon(ic, 21, on ? '#fff' : '#3A4152', 2.2)}</span>
      <div style="flex:1"><div class="row between"><span class="w8 f15">${title}</span><span class="radio ${on ? 'on' : ''}"></span></div><div class="f12 muted w5" style="margin-top:4px;line-height:1.45">${desc}</div>
      <div class="row gap6" style="margin-top:10px;flex-wrap:wrap">${tags.map(([t, g]) => `<span class="pill" style="height:22px;background:${g ? '#E7F8F0' : '#F1F3F8'};color:${g ? '#0E9F6E' : '#6B7385'}">${t}</span>`).join('')}</div></div>
    </div></div>`;
}
const s088 = `
${statusBar()}
${topBar('Your photo, your call', {})}
<div class="px16">
  <div class="row gap12" style="margin-top:2px;align-items:center">
    <div style="flex:none;position:relative">${blob(64, 'happy')}<span style="position:absolute;right:-4px;bottom:2px;width:26px;height:26px;border-radius:50%;background:#0E9F6E;border:3px solid #F5F7FB;display:flex;align-items:center;justify-content:center">${icon('shield-check', 13, '#fff', 2.6)}</span></div>
    <div class="f13 w5" style="color:#3A4152;line-height:1.5;flex:1">Your scores are always saved. Choose what happens to the <b>photo</b> itself.</div>
  </div>
  ${optCard(true, 'smartphone', 'Keep photo on this phone only', 'The photo is analysed and deleted. Only your scores are saved to your account.', [['Most private', true], ['No progress photos', false]])}
  ${optCard(false, 'cloud', 'Save privately to my account', 'Encrypted and visible only to you. Lets you compare before & after every 14 days.', [['Before/after view', true], ['Encrypted', true]])}
  <div class="soft-card" style="margin-top:14px;padding:2px 0">
    ${[['eye-off', 'Never shown to stores or brands'], ['ban', 'Never used to train AI without asking'], ['trash-2', 'Delete everything anytime in Profile → Privacy']].map(([i, t]) => `<div class="list-row" style="padding:11px 14px">${icon(i, 18, '#0050FF', 2.2)}<span class="f13 w6" style="flex:1">${t}</span></div>`).join('')}
  </div>
  <div class="f12 w7 blue" style="margin-top:14px;text-align:center">Read our privacy policy</div>
</div>
${dock(`${primary('Continue')}`)}`;

// 089 — scan chooser sheet over home
let s089 = '';
try {
  const H = require('./03-home').helpers;
  const opt = (img, t, d, on, extra = '') => `<div class="row gap12" style="padding:12px;border-radius:20px;border:1.5px solid ${on ? '#0050FF' : '#E6E9F0'};background:${on ? '#F4F7FF' : '#fff'};margin-top:10px">
    <div style="width:56px;height:56px;border-radius:18px;overflow:hidden;flex:none;${extra}">${img}</div>
    <div style="flex:1"><div class="w8 f15">${t}</div><div class="f12 muted w5" style="margin-top:2px">${d}</div></div>
    ${on ? icon('circle-check', 22, '#0050FF', 2.4) : icon('chevron-right', 20, '#9AA1B2', 2.4)}</div>`;
  s089 = sheet(H.home('foryou'), `
    <div class="row gap12"><div style="flex:none">${blob(52, 'happy')}</div><div><div class="w8 f20" style="letter-spacing:-.02em">Who's scanning today?</div><div class="f13 muted w5" style="margin-top:2px">We tune products & tips to the person</div></div></div>
    ${opt(`<img src="${photo('w-white')}" style="width:100%;height:100%;object-fit:cover;object-position:50% 20%">`, 'Me · Ananya', 'Last scan 16 Nov · score 68', true)}
    ${opt(`<img src="${photo('m-glasses')}" style="width:100%;height:100%;object-fit:cover;object-position:50% 20%">`, 'For him', 'Grooming, beard & oil-control picks', false)}
    ${opt(`<div style="width:100%;height:100%;background:#EEF1F6;display:flex;align-items:center;justify-content:center">${icon('user-round-plus', 24, '#3A4152', 2)}</div>`, 'Someone else', 'Mom, sister, friend — saved as a separate profile', false)}
    <div class="row gap6" style="justify-content:center;margin-top:14px">${icon('lock', 13, '#6B7385', 2.3)}<span class="f12 muted w5">Each profile's photos stay on this phone</span></div>
    <div class="btn btn-primary" style="margin-top:14px">${icon('scan-face', 20, '#fff', 2.3)}Start scan for me</div>
  `, { h: 520 });
} catch (e) { s089 = `<div>${e.message}</div>`; }

const homeCss = (() => { try { return require('./03-home').helpers.css; } catch (e) { return ''; } })();

module.exports = [
  { id: '070', slug: 'scan-intro', title: 'Scan — intro', html: s070, css },
  { id: '071', slug: 'scan-camera-permission', title: 'Scan — camera permission', html: s071, css },
  { id: '072', slug: 'scan-prep-checklist', title: 'Scan — prep checklist', html: s072, css },
  { id: '073', slug: 'scan-camera-live', title: 'Scan — camera live', html: s073, css, bg: '#0b0f1a' },
  { id: '074', slug: 'scan-camera-too-dark', title: 'Scan — too dark', html: s074, css, bg: '#05070d' },
  { id: '075', slug: 'scan-capturing', title: 'Scan — capturing', html: s075, css, bg: '#0b0f1a' },
  { id: '076', slug: 'scan-analyzing', title: 'Scan — analyzing', html: s076, css },
  { id: '077', slug: 'scan-report-summary', title: 'Scan — report summary', html: s077, css },
  { id: '078', slug: 'scan-marker-texture', title: 'Scan — marker detail texture', html: s078, css },
  { id: '079', slug: 'scan-routine', title: 'Scan — your routine', html: s079, css },
  { id: '080', slug: 'scan-glow-card', title: 'Scan — Glow Card persona', html: s080, css, bg: '#0B1024' },
  { id: '081', slug: 'scan-14-day-progress', title: 'Scan — 14-day progress', html: s081, css },
  { id: '082', slug: 'scan-monthly-report', title: 'Scan — monthly report', html: s082, css },
  { id: '083', slug: 'scan-history', title: 'Scan — history', html: s083, css },
  { id: '084', slug: 'scan-failed-retake', title: 'Scan — failed retake', html: s084, css },
  { id: '085', slug: 'scan-ask-glow-chat', title: 'Scan — Ask Glow chat', html: s085, css },
  { id: '086', slug: 'scan-routine-tracker', title: 'Scan — routine tracker', html: s086, css },
  { id: '087', slug: 'scan-save-report', title: 'Scan — save report', html: s087, css, bg: '#F5F7FB' },
  { id: '088', slug: 'scan-data-consent', title: 'Scan — data & consent', html: s088, css },
  { id: '089', slug: 'scan-who-chooser-sheet', title: 'Scan — who is scanning sheet', html: s089, css: css + homeCss },
];
