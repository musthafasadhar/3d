#!/usr/bin/env python3
"""Taara ERP reel compositor, v6: "creator story" style (see STYLE_REFERENCE_2.md).

Look: speaker kept at raw colour (HLG source tone-mapped once; no grade on her). Word-by-word
captions the whole way in Montserrat Black Italic caps (yellow with a dark outline; keywords white on a
red tag), condensed italic yellow headlines (Anton + shear) often behind the head, a dark smoky band at
eye level, punch-in framing jumps, light-leak + white-flash transitions, a black-and-white spotlight
with face brackets, a grey-swirl scene with pills, a red negative headline scene, glitch transitions.
No stock footage: the explainer parts are 3-D motion graphics on a white studio floor rendered with
Blender (mg/*.py -> $REEL_ASSETS/mg/<name>/####.png), one of them as the plate behind her cut-out.
Sound: dark sub-heavy trap bed + low sub hits only (no bright whooshes); cues come from this file.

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
LIB = '/usr/share/fonts/truetype/liberation'
FD2 = f'{ROOT}/fonts2'   # Montserrat (Google Fonts)

# colours (BGR, 0-1)
def C(r, g, b): return np.array([b, g, r], np.float32) / 255
WHITE = C(255, 255, 255)
CYAN = C(44, 205, 242)
YELLOW = C(233, 240, 29)
RED = C(215, 38, 30)
DARK = C(16, 14, 12)

cv2.setNumThreads(2)

def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return x * x * (3 - 2 * x)
def lerp(a, b, p): return a + (b - a) * p
def backout(x, k=1.70158):
    x = clamp(x); return 1 + (k + 1) * (x - 1) ** 3 + k * (x - 1) ** 2

# ----------------------------------------------------------------------------- text sprites
_fc = {}
def font(kind, size):
    key = (kind, size)
    if key not in _fc:
        p = {'cap': f'{LIB}/LiberationSans-Regular.ttf', 'capb': f'{LIB}/LiberationSans-Bold.ttf',
             'anton': f'{FD}/Anton.ttf', 'mx': f'{FD2}/Montserrat-800i.ttf', 'mxb': f'{FD2}/Montserrat-900i.ttf',
             'mxu': f'{FD2}/Montserrat-800.ttf'}[kind]
        _fc[key] = ImageFont.truetype(p, size)
    return _fc[key]

def text_mask(text, fnt, tracking=0):
    m = 60; asc, desc = fnt.getmetrics()
    wid = sum(fnt.getlength(ch) + tracking for ch in text) if tracking else fnt.getlength(text)
    im = Image.new('L', (int(wid + 2 * m), asc + desc + 2 * m), 0); d = ImageDraw.Draw(im)
    if tracking:
        x = m
        for ch in text: d.text((x, m), ch, font=fnt, fill=255); x += fnt.getlength(ch) + tracking
    else: d.text((m, m), text, font=fnt, fill=255)
    return np.asarray(im, np.float32) / 255

def shear(mask, k):
    """italic: lean right by k (dx per px of height)."""
    h, w = mask.shape; extra = int(abs(k) * h) + 4
    M = np.float32([[1, -k, k * h + 2], [0, 1, 0]])
    return cv2.warpAffine(mask, M, (w + extra, h), flags=cv2.INTER_LINEAR)

_spr = {}
def sprite(text, kind, size, color, glow=None, glow_sigma=10, glow_a=0.0, shadow=0.5, hard=None, shear_k=0.0,
           tracking=0, extrude=None, stroke=None, tag=None):
    """Premultiplied BGRA float sprite, plus ink centre. hard=(dx,dy,alpha) hard drop shadow;
    extrude=(dx,dy,steps,color) 3-D extrusion. stroke=(px,color) outline. tag=(color,padx,pady,radius) solid
    rounded box behind the word (cap-height based, so every tagged word gets the same box height)."""
    key = (text, kind, size, tuple(color), None if glow is None else tuple(glow), glow_sigma, glow_a, shadow, hard,
           shear_k, tracking, None if extrude is None else (extrude[0], extrude[1], extrude[2], tuple(extrude[3])),
           None if stroke is None else (stroke[0], tuple(stroke[1])), None if tag is None else (tuple(tag[0]),) + tuple(tag[1:]))
    if key in _spr: return _spr[key]
    fnt = font(kind, size)
    m = text_mask(text, fnt, tracking)
    bm = None
    if tag:
        _, px_, py_, rad = tag
        adv0 = sum(fnt.getlength(ch) + tracking for ch in text) if tracking else fnt.getlength(text)
        _, ht, _, hb = fnt.getbbox('H')
        x0, x1, y0, y1 = int(60 - px_), int(60 + adv0 + px_), int(60 + ht - py_), int(60 + hb + py_)
        bm = np.zeros_like(m); rad = min(rad, (y1 - y0) // 2)
        cv2.rectangle(bm, (x0 + rad, y0), (x1 - rad, y1), 1.0, -1); cv2.rectangle(bm, (x0, y0 + rad), (x1, y1 - rad), 1.0, -1)
        for cx_, cy_ in ((x0 + rad, y0 + rad), (x1 - rad, y0 + rad), (x0 + rad, y1 - rad), (x1 - rad, y1 - rad)):
            cv2.circle(bm, (cx_, cy_), rad, 1.0, -1, cv2.LINE_AA)
        bm = cv2.GaussianBlur(bm, (0, 0), 0.7)
    if shear_k:
        m = shear(m, shear_k)
        if bm is not None: bm = shear(bm, shear_k)
    pad = 50; m = np.pad(m, pad); h, w = m.shape
    if bm is not None: bm = np.pad(bm, pad)
    sm = None
    if stroke:
        k = 2 * stroke[0] + 1
        sm = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
        sm = cv2.GaussianBlur(sm, (0, 0), 0.8)
    rgb = np.zeros((h, w, 3), np.float32); a = np.zeros((h, w), np.float32)
    def over(col, al):
        nonlocal rgb, a
        rgb = col * al[..., None] + rgb * (1 - al[..., None]); a = al + a * (1 - al)
    base = m if bm is None and sm is None else np.maximum.reduce([x for x in (m, bm, sm) if x is not None])
    if shadow:
        over(np.zeros(3, np.float32), np.clip(cv2.GaussianBlur(base, (0, 0), 12) * shadow, 0, 1))
        if bm is not None or sm is not None:   # tight contact shadow for tags / outlined words
            sh = cv2.warpAffine(base, np.float32([[1, 0, 4], [0, 1, 6]]), (w, h))
            over(np.zeros(3, np.float32), cv2.GaussianBlur(sh, (0, 0), 2.5) * 0.55)
    if glow is not None and glow_a:
        over(glow, np.clip(cv2.GaussianBlur(m, (0, 0), glow_sigma) * glow_a, 0, 1))
    if hard:
        dx, dy, ha = hard
        sh = cv2.warpAffine(m, np.float32([[1, 0, dx], [0, 1, dy]]), (w, h))
        over(np.zeros(3, np.float32), cv2.GaussianBlur(sh, (0, 0), 1.5) * ha)
    if extrude:
        dx, dy, n, col = extrude
        for i in range(n, 0, -1):
            sh = cv2.warpAffine(m, np.float32([[1, 0, dx * i / n], [0, 1, dy * i / n]]), (w, h))
            over(col * (0.55 + 0.45 * (1 - i / n)), sh)
    if bm is not None: over(tag[0], bm)
    if sm is not None: over(stroke[1], sm)
    over(color, m)
    spr = np.dstack([rgb, a]).astype(np.float32)   # rgb is composited over black = premultiplied
    ys, xs = np.nonzero(base > 0.05)
    asc = fnt.getmetrics()[0]
    adv = (sum(fnt.getlength(ch) + tracking for ch in text) if tracking else fnt.getlength(text))
    res = (spr, ((xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2), (xs.max() - xs.min(), ys.max() - ys.min()),
           (pad + 60, pad + 60 + asc, adv))
    _spr[key] = res
    return res

def blit(frame, spr, cx, cy, scx, scy, s=1.0, a=1.0, blur=0.0, mblur=0, rot=0.0, sx=1.0):
    """Composite premultiplied BGRA sprite; (scx,scy) in sprite lands on (cx,cy). mblur = horizontal
    motion-blur length in px, rot in degrees, sx = extra horizontal squash (fake 3-D swing)."""
    if a <= 0.003: return
    sh, sw = spr.shape[:2]
    cr, sr_ = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    A = np.float32([[s * sx * cr, -s * sr_], [s * sx * sr_, s * cr]])
    # bounding box of transformed sprite
    corners = np.float32([[0, 0], [sw, 0], [0, sh], [sw, sh]]) - [scx, scy]
    tc = corners @ A.T + [cx, cy]
    x0, y0 = int(math.floor(tc[:, 0].min())) - 2 - mblur, int(math.floor(tc[:, 1].min())) - 2
    x1, y1 = int(math.ceil(tc[:, 0].max())) + 2 + mblur, int(math.ceil(tc[:, 1].max())) + 2
    if x0 >= W or y0 >= H or x1 <= 0 or y1 <= 0: return
    off = np.float32([cx - x0, cy - y0]) - A @ np.float32([scx, scy])
    M = np.hstack([A, off[:, None]]).astype(np.float32)
    img = cv2.warpAffine(spr, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    if mblur > 2: img = cv2.blur(img, (int(mblur), 1))
    if blur > 0.4: img = cv2.GaussianBlur(img, (0, 0), blur)
    if a < 1: img = img * a
    fx0, fy0, fx1, fy1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if fx1 <= fx0 or fy1 <= fy0: return
    sub = img[fy0 - y0:fy1 - y0, fx0 - x0:fx1 - x0]
    reg = frame[fy0:fy1, fx0:fx1]
    reg *= (1 - sub[..., 3:4]); reg += sub[..., :3]

def card_sprite(img, border=14, radius=10):
    """image -> premultiplied BGRA with white border and soft shadow pad."""
    h, w = img.shape[:2]
    out = np.ones((h + 2 * border, w + 2 * border, 3), np.float32)
    out[border:border + h, border:border + w] = img
    a = np.ones(out.shape[:2], np.float32)
    pad = 60
    a = np.pad(a, pad); out = np.pad(out, ((pad, pad), (pad, pad), (0, 0)))
    sh = cv2.GaussianBlur(np.roll(np.roll(a, 18, 0), 10, 1), (0, 0), 18) * 0.6
    rgb = out * a[..., None]; al = a + sh * (1 - a)
    return np.dstack([rgb, al]).astype(np.float32)

# ----------------------------------------------------------------------------- cues
SFX, HITS = [], []
SFX_HIT = {'546': 0.16, '2909': 0.17, '774': 0.08, '2299': 0.10, '2303': 0.21, '786': 3.86}
def fx(name, t, vol, dur=None):
    c = dict(file=f'sfx_{name}.mp3', t=round(t - SFX_HIT[name], 3), vol=vol)
    if dur: c['dur'] = dur
    SFX.append(c)
def hit(t, amp=0.03, shake=0.0): HITS.append((t, amp, shake))
def cam(t):
    z = 0.0; sx = sy = 0.0
    for th, amp, sh in HITS:
        x = t - th
        if 0 <= x < 0.5:
            env = x / 0.05 if x < 0.05 else math.exp(-(x - 0.05) / 0.12)
            z += amp * env
            if sh:
                d = math.exp(-x / 0.08); sx += sh * 14 * math.sin(x * 97) * d; sy += sh * 10 * math.cos(x * 79) * d
    return 1 + z, sx, sy

# ----------------------------------------------------------------------------- sources
class Seq:
    """Forward-reading ffmpeg decoder (BT.709 matrix, so colours match the source exactly)."""
    def __init__(self, path, w=W, h=H): self.path = path; self.p = None; self.i = -1; self.last = None; self.w = w; self.h = h
    def _open(self, idx):
        if self.p: self.p.kill()
        self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{idx / FPS:.4f}', '-i', self.path,
                                   '-vf', 'scale=in_color_matrix=bt709:in_range=tv', '-f', 'rawvideo',
                                   '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                  bufsize=self.w * self.h * 3)
        self.i = idx - 1
    def get(self, idx):
        idx = max(0, idx)
        if self.p is None or idx < self.i or idx > self.i + 90: self._open(idx)
        n = self.w * self.h * 3
        while self.i < idx:
            b = self.p.stdout.read(n)
            if len(b) < n: break
            self.last = np.frombuffer(b, np.uint8).reshape(self.h, self.w, 3); self.i += 1
        return self.last

RAWR = Seq(RAW); BR = {}
MG = {}
def mg_frame(name, t_local):
    """3-D motion graphics rendered with Blender (mg/*.py) as PNG sequences in $REEL_ASSETS/mg/<name>/."""
    if name not in MG:
        fs = sorted(os.listdir(f'{ROOT}/mg/{name}')); MG[name] = (fs, {})
    fs, cache = MG[name]
    i = min(len(fs) - 1, max(0, int(round(t_local * FPS))))
    if i not in cache:
        if len(cache) > 8: cache.clear()
        im = cv2.imread(f'{ROOT}/mg/{name}/{fs[i]}').astype(np.float32) / 255
        im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)
        cache[i] = np.clip((im - 0.01) * 1.08, 0, 1)   # lift the studio floor to clean white
    return cache[i]
def raw_and_matte(t):
    fi = min(NRAW - 1, max(0, int(round(t * FPS))))
    return fi, RAWR.get(fi), cv2.imread(f'{MATTE}/{fi:05d}.png', 0)

_site = None
def site():
    global _site
    if _site is None: _site = cv2.imread(f'{ROOT}/web/shots/m_home_full.png').astype(np.float32) / 255
    return _site
def site_crop(y, h_px, w_out, h_out):
    s = site(); crop = s[y:y + h_px]
    return cv2.resize(crop, (w_out, h_out), interpolation=cv2.INTER_AREA)

# ----------------------------------------------------------------------------- procedural plates
def _plates():
    r = np.random.default_rng(5)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # dark marble: veins from warped sine of smooth noise
    n1 = cv2.resize(cv2.GaussianBlur(r.normal(0, 1, (H // 8, W // 8)).astype(np.float32), (0, 0), 6), (W, H))
    n2 = cv2.resize(cv2.GaussianBlur(r.normal(0, 1, (H // 4, W // 4)).astype(np.float32), (0, 0), 3), (W, H))
    v = np.abs(np.sin((xx * 0.004 + yy * 0.002 + n1 * 3.2 + n2 * 0.6) * 3.0))
    marble = 0.13 + 0.07 * (1 - v ** 0.6) + 0.02 * n2 + 0.03 * n1
    marble = np.clip(marble, 0, 1)[..., None] * np.array([1.0, 1.0, 1.02], np.float32)
    # grey swirl: rotational blur of noise around the frame centre
    base = cv2.resize(cv2.GaussianBlur(r.normal(0.5, 0.25, (H // 6, W // 6)).astype(np.float32), (0, 0), 2), (W, H))
    acc = np.zeros_like(base)
    for k in range(-10, 11):
        M = cv2.getRotationMatrix2D((W / 2, H * 0.42), k * 0.9, 1.0)
        acc += cv2.warpAffine(base, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    sw = acc / 21
    sw = (sw - sw.min()) / (sw.max() - sw.min())
    r_ = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H * 0.42) / H) ** 2)
    swirl = (0.30 + 0.38 * sw) * (1.05 - 0.6 * np.clip(r_, 0, 1))
    swirl = np.clip(swirl, 0, 1)[..., None] * np.array([1.0, 1.0, 1.0], np.float32)
    # smoky band mask (horizontal), 1 x W profile and texture
    bn = cv2.GaussianBlur(r.normal(0, 1, (40, W // 4)).astype(np.float32), (0, 0), 2.5)
    bn = cv2.resize(bn, (W, 120)); bn = (bn - bn.min()) / (bn.max() - bn.min())
    prof = np.exp(-((np.arange(120) - 60) / 40.0) ** 4)[:, None]
    band = np.clip(prof * (0.55 + 0.45 * bn), 0, 1).astype(np.float32)
    vig = (1 - 0.35 * np.clip((np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H * 0.45) / (H * 0.62)) ** 2) - 0.55) / 0.55, 0, 1) ** 1.6)
    return marble.astype(np.float32), swirl.astype(np.float32), band, vig[..., None].astype(np.float32)
MARBLE, SWIRL, BAND, VIG = _plates()
_rng = np.random.default_rng(7)
GRAIN = [cv2.resize(_rng.normal(0, 0.010, (H // 2, W // 2)).astype(np.float32), (W, H))[..., None] for _ in range(6)]

def gray(img):
    g = img[..., 0] * 0.114 + img[..., 1] * 0.587 + img[..., 2] * 0.299
    return np.repeat(g[..., None], 3, 2)

# ----------------------------------------------------------------------------- shots
# th framings: (scale, eye_x target, eye_y target)
WIDE, MED, CLOSE, CLOSE_L, CLOSE_R = (1.0, 540, 800), (1.22, 540, 760), (1.50, 540, 720), (1.62, 380, 700), (1.55, 700, 720)
UNDER = (1.0, 540, 1110)    # speaker low in frame (head top ~810 px), 3-D graphic above her head
SHOTS = [
    ('th', 0.00, 1.62, dict(f=WIDE, z=(1.00, 1.03))),
    ('th', 1.62, 2.42, dict(f=MED, z=(1.0, 1.03))),
    ('th', 2.42, 3.02, dict(f=CLOSE, z=(1.0, 1.03))),
    ('th', 3.02, 4.55, dict(f=WIDE, z=(1.02, 1.05))),
    ('th', 4.55, 6.92, dict(f=CLOSE_L, z=(1.0, 1.04))),
    ('mg', 6.92, 10.45, dict(seq='mg1')),
    ('th', 10.45, 13.44, dict(f=UNDER, z=(1.0, 1.03), bg='mg2')),
    ('th', 13.44, 14.75, dict(f=CLOSE, z=(1.0, 1.03))),
    ('mg', 14.75, 17.45, dict(seq='mg3')),
    ('th', 17.45, 19.35, dict(f=MED, z=(1.0, 1.03), bg='marble', subj='bw', brackets=True)),
    ('th', 19.35, 20.45, dict(f=WIDE, z=(1.0, 1.03))),
    ('tri', 20.45, 22.80, dict()),
    ('th', 22.80, 23.62, dict(f=CLOSE_L, z=(1.0, 1.02), bg='swirl')),
    ('th', 23.62, 24.10, dict(f=CLOSE_R, z=(1.0, 1.02), bg='swirl')),
    ('th', 24.10, 25.40, dict(f=WIDE, z=(0.96, 1.0), bg='swirl')),
    ('th', 25.40, 27.30, dict(f=MED, z=(1.0, 1.03))),
    ('th', 27.30, 29.26, dict(f=CLOSE, z=(1.0, 1.03))),
    ('th', 29.26, 31.12, dict(f=WIDE, z=(1.0, 1.04))),
    ('th', 31.12, 32.65, dict(f=MED, z=(1.0, 1.03), bg='grey', subj='desat')),
    ('th', 32.65, 34.75, dict(f=CLOSE, z=(1.0, 1.04))),
    ('th', 34.75, 36.75, dict(f=MED, z=(1.0, 1.03), insert=(34.80, 36.75, 'web'))),
    ('th', 36.75, 38.85, dict(f=MED, z=(1.0, 1.03), spot=True)),
    ('th', 38.85, 40.95, dict(f=WIDE, z=(1.0, 1.04))),
    ('th', 40.95, 42.65, dict(f=CLOSE, z=(1.0, 1.03))),
    ('th', 42.65, 43.60, dict(f=MED, z=(1.0, 1.02))),
    ('end', 43.60, DUR, {}),
]
def shot_at(t):
    for s in SHOTS:
        if s[1] <= t < s[2]: return s
    return SHOTS[-1]

# light leak (+ white flash) and glitch events
LEAKS = {13.44: 'warm', 19.35: 'warm', 25.40: 'pink', 32.65: 'warm', 43.60: 'warm'}
GLITCH = {17.45: 1, 31.12: 1}

def framing(t, shot):
    _, t0, t1, p = shot
    fi = min(NRAW - 1, max(0, int(round(t * FPS))))
    pr = clamp((t - t0) / max(0.01, t1 - t0))
    z, shx, shy = cam(t)
    s0, ex, ey = p['f']
    s = s0 * lerp(p['z'][0], p['z'][1], eio(pr)) * z
    # punch-in settle: every th shot starts 5% bigger and settles in 0.12 s
    s *= 1 + 0.05 * (1 - eo((t - t0) / 0.12))
    hx = 540 + 0.6 * (HEAD['x'][fi] - 530); hy = HEAD['top'][fi] + 300
    tx = ex - s * hx; ty = ey - s * hy
    tx = min(0, max(W - s * W, tx)) + shx
    # on a 3-D graphic plate the raw frame may start below the top edge (only her cut-out is shown)
    ty = (max(H - s * H, ty) if str(p.get('bg', '')).startswith('mg') else min(0, max(H - s * H, ty))) + shy
    return fi, np.float32([[s, 0, tx], [0, s, ty]]), s, tx, ty

def face_box(fi, M):
    hx = HEAD['x'][fi]; top = HEAD['top'][fi]
    pts = np.float32([[hx - 185, top + 10, 1], [hx + 185, top + 520, 1]])
    q = pts @ M.T
    return q[0, 0], q[0, 1], q[1, 0], q[1, 1]

def th_compose(t, shot):
    _, t0, t1, p = shot
    fi, M, s, tx, ty = framing(t, shot)
    _, src, m = raw_and_matte(t)
    img = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32) / 255
    mm = cv2.warpAffine(m, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)[..., None] / 255
    bgm = p.get('bg')
    if bgm and bgm.startswith('mg'):
        bg = mg_frame(bgm, t - t0).copy()
    elif bgm == 'marble': bg = MARBLE.copy()
    elif bgm == 'swirl': bg = SWIRL.copy()
    elif bgm == 'grey': bg = gray(img) * 0.55 * VIG
    else: bg = img * VIG * (1 - 0.30 * TOPDARK)
    subj = img
    if p.get('subj') == 'bw': subj = gray(img) * 1.02
    elif p.get('subj') == 'desat': subj = gray(img) * 0.75 + img * 0.25
    draw_layer(bg, t, 'behind', fi, M)
    out = bg * (1 - mm) + subj * mm
    if p.get('brackets') or p.get('spot'):
        bx0, by0, bx1, by1 = face_box(fi, M)
        if p.get('subj') == 'bw' or p.get('spot'):
            # face stays in colour inside the brackets
            fm = np.zeros((H, W), np.float32)
            cx_, cy_ = (bx0 + bx1) / 2, (by0 + by1) / 2 + 0.06 * (by1 - by0)
            cv2.ellipse(fm, (int(cx_), int(cy_)), (int((bx1 - bx0) * 0.50), int((by1 - by0) * 0.62)), 0, 0, 360, 1.0, -1)
            fm = cv2.GaussianBlur(fm, (0, 0), 22)[..., None] * mm
            k = 1.0
            if p.get('spot'): k = eo((t - t0 - 0.05) / 0.2)
            col = bg * (1 - mm) + img * mm
            gr = gray(col) * 0.9
            out = (gr * (1 - fm) + col * fm) * k + out * (1 - k) if p.get('spot') else out * (1 - fm) + col * fm
        draw_brackets(out, t, t0, (bx0, by0, bx1, by1))
    if p.get('insert'):
        draw_insert(out, t, p['insert'])
    return out, mm, fi, M

def mg_compose(t, shot):
    _, t0, t1, p = shot
    f = mg_frame(p['seq'], t - t0)
    z, shx, shy = cam(t)
    s_ = z * (1 + 0.05 * (1 - eo((t - t0) / 0.16)))
    M = np.float32([[s_, 0, W / 2 * (1 - s_) + shx], [0, s_, H / 2 * (1 - s_) + shy]])
    return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

def tri_compose(t, shot):
    _, t0, t1, p = shot
    out = np.zeros((H, W, 3), np.float32) + DARK
    ph = (H - 4 * 10) // 3
    ys = [5600, 10180, 0]   # modules grid, exams/portal, hero
    for i in range(3):
        pr = clamp((t - t0) / (t1 - t0))
        y = int(ys[i] + 140 * pr * (1 if i % 2 == 0 else -1)) + (140 if i % 2 else 0)
        panel = site_crop(max(0, y), int(ph * 1290 / (W - 40)), W - 40, ph)
        pin = eo((t - t0 - i * 0.10) / 0.24)
        dx = int((1 - pin) * (W if i % 2 == 0 else -W))
        y0 = 10 + i * (ph + 10)
        x0 = 20 + dx
        xa, xb = max(0, x0), min(W, x0 + W - 40)
        if xb > xa: out[y0:y0 + ph, xa:xb] = panel[:, xa - x0: xb - x0]
    return out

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
    _, src, _ = raw_and_matte(min(t, 43.5))
    small = cv2.GaussianBlur(cv2.resize(src, (W // 6, H // 6), interpolation=cv2.INTER_AREA), (0, 0), 6)
    bg = cv2.resize(small, (W, H)).astype(np.float32) / 255 * 0.30
    lg = logo_sprite(); pi_ = clamp((t - (t0 + 0.15)) / 0.45)
    blit(bg, lg, 540, 820 + 30 * (1 - eo(pi_)), lg.shape[1] / 2, lg.shape[0] / 2, 0.62 * lerp(1.3, 1.0, backout(pi_)), eo(pi_))
    return bg

# ----------------------------------------------------------------------------- overlays
UNITS = []   # dicts with kind, t_in, t_out, layer ('behind' | 'front')
def U(**kw): UNITS.append(kw); return kw

def draw_layer(frame, t, layer, fi=None, M=None):
    for u in UNITS:
        if u['layer'] != layer or not (u['t_in'] - 0.4 <= t < u['t_out'] + 0.3): continue
        if 'shots' in u and shot_at(t)[1] not in u['shots']: continue
        DRAW[u['kind']](frame, t, u)

def draw_brackets(frame, t, t0, box):
    bx0, by0, bx1, by1 = box
    p = eo((t - t0) / 0.22); g = 40 * (1 - p)
    x0, y0, x1, y1 = int(bx0 - g), int(by0 - g), int(bx1 + g), int(by1 + g)
    L = int(min(x1 - x0, y1 - y0) * 0.16); th = 4
    al = p
    ov = frame.copy()
    for (ax, ay, dx, dy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        cv2.line(ov, (ax, ay), (ax + dx * L, ay), (1, 1, 1), th, cv2.LINE_AA)
        cv2.line(ov, (ax, ay), (ax, ay + dy * L), (1, 1, 1), th, cv2.LINE_AA)
    frame[:] = frame * (1 - al) + ov * al

_ins = {}
def draw_insert(frame, t, ins):
    t_in, t_out, src = ins
    if not (t_in <= t < t_out): return
    if src not in _ins:
        img = site_crop(10180, 1300, 760, 760)
        _ins[src] = card_sprite(img)
    spr = _ins[src]
    p = backout((t - t_in) / 0.32, 1.2); po = eio((t - (t_out - 0.12)) / 0.12)
    cy = lerp(H + 500, 1450, p) + 600 * po
    blit(frame, spr, 560, cy, spr.shape[1] / 2, spr.shape[0] / 2, 0.92, 1.0, rot=-6 + 3 * (1 - p))

def d_caption(frame, t, u):
    """u: words=[(spr, x, y, t)], t_out."""
    out_a = 1 - eio((t - u['t_out']) / 0.10)
    if out_a <= 0: return
    for spr, x, y, tw, scx, scy in u['words']:
        if t < tw - 0.03: continue
        q = clamp((t - tw + 0.03) / 0.17)
        sc_ = lerp(0.55, 1.0, backout(q, 2.2)) * (1 - 0.06 * (1 - out_a))
        blit(frame, spr, x, y + 14 * (1 - eo(q)), scx, scy, sc_, eo(q * 2.0) * out_a, blur=3 * (1 - eo(q)) + 4 * (1 - out_a))

def d_headline(frame, t, u):
    """condensed italic headline sliding in from u['from'] with motion blur."""
    pi_ = clamp((t - u['t_in']) / 0.20); po = eio((t - u['t_out']) / 0.14)
    if po >= 1: return
    spr, (scx, scy) = u['spr'][:2]
    d = u.get('from', -1)
    dx = d * 420 * (1 - eo(pi_)) + 120 * po * -d
    mb = int(70 * (1 - eo(pi_)) + 40 * po)
    blit(frame, spr, u['x'] + dx, u['y'], scx, scy, u.get('s', 1.0) * (1 + 0.04 * (1 - eo(pi_))), eo(pi_) * (1 - po), mblur=mb)

def d_pop(frame, t, u):
    """scale pop (backout) + blur."""
    pi_ = clamp((t - u['t_in']) / 0.24); po = eio((t - u['t_out']) / 0.12)
    if po >= 1 or pi_ <= 0: return
    spr, (scx, scy) = u['spr'][:2]
    s = u.get('s', 1.0) * lerp(1.45, 1.0, backout(pi_)) * (1 - 0.06 * po)
    blit(frame, spr, u['x'], u['y'], scx, scy, s, eo(pi_ * 1.5) * (1 - po), blur=8 * (1 - eo(pi_)) + 6 * po)

def d_swing(frame, t, u):
    """fake 3-D swing-in: horizontal squash + rotation settle, with a leading dot."""
    pi_ = clamp((t - u['t_in']) / 0.36); po = eio((t - u['t_out']) / 0.12)
    if po >= 1 or pi_ <= 0: return
    spr, (scx, scy) = u['spr'][:2]
    sx = lerp(0.15, 1.0, backout(pi_, 1.4)); rot = -14 * (1 - eo(pi_))
    blit(frame, spr, u['x'], u['y'], scx, scy, u.get('s', 1.0), eo(pi_ * 1.6) * (1 - po), rot=rot, sx=sx,
         blur=4 * (1 - eo(pi_)))
    if u.get('dot'):
        dx, dy = u['dot']; r = 15
        ds = backout(clamp((t - u['t_in'] + 0.05) / 0.2))
        a = (1 - po)
        if a > 0.05:
            ov = frame.copy()
            cv2.circle(ov, (int(u['x'] + dx), int(u['y'] + dy)), max(1, int(r * ds)), (1.0, 1.0, 1.0), -1, cv2.LINE_AA)
            frame[:] = frame * (1 - a) + ov * a

def d_band(frame, t, u):
    pi_ = eo((t - u['t_in']) / 0.22); po = eio((t - u['t_out']) / 0.15)
    a = pi_ * (1 - po)
    if a <= 0: return
    y = int(u['y']); hb = BAND.shape[0]
    half = int(W / 2 * pi_) + 1
    y0, y1 = max(0, y - hb // 2), min(H, y - hb // 2 + hb)
    m = BAND[(y0 - (y - hb // 2)):(y1 - (y - hb // 2))].copy()
    m[:, :max(0, W // 2 - half)] = 0; m[:, W // 2 + half:] = 0
    al = (np.clip(m * 1.3, 0, 1) * 0.9 * a)[..., None]
    frame[y0:y1] = frame[y0:y1] * (1 - al) + C(30, 20, 14) * al
    for spr_t in u['words']:
        spr, x, tw, scx, scy = spr_t
        p = eo((t - tw) / 0.12)
        if t >= tw - 0.02: blit(frame, spr, x, y, scx, scy, 1.0, p * (1 - po), blur=4 * (1 - p))

def d_pill(frame, t, u):
    pi_ = clamp((t - u['t_in']) / 0.22); po = eio((t - u['t_out']) / 0.12)
    if po >= 1 or pi_ <= 0: return
    s = lerp(0.6, 1.0, backout(pi_)) * (1 - 0.1 * po)
    blit(frame, u['spr'], u['x'], u['y'], u['spr'].shape[1] / 2, u['spr'].shape[0] / 2, s, eo(pi_ * 1.4) * (1 - po))

def d_swoosh(frame, t, u):
    """hand-drawn yellow tapered arc drawing on around a headline."""
    p = eo((t - u['t_in']) / 0.32); po = eio((t - u['t_out']) / 0.12)
    if p <= 0 or po >= 1: return
    cx, cy, rx, ry, a0, a1, rot = u['geo']
    n = 80; k = int(n * p)
    if k < 2: return
    ang = np.linspace(a0, a1, n)[:k]
    pts = np.stack([cx + rx * np.cos(ang), cy + ry * np.sin(ang)], 1)
    c, s_ = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    pts = (pts - [cx, cy]) @ np.float32([[c, -s_], [s_, c]]).T + [cx, cy]
    ov = np.zeros((H, W), np.float32)
    for i in range(k - 1):
        th = max(1, int(2 + 9 * math.sin(math.pi * i / (n - 1))))
        cv2.line(ov, tuple(int(v) for v in pts[i]), tuple(int(v) for v in pts[i + 1]), 1.0, th, cv2.LINE_AA)
    ov = cv2.GaussianBlur(ov, (0, 0), 0.8)[..., None] * (1 - po)
    glow = cv2.GaussianBlur(ov, (0, 0), 8)[..., None] if ov.ndim == 2 else cv2.GaussianBlur(ov[..., 0], (0, 0), 8)[..., None]
    frame[:] = frame * (1 - ov) + YELLOW * ov + YELLOW * glow * 0.35

def d_strip(frame, t, u):
    """dark smoky strip beside the face for the two-tone label."""
    p = eo((t - u['t_in']) / 0.2); po = eio((t - u['t_out']) / 0.12)
    a = p * (1 - po)
    if a <= 0: return
    y = int(u['y']); hb = BAND.shape[0]
    x0 = int(lerp(W, u['x0'], p))
    m = cv2.resize(BAND, (W, int(hb * u.get('hs', 2.2))))
    hh = m.shape[0]; y0 = y - hh // 2
    m = m.copy(); m[:, :max(0, x0)] = 0
    ys0, ys1 = max(0, y0), min(H, y0 + hh)
    al = (np.clip(m[ys0 - y0: ys1 - y0] * 1.4, 0, 1) * 0.88 * a)[..., None]
    frame[ys0:ys1] = frame[ys0:ys1] * (1 - al) + C(30, 22, 16) * al

DRAW = dict(caption=d_caption, headline=d_headline, pop=d_pop, swing=d_swing, band=d_band, pill=d_pill,
            swoosh=d_swoosh, strip=d_strip)

# ----------------------------------------------------------------------------- builders
INKD = C(18, 12, 8)
TAGPX = 18
def cap_word_sprite(w, style):
    """caption words: Montserrat Black Italic caps. 's' = yellow with dark outline, 'k'/'K' = white on a red tag."""
    w = w.upper()
    if style in 'kK':
        return sprite(w, 'mxb', 60, WHITE, shadow=0.45, tag=(RED, TAGPX, 13, 12))
    return sprite(w, 'mx', 58, YELLOW, shadow=0.55, stroke=(6, INKD))

def caption(lines, t_out, y=1240, layer='front', x=540):
    """lines: list of lists of (word, t, style). Words pop in one by one (scale from their centre)."""
    words = []
    heights = []
    for ln in lines:
        heights.append(96 if any(st in 'kK' for _, _, st in ln) else 76)
    ytop = y - sum(heights) / 2
    capH = {}
    for ln, hgt in zip(lines, heights):
        sprs = [cap_word_sprite(w, st) for w, _, st in ln]
        tagged = [st in 'kK' for _, _, st in ln]
        sp = 16
        widths = [d[3][2] + (2 * TAGPX if tg else 0) for d, tg in zip(sprs, tagged)]
        total = sum(widths) + sp * (len(ln) - 1)
        xx = x - total / 2; base = ytop + hgt * (0.74 if hgt > 80 else 0.80)
        for (w, tw, st), (spr, _, _, (ox, by, adv)), tg, wd in zip(ln, sprs, tagged, widths):
            kind, size = ('mxb', 60) if tg else ('mx', 58)
            if (kind, size) not in capH:
                _, ht, _, hb = font(kind, size).getbbox('H'); capH[(kind, size)] = hb - ht
            ch = capH[(kind, size)]
            scx, scy = ox + adv / 2, by - ch / 2
            words.append((spr, xx + wd / 2, base - ch / 2, tw, scx, scy))
            xx += wd + sp
        ytop += hgt
    t_in = min(w[3] for w in words)
    U(kind='caption', t_in=t_in, t_out=t_out, layer=layer, words=words)

def headline(text, x, y, t_in, t_out, size=230, color=YELLOW, frm=-1, layer='behind', s=1.0, extrude=None):
    spr = sprite(text, 'anton', size, color, shadow=0.45, hard=(9, 11, 0.75) if extrude is None else None,
                 shear_k=0.21, extrude=extrude)
    U(kind='headline', t_in=t_in, t_out=t_out, layer=layer, spr=spr, x=x, y=y, s=s, **{'from': frm})
    return spr

def band(y, words, t_in, t_out):
    ws = []
    for w, x, tw in words:
        spr, (icx, icy) = sprite(w.upper(), 'mx', 52, YELLOW, shadow=0.35, stroke=(5, INKD))[:2]
        ws.append((spr, x, tw, icx, icy))
    U(kind='band', t_in=t_in, t_out=t_out, layer='behind', y=y, words=ws)

def pill(text, x, y, t_in, t_out):
    fnt = font('mxu', 44); tw = fnt.getlength(text)
    h, w = 92, int(tw + 110)
    pad = 30
    a = np.zeros((h + 2 * pad, w + 2 * pad), np.float32)
    cv2.rectangle(a, (pad + 20, pad), (pad + w - 20, pad + h), 1.0, -1)
    cv2.circle(a, (pad + 20, pad + h // 2), h // 2, 1.0, -1, cv2.LINE_AA); cv2.circle(a, (pad + w - 20, pad + h // 2), h // 2, 1.0, -1, cv2.LINE_AA)
    a = cv2.GaussianBlur(a, (0, 0), 0.8)
    sh = cv2.GaussianBlur(np.roll(a, 8, axis=0), (0, 0), 9) * 0.45
    rgb = np.zeros(a.shape + (3,), np.float32) + YELLOW
    al = a + sh * (1 - a)
    spr = np.dstack([rgb * a[..., None], al])
    cv2.circle(spr, (pad + 44, pad + h // 2), 13, (float(INKD[0]), float(INKD[1]), float(INKD[2]), 1.0), -1, cv2.LINE_AA)
    tm = text_mask(text, fnt)
    ys, xs = np.nonzero(tm > 0.05)
    tm = tm[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    ty = pad + (h - tm.shape[0]) // 2; tx = pad + 72
    reg = spr[ty:ty + tm.shape[0], tx:tx + tm.shape[1]]
    reg[..., :3] = reg[..., :3] * (1 - tm[..., None]) + tm[..., None] * INKD
    reg[..., 3] = reg[..., 3] * (1 - tm) + tm
    U(kind='pill', t_in=t_in, t_out=t_out, layer='front', spr=spr.astype(np.float32), x=x, y=y)

def swing(text, x, y, t_in, t_out, color=YELLOW, size=110, dot=None, sub=None, layer='front'):
    spr = sprite(text, 'mxb', size, color, shadow=0.5, stroke=(7, INKD))
    U(kind='swing', t_in=t_in, t_out=t_out, layer=layer, spr=spr, x=x, y=y, dot=dot)

def pop(text, kind, size, color, x, y, t_in, t_out, layer='front', shear_k=0.0, glow=None, hard=None, s=1.0, tracking=0,
        tag=None, stroke=None):
    spr = sprite(text, kind, size, color, glow=glow if glow is not None else C(0, 0, 0), glow_sigma=10,
                 glow_a=0.0 if (tag or stroke) else 0.6, shadow=0.4, shear_k=shear_k, hard=hard, tracking=tracking,
                 tag=tag, stroke=stroke)
    U(kind='pop', t_in=t_in, t_out=t_out, layer=layer, spr=spr, x=x, y=y, s=s)

def build():
    # ------------------------------------------------ 0.0 - 3.0  hook
    fx('546', 0.00, 0.95); hit(0.0, 0.04)
    band(800, [('school lo', 215, 0.05), ('students ki', 870, 0.92)], 0.0, 1.60)
    headline('EXAMS', 470, 1235, 1.62, 2.40, size=300, layer='front', frm=-1)
    U(kind='swoosh', t_in=1.66, t_out=2.40, layer='front', geo=(540, 1240, 330, 120, math.radians(200), math.radians(500), -8))
    fx('2299', 1.62, 0.75); hit(1.62, 0.05, 1.0)
    caption([[('aypothe', 1.98, 's')]], 2.40, y=1430)
    fx('2909', 2.42, 0.70)
    caption([[('relief.', 2.50, 'k')]], 3.00, y=1330)
    # ------------------------------------------------ 3.0 - 6.9
    caption([[('kani', 3.02, 's')]], 3.44, y=1240)
    headline('SCHOOL', 470, 560, 3.46, 4.52, size=250, frm=-1)
    headline('MANAGEMENT', 560, 760, 3.78, 4.52, size=200, frm=1)
    fx('2299', 3.46, 0.55); hit(3.46, 0.03)
    caption([[('ki', 4.22, 's')]], 4.52, y=1240)
    fx('774', 4.55, 0.70)
    U(kind='strip', t_in=4.58, t_out=6.30, layer='behind', y=655, x0=690, hs=2.8)
    pop('ACTUAL', 'anton', 118, YELLOW, 860, 600, 4.62, 6.30, layer='behind', shear_k=0.21, hard=(7, 9, 0.7))
    pop('WORK', 'anton', 98, RED, 860, 708, 5.02, 6.30, layer='behind', tracking=4, shear_k=0.21, hard=(7, 9, 0.7))
    hit(4.62, 0.03); hit(5.02, 0.03)
    caption([[('start', 5.30, 's'), ('ayyedi', 5.56, 's')], [('appude.', 6.04, 'k')]], 6.40, y=1180)
    fx('786', 6.92, 0.55, dur=3.95)
    # ------------------------------------------------ 6.9 - 10.45  b-roll list
    fx('546', 6.92, 0.95); hit(6.92, 0.04)
    caption([[('endukante', 6.92, 's')], [('marks', 7.40, 'k'), ('ni', 8.08, 's')]], 8.20, y=250)
    caption([[('collect', 8.28, 'k')], [('cheyali,', 8.48, 's')]], 8.95, y=250)
    for k_, tl in enumerate((0.80, 0.98, 1.16, 1.34, 1.52)):      # answer sheets land in the marks panel
        fx('2299', 6.92 + tl, 0.26 - 0.02 * k_)
    fx('2303', 8.95, 0.35)
    caption([[('subject', 9.08, 's'), ('wise', 9.34, 's')], [('enter', 9.58, 'k')], [('cheyali,', 9.84, 's')]], 10.42, y=250)
    # ------------------------------------------------ 10.45 - 13.44  rapid background swap
    fx('2909', 10.45, 0.70); hit(10.45, 0.03)
    caption([[('totals', 10.54, 's'), ('ni', 10.88, 's')], [('verify', 11.02, 'k')], [('cheyali,', 11.24, 's')]], 11.86, y=1620)
    fx('2303', 11.57, 0.40)                       # 'Verified' pill
    caption([[('grades', 11.92, 's'), ('ni', 12.12, 's')], [('assign', 12.36, 'k')], [('cheyali,', 12.60, 's')]], 13.30, y=1620)
    fx('2909', 12.18, 0.55); hit(12.18, 0.02)     # A+ badge lands
    # ------------------------------------------------ 13.44 leak -> reports
    fx('774', 13.44, 0.85)
    caption([[('reports', 13.44, 's'), ('ni', 13.68, 's')], [('prepare', 13.92, 'k')], [('cheyali,', 14.14, 's')]], 14.72, y=1330)
    fx('2299', 14.75, 0.5)
    caption([[('aa', 14.84, 's'), ('tarvatha', 15.08, 's')], [('parents', 15.84, 'k'), ('ki', 15.96, 's')]], 16.10, y=1730)
    fx('2303', 15.85, 0.35)                       # report card drops into the phone
    caption([[('reports', 16.12, 's'), ('ni', 16.40, 's')], [('send', 16.52, 'k'), ('cheyali.', 16.64, 's')]], 17.40, y=1730)
    fx('2299', 16.49, 0.50); hit(16.49, 0.02)     # 'sent to parents' notification
    # ------------------------------------------------ 17.45 glitch -> 6 STEPS (marble, B&W, brackets)
    fx('546', 17.45, 0.85); hit(17.45, 0.04)
    pop('6', 'anton', 480, YELLOW, 170, 760, 17.52, 19.30, layer='behind', shear_k=0.21, hard=(10, 12, 0.7), glow=C(0, 0, 0))
    pop('STEPS', 'anton', 150, YELLOW, 930, 690, 17.70, 19.30, layer='behind', shear_k=0.21, hard=(8, 10, 0.7), glow=C(0, 0, 0))
    fx('2303', 17.52, 0.6)
    caption([[('intha', 17.52, 's'), ('pedda', 18.12, 's')], [('process', 18.26, 'K')], [('untadi.', 18.58, 's')]], 19.30, y=1250)
    # ------------------------------------------------ 19.35 leak -> Taara tag
    fx('774', 19.35, 0.85)
    caption([[('anduke', 19.40, 's')]], 19.80, y=1240)
    swing('Taara', 560, 1220, 19.84, 20.42, size=150, dot=(-225, 0))
    pop('ERP', 'mxb', 46, WHITE, 650, 1325, 19.98, 20.42, tag=(RED, 14, 10, 10))
    fx('2299', 19.84, 0.6); hit(19.84, 0.03)
    # ------------------------------------------------ 20.45 tri collage of the site
    fx('2909', 20.45, 0.65)
    U(kind='strip', t_in=20.47, t_out=22.78, layer='front', y=H / 2, x0=0, hs=2.4)
    caption([[('exam', 20.48, 'k'), ('create', 21.12, 'k')], [('chesina', 21.48, 's'), ('stage', 21.92, 's'), ('nunchi.', 22.20, 's')]], 22.78, y=H / 2)
    # ------------------------------------------------ 22.80 grey swirl + pills
    fx('546', 22.80, 0.70)
    pill('Marks', 800, 600, 23.02, 25.38); fx('2303', 23.02, 0.5); hit(23.02, 0.03)
    pill('Results', 300, 520, 23.62, 25.38); fx('2303', 23.62, 0.5); hit(23.62, 0.03)
    pill('Performance', 760, 980, 24.74, 25.38); fx('2303', 24.74, 0.5); hit(24.74, 0.03)
    caption([[('students', 24.10, 's'), ('academic', 24.34, 's')], [('performance', 24.74, 'k')]], 25.36, y=1330)
    # ------------------------------------------------ 25.40 pink leak -> workflow
    fx('774', 25.40, 0.80)
    caption([[('mottham', 25.42, 's'), ('oka', 26.08, 's'), ('complete', 26.30, 's')], [('workflow', 26.82, 'k')], [('lo', 27.10, 's')]], 27.28, y=1250)
    fx('2299', 26.82, 0.5); hit(26.82, 0.03)
    caption([[('continue', 27.52, 's'), ('ayyela', 27.86, 's')], [('build', 28.26, 'k'), ('chesamu.', 28.62, 'k')]], 29.22, y=1300)
    # ------------------------------------------------ 29.26 - 32.65 exam management -> red KAADU
    caption([[('so,', 29.26, 's')], [('exam', 29.94, 'k'), ('management', 30.32, 'k')], [('ante', 30.80, 's')]], 31.10, y=1240)
    fx('786', 31.12, 0.45, dur=3.95)
    fx('546', 31.12, 0.90); hit(31.12, 0.04)
    headline('MARKS ENTRY', 540, 1180, 31.20, 32.62, size=150, color=RED, frm=-1, extrude=(10, 12, 10, C(70, 6, 4)), layer='front')
    headline('KAADU', 540, 1400, 32.16, 32.62, size=240, color=RED, frm=1, extrude=(10, 12, 10, C(70, 6, 4)), layer='front')
    fx('2299', 32.16, 0.7); hit(32.16, 0.04, 1.0)
    caption([[('marks', 31.20, 's'), ('ni', 31.46, 's'), ('enter', 31.64, 's'), ('cheyadam', 31.84, 's')]], 32.62, y=1640)
    # ------------------------------------------------ 32.65 leak -> academic journey
    fx('774', 32.65, 0.85)
    caption([[('oka', 32.70, 's'), ('complete', 33.04, 's')], [('academic', 33.58, 'k')], [('journey.', 34.14, 's')]], 34.72, y=1330)
    # ------------------------------------------------ 34.75 insert of the site
    fx('2909', 34.75, 0.6)
    caption([[('idhi', 34.82, 's'), ('vinaka', 35.34, 's')], [('Taara', 35.70, 'k'), ('gurinchi', 36.00, 's')]], 36.72, y=1090)
    # ------------------------------------------------ 36.75 spotlight
    fx('546', 36.75, 0.75)
    caption([[('telusukovalani', 36.34, 's')], [('meeku', 37.08, 's'), ('kuda', 37.32, 's')]], 37.44, y=1290)
    swing('curious?', 560, 1150, 37.48, 38.80, size=120, dot=(-300, 0))
    fx('2303', 37.48, 0.55)
    caption([[('anipistundi', 37.96, 's'), ('ga?', 38.54, 's')]], 38.82, y=1290)
    # ------------------------------------------------ 38.85 comment
    band(800, [('aithe', 215, 38.92), ('fast ga', 865, 39.38)], 38.88, 40.92)
    headline('COMMENT', 520, 1235, 40.02, 40.92, size=270, layer='front', frm=-1)
    U(kind='swoosh', t_in=40.06, t_out=40.92, layer='front', geo=(540, 1245, 400, 120, math.radians(200), math.radians(500), -8))
    fx('2299', 40.02, 0.8); hit(40.02, 0.05, 1.0)
    caption([[('cheyandi.', 40.30, 's')]], 40.92, y=1420)
    # ------------------------------------------------ 40.95 contact
    fx('2299', 40.95, 0.4)
    caption([[('memu', 41.14, 's'), ('mimmalni', 41.40, 's'), ('malli', 41.56, 's')], [('contact', 41.66, 'k')], [('avuthamu.', 41.96, 's')]], 42.62, y=1330)
    # ------------------------------------------------ 42.65 thank you
    swing('Thank you!', 560, 1180, 42.70, 43.58, size=110, dot=(-350, 0))
    pop('TAARA ERP', 'mxb', 62, WHITE, 540, 1300, 42.95, 43.58, tag=(RED, 18, 12, 12))
    fx('2303', 42.70, 0.5)
    # ------------------------------------------------ end card
    fx('774', 43.60, 0.80)
    caption([[('Your', 44.00, 's'), ('school.', 44.08, 's')], [('One connected ERP.', 44.25, 'k')], [('taaraerp.com', 44.60, 's')]], DUR + 1, y=1060)

TOPDARK = np.clip((H * 0.40 - np.mgrid[0:H, 0:W][0].astype(np.float32)) / (H * 0.40), 0, 1)[..., None] ** 1.2
BOTDARK = np.clip((np.mgrid[0:H, 0:W][0].astype(np.float32) - H * 0.55) / (H * 0.45), 0, 1)[..., None] ** 1.2
build()

# ----------------------------------------------------------------------------- post effects
def leak(img, t, T, kind):
    """light leak sweeping in, white flash at T, warm decay."""
    x = t - T
    if not (-0.28 <= x < 0.40): return img
    yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32) * 4
    if x < 0: k = eio((x + 0.28) / 0.28)
    else: k = 1 - eo(x / 0.40)
    cx = lerp(-200, 900, clamp((x + 0.28) / 0.68)); cy = lerp(1500, 500, clamp((x + 0.28) / 0.68))
    blob = np.exp(-(((xx - cx) / 700) ** 2 + ((yy - cy) / 900) ** 2))
    blob2 = np.exp(-(((xx - (W - cx * 0.6)) / 500) ** 2 + ((yy - (cy + 600)) / 700) ** 2))
    col1 = C(255, 140, 40) if kind == 'warm' else C(240, 110, 200)
    col2 = C(255, 210, 120) if kind == 'warm' else C(160, 120, 255)
    L = blob[..., None] * col1 + blob2[..., None] * col2 * 0.7
    L = cv2.resize(L, (W, H)) * (1.6 * k)
    out = 1 - (1 - img) * (1 - np.clip(L, 0, 1))   # screen
    if abs(x) < 0.034: out = out * 0.1 + 0.9          # the white frame
    elif -0.07 < x < 0.07: out = out * 0.5 + 0.5 * (1 - abs(x) / 0.07)
    return out

def glitch(img, t, T):
    x = t - T
    if not (-0.10 <= x < 0.14): return img
    k = 1 - abs(x) / 0.14
    r = np.random.default_rng(int((t * 1000)) % 997)
    out = img.copy()
    for _ in range(14):
        y0 = r.integers(0, H - 40); hh = r.integers(10, 120); dx = int(r.normal(0, 90 * k))
        out[y0:y0 + hh] = np.roll(out[y0:y0 + hh], dx, 1)
    sh = int(16 * k)
    out[..., 2] = np.roll(out[..., 2], sh, 1); out[..., 0] = np.roll(out[..., 0], -sh, 1)
    # liquid warp
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    mx = xx + 40 * k * np.sin(yy / 60 + t * 40); my = yy + 25 * k * np.sin(xx / 90 + t * 30)
    return cv2.remap(out, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def zoom_blur(img, t):
    if t >= 0.30: return img
    k = 1 - eo(t / 0.30)
    acc = np.zeros_like(img)
    n = 9
    for i in range(n):
        s = 1 + 0.30 * k * i / (n - 1)
        M = np.float32([[s, 0, W / 2 * (1 - s)], [0, s, H * 0.42 * (1 - s)]])
        acc += cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    out = acc / n
    s = 1 + 0.18 * k
    M = np.float32([[s, 0, W / 2 * (1 - s)], [0, s, H * 0.42 * (1 - s)]])
    return cv2.warpAffine(out, M, (W, H), borderMode=cv2.BORDER_REFLECT)

def render_frame(i):
    t = i / FPS
    shot = shot_at(t)
    k = shot[0]
    if k == 'th': img, mm, fi, M = th_compose(t, shot)
    elif k == 'mg': img = mg_compose(t, shot)
    elif k == 'tri': img = tri_compose(t, shot)
    else: img = end_compose(t, shot)
    draw_layer(img, t, 'front')
    for T, kind in LEAKS.items(): img = leak(img, t, T, kind)
    for T in GLITCH: img = glitch(img, t, T)
    img = zoom_blur(img, t)
    img = img + GRAIN[i % len(GRAIN)]
    return (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)

def main():
    mode = sys.argv[1]
    if mode == 'sfx':
        json.dump(SFX, open(sys.argv[2], 'w'), indent=1); print(len(SFX), 'cues'); return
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
