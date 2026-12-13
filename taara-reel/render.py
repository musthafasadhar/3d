#!/usr/bin/env python3
"""Taara ERP reel compositor.

Style is matched to the reference reel (see STYLE_REFERENCE.md): kinetic word-by-word type
that resolves out of a blur, big words placed *behind* the speaker (person matte), small amber
support lines, thin italic serif accents, giant grey gradient words, punch-in "angles",
liquid-glass and glow-flash transitions, muted warm grade, vignette and fine grain.

Usage:
  python3 render.py stills t1 t2 ...        -> PNG stills into $REEL_ASSETS/stills
  python3 render.py chunk <f0> <f1> <out>   -> renders frames [f0, f1) to an mp4
"""
import os, sys, math, json, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

ROOT = os.environ.get('REEL_ASSETS', '/tmp/claude-0/s/656709534057/scratchpad')
W, H, FPS = 1080, 1920, 30
DUR = 45.2
NF = int(round(DUR * FPS))
RAW = f'{ROOT}/raw.mov'
MATTE = f'{ROOT}/matte'
HEAD = json.load(open(f'{ROOT}/head.json'))
NRAW = len(HEAD['top'])
FD = f'{ROOT}/assets/fonts'
INTER = '/usr/share/fonts/opentype/inter'
AMBER = (234, 166, 82)          # RGB
WHITE = (255, 255, 255)
GOLD = (238, 212, 140)

cv2.setNumThreads(2)

# ----------------------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return x * x * (3 - 2 * x)
def lerp(a, b, p): return a + (b - a) * p

# ----------------------------------------------------------------------------- fonts
_fc = {}
def font(kind, size):
    key = (kind, size)
    if key in _fc: return _fc[key]
    paths = {
        'hero': f'{INTER}/InterDisplay-Bold.otf',
        'semi': f'{INTER}/InterDisplay-SemiBold.otf',
        'med': f'{INTER}/InterDisplay-Medium.otf',
        'anton': f'{FD}/Anton.ttf',
        'serif': f'{FD}/NewsreaderItalic.ttf',
        'serifr': f'{FD}/Newsreader.ttf',
        'jak': f'{FD}/Jakarta.ttf',
    }
    f = ImageFont.truetype(paths[kind], size)
    if kind in ('serif', 'serifr', 'jak'):
        vals = []
        for ax in f.get_variation_axes():
            n = ax['name']; n = n.decode() if isinstance(n, bytes) else str(n)
            if 'pt' in n.lower() or 'optic' in n.lower(): vals.append(72)
            else: vals.append({'serif': 420, 'serifr': 420, 'jak': 500}[kind])
        f.set_variation_by_axes(vals)
    _fc[key] = f
    return f

# ----------------------------------------------------------------------------- sprites
def line_mask(text, fnt, tracking=0):
    """Render a line on a common baseline. Returns mask, list of (x_start, x_end) per char."""
    m = 40
    adv = []; x = 0.0
    for i, ch in enumerate(text):
        w = fnt.getlength(text[:i + 1]) - fnt.getlength(text[:i])
        adv.append((x, x + w)); x += w + tracking
    asc, desc = fnt.getmetrics()
    im = Image.new('L', (int(x + 2 * m), asc + desc + 2 * m), 0)
    d = ImageDraw.Draw(im)
    if tracking == 0:
        d.text((m, m), text, font=fnt, fill=255)
    else:
        for (x0, _), ch in zip(adv, text): d.text((m + x0, m), ch, font=fnt, fill=255)
    return np.asarray(im, np.float32) / 255.0, [(a + m, b + m) for a, b in adv]

def make_sprite(mask, color=WHITE, glow=0.45, glow_sigma=16, shadow=0.0, gradient=None, pad=70):
    m = np.pad(mask, pad)
    h, w = m.shape
    rgb = np.empty((h, w, 3), np.float32); rgb[:] = np.array(color[::-1], np.float32) / 255  # BGR
    a = m.copy()
    if gradient is not None:  # (top_rgb, bottom_rgb, top_alpha, bottom_alpha) over ink rows
        rows = np.where(mask.max(1) > 0.05)[0]
        y0, y1 = rows[0] + pad, rows[-1] + pad
        g = np.clip((np.arange(h) - y0) / max(1, y1 - y0), 0, 1)[:, None]
        c0 = np.array(gradient[0][::-1], np.float32) / 255; c1 = np.array(gradient[1][::-1], np.float32) / 255
        rgb = (c0[None, None] * (1 - g[..., None]) + c1[None, None] * g[..., None]) * np.ones((h, w, 1), np.float32)
        a = a * (gradient[2] * (1 - g) + gradient[3] * g)
    out = rgb * a[..., None]; oa = a.copy()
    if glow > 0:
        gl = cv2.GaussianBlur(m, (0, 0), glow_sigma) * glow
        gc = np.array(color[::-1], np.float32) / 255
        out = out + gc[None, None] * gl[..., None] * (1 - oa[..., None]); oa = oa + gl * (1 - oa)
    if shadow > 0:
        sh = cv2.GaussianBlur(np.roll(m, 5, 0), (0, 0), 9) * shadow
        oa = oa + sh * (1 - oa)
    return np.dstack([out, oa]).astype(np.float32)

def blit(frame, spr, cx, cy, scx, scy, s=1.0, blur=0.0, a=1.0):
    """Composite premultiplied BGRA sprite so that sprite point (scx,scy) lands on (cx,cy), scaled by s."""
    if a <= 0.003: return
    sh, sw = spr.shape[:2]
    ox = cx - s * scx; oy = cy - s * scy
    x0 = int(math.floor(ox)); y0 = int(math.floor(oy))
    M = np.float32([[s, 0, ox - x0], [0, s, oy - y0]])
    dw, dh = int(math.ceil(sw * s)) + 2, int(math.ceil(sh * s)) + 2
    # cull to frame
    if x0 >= W or y0 >= H or x0 + dw <= 0 or y0 + dh <= 0: return
    img = cv2.warpAffine(spr, M, (dw, dh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    if blur > 0.4: img = cv2.GaussianBlur(img, (0, 0), blur)
    if a < 1: img *= a
    fx0, fy0 = max(0, x0), max(0, y0); fx1, fy1 = min(W, x0 + dw), min(H, y0 + dh)
    sub = img[fy0 - y0:fy1 - y0, fx0 - x0:fx1 - x0]
    reg = frame[fy0:fy1, fx0:fx1]
    reg *= (1 - sub[..., 3:4]); reg += sub[..., :3]

# ----------------------------------------------------------------------------- text units
UNITS = []   # every animated element

def _unit(spr, cx, cy, scx, scy, t_in, t_out, layer, **kw):
    u = dict(spr=spr, cx=cx, cy=cy, scx=scx, scy=scy, t_in=t_in, t_out=t_out, layer=layer,
             din=0.30, dout=0.22, bin=20, bout=14, sin=0.10, dyin=18, drift=0.025)
    u.update(kw); UNITS.append(u)

def text(txt, kind, size, cx, cy, t_in, t_out, layer='front', color=WHITE, glow=0.45, glow_sigma=16,
         shadow=0.22, gradient=None, stagger=None, tracking=0, **kw):
    """One line. If stagger is set, each letter is its own unit (pop-in like the reference 'KAMPUS!')."""
    fnt = font(kind, size)
    mask, adv = line_mask(txt, fnt, tracking)
    ys, xs = np.nonzero(mask > 0.05)
    icx, icy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
    pad = 70
    if not stagger:
        spr = make_sprite(mask, color, glow, glow_sigma, shadow, gradient, pad)
        _unit(spr, cx, cy, icx + pad, icy + pad, t_in, t_out, layer, **kw)
        return
    k = 0
    for i, ch in enumerate(txt):
        if ch == ' ': continue
        a0 = int(adv[i][0] - (adv[i][0] - adv[i - 1][1] if i else 0) / 2) - 2 if i else 0
        a1 = int(adv[i][1] + 3) if i < len(txt) - 1 else mask.shape[1]
        sub = np.zeros_like(mask); sub[:, a0:a1] = mask[:, a0:a1]
        sx = (adv[i][0] + adv[i][1]) / 2
        spr = make_sprite(sub, color, glow, glow_sigma, shadow, gradient, pad)
        p = dict(din=0.24, sin=0.45, dyin=46, bin=14)
        p.update(kw)
        _unit(spr, cx + (sx - icx), cy, sx + pad, icy + pad, t_in + k * stagger, t_out, layer, **p)
        k += 1

def words(seq, kind, size, x, y, layer='front', color=AMBER, align='center', lines=None, lh=1.18,
          glow=0.25, glow_sigma=10, shadow=0.0, t_out=None, **kw):
    """Words revealed one at a time. seq = [(word, t_in), ...]; lines = word counts per line."""
    fnt = font(kind, size)
    lines = lines or [len(seq)]
    asc, desc = fnt.getmetrics()
    space = fnt.getlength(' ')
    idx = 0
    for li, n in enumerate(lines):
        ws = seq[idx:idx + n]; idx += n
        widths = [fnt.getlength(w) for w, _ in ws]
        total = sum(widths) + space * (len(ws) - 1)
        x0 = x - total / 2 if align == 'center' else x
        ly = y + li * size * lh
        for (w, ti), ww in zip(ws, widths):
            mask, _ = line_mask(w, fnt)
            pad = 50
            spr = make_sprite(mask, color, glow, glow_sigma, shadow, None, pad)
            # anchor: left/baseline-ish (40 = line_mask margin)
            _unit(spr, x0 + ww / 2, ly, 40 + ww / 2 + pad, 40 + asc * 0.62 + pad, ti, t_out, layer,
                  **dict(dict(din=0.26, sin=0.06, dyin=10, bin=10, bout=10), **kw))
            x0 += ww + space

def strike(x0, x1, y, t_in, t_out, color=AMBER, thick=7, layer='front'):
    """Animated strike-through line (draws left->right)."""
    UNITS.append(dict(kind='strike', x0=x0, x1=x1, y=y, t_in=t_in, t_out=t_out, layer=layer,
                      color=np.array(color[::-1], np.float32) / 255, thick=thick))

def draw_units(frame, t, layer):
    for u in UNITS:
        if u['layer'] != layer or t < u['t_in'] or t > u['t_out']: continue
        if u.get('kind') == 'strike':
            p = eo((t - u['t_in']) / 0.28); po = clamp((t - (u['t_out'] - 0.2)) / 0.2)
            xe = int(lerp(u['x0'], u['x1'], p)); a = 1 - eio(po)
            y0, y1 = int(u['y'] - u['thick'] / 2), int(u['y'] + u['thick'] / 2)
            if xe > u['x0']:
                reg = frame[y0:y1, int(u['x0']):xe]
                reg *= (1 - a); reg += u['color'] * a
            continue
        tin, tout = u['t_in'], u['t_out']
        pi_ = clamp((t - tin) / u['din']); po = clamp((t - (tout - u['dout'])) / u['dout'])
        a = eo(pi_) * (1 - eio(po))
        blur = u['bin'] * (1 - eo(pi_)) + u['bout'] * eio(po)
        hold = clamp((t - tin) / max(0.01, tout - tin))
        s = (1 + u['sin'] * (1 - eo(pi_))) * (1 + u['drift'] * hold) * (1 - 0.035 * eio(po))
        dy = u['dyin'] * (1 - eo(pi_))
        blit(frame, u['spr'], u['cx'], u['cy'] + dy, u['scx'], u['scy'], s, blur, a)

# ----------------------------------------------------------------------------- grade / finishing
def _build_lut():
    x = np.arange(256, dtype=np.float32) / 255
    y = 0.020 + 0.90 * x
    y = y + 0.34 * (y * y * (3 - 2 * y) - y)                 # gentle S
    y = np.where(y > 0.78, 0.78 + (y - 0.78) * 0.72, y)       # highlight roll-off
    b = np.clip(y * 0.975 + 0.012, 0, 1)                      # a touch cooler in the shadows
    g = np.clip(y * 1.012, 0, 1)                              # pull pink/magenta out of the wall
    r = np.clip(y * 0.978, 0, 1)
    return [(c * 255).astype(np.uint8) for c in (b, g, r)]
LUT = _build_lut()

def grade(bgr, sat=0.84):
    ch = cv2.split(bgr)
    bgr = cv2.merge([cv2.LUT(c, l) for c, l in zip(ch, LUT)])
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    hsv[..., 1] = (hsv[..., 1].astype(np.float32) * sat).astype(np.uint8)
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

def _vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H * 0.45) / (H * 0.62)) ** 2)
    v = 1 - 0.30 * np.clip((r - 0.55) / 0.55, 0, 1) ** 1.6
    bot = np.clip((yy - H * 0.70) / (H * 0.30), 0, 1)
    v *= 1 - 0.42 * bot ** 1.4
    top = np.clip((H * 0.42 - yy) / (H * 0.42), 0, 1)
    v *= 1 - 0.30 * top ** 1.3                                 # graduated top: gives white type contrast
    return v[..., None]
VIG = _vignette()

_rng = np.random.default_rng(7)
GRAIN = [cv2.resize(_rng.normal(0, 0.016, (H // 2, W // 2)).astype(np.float32), (W, H))[..., None] for _ in range(6)]

# liquid-glass refraction field
def _glass_fields():
    out = []
    for seed in (3, 11):
        r = np.random.default_rng(seed)
        h = cv2.GaussianBlur(r.normal(0, 1, (H // 4, W // 4)).astype(np.float32), (0, 0), 22) * 6
        h += cv2.GaussianBlur(r.normal(0, 1, (H // 4, W // 4)).astype(np.float32), (0, 0), 5) * 1.2
        h /= np.abs(h).max()
        gy, gx = np.gradient(h)
        n = max(np.abs(gx).max(), np.abs(gy).max())
        gx, gy = cv2.resize(gx / n, (W, H)), cv2.resize(gy / n, (W, H))
        out.append((gx.astype(np.float32), gy.astype(np.float32)))
    return out
GLASS = None
GX, GY = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))

def glass(frame, k, phase):
    global GLASS
    if GLASS is None: GLASS = _glass_fields()
    (ax, ay), (bx, by) = GLASS
    dx = ax * (1 - phase) + bx * phase; dy = ay * (1 - phase) + by * phase
    amp = 150 * k
    out = cv2.remap(frame, GX + dx * amp, GY + dy * amp, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    spec = np.clip(dx * 0.75 - dy * 0.65, 0, 1) ** 3 * 2.6 * k
    spec2 = np.clip(-dx * 0.5 + dy * 0.8, 0, 1) ** 4 * 1.2 * k
    out += (spec + spec2)[..., None]
    return out * (1 - 0.15 * k) + 0.12 * k

# ----------------------------------------------------------------------------- sources
class Seq:
    """Sequential video reader (forward only, reopens if asked to go back)."""
    def __init__(self, path): self.path = path; self.cap = None; self.i = -1; self.last = None
    def get(self, idx):
        if self.cap is None or idx < self.i:
            self.cap = cv2.VideoCapture(self.path); self.i = -1
        while self.i < idx:
            ok, f = self.cap.read()
            if not ok: break
            self.last = f; self.i += 1
        return self.last

RAWR = Seq(RAW)
BR = {}
def broll(name):
    if name not in BR: BR[name] = Seq(f'{ROOT}/broll/v/{name}.mp4')
    return BR[name]

SHOT_IMG = None
def site_img():
    global SHOT_IMG
    if SHOT_IMG is None: SHOT_IMG = cv2.imread(f'{ROOT}/web/shots/m_home_full.png')
    return SHOT_IMG

def raw_and_matte(t):
    fi = min(NRAW - 1, max(0, int(round(t * FPS))))
    f = RAWR.get(fi)
    m = cv2.imread(f'{MATTE}/{fi:05d}.png', 0)
    return fi, grade(f), m

# ----------------------------------------------------------------------------- shots
# (type, t0, t1, params)
SHOTS = [
    ('th', 0.00, 3.00, dict(s=(1.00, 1.07), tgt=(540, 800))),
    ('th', 3.00, 6.75, dict(s=(1.30, 1.36), tgt=(540, 880))),
    ('br', 6.75, 8.95, dict(clip='45923')),
    ('br', 8.95, 10.45, dict(clip='22827')),
    ('th', 10.45, 11.85, dict(s=(1.50, 1.55), tgt=(540, 940))),
    ('br', 11.85, 13.35, dict(clip='20468')),
    ('th', 13.35, 14.75, dict(s=(1.28, 1.32), tgt=(540, 880))),
    ('th', 14.75, 16.05, dict(s=(1.03, 1.08), tgt=(540, 800))),
    ('br', 16.05, 17.45, dict(clip='6078')),
    ('th', 17.45, 19.35, dict(s=(1.40, 1.58), tgt=(540, 940))),
    ('th', 19.35, 20.45, dict(s=(1.26, 1.31), tgt=(540, 880))),
    ('web', 20.45, 22.80, dict(y=(0, 380))),
    ('th', 22.80, 25.20, dict(s=(1.46, 1.52), tgt=(540, 940))),
    ('web', 25.20, 27.40, dict(y=(5330, 6250))),
    ('th', 27.40, 29.27, dict(s=(1.30, 1.35), tgt=(540, 880))),
    ('th', 29.27, 32.65, dict(s=(1.02, 1.10), tgt=(540, 800))),
    ('th', 32.65, 34.75, dict(s=(1.40, 1.62), tgt=(540, 940))),
    ('web', 34.75, 36.75, dict(y=(10180, 10420))),
    ('th', 36.75, 38.85, dict(s=(1.45, 1.50), tgt=(540, 940))),
    ('th', 38.85, 41.00, dict(s=(1.28, 1.33), tgt=(540, 880))),
    ('th', 41.00, 42.65, dict(s=(1.03, 1.08), tgt=(540, 800))),
    ('end', 42.65, DUR, {}),
]
GLASS_CUTS = [6.75, 29.27]
FLASH_CUTS = [19.35, 34.75]

def shot_at(t):
    for s in SHOTS:
        if s[1] <= t < s[2]: return s
    return SHOTS[-1]

def th_compose(t, shot, behind=True):
    _, t0, t1, p = shot
    fi, src, m = raw_and_matte(t)
    pr = clamp((t - t0) / (t1 - t0))
    s = lerp(p['s'][0], p['s'][1], pr)
    hx = 530 + 0.6 * (HEAD['x'][fi] - 530); hy = HEAD['top'][fi] + 300
    tx = p['tgt'][0] - s * hx; ty = p['tgt'][1] - s * hy
    tx = min(0, max(W - s * 1080, tx)); ty = min(0, max(H - s * 1920, ty))
    M = np.float32([[s, 0, tx], [0, s, ty]])
    img = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32) / 255
    mm = cv2.warpAffine(m, M, (W, H), flags=cv2.INTER_LINEAR).astype(np.float32)[..., None] / 255
    if behind:
        bg = img.copy()
        draw_units(bg, t, 'behind')
        img = bg * (1 - mm) + img * mm
    return img, mm

def br_compose(t, shot):
    _, t0, t1, p = shot
    f = broll(p['clip']).get(int((t - t0) * FPS))
    f = grade(f, 0.80)
    pr = clamp((t - t0) / (t1 - t0)); s = 1.0 + 0.07 * pr
    M = np.float32([[s, 0, W / 2 * (1 - s)], [0, s, H / 2 * (1 - s)]])
    img = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32) / 255
    # soft legibility gradient behind lower-third type
    g = np.clip((np.arange(H, dtype=np.float32) - H * 0.45) / (H * 0.4), 0, 1)[:, None, None]
    return img * (1 - 0.40 * g)

_web_bg = None; _card = {}
CW, CH = 820, 1366
def web_bg():
    global _web_bg
    if _web_bg is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        top = np.array([62, 92, 23], np.float32) / 255      # BGR of a lit emerald
        bot = np.array([30, 40, 9], np.float32) / 255
        g = np.clip(yy / H, 0, 1)[..., None]
        bg = top * (1 - g) + bot * g
        r = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H * 0.3) / H) ** 2)[..., None]
        bg *= 1.15 - 0.5 * np.clip(r, 0, 1)
        _web_bg = bg.astype(np.float32)
    return _web_bg

def card_assets():
    if not _card:
        mask = np.zeros((CH, CW), np.uint8)
        R = 44
        cv2.rectangle(mask, (R, 0), (CW - R, CH), 255, -1); cv2.rectangle(mask, (0, R), (CW, CH - R), 255, -1)
        for cx, cy in ((R, R), (CW - R, R), (R, CH - R), (CW - R, CH - R)): cv2.circle(mask, (cx, cy), R, 255, -1, cv2.LINE_AA)
        _card['mask'] = cv2.GaussianBlur(mask.astype(np.float32) / 255, (0, 0), 0.7)
        pad = 120
        sh = np.pad(_card['mask'], pad)
        sh = cv2.GaussianBlur(np.roll(sh, 34, 0), (0, 0), 34) * 0.55
        _card['shadow'] = np.dstack([np.zeros(sh.shape + (3,), np.float32), sh]).astype(np.float32)
        _card['pad'] = pad
    return _card

def web_compose(t, shot):
    _, t0, t1, p = shot
    frame = web_bg().copy()
    c = card_assets()
    site = site_img()
    winh = int(CH * site.shape[1] / CW)
    pr = clamp((t - t0) / (t1 - t0))
    y = int(lerp(p['y'][0], p['y'][1], eio(pr)))
    crop = site[y:y + winh]
    crop = cv2.resize(crop, (CW, CH), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    a = c['mask'][..., None]
    spr = np.dstack([crop * a, c['mask']]).astype(np.float32)
    pi_ = clamp((t - t0) / 0.40); po = clamp((t - (t1 - 0.25)) / 0.25)
    al = eo(pi_) * (1 - eio(po)); blur = 22 * (1 - eo(pi_)) + 12 * eio(po)
    s = (0.92 + 0.08 * eo(pi_)) * (1 + 0.02 * pr)
    cy = 1125 + 90 * (1 - eo(pi_))
    blit(frame, c['shadow'], 540, cy, c['shadow'].shape[1] / 2, c['shadow'].shape[0] / 2, s, blur * 0.5, al)
    blit(frame, spr, 540, cy, CW / 2, CH / 2, s, blur, al)
    return frame

_logo = None
def logo_sprite():
    global _logo
    if _logo is None:
        im = cv2.imread(f'{ROOT}/web/logo6x.png').astype(np.float32) / 255
        h, w = im.shape[:2]
        mask = np.zeros((h, w), np.uint8); R = 60
        cv2.rectangle(mask, (R, 0), (w - R, h), 255, -1); cv2.rectangle(mask, (0, R), (w, h - R), 255, -1)
        for cx, cy in ((R, R), (w - R, R), (R, h - R), (w - R, h - R)): cv2.circle(mask, (cx, cy), R, 255, -1, cv2.LINE_AA)
        m = cv2.GaussianBlur(mask.astype(np.float32) / 255, (0, 0), 0.8)
        pad = 60
        spr = np.dstack([im * m[..., None], m])
        _logo = np.pad(spr, ((pad, pad), (pad, pad), (0, 0))).astype(np.float32)
    return _logo

def end_compose(t, shot):
    t0 = shot[1]
    fi, src, _ = raw_and_matte(t)
    small = cv2.resize(src, (W // 6, H // 6), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), 6)
    bg = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255
    tint = np.array([40, 62, 18], np.float32) / 255
    bg = bg * 0.40 + tint * 0.22
    lg = logo_sprite()
    pi_ = clamp((t - (t0 + 0.25)) / 0.45)
    blit(bg, lg, 540, 760 + 20 * (1 - eo(pi_)), lg.shape[1] / 2, lg.shape[0] / 2,
         0.62 * (1.06 - 0.06 * eo(pi_)) * (1 + 0.015 * clamp((t - t0) / 2.5)), 16 * (1 - eo(pi_)), eo(pi_))
    return bg

# ----------------------------------------------------------------------------- the edit (type timeline)
def build_timeline():
    # 1  "School lo students ki exams aipothe relief."   (WIDE, head top ~490)
    text('Students', 'hero', 132, 540, 478, 0.82, 1.60, 'behind')
    text('EXAMS', 'anton', 340, 540, 450, 1.63, 2.45, 'behind', stagger=0.045, glow=0.35)
    text('relief.', 'serif', 230, 540, 430, 2.48, 3.02, 'behind', glow=0.55, glow_sigma=20)
    # 2  "Kani school management ki actual work start ayyedi appudu."   (MED)
    text('School', 'hero', 122, 540, 362, 3.44, 4.58, 'behind')
    text('management', 'hero', 122, 540, 478, 3.80, 4.58, 'behind')
    text('ACTUAL', 'anton', 250, 540, 270, 4.62, 6.70, 'behind', stagger=0.04, glow=0.3)
    text('WORK', 'anton', 250, 540, 470, 5.02, 6.70, 'behind', stagger=0.05, glow=0.3)
    words([('starts', 5.30), ('then.', 6.04)], 'semi', 50, 805, 720, 'front', align='left', lines=[1, 1], t_out=6.70)
    # 3  the list (b-roll montage)
    text('Marks', 'hero', 150, 540, 1330, 7.40, 8.92, 'front', shadow=0.4)
    words([('collect', 8.28)], 'semi', 56, 540, 1450, 'front', t_out=8.92, shadow=0.3)
    text('Subject-wise', 'hero', 130, 540, 1330, 9.06, 10.42, 'front', shadow=0.4)
    words([('enter', 9.58)], 'semi', 56, 540, 1450, 'front', t_out=10.42, shadow=0.3)
    text('totals', 'serif', 230, 540, 400, 10.54, 11.82, 'behind', glow=0.55, glow_sigma=20)
    words([('verify', 11.02)], 'semi', 52, 170, 560, 'front', align='left', t_out=11.82)
    text('GRADES', 'anton', 300, 540, 1300, 11.92, 13.32, 'front', stagger=0.045, glow=0.3, shadow=0.4)
    words([('assign', 12.36)], 'semi', 56, 540, 1480, 'front', t_out=13.32, shadow=0.3)
    text('Reports', 'hero', 138, 540, 478, 13.44, 14.72, 'behind')
    words([('prepare', 13.92)], 'semi', 50, 805, 720, 'front', align='left', t_out=14.72)
    text('Parents', 'hero', 132, 540, 478, 15.80, 16.04, 'behind', dout=0.12)
    text('Reports', 'hero', 150, 540, 1330, 16.10, 17.42, 'front', shadow=0.4)
    words([('sent', 16.40), ('to', 16.55), ('parents', 16.66)], 'semi', 56, 540, 1450, 'front', t_out=17.42, shadow=0.3)
    # 4  "Intha pedda process untadi."   giant grey word behind her
    words([('such', 17.52), ('a', 17.80), ('big', 17.95)], 'semi', 54, 540, 285, 'behind', t_out=19.28)
    text('PROCESS', 'anton', 300, 540, 455, 18.24, 19.28, 'behind', glow=0,
         gradient=((40, 40, 42), (120, 118, 116), 0.92, 0.40), stagger=0.035, sin=0.2, dyin=30)
    # 5  "Andhuke Taara lo ..."  -> Taara
    words([("that's", 19.40), ('why', 19.60)], 'semi', 52, 540, 250, 'behind', t_out=20.42)
    text('Taara', 'serif', 250, 540, 425, 19.84, 20.42, 'behind', glow=0.6, glow_sigma=22, dout=0.14)
    text('Exam creation', 'hero', 92, 540, 220, 21.12, 22.76, 'front')
    words([('from', 21.60), ('the', 21.76), ('very', 21.80), ('first', 21.86), ('stage', 21.92)], 'semi', 44, 540, 318,
          'front', t_out=22.76)
    # 6  marks -> results -> performance
    text('Marks', 'hero', 150, 540, 475, 23.02, 23.58, 'behind', dout=0.14)
    text('Results', 'hero', 150, 540, 475, 23.62, 24.68, 'behind', dout=0.14)
    words([("students'", 24.10), ('academic', 24.34)], 'semi', 50, 540, 375, 'behind', t_out=25.16)
    text('Performance', 'hero', 136, 540, 475, 24.74, 25.16, 'behind', dout=0.12)
    words([('one', 26.08), ('complete', 26.30)], 'semi', 48, 540, 150, 'front', t_out=27.36)
    text('WORKFLOW', 'anton', 190, 540, 300, 26.82, 27.36, 'front', stagger=0.035, glow=0.3, dout=0.14)
    text('Continuous', 'hero', 128, 540, 478, 27.52, 29.22, 'behind')
    words([("that's", 28.26), ('how', 28.40), ('we', 28.62), ('built', 28.70), ('it.', 28.80)], 'semi', 46, 770, 700,
          'front', align='left', lines=[2, 3], t_out=29.22)
    # 7  "So, exam management ante marks enter cheyadam kaadu."
    text('Exam', 'hero', 124, 540, 362, 29.94, 31.10, 'behind')
    text('management', 'hero', 124, 540, 478, 30.32, 31.10, 'behind')
    text('entering marks', 'serif', 150, 540, 440, 31.20, 32.62, 'behind', glow=0.5, glow_sigma=18)
    _w = font('serif', 150).getlength('entering marks')
    strike(540 - _w / 2 - 10, 540 + _w / 2 + 10, 452, 32.08, 32.62, layer='behind')
    # 8  "Oka complete academic journey."
    words([('a', 32.70), ('complete', 33.04), ('academic', 33.58)], 'semi', 54, 540, 260, 'behind', t_out=34.68)
    text('journey.', 'serif', 260, 540, 430, 34.10, 34.68, 'behind', glow=0.65, glow_sigma=24, dout=0.12)
    # 9  "...Taara gurinchi telusukovalani ... curious ga anipisthundi kada?"
    words([('want', 35.30), ('to', 35.42), ('know', 35.50), ('about', 35.60)], 'semi', 46, 540, 150, 'front', t_out=36.72)
    text('Taara?', 'serif', 170, 540, 300, 35.70, 36.72, 'front', glow=0.55, glow_sigma=20)
    text('curious?', 'serif', 250, 540, 430, 37.46, 38.80, 'behind', glow=0.6, glow_sigma=22)
    # 10 "Aithe fast ga comment cheyandi."
    words([('then,', 38.92), ('fast', 39.38)], 'semi', 54, 540, 285, 'behind', t_out=40.96)
    text('COMMENT', 'anton', 280, 540, 455, 40.02, 40.96, 'behind', stagger=0.04, glow=0.3)
    # 11 "Memu mimmalni malli contact avuthamu."
    words([("We'll", 41.14), ('contact', 41.62), ('you.', 41.96)], 'hero', 104, 540, 250, 'behind', color=WHITE,
          glow=0.4, glow_sigma=14, t_out=42.62, lines=[1, 2], lh=1.05, bin=18, sin=0.08)
    # 12 end card copy
    text('Your school.', 'serifr', 100, 540, 1010, 43.20, DUR + 1, 'front', glow=0.25, din=0.45)
    text('One connected ERP.', 'serif', 100, 540, 1125, 43.50, DUR + 1, 'front', color=GOLD, glow=0.3, din=0.45)
    words([('taaraerp.com', 43.95)], 'jak', 40, 540, 1290, 'front', color=(230, 236, 232), glow=0.1, t_out=DUR + 1,
          tracking=0)

build_timeline()

# ----------------------------------------------------------------------------- frame
def render_frame(i):
    t = i / FPS
    shot = shot_at(t)
    kind = shot[0]
    mm = None
    if kind == 'th':
        img, mm = th_compose(t, shot)
    elif kind == 'br':
        img = br_compose(t, shot)
        draw_units(img, t, 'behind')
    elif kind == 'web':
        img = web_compose(t, shot)
    else:
        img = end_compose(t, shot)
        # dissolve from the last talking-head shot
        p = clamp((t - shot[1]) / 0.40)
        if p < 1:
            prev = SHOTS[SHOTS.index(shot) - 1]
            a, _ = th_compose(t, prev)
            draw_units(a, t, 'front')
            img = cv2.GaussianBlur(a, (0, 0), 1 + 18 * eio(p)) * (1 - eio(p)) + img * eio(p)
    draw_units(img, t, 'front')

    # transitions
    for T in GLASS_CUTS:
        if T - 0.17 <= t < T + 0.17:
            k = math.sin(math.pi * clamp((t - (T - 0.17)) / 0.34))
            img = glass(img, k, clamp((t - (T - 0.17)) / 0.34))
    for T in FLASH_CUTS:
        if T - 0.14 <= t < T and mm is not None:
            k = clamp((t - (T - 0.14)) / 0.14)
            bloom = cv2.GaussianBlur(mm, (0, 0), 22)
            if bloom.ndim == 2: bloom = bloom[..., None]
            img = img + bloom * (1.4 * k ** 1.5) + mm * (0.8 * k ** 2) + 0.10 * k
        elif T <= t < T + 0.10:
            k = 1 - (t - T) / 0.10
            img = img + 0.35 * k ** 2

    if kind != 'web':
        img = img * VIG
    img = img + GRAIN[i % len(GRAIN)]
    return (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)

def main():
    mode = sys.argv[1]
    if mode == 'stills':
        os.makedirs(f'{ROOT}/stills', exist_ok=True)
        for ts in sys.argv[2:]:
            t = float(ts); f = render_frame(int(round(t * FPS)))
            cv2.imwrite(f'{ROOT}/stills/{t:06.2f}.jpg', f, [cv2.IMWRITE_JPEG_QUALITY, 88])
        return
    f0, f1, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}',
                            '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '14',
                            '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(f0, min(f1, NF)):
        enc.stdin.write(render_frame(i).tobytes())
        if (i - f0) % 60 == 0: print(out, i, flush=True)
    enc.stdin.close(); enc.wait()

if __name__ == '__main__':
    main()
