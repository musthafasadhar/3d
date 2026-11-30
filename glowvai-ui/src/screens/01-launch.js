// 001–023 · Launch, welcome, onboarding, auth, profile setup, location, permissions
const L = require('../lib');
const { icon, statusBar, homeInd, wordmark, blob, packshot, P, photo, char, glowBg, numpad, avatar } = L;

/* ------------------------------------------------------------ helpers */
const css = `
@font-face{font-family:'NotoTe';src:url('../assets/fonts/indic/telugu.woff2') format('woff2');font-weight:700}
@font-face{font-family:'NotoDe';src:url('../assets/fonts/indic/deva.woff2') format('woff2');font-weight:700}
@font-face{font-family:'NotoTa';src:url('../assets/fonts/indic/tamil.woff2') format('woff2');font-weight:700}
@font-face{font-family:'NotoKa';src:url('../assets/fonts/indic/kannada.woff2') format('woff2');font-weight:700}
.h1{font-family:var(--f-display);font-weight:700;font-size:30px;line-height:1.04;letter-spacing:-.04em}
.h2{font-weight:800;font-size:26px;line-height:1.12;letter-spacing:-.04em}
.lead{font-size:14.5px;font-weight:500;color:var(--muted);line-height:1.5;margin-top:8px}
.foot{position:absolute;left:16px;right:16px;bottom:34px}
.bubble{position:absolute;border-radius:50%;overflow:hidden;box-shadow:0 18px 30px -14px rgba(0,30,110,.35),inset 0 0 0 1px rgba(255,255,255,.6)}
.bubble img{width:100%;height:100%;object-fit:cover}
.bubble::after{content:"";position:absolute;inset:0;border-radius:50%;background:radial-gradient(60% 45% at 32% 22%,rgba(255,255,255,.75),rgba(255,255,255,0) 70%),radial-gradient(80% 80% at 70% 85%,rgba(255,255,255,0) 60%,rgba(255,255,255,.35) 100%);box-shadow:inset 0 -6px 14px rgba(255,255,255,.35),inset 0 2px 2px rgba(255,255,255,.8)}
.dots{display:flex;gap:6px}
.dots i{display:block;height:6px;width:6px;border-radius:3px;background:#D5DBE6}
.dots i.on{width:22px;background:#0050FF}
.seg{display:flex;gap:5px;flex:1}
.seg i{flex:1;height:5px;border-radius:3px;background:#E1E6EF}
.seg i.on{background:#0050FF}
.otp{display:flex;gap:9px}
.otp .b{width:50px;height:60px;border-radius:15px;background:#fff;border:1.5px solid #E6E9F0;display:flex;align-items:center;justify-content:center;font-size:26px;font-weight:800;letter-spacing:-.02em}
.otp .b.focus{border-color:#0050FF;box-shadow:0 0 0 4px rgba(0,80,255,.1)}
.otp .b.ok{border-color:#B9CFFF;background:#F1F5FF;color:#0034AA}
.otp .b.err{border-color:#E5484D;background:#FFF5F5;color:#C4262B}
.caret{display:inline-block;width:2px;height:24px;background:#0050FF;border-radius:1px;margin-left:1px;vertical-align:middle}
.akbd{position:absolute;left:0;right:0;bottom:0;background:#D3D7DF;padding:8px 3px 40px;z-index:60}
.akbd .r{display:flex;justify-content:center;gap:6px;margin-bottom:11px}
.akbd .k{width:33px;height:44px;border-radius:6px;background:#fff;box-shadow:0 1px 0 rgba(0,0,0,.28);display:flex;align-items:center;justify-content:center;font-size:22px;font-weight:400;color:#111;font-family:system-ui,sans-serif}
.akbd .k.fn{background:#ABB1BC;width:44px}
.gchip{display:inline-flex;align-items:center;gap:7px;height:42px;padding:0 15px 0 12px;border-radius:999px;background:#fff;border:1.5px solid #E6E9F0;font-size:13.5px;font-weight:700;color:#3A4152}
.gchip.on{background:#0050FF;border-color:#0050FF;color:#fff;box-shadow:0 8px 18px -8px rgba(0,80,255,.6)}
.opt{display:flex;align-items:center;gap:14px;padding:14px 16px;border-radius:18px;background:#fff;border:1.5px solid #E6E9F0}
.opt.on{border-color:#0050FF;background:#F4F7FF;box-shadow:0 0 0 4px rgba(0,80,255,.08)}
.field{background:#fff;border:1.5px solid #E6E9F0;border-radius:16px;padding:9px 14px 10px}
.field .fl{font-size:11px;font-weight:700;color:#6B7385}
.field .fv{font-size:15px;font-weight:600;margin-top:2px;color:#151A25}
.field.focus{border-color:#0050FF;box-shadow:0 0 0 4px rgba(0,80,255,.1)}
`;

const W = (o = {}) => `${statusBar(o.light)}`;
const skipBtn = (light) => `<div style="height:34px;padding:0 14px;border-radius:999px;display:flex;align-items:center;font-size:13.5px;font-weight:700;${light ? 'background:rgba(255,255,255,.18);color:#fff;border:1px solid rgba(255,255,255,.3)' : 'background:#fff;color:#3A4152;border:1px solid #E6E9F0'}">Skip</div>`;
const backBtn = () => `<div class="iconbtn bg" style="border-radius:14px">${icon('arrow-left', 21, '#151A25', 2.2)}</div>`;

function stepTop(n, total = 4, o = {}) {
  return `<div class="row gap12" style="padding:6px 16px 0">${backBtn()}<div class="seg">${Array.from({ length: total }, (_, i) => `<i class="${i < n ? 'on' : ''}"></i>`).join('')}</div>${o.skip === false ? '<div style="width:40px"></div>' : `<span class="f13 w7 muted" style="width:40px;text-align:right">Skip</span>`}</div>`;
}

function alphaKbd() {
  const row = (s) => `<div class="r">${s.split('').map((c) => `<div class="k">${c}</div>`).join('')}</div>`;
  return `<div class="akbd">${row('qwertyuiop')}${row('asdfghjkl')}
  <div class="r"><div class="k fn">${icon('arrow-big-up', 20, '#111', 1.8)}</div>${'zxcvbnm'.split('').map((c) => `<div class="k">${c}</div>`).join('')}<div class="k fn">${icon('delete', 20, '#111', 1.8)}</div></div>
  <div class="r" style="margin-bottom:0"><div class="k fn" style="width:88px;font-size:15px">123</div><div class="k" style="width:186px;font-size:15px;color:#555">space</div><div class="k" style="width:88px;font-size:15px;background:#0050FF;color:#fff">done</div></div>
  </div>`;
}

function bubble(x, y, s, inner, bg = '#fff') {
  return `<div class="bubble" style="left:${x}px;top:${y}px;width:${s}px;height:${s}px;background:${bg}">${inner}</div>`;
}
const pbub = (x, y, s, p, bg) => bubble(x, y, s, `<div style="width:100%;height:100%;display:flex;align-items:flex-end;justify-content:center;padding-bottom:${s * .06}px">${packshot(p, s * .82)}</div>`, bg || p.tint);
const ibub = (x, y, s, img, pos = 'center') => bubble(x, y, s, `<img src="${img}" style="object-position:${pos}">`);

function flag() {
  return `<svg width="22" height="16" viewBox="0 0 22 16" style="border-radius:3px;display:block;box-shadow:0 0 0 1px #E6E9F0"><rect width="22" height="16" fill="#fff"/><rect width="22" height="5.33" fill="#FF9933"/><rect y="10.67" width="22" height="5.33" fill="#138808"/><circle cx="11" cy="8" r="2.1" fill="none" stroke="#000080" stroke-width=".7"/></svg>`;
}

/* -------------------------------------------------------- 001 splash */
const s001 = `${glowBg('#0036D9', '#2F72FF', '#8FDCFF')}
<div style="position:absolute;inset:0;background:radial-gradient(70% 45% at 50% 46%,rgba(255,255,255,.22),rgba(255,255,255,0) 70%)"></div>
<div style="position:absolute;left:50%;top:50%;width:520px;height:520px;margin:-260px 0 0 -260px;border-radius:50%;border:1px solid rgba(255,255,255,.12)"></div>
<div style="position:absolute;left:50%;top:50%;width:380px;height:380px;margin:-190px 0 0 -190px;border-radius:50%;border:1px solid rgba(255,255,255,.16)"></div>
<div style="position:absolute;left:50%;top:50%;width:250px;height:250px;margin:-125px 0 0 -125px;border-radius:50%;border:1px solid rgba(255,255,255,.22)"></div>
${statusBar(true)}
<div class="col" style="position:absolute;left:0;right:0;top:300px;align-items:center">
  ${blob(108, 'happy')}
  <div style="margin-top:22px">${wordmark(54, '#fff', '#8FDCFF')}</div>
  <div class="f14 w6" style="color:rgba(255,255,255,.82);margin-top:12px;letter-spacing:.01em">Beauty, <span class="serif" style="font-size:18px">understood.</span></div>
</div>
<div class="col" style="position:absolute;left:0;right:0;bottom:56px;align-items:center;gap:10px;color:rgba(255,255,255,.7)">
  <div class="row gap6">${[1, 0.55, 0.3].map((o) => `<i style="width:7px;height:7px;border-radius:50%;background:#fff;opacity:${o}"></i>`).join('')}</div>
  <span class="f11 w7" style="letter-spacing:.14em">MADE IN VIJAYAWADA</span>
</div>${homeInd(true)}`;

/* ------------------------------------------------ 002 brand reveal */
const s002 = `<div style="position:absolute;inset:0;background:#fff;overflow:hidden">
  <div style="position:absolute;width:340px;height:340px;border-radius:50%;background:#8FDCFF;filter:blur(90px);opacity:.45;top:-120px;right:-140px"></div>
  <div style="position:absolute;width:320px;height:320px;border-radius:50%;background:#3D7BFF;filter:blur(100px);opacity:.25;bottom:-90px;left:-140px"></div>
</div>
${statusBar()}
<div class="col" style="position:absolute;left:0;right:0;top:250px;align-items:center;text-align:center;padding:0 30px">
  <div style="width:96px;height:96px;border-radius:30px;background:linear-gradient(160deg,#1A63FF,#0040E6);display:flex;align-items:center;justify-content:center;box-shadow:0 24px 40px -18px rgba(0,64,230,.7),inset 0 1px 0 rgba(255,255,255,.35)">${blob(70, 'happy', { cheeks: false })}</div>
  <div style="margin-top:28px">${wordmark(50)}</div>
  <div style="font-family:var(--f-display);font-weight:700;font-size:21px;line-height:1.2;letter-spacing:-.03em;margin-top:16px;color:#151A25">The Beauty Destination<br>for Every Indian</div>
  <div class="row gap6" style="margin-top:22px;flex-wrap:wrap;justify-content:center">
    ${[['scan-face', 'AI skin scan'], ['sparkles', 'Matched picks'], ['zap', 'Express delivery']].map(([i, t]) => `<span class="row gap6" style="height:32px;padding:0 12px;border-radius:999px;background:#F1F5FF;color:#0034AA;font-size:12px;font-weight:700">${icon(i, 14, '#0050FF', 2.4)}${t}</span>`).join('')}
  </div>
</div>
<div class="col" style="position:absolute;left:60px;right:60px;bottom:64px;align-items:center;gap:10px">
  <div class="progress" style="width:140px;height:4px"><i style="width:68%"></i></div>
  <span class="f11 w6 muted2">Setting up your beauty space…</span>
</div>${homeInd()}`;

/* ------------------------------------------------------- 003 welcome */
const s003 = `<div style="position:absolute;inset:0;background:linear-gradient(180deg,#EAF1FF 0%,#F7F9FD 52%,#fff 100%)"></div>
<div style="position:absolute;width:300px;height:300px;border-radius:50%;background:#8FDCFF;filter:blur(90px);opacity:.4;top:80px;left:40px"></div>
${statusBar()}
<div style="position:absolute;left:0;right:0;top:30px;height:430px">
  ${ibub(-34, 86, 108, photo('w-white'), '50% 25%')}
  ${pbub(70, 30, 74, P.niacin)}
  ${ibub(150, 52, 96, photo('m-hero'), '50% 18%')}
  ${pbub(254, 20, 70, P.lip)}
  ${ibub(300, 88, 112, photo('w-smile'), '50% 22%')}
  ${pbub(-10, 214, 86, P.spf)}
  ${ibub(78, 156, 132, photo('w-hero-pink'), '50% 28%')}
  ${ibub(214, 160, 120, photo('m-hoodie'), '50% 22%')}
  ${pbub(330, 226, 78, P.mBeardoil)}
  ${ibub(14, 312, 90, photo('w-denim'), '50% 25%')}
  ${pbub(110, 300, 70, P.hydrator)}
  ${ibub(250, 290, 92, photo('m-glasses'), '50% 22%')}
  ${pbub(340, 330, 62, P.mist)}
  <div class="bubble" style="left:157px;top:268px;width:76px;height:76px;background:rgba(255,255,255,.85);display:flex;align-items:center;justify-content:center;box-shadow:0 18px 34px -12px rgba(0,40,140,.4)">${blob(50, 'happy', { cheeks: false })}</div>
</div>
<div style="position:absolute;left:24px;right:24px;top:462px">
  <div class="h1" style="font-size:32px">Don't just buy beauty.<br><span class="serif" style="font-size:40px;color:#0050FF">Understand</span> it.</div>
  <div class="lead">Scan your skin in 30 seconds, get products matched to you, delivered in minutes.</div>
</div>
<div class="foot" style="bottom:34px">
  <div class="btn btn-primary">${icon('smartphone', 20, '#fff', 2.2)}Continue with phone</div>
  <div class="btn btn-ghost" style="margin-top:10px"><span style="width:22px;height:22px;border-radius:50%;background:#F1F3F8;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:13px;color:#3A4152">G</span>Continue with Google</div>
  <div class="f11 muted w5" style="text-align:center;margin-top:14px;line-height:1.5">By continuing you agree to our <b style="color:#3A4152">Terms</b> and <b style="color:#3A4152">Privacy Policy</b>.<br><span class="blue w7">Browse as guest</span></div>
</div>${homeInd()}`;

/* -------------------------------------------------- onboarding shell */
function onboard(n, visual, title, body, o = {}) {
  return `<div style="position:absolute;inset:0;background:${o.bg || 'linear-gradient(180deg,#E3ECFF 0%,#EEF3FF 60%,#fff 100%)'}"></div>
  ${o.deco || ''}
  ${statusBar(o.light)}
  <div class="row between" style="padding:6px 16px 0;position:relative;z-index:3">${wordmark(22, o.light ? '#fff' : '#0050FF')}${skipBtn(o.light)}</div>
  <div style="position:absolute;left:0;right:0;top:100px;height:440px">${visual}</div>
  <div style="position:absolute;left:0;right:0;bottom:0;height:322px;background:#fff;border-radius:32px 32px 0 0;padding:26px 24px 0;box-shadow:0 -10px 30px -18px rgba(0,30,110,.25)">
    <div class="dots">${[0, 1, 2].map((i) => `<i class="${i === n ? 'on' : ''}"></i>`).join('')}</div>
    <div class="h1" style="margin-top:16px;font-size:29px">${title}</div>
    <div class="lead">${body}</div>
    <div class="row gap10" style="position:absolute;left:24px;right:24px;bottom:38px">
      ${n > 0 ? `<div class="btn btn-ghost" style="width:58px;flex:none">${icon('arrow-left', 21, '#151A25', 2.2)}</div>` : ''}
      <div class="btn btn-primary" style="flex:1">${o.cta || 'Next'}${icon('arrow-right', 19, '#fff', 2.4)}</div>
    </div>
  </div>${homeInd()}`;
}

const metric = (x, y, ic, t, v, c) => `<div class="glass-light row gap8" style="position:absolute;left:${x}px;top:${y}px;height:46px;padding:0 12px 0 7px;border-radius:15px;box-shadow:0 12px 24px -12px rgba(0,30,110,.35)">
  <span style="width:32px;height:32px;border-radius:10px;background:${c};display:flex;align-items:center;justify-content:center">${icon(ic, 16, '#fff', 2.4)}</span>
  <div class="col"><span class="f10 w7 muted">${t}</span><span class="f15 w8 tnum" style="line-height:1.1">${v}<span class="f10 muted w7">/100</span></span></div></div>`;

const ob1v = `<div style="position:absolute;left:83px;top:10px;width:224px;height:320px;border-radius:34px;overflow:hidden;box-shadow:0 30px 50px -24px rgba(0,30,110,.55);border:5px solid #fff">
    <img src="${photo('w-white')}" style="width:100%;height:100%;object-fit:cover;object-position:50% 18%">
    <div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,40,140,.08),rgba(0,40,140,.35))"></div>
    <svg style="position:absolute;inset:0" width="214" height="310" viewBox="0 0 214 310"><ellipse cx="107" cy="118" rx="62" ry="82" fill="none" stroke="#fff" stroke-width="2.4" stroke-dasharray="7 6" opacity=".9"/>
    ${[[80, 92], [134, 92], [107, 124], [86, 152], [128, 152], [107, 172], [70, 120], [144, 120], [107, 70]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="2.6" fill="#8FDCFF"/>`).join('')}
    <path d="M80 92 L107 124 L134 92 M86 152 L107 124 L128 152 M70 120 L86 152 M144 120 L128 152 M107 70 L80 92 M107 70 L134 92 M86 152 L107 172 L128 152" stroke="#8FDCFF" stroke-width="1" fill="none" opacity=".75"/></svg>
    <div class="glass row gap6" style="position:absolute;left:50%;transform:translateX(-50%);bottom:16px;height:32px;padding:0 12px;border-radius:999px;color:#fff;font-size:12px;font-weight:700;white-space:nowrap">${icon('scan-face', 15, '#fff', 2.4)}Scanning · 18s</div>
  </div>
  ${metric(18, 46, 'droplet', 'Hydration', 72, '#3D7BFF')}
  ${metric(262, 110, 'waves', 'Texture', 81, '#16B3BF')}
  ${metric(10, 216, 'sun', 'Tone', 68, '#F5A524')}
  ${metric(258, 262, 'sparkles', 'Clarity', 77, '#7A5CFF')}`;

const mcard = (x, y, rot, p, m, z) => `<div style="position:absolute;left:${x}px;top:${y}px;width:150px;transform:rotate(${rot}deg);background:#fff;border-radius:22px;padding:8px 8px 12px;box-shadow:0 22px 40px -20px rgba(0,30,110,.45);z-index:${z}">
    <div style="height:132px;border-radius:16px;background:${p.tint};display:flex;align-items:flex-end;justify-content:center;position:relative">${packshot(p, 118)}
    <span class="row gap4" style="position:absolute;left:8px;top:8px;height:22px;padding:0 8px;border-radius:7px;background:linear-gradient(90deg,#0050FF,#3D7BFF);color:#fff;font-size:10.5px;font-weight:800">${icon('sparkles', 11, '#fff', 2.5)}${m}% match</span></div>
    <div class="f12 w7" style="margin-top:8px;line-height:1.3;padding:0 4px">${p.name}</div>
    <div class="row between" style="margin-top:6px;padding:0 4px"><span class="w8 f14">₹${p.price}</span><span style="height:26px;padding:0 10px;border-radius:8px;border:1.5px solid #0050FF;color:#0050FF;font-size:11px;font-weight:800;display:flex;align-items:center">ADD</span></div></div>`;
const ob2v = `<div class="glass-light row gap10" style="position:absolute;left:24px;top:4px;padding:8px 14px 8px 8px;border-radius:999px;box-shadow:0 12px 24px -14px rgba(0,30,110,.35);z-index:5">${avatar(photo('w-smile'), 38)}<div class="col"><span class="f12 w8">Combination skin</span><span class="f11 muted w6">Oily T-zone · mild dark spots</span></div></div>
  ${mcard(26, 100, -6, P.niacin, 96, 2)}${mcard(208, 96, 5, P.ceramide, 92, 1)}${mcard(118, 200, -1, P.spf, 90, 3)}
  <div class="glass-light row gap6" style="position:absolute;right:20px;top:50px;height:34px;padding:0 12px;border-radius:999px;font-size:11.5px;font-weight:700;color:#B42318;z-index:5;box-shadow:0 12px 24px -14px rgba(0,30,110,.35)">${icon('ban', 14, '#E5484D', 2.4)}Skipped 41 not-for-you</div>`;

const ob3v = `<div style="position:absolute;left:18px;right:18px;top:0;height:330px;border-radius:30px;overflow:hidden;background:#EEF2F7;box-shadow:0 26px 46px -26px rgba(0,30,110,.5);border:5px solid #fff">
  ${mapSvg(344, 320, { route: true })}
  <div class="glass-light row gap8" style="position:absolute;left:12px;top:12px;height:40px;padding:0 12px 0 6px;border-radius:14px">
    <span style="width:30px;height:30px;border-radius:10px;background:#0050FF;display:flex;align-items:center;justify-content:center">${icon('zap', 16, '#FFE15A', 2.6)}</span><div class="col"><span class="f10 w7 muted">EXPRESS</span><span class="f14 w8" style="line-height:1.1">14 min</span></div></div>
  <div class="row gap10" style="position:absolute;left:12px;right:12px;bottom:12px;background:#fff;border-radius:18px;padding:10px 12px;box-shadow:0 10px 24px -12px rgba(0,30,110,.4)">
    ${avatar(photo('m-smile'), 40)}
    <div style="flex:1;min-width:0"><div class="f13 w8">Ravi is on the way</div><div class="f11 muted w6">Partner store · 2.1 km away</div></div>
    <span style="width:36px;height:36px;border-radius:12px;background:#E7F8F0;display:flex;align-items:center;justify-content:center">${icon('phone', 17, '#0E9F6E', 2.4)}</span>
  </div>
</div>
<div class="row gap6" style="position:absolute;right:30px;top:316px;height:34px;padding:0 12px;border-radius:999px;background:#FFF6E5;color:#8A5300;font-size:11.5px;font-weight:800;box-shadow:0 10px 20px -12px rgba(140,80,0,.5)">${icon('truck', 14, '#B7791F', 2.4)}Outside Express zone? Tomorrow</div>`;

/* map used on onboarding + location screens */
function mapSvg(w, h, o = {}) {
  const sx = w / 390, sy = h / 600;
  return `<svg width="${w}" height="${h}" viewBox="0 0 390 600" preserveAspectRatio="xMidYMid slice" style="position:absolute;inset:0">
  <rect width="390" height="600" fill="#EEF2F7"/>
  ${[[20, 30, 110, 90], [150, 20, 90, 70], [270, 40, 110, 80], [30, 150, 80, 110], [140, 140, 110, 90], [280, 160, 90, 120], [10, 300, 120, 80], [160, 260, 90, 100], [290, 320, 90, 90], [40, 410, 100, 90], [170, 400, 120, 70], [300, 440, 80, 90], [20, 520, 140, 70], [200, 500, 90, 90]].map(([x, y, a, b]) => `<rect x="${x}" y="${y}" width="${a}" height="${b}" rx="8" fill="#E3E8F0"/>`).join('')}
  <rect x="150" y="150" width="80" height="60" rx="10" fill="#D8EFD9"/><rect x="40" y="420" width="70" height="50" rx="10" fill="#D8EFD9"/>
  <path d="M-20 560 C 80 520, 140 600, 260 560 S 380 590, 420 560 L420 620 L-20 620z" fill="#CFE3F7"/>
  <g stroke="#fff" stroke-linecap="round" fill="none">
    <path d="M0 125 H390" stroke-width="14"/><path d="M0 285 H390" stroke-width="10"/><path d="M0 395 C 120 380, 260 410, 390 390" stroke-width="12"/>
    <path d="M135 0 V600" stroke-width="12"/><path d="M262 0 V520" stroke-width="10"/><path d="M0 0 L390 520" stroke-width="16"/>
  </g>
  <g stroke="#FFE7A3" stroke-linecap="round" fill="none"><path d="M0 0 L390 520" stroke-width="6"/></g>
  <circle cx="199" cy="265" r="26" fill="#fff"/><circle cx="199" cy="265" r="18" fill="#D8EFD9"/>
  <text x="199" y="306" text-anchor="middle" font-family="Plus Jakarta Sans" font-weight="700" font-size="10" fill="#8A93A6">BENZ CIRCLE</text>
  <text x="70" y="118" font-family="Plus Jakarta Sans" font-weight="700" font-size="9" fill="#9AA1B2">MG ROAD</text>
  <text x="290" y="380" font-family="Plus Jakarta Sans" font-weight="700" font-size="9" fill="#9AA1B2">ELURU RD</text>
  <text x="300" y="585" font-family="Plus Jakarta Sans" font-weight="700" font-size="10" fill="#7FA7D6" font-style="italic">Krishna river</text>
  <text x="168" y="186" font-family="Plus Jakarta Sans" font-weight="600" font-size="8" fill="#6FA675">Park</text>
  ${o.route ? `<path d="M70 470 C 100 420, 130 400, 135 340 S 180 290, 199 265 S 250 200, 300 150" stroke="#0050FF" stroke-width="6" fill="none" stroke-linecap="round"/>
  <path d="M70 470 C 100 420, 130 400, 135 340" stroke="#fff" stroke-width="2" stroke-dasharray="1 7" fill="none" stroke-linecap="round"/>
  <circle cx="70" cy="470" r="12" fill="#151A25"/><path d="M64 470 h12 M70 464 v12" stroke="#fff" stroke-width="0"/>
  <g transform="translate(58,458)"><rect width="24" height="24" rx="8" fill="#151A25"/><path d="M6 10h12l-1.4 8H7.4z M9 10a3 3 0 0 1 6 0" stroke="#fff" stroke-width="1.6" fill="none" stroke-linejoin="round"/></g>
  <g transform="translate(180,300)"><circle r="16" fill="#0050FF" opacity=".18"/><circle r="10" fill="#0050FF"/><circle r="4" fill="#fff"/></g>
  <g transform="translate(300,150)"><path d="M0 -26 C 14 -26 20 -15 20 -8 C 20 6 0 18 0 18 C 0 18 -20 6 -20 -8 C -20 -15 -14 -26 0 -26z" fill="#E5484D"/><circle cy="-8" r="7" fill="#fff"/></g>` : ''}
  </svg>`;
}

/* ------------------------------------------------------- 007 language */
const langs = [
  ['English', 'English', 'Hello', "'Plus Jakarta Sans'", true],
  ['తెలుగు', 'Telugu', 'నమస్కారం', 'NotoTe'],
  ['हिन्दी', 'Hindi', 'नमस्ते', 'NotoDe'],
  ['தமிழ்', 'Tamil', 'வணக்கம்', 'NotoTa'],
  ['ಕನ್ನಡ', 'Kannada', 'ನಮಸ್ಕಾರ', 'NotoKa'],
];
const s007 = `${statusBar()}
<div class="row gap12" style="padding:6px 16px 0">${backBtn()}</div>
<div style="padding:18px 20px 0">
  <div class="row gap10"><span style="width:44px;height:44px;border-radius:14px;background:#E9F0FF;display:flex;align-items:center;justify-content:center">${icon('languages', 22, '#0050FF', 2.2)}</span></div>
  <div class="h2" style="margin-top:14px">Choose your language</div>
  <div class="lead" style="margin-top:6px">Shop, scan and chat with support in the language you're most comfortable with.</div>
</div>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;padding:20px 16px 0">
  ${langs.map(([n, e, g, f, on]) => `<div style="height:116px;border-radius:20px;padding:14px;position:relative;overflow:hidden;background:${on ? 'linear-gradient(150deg,#0046F0,#2F72FF)' : '#fff'};border:1.5px solid ${on ? '#0050FF' : '#E6E9F0'};color:${on ? '#fff' : '#151A25'};${on ? 'box-shadow:0 16px 30px -16px rgba(0,64,230,.8)' : ''}">
    ${on ? '<div style="position:absolute;right:-30px;top:-30px;width:110px;height:110px;border-radius:50%;background:#8FDCFF;filter:blur(30px);opacity:.6"></div>' : ''}
    <div class="row between" style="position:relative"><span class="f12 w7" style="opacity:${on ? .85 : .55}">${e}</span>${on ? `<span style="width:24px;height:24px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center">${icon('check', 15, '#0050FF', 3)}</span>` : '<span class="radio"></span>'}</div>
    <div style="font-family:${f};font-weight:700;font-size:27px;letter-spacing:${on ? '-.03em' : '0'};position:relative;margin-top:14px;line-height:1.2">${n}</div>
    <div style="font-family:${f};font-weight:700;font-size:12px;opacity:${on ? .8 : .5};position:relative;margin-top:2px">${g}</div>
  </div>`).join('')}
  <div style="height:116px;border-radius:20px;padding:14px;border:1.5px dashed #D5DBE6;display:flex;flex-direction:column;justify-content:space-between;background:#FAFBFD">
    <span style="width:32px;height:32px;border-radius:10px;background:#F1F3F8;display:flex;align-items:center;justify-content:center">${icon('plus', 17, '#6B7385', 2.4)}</span>
    <div><div class="f13 w8">More coming soon</div><div class="f11 muted w6 mt4">Malayalam, Marathi, Bengali</div></div>
  </div>
</div>
<div class="foot"><div class="btn btn-primary">Continue in English</div><div class="f12 muted w6" style="text-align:center;margin-top:12px">${icon('settings', 13, '#9AA1B2', 2.2)} Change anytime in Profile › Settings</div></div>${homeInd()}`;

/* ---------------------------------------------------- 008–012 auth */
function phoneScreen(filled) {
  return `${statusBar()}
  <div class="row gap12" style="padding:6px 16px 0">${backBtn()}<span style="flex:1"></span><span class="row gap4 f12 w7 muted">${icon('circle-help', 15, '#6B7385', 2.2)}Help</span></div>
  <div style="padding:20px 20px 0">
    <div class="h2">Enter your mobile number</div>
    <div class="lead" style="margin-top:6px">We'll text you a 6-digit code. No passwords, ever.</div>
    <div class="row gap8" style="margin-top:22px">
      <div class="input row gap8" style="width:98px;flex:none;padding:0 12px">${flag()}<span class="w8">+91</span>${icon('chevron-down', 15, '#9AA1B2', 2.4)}</div>
      <div class="input focus" style="flex:1;font-size:19px;font-weight:700;letter-spacing:.04em">${filled ? `<span class="tnum">98480 22146</span><span class="caret"></span><span style="flex:1"></span>${icon('circle-check', 20, '#0E9F6E', 2.4)}` : `<span class="caret" style="margin-left:0"></span><span class="ph tnum" style="font-weight:600;letter-spacing:.04em">98XXX XXXXX</span>`}</div>
    </div>
    ${filled ? `<div class="row gap12" style="margin-top:16px;padding:14px;border-radius:16px;background:#F1FBF6;border:1px solid #D3F0E1">
      <span style="width:36px;height:36px;border-radius:11px;background:#0E9F6E;display:flex;align-items:center;justify-content:center">${icon('message-circle', 19, '#fff', 2.3)}</span>
      <div style="flex:1"><div class="f13 w8">Order updates on WhatsApp</div><div class="f11 muted w6 mt4">Tracking, invoices & scan reports. No spam.</div></div><span class="toggle on" style="background:#0E9F6E"></span></div>`
      : `<div class="row gap8 f12 w6 muted" style="margin-top:14px">${icon('shield-check', 15, '#0E9F6E', 2.3)}Your number stays private — riders see a masked number.</div>`}
  </div>
  <div style="position:absolute;left:16px;right:16px;bottom:${filled ? 290 : 290}px">
    <div class="btn ${filled ? 'btn-primary' : 'btn-disabled'}">Get OTP${filled ? icon('arrow-right', 19, '#fff', 2.4) : ''}</div>
  </div>
  ${numpad()}${homeInd()}`;
}

function otpScreen(state) {
  const vals = state === 'empty' ? ['', '', '', '', '', ''] : state === 'err' ? ['4', '8', '2', '9', '1', '7'] : ['4', '8', '2', '9', '1', '3'];
  const boxes = vals.map((v, i) => {
    let cls = '';
    if (state === 'empty' && i === 0) cls = 'focus';
    if (state === 'ok') cls = 'ok';
    if (state === 'err') cls = 'err';
    return `<div class="b ${cls} tnum">${v || (state === 'empty' && i === 0 ? '<span class="caret"></span>' : '')}</div>`;
  }).join('');
  const sms = state === 'ok' ? `<div class="glass-light" style="position:absolute;left:10px;right:10px;top:54px;z-index:20;border-radius:22px;padding:12px 14px;display:flex;gap:12px;align-items:center;background:rgba(248,249,252,.92);box-shadow:0 20px 40px -16px rgba(0,20,60,.35)">
      <span style="width:38px;height:38px;border-radius:10px;background:#34C759;display:flex;align-items:center;justify-content:center">${icon('message-circle', 21, '#fff', 2.4)}</span>
      <div style="flex:1;min-width:0"><div class="row between"><span class="f13 w8">Messages</span><span class="f11 muted w6">now</span></div><div class="f12 w5 ellipsis" style="color:#3A4152;margin-top:1px"><b>482913</b> is your Glowvai login code. Don't share it. –GLOWVAI</div></div></div>` : '';
  return `${statusBar()}${sms}
  <div class="row gap12" style="padding:6px 16px 0">${backBtn()}</div>
  <div style="padding:20px 20px 0">
    <div class="h2">Enter the 6-digit code</div>
    <div class="lead" style="margin-top:6px">Sent to <b style="color:#151A25">+91 98480 22146</b> · <span class="blue w7">Edit</span></div>
    <div class="otp" style="margin-top:24px">${boxes}</div>
    ${state === 'empty' ? `<div class="row between" style="margin-top:18px"><span class="f13 w6 muted">Didn't get it? Resend in <b class="tnum" style="color:#151A25">00:24</b></span></div>
      <div class="row gap10" style="margin-top:16px;padding:12px 14px;border-radius:16px;background:#fff;border:1px solid #E6E9F0"><span style="width:32px;height:32px;border-radius:10px;background:#E7F8F0;display:flex;align-items:center;justify-content:center">${icon('message-circle', 17, '#0E9F6E', 2.3)}</span><span class="f13 w7" style="flex:1">Get the code on WhatsApp</span>${icon('chevron-right', 18, '#9AA1B2', 2.4)}</div>` : ''}
    ${state === 'ok' ? `<div class="row gap8" style="margin-top:18px"><span class="row gap6" style="height:30px;padding:0 12px;border-radius:999px;background:#E7F8F0;color:#0E9F6E;font-size:12px;font-weight:800">${icon('check-check', 15, '#0E9F6E', 2.6)}Auto-filled from SMS</span></div>` : ''}
    ${state === 'err' ? `<div class="row gap8" style="margin-top:16px;padding:12px 14px;border-radius:14px;background:#FDEDEE;color:#B42318"><span>${icon('circle-alert', 18, '#E5484D', 2.4)}</span><span class="f13 w7" style="flex:1">That code didn't match. 2 tries left.</span></div>
      <div class="row between" style="margin-top:16px"><span class="f13 w6 muted">Didn't get the code?</span><span class="row gap4 f13 w8 blue">${icon('rotate-ccw', 15, '#0050FF', 2.4)}Resend code</span></div>` : ''}
  </div>
  ${state === 'ok' ? `<div class="col center" style="position:absolute;left:0;right:0;top:420px;gap:14px">
      <div style="position:relative;width:72px;height:72px"><svg width="72" height="72" viewBox="0 0 72 72" style="position:absolute;inset:0"><circle cx="36" cy="36" r="31" stroke="#E3ECFF" stroke-width="6" fill="none"/><circle cx="36" cy="36" r="31" stroke="#0050FF" stroke-width="6" fill="none" stroke-dasharray="130 200" stroke-linecap="round" transform="rotate(-90 36 36)"/></svg><div style="position:absolute;inset:11px">${blob(50, 'happy', { cheeks: false })}</div></div>
      <div class="f15 w8">Verifying you…</div><div class="f12 muted w6">Hang tight, this takes a second</div></div>
    <div class="foot"><div class="btn btn-primary" style="opacity:.55">Verifying…</div></div>` : `<div style="position:absolute;left:16px;right:16px;bottom:290px"><div class="btn ${state === 'err' ? 'btn-ghost' : 'btn-disabled'}" style="${state === 'err' ? 'border-color:#E5484D;color:#E5484D' : ''}">${state === 'err' ? 'Try again' : 'Verify'}</div></div>${numpad()}`}
  ${homeInd()}`;
}

/* ------------------------------------------------- 013–016 profile */
const s013 = `${statusBar()}${stepTop(1, 4, { skip: false })}
<div style="padding:22px 20px 0">
  <div class="row gap10"><div style="width:52px;height:52px;border-radius:18px;background:linear-gradient(160deg,#E3ECFF,#F1F5FF);display:flex;align-items:center;justify-content:center">${blob(40, 'happy', { cheeks: false })}</div>
  <div class="glass-light" style="padding:9px 13px;border-radius:4px 16px 16px 16px;background:#F1F5FF;border:1px solid #E3ECFF;font-size:13px;font-weight:600;color:#0034AA">Hi! I'm Glow, your skin buddy 👋</div></div>
  <div class="h2" style="margin-top:20px">What should we call you?</div>
  <div class="lead" style="margin-top:6px">So your reports and picks feel like yours.</div>
  <div class="label" style="margin-top:22px">Your name</div>
  <div class="input focus" style="font-size:17px">Lakshmi Priya<span class="caret" style="height:22px"></span><span style="flex:1"></span>${icon('circle-x', 19, '#9AA1B2', 2)}</div>
  <div class="row gap6 f12 muted w6" style="margin-top:10px">${icon('lock', 13, '#9AA1B2', 2.2)}Only first name shows on your Glow Card</div>
</div>
<div style="position:absolute;left:16px;right:16px;bottom:304px"><div class="btn btn-primary">Continue${icon('arrow-right', 19, '#fff', 2.4)}</div></div>
${alphaKbd()}${homeInd()}`;

const expCard = (img, pos, title, sub, on, tags) => `<div style="flex:1;border-radius:24px;overflow:hidden;position:relative;height:352px;border:${on ? '3px solid #0050FF' : '1.5px solid #E6E9F0'};${on ? 'box-shadow:0 18px 32px -16px rgba(0,64,230,.7)' : ''}">
  <img src="${img}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:${pos}">
  <div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,0) 40%,rgba(5,15,45,.82) 100%)"></div>
  <span style="position:absolute;top:12px;right:12px;width:28px;height:28px;border-radius:50%;${on ? 'background:#0050FF' : 'background:rgba(10,20,50,.35);border:2px solid #fff'};display:flex;align-items:center;justify-content:center">${on ? icon('check', 16, '#fff', 3) : ''}</span>
  <div style="position:absolute;left:14px;right:12px;bottom:14px;color:#fff"><div class="w8 f20" style="letter-spacing:-.03em">${title}</div><div class="f11 w6" style="opacity:.85;margin-top:2px">${sub}</div>
  <div class="row gap4" style="margin-top:8px;flex-wrap:wrap">${tags.map((t) => `<span class="glass" style="height:20px;padding:0 7px;border-radius:999px;font-size:9.5px;font-weight:700;display:inline-flex;align-items:center">${t}</span>`).join('')}</div></div></div>`;
const s014 = `${statusBar()}${stepTop(2)}
<div style="padding:20px 20px 0"><div class="h2">Shop the beauty that's <span class="serif" style="font-size:31px;color:#0050FF">you</span></div>
<div class="lead" style="margin-top:6px">We'll tailor your home banners, deals and picks. Everything stays open to everyone.</div></div>
<div class="row gap10" style="padding:18px 16px 0">
  ${expCard(photo('w-white'), '50% 12%', 'For her', 'Skincare, makeup & hair', true, ['Serums', 'Lipsticks', 'Kajal'])}
  ${expCard(photo('m-hero'), '55% 15%', 'For him', 'Grooming & skincare', false, ['Beard', 'Face wash', 'Trimmers'])}
</div>
<div class="opt" style="margin:10px 16px 0">
  <div class="row" style="flex:none">${avatar(photo('w-denim'), 34)}<span style="margin-left:-12px">${avatar(photo('m-glasses'), 34)}</span><span style="margin-left:-12px;width:34px;height:34px;border-radius:50%;background:#E9F0FF;display:flex;align-items:center;justify-content:center;box-shadow:0 0 0 2px #fff">${blob(24, 'happy', { cheeks: false })}</span></div>
  <div style="flex:1"><div class="f14 w8">Show me everything</div><div class="f11 muted w6">A mixed feed for every skin & style</div></div><span class="radio"></span>
</div>
<div class="row gap6 f12 muted w6" style="padding:12px 20px 0">${icon('refresh-cw', 13, '#9AA1B2', 2.2)}Switch anytime from Profile</div>
<div class="foot"><div class="btn btn-primary">Continue${icon('arrow-right', 19, '#fff', 2.4)}</div></div>${homeInd()}`;

const goals = [
  ['Acne & breakouts', 'circle-dot', true], ['Dark spots', 'sun', true], ['Dullness', 'sparkles', false], ['Dryness', 'droplet', true],
  ['Oily T-zone', 'droplets', false], ['Tanning', 'sun-medium', false], ['Open pores', 'grip', false], ['Fine lines', 'waves', false],
  ['Dark circles', 'moon', false], ['Sensitivity', 'shield', false], ['Hair fall', 'wind', false], ['Uneven tone', 'contrast', false],
];
const s015 = `${statusBar()}${stepTop(3)}
<div style="padding:20px 20px 0"><div class="h2">What would you love to fix first?</div>
<div class="lead" style="margin-top:6px">Pick up to 3. Your routine and home picks will focus on these.</div></div>
<div class="row" style="flex-wrap:wrap;gap:9px;padding:20px 16px 0">
  ${goals.map(([t, i, on]) => `<span class="gchip ${on ? 'on' : ''}">${icon(i, 16, on ? '#fff' : '#0050FF', 2.3)}${t}</span>`).join('')}
</div>
<div class="row gap12" style="margin:22px 16px 0;padding:14px;border-radius:18px;background:linear-gradient(140deg,#EEF3FF,#F6F9FF);border:1px solid #E3ECFF">
  <div style="flex:none">${blob(46, 'think')}</div>
  <div class="f13 w6" style="color:#2A3A66;line-height:1.45">Nice combo, Lakshmi. Acne + dark spots + dryness usually means a <b>gentle</b> routine — no harsh scrubs. I'll keep that in mind.</div>
</div>
<div class="foot"><div class="row between f12 w7" style="margin-bottom:12px"><span class="muted">3 of 3 selected</span><span class="blue">Clear</span></div><div class="btn btn-primary">Continue${icon('arrow-right', 19, '#fff', 2.4)}</div></div>${homeInd()}`;

const stypes = [
  ['Oily', 'Shiny by afternoon, visible pores', '#E1F6F4', 'droplets', '#008896'],
  ['Dry', 'Feels tight, flaky patches', '#E8F3FF', 'snowflake', '#2C7BE5'],
  ['Combination', 'Oily T-zone, dry cheeks', '#F2EEFF', 'contrast', '#6B4EFF', true],
  ['Normal', 'Balanced, rarely reacts', '#E7F8F0', 'smile', '#0E9F6E'],
  ['Sensitive', 'Stings or reddens easily', '#FFEFF4', 'shield', '#D6336C'],
];
const s016 = `${statusBar()}${stepTop(4)}
<div style="padding:20px 20px 0"><div class="h2">How does your skin usually feel?</div>
<div class="lead" style="margin-top:6px">A quick guess is fine — your scan will confirm it.</div></div>
<div class="col gap8" style="padding:18px 16px 0">
  ${stypes.map(([t, s, bg, i, c, on]) => `<div class="opt ${on ? 'on' : ''}" style="padding:11px 14px"><span style="width:42px;height:42px;border-radius:13px;background:${bg};display:flex;align-items:center;justify-content:center;flex:none">${icon(i, 20, c, 2.2)}</span><div style="flex:1"><div class="f15 w8">${t}</div><div class="f12 muted w6">${s}</div></div><span class="radio ${on ? 'on' : ''}"></span></div>`).join('')}
  <div class="opt" style="padding:11px 14px;border-style:dashed;background:#FAFBFD"><span style="width:42px;height:42px;border-radius:13px;background:#E9F0FF;display:flex;align-items:center;justify-content:center;flex:none">${icon('scan-face', 20, '#0050FF', 2.2)}</span><div style="flex:1"><div class="f15 w8">Not sure</div><div class="f12 muted w6">Let the 30-second scan decide</div></div>${icon('chevron-right', 18, '#9AA1B2', 2.4)}</div>
</div>
<div class="foot"><div class="btn btn-primary">Continue${icon('arrow-right', 19, '#fff', 2.4)}</div></div>${homeInd()}`;

/* ------------------------------------------------- 017–021 location */
const locVisual = `<div style="position:absolute;left:50%;top:0;transform:translateX(-50%);width:300px;height:300px">
  <div style="position:absolute;inset:0;border-radius:50%;overflow:hidden;border:6px solid #fff;box-shadow:0 30px 60px -30px rgba(0,40,140,.6)">${mapSvg(288, 288, { route: false })}
    <div style="position:absolute;inset:0;background:radial-gradient(circle at 50% 50%,rgba(0,80,255,.14) 0,rgba(0,80,255,.14) 70px,transparent 71px)"></div>
    <div style="position:absolute;left:50%;top:50%;width:140px;height:140px;margin:-70px 0 0 -70px;border-radius:50%;border:2px solid rgba(0,80,255,.35)"></div></div>
  <div style="position:absolute;left:50%;top:50%;transform:translate(-50%,-78%)"><svg width="54" height="68" viewBox="0 0 54 68"><path d="M27 2C41 2 52 13 52 27C52 45 27 66 27 66S2 45 2 27C2 13 13 2 27 2z" fill="#0050FF"/><circle cx="27" cy="27" r="11" fill="#fff"/></svg></div>
  <div class="row gap8" style="position:absolute;right:-16px;top:30px;background:#fff;border-radius:16px;padding:8px 12px 8px 8px;box-shadow:0 16px 30px -14px rgba(0,30,110,.4)"><span style="width:30px;height:30px;border-radius:10px;background:#0050FF;display:flex;align-items:center;justify-content:center">${icon('zap', 15, '#FFE15A', 2.6)}</span><div class="col"><span class="f10 w7 muted">EXPRESS</span><span class="f13 w8">14 min</span></div></div>
  <div class="row gap8" style="position:absolute;left:-20px;bottom:36px;background:#fff;border-radius:16px;padding:8px 12px 8px 8px;box-shadow:0 16px 30px -14px rgba(0,30,110,.4)"><span style="width:30px;height:30px;border-radius:10px;background:#E7F8F0;display:flex;align-items:center;justify-content:center">${icon('store', 15, '#0E9F6E', 2.4)}</span><div class="col"><span class="f10 w7 muted">NEAREST STORE</span><span class="f13 w8">1.2 km away</span></div></div>
</div>`;
const s017 = `<div style="position:absolute;inset:0;background:linear-gradient(180deg,#E3ECFF 0%,#F5F7FB 55%,#fff 100%)"></div>${statusBar()}
<div class="row gap12" style="padding:6px 16px 0">${backBtn()}</div>
<div style="position:absolute;left:0;right:0;top:120px;height:320px">${locVisual}</div>
<div style="position:absolute;left:24px;right:24px;top:458px">
  <div class="h1" style="font-size:28px">Find stores that deliver to you in <span class="serif" style="font-size:34px;color:#0050FF">minutes</span></div>
  <div class="col gap10" style="margin-top:18px">
    ${[['bike', 'Express delivery from partner stores nearby'], ['badge-check', 'Only shows products in stock around you'], ['lock', 'Used only for delivery — never shared or sold']].map(([i, t]) => `<div class="row gap10"><span style="width:28px;height:28px;border-radius:9px;background:#E9F0FF;display:flex;align-items:center;justify-content:center;flex:none">${icon(i, 15, '#0050FF', 2.3)}</span><span class="f13 w6" style="color:#3A4152">${t}</span></div>`).join('')}
  </div>
</div>
<div class="foot"><div class="btn btn-primary">${icon('locate-fixed', 19, '#fff', 2.3)}Allow location access</div><div class="btn" style="margin-top:6px;color:#0050FF;height:46px;font-size:15px">Enter address manually</div></div>${homeInd()}`;

const s018 = `${s017}<div class="scrim" style="background:rgba(8,14,32,.38)"></div>
<div style="position:absolute;left:45px;right:45px;top:200px;z-index:80;border-radius:16px;overflow:hidden;background:rgba(242,242,247,.96);backdrop-filter:blur(30px);text-align:center;font-family:system-ui,-apple-system,sans-serif">
  <div style="padding:18px 16px 14px">
    <div style="font-size:16px;font-weight:600;line-height:1.3;color:#000">Allow “Glowvai” to use your location?</div>
    <div style="font-size:12.5px;color:#222;line-height:1.38;margin-top:6px">Glowvai uses your location to show partner stores and Express delivery times near you.</div>
  </div>
  <div style="height:150px;position:relative;overflow:hidden;margin:0 14px 12px;border-radius:12px">${mapSvg(272, 150, { route: false })}
    <div style="position:absolute;left:50%;top:50%;width:60px;height:60px;margin:-30px 0 0 -30px;border-radius:50%;background:rgba(0,122,255,.2)"></div>
    <div style="position:absolute;left:50%;top:50%;width:16px;height:16px;margin:-8px 0 0 -8px;border-radius:50%;background:#007AFF;border:3px solid #fff;box-shadow:0 1px 4px rgba(0,0,0,.3)"></div>
    <div style="position:absolute;left:8px;top:8px;background:rgba(255,255,255,.95);border-radius:999px;padding:4px 10px;font-size:11px;font-weight:600;color:#007AFF;display:flex;gap:4px;align-items:center">${icon('navigation', 11, '#007AFF', 2.6)}Precise: On</div>
  </div>
  ${['Allow Once', 'Allow While Using App', "Don't Allow"].map((t) => `<div style="border-top:.5px solid rgba(60,60,67,.3);height:44px;display:flex;align-items:center;justify-content:center;font-size:16px;color:#007AFF">${t}</div>`).join('')}
</div>`;

const s019 = `<div style="position:absolute;inset:0;overflow:hidden">${mapSvg(390, 844, { route: false })}</div>
${statusBar()}
<div class="row gap8" style="position:absolute;left:16px;right:16px;top:54px;z-index:5">
  <div class="iconbtn" style="background:#fff;border-radius:14px;box-shadow:var(--sh-2)">${icon('arrow-left', 21, '#151A25', 2.2)}</div>
  <div class="row gap8" style="flex:1;height:46px;background:#fff;border-radius:14px;padding:0 14px;box-shadow:var(--sh-2)">${icon('search', 18, '#6B7385', 2.2)}<span class="f14 w5 muted">Search area, street, landmark</span></div>
</div>
<div style="position:absolute;left:50%;top:300px;transform:translateX(-50%);z-index:4" class="col center">
  <div style="background:#151A25;color:#fff;border-radius:14px;padding:9px 14px;text-align:center;box-shadow:0 14px 30px -12px rgba(0,0,0,.5);white-space:nowrap"><div class="f13 w8">Your order will be delivered here</div><div class="f11 w5" style="opacity:.7;margin-top:1px">Move the pin to your exact door</div></div>
  <svg width="14" height="8" viewBox="0 0 14 8"><path d="M0 0h14L7 8z" fill="#151A25"/></svg>
  <svg width="46" height="60" viewBox="0 0 54 68" style="margin-top:4px"><path d="M27 2C41 2 52 13 52 27C52 45 27 66 27 66S2 45 2 27C2 13 13 2 27 2z" fill="#0050FF"/><circle cx="27" cy="27" r="10" fill="#fff"/></svg>
  <div style="width:14px;height:5px;border-radius:50%;background:rgba(0,0,0,.25);margin-top:1px"></div>
</div>
<div style="position:absolute;left:50%;top:372px;transform:translateX(-50%);width:96px;height:96px;border-radius:50%;background:rgba(0,80,255,.1);border:1.5px solid rgba(0,80,255,.3)"></div>
<div class="row gap6" style="position:absolute;left:50%;transform:translateX(-50%);top:500px;height:40px;padding:0 16px;border-radius:999px;background:#fff;color:#0050FF;font-size:13.5px;font-weight:800;box-shadow:var(--sh-2);white-space:nowrap;z-index:4">${icon('locate-fixed', 17, '#0050FF', 2.4)}Use current location</div>
<div class="sheet" style="height:250px;padding-top:20px;box-shadow:0 -12px 30px -16px rgba(0,30,110,.35)">
  <div class="f11 w8 muted" style="letter-spacing:.06em">DELIVERING TO</div>
  <div class="row gap12" style="margin-top:10px"><span style="width:44px;height:44px;border-radius:14px;background:#E9F0FF;display:flex;align-items:center;justify-content:center;flex:none">${icon('map-pin', 22, '#0050FF', 2.3)}</span>
  <div style="flex:1;min-width:0"><div class="f17 w8" style="font-size:17px;letter-spacing:-.02em">Vambay Colony, A Block</div><div class="f12 muted w6 mt4">Ajit Singh Nagar, Vijayawada, Andhra Pradesh 520015</div></div>
  <span class="f13 w8 blue">Change</span></div>
  <div class="row gap6" style="margin-top:12px"><span class="pill" style="background:#E7F8F0;color:#0E9F6E;height:24px;font-size:11px">${icon('zap', 11, '#0E9F6E', 2.8)} EXPRESS · 14 MIN</span><span class="pill" style="background:#F1F3F8;color:#3A4152;height:24px;font-size:11px">3 PARTNER STORES NEARBY</span></div>
  <div class="btn btn-primary" style="margin-top:16px">Confirm & add details</div>
</div>${homeInd()}`;

const s020 = `${statusBar()}
<div class="row gap12" style="padding:6px 16px 0">${backBtn()}<div style="flex:1"><div class="w8 f17" style="font-size:17px;letter-spacing:-.02em">Add address details</div><div class="f12 muted w6">Helps the rider find you faster</div></div></div>
<div style="margin:12px 16px 0;height:104px;border-radius:20px;overflow:hidden;position:relative;border:1px solid #E6E9F0">${mapSvg(358, 104, { route: false })}
  <div style="position:absolute;left:50%;top:50%;transform:translate(-50%,-80%)"><svg width="30" height="38" viewBox="0 0 54 68"><path d="M27 2C41 2 52 13 52 27C52 45 27 66 27 66S2 45 2 27C2 13 13 2 27 2z" fill="#0050FF"/><circle cx="27" cy="27" r="10" fill="#fff"/></svg></div>
  <div class="row gap8" style="position:absolute;left:10px;right:10px;bottom:10px;background:rgba(255,255,255,.95);border-radius:12px;padding:7px 10px">${icon('map-pin', 15, '#0050FF', 2.4)}<span class="f12 w7 ellipsis" style="flex:1">Vambay Colony, A Block, Ajit Singh Nagar</span><span class="f12 w8 blue">Edit pin</span></div></div>
<div class="col gap10" style="padding:14px 16px 0">
  <div class="field focus"><div class="fl">House / Flat / Floor *</div><div class="fv">A8, FF6 — First floor<span class="caret" style="height:18px"></span></div></div>
  <div class="field"><div class="fl">Apartment / Building</div><div class="fv">A Block, Vambay Colony</div></div>
  <div class="field"><div class="fl">Nearby landmark (optional)</div><div class="fv">Opp. Water tank, near Sai Baba temple</div></div>
  <div class="row gap10"><div class="field" style="flex:1"><div class="fl">Receiver's name</div><div class="fv">Lakshmi Priya</div></div><div class="field" style="flex:1"><div class="fl">Phone</div><div class="fv tnum">98480 22146</div></div></div>
</div>
<div style="padding:16px 16px 0"><div class="label">Save as</div>
  <div class="row gap6">${[['house', 'Home', true], ['building-2', 'Office'], ['graduation-cap', 'Hostel'], ['map-pin', 'Other']].map(([i, t, on]) => `<span class="chip ${on ? 'on-blue' : ''}" style="height:36px;padding:0 11px;gap:5px">${icon(i, 15, on ? '#0050FF' : '#6B7385', 2.3)}${t}</span>`).join('')}</div>
  <div class="row gap10" style="margin-top:14px"><span class="check on">${icon('check', 14, '#fff', 3.2)}</span><span class="f13 w6" style="color:#3A4152">Leave at the door if I'm not available</span></div>
  <div class="label" style="margin-top:16px">Note for the rider</div>
  <div class="row gap6" style="flex-wrap:wrap">${[['bell-off', "Don't ring the bell", true], ['phone', 'Call on arrival'], ['shield', 'Leave with security'], ['dog', 'Pet at home']].map(([i, t, on]) => `<span class="chip ${on ? 'on-blue' : ''}" style="height:32px;font-size:12px;padding:0 10px;gap:5px">${icon(i, 13, on ? '#0050FF' : '#6B7385', 2.3)}${t}</span>`).join('')}</div>
</div>
<div class="foot"><div class="btn btn-primary">Save address</div></div>${homeInd()}`;

const s021 = `<div style="position:absolute;inset:0;background:linear-gradient(180deg,#D6F1EC 0%,#EAF6F3 42%,#F5F7FB 62%)"></div>
<div style="position:absolute;width:300px;height:300px;border-radius:50%;background:#fff;filter:blur(60px);opacity:.6;top:110px;left:45px"></div>
${statusBar()}
<div class="row gap12" style="padding:6px 16px 0;position:relative">${backBtn()}</div>
<img src="${char('hoodie-boy.png')}" style="position:absolute;left:50%;transform:translateX(-50%);top:92px;height:330px;filter:drop-shadow(0 24px 30px rgba(0,60,60,.25))">
<div class="row gap6" style="position:absolute;left:24px;top:132px;background:#fff;border-radius:14px;padding:8px 12px;box-shadow:0 12px 24px -14px rgba(0,30,60,.4);font-size:12px;font-weight:700">${icon('map-pin-off', 15, '#E5484D', 2.4)}Gannavaram</div>
<div style="position:absolute;left:0;right:0;top:396px;bottom:0;background:#fff;border-radius:32px 32px 0 0;padding:26px 20px 0;box-shadow:0 -12px 30px -20px rgba(0,30,60,.3)">
  <div class="h2" style="font-size:25px">Express isn't in Gannavaram <span class="serif" style="font-size:30px;color:#0050FF">yet</span></div>
  <div class="lead" style="margin-top:6px">We're live across 38 areas in Vijayawada and growing every week. You can still order with standard delivery.</div>
  <div class="row gap12" style="margin-top:16px;padding:14px;border-radius:18px;background:#FFF8EB;border:1px solid #FDE7BF">
    <span style="width:42px;height:42px;border-radius:13px;background:#fff;display:flex;align-items:center;justify-content:center;flex:none">${icon('truck', 21, '#B7791F', 2.2)}</span>
    <div style="flex:1"><div class="f14 w8">Standard delivery available</div><div class="f12 w6" style="color:#8A5300;margin-top:2px">Tomorrow by 8 PM · free above ₹299</div></div>${icon('chevron-right', 18, '#B7791F', 2.4)}
  </div>
  <div style="position:absolute;left:16px;right:16px;bottom:34px">
    <div class="btn btn-primary">${icon('bell-ring', 19, '#fff', 2.2)}Notify me when Express arrives</div>
    <div class="btn" style="margin-top:4px;color:#0050FF;height:46px;font-size:15px">Try a different address</div>
  </div>
</div>${homeInd()}`;

/* ---------------------------------------------- 022 notifications */
const notif = (x, y, w, ic, bg, t, s, time, rot = 0, op = 1) => `<div class="glass-light" style="position:absolute;left:${x}px;top:${y}px;width:${w}px;border-radius:20px;padding:11px 12px;display:flex;gap:10px;align-items:center;transform:rotate(${rot}deg);opacity:${op};background:rgba(255,255,255,.82);box-shadow:0 18px 36px -18px rgba(0,30,110,.45)">
  <span style="width:38px;height:38px;border-radius:12px;background:${bg};display:flex;align-items:center;justify-content:center;flex:none">${ic}</span>
  <div style="flex:1;min-width:0"><div class="row between"><span class="f12 w8">${t}</span><span class="f10 muted w6">${time}</span></div><div class="f11 w5 ellipsis" style="color:#3A4152;margin-top:1px">${s}</div></div></div>`;
const s022 = `<div style="position:absolute;inset:0;background:linear-gradient(170deg,#0036D9 0%,#2F72FF 58%,#EAF1FF 58.2%,#fff 100%)"></div>
<div style="position:absolute;width:300px;height:300px;border-radius:50%;background:#8FDCFF;filter:blur(80px);opacity:.55;top:-80px;right:-100px"></div>
${statusBar(true)}
<div class="row between" style="padding:6px 16px 0;position:relative">${wordmark(22, '#fff')}${skipBtn(true)}</div>
<div style="position:absolute;left:0;right:0;top:110px;height:390px">
  ${notif(30, 20, 320, `<span style="display:flex">${blob(30, 'happy', { cheeks: false })}</span>`, 'linear-gradient(160deg,#1A63FF,#0040E6)', 'Glowvai', 'Ravi is 2 min away with your order 🛵', 'now', -2, .96)}
  ${notif(20, 106, 340, icon('timer', 19, '#fff', 2.3), '#E5484D', 'Price drop · ends in 30 min', 'Clarity Pop Niacinamide Serum is now ₹449', '5m ago', 1.5)}
  ${notif(38, 194, 316, icon('scan-face', 19, '#fff', 2.3), '#7A5CFF', 'Your 14-day check-in', 'Rescan to see how your hydration improved', '1d ago', -1)}
  ${notif(56, 278, 280, icon('gift', 19, '#fff', 2.3), '#0E9F6E', 'Glow Cash credited', '+₹50 · Priya joined with your link', '2d ago', 2, .8)}
</div>
<div style="position:absolute;left:24px;right:24px;top:530px">
  <div class="h1" style="font-size:28px">Never miss your order, <span class="serif" style="font-size:34px;color:#0050FF">or</span> your deals</div>
  <div class="lead">Live delivery updates, scan reminders and price drops on things you saved. Max 1 promo a day.</div>
</div>
<div class="foot"><div class="btn btn-primary">${icon('bell', 19, '#fff', 2.2)}Turn on notifications</div><div class="btn" style="margin-top:4px;color:#6B7385;height:44px;font-size:15px">Maybe later</div></div>${homeInd()}`;

/* ---------------------------------------------------- 023 all set */
const confetti = Array.from({ length: 34 }, (_, i) => {
  const x = (i * 71) % 390, y = 60 + ((i * 113) % 380), r = (i * 47) % 180;
  if (x > 20 && x < 370 && y > 200 && y < 350) return '';
  if (x > 120 && x < 270 && y > 80 && y < 220) return '';
  const c = ['#FFE15A', '#8FDCFF', '#FF9EC4', '#fff', '#7FD4A8'][i % 5];
  return i % 3 === 0 ? `<i style="position:absolute;left:${x}px;top:${y}px;width:7px;height:7px;border-radius:50%;background:${c};opacity:.9"></i>` : `<i style="position:absolute;left:${x}px;top:${y}px;width:${6 + (i % 3) * 3}px;height:4px;border-radius:2px;background:${c};transform:rotate(${r}deg);opacity:.9"></i>`;
}).join('');
const s023 = `<div style="position:absolute;inset:0;background:linear-gradient(170deg,#0036D9 0%,#1D63FF 46%,#4C8DFF 64%,#F5F7FB 64.2%)"></div>
<div style="position:absolute;width:320px;height:320px;border-radius:50%;background:#8FDCFF;filter:blur(90px);opacity:.55;top:60px;left:35px"></div>
${confetti}
${statusBar(true)}
<div class="col" style="position:absolute;left:0;right:0;top:92px;align-items:center;text-align:center;color:#fff;padding:0 26px">
  <div style="position:relative">${blob(118, 'happy')}<span style="position:absolute;right:-18px;top:-6px;transform:rotate(14deg)">${icon('sparkles', 28, '#FFE15A', 2.2)}</span></div>
  <div class="h1" style="font-size:32px;margin-top:18px">You're all set,<br><span class="serif" style="font-size:38px">Lakshmi!</span></div>
  <div class="f14 w5" style="opacity:.85;margin-top:8px;line-height:1.45">Here's a little something to start your glow.</div>
</div>
<div style="position:absolute;left:20px;right:20px;top:420px;height:170px;border-radius:24px;background:#fff;box-shadow:0 28px 50px -26px rgba(0,40,140,.6);display:flex;overflow:hidden">
  <div style="width:122px;background:linear-gradient(160deg,#FFE15A,#FFB23F);display:flex;flex-direction:column;align-items:center;justify-content:center;color:#3B1500;position:relative">
    <span class="f11 w8" style="letter-spacing:.1em;opacity:.75">FLAT</span><span class="w8 tnum" style="font-size:40px;letter-spacing:-.05em;line-height:1">₹100</span><span class="f12 w8" style="opacity:.8">OFF</span>
  </div>
  <div style="width:0;border-left:2px dashed #E6E9F0;position:relative"><i style="position:absolute;top:-12px;left:-12px;width:22px;height:22px;border-radius:50%;background:#4C8DFF"></i><i style="position:absolute;bottom:-12px;left:-12px;width:22px;height:22px;border-radius:50%;background:#F5F7FB"></i></div>
  <div style="flex:1;padding:16px 16px 14px;display:flex;flex-direction:column">
    <div class="f11 w8" style="color:#0050FF;letter-spacing:.08em">WELCOME GIFT</div>
    <div class="w8 f16" style="margin-top:4px;line-height:1.3">On your first order above ₹399</div>
    <div class="row between" style="margin-top:auto;height:38px;border-radius:12px;background:#F1F5FF;border:1.5px dashed #B9CFFF;padding:0 10px"><span class="w8 f14" style="letter-spacing:.12em;color:#0034AA">GLOW100</span><span class="row gap4 f12 w8 blue">${icon('copy', 14, '#0050FF', 2.4)}Copy</span></div>
    <div class="f11 muted w6" style="margin-top:8px">Auto-applied at checkout · valid 7 days</div>
  </div>
</div>
<div class="row gap8" style="position:absolute;left:20px;right:20px;top:606px">
  ${[['zap', 'Express in 14 min'], ['shield-check', '14-day promise'], ['badge-check', '100% genuine']].map(([i, t]) => `<div class="row gap6" style="flex:1;height:38px;border-radius:12px;background:#fff;border:1px solid #E6E9F0;justify-content:center;font-size:11px;font-weight:700;color:#3A4152">${icon(i, 14, '#0050FF', 2.3)}${t}</div>`).join('')}
</div>
<div class="foot"><div class="btn btn-primary">Start shopping${icon('arrow-right', 19, '#fff', 2.4)}</div><div class="btn btn-ghost" style="margin-top:10px">${icon('scan-face', 19, '#0050FF', 2.2)}Take my free skin scan first</div></div>${homeInd()}`;

module.exports = [
  { id: '001', slug: 'splash', title: 'Splash', html: s001, css },
  { id: '002', slug: 'splash-brand-reveal', title: 'Splash — brand reveal', html: s002, css },
  { id: '003', slug: 'welcome', title: 'Welcome', html: s003, css },
  { id: '004', slug: 'onboarding-1-scan', title: 'Onboarding 1 — Scan', html: onboard(0, ob1v, 'Your skin, read in <span class="serif" style="font-size:35px;color:#0050FF">30</span> seconds', 'One selfie maps hydration, texture, tone and clarity. Processed on your phone — your photo stays private.'), css },
  { id: '005', slug: 'onboarding-2-match', title: 'Onboarding 2 — Matched products', html: onboard(1, ob2v, 'Picks that actually <span class="serif" style="font-size:35px;color:#0050FF">suit</span> you', 'Every product gets a match score for your skin, with the reason why. Not a fit? We tell you that too.'), css },
  { id: '006', slug: 'onboarding-3-delivery', title: 'Onboarding 3 — Delivery', html: onboard(2, ob3v, 'At your door in <span class="serif" style="font-size:35px;color:#0050FF">minutes</span>', 'Express from partner stores across Vijayawada. Outside the zone? Standard delivery by tomorrow.', { cta: 'Get started' }), css },
  { id: '007', slug: 'language-picker', title: 'Language picker', html: s007, css },
  { id: '008', slug: 'login-phone-empty', title: 'Login — phone empty', html: phoneScreen(false), css },
  { id: '009', slug: 'login-phone-filled', title: 'Login — phone filled', html: phoneScreen(true), css },
  { id: '010', slug: 'otp-empty', title: 'OTP — empty', html: otpScreen('empty'), css },
  { id: '011', slug: 'otp-autofill-verifying', title: 'OTP — auto-filled, verifying', html: otpScreen('ok'), css },
  { id: '012', slug: 'otp-error', title: 'OTP — wrong code', html: otpScreen('err'), css },
  { id: '013', slug: 'setup-name', title: 'Setup — your name', html: s013, css },
  { id: '014', slug: 'setup-experience', title: 'Setup — choose experience', html: s014, css },
  { id: '015', slug: 'setup-skin-goals', title: 'Setup — skin goals', html: s015, css },
  { id: '016', slug: 'setup-skin-type', title: 'Setup — skin type', html: s016, css },
  { id: '017', slug: 'location-pre-permission', title: 'Location — pre-permission', html: s017, css },
  { id: '018', slug: 'location-system-dialog', title: 'Location — system dialog', html: s018, css },
  { id: '019', slug: 'location-map-pin', title: 'Location — confirm pin', html: s019, css },
  { id: '020', slug: 'address-details', title: 'Address details form', html: s020, css },
  { id: '021', slug: 'not-serviceable', title: 'Area not serviceable', html: s021, css },
  { id: '022', slug: 'notifications-pre-prompt', title: 'Notifications pre-prompt', html: s022, css },
  { id: '023', slug: 'all-set-welcome-gift', title: 'All set — welcome gift', html: s023, css },
];
