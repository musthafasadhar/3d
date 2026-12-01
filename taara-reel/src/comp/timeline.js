// =============================================================================
// TAARA ERP — "Attendance is not a tick-mark" reel. All times = output seconds.
// =============================================================================
const IC = {
  users: '<svg viewBox="0 0 24 24" fill="none" stroke="#0e4b38" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
  trend: '<svg viewBox="0 0 24 24" fill="none" stroke="#0e4b38" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 17l6-6 4 4 8-8"/><path d="M14 7h7v7"/></svg>',
  grid: '<svg viewBox="0 0 24 24" fill="none" stroke="#0e4b38" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/></svg>',
  alert: '<svg viewBox="0 0 24 24" fill="none" stroke="#dc2626" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10.3 3.9L1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4M12 17h.01"/></svg>',
  chat: '<svg viewBox="0 0 24 24" fill="none" stroke="#0e4b38" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>',
  report: '<svg viewBox="0 0 24 24" fill="none" stroke="#0e4b38" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h5"/></svg>',
  check: '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>',
  x: '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg>',
  cursor: '<svg viewBox="0 0 24 24"><path d="M4 2l16 9-7 2-3 7z" fill="#14241e" stroke="#fff" stroke-width="1.5" stroke-linejoin="round"/></svg>',
  heart: '<svg viewBox="0 0 24 24"><path d="M12 21s-7.5-4.6-10-9.3C.4 8.5 2.3 4.5 6.2 4.5c2.2 0 3.8 1.3 4.8 2.8 1-1.5 2.6-2.8 4.8-2.8 3.9 0 5.8 4 4.2 7.2C19.5 16.4 12 21 12 21z" fill="#ef4444"/></svg>',
};

// ---------------------------------------------------------------- 0.00 HOOK
// Big keyword sits BEHIND her head (person matte), small words in front.
Stack({ layer: 'back', t0: 0.0, t1: 1.06, y: 292, out: 'u', lines: [
  { txt: 'attendance', st: 'big', at: -0.16, from: 'z', size: 140 },
]});
Stack({ layer: 'front', t0: 0.0, t1: 1.06, y: 292, out: 'u', lines: [
  { txt: 'while building', st: 'sm', at: -0.14, from: 'l', dy: -118 },
  { txt: 'in Taara,', st: 'serif', at: 0.36, from: 'r', dy: 112, size: 104 },
]});

// ---------------------------------------------------------------- B1 1.10–2.50  Attendance feature (real UI)
Scene({ t0: 1.08, t1: 2.50, enter: 'up', exit: 'up', inDur: 0.24, update(t, lt) {
  S(B1.eb, { y: K(t, 1.14, .3, 30, 0), o: pr(t, 1.14, .15) });
  S(B1.h1, { x: K(t, 1.16, .32, -80, 0), bx: K(t, 1.16, .25, 30, 0), o: pr(t, 1.16, .1) });
  S(B1.h2, { x: K(t, 1.24, .34, 90, 0), bx: K(t, 1.24, .25, 30, 0), o: pr(t, 1.24, .1) });
  S(B1.sw, { clip: `inset(0 ${100 - 100 * E.out3(pr(t, 1.42, .4))}% 0 0)` });
  const c = E.out5(pr(t, 1.12, .55));
  S(B1.dash, { persp: 1400, rx: L(28, 6, c) - 3 * pr(t, 1.6, 1.0), y: L(300, 0, c), s: L(.86, 1, c) + .03 * pr(t, 1.6, 1), o: cl(pr(t, 1.12, .12)) });
  const c2 = E.out5(pr(t, 1.36, .5));
  S(B1.reg, { persp: 1400, rx: L(20, 4, c2), r: -2.5, y: L(500, 0, c2), x: 30, o: pr(t, 1.36, .1) });
  S(B1.live, { s: 1 + .08 * Math.sin(lt * 14), o: pr(t, 1.5, .1) });
}});
const B1 = {};
(() => {
  const r = COMPONENTS[COMPONENTS.length - 1].root;
  el('div', 'paperbg', r);
  B1.eb = el('div', 'abs eyebrow', r, '<i></i>Taara ERP · Attendance'); B1.eb.style.cssText += 'left:0;width:1080px;justify-content:center;top:250px';
  B1.h1 = el('div', 'abs h-serif', r, 'Building'); B1.h1.style.cssText += 'left:0;width:1080px;text-align:center;top:318px;font-size:104px';
  B1.h2 = el('div', 'abs h-ital', r, 'attendance.'); B1.h2.style.cssText += 'left:0;width:1080px;text-align:center;top:420px;font-size:150px';
  B1.sw = el('div', 'abs', r, '<svg width="520" height="40" viewBox="0 0 520 40"><path d="M6 26 C 140 8, 330 6, 514 22" stroke="#e2b84c" stroke-width="9" fill="none" stroke-linecap="round"/></svg>');
  B1.sw.style.cssText += 'left:280px;top:585px';
  B1.dash = el('div', 'abs card', r, '<img src="assets/att_dash.png">'); B1.dash.style.cssText += 'left:50px;top:690px;width:980px;transform-origin:50% 0%';
  B1.reg = el('div', 'abs card', r, '<img src="assets/att_register.png">'); B1.reg.style.cssText += 'left:70px;top:1180px;width:940px;transform-origin:50% 0%';
  B1.live = el('div', 'abs pill', r, '<i style="width:14px;height:14px;border-radius:50%;background:#10b981;display:inline-block;box-shadow:0 0 0 7px rgba(16,185,129,.25)"></i>Live attendance');
  B1.live.style.cssText += 'left:690px;top:650px;background:#0e4b38;color:#fff;font-size:28px;box-shadow:0 14px 30px -10px rgba(14,75,56,.6)';
})();

// ---------------------------------------------------------------- 2.50–4.12  "we asked one simple question"
Stack({ t0: 2.52, t1: 4.08, y: 1300, lines: [
  { txt: 'we asked one', st: 'sm', at: 2.55, from: 'l' },
  { txt: 'simple', st: 'big', at: 2.86, from: 'r' },
  { txt: 'question.', st: 'serif', at: 3.30, from: 'l' },
]});
Stack({ t0: 4.12, t1: 4.42, y: 1300, out: 'blur', lines: [{ txt: 'just…', st: 'sm', at: 4.12, from: 'pop', size: 74 }] });

// ---------------------------------------------------------------- B2 4.45–7.30  Present / Absent roll call
const ROWS = [['Rahul Sharma', 'SCH-8A-01', 'P', 4.58], ['Sneha Patel', 'SCH-8A-02', 'P', 4.70], ['Amit Kumar', 'SCH-8A-03', 'A', 5.18],
  ['Pooja Gupta', 'SCH-8A-04', 'P', 4.82], ['Rohit Jain', 'SCH-8A-05', 'P', 4.94], ['Sanya Jain', 'SCH-8A-06', 'P', 5.30]];
const B2 = {};
Scene({ t0: 4.45, t1: 7.30, enter: 'right', exit: 'left', inDur: .22, update(t, lt) {
  S(B2.h1, { x: K(t, 4.50, .22, -120, 0), bx: K(t, 4.5, .2, 30, 0), o: pr(t, 4.5, .08) });
  S(B2.or, { s: K(t, 4.86, .25, .3, 1, 'back'), o: pr(t, 4.86, .08) });
  S(B2.h2, { x: K(t, 5.16, .22, 120, 0), bx: K(t, 5.16, .2, 30, 0), o: pr(t, 5.16, .08) });
  const c = E.out5(pr(t, 4.48, .5));
  S(B2.card, { y: L(220, 0, c) - 14 * pr(t, 5, 2.3), s: L(.9, 1, c), o: pr(t, 4.48, .1) });
  B2.rows.forEach((rw, i) => {
    const [, , st, at] = ROWS[i];
    const p = pr(t, at, .18);
    const pill = st === 'P' ? rw.p : rw.a;
    pill.style.background = p > 0 ? (st === 'P' ? '#10b981' : '#ef4444') : '#f1f5f2';
    pill.style.color = p > 0 ? '#fff' : (st === 'P' ? '#0e4b38' : '#b91c1c');
    pill.style.borderColor = p > 0 ? 'transparent' : (st === 'P' ? '#c9dcd2' : '#f3c4c4');
    S(pill, { s: p > 0 ? L(1.35, 1, E.out3(p)) : 1 });
    rw.row.style.background = p > 0 ? (st === 'P' ? 'rgba(16,185,129,.07)' : 'rgba(239,68,68,.08)') : 'transparent';
  });
  // cursor to submit
  const cm = E.io3(pr(t, 5.40, .42));
  S(B2.cur, { x: L(860, 520, cm), y: L(1600, 1352, cm), s: t > 5.84 && t < 5.95 ? .82 : 1, o: pr(t, 5.38, .08) });
  const sub = t >= 5.86;
  B2.btn.innerHTML = sub ? `<span style="width:34px;height:34px;display:inline-block">${IC.check}</span> Submitted` : 'Submit attendance';
  B2.btn.style.background = sub ? '#10b981' : '#0e4b38';
  S(B2.btn, { s: sub ? K(t, 5.86, .22, 1.12, 1) : 1 });
  // "Job done?" question
  S(B2.q1, { y: K(t, 6.56, .25, 80, 0), by: K(t, 6.56, .2, 20, 0), o: pr(t, 6.56, .08) });
  S(B2.q2, { s: K(t, 7.0, .3, .2, 1, 'back'), r: K(t, 7.0, .35, -14, 0), o: pr(t, 7.0, .06) });
}});
(() => {
  const r = COMPONENTS[COMPONENTS.length - 1].root;
  el('div', 'greenbg', r);
  const hw = el('div', 'abs', r); hw.style.cssText = 'left:0;top:200px;width:1080px;display:flex;justify-content:center;align-items:baseline;gap:22px';
  B2.h1 = el('div', 'h-sans', hw, 'Present'); B2.h1.style.cssText = 'color:#fff;font-size:100px';
  B2.or = el('div', 'h-ital', hw, 'or'); B2.or.style.cssText = 'color:#a7f3cf;font-size:96px';
  B2.h2 = el('div', 'h-sans', hw, 'Absent?'); B2.h2.style.cssText = 'color:#ff8a80;font-size:100px';
  B2.card = el('div', 'abs card', r); B2.card.style.cssText += 'left:70px;top:420px;width:940px;padding:40px 40px 36px;transform-origin:50% 0';
  B2.card.innerHTML = `<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:26px">
     <div><div class="eyebrow" style="font-size:22px"><i></i>Morning roll call</div><div style="font:500 62px/1.1 Newsreader;color:#14241e;margin-top:12px">Class 8–A</div></div>
     <div class="pill" style="background:#edf3ef;color:#0e4b38;font-size:26px">Tue · 1 Dec</div></div>`;
  B2.rows = ROWS.map(([n, id]) => {
    const row = el('div', '', B2.card); row.style.cssText = 'display:flex;align-items:center;gap:24px;padding:20px 18px;border-top:2px solid #edf3ef;border-radius:18px';
    const ini = n.split(' ').map(w => w[0]).join('');
    row.innerHTML = `<div style="width:76px;height:76px;border-radius:50%;background:#e2ece6;display:grid;place-items:center;font:700 28px Jakarta;color:#0e4b38">${ini}</div>
      <div style="flex:1"><div style="font:700 36px/1.1 Jakarta;color:#14241e">${n}</div><div class="mono" style="font-size:24px;color:#71877e;margin-top:6px">${id}</div></div>`;
    const mk = (l) => { const p = el('div', 'pill', row, l); p.style.cssText += 'width:84px;height:84px;padding:0;justify-content:center;font-size:36px;border:3px solid;border-radius:22px'; return p; };
    return { row, p: mk('P'), a: mk('A') };
  });
  B2.btn = el('div', 'pill', B2.card, 'Submit attendance'); B2.btn.style.cssText += 'margin-top:28px;width:100%;justify-content:center;height:104px;color:#fff;font-size:36px;border-radius:24px';
  B2.cur = el('div', 'abs', r, IC.cursor); B2.cur.style.cssText += 'left:0;top:0;width:86px;height:86px;filter:drop-shadow(0 8px 12px rgba(0,0,0,.35))';
  const qw = el('div', 'abs', r); qw.style.cssText = 'left:0;top:1600px;width:1080px;display:flex;justify-content:center;align-items:baseline;gap:24px';
  B2.q1 = el('div', 'h-sans', qw, 'Job done'); B2.q1.style.cssText = 'color:#fff;font-size:120px';
  B2.q2 = el('div', 'h-ital', qw, '?'); B2.q2.style.cssText = 'color:#f2d27a;font-size:190px;line-height:.7';
})();

// ---------------------------------------------------------------- 7.30–9.80 question + "Actually… NO."
Stack({ t0: 7.32, t1: 8.70, y: 1290, lines: [
  { txt: 'is the attendance', st: 'sm', at: 7.32, from: 'l' },
  { txt: 'done?', st: 'big', at: 7.80, from: 'r', size: 190 },
]});
Stack({ t0: 8.76, t1: 9.76, y: 1330, out: 'blur', lines: [
  { txt: 'actually…', st: 'serif', at: 8.78, from: 'z', size: 110 },
  { txt: 'no.', st: 'big', cls: 'red', at: 9.36, from: 'pop', size: 300 },
]});

// ---------------------------------------------------------------- 9.80–19.45 LIST (green duotone wall + chips behind her)
Stack({ t0: 9.84, t1: 11.06, y: 1330, lines: [
  { txt: 'attendance', st: 'sm', at: 9.85, from: 'l' },
  { txt: 'management', st: 'mid', at: 10.42, from: 'r', size: 108 },
]});
const CHIPS = [
  ['Student presence', 'Who’s in, every period', IC.users, 11.15, 'L', 0],
  ['Daily trends', 'Day-by-day attendance', IC.trend, 12.95, 'R', 0],
  ['Class-wise records', '6th – 10th, every section', IC.grid, 13.95, 'L', 1],
  ['Absent records', '28 students below 75%', IC.alert, 15.11, 'R', 1],
  ['Parent alerts', 'Instant WhatsApp-style', IC.chat, 16.15, 'L', 2],
  ['Reports', 'Monthly & term-wise', IC.report, 17.29, 'R', 2],
];
const chipEls = CHIPS.map(([a, b, ic, at, side, row]) => {
  const c = el('div', 'abs chip', LAYERS.back, `<div class="ic">${ic}</div><div>${a}<small>${b}</small></div>`);
  c.style.cssText += `top:${190 + row * 150}px;${side === 'L' ? 'left:36px' : 'right:36px'};transform-origin:${side === 'L' ? '0' : '100%'} 50%`;
  return { c, at, side, row };
});
add({ update(t) {
  chipEls.forEach((k, i) => {
    const on = t >= k.at && t < 19.45;
    vis(k.c, on); if (!on) return;
    const p = pr(t, k.at, .3), e = E.out5(p);
    const xo = pr(t, 19.30 + i * .015, .15);
    const dir = k.side === 'L' ? -1 : 1;
    const float = Math.sin((t - k.at) * 2.2 + i) * 6;
    S(k.c, { x: dir * (160 * (1 - e) + 700 * E.in3(xo)), y: float, s: L(.8, 1, e), bx: 30 * (1 - e) + 60 * xo, o: cl(p * 4) * (1 - xo) });
  });
}});
Stack({ t0: 11.13, t1: 12.86, y: 1330, lines: [
  { txt: 'student', st: 'sm', at: 11.15, from: 'l' },
  { txt: 'presence', st: 'big', at: 11.45, from: 'r', size: 134 },
]});

// ---------------------------------------------------------------- B3 12.90–15.05 Daily trends → class-wise
const B3 = {};
Stripes({ t: 12.90, color: '#0e4b38' });
Scene({ t0: 12.90, t1: 15.05, enter: 'none', exit: 'down', inDur: .01, update(t, lt) {
  S(B3.eb, { y: K(t, 12.92, .3, 30, 0), o: pr(t, 12.92, .12) });
  S(B3.h1, { x: K(t, 12.95, .25, -90, 0), bx: K(t, 12.95, .2, 30, 0), o: pr(t, 12.95, .08) });
  S(B3.h2, { x: K(t, 13.28, .25, 90, 0), bx: K(t, 13.28, .2, 30, 0), o: pr(t, 13.28, .08) });
  const d = E.io3(pr(t, 13.0, .75));
  B3.line.style.strokeDashoffset = (1 - d) * B3.len;
  B3.area.style.opacity = .9 * E.out3(pr(t, 13.3, .5));
  const pt = B3.line.getPointAtLength(d * B3.len);
  B3.dot.setAttribute('cx', pt.x); B3.dot.setAttribute('cy', pt.y);
  B3.dot.style.opacity = d > .02 ? 1 : 0;
  S(B3.tip, { x: pt.x - 120, y: pt.y - 140, s: K(t, 13.72, .25, .4, 1, 'back'), o: pr(t, 13.72, .08) });
  S(B3.chart, { y: K(t, 12.92, .45, 120, 0) - 10 * pr(t, 13, 2), o: pr(t, 12.92, .1) });
  // class-wise
  S(B3.h3, { x: K(t, 13.95, .25, -90, 0), bx: K(t, 13.95, .2, 30, 0), o: pr(t, 13.95, .08) });
  S(B3.h4, { x: K(t, 14.25, .25, 90, 0), bx: K(t, 14.25, .2, 30, 0), o: pr(t, 14.25, .08) });
  B3.bars.forEach((b, i) => {
    const p = E.out5(pr(t, 13.98 + i * .07, .45));
    b.bar.style.height = (b.v - 60) * 13 * p + 'px';
    b.lab.style.opacity = pr(t, 14.15 + i * .07, .12);
  });
  S(B3.bw, { y: K(t, 13.92, .4, 80, 0), o: pr(t, 13.92, .1) });
}});
(() => {
  const r = COMPONENTS[COMPONENTS.length - 1].root;
  el('div', 'paperbg', r);
  B3.eb = el('div', 'abs eyebrow', r, '<i></i>Attendance trajectory'); B3.eb.style.cssText += 'left:70px;top:170px';
  const hw = el('div', 'abs', r); hw.style.cssText = 'left:70px;top:220px;display:flex;align-items:baseline;gap:22px';
  B3.h1 = el('div', 'h-sans', hw, 'Daily'); B3.h2 = el('div', 'h-ital', hw, 'trends.');
  B3.chart = el('div', 'abs card', r); B3.chart.style.cssText += 'left:60px;top:390px;width:960px;height:600px;padding:34px';
  const pts = [88.2, 89.5, 87.1, 90.4, 91.2, 89.8, 92.5, 90.9, 93.1, 91.7, 92.8, 94.6, 93.2, 92.1, 94.9, 95.6, 93.8, 94.2];
  const W = 892, H = 470, X = i => 20 + i * (W - 60) / (pts.length - 1), Y = v => H - 40 - (v - 84) / (98 - 84) * (H - 90);
  const dpath = pts.map((v, i) => `${i ? 'L' : 'M'}${X(i).toFixed(1)} ${Y(v).toFixed(1)}`).join(' ');
  B3.chart.innerHTML = `<div style="display:flex;justify-content:space-between;align-items:center"><div style="font:500 44px Newsreader;color:#14241e">Class attendance · this month</div><div class="pill" style="background:#e8f6ed;color:#0e4b38;font-size:24px;padding:12px 20px">Target 90%</div></div>
  <svg width="${W}" height="${H}" style="margin-top:6px;overflow:visible">
   <defs><linearGradient id="ga" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0e4b38" stop-opacity=".35"/><stop offset="1" stop-color="#0e4b38" stop-opacity="0"/></linearGradient></defs>
   ${[86, 90, 94, 98].map(v => `<line x1="0" x2="${W}" y1="${Y(v)}" y2="${Y(v)}" stroke="#e2ece6" stroke-width="2"/><text x="${W - 4}" y="${Y(v) - 8}" text-anchor="end" font-family="Jakarta" font-size="20" fill="#8fa39b">${v}%</text>`).join('')}
   <line x1="0" x2="${W}" y1="${Y(90)}" y2="${Y(90)}" stroke="#10b981" stroke-width="3" stroke-dasharray="10 10"/>
   <path id="b3area" d="${dpath} L${X(pts.length - 1)} ${H - 30} L${X(0)} ${H - 30} Z" fill="url(#ga)"/>
   <path id="b3line" d="${dpath}" fill="none" stroke="#0e4b38" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>
   <circle id="b3dot" r="13" fill="#10b981" stroke="#fff" stroke-width="6"/>
  </svg>`;
  B3.line = B3.chart.querySelector('#b3line'); B3.area = B3.chart.querySelector('#b3area'); B3.dot = B3.chart.querySelector('#b3dot');
  B3.len = B3.line.getTotalLength(); B3.line.style.strokeDasharray = B3.len;
  B3.tip = el('div', 'abs pill', B3.chart, 'Today · 94.2%'); B3.tip.style.cssText += 'left:34px;top:110px;background:#0e4b38;color:#fff;font-size:28px;transform-origin:50% 100%';
  const hw2 = el('div', 'abs', r); hw2.style.cssText = 'left:70px;top:1050px;display:flex;align-items:baseline;gap:22px';
  B3.h3 = el('div', 'h-sans', hw2, 'Class-wise'); B3.h4 = el('div', 'h-ital', hw2, 'records.');
  B3.bw = el('div', 'abs card', r); B3.bw.style.cssText += 'left:60px;top:1210px;width:960px;height:560px;padding:36px 40px;display:flex;align-items:flex-end;justify-content:space-between';
  const cls = [['6–A', 92.4], ['7–B', 88.1], ['8–A', 94.6], ['9–A', 86.7], ['10–A', 91.3]];
  B3.bars = cls.map(([n, v], i) => {
    const col = el('div', '', B3.bw); col.style.cssText = 'display:flex;flex-direction:column;align-items:center;width:140px;gap:12px';
    const lab = el('div', '', col, v + '%'); lab.style.cssText = `font:800 34px Jakarta;color:${i === 2 ? '#10b981' : '#14241e'}`;
    const bar = el('div', '', col); bar.style.cssText = `width:110px;border-radius:18px 18px 8px 8px;background:${i === 2 ? 'linear-gradient(180deg,#34d399,#10b981)' : '#0e4b38'}`;
    const nm = el('div', '', col, n); nm.style.cssText = 'font:700 30px Jakarta;color:#50685e';
    return { bar, lab, v };
  });
})();

// ---------------------------------------------------------------- 15.05–16.10 absent records
Stack({ t0: 15.08, t1: 16.06, y: 1330, lines: [
  { txt: 'absent', st: 'sm', cls: '', at: 15.10, from: 'l', size: 66 },
  { txt: 'records', st: 'big', at: 15.55, from: 'r', size: 146 },
]});

// ---------------------------------------------------------------- B4 16.10–17.90 Parent communication + reports
const B4 = {};
Scene({ t0: 16.10, t1: 17.90, enter: 'up', exit: 'up', inDur: .24, update(t, lt) {
  S(B4.h1, { x: K(t, 16.14, .25, -90, 0), bx: K(t, 16.14, .2, 30, 0), o: pr(t, 16.14, .08) });
  S(B4.h2, { x: K(t, 16.40, .25, 90, 0), bx: K(t, 16.4, .2, 30, 0), o: pr(t, 16.40, .08) });
  S(B4.h3, { y: K(t, 17.28, .22, 50, 0), o: pr(t, 17.28, .08) });
  S(B4.phone, { y: K(t, 16.12, .5, 260, 0) - 12 * pr(t, 16.5, 1.4), r: K(t, 16.12, .5, 6, -3), o: pr(t, 16.12, .1) });
  const n = E.out5(pr(t, 16.32, .4));
  S(B4.note, { y: L(-260, 0, n), s: L(.9, 1, n) + (t > 16.32 && t < 16.5 ? .02 : 0), o: pr(t, 16.32, .1) });
  const n2 = E.out5(pr(t, 16.72, .4));
  S(B4.note2, { y: L(-200, 0, n2), o: pr(t, 16.72, .1) });
  const rp = E.out5(pr(t, 17.29, .35));
  S(B4.rep, { x: L(700, 0, rp), r: L(18, 6, rp), bx: 50 * (1 - rp), o: pr(t, 17.29, .08) });
}});
(() => {
  const r = COMPONENTS[COMPONENTS.length - 1].root;
  el('div', 'greenbg', r);
  const hw = el('div', 'abs', r); hw.style.cssText = 'left:0;width:1080px;top:170px;display:flex;flex-direction:column;align-items:center';
  B4.h1 = el('div', 'h-sans', hw, 'Parent'); B4.h1.style.cssText = 'color:#fff;font-size:112px';
  B4.h2 = el('div', 'h-ital', hw, 'communication'); B4.h2.style.cssText = 'color:#a7f3cf;font-size:118px;margin-top:-6px';
  B4.h3 = el('div', 'abs pill', r, '+ reports'); B4.h3.style.cssText += 'left:390px;top:440px;background:#f2d27a;color:#0b3a2c;font-size:40px;padding:18px 34px';
  B4.phone = el('div', 'abs', r); B4.phone.style.cssText += 'left:215px;top:560px;width:650px;height:1240px;border-radius:84px;background:#0a0f0d;padding:18px;box-shadow:0 60px 120px -30px rgba(0,0,0,.7),inset 0 0 0 3px #2a3a33';
  B4.phone.innerHTML = `<div style="position:relative;width:100%;height:100%;border-radius:68px;overflow:hidden;background:linear-gradient(160deg,#cfe6d9 0%,#8fbfa8 45%,#2f6f57 100%)">
     <div style="position:absolute;top:22px;left:50%;transform:translateX(-50%);width:200px;height:54px;border-radius:30px;background:#0a0f0d"></div>
     <div style="position:absolute;top:150px;width:100%;text-align:center;font:600 30px Jakarta;color:rgba(255,255,255,.9)">Tuesday, 1 December</div>
     <div style="position:absolute;top:186px;width:100%;text-align:center;font:700 170px/1 Jakarta;color:#fff;letter-spacing:-.04em">8:47</div>
     <div id="n1" style="position:absolute;top:420px;left:24px;right:24px"></div><div id="n2" style="position:absolute;top:712px;left:24px;right:24px"></div></div>`;
  const note = (title, body) => `<div style="background:rgba(255,255,255,.93);border-radius:36px;padding:26px 28px;box-shadow:0 20px 40px -14px rgba(0,0,0,.35)">
     <div style="display:flex;align-items:center;gap:14px;margin-bottom:12px"><img src="assets/favicon.svg" style="width:48px;height:48px;border-radius:12px"><div style="font:700 24px Jakarta;color:#50685e;letter-spacing:.06em;flex:1">TAARA ERP</div><div style="font:600 22px Jakarta;color:#8fa39b">now</div></div>
     <div style="font:800 32px/1.15 Jakarta;color:#14241e">${title}</div><div style="font:500 27px/1.35 Jakarta;color:#355740;margin-top:6px">${body}</div></div>`;
  B4.note = B4.phone.querySelector('#n1'); B4.note.innerHTML = note('Attendance alert', 'Ananya Verma (Class 8–A) was marked <b style="color:#dc2626">ABSENT</b> for the morning period today.');
  B4.note2 = B4.phone.querySelector('#n2'); B4.note2.innerHTML = note('Message from class teacher', 'Please share a leave note if Ananya is unwell. — Taara International School');
  B4.rep = el('div', 'abs card', r); B4.rep.style.cssText += 'left:560px;top:1340px;width:470px;padding:30px;transform-origin:0 0';
  B4.rep.innerHTML = `<div style="display:flex;gap:18px;align-items:center"><div class="chip" style="padding:0;box-shadow:none;background:none"><div class="ic" style="width:76px;height:76px">${IC.report}</div></div>
     <div><div style="font:800 30px/1.1 Jakarta;color:#14241e">Attendance report</div><div style="font:600 22px Jakarta;color:#71877e;margin-top:4px">Class 8–A · November</div></div></div>
     ${[['Present days', '22 / 24'], ['Class average', '91.7%'], ['Below 75%', '3 students']].map(([a, b], i) => `<div style="display:flex;justify-content:space-between;padding:14px 4px;border-top:2px solid #edf3ef;margin-top:${i ? 0 : 18}px;font:600 26px Jakarta;color:#50685e"><span>${a}</span><b style="color:${i === 2 ? '#dc2626' : '#0e4b38'}">${b}</b></div>`).join('')}`;
})();

// ---------------------------------------------------------------- 17.90–19.45 "all of it matters"
Stack({ t0: 17.92, t1: 19.40, y: 1330, lines: [
  { txt: 'all of these', st: 'sm', at: 18.02, from: 'l' },
  { txt: 'matter.', st: 'big', at: 18.74, from: 'z', size: 178 },
]});

// ---------------------------------------------------------------- 19.45–21.70 "That's why in Taara, attendance is…"
Stack({ t0: 19.47, t1: 21.66, y: 1310, lines: [
  { txt: 'that’s why in', st: 'sm', at: 19.50, from: 'l' },
  { txt: 'Taara,', st: 'serif', at: 20.00, from: 'z', size: 150 },
  { txt: 'attendance is', st: 'sm', at: 20.64, from: 'r' },
]});

// ---------------------------------------------------------------- B5 21.70–23.32 not just a tick-mark
const B5 = {};
Scene({ t0: 21.70, t1: 23.32, enter: 'right', exit: 'zoom', inDur: .2, outDur: .22, update(t, lt) {
  S(B5.h1, { y: K(t, 21.72, .25, 40, 0), o: pr(t, 21.72, .1) });
  S(B5.h2, { x: K(t, 21.80, .25, 100, 0), bx: K(t, 21.8, .2, 30, 0), o: pr(t, 21.80, .08) });
  const d = E.io3(pr(t, 21.86, .34));
  B5.tick.style.strokeDashoffset = (1 - d) * 300;
  const fall = E.in2(pr(t, 22.70, .4));
  S(B5.box, { s: (K(t, 21.74, .3, .5, 1, 'back') - .02 * Math.sin(lt * 9)) * (1 - .35 * fall), x: -620 * fall, y: 380 * fall + (t > 22.64 && t < 22.72 ? 8 : 0), r: -55 * fall + (t > 22.64 && t < 22.74 ? 4 * Math.sin(lt * 120) : 0), bx: 30 * fall, o: pr(t, 21.74, .1) * (1 - pr(t, 22.82, .14)) });
  const s = E.out3(pr(t, 22.62, .22));
  B5.strike.style.strokeDashoffset = (1 - s) * 900;
  S(B5.h3, { y: K(t, 22.90, .25, 60, 0), by: K(t, 22.9, .2, 20, 0), o: pr(t, 22.90, .08) });
}});
(() => {
  const r = COMPONENTS[COMPONENTS.length - 1].root;
  el('div', 'paperbg', r);
  B5.h1 = el('div', 'abs h-serif', r, 'Just a'); B5.h1.style.cssText += 'left:0;width:1080px;text-align:center;top:300px';
  const hw = el('div', 'abs', r); hw.style.cssText = 'left:0;width:1080px;top:400px;display:flex;justify-content:center';
  B5.h2 = el('div', 'h-ital', hw, 'tick-mark?'); B5.h2.style.cssText = 'font-size:170px;position:relative';
  B5.strikeW = el('div', 'abs', hw, '<svg width="820" height="120" viewBox="0 0 820 120" style="overflow:visible"><path d="M10 78 C 200 52, 420 40, 600 52 S 780 70, 810 40" stroke="#dc2626" stroke-width="16" fill="none" stroke-linecap="round" stroke-dasharray="900"/></svg>');
  B5.strikeW.style.cssText += 'left:130px;top:40px'; B5.strike = B5.strikeW.querySelector('path');
  B5.box = el('div', 'abs', r); B5.box.style.cssText += 'left:310px;top:720px;width:460px;height:460px;border-radius:84px;background:#fff;border:6px solid #c9dcd2;box-shadow:0 50px 90px -30px rgba(11,58,44,.45);display:grid;place-items:center';
  B5.box.innerHTML = '<svg width="320" height="320" viewBox="0 0 100 100"><path d="M18 54 L40 74 L84 26" fill="none" stroke="#10b981" stroke-width="13" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="300"/></svg>';
  B5.tick = B5.box.querySelector('path');
  B5.h3 = el('div', 'abs', r); B5.h3.style.cssText += 'left:0;width:1080px;top:1330px;text-align:center';
  B5.h3.innerHTML = '<div class="h-sans" style="font-size:118px">Not in</div><div class="h-ital" style="font-size:170px;color:#0e4b38;margin-top:-10px">Taara.</div>';
})();

// ---------------------------------------------------------------- B6 23.32–26.10 complete student tracking system
const B6 = {};
Scene({ t0: 23.32, t1: 26.10, enter: 'zoom', exit: 'left', inDur: .3, update(t, lt) {
  S(B6.h1, { x: K(t, 23.34, .25, -90, 0), bx: K(t, 23.34, .2, 30, 0), o: pr(t, 23.34, .08) });
  S(B6.h2, { x: K(t, 23.96, .25, 90, 0), bx: K(t, 23.96, .2, 30, 0), o: pr(t, 23.96, .08) });
  S(B6.h3, { x: K(t, 24.66, .25, -90, 0), bx: K(t, 24.66, .2, 30, 0), o: pr(t, 24.66, .08) });
  const c = E.out5(pr(t, 23.32, .7));
  S(B6.dash, { persp: 1800, rx: L(40, 22, c), r: L(-14, -7, c), y: L(380, 0, c) - 20 * pr(t, 24, 2), s: L(.78, .98, c) + .04 * pr(t, 24, 2), o: pr(t, 23.32, .12) });
  const pp = E.back(pr(t, 24.40, .42));
  S(B6.tile, { x: L(0, -40, pp), y: L(120, 0, E.out5(pr(t, 24.4, .42))), s: L(.5, 1, pp), o: pr(t, 24.40, .08) });
  B6.ring.style.opacity = .55 + .45 * Math.sin(lt * 7);
  // connection lines to modules at 25.28
  B6.links.forEach((k, i) => {
    const p = E.out3(pr(t, 25.20 + i * .08, .3));
    k.path.style.strokeDashoffset = (1 - p) * k.len;
    S(k.chip, { s: L(.6, 1, E.back(pr(t, 25.38 + i * .08, .3))), o: pr(t, 25.38 + i * .08, .08) });
  });
}});
(() => {
  const r = COMPONENTS[COMPONENTS.length - 1].root;
  el('div', 'greenbg', r);
  const hw = el('div', 'abs', r); hw.style.cssText = 'left:0;width:1080px;top:150px;display:flex;flex-direction:column;align-items:center';
  B6.h1 = el('div', 'h-sans', hw, 'A complete'); B6.h1.style.cssText = 'color:#fff;font-size:104px';
  B6.h2 = el('div', 'h-ital', hw, 'student tracking'); B6.h2.style.cssText = 'color:#a7f3cf;font-size:124px;margin-top:-4px';
  B6.h3 = el('div', 'h-sans', hw, 'system.'); B6.h3.style.cssText = 'color:#fff;font-size:104px;margin-top:-2px';
  B6.dash = el('div', 'abs card', r, '<img src="assets/desk.png">'); B6.dash.style.cssText += 'left:-120px;top:640px;width:1320px;border:4px solid #1d6b50;transform-origin:50% 30%';
  const lk = el('div', 'abs', r); lk.style.cssText = 'left:0;top:0;width:1080px;height:1920px';
  const cx = 540, cy = 1230;
  const mods = [['Students', IC.users, 150, 960], ['Exams', IC.report, 930, 960], ['Parents', IC.chat, 150, 1600], ['Reports', IC.trend, 930, 1600]];
  lk.innerHTML = `<svg width="1080" height="1920" style="position:absolute;left:0;top:0">${mods.map(m => `<path d="M${cx} ${cy} Q ${(cx + m[2]) / 2} ${m[3] < cy ? cy - 40 : cy + 40}, ${m[2]} ${m[3]}" stroke="#34d399" stroke-width="6" fill="none" stroke-linecap="round" stroke-dasharray="6 14"/>`).join('')}</svg>`;
  const paths = [...lk.querySelectorAll('path')];
  B6.links = mods.map((m, i) => {
    const len = paths[i].getTotalLength(); paths[i].style.strokeDasharray = len;
    const ch = el('div', 'abs chip', lk, `<div class="ic">${m[1]}</div><div>${m[0]}</div>`);
    ch.style.cssText += `left:${m[2] - 150}px;top:${m[3] - 50}px;width:300px;justify-content:flex-start`;
    return { path: paths[i], len, chip: ch };
  });
  B6.tile = el('div', 'abs', r); B6.tile.style.cssText += `left:${cx - 300}px;top:${cy - 156}px;width:600px;height:313px`;
  B6.tile.innerHTML = `<div style="position:absolute;inset:-26px;border-radius:52px;border:5px solid #34d399;box-shadow:0 0 60px 10px rgba(52,211,153,.55)" class="ring"></div>
    <div class="card" style="width:600px;border-radius:34px;border:none"><img src="assets/tile_attwatch.png"></div>
    <div class="pill" style="position:absolute;left:50%;transform:translateX(-50%);bottom:-86px;background:#f2d27a;color:#0b3a2c;font-size:30px">Attendance · connected</div>`;
  B6.ring = B6.tile.querySelector('.ring');
})();

// ---------------------------------------------------------------- 26.10–27.46 "built as a core part"
Stack({ t0: 26.12, t1: 27.42, y: 1320, lines: [
  { txt: 'designed as a', st: 'sm', at: 26.12, from: 'l' },
  { txt: 'core part', st: 'big', at: 26.50, from: 'r', size: 140 },
]});

// ---------------------------------------------------------------- B7 27.46–30.20 one-tap marking (overlay card, she stays on screen)
const B7 = {};
Stack({ t0: 27.50, t1: 30.16, y: 255, lines: [
  { txt: 'marking should be', st: 'sm', at: 27.70, from: 'l' },
  { txt: 'simple.', st: 'big', at: 29.04, from: 'z', size: 172 },
]});
add({ root: null, update(t) {
  const on = t >= 27.56 && t < 30.4; vis(B7.card, on); vis(B7.badge, on && t >= 29.04); if (!on) return;
  const c = E.out5(pr(t, 27.58, .4)), x = E.in3(pr(t, 30.18, .18));
  S(B7.card, { y: L(700, 0, c) + 900 * x, by: 50 * (1 - c) + 60 * x, s: L(.92, 1, c) });
  const tap = pr(t, 28.55, .5);
  S(B7.ripple, { s: L(.2, 2.6, E.out3(tap)), o: tap > 0 && tap < 1 ? .55 * (1 - tap) : 0 });
  S(B7.finger, { x: K(t, 28.05, .45, 260, 0, 'io3'), y: K(t, 28.05, .45, 240, 0, 'io3') + (t > 28.52 && t < 28.66 ? 10 : 0), o: pr(t, 28.02, .1) * (1 - pr(t, 29.0, .15)) });
  B7.dots.forEach((d, i) => {
    const p = pr(t, 28.62 + i * .012, .12);
    d.style.background = p > 0 ? '#10b981' : '#e2ece6';
    S(d, { s: p > 0 && p < 1 ? 1 + .35 * Math.sin(p * Math.PI) : 1 });
  });
  B7.count.textContent = Math.round(30 * cl((t - 28.62) / (30 * .012 + .1))) + ' / 30';
  S(B7.badge, { s: K(t, 29.06, .3, .3, 1, 'back'), y: 900 * x, by: 60 * x, o: pr(t, 29.06, .06) });
}});
(() => {
  B7.card = el('div', 'abs card', LAYERS.front); B7.card.style.cssText += 'left:80px;top:1180px;width:920px;padding:34px 38px 38px';
  B7.card.innerHTML = `<div style="display:flex;justify-content:space-between;align-items:center"><div><div class="eyebrow" style="font-size:20px"><i></i>Class teacher · Period 1</div><div style="font:500 52px/1.1 Newsreader;color:#14241e;margin-top:10px">Class 8–A</div></div><div class="mono" id="cnt" style="font-size:34px;color:#0e4b38;font-weight:600">0 / 30</div></div>
   <div id="dots" style="display:grid;grid-template-columns:repeat(10,1fr);gap:16px;margin:28px 0"></div>`;
  B7.count = B7.card.querySelector('#cnt');
  const g = B7.card.querySelector('#dots');
  B7.dots = Array.from({ length: 30 }, () => { const d = el('div', '', g); d.style.cssText = 'aspect-ratio:1;border-radius:50%;background:#e2ece6'; return d; });
  const bw = el('div', '', B7.card); bw.style.cssText = 'position:relative';
  const btn = el('div', 'pill', bw, 'Mark all present'); btn.style.cssText += 'width:100%;justify-content:center;height:100px;background:#0e4b38;color:#fff;font-size:36px;border-radius:24px';
  B7.ripple = el('div', 'abs', bw); B7.ripple.style.cssText += 'left:430px;top:20px;width:60px;height:60px;border-radius:50%;background:#a7f3cf';
  B7.finger = el('div', 'abs', bw, '<svg viewBox="0 0 24 24" width="110" height="110"><path d="M9 11V5.5a1.5 1.5 0 0 1 3 0V11m0-1.5a1.5 1.5 0 0 1 3 0V11m0-.5a1.5 1.5 0 0 1 3 0V14c0 4-2.5 7-6 7s-4.8-1.8-6.5-4.6L4 13.6a1.4 1.4 0 0 1 2.3-1.6L9 14.5" fill="#fff" stroke="#14241e" stroke-width="1.4" stroke-linejoin="round"/></svg>');
  B7.finger.style.cssText += 'left:420px;top:30px;filter:drop-shadow(0 8px 10px rgba(0,0,0,.3))';
  B7.badge = el('div', 'abs pill', LAYERS.front, `<span style="width:36px;height:36px;display:inline-block;background:#10b981;border-radius:50%;padding:4px">${IC.check}</span> Saved in one tap`);
  B7.badge.style.cssText += 'right:110px;top:1140px;background:#14241e;color:#fff;font-size:30px;box-shadow:0 16px 30px -10px rgba(0,0,0,.5)';
})();

// ---------------------------------------------------------------- 30.20–33.70 data useful for management (stat behind head)
Stack({ layer: 'back', t0: 30.72, t1: 33.62, y: 200, out: 'u', noGlow: true, lines: [
  { txt: '85.3%', st: 'big', at: 30.74, from: 'z', size: 230 },
]});
Stack({ t0: 30.30, t1: 33.66, y: 1360, lines: [
  { txt: 'attendance data', st: 'sm', at: 30.74, from: 'l' },
  { txt: 'management', st: 'mid', at: 31.70, from: 'r', size: 108 },
  { txt: 'actually uses.', st: 'serif', at: 32.75, from: 'l', size: 104 },
]});

// ---------------------------------------------------------------- 33.70–35.33 only possible with Taara
const OT = {};
Stack({ t0: 33.72, t1: 35.28, y: 1180, out: 'blur', lines: [{ txt: 'only possible with', st: 'sm', at: 33.74, from: 'l', size: 64 }] });
add({ update(t) {
  const on = t >= 33.98 && t < 35.5; vis(OT.w, on); if (!on) return;
  const p = pr(t, 34.0, .4), x = pr(t, 35.30, .18);
  S(OT.w, { s: L(.4, 1, E.back(p)) * (1 + .03 * pr(t, 34.4, 1)) * (1 + .3 * E.in3(x)), b: 12 * (1 - E.out3(p)) + 24 * x, o: cl(p * 4) * (1 - x) });
  OT.rays.style.transform = `rotate(${(t - 34) * 40}deg) scale(${L(.3, 1, E.out3(p))})`;
  OT.rays.style.opacity = .9 * (1 - pr(t, 34.3, .6));
}});
(() => {
  OT.w = el('div', 'abs', LAYERS.front); OT.w.style.cssText += 'left:140px;top:1260px;width:800px;height:240px';
  OT.rays = el('div', 'abs', OT.w); OT.rays.style.cssText += 'left:-200px;top:-280px;width:1200px;height:800px;background:repeating-conic-gradient(from 0deg at 50% 50%,rgba(242,210,122,.55) 0deg 4deg,transparent 4deg 18deg);-webkit-mask:radial-gradient(circle at 50% 50%,#000 0,transparent 60%);mask:radial-gradient(circle at 50% 50%,#000 0,transparent 60%)';
  const pillw = el('div', 'abs', OT.w); pillw.style.cssText += 'left:0;top:0;width:800px;height:240px;border-radius:60px;background:#fbfbfa;box-shadow:0 40px 80px -20px rgba(11,58,44,.6),0 0 0 6px rgba(255,255,255,.35);display:grid;place-items:center';
  pillw.innerHTML = '<img src="assets/logo.png" style="width:640px">';
})();

// ---------------------------------------------------------------- 35.33–38.90 curious?
Stack({ t0: 35.40, t1: 37.95, y: 1320, lines: [
  { txt: 'want to know about', st: 'sm', at: 35.50, from: 'l' },
  { txt: 'more features', st: 'mid', at: 36.06, from: 'r', size: 100 },
  { txt: 'like this?', st: 'serif', at: 36.44, from: 'l' },
]});
Stack({ t0: 38.04, t1: 38.86, y: 1330, out: 'blur', lines: [
  { txt: 'curious?', st: 'big', cls: 'mustard', at: 38.06, from: 'pop', size: 172 },
]});

// ---------------------------------------------------------------- CTA 38.90–41.10 comment card
const CT = {};
Stack({ t0: 38.92, t1: 41.04, y: 250, out: 'u', lines: [
  { txt: 'comment', st: 'big', at: 38.92, from: 'z', size: 164 },
  { txt: 'we’ll reach out to you', st: 'sm', at: 39.82, from: 'r' },
]});
add({ update(t) {
  const on = t >= 38.96 && t < 41.3; vis(CT.card, on); if (!on) return;
  const c = E.out5(pr(t, 38.98, .4)), x = E.in3(pr(t, 41.06, .16));
  S(CT.card, { y: L(600, 0, c) + 800 * x, by: 40 * (1 - c) + 60 * x });
  const word = 'TAARA'; const n = Math.max(0, Math.min(word.length, Math.floor((t - 39.25) / 0.09)));
  CT.inp.innerHTML = (n && t < 40.05) ? `<span style="color:#14241e;font-weight:800">${word.slice(0, n)}</span><span style="display:inline-block;width:3px;height:40px;background:#10b981;vertical-align:middle;margin-left:4px;opacity:${Math.floor(t * 4) % 2}"></span>` : '<span style="color:#8fa39b">Add a comment…</span>';
  const posted = t >= 40.05;
  CT.post.style.opacity = n === word.length ? 1 : .35;
  S(CT.post, { s: t > 39.98 && t < 40.1 ? .9 : 1 });
  vis(CT.posted, posted);
  if (posted) S(CT.posted, { y: K(t, 40.05, .3, 40, 0), o: pr(t, 40.05, .1) });
  S(CT.heart, { s: K(t, 40.35, .35, 0, 1, 'back'), o: pr(t, 40.35, .05) });
}});
(() => {
  CT.card = el('div', 'abs card', LAYERS.front); CT.card.style.cssText += 'left:70px;top:1190px;width:940px;padding:30px 34px';
  CT.card.innerHTML = `<div id="posted" style="display:flex;gap:20px;align-items:center;padding-bottom:26px;margin-bottom:24px;border-bottom:2px solid #edf3ef">
      <div style="width:78px;height:78px;border-radius:50%;background:linear-gradient(135deg,#34d399,#0e4b38);flex:none"></div>
      <div style="flex:1"><div style="font:700 28px Jakarta;color:#14241e">principal.sharma <span style="font-weight:500;color:#8fa39b">· now</span></div><div style="font:800 38px Jakarta;color:#0e4b38;margin-top:6px">TAARA</div></div>
      <div id="hrt" style="width:56px;height:56px">${IC.heart}</div></div>
    <div style="display:flex;gap:20px;align-items:center"><div style="width:70px;height:70px;border-radius:50%;background:#e2ece6;flex:none"></div>
      <div id="inp" style="flex:1;font:600 36px Jakarta;height:84px;border-radius:42px;background:#f4f8f5;border:2px solid #e2ece6;display:flex;align-items:center;padding:0 30px"></div>
      <div id="post" style="font:800 34px Jakarta;color:#10b981">Post</div></div>`;
  CT.inp = CT.card.querySelector('#inp'); CT.post = CT.card.querySelector('#post'); CT.posted = CT.card.querySelector('#posted'); CT.heart = CT.card.querySelector('#hrt');
})();

// ---------------------------------------------------------------- END CARD 41.10–43.00
const EC = {};
Stripes({ t: 41.10, color: '#0e4b38' });
Scene({ t0: 41.10, t1: 43.2, enter: 'none', exit: 'none', inDur: .01, update(t, lt) {
  const sp = pr(t, 41.04, .6);
  S(EC.star, { s: L(.45, 1, E.back(sp)), r: L(-140, 0, E.out5(sp)), o: pr(t, 41.04, .06) });
  S(EC.word, { clip: `inset(0 ${100 - 100 * E.out5(pr(t, 41.28, .5))}% 0 0)`, x: K(t, 41.28, .5, -30, 0) });
  S(EC.h1, { y: K(t, 41.62, .3, 50, 0), o: pr(t, 41.62, .12) });
  S(EC.h2, { y: K(t, 41.78, .3, 50, 0), o: pr(t, 41.78, .12) });
  S(EC.sw, { clip: `inset(0 ${100 - 100 * E.out3(pr(t, 41.95, .4))}% 0 0)` });
  S(EC.url, { s: K(t, 42.05, .35, .5, 1, 'back'), o: pr(t, 42.05, .08) });
  S(EC.cta, { y: K(t, 42.25, .3, 30, 0), o: pr(t, 42.25, .12) });
  S(EC.all, { s: 1 + .025 * pr(t, 41.2, 1.8) });
}});
(() => {
  const r = COMPONENTS[COMPONENTS.length - 1].root;
  el('div', 'paperbg', r);
  EC.all = el('div', 'abs', r); EC.all.style.cssText += 'left:0;top:0;width:1080px;height:1920px';
  EC.star = el('div', 'abs', EC.all, '<img src="assets/star.png" style="width:100%">'); EC.star.style.cssText += 'left:390px;top:430px;width:300px';
  EC.word = el('div', 'abs', EC.all, '<img src="assets/logo.png" style="width:100%">'); EC.word.style.cssText += 'left:150px;top:820px;width:780px;clip-path:inset(0 0 0 25%)';
  EC.word.innerHTML = '<div style="width:780px;height:184px;overflow:hidden;position:relative"><img src="assets/logo.png" style="position:absolute;width:780px;left:0;top:0"></div>';
  // hide the star part of the wordmark image (star shown separately above)
  EC.word.firstChild.style.clipPath = 'inset(0 0 0 25%)'; EC.word.style.left = '52px';
  EC.h1 = el('div', 'abs h-serif', EC.all, 'Your school.'); EC.h1.style.cssText += 'left:0;width:1080px;text-align:center;top:1100px;font-size:100px';
  EC.h2 = el('div', 'abs h-ital', EC.all, 'One connected ERP.'); EC.h2.style.cssText += 'left:0;width:1080px;text-align:center;top:1205px;font-size:118px';
  EC.sw = el('div', 'abs', EC.all, '<svg width="600" height="40" viewBox="0 0 600 40"><path d="M6 26 C 160 8, 380 6, 594 22" stroke="#e2b84c" stroke-width="9" fill="none" stroke-linecap="round"/></svg>');
  EC.sw.style.cssText += 'left:240px;top:1345px';
  EC.url = el('div', 'abs pill', EC.all, 'taaraerp.com&nbsp;&nbsp;↗'); EC.url.style.cssText += 'left:310px;top:1440px;width:460px;justify-content:center;height:104px;background:#0e4b38;color:#fff;font-size:40px;box-shadow:0 20px 40px -14px rgba(14,75,56,.6)';
  EC.cta = el('div', 'abs eyebrow', EC.all, '<i></i>Comment “Taara” to know more'); EC.cta.style.cssText += 'left:0;width:1080px;justify-content:center;top:1575px;font-size:28px';
})();


// SFX cue sheet (consumed by the audio mixer). [time, file, gainDb]
window.SFX = [
  [0.00, '2299', -8], [0.36, '2364', -16],
  [1.06, '1464', -7], [1.42, '1120', -14], [1.60, '2586', -16], [2.46, '166', -8],
  [2.86, '2364', -15], [3.30, '2358', -18], [4.06, '175', -12],
  [4.43, '168', -7], [4.58, '1120', -12], [4.70, '1120', -12], [4.82, '1120', -12], [4.94, '1120', -12], [5.18, '2569', -10], [5.30, '1120', -12],
  [5.84, '2997', -8], [6.56, '3120', -14], [7.00, '3005', -10], [7.28, '1490', -8],
  [7.80, '2364', -14], [8.74, '772', -8], [9.36, '2303', -4], [9.36, '498', -8],
  [9.82, '1492', -10], [10.42, '2364', -15], [11.15, '2358', -12], [11.45, '2364', -15],
  [12.68, '2946', -10], [12.95, '3120', -12], [13.72, '2356', -12], [13.95, '3005', -11],
  [15.03, '174', -9], [15.11, '2358', -12], [15.55, '2364', -15],
  [16.08, '1464', -7], [16.32, '2354', -6], [16.72, '2356', -10], [17.29, '168', -11], [17.88, '1490', -9],
  [18.74, '2299', -8], [18.74, '2364', -14], [19.45, '772', -10], [20.00, '3083', -10],
  [21.68, '174', -8], [21.86, '1109', -8], [22.62, '2950', -8], [22.62, '1110', -9], [22.70, '166', -14],
  [23.30, '2627', -6], [24.40, '2358', -10], [25.20, '2586', -10], [26.08, '1490', -8],
  [26.50, '2364', -15], [27.56, '1464', -8], [28.55, '2997', -6], [28.62, '1120', -14], [29.04, '2867', -8],
  [30.16, '168', -10], [30.74, '3120', -11], [31.70, '2364', -15], [33.70, '772', -9],
  [34.00, '2633', -7], [34.00, '2299', -12], [35.31, '166', -8], [36.06, '2364', -16], [38.04, '3005', -9], [38.04, '2299', -12],
  [38.94, '1464', -8], [39.25, '1396', -10], [40.00, '1109', -10], [40.05, '2354', -8], [40.35, '3083', -12],
  [40.88, '1492', -9], [41.06, '2586', -8], [41.28, '2902', -12], [42.05, '2364', -14],
];
