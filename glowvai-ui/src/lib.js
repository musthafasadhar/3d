// GLOWVAI UI kit — shared components used by every screen module.
// Every screen must be built from these pieces so type, spacing, color and
// iconography stay identical across the whole app.
const fs = require('fs');
const path = require('path');

const A = '../assets'; // asset root, relative to /html
const photo = (n) => `${A}/photos/${n}.jpg`;
const char = (n) => `${A}/chars/${n}`;

/* ------------------------------------------------------------------ icons */
const ICON_DIR = path.join(__dirname, '..', 'node_modules', 'lucide-static', 'icons');
const iconCache = {};
function icon(name, size = 22, color = 'currentColor', sw = 2) {
  if (!iconCache[name]) {
    const f = path.join(ICON_DIR, name + '.svg');
    if (!fs.existsSync(f)) throw new Error('missing icon ' + name);
    iconCache[name] = fs.readFileSync(f, 'utf8').replace(/<!--.*?-->/s, '').trim();
  }
  const svg = iconCache[name]
    .replace(/width="24"/, `width="${size}"`)
    .replace(/height="24"/, `height="${size}"`)
    .replace(/stroke="currentColor"/, `stroke="${color}"`)
    .replace(/stroke-width="2"/, `stroke-width="${sw}"`);
  return `<span class="ico">${svg}</span>`;
}
// filled star (lucide is outline only)
const starFill = (s = 11, c = '#F5A524') => `<svg width="${s}" height="${s}" viewBox="0 0 24 24"><path fill="${c}" d="M12 2.5l2.9 6.1 6.6.8-4.9 4.6 1.3 6.6L12 17.3l-5.9 3.3 1.3-6.6L2.5 9.4l6.6-.8z"/></svg>`;
const rupee = (n) => `₹${Number(n).toLocaleString('en-IN')}`;

/* ------------------------------------------------------------- status bar */
function statusBar(light = false, time = '9:41') {
  const c = light ? '#fff' : '#0b0d12';
  return `<div class="status ${light ? 'light' : ''}">
  <span class="tnum">${time}</span><span class="island"></span>
  <span class="row gap6">
    <svg width="18" height="12" viewBox="0 0 18 12"><rect x="0" y="8" width="3" height="4" rx="1" fill="${c}"/><rect x="5" y="5.5" width="3" height="6.5" rx="1" fill="${c}"/><rect x="10" y="3" width="3" height="9" rx="1" fill="${c}"/><rect x="15" y="0" width="3" height="12" rx="1" fill="${c}"/></svg>
    <svg width="16" height="12" viewBox="0 0 16 12"><path d="M8 2.6c2.3 0 4.4.9 6 2.4l1.1-1.2A10.3 10.3 0 0 0 8 1 10.3 10.3 0 0 0 .9 3.8L2 5a8.6 8.6 0 0 1 6-2.4zm0 3.3c1.4 0 2.7.5 3.7 1.4l1.1-1.2A7 7 0 0 0 8 4.3 7 7 0 0 0 3.2 6.1l1.1 1.2c1-.9 2.3-1.4 3.7-1.4zm0 3.3c.6 0 1.1.2 1.5.6L8 11.4 6.5 9.8c.4-.4.9-.6 1.5-.6z" fill="${c}"/></svg>
    <svg width="27" height="13" viewBox="0 0 27 13"><rect x=".5" y=".5" width="23" height="12" rx="3.8" fill="none" stroke="${c}" opacity=".4"/><rect x="2" y="2" width="18" height="9" rx="2.4" fill="${c}"/><path d="M25 4.5v4c.8-.3 1.3-1.1 1.3-2s-.5-1.7-1.3-2z" fill="${c}" opacity=".45"/></svg>
  </span></div>`;
}
const homeInd = (light = false) => `<div class="home-ind ${light ? 'light' : ''}"></div>`;

/* --------------------------------------------------------------- wordmark */
function wordmark(size = 28, color = '#0050FF', dot = '#7FD4FF') {
  return `<span style="font-family:var(--f-display);font-weight:800;font-size:${size}px;letter-spacing:-.045em;color:${color};line-height:1;display:inline-flex;align-items:baseline">glowv<span style="position:relative">a<i style="position:absolute;right:-${size * .1}px;top:-${size * .02}px;width:${size * .2}px;height:${size * .2}px;border-radius:50%;background:${dot};box-shadow:0 0 ${size * .35}px ${dot}"></i></span>i</span>`;
}

/* ------------------------------------------------- Glow mascot (AI buddy) */
let blobN = 0;
function blob(size = 64, mood = 'happy', opts = {}) {
  const id = 'bl' + (blobN++);
  const look = opts.look || 0; // eye x shift
  let eyes;
  if (mood === 'happy') eyes = `<path d="M${36 + look} 52 q6 -7 12 0" stroke="#fff" stroke-width="4.2" fill="none" stroke-linecap="round"/><path d="M${60 + look} 52 q6 -7 12 0" stroke="#fff" stroke-width="4.2" fill="none" stroke-linecap="round"/>`;
  else if (mood === 'think') eyes = `<ellipse cx="${44 + look}" cy="50" rx="5" ry="7" fill="#fff"/><ellipse cx="${66 + look}" cy="46" rx="5" ry="7" fill="#fff"/>`;
  else if (mood === 'sad') eyes = `<ellipse cx="${44 + look}" cy="54" rx="4.6" ry="5.6" fill="#fff"/><ellipse cx="${66 + look}" cy="54" rx="4.6" ry="5.6" fill="#fff"/><path d="M38 47 l9 -4 M72 47 l-9 -4" stroke="#fff" stroke-width="3" stroke-linecap="round"/>`;
  else eyes = `<ellipse cx="${44 + look}" cy="50" rx="5.5" ry="7.5" fill="#fff"/><ellipse cx="${66 + look}" cy="48" rx="5.5" ry="7.5" fill="#fff"/>`;
  const cheeks = opts.cheeks === false ? '' : `<ellipse cx="34" cy="63" rx="6" ry="3.4" fill="#FF9EC4" opacity=".55"/><ellipse cx="76" cy="63" rx="6" ry="3.4" fill="#FF9EC4" opacity=".55"/>`;
  return `<svg width="${size}" height="${size}" viewBox="0 0 110 110" style="display:block;overflow:visible">
  <defs>
    <radialGradient id="${id}a" cx="50%" cy="62%" r="62%"><stop offset="0" stop-color="#E9F7FF"/><stop offset=".45" stop-color="#7CC6FF"/><stop offset=".85" stop-color="#2F7BFF"/><stop offset="1" stop-color="#0050FF"/></radialGradient>
    <radialGradient id="${id}b" cx="35%" cy="22%" r="40%"><stop offset="0" stop-color="#fff" stop-opacity=".95"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
    <filter id="${id}g" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="2.2"/></filter>
  </defs>
  <ellipse cx="55" cy="104" rx="30" ry="4" fill="#0034AA" opacity=".18"/>
  <path d="M55 8c26 0 45 18 45 46 0 27-15 46-45 46S10 81 10 54C10 26 29 8 55 8z" fill="url(#${id}a)"/>
  <path d="M55 8c26 0 45 18 45 46 0 27-15 46-45 46S10 81 10 54C10 26 29 8 55 8z" fill="url(#${id}b)"/>
  <g filter="url(#${id}g)" opacity=".8">${eyes}</g><g>${eyes}</g>${cheeks}
  </svg>`;
}

/* ------------------------------------------------------ product packshots */
// Stylised 3D-ish packshots for our catalogue (fictional brands).
let psN = 0;
function packshot(p, h = 118) {
  const id = 'ps' + (psN++);
  const { type = 'dropper', c1 = '#EAF2FF', c2 = '#7FB0FF', cap = '#1E2433', ink = '#151A25', brand = 'GLOWVAI', line1 = '', line2 = '' } = p;
  const g = `<defs>
    <linearGradient id="${id}b" x1="0" x2="1"><stop offset="0" stop-color="${c1}"/><stop offset=".35" stop-color="#fff" stop-opacity=".9"/><stop offset=".55" stop-color="${c1}"/><stop offset="1" stop-color="${shade(c1, -18)}"/></linearGradient>
    <linearGradient id="${id}c" x1="0" x2="1"><stop offset="0" stop-color="${shade(cap, 18)}"/><stop offset=".4" stop-color="${shade(cap, 40)}"/><stop offset="1" stop-color="${shade(cap, -20)}"/></linearGradient>
    <linearGradient id="${id}l" x1="0" x2="1"><stop offset="0" stop-color="${c2}"/><stop offset=".4" stop-color="${shade(c2, 30)}"/><stop offset="1" stop-color="${shade(c2, -22)}"/></linearGradient>
  </defs>`;
  const sh = `<ellipse cx="60" cy="146" rx="34" ry="4.5" fill="#0A1A40" opacity=".16"/>`;
  const txt = (y, a, b, w = 40, col = ink) => `<text x="60" y="${y}" text-anchor="middle" font-family="Syne" font-weight="800" font-size="7.2" fill="${col}" letter-spacing=".3">${a}</text>${b ? `<text x="60" y="${y + 8}" text-anchor="middle" font-family="Plus Jakarta Sans" font-weight="700" font-size="5.2" fill="${col}" opacity=".78">${b}</text>` : ''}${line2 ? `<text x="60" y="${y + 15}" text-anchor="middle" font-family="Plus Jakarta Sans" font-weight="600" font-size="4.4" fill="${col}" opacity=".6">${line2}</text>` : ''}`;
  let body = '';
  switch (type) {
    case 'dropper':
      body = `<rect x="50" y="10" width="20" height="40" rx="10" fill="url(#${id}c)"/>
      <rect x="45" y="46" width="30" height="16" rx="3" fill="url(#${id}c)"/>
      <rect x="33" y="60" width="54" height="84" rx="11" fill="url(#${id}b)"/>
      <rect x="36" y="76" width="48" height="65" rx="9" fill="url(#${id}l)" opacity=".85"/>
      <rect x="37" y="88" width="46" height="38" rx="3" fill="#fff" opacity=".93"/>
      ${txt(102, brand, line1)}
      <rect x="39" y="64" width="5" height="74" rx="2.5" fill="#fff" opacity=".55"/>`;
      break;
    case 'tube':
      body = `<rect x="32" y="12" width="56" height="10" rx="2" fill="${shade(c1, -10)}"/>
      <path d="M34 22h52l-8 100H42z" fill="url(#${id}b)"/>
      <path d="M38 50h44l-3 40H41z" fill="url(#${id}l)" opacity=".9"/>
      ${txt(64, brand, line1, 40, p.labelInk || '#fff')}
      <rect x="42" y="120" width="36" height="24" rx="4" fill="url(#${id}c)"/>
      <path d="M40 24l2 94" stroke="#fff" stroke-width="3" opacity=".5" stroke-linecap="round"/>`;
      break;
    case 'jar':
      body = `<rect x="24" y="66" width="72" height="24" rx="7" fill="url(#${id}c)"/>
      <rect x="20" y="86" width="80" height="58" rx="16" fill="url(#${id}b)"/>
      <rect x="20" y="100" width="80" height="30" fill="url(#${id}l)" opacity=".9"/>
      ${txt(113, brand, line1, 40, p.labelInk || '#fff')}
      <rect x="26" y="90" width="6" height="48" rx="3" fill="#fff" opacity=".5"/>`;
      break;
    case 'pump':
      body = `<rect x="38" y="18" width="30" height="9" rx="3" fill="url(#${id}c)"/>
      <rect x="54" y="24" width="10" height="20" fill="url(#${id}c)"/>
      <rect x="47" y="40" width="26" height="16" rx="4" fill="url(#${id}c)"/>
      <rect x="35" y="54" width="50" height="90" rx="14" fill="url(#${id}b)"/>
      <rect x="35" y="84" width="50" height="40" fill="url(#${id}l)" opacity=".9"/>
      ${txt(100, brand, line1, 40, p.labelInk || '#fff')}
      <rect x="40" y="60" width="5" height="78" rx="2.5" fill="#fff" opacity=".5"/>`;
      break;
    case 'bottle':
      body = `<rect x="44" y="18" width="32" height="30" rx="7" fill="url(#${id}c)"/>
      <rect x="34" y="44" width="52" height="100" rx="16" fill="url(#${id}b)"/>
      <rect x="38" y="80" width="44" height="44" rx="4" fill="url(#${id}l)" opacity=".92"/>
      ${txt(97, brand, line1, 40, p.labelInk || '#fff')}
      <rect x="39" y="50" width="5" height="88" rx="2.5" fill="#fff" opacity=".5"/>`;
      break;
    case 'mist':
      body = `<rect x="46" y="14" width="28" height="36" rx="9" fill="${c2}" opacity=".35"/>
      <rect x="51" y="30" width="18" height="16" rx="3" fill="url(#${id}c)"/>
      <rect x="38" y="46" width="44" height="98" rx="20" fill="url(#${id}b)"/>
      <rect x="38" y="82" width="44" height="34" fill="url(#${id}l)" opacity=".9"/>
      ${txt(96, brand, line1, 40, p.labelInk || '#fff')}
      <rect x="43" y="54" width="5" height="80" rx="2.5" fill="#fff" opacity=".5"/>`;
      break;
    case 'lipstick':
      body = `<path d="M47 52 L73 40 L73 70 L47 70z" fill="url(#${id}l)"/>
      <rect x="45" y="66" width="30" height="22" rx="2" fill="url(#${id}c)"/>
      <rect x="42" y="86" width="36" height="58" rx="4" fill="url(#${id}b)"/>
      <rect x="42" y="104" width="36" height="1.5" fill="${shade(c1, -30)}"/>
      ${txt(122, brand, line1, 30, p.labelInk || ink)}
      <rect x="46" y="90" width="4" height="50" rx="2" fill="#fff" opacity=".4"/>`;
      break;
    case 'compact':
      body = `<ellipse cx="60" cy="116" rx="40" ry="26" fill="url(#${id}c)"/>
      <ellipse cx="60" cy="110" rx="40" ry="26" fill="url(#${id}b)"/>
      <ellipse cx="60" cy="108" rx="28" ry="17" fill="url(#${id}l)"/>
      <text x="60" y="111" text-anchor="middle" font-family="Syne" font-weight="800" font-size="7" fill="#fff">${brand}</text>`;
      break;
    case 'trimmer':
      body = `<rect x="40" y="14" width="40" height="16" rx="4" fill="#C9D0DC"/>
      <path d="M42 18h36M42 22h36M42 26h36" stroke="#8A93A6" stroke-width="1"/>
      <rect x="42" y="28" width="36" height="116" rx="18" fill="url(#${id}c)"/>
      <circle cx="60" cy="76" r="7" fill="${c2}"/><circle cx="60" cy="76" r="3" fill="#fff" opacity=".8"/>
      <text x="60" y="110" text-anchor="middle" font-family="Syne" font-weight="800" font-size="6.5" fill="#fff" letter-spacing=".4">${brand}</text>
      <rect x="47" y="34" width="4" height="100" rx="2" fill="#fff" opacity=".22"/>`;
      break;
    case 'mask':
      body = `<rect x="22" y="16" width="76" height="128" rx="8" fill="url(#${id}b)"/>
      <path d="M22 26h76" stroke="#fff" stroke-dasharray="3 2" opacity=".7"/>
      <ellipse cx="60" cy="74" rx="20" ry="25" fill="#fff" opacity=".75"/>
      <ellipse cx="53" cy="70" rx="3" ry="2" fill="${c2}"/><ellipse cx="67" cy="70" rx="3" ry="2" fill="${c2}"/><path d="M54 84q6 4 12 0" stroke="${c2}" stroke-width="1.6" fill="none" stroke-linecap="round"/>
      ${txt(116, brand, line1, 40, p.labelInk || ink)}`;
      break;
    case 'stick':
      body = `<rect x="42" y="14" width="36" height="34" rx="10" fill="url(#${id}c)"/>
      <rect x="40" y="46" width="40" height="98" rx="12" fill="url(#${id}b)"/>
      <rect x="40" y="76" width="40" height="40" fill="url(#${id}l)" opacity=".9"/>
      ${txt(93, brand, line1, 40, p.labelInk || '#fff')}`;
      break;
  }
  return `<svg viewBox="0 0 120 150" height="${h}" style="overflow:visible">${g}${sh}${body}</svg>`;
}
function shade(hex, pct) {
  let c = hex.replace('#', '');
  if (c.length === 3) c = c.split('').map((x) => x + x).join('');
  const n = parseInt(c, 16);
  let r = n >> 16, g = (n >> 8) & 255, b = n & 255;
  const t = pct < 0 ? 0 : 255, p = Math.abs(pct) / 100;
  r = Math.round((t - r) * p + r); g = Math.round((t - g) * p + g); b = Math.round((t - b) * p + b);
  return '#' + ((1 << 24) + (r << 16) + (g << 8) + b).toString(16).slice(1);
}

/* ---------------------------------------------------------------- catalog */
// Fictional catalogue. Glowvai Lab = house label (names match live site listings).
const P = {
  cleanser: { brand: 'Glowvai Lab', name: 'Velvet Cloud Cica Gel Cleanser', size: '100 ml', price: 399, mrp: 499, type: 'tube', c1: '#DDF3EA', c2: '#2FAF85', cap: '#E9EEF5', line1: 'CICA CLEANSER', rating: 4.6, reviews: '2.1k', tint: '#E6F6EF' },
  niacin: { brand: 'Glowvai Lab', name: 'Clarity Pop 10% Niacinamide Serum', size: '30 ml', price: 549, mrp: 699, type: 'dropper', c1: '#E6EEFF', c2: '#8DB4FF', cap: '#1B2236', line1: '10% NIACINAMIDE', rating: 4.7, reviews: '3.4k', tint: '#EAF0FF' },
  hydrator: { brand: 'Glowvai Lab', name: 'Dew Barrier Daily Hydrator Gel Cream', size: '50 g', price: 499, mrp: 599, type: 'jar', c1: '#EAF4FF', c2: '#5AA7FF', cap: '#F4F7FC', line1: 'DEW BARRIER', rating: 4.5, reviews: '1.8k', tint: '#E8F3FF' },
  spf: { brand: 'Glowvai Lab', name: 'Sun Shield Invisible Fluid SPF 50 PA++++', size: '50 ml', price: 599, mrp: 749, type: 'tube', c1: '#FFF1D6', c2: '#FFB020', cap: '#FFFFFF', line1: 'SPF 50 PA++++', labelInk: '#3B2A00', rating: 4.8, reviews: '5.2k', tint: '#FFF5E0' },
  vitc: { brand: 'Dermaroot', name: 'Vitamin C 15% Brightening Serum', size: '30 ml', price: 645, mrp: 799, type: 'dropper', c1: '#FFE7CC', c2: '#FF9A3C', cap: '#3A2A1A', line1: 'VITAMIN C 15%', rating: 4.4, reviews: '980', tint: '#FFF0E0' },
  salicylic: { brand: 'Dermaroot', name: '2% Salicylic Acid Clarifying Serum', size: '30 ml', price: 499, mrp: 599, type: 'dropper', c1: '#E7F7F3', c2: '#38B79A', cap: '#14322B', line1: '2% SALICYLIC', rating: 4.5, reviews: '4.1k', tint: '#E4F6F1' },
  ceramide: { brand: 'CeraCalm', name: 'Ceramide Barrier Repair Moisturiser', size: '80 g', price: 425, mrp: 525, type: 'pump', c1: '#F2F5FA', c2: '#4F6BFF', cap: '#E9EDF5', line1: 'CERAMIDE 5X', rating: 4.6, reviews: '2.7k', tint: '#EEF1FF' },
  toner: { brand: 'Aqualis', name: 'Rice Water Hydrating Toner', size: '150 ml', price: 349, mrp: 450, type: 'bottle', c1: '#F4F0FF', c2: '#9D86FF', cap: '#EDE7FF', line1: 'RICE TONER', rating: 4.3, reviews: '760', tint: '#F2EEFF' },
  mist: { brand: 'Aqualis', name: 'Rose & Aloe Face Mist', size: '100 ml', price: 299, mrp: 399, type: 'mist', c1: '#FFEFF3', c2: '#FF7FA3', cap: '#F5F5F7', line1: 'ROSE MIST', rating: 4.4, reviews: '1.2k', tint: '#FFEFF4' },
  sheetmask: { brand: 'Aqualis', name: 'Hyaluronic Glass Skin Sheet Mask', size: '1 pc', price: 99, mrp: 150, type: 'mask', c1: '#E2F1FF', c2: '#2C7BE5', cap: '#fff', line1: 'HYALURONIC', rating: 4.2, reviews: '640', tint: '#E6F2FF' },
  kesar: { brand: 'Kesar & Co.', name: 'Kumkumadi Glow Night Oil', size: '15 ml', price: 699, mrp: 950, type: 'dropper', c1: '#FFE3C2', c2: '#E07A1F', cap: '#7A3E12', line1: 'KUMKUMADI', rating: 4.5, reviews: '890', tint: '#FFF0DD' },
  ubtan: { brand: 'Kesar & Co.', name: 'Haldi Chandan Ubtan Face Wash', size: '100 ml', price: 249, mrp: 325, type: 'tube', c1: '#FFF3D6', c2: '#E3A21A', cap: '#6B3B0A', line1: 'HALDI UBTAN', rating: 4.3, reviews: '1.5k', tint: '#FFF4DB' },
  // men
  mFacewash: { brand: 'NORTHMAN', name: 'Charcoal Oil Control Face Wash', size: '100 g', price: 279, mrp: 349, type: 'tube', c1: '#2B3240', c2: '#0E1320', cap: '#0B0E14', line1: 'CHARCOAL', labelInk: '#fff', rating: 4.4, reviews: '2.3k', tint: '#E9ECF2' },
  mBeardoil: { brand: 'NORTHMAN', name: 'Beard Growth Oil with Redensyl', size: '30 ml', price: 449, mrp: 599, type: 'dropper', c1: '#F2D7B0', c2: '#A86412', cap: '#121722', line1: 'BEARD OIL', rating: 4.3, reviews: '1.9k', tint: '#F6ECDF' },
  mTrimmer: { brand: 'NORTHMAN', name: 'Pro Cordless Beard Trimmer T7', size: '1 unit', price: 1299, mrp: 2499, type: 'trimmer', c1: '#2A3140', c2: '#3D7BFF', cap: '#1C2230', line1: '', rating: 4.5, reviews: '3.1k', tint: '#EBEEF4' },
  mSpf: { brand: 'NORTHMAN', name: 'Matte Sunscreen Gel SPF 50', size: '50 g', price: 399, mrp: 499, type: 'tube', c1: '#DDE6F5', c2: '#1F3B73', cap: '#0E1424', line1: 'MATTE SPF 50', labelInk: '#fff', rating: 4.4, reviews: '1.1k', tint: '#E8EEF8' },
  mDeo: { brand: 'NORTHMAN', name: 'Cool Ice Deo Stick 48h', size: '75 g', price: 299, mrp: 399, type: 'stick', c1: '#E5ECF6', c2: '#2D5BD0', cap: '#0F1628', line1: 'COOL ICE', labelInk: '#fff', rating: 4.2, reviews: '540', tint: '#E9EFF9' },
  mWax: { brand: 'NORTHMAN', name: 'Matte Clay Hair Wax Strong Hold', size: '50 g', price: 349, mrp: 450, type: 'jar', c1: '#ECEFF4', c2: '#1A1F2B', cap: '#1A1F2B', line1: 'MATTE CLAY', labelInk: '#fff', rating: 4.3, reviews: '870', tint: '#ECEFF4' },
  // makeup
  lip: { brand: 'Velvetine', name: 'Matte Bullet Lipstick — Chai Rose', size: '4.2 g', price: 399, mrp: 549, type: 'lipstick', c1: '#F6E3E8', c2: '#B8475F', cap: '#2A1A1F', line1: 'CHAI ROSE', rating: 4.6, reviews: '2.9k', tint: '#FBEAEE' },
  lip2: { brand: 'Velvetine', name: 'Matte Bullet Lipstick — Brick Red', size: '4.2 g', price: 399, mrp: 549, type: 'lipstick', c1: '#F6E3E3', c2: '#A3261F', cap: '#2A1A1F', line1: 'BRICK RED', rating: 4.5, reviews: '1.7k', tint: '#FBE9E7' },
  compact: { brand: 'Velvetine', name: 'Soft Focus Compact Powder', size: '9 g', price: 349, mrp: 450, type: 'compact', c1: '#F3E6DC', c2: '#E2B896', cap: '#2B2320', line1: '', rating: 4.3, reviews: '1.3k', tint: '#F8EEE6' },
  kajal: { brand: 'Velvetine', name: 'Smudge-proof Kajal 24h', size: '0.35 g', price: 199, mrp: 250, type: 'stick', c1: '#2A2D35', c2: '#0B0C10', cap: '#0B0C10', line1: 'KAJAL', labelInk: '#fff', rating: 4.5, reviews: '6.2k', tint: '#EDEEF2' },
  tint: { brand: 'Velvetine', name: 'Dewy Lip & Cheek Tint — Guava', size: '8 ml', price: 299, mrp: 399, type: 'bottle', c1: '#FFE2E6', c2: '#F0566F', cap: '#F7F0F2', line1: 'GUAVA TINT', rating: 4.4, reviews: '990', tint: '#FFECEF' },
  // hair + body
  shampoo: { brand: 'Haircode', name: 'Onion & Biotin Anti-Hairfall Shampoo', size: '250 ml', price: 375, mrp: 499, type: 'pump', c1: '#F1ECFF', c2: '#6B4EFF', cap: '#2A1F5C', line1: 'ONION BIOTIN', rating: 4.3, reviews: '3.6k', tint: '#F0ECFF' },
  hairoil: { brand: 'Haircode', name: 'Rosemary Hair Growth Oil', size: '100 ml', price: 425, mrp: 550, type: 'dropper', c1: '#EAF4E2', c2: '#5C9A3A', cap: '#1E2E16', line1: 'ROSEMARY', rating: 4.4, reviews: '2.2k', tint: '#EEF6E8' },
  serumHair: { brand: 'Haircode', name: 'Frizz Control Hair Serum', size: '100 ml', price: 299, mrp: 399, type: 'pump', c1: '#FFF0E3', c2: '#E58A3A', cap: '#3B2414', line1: 'FRIZZ SERUM', rating: 4.2, reviews: '1.1k', tint: '#FFF1E4' },
  bodylotion: { brand: 'Pure Tulsi', name: 'Cocoa & Shea Body Lotion', size: '400 ml', price: 349, mrp: 450, type: 'pump', c1: '#F7EBDD', c2: '#8A5A33', cap: '#F3E8DA', line1: 'COCOA SHEA', rating: 4.5, reviews: '2.8k', tint: '#F8EFE5' },
  lipbalm: { brand: 'Pure Tulsi', name: 'Beetroot Tinted Lip Balm', size: '4.5 g', price: 149, mrp: 199, type: 'stick', c1: '#FFE3EA', c2: '#C2185B', cap: '#FFFFFF', line1: 'BEETROOT', labelInk: '#fff', rating: 4.6, reviews: '4.4k', tint: '#FFEDF2' },
  bodywash: { brand: 'Pure Tulsi', name: 'Neem & Tulsi Body Wash', size: '250 ml', price: 299, mrp: 399, type: 'bottle', c1: '#E5F4E5', c2: '#2E8B57', cap: '#E5F4E5', line1: 'NEEM TULSI', rating: 4.3, reviews: '1.6k', tint: '#E9F6EA' },
};
for (const k in P) P[k].id = k;
const off = (p) => Math.round((1 - p.price / p.mrp) * 100);

/* ------------------------------------------------------------ components */
function productCard(p, o = {}) {
  const w = o.w || 124;
  const add = o.qty ? `<div class="add qty">${icon('minus', 14, '#fff', 3)}<span>${o.qty}</span>${icon('plus', 14, '#fff', 3)}</div>` : `<div class="add">ADD</div>`;
  const pct = off(p);
  return `<div class="pc" style="width:${w}px">
    <div class="shot" style="background:${o.shotBg || p.tint}">
      ${pct >= 10 && !o.noOff ? `<div class="off">${pct}%<br>OFF</div>` : ''}
      <span class="heart">${icon('heart', 17, o.liked ? '#E5484D' : '#9AA1B2', 2)}</span>
      ${packshot(p, o.h || 112)}
      ${o.noAdd ? '' : add}
    </div>
    <div style="margin-top:7px" class="row gap4"><span class="eta">${icon('timer', 9, '#3A4152', 2.8)}${o.eta || '14 MINS'}</span>${o.match ? `<span class="matchchip">${icon('sparkles', 9, '#fff', 2.6)}${o.match}%</span>` : ''}${o.left ? `<span class="pill" style="background:#FFF1EC;color:#E5484D;height:18px">Only ${o.left} left</span>` : ''}</div>
    <div class="name">${p.name}</div>
    <div class="size">${p.size}${o.showRating ? ` · <span class="rating"><span class="st">${starFill(10)}</span>${p.rating}</span>` : ''}</div>
    <div class="prices"><span class="p">${rupee(p.price)}</span><span class="m">${rupee(p.mrp)}</span></div>
  </div>`;
}

function bottomNav(active = 'home', o = {}) {
  const it = (k, ic, label) => `<div class="it ${active === k ? 'on' : ''}"><div class="ic">${icon(ic, 24, 'currentColor', active === k ? 2.3 : 1.8)}${o.dot === k ? '<i class="dot"></i>' : ''}</div>${label}</div>`;
  return `<nav class="bnav">
    ${it('home', 'house', 'Home')}
    ${it('cat', 'layout-grid', 'Categories')}
    <div class="it ${active === 'scan' ? 'on' : ''}"><div class="scan">${icon('scan-face', 27, '#fff', 2)}</div><span style="margin-top:2px">Glow Scan</span></div>
    ${it('deals', 'badge-percent', 'Deals')}
    ${it('orders', 'package', 'Orders')}
  </nav>${homeInd()}`;
}

function topBar(title, o = {}) {
  const back = o.back === false ? '' : `<div class="iconbtn ${o.backBg ? 'bg' : ''}">${icon(o.close ? 'x' : 'arrow-left', 22, o.light ? '#fff' : '#151A25', 2.2)}</div>`;
  const acts = (o.actions || []).map((a) => `<div class="iconbtn ${o.actBg ? 'bg' : ''}">${icon(a, 21, o.light ? '#fff' : '#151A25', 2)}</div>`).join('');
  return `<div class="topbar" style="${o.style || ''}">${back}<div class="col" style="flex:1;min-width:0"><div class="t ${o.light ? 'white' : ''}">${title}</div>${o.sub ? `<div class="f12 muted w6 ellipsis" style="margin-top:1px">${o.sub}</div>` : ''}</div>${acts}${o.right || ''}</div>`;
}

function viewCart(o = {}) {
  const items = o.items || 2;
  const ps = o.ps || [P.niacin, P.spf];
  return `<div style="position:absolute;left:50%;transform:translateX(-50%);bottom:${o.bottom || 100}px;z-index:55;height:58px;padding:0 8px 0 8px;border-radius:999px;display:flex;align-items:center;gap:10px;background:linear-gradient(180deg,#1660FF,#0047E8);box-shadow:0 14px 30px -8px rgba(0,60,220,.6),inset 0 1px 0 rgba(255,255,255,.3);color:#fff">
    <div class="row" style="padding-left:2px">${ps.slice(0, 2).map((p, i) => `<div style="width:42px;height:42px;border-radius:50%;background:#fff;display:flex;align-items:flex-end;justify-content:center;overflow:hidden;margin-left:${i ? -16 : 0}px;border:2px solid #2B6BFF">${packshot(p, 38)}</div>`).join('')}</div>
    <div class="col" style="padding-right:6px;white-space:nowrap"><span class="w8 f15">View cart</span><span class="f11 w6" style="opacity:.85">${items} item${items === 1 ? '' : 's'} · ${o.total || '₹1,148'}</span></div>
    <div style="width:40px;height:40px;border-radius:50%;background:rgba(255,255,255,.18);display:flex;align-items:center;justify-content:center">${icon('chevron-right', 22, '#fff', 2.5)}</div>
  </div>`;
}

function sheet(under, content, o = {}) {
  return `${under}<div class="scrim"></div>${o.x !== false ? `<div class="sheet-x" style="bottom:${(o.h || 500) + 14}px">${icon('x', 22, '#fff', 2.4)}</div>` : ''}<div class="sheet" style="${o.h ? `height:${o.h}px` : ''};${o.style || ''}">${o.grab === false ? '' : '<div class="grab"></div>'}${content}</div>`;
}

function avatar(src, s = 40, ring = false) {
  return `<img src="${src}" class="avatar" style="width:${s}px;height:${s}px;${ring ? 'box-shadow:0 0 0 2px #fff,0 0 0 4px #0050FF' : ''}">`;
}

// soft decorative background blobs for gradient headers
function glowBg(c1 = '#0050FF', c2 = '#3D7BFF', c3 = '#7FD4FF') {
  return `<div style="position:absolute;inset:0;background:linear-gradient(160deg,${c1} 0%,${c2} 100%);overflow:hidden">
    <div style="position:absolute;width:300px;height:300px;border-radius:50%;background:${c3};filter:blur(70px);opacity:.55;top:-120px;right:-90px"></div>
    <div style="position:absolute;width:260px;height:260px;border-radius:50%;background:${c1};filter:blur(60px);opacity:.7;bottom:-120px;left:-80px"></div>
  </div>`;
}

// a phone keypad for OTP / phone input
function numpad() {
  const k = (n, l = '') => `<div class="k">${n}${l ? `<small>${l}</small>` : ''}</div>`;
  return `<div class="kbd"><div class="keys">${k(1)}${k(2, 'ABC')}${k(3, 'DEF')}${k(4, 'GHI')}${k(5, 'JKL')}${k(6, 'MNO')}${k(7, 'PQRS')}${k(8, 'TUV')}${k(9, 'WXYZ')}<div class="k fn"></div>${k(0)}<div class="k fn">${icon('delete', 26, '#111', 1.8)}</div></div></div>`;
}

module.exports = { A, photo, char, icon, starFill, rupee, statusBar, homeInd, wordmark, blob, packshot, shade, P, off, productCard, bottomNav, topBar, viewCart, sheet, avatar, glowBg, numpad };
