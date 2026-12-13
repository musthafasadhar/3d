#!/usr/bin/env python3
"""Taara ERP reel compositor — v2 (retention cut).

Look: speaker kept at raw colour (no grade on her; only the wall behind her is shaped via the
person matte). Type is a white->orange vertical gradient with a soft shadow. Every text hit has
motion (mask-rise, scroll-out, elastic letter pops, blur-ins), a camera pulse and a sound effect.
Opens with a slide-up-from-black entrance; cuts use vertical swipe ("scroll") transitions, punch-zooms,
liquid glass and glow flashes. Sound design is deliberately minimal: no whooshes or pops, only a soft
low thud under the big headline words.

Usage:
  python3 render.py stills t1 t2 ...        -> JPG stills into $REEL_ASSETS/stills
  python3 render.py chunk <f0> <f1> <out>   -> renders frames [f0, f1) to an mp4
  python3 render.py sfx <out.json>          -> writes the sound-effect cue list
"""
import os, sys, math, json, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

ROOT = os.environ.get('REEL_ASSETS', '/tmp/claude-0/s/656709534057/scratchpad')
W, H, FPS = 1080, 1920, 30
DUR = 45.2
NF = int(round(DUR * FPS))
RAW = f'{ROOT}/raw_sdr.mp4'   # HLG HDR source tone-mapped to SDR BT.709 (hable)
MATTE = f'{ROOT}/matte'
HEAD = json.load(open(f'{ROOT}/head.json'))
NRAW = len(HEAD['top'])
FD = f'{ROOT}/assets/fonts'
INTER = '/usr/share/fonts/opentype/inter'
WHITE = (255, 255, 255)
ORANGE = (255, 104, 0)
SUPPORT = (255, 146, 52)
GOLD = (238, 212, 140)
GRAD = (ORANGE, WHITE, 1.0, 1.0)            # top -> bottom (orange crown, white base)
WARM = (255, 170, 95)

cv2.setNumThreads(2)

def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return x * x * (3 - 2 * x)
def lerp(a, b, p): return a + (b - a) * p
def backout(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

# ----------------------------------------------------------------------------- fonts
_fc = {}
def font(kind, size):
    key = (kind, size)
    if key in _fc: return _fc[key]
    paths = {'hero': f'{INTER}/InterDisplay-ExtraBold.otf', 'semi': f'{INTER}/InterDisplay-Bold.otf',
             'xb': f'{INTER}/InterDisplay-ExtraBold.otf', 'anton': f'{FD}/Anton.ttf',
             'serif': f'{FD}/NewsreaderItalic.ttf', 'serifr': f'{FD}/Newsreader.ttf', 'jak': f'{FD}/Jakarta.ttf'}
    f = ImageFont.truetype(paths[kind], size)
    if kind in ('serif', 'serifr', 'jak'):
        vals = []
        for ax in f.get_variation_axes():
            n = ax['name']; n = n.decode() if isinstance(n, bytes) else str(n)
            vals.append(72 if ('pt' in n.lower() or 'optic' in n.lower()) else {'serif': 440, 'serifr': 430, 'jak': 600}[kind])
        f.set_variation_by_axes(vals)
    _fc[key] = f
    return f

# ----------------------------------------------------------------------------- sprites
def line_mask(text, fnt, tracking=0):
    m = 40; adv = []; x = 0.0
    for i, ch in enumerate(text):
        w = fnt.getlength(text[:i + 1]) - fnt.getlength(text[:i])
        adv.append((x, x + w)); x += w + tracking
    asc, desc = fnt.getmetrics()
    im = Image.new('L', (int(x + 2 * m), asc + desc + 2 * m), 0)
    d = ImageDraw.Draw(im)
    if tracking == 0: d.text((m, m), text, font=fnt, fill=255)
    else:
        for (x0, _), ch in zip(adv, text): d.text((m + x0, m), ch, font=fnt, fill=255)
    return np.asarray(im, np.float32) / 255.0, [(a + m, b + m) for a, b in adv]

def make_sprite(mask, color=WHITE, glow=0.25, glow_sigma=14, shadow=0.35, gradient=None, pad=70, ink=None):
    m = np.pad(mask, pad); h, w = m.shape
    a = m.copy()
    if gradient is not None:
        rows = np.where(mask.max(1) > 0.05)[0] if ink is None else np.array(ink)
        y0, y1 = rows[0] + pad, rows[-1] + pad
        g = np.clip((np.arange(h, dtype=np.float32) - y0) / max(1, y1 - y0), 0, 1)[:, None]
        c0 = np.array(gradient[0][::-1], np.float32) / 255; c1 = np.array(gradient[1][::-1], np.float32) / 255
        g2 = g ** 1.7
        rgb = (c0[None, None] * (1 - g2[..., None]) + c1[None, None] * g2[..., None]) * np.ones((h, w, 1), np.float32)
        a = a * (gradient[2] * (1 - g) + gradient[3] * g)
        gc = np.array(WARM[::-1], np.float32) / 255
    else:
        rgb = np.empty((h, w, 3), np.float32); rgb[:] = np.array(color[::-1], np.float32) / 255
        gc = rgb[0, 0]
    out = rgb * a[..., None]; oa = a.copy()
    if glow > 0:
        gl = cv2.GaussianBlur(m, (0, 0), glow_sigma) * glow
        out = out + gc[None, None] * gl[..., None] * (1 - oa[..., None]); oa = oa + gl * (1 - oa)
    if shadow > 0:
        sh = np.clip(cv2.GaussianBlur(np.roll(m, 5, 0), (0, 0), 7) * shadow * 1.25 + cv2.GaussianBlur(m, (0, 0), 26) * shadow * 0.9, 0, 0.95)
        oa = oa + sh * (1 - oa)
    return np.dstack([out, oa]).astype(np.float32)

def blit(frame, spr, cx, cy, scx, scy, s=1.0, blur=0.0, a=1.0, clip_top=None, clip_bot=None):
    if a <= 0.003: return
    sh, sw = spr.shape[:2]
    ox = cx - s * scx; oy = cy - s * scy
    x0 = int(math.floor(ox)); y0 = int(math.floor(oy))
    M = np.float32([[s, 0, ox - x0], [0, s, oy - y0]])
    dw, dh = int(math.ceil(sw * s)) + 2, int(math.ceil(sh * s)) + 2
    if x0 >= W or y0 >= H or x0 + dw <= 0 or y0 + dh <= 0: return
    img = cv2.warpAffine(spr, M, (dw, dh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    if blur > 0.4: img = cv2.GaussianBlur(img, (0, 0), blur)
    if a < 1: img *= a
    fx0, fy0 = max(0, x0), max(0, y0); fx1, fy1 = min(W, x0 + dw), min(H, y0 + dh)
    if clip_top is not None: fy0 = max(fy0, int(clip_top))
    if clip_bot is not None: fy1 = min(fy1, int(clip_bot))
    if fy1 <= fy0 or fx1 <= fx0: return
    sub = img[fy0 - y0:fy1 - y0, fx0 - x0:fx1 - x0]
    reg = frame[fy0:fy1, fx0:fx1]
    reg *= (1 - sub[..., 3:4]); reg += sub[..., :3]

# ----------------------------------------------------------------------------- cues: units, sfx, camera hits
UNITS, SFX, HITS = [], [], []
# transient position (s) inside each SFX file, so the hit lands on the cue time
SFX_HIT = {'2358': 0.0, '2354': 0.0, '2364': 0.0, '2357': 0.0, '1109': 0.0, '2568': 0.0, '1125': 0.07,
           '1143': 0.45, '2902': 1.0, '1144': 6.3, '2870': 0.0, '2627': 0.22, '1461': 0.08, '166': 0.25,
           '1492': 1.0, '1489': 0.65, '2350': 0.3, '2903': 0.85, '3005': 0.0, '951': 0.0, '1133': 0.1,
           '1471': 0.40, '1486': 0.62, '498': 0.09, '3115': 0.11, '1490': 0.72, '645': 1.93}
def fx(name, t, vol, dur=None):
    c = dict(file=f'sfx_{name}.mp3', t=round(t - SFX_HIT[name], 3), vol=vol)
    if dur: c['dur'] = dur
    SFX.append(c)
def hit(t, amp=0.025, shake=0.0): HITS.append((t, amp, shake))

# No whooshes / pops: only a soft low thud under the big headline words.
DEFAULT_SFX = {'rise': None, 'pop': ('498', 0.22), 'blur': None}

def _unit(spr, cx, cy, scx, scy, t_in, t_out, layer, **kw):
    u = dict(spr=spr, cx=cx, cy=cy, scx=scx, scy=scy, t_in=t_in, t_out=t_out, layer=layer, mode='blur',
             din=0.30, dout=0.24, bin=18, bout=12, sin=0.10, dyin=22, drift=0.03, half=40, rise=80)
    u.update(kw); UNITS.append(u)

def text(txt, kind, size, cx, cy, t_in, t_out, layer='front', color=WHITE, glow=0.25, glow_sigma=14,
         shadow=0.5, gradient='auto', stagger=None, tracking=0, mode=None, sfx='auto', camera=True, **kw):
    fnt = font(kind, size)
    mask, adv = line_mask(txt, fnt, tracking)
    ys, xs = np.nonzero(mask > 0.05)
    icx, icy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
    half = (ys.max() - ys.min()) / 2
    ink = (ys.min(), ys.max())
    if gradient == 'auto': gradient = GRAD if color == WHITE else None
    mode = mode or ('pop' if stagger else 'rise' if kind in ('hero', 'xb', 'semi') else 'blur')
    pad = 70
    if sfx == 'auto': sfx = DEFAULT_SFX[mode]
    if sfx: fx(sfx[0], t_in, sfx[1])
    if camera: hit(t_in, 0.05 if mode == 'pop' else 0.025, 1.0 if mode == 'pop' else 0.0)
    if not stagger:
        spr = make_sprite(mask, color, glow, glow_sigma, shadow, gradient, pad, ink)
        _unit(spr, cx, cy, icx + pad, icy + pad, t_in, t_out, layer, mode=mode, half=half, **kw)
        return
    k = 0
    for i, ch in enumerate(txt):
        if ch == ' ': continue
        a0 = int(adv[i][0] - (adv[i][0] - adv[i - 1][1]) / 2) - 2 if i else 0
        a1 = int(adv[i][1] + 3) if i < len(txt) - 1 else mask.shape[1]
        sub = np.zeros_like(mask); sub[:, a0:a1] = mask[:, a0:a1]
        sx = (adv[i][0] + adv[i][1]) / 2
        spr = make_sprite(sub, color, glow, glow_sigma, shadow, gradient, pad, ink)
        p = dict(din=0.34, bin=10); p.update(kw)
        _unit(spr, cx + (sx - icx), cy, sx + pad, icy + pad, t_in + k * stagger, t_out, layer, mode='pop', half=half, **p)
        k += 1

def words(seq, kind, size, x, y, layer='front', color=SUPPORT, align='center', lines=None, lh=1.18,
          glow=0.15, glow_sigma=8, shadow=0.45, t_out=None, gradient=None, sfx=None, **kw):
    """Words revealed one at a time (mask-rise); one soft air swoosh as the line starts."""
    fnt = font(kind, size)
    lines = lines or [len(seq)]
    asc, desc = fnt.getmetrics(); space = fnt.getlength(' ')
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
            spr = make_sprite(mask, color, glow, glow_sigma, shadow, gradient, pad, (40 + asc * 0.25, 40 + asc))
            if sfx and (w, ti) == seq[0]: fx(sfx[0], ti, sfx[1])
            p = dict(mode='rise', rise=size * 0.9, half=size * 0.55, din=0.24, dout=0.2); p.update(kw)
            _unit(spr, x0 + ww / 2, ly, 40 + ww / 2 + pad, 40 + asc * 0.62 + pad, ti, t_out, layer, **p)
            x0 += ww + space

def strike(x0, x1, y, t_in, t_out, color=ORANGE, thick=8, layer='front'):
    UNITS.append(dict(kind='strike', x0=x0, x1=x1, y=y, t_in=t_in, t_out=t_out, layer=layer,
                      color=np.array(color[::-1], np.float32) / 255, thick=thick))

def ticker(items, y0, t_start, t_end, size=84, row=122):
    """Scrolling checklist: current item bright, previous scroll up and dim, progress bar fills."""
    fnt = font('hero', size); nf = font('semi', 40)
    its = []
    for i, (label, t) in enumerate(items):
        mask, _ = line_mask(label, fnt); ys, xs = np.nonzero(mask > 0.05)
        spr = make_sprite(mask, gradient=GRAD, glow=0.2, shadow=0.45, ink=(ys.min(), ys.max()))
        num = f'{i + 1:02d}'
        nm, _ = line_mask(num, nf); nys, nxs = np.nonzero(nm > 0.05)
        nspr = make_sprite(nm, SUPPORT, glow=0.1, shadow=0.4)
        its.append(dict(spr=spr, scx=(xs.min() + xs.max()) / 2 + 70, scy=(ys.min() + ys.max()) / 2 + 70,
                        w=xs.max() - xs.min(), nspr=nspr, nscx=(nxs.min() + nxs.max()) / 2 + 70,
                        nscy=(nys.min() + nys.max()) / 2 + 70, nw=nxs.max() - nxs.min(), t=t))
        hit(t, 0.03)
    UNITS.append(dict(kind='ticker', items=its, y0=y0, row=row, t_in=t_start, t_out=t_end, layer='front'))

def draw_ticker(frame, u, t):
    its = u['items']; n = len(its)
    k = sum(1 for it in its if it['t'] <= t) - 1
    f = -1.0 if k < 0 else (k - 1) + eo((t - its[k]['t']) / 0.38)
    win = eo((t - u['t_in']) / 0.3) * (1 - eio((t - (u['t_out'] - 0.3)) / 0.3))
    for i, it in enumerate(its):
        d = i - f
        if d < -1.8 or d >= 1.0: continue
        a = clamp(1 - d) if d > 0 else (1 - 0.6 * min(1, -d)) * clamp((1.8 + d) / 0.8)
        a *= win
        s = 1 - 0.25 * min(1, abs(d))
        y = u['y0'] + d * u['row'] * (0.85 if d < 0 else 1)
        blur = 2.5 * min(1.5, abs(d))
        blit(frame, it['spr'], 540 + 30 * s, y, it['scx'], it['scy'], s, blur, a)
        nx = 540 + 30 * s - s * it['w'] / 2 - 26 - it['nw'] / 2
        blit(frame, it['nspr'], nx, y, it['nscx'], it['nscy'], s, blur, a)
    # progress bar
    if win > 0.01:
        bw, by = 560, int(u['y0'] + 84)
        x0 = 540 - bw // 2 + 30
        reg = frame[by:by + 6, x0:x0 + bw]; reg *= (1 - 0.35 * win); reg += 0.35 * win
        fill = int(bw * clamp((f + 1) / n))
        if fill > 0:
            col = np.array(ORANGE[::-1], np.float32) / 255
            reg = frame[by:by + 6, x0:x0 + fill]; reg *= (1 - win); reg += col * win

def draw_units(frame, t, layer, shot=None):
    for u in UNITS:
        if u['layer'] != layer or t < u['t_in'] or t > u['t_out']: continue
        if shot is not None and not (shot[1] - 0.4 <= u['t_in'] < shot[2]): continue
        kind = u.get('kind')
        if kind == 'ticker': draw_ticker(frame, u, t); continue
        if kind == 'strike':
            p = eo((t - u['t_in']) / 0.28); po = clamp((t - (u['t_out'] - 0.2)) / 0.2)
            xe = int(lerp(u['x0'], u['x1'], p)); a = 1 - eio(po)
            y0, y1 = int(u['y'] - u['thick'] / 2), int(u['y'] + u['thick'] / 2)
            if xe > u['x0']:
                reg = frame[y0:y1, int(u['x0']):xe]; reg *= (1 - a); reg += u['color'] * a
            continue
        tin, tout = u['t_in'], u['t_out']
        pi_ = clamp((t - tin) / u['din']); po = clamp((t - (tout - u['dout'])) / u['dout'])
        hold = clamp((t - tin) / max(0.01, tout - tin))
        ct = cb = None
        if u['mode'] == 'rise':      # rises out of a mask line, scrolls up and out
            e, x = eo(pi_), eio(po)
            a = clamp(pi_ * 2.5) * (1 - x)
            dy = u['rise'] * (1 - e) - u['rise'] * 0.7 * x
            blur = 3 * (1 - e) + 9 * x
            s = 1 + u['drift'] * hold
            if pi_ < 1: cb = u['cy'] + u['half'] + 14
            if po > 0: ct = u['cy'] - u['half'] - 14
        elif u['mode'] == 'pop':     # elastic overshoot
            s = lerp(1.75, 1.0, backout(pi_)) * (1 + u['drift'] * hold) * (1 - 0.06 * eio(po))
            a = eo(clamp(pi_ * 2)) * (1 - eio(po))
            blur = 10 * (1 - eo(pi_)) + 12 * eio(po)
            dy = -30 * eio(po)
        else:                        # blur-in (serif)
            a = eo(pi_) * (1 - eio(po))
            blur = u['bin'] * (1 - eo(pi_)) + u['bout'] * eio(po)
            s = (1 + u['sin'] * (1 - eo(pi_))) * (1 + u['drift'] * hold) * (1 - 0.035 * eio(po))
            dy = u['dyin'] * (1 - eo(pi_)) - 20 * eio(po)
        blit(frame, u['spr'], u['cx'], u['cy'] + dy, u['scx'], u['scy'], s, blur, a, ct, cb)

# ----------------------------------------------------------------------------- camera energy
def cam(t):
    """zoom multiplier and shake offset from text hits."""
    z = 0.0; sx = sy = 0.0
    for th, amp, sh in HITS:
        x = t - th
        if 0 <= x < 0.6:
            env = x / 0.07 if x < 0.07 else math.exp(-(x - 0.07) / 0.16)
            z += amp * env
            if sh:
                d = math.exp(-x / 0.09)
                sx += sh * 16 * math.sin(x * 95) * d; sy += sh * 12 * math.cos(x * 77) * d
    return 1 + z, sx, sy

# ----------------------------------------------------------------------------- finishing maps
def _maps():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H * 0.45) / (H * 0.62)) ** 2)
    vig = 1 - 0.30 * np.clip((r - 0.55) / 0.55, 0, 1) ** 1.6
    top = np.clip((H * 0.40 - yy) / (H * 0.40), 0, 1)
    bot = np.clip((yy - H * 0.62) / (H * 0.38), 0, 1)
    bgmap = vig * (1 - 0.50 * top ** 1.1)                        # wall only (behind her)
    brmap = vig * (1 - 0.40 * top ** 1.2) * (1 - 0.45 * bot ** 1.3)  # b-roll legibility
    return bgmap[..., None].astype(np.float32), brmap[..., None].astype(np.float32)
BGMAP, BRMAP = _maps()
_rng = np.random.default_rng(7)
GRAIN = [cv2.resize(_rng.normal(0, 0.010, (H // 2, W // 2)).astype(np.float32), (W, H))[..., None] for _ in range(6)]

def _glass_fields():
    out = []
    for seed in (3, 11):
        r = np.random.default_rng(seed)
        h = cv2.GaussianBlur(r.normal(0, 1, (H // 4, W // 4)).astype(np.float32), (0, 0), 22) * 6
        h += cv2.GaussianBlur(r.normal(0, 1, (H // 4, W // 4)).astype(np.float32), (0, 0), 5) * 1.2
        h /= np.abs(h).max(); gy, gx = np.gradient(h)
        n = max(np.abs(gx).max(), np.abs(gy).max())
        out.append((cv2.resize(gx / n, (W, H)).astype(np.float32), cv2.resize(gy / n, (W, H)).astype(np.float32)))
    return out
GLASS = None
GX, GY = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
def glass(frame, k, phase):
    global GLASS
    if GLASS is None: GLASS = _glass_fields()
    (ax, ay), (bx, by) = GLASS
    dx = ax * (1 - phase) + bx * phase; dy = ay * (1 - phase) + by * phase
    out = cv2.remap(frame, GX + dx * 150 * k, GY + dy * 150 * k, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    spec = np.clip(dx * 0.75 - dy * 0.65, 0, 1) ** 3 * 2.6 * k + np.clip(-dx * 0.5 + dy * 0.8, 0, 1) ** 4 * 1.2 * k
    return (out + spec[..., None]) * (1 - 0.15 * k) + 0.12 * k

# ----------------------------------------------------------------------------- sources
class Seq:
    """Forward-reading ffmpeg decoder (BT.709 matrix, so colours match the source exactly)."""
    def __init__(self, path): self.path = path; self.p = None; self.i = -1; self.last = None
    def _open(self, idx):
        if self.p: self.p.kill()
        self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{idx / FPS:.4f}', '-i', self.path,
                                   '-vf', 'scale=in_color_matrix=bt709:in_range=tv', '-f', 'rawvideo',
                                   '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=W * H * 3)
        self.i = idx - 1
    def get(self, idx):
        idx = max(0, idx)
        if self.p is None or idx < self.i or idx > self.i + 90: self._open(idx)
        while self.i < idx:
            b = self.p.stdout.read(W * H * 3)
            if len(b) < W * H * 3: break
            self.last = np.frombuffer(b, np.uint8).reshape(H, W, 3); self.i += 1
        return self.last

RAWR = Seq(RAW); BR = {}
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
    return fi, RAWR.get(fi), cv2.imread(f'{MATTE}/{fi:05d}.png', 0)

# ----------------------------------------------------------------------------- shots
SHOTS = [
    ('th', 0.00, 1.55, dict(s=(1.00, 1.06), tgt=(540, 800))),
    ('br', 1.55, 2.42, dict(clip='20235')),
    ('br', 2.42, 3.10, dict(clip='15016')),
    ('th', 3.10, 6.75, dict(s=(1.30, 1.37), tgt=(540, 880))),
    ('br', 6.75, 8.95, dict(clip='45923')),
    ('br', 8.95, 10.45, dict(clip='22827')),
    ('th', 10.45, 11.85, dict(s=(1.50, 1.56), tgt=(540, 940))),
    ('br', 11.85, 13.35, dict(clip='20468')),
    ('th', 13.35, 14.75, dict(s=(1.28, 1.33), tgt=(540, 880))),
    ('th', 14.75, 16.05, dict(s=(1.03, 1.09), tgt=(540, 800))),
    ('br', 16.05, 17.45, dict(clip='6078')),
    ('th', 17.45, 19.35, dict(s=(1.40, 1.58), tgt=(540, 940))),
    ('th', 19.35, 20.45, dict(s=(1.26, 1.32), tgt=(540, 880))),
    ('web', 20.45, 22.80, dict(y=(0, 380))),
    ('th', 22.80, 25.20, dict(s=(1.46, 1.53), tgt=(540, 940))),
    ('web', 25.20, 27.40, dict(y=(5330, 6250))),
    ('th', 27.40, 29.27, dict(s=(1.30, 1.36), tgt=(540, 880))),
    ('th', 29.27, 32.65, dict(s=(1.02, 1.11), tgt=(540, 800))),
    ('th', 32.65, 34.75, dict(s=(1.40, 1.62), tgt=(540, 940))),
    ('web', 34.75, 36.75, dict(y=(10180, 10420))),
    ('th', 36.75, 38.85, dict(s=(1.45, 1.51), tgt=(540, 940))),
    ('th', 38.85, 41.00, dict(s=(1.28, 1.34), tgt=(540, 880))),
    ('th', 41.00, 42.65, dict(s=(1.03, 1.09), tgt=(540, 800))),
    ('end', 42.65, DUR, {}),
]
# cut time -> transition
TRANS = {1.55: ('swipe', 1), 2.42: ('swipe', 1), 3.10: ('swipe', -1), 6.75: ('glass',), 8.95: ('swipe', 1),
         10.45: ('swipe', -1), 11.85: ('swipe', 1), 13.35: ('swipe', -1), 14.75: ('punch',), 16.05: ('swipe', 1),
         17.45: ('swipe', -1), 19.35: ('flash',), 20.45: ('cut',), 22.80: ('swipe', -1), 25.20: ('cut',),
         27.40: ('swipe', -1), 29.27: ('glass',), 32.65: ('punch',), 34.75: ('flash',), 36.75: ('swipe', -1),
         38.85: ('punch',), 41.00: ('punch',)}
SW = 0.13   # half-duration of a swipe

def transition_sfx():
    # transitions are silent (music + voice carry them); one low thud on the Taara reveal
    fx('498', 19.35, 0.18, dur=2.0)

def shot_at(t):
    for s in SHOTS:
        if s[1] <= t < s[2]: return s
    return SHOTS[-1]

def th_compose(t, shot):
    _, t0, t1, p = shot
    fi, src, m = raw_and_matte(t)
    pr = clamp((t - t0) / (t1 - t0))
    z, shx, shy = cam(t)
    s = lerp(p['s'][0], p['s'][1], pr) * z
    hx = 530 + 0.6 * (HEAD['x'][fi] - 530); hy = HEAD['top'][fi] + 300
    tx = p['tgt'][0] - s * hx; ty = p['tgt'][1] - s * hy
    tx = min(0, max(W - s * 1080, tx)) + shx; ty = min(0, max(H - s * 1920, ty)) + shy
    M = np.float32([[s, 0, tx], [0, s, ty]])
    img = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32) / 255
    mm = cv2.warpAffine(m, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)[..., None] / 255
    bg = img * BGMAP
    draw_units(bg, t, 'behind', shot)
    return bg * (1 - mm) + img * mm, mm

def br_compose(t, shot):
    _, t0, t1, p = shot
    f = broll(p['clip']).get(int((t - t0) * FPS))
    pr = clamp((t - t0) / (t1 - t0))
    z, shx, shy = cam(t)
    s = (1.0 + 0.08 * pr) * z
    M = np.float32([[s, 0, W / 2 * (1 - s) + shx], [0, s, H / 2 * (1 - s) + shy]])
    img = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32) / 255
    img = img * BRMAP
    draw_units(img, t, 'behind', shot)
    return img

_web_bg = None; _card = {}
CW, CH = 820, 1366
def web_bg():
    global _web_bg
    if _web_bg is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        top = np.array([62, 92, 23], np.float32) / 255; bot = np.array([30, 40, 9], np.float32) / 255
        g = np.clip(yy / H, 0, 1)[..., None]
        bg = top * (1 - g) + bot * g
        r = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H * 0.3) / H) ** 2)[..., None]
        _web_bg = (bg * (1.15 - 0.5 * np.clip(r, 0, 1))).astype(np.float32)
    return _web_bg

def card_assets():
    if not _card:
        mask = np.zeros((CH, CW), np.uint8); R = 44
        cv2.rectangle(mask, (R, 0), (CW - R, CH), 255, -1); cv2.rectangle(mask, (0, R), (CW, CH - R), 255, -1)
        for cx, cy in ((R, R), (CW - R, R), (R, CH - R), (CW - R, CH - R)): cv2.circle(mask, (cx, cy), R, 255, -1, cv2.LINE_AA)
        _card['mask'] = cv2.GaussianBlur(mask.astype(np.float32) / 255, (0, 0), 0.7)
        sh = np.pad(_card['mask'], 120)
        sh = cv2.GaussianBlur(np.roll(sh, 34, 0), (0, 0), 34) * 0.55
        _card['shadow'] = np.dstack([np.zeros(sh.shape + (3,), np.float32), sh]).astype(np.float32)
    return _card

def web_compose(t, shot):
    _, t0, t1, p = shot
    frame = web_bg().copy(); c = card_assets(); site = site_img()
    winh = int(CH * site.shape[1] / CW)
    pr = clamp((t - t0) / (t1 - t0))
    y = int(lerp(p['y'][0], p['y'][1], eio(pr)))
    crop = cv2.resize(site[y:y + winh], (CW, CH), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    spr = np.dstack([crop * c['mask'][..., None], c['mask']]).astype(np.float32)
    pi_ = clamp((t - t0) / 0.40); po = clamp((t - (t1 - 0.22)) / 0.22)
    al = eo(pi_) * (1 - 0.6 * eio(po)); blur = 22 * (1 - eo(pi_)) + 8 * eio(po)
    z, shx, shy = cam(t)
    s = (0.90 + 0.10 * backout(pi_)) * (1 + 0.03 * pr) * z
    cy = 1125 + 160 * (1 - eo(pi_)) - 120 * eio(po) + shy
    # slight 3-D swing: horizontal squash as the card lands
    blit(frame, c['shadow'], 540 + shx, cy, c['shadow'].shape[1] / 2, c['shadow'].shape[0] / 2, s, blur * 0.5, al)
    blit(frame, spr, 540 + shx, cy, CW / 2, CH / 2, s, blur, al)
    return frame

_logo = None
def logo_sprite():
    global _logo
    if _logo is None:
        im = cv2.imread(f'{ROOT}/web/logo6x.png').astype(np.float32) / 255
        h, w = im.shape[:2]; mask = np.zeros((h, w), np.uint8); R = 60
        cv2.rectangle(mask, (R, 0), (w - R, h), 255, -1); cv2.rectangle(mask, (0, R), (w, h - R), 255, -1)
        for cx, cy in ((R, R), (w - R, R), (R, h - R), (w - R, h - R)): cv2.circle(mask, (cx, cy), R, 255, -1, cv2.LINE_AA)
        m = cv2.GaussianBlur(mask.astype(np.float32) / 255, (0, 0), 0.8)
        _logo = np.pad(np.dstack([im * m[..., None], m]), ((60, 60), (60, 60), (0, 0))).astype(np.float32)
    return _logo

def end_compose(t, shot):
    t0 = shot[1]
    _, src, _ = raw_and_matte(t)
    small = cv2.GaussianBlur(cv2.resize(src, (W // 6, H // 6), interpolation=cv2.INTER_AREA), (0, 0), 6)
    bg = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255
    bg = bg * 0.40 + np.array([40, 62, 18], np.float32) / 255 * 0.22
    lg = logo_sprite(); pi_ = clamp((t - (t0 + 0.25)) / 0.5)
    blit(bg, lg, 540, 760 + 40 * (1 - eo(pi_)), lg.shape[1] / 2, lg.shape[0] / 2,
         0.62 * lerp(1.35, 1.0, backout(pi_)) * (1 + 0.015 * clamp((t - t0) / 2.5)), 14 * (1 - eo(pi_)), eo(pi_))
    return bg

def compose_shot(t, shot):
    k = shot[0]
    if k == 'th': return th_compose(t, shot)
    if k == 'br': return br_compose(t, shot), None
    if k == 'web': return web_compose(t, shot), None
    return end_compose(t, shot), None

# ----------------------------------------------------------------------------- the edit
def build_timeline():
    # HOOK (0-3.1): her -> exam sheet b-roll -> kids leaving school
    text('Students', 'hero', 136, 540, 478, 0.82, 1.52, 'behind')
    text('EXAMS', 'anton', 360, 540, 1010, 1.62, 2.40, 'front', stagger=0.05, glow=0.3)
    words([('are', 1.95), ('over.', 2.10)], 'semi', 58, 540, 1200, 'front', t_out=2.40)
    text('relief.', 'serif', 250, 540, 1330, 2.50, 3.08, 'front', glow=0.35, glow_sigma=18)
    # "Kani school management ki actual work start ayyedi appudu."
    text('School', 'hero', 122, 540, 362, 3.44, 4.56, 'behind')
    text('management', 'hero', 122, 540, 478, 3.80, 4.56, 'behind', sfx=None)
    text('ACTUAL', 'anton', 250, 540, 270, 4.62, 6.66, 'behind', stagger=0.04)
    text('WORK', 'anton', 250, 540, 470, 5.02, 6.66, 'behind', stagger=0.05)
    words([('starts', 5.30), ('then.', 6.04)], 'semi', 52, 805, 720, 'front', lines=[1, 1], align='left', t_out=6.66)
    # the list -> scrolling checklist across the montage
    ticker([('Collect marks', 7.40), ('Enter subject-wise', 9.08), ('Verify totals', 10.54),
            ('Assign grades', 11.92), ('Prepare reports', 13.44), ('Send to parents', 15.84)],
           y0=330, t_start=7.25, t_end=17.40)
    # "Intha pedda process untadi."
    words([('such', 17.52), ('a', 17.80), ('big', 17.95)], 'semi', 56, 540, 285, 'behind', t_out=19.28)
    text('PROCESS', 'anton', 300, 540, 455, 18.24, 19.28, 'behind', glow=0.15, stagger=0.035,
         gradient=(ORANGE, WHITE, 0.75, 1.0))
    # "Andhuke Taara lo exam create chese stage nunchi"
    words([("that's", 19.40), ('why', 19.60)], 'semi', 54, 540, 250, 'behind', t_out=20.42)
    text('Taara', 'serif', 260, 540, 425, 19.84, 20.42, 'behind', glow=0.4, glow_sigma=20, dout=0.14,
         sfx=None)
    text('Exam creation', 'hero', 96, 540, 220, 21.12, 22.74, 'front')
    words([('from', 21.60), ('the', 21.76), ('very', 21.80), ('first', 21.86), ('stage', 21.92)], 'semi', 46, 540, 318,
          'front', t_out=22.74, sfx=None)
    # "marks, results, students academic performance ... one complete workflow"
    text('Marks', 'hero', 150, 540, 475, 23.02, 23.58, 'behind', dout=0.16)
    text('Results', 'hero', 150, 540, 475, 23.62, 24.68, 'behind', dout=0.16)
    words([("students'", 24.10), ('academic', 24.34)], 'semi', 52, 540, 360, 'behind', t_out=25.14)
    text('Performance', 'hero', 136, 540, 475, 24.74, 25.14, 'behind', dout=0.12)
    words([('one', 26.08), ('complete', 26.30)], 'semi', 50, 540, 150, 'front', t_out=27.36)
    text('WORKFLOW', 'anton', 190, 540, 300, 26.82, 27.36, 'front', stagger=0.035, dout=0.14)
    text('Continuous', 'hero', 128, 540, 478, 27.52, 29.20, 'behind')
    words([("that's", 28.26), ('how', 28.40), ('we', 28.62), ('built', 28.70), ('it.', 28.80)], 'semi', 48, 770, 700,
          'front', align='left', lines=[2, 3], t_out=29.20)
    # "So, exam management ante marks enter cheyadam kaadu."
    text('Exam', 'hero', 124, 540, 362, 29.94, 31.10, 'behind')
    text('management', 'hero', 124, 540, 478, 30.32, 31.10, 'behind', sfx=None)
    text('entering marks', 'serif', 150, 540, 440, 31.20, 32.62, 'behind', glow=0.3, glow_sigma=16)
    _w = font('serif', 150).getlength('entering marks')
    strike(540 - _w / 2 - 10, 540 + _w / 2 + 10, 452, 32.08, 32.62, layer='behind')
    hit(32.12, 0.04, 0.6)
    # "Oka complete academic journey."
    words([('a', 32.70), ('complete', 33.04), ('academic', 33.58)], 'semi', 56, 540, 260, 'behind', t_out=34.68)
    text('journey.', 'serif', 260, 540, 430, 34.10, 34.68, 'behind', glow=0.45, glow_sigma=22, dout=0.12)
    # "...Taara gurinchi telusukovalani ... curious ga anipisthundi kada?"
    words([('want', 35.30), ('to', 35.42), ('know', 35.50), ('about', 35.60)], 'semi', 48, 540, 150, 'front', t_out=36.70)
    text('Taara?', 'serif', 170, 540, 300, 35.70, 36.70, 'front', glow=0.35, glow_sigma=18)
    text('curious?', 'serif', 250, 540, 430, 37.46, 38.80, 'behind', glow=0.4, glow_sigma=20)
    # "Aithe fast ga comment cheyandi."
    words([('then,', 38.92), ('fast', 39.38)], 'semi', 56, 540, 285, 'behind', t_out=40.94)
    text('COMMENT', 'anton', 280, 540, 455, 40.02, 40.94, 'behind', stagger=0.04)
    # "Memu mimmalni malli contact avuthamu."
    words([("We'll", 41.14), ('contact', 41.62), ('you.', 41.96)], 'hero', 104, 540, 250, 'behind', color=WHITE,
          gradient=GRAD, glow=0.2, shadow=0.4, t_out=42.60, lines=[1, 2], lh=1.05, sfx=None)
    hit(41.62, 0.03)
    # end card
    text('Your school.', 'serifr', 100, 540, 1010, 43.20, DUR + 1, 'front', glow=0.15, din=0.45, camera=False,
         sfx=None)
    text('One connected ERP.', 'serif', 100, 540, 1125, 43.50, DUR + 1, 'front', color=GOLD, glow=0.2, din=0.45,
         camera=False, sfx=None)
    words([('taaraerp.com', 43.95)], 'jak', 40, 540, 1290, 'front', color=(232, 238, 234), glow=0.05, t_out=DUR + 1)
    transition_sfx()

build_timeline()

# ----------------------------------------------------------------------------- frame
INTRO = 0.62   # slide-up entrance length (s)
def intro(img, t):
    """Opening hook: the frame slides up from below out of black with motion blur, overshoots
    slightly and settles, then keeps a slow push-in until the first cut."""
    if t < INTRO:
        p = t / INTRO; e = backout(p)
        dy = 360 * (1 - e)
        z = 1.10 - 0.10 * eo(p)
    else:
        dy = 0.0; z = 1.0
    z *= 1 + 0.045 * eio(clamp(t / 1.55))
    M = np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z) + dy]])
    img = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if t < INTRO:
        k = int(1 + 120 * (1 - eo(p)) ** 1.5)
        if k > 2: img = cv2.blur(img, (1, k))
        img = img * eo(clamp(t / 0.30))
    return img

def render_frame(i):
    t = i / FPS
    shot = shot_at(t)
    img = None; mm = None
    for T, tr in TRANS.items():
        if tr[0] == 'swipe' and T - SW <= t < T + SW:
            A = next(s for s in SHOTS if abs(s[2] - T) < 1e-6); B = next(s for s in SHOTS if abs(s[1] - T) < 1e-6)
            a, _ = compose_shot(t, A); b, _ = compose_shot(t, B)
            p = eio((t - (T - SW)) / (2 * SW)); off = int(round(p * H))
            img = np.concatenate([a[off:], b[:off]]) if tr[1] > 0 else np.concatenate([b[H - off:], a[:H - off]])
            k = int(1 + 140 * math.sin(math.pi * clamp((t - (T - SW)) / (2 * SW))))
            if k > 2: img = cv2.blur(img, (1, k))
            break
    if img is None:
        img, mm = compose_shot(t, shot)
        if shot[0] == 'end':
            p = clamp((t - shot[1]) / 0.40)
            if p < 1:
                a, _ = th_compose(t, SHOTS[SHOTS.index(shot) - 1]); draw_units(a, t, 'front')
                img = cv2.GaussianBlur(a, (0, 0), 1 + 18 * eio(p)) * (1 - eio(p)) + img * eio(p)
    draw_units(img, t, 'front')

    for T, tr in TRANS.items():
        if tr[0] == 'glass' and T - 0.17 <= t < T + 0.17:
            ph = clamp((t - (T - 0.17)) / 0.34); img = glass(img, math.sin(math.pi * ph), ph)
        elif tr[0] == 'flash':
            if T - 0.14 <= t < T and mm is not None:
                k = clamp((t - (T - 0.14)) / 0.14)
                img = img + cv2.GaussianBlur(mm, (0, 0), 22)[..., None] * (1.4 * k ** 1.5) + mm * (0.8 * k ** 2) + 0.10 * k
            elif T <= t < T + 0.10:
                img = img + 0.35 * (1 - (t - T) / 0.10) ** 2
        elif tr[0] == 'punch' and T <= t < T + 0.22:
            p = (t - T) / 0.22; z = 1 + 0.14 * (1 - eo(p))
            M = np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]])
            img = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            sg = 7 * (1 - p)
            if sg > 0.5: img = cv2.GaussianBlur(img, (0, 0), sg)
            img = img + 0.10 * (1 - p) ** 2
    if t < 1.55: img = intro(img, t)
    img = img + GRAIN[i % len(GRAIN)]
    return (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)

def main():
    mode = sys.argv[1]
    if mode == 'sfx':
        json.dump(SFX, open(sys.argv[2], 'w'), indent=0); print(len(SFX), 'cues'); return
    if mode == 'stills':
        os.makedirs(f'{ROOT}/stills', exist_ok=True)
        for ts in sys.argv[2:]:
            t = float(ts); cv2.imwrite(f'{ROOT}/stills/{t:06.2f}.jpg', render_frame(int(round(t * FPS))),
                                       [cv2.IMWRITE_JPEG_QUALITY, 88])
        return
    f0, f1, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}',
                            '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264',
                            '-preset', 'medium', '-crf', '14', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709',
                            '-color_primaries', 'bt709', '-color_trc', 'bt709', out], stdin=subprocess.PIPE)
    for i in range(f0, min(f1, NF)):
        enc.stdin.write(render_frame(i).tobytes())
        if (i - f0) % 60 == 0: print(out, i, flush=True)
    enc.stdin.close(); enc.wait()

if __name__ == '__main__':
    main()
