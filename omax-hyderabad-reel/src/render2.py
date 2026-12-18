# Omax Media launch reel: compositor. Writes raw RGB frames to ffmpeg (video only; audio is built separately).
import sys, subprocess, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, sys.argv[1] + '/work'); import titles as T

SP = sys.argv[1]; OUTV = sys.argv[2]
PREVIEW = len(sys.argv) > 3 and sys.argv[3] == 'preview'   # every 3rd frame, for quick looks
FPS, OW, OH = 30, 1080, 1920
F = f'{SP}/assets/fonts'
HEAVY = f'{F}/ArchivoBlack-Regular.ttf'
SERIF = '/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf'
ITAL = '/usr/share/fonts/opentype/inter/InterDisplay-MediumItalic.otf'
BRAND = '/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf'
BSERIF = f'{F}/InstrumentSerif-Italic.ttf'
MONO = f'{F}/JetBrainsMono.ttf'
ANTON = f'{F}/Anton-Regular.ttf'; CAPF = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
T.setup(ANTON, BSERIF, CAPF)
RED = (236, 28, 36); WHITE = (255, 255, 255); CREAM = (243, 236, 225); ORANGE = (255, 90, 31); INK = (14, 13, 11)

src = np.load(f'{SP}/cache/src.npy', mmap_mode='r')      # (n,1280,544,3)
mat = np.load(f'{SP}/cache/matte.npy', mmap_mode='r')    # (n,1280,544)
NSRC = src.shape[0]

# ---------------- timeline ----------------
SEGS = [(0.40, 11.30, 0.0), (11.88, 21.40, 10.90), (24.00, 27.70, 20.42)]   # (src_in, src_out, out_start)
END0 = 20.42 + (27.70 - 24.00)                                           # 24.12 end card start
TOTAL = END0 + 2.5
# shots in source time: (src_from, y0, x_center) ; window is 544x967 at zoom 1
SHOTS = [(0.0, 140, 272), (3.05, 100, 272), (7.02, 70, 272), (13.02, 140, 272), (18.06, 110, 272),
         (20.03, 150, 272), (24.30, 120, 272)]
def _headtop_src(sf):
    fi = min(NSRC - 1, int(sf * FPS)); col = mat[fi][:, 140:404].max(1)
    r = np.nonzero(col > 128)[0]; return int(r[0]) if len(r) else 300
_ends = [sh[0] for sh in SHOTS[1:]] + [27.9]
SHOTS = [(a, int(np.clip(min(_headtop_src(a + 0.35), _headtop_src((a + e) / 2)) - 0.31 * 967, 0, 1280 - 967)), cx)
         for (a, _, cx), e in zip(SHOTS, _ends)]
print('shots', SHOTS)
WHIPS_SRC = [3.05, 7.02, 13.02, 18.065, 20.03, 24.25]       # existing camera whips (kept, enhanced)
# punch-ins (output time ranges, zoom)
PUNCH = [(5.42, 6.61, 1.20), (10.90, 12.03, 1.18), (15.94, 17.07, 1.14), (22.68, 24.12, 1.10)]

def out_to_src(t):
    for a, b, o in SEGS:
        if o <= t < o + (b - a) + 1e-6: return a + (t - o)
    return None

def ease(p): p = min(max(p, 0), 1); return 1 - (1 - p) ** 3
def easeio(p): p = min(max(p, 0), 1); return 3 * p * p - 2 * p * p * p

# ---------------- text assets ----------------
_fc = {}
def font(path, size):
    k = (path, size)
    if k not in _fc: _fc[k] = ImageFont.truetype(path, size)
    return _fc[k]

def text_rgba(txt, path, size, fill, shadow=0.0, track=0):
    f = font(path, size)
    bb = f.getbbox(txt)
    w = bb[2] - bb[0] + int(abs(track) * len(txt)) + 80; h = bb[3] - bb[1] + 80
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if track:
        x = 40 - bb[0]
        for ch in txt:
            d.text((x, 40 - bb[1]), ch, font=f, fill=fill); x += f.getlength(ch) + track
    else:
        d.text((40 - bb[0], 40 - bb[1]), txt, font=f, fill=fill)
    if shadow:
        a = im.split()[3].filter(ImageFilter.GaussianBlur(7))
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.putalpha(a.point(lambda v: min(255, int(v * shadow * 1.3))))
        im = Image.alpha_composite(sh, im)
    return im

def pin_icon(size, col):
    s = size * 4; im = Image.new('RGBA', (s, int(s * 1.35)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, s, s), fill=col); d.polygon([(s * 0.14, s * 0.72), (s * 0.86, s * 0.72), (s * 0.5, s * 1.35)], fill=col)
    d.ellipse((s * 0.32, s * 0.32, s * 0.68, s * 0.68), fill=(255, 255, 255))
    return im.resize((size, int(size * 1.35)), Image.LANCZOS)

_kc = {}
def keyword(small, big, maxw=930, color=RED, pin=False):
    k = (small, big, pin)
    if k in _kc: return _kc[k]
    sz = T.fit_size(big, maxw, 340)
    img, cuts, g0, gb = T.big_word(big, sz)
    D = max(4, int(sz * 0.035)); face_bot = gb - D
    sm = T.small_line(small, max(70, int(sz * 0.46))) if small else None
    pn = np.asarray(pin_icon(70, (255, 120, 40))).astype(np.float32) / 255 if pin else None
    _kc[k] = dict(img=img, cuts=cuts, g0=g0, fb=face_bot, sz=sz, small=sm, pin=pn)
    return _kc[k]

def place(layer, rgba, cx, cy, scale=1.0, alpha=1.0, blur=0.0, xblur=0.0):
    """Composite rgba (float 0..1, straight alpha) centred at cx,cy into a premultiplied layer (OH,OW,4)."""
    if alpha <= 0.003: return
    im = rgba
    if abs(scale - 1) > 1e-3:
        im = cv2.resize(im, (max(1, int(im.shape[1] * scale)), max(1, int(im.shape[0] * scale))), interpolation=cv2.INTER_LINEAR)
    pm = im.copy(); pm[..., :3] *= pm[..., 3:4]
    if blur > 0.4: pm = cv2.GaussianBlur(pm, (0, 0), blur)
    if xblur > 1: k = int(xblur) | 1; pm = cv2.blur(pm, (k, 1))
    pm *= alpha
    h, w = pm.shape[:2]; x0 = int(cx - w / 2); y0 = int(cy - h / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(OW, x0 + w), min(OH, y0 + h)
    if xa >= xb or ya >= yb: return
    sub = pm[ya - y0:yb - y0, xa - x0:xb - x0]
    L = layer[ya:yb, xa:xb]
    L[:] = sub + L * (1 - sub[..., 3:4])

# ---------------- cues ----------------
# keyword cues: (t_in, t_out, small, big, cy, behind_subject, pin)
KW = [
    (0.10, 0.80, '', 'HI!', 560, True, False),
    (0.80, 1.44, 'we are', 'STARTING', 560, True, False),
    (1.44, 2.02, '', 'OMAX MEDIA', 600, True, False),
    (2.02, 2.70, 'in', 'HYDERABAD', 540, True, True),
    (3.42, 3.84, 'your', 'BUSINESS', 520, True, False),
    (4.44, 5.42, 'want to', 'GROW?', 930, False, False),
    (5.78, 6.66, 'then', 'HERE WE ARE.', 520, True, False),
    (7.16, 7.96, '', 'REAL ESTATE', 930, False, False),
    (7.96, 8.86, 'food', 'BUSINESS', 930, False, False),
    (8.86, 9.70, '', 'EDUCATION', 930, False, False),
    (11.06, 12.10, 'we take care of', 'EVERYTHING.', 470, True, False),
    (12.40, 13.08, 'from', 'SCRIPTING', 560, True, False),
    (13.08, 13.84, '', 'SHOOTING', 930, False, False),
    (13.84, 14.54, '', 'EDITING', 930, False, False),
    (14.54, 15.94, 'social media', 'HANDLING', 930, False, False),
    (17.80, 18.36, 'these', 'SERVICES', 455, False, False),
    (19.52, 20.42, 'please', 'REACH OUT', 560, True, False),
    (22.68, 24.12, 'oka', 'DOP', 1430, False, False),
]
# captions: list of groups; each group = [(word, t)], end time. Red = reference-style hook colour.
CAP = [
    ([('mee', 2.94)], 3.42, False),
    ([('social', 3.82), ('media', 4.10), ('lo', 4.26)], 4.44, False),
    ([('then', 5.42)], 5.78, False),
    ([('or', 9.70), ('any', 10.08), ('other', 10.24), ('businesses', 10.42)], 10.92, False),
    ([('we', 10.92)], 11.06, False),
    ([('we', 15.94), ('take', 16.10), ('care', 16.26), ('of', 16.46), ('everything', 16.60)], 17.07, False),
    ([('ee', 17.32)], 17.80, False),
    ([('meeku', 18.36), ('kavalante,', 18.60), ('please', 18.96)], 19.52, False),
    ([('reach', 19.52), ('out', 19.72), ('to', 19.96), ('us', 20.12)], 20.42, False),
    ([('shoot', 22.02), ('cheyadaniki', 22.24)], 22.68, False),
]
# REACH OUT keyword and caption overlap on purpose? no: keep caption under keyword only for this line.
CAP = [c for c in CAP if c[0][0][0] != 'reach']
CAPY = 1400

# B-roll cards: (t_in, t_out, clip_id, clip_start)
CARDS = [(3.84, 5.42, 43257, 3.0), (7.16, 7.96, 32529, 2.0), (7.96, 8.86, 4118, 3.0), (8.86, 9.70, 48166, 1.5),
         (13.08, 13.84, 44080, 2.0), (13.84, 14.54, 44074, 3.0), (14.54, 15.94, 4915, 2.0)]
CW, CH1 = 1020, 676; CTOP = (OH - 2 * CH1) // 2 - 40

def load_clip(cid, start, dur):
    p = f'{SP}/assets/broll/{cid}.mp4'
    vf = f'fps={FPS},scale={CW}:{CH1}:force_original_aspect_ratio=increase,crop={CW}:{CH1}'
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(start), '-i', p, '-t', str(dur + 0.2), '-vf', vf,
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, CH1, CW, 3)
CLIPS = {c[2]: load_clip(c[2], c[3], c[1] - c[0]) for c in CARDS}

def rounded_mask(w, h, r):
    im = Image.new('L', (w * 2, h * 2), 0); ImageDraw.Draw(im).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), r * 2, fill=255)
    return np.asarray(im.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255
CARDMASK = rounded_mask(CW, 2 * CH1 + 4, 34)
_yy, _xx = np.mgrid[0:OH, 0:OW].astype(np.float32)
CARDBG = (np.array([0.035, 0.022, 0.02], np.float32) + np.exp(-(((_xx - OW / 2) / 650) ** 2 + ((_yy - OH * 0.48) / 900) ** 2))[..., None]
          * np.array([0.30, 0.09, 0.03], np.float32))
_rim = cv2.dilate((CARDMASK > 0.5).astype(np.uint8), np.ones((7, 7), np.uint8)).astype(np.float32) - (CARDMASK > 0.5)
CARDRIM = cv2.GaussianBlur(_rim, (0, 0), 1.2) * 0.55

# ---------------- grade ----------------
rng = np.random.default_rng(7)
GRAIN = [cv2.resize(rng.normal(0, 1, (OH // 2, OW // 2)).astype(np.float32), (OW, OH)) for _ in range(6)]
yy, xx = np.mgrid[0:OH, 0:OW].astype(np.float32)
VIG = 1 - 0.40 * np.clip(((xx / OW - .5) ** 2 * 1.6 + (yy / OH - .42) ** 2 * 1.0) * 2.2, 0, 1) ** 1.4
VIG = VIG[..., None]

def grade(img, fi, strength=1.0):
    x = img.astype(np.float32) / 255
    x = x * 0.92 + 0.02
    s = x * x * (3 - 2 * x); x = x * 0.55 + s * 0.45
    l = x.mean(2, keepdims=True)
    x = x + (1 - l) ** 3 * np.array([-0.03, 0.02, 0.05], np.float32) + l ** 2 * np.array([0.06, 0.015, -0.05], np.float32)
    l = x.mean(2, keepdims=True); x = l + (x - l) * 1.12
    small = cv2.resize(np.clip(x - 0.7, 0, 1), (OW // 4, OH // 4))
    x = x + cv2.resize(cv2.GaussianBlur(small, (0, 0), 10), (OW, OH)) * 0.45 * np.array([1.0, .78, .55], np.float32)
    x = x * VIG
    x = x + GRAIN[fi % 6][..., None] * 0.018
    return np.clip(x, 0, 1)

def shot_for(s):
    cur = SHOTS[0]
    for sh in SHOTS:
        if s >= sh[0]: cur = sh
    return cur

def talent_frame(t):
    s = out_to_src(t); fi = min(NSRC - 1, int(round(s * FPS)))
    s0, y0, cx = shot_for(s)
    z = 1.0 + 0.045 * min(1.0, (s - s0) / 4.0)
    for a, b, zz in PUNCH:
        if a <= t < b: z *= zz
    if t < 0.6: z = 1.22 - 0.22 * ease(t / 0.6)                # hook push-out
    # whip bump: zoom up to +10% and heavy horizontal blur around existing whips
    wb = 0.0
    for w in WHIPS_SRC:
        d = abs(s - w)
        if d < 0.12: wb = max(wb, 1 - d / 0.12)
    z *= 1 + 0.10 * wb
    wh, ww = 967 / z, 544 / z
    cy = y0 + 967 / 2
    top = int(np.clip(cy - wh / 2, 0, 1280 - wh)); left = int(np.clip(cx - ww / 2, 0, 544 - ww))
    crop = src[fi, top:top + int(wh), left:left + int(ww)]
    img = cv2.resize(crop, (OW, OH), interpolation=cv2.INTER_CUBIC)
    m = cv2.resize(mat[fi, top:top + int(wh), left:left + int(ww)], (OW, OH), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255
    bl = cv2.GaussianBlur(img, (0, 0), 1.2); img = cv2.addWeighted(img, 1.45, bl, -0.45, 0)   # recover upscale detail
    if wb > 0:
        k = int(9 + 110 * wb) | 1; img = cv2.blur(img, (k, 1)); m = cv2.blur(m, (k, 1))
    return img, m, fi

def card_frame(t, card, fi):
    a, b, cid, _ = card
    clip = CLIPS[cid]; k = min(len(clip) - 1, int((t - a) * FPS))
    fr = clip[k]
    canvas = CARDBG.copy()
    stack = np.concatenate([fr, np.zeros((4, CW, 3), np.uint8), fr], 0).astype(np.float32) / 255
    p = ease((t - a) / 0.25)
    sc = 1.07 - 0.07 * p
    st = cv2.resize(stack, (int(CW * sc), int((2 * CH1 + 4) * sc)))
    mk = cv2.resize(CARDMASK, (st.shape[1], st.shape[0]))
    dy = int((1 - ease((t - a) / 0.12)) * 160)                   # jet whip-in from below
    if dy > 2:
        kk = int(dy * 0.8) | 1; st = cv2.blur(st, (1, kk))
    if st.shape[1] > OW:
        c0 = (st.shape[1] - OW) // 2; st = st[:, c0:c0 + OW]; mk = mk[:, c0:c0 + OW]
    x0 = (OW - st.shape[1]) // 2; y0 = CTOP + (2 * CH1 + 4 - st.shape[0]) // 2 + dy
    ya, yb = max(0, y0), min(OH, y0 + st.shape[0])
    region = canvas[ya:yb, x0:x0 + st.shape[1]]; mm = mk[ya - y0:yb - y0, :, None]
    gst = st[ya - y0:yb - y0]; l = gst.mean(2, keepdims=True); gst = np.clip(l + (gst - l) * 1.1, 0, 1)
    gst = gst * 0.9 + (gst * gst * (3 - 2 * gst)) * 0.1
    region[:] = gst * mm + region * (1 - mm)
    if p > 0.9:
        rim = cv2.resize(CARDRIM, (st.shape[1], st.shape[0]))[ya - y0:yb - y0, :, None] if st.shape[1] == CW else 0
        region[:] = region + rim * np.array([1.0, 0.62, 0.3], np.float32)
    x = canvas
    x = x + GRAIN[fi % 6][..., None] * 0.012
    return np.clip(x, 0, 1)

# ---------------- overlays ----------------
def caption_layer(layer, t):
    for words, tend, red in CAP:
        if not (words[0][1] <= t < tend): continue
        sz = 80
        f = T.font(CAPF, sz); sp = f.getlength(' ') * 1.1
        widths = [f.getlength(w) for w, _ in words]; total = sum(widths) + sp * (len(words) - 1)
        if total > 980:
            sz = int(sz * 980 / total); f = T.font(CAPF, sz); sp = f.getlength(' ') * 1.1
            widths = [f.getlength(w) for w, _ in words]; total = sum(widths) + sp * (len(words) - 1)
        active = max(i for i, (_, tw) in enumerate(words) if tw <= t)
        x = OW / 2 - total / 2
        for i, ((w, tw), wd) in enumerate(zip(words, widths)):
            p = (t - tw) / 0.14
            if p > 0:
                pe = min(p, 1); bk = 1 + 2.2 * (pe - 1) ** 3 + 1.2 * (pe - 1) ** 2   # ease-out-back
                im = _cap(w, sz, red or i == active)
                place(layer, im, x + wd / 2, CAPY, scale=0.55 + 0.45 * bk, alpha=min(1, p * 1.6))
            x += wd + sp

_cc = {}
def _cap(w, sz, g):
    if (w, sz, g) not in _cc: _cc[(w, sz, g)] = T.cap_word(w, sz, g)
    return _cc[(w, sz, g)]

_ky = {}
def _kw_y(a, K):
    """centre y of the big-word image so that the glyph bottom just touches the speaker's head top."""
    if a not in _ky:
        _, m, _ = talent_frame(a + 0.06)
        col = m[:, 300:780].max(1); r = np.nonzero(col > 0.5)[0]; ht = int(r[0]) if len(r) else 700
        H = K['img'].shape[0]
        cy = (ht + 14) - (K['fb'] - H / 2)
        top_face = cy - H / 2 + K['g0']
        if top_face < 190: cy += 190 - top_face
        _ky[a] = cy; print('kw', a, 'headtop', ht, 'cy', int(cy))
    return _ky[a]

def rise(K, t, a):
    """letters rise one by one out of a mask at the glyph baseline."""
    img = K['img']; H, W = img.shape[:2]; cuts = K['cuts']; clip = K['fb'] + int(K['sz'] * 0.12)
    faceH = K['fb'] - K['g0']
    out = np.zeros_like(img); n = len(cuts) - 1
    for i in range(n):
        x0 = 0 if i == 0 else cuts[i]; x1 = W if i == n - 1 else cuts[i + 1]
        p = ease((t - a - i * 0.016) / 0.18)
        if p <= 0: continue
        dy = int((1 - p) * faceH * 1.05)
        strip = img[:H - dy, x0:x1] if dy else img[:, x0:x1]
        out[dy:, x0:x1] = strip
        if dy: out[clip:, x0:x1] = 0
    return out

def keyword_layers(t):
    behind = np.zeros((OH, OW, 4), np.float32); front = np.zeros((OH, OW, 4), np.float32)
    used = False
    for a, b, small, big, cy, beh, pin in KW:
        if not (a <= t < b): continue
        K = keyword(small, big, pin=pin); H = K['img'].shape[0]
        if beh: cyb = _kw_y(a, K)
        else: cyb = cy - ((K['g0'] + K['fb']) / 2 - H / 2)
        L = behind if beh else front
        ex = ease((t - (b - 0.09)) / 0.09)
        drift = 1 + 0.035 * ((t - a) / max(0.4, b - a))        # keeps type alive while on screen
        sc = drift * (1 + 0.06 * ex)
        place(L, rise(K, t, a), OW / 2, cyb, scale=sc, alpha=1 - ex)
        face_top = cyb - H / 2 + K['g0']
        if K['small'] is not None:
            p = ease((t - a - 0.08) / 0.25)
            place(L, K['small'], OW / 2, face_top - K['small'].shape[0] * 0.30 + 26 * (1 - p), alpha=p * (1 - ex), blur=6 * (1 - p), scale=sc)
        if K['pin'] is not None:
            p = ease((t - a - 0.15) / 0.3)
            yoff = (K['small'].shape[0] * 0.75 if K['small'] is not None else 0) + 60
            place(L, K['pin'], OW / 2, face_top - yoff - 60 * (1 - p), alpha=p * (1 - ex))
        used = True
    return behind, front, used

def checklist(layer, t, t0, cy, labels=('SCRIPT', 'SHOOT', 'EDIT', 'POST'), dark=False):
    if t < t0: return
    W, H = 900, 170
    im = Image.new('RGBA', (W * 2, H * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    n = len(labels); xs = [int(2 * (90 + i * (W - 180) / (n - 1))) for i in range(n)]; cyc = 110; r = 52
    appear = ease((t - t0) / 0.25)
    lineCol = (255, 255, 255, int(110 * appear))
    d.line((xs[0], cyc, xs[-1], cyc), fill=lineCol, width=5)
    for i, x in enumerate(xs):
        ti = t0 + 0.12 + i * 0.13; p = ease((t - ti) / 0.15)
        if p > 0:
            d.line((xs[0], cyc, xs[0] + (x - xs[0]) * p, cyc), fill=ORANGE + (255,), width=7)
        fillc = tuple(int(ORANGE[j] * p + 20 * (1 - p)) for j in range(3)) + (int(255 * appear),)
        d.ellipse((x - r, cyc - r, x + r, cyc + r), fill=fillc, outline=(255, 255, 255, int(160 * appear * (1 - p))), width=4)
        if p > 0.5:
            d.line([(x - 22, cyc + 2), (x - 6, cyc + 18), (x + 24, cyc - 16)], fill=(255, 255, 255, 255), width=9, joint='curve')
        fm = font(MONO, 50); tw = fm.getlength(labels[i])
        d.text((x - tw / 2, cyc + r + 22), labels[i], font=fm, fill=(255, 255, 255, int(230 * appear)))
    im = im.resize((W, H), Image.LANCZOS)
    a = im.split()[3].filter(ImageFilter.GaussianBlur(8)); sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    sh.putalpha(a.point(lambda v: int(v * 0.55))); im = Image.alpha_composite(sh, im)
    place(layer, np.asarray(im).astype(np.float32) / 255, OW / 2, cy + 20 * (1 - appear), alpha=appear)

def viewfinder(layer, t, t0):
    p = ease((t - t0) / 0.3)
    if p <= 0: return
    im = Image.new('RGBA', (OW, OH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    m = 70 + 30 * (1 - p); L = 110; w = 6; c = (255, 255, 255, int(235 * p))
    top, bot = 150, OH - 260
    for (x, y, sx, sy) in [(m, top, 1, 1), (OW - m, top, -1, 1), (m, bot, 1, -1), (OW - m, bot, -1, -1)]:
        d.line((x, y, x + sx * L, y), fill=c, width=w); d.line((x, y, x, y + sy * L), fill=c, width=w)
    if int(t * 2) % 2 == 0: d.ellipse((m + 30, top + 40, m + 62, top + 72), fill=(235, 30, 30, int(255 * p)))
    fm = font(MONO, 40)
    d.text((m + 78, top + 34), 'REC', font=fm, fill=(255, 255, 255, int(240 * p)))
    el = max(0, t - t0); tc = f'00:00:{int(el):02d}:{int((el % 1) * 30):02d}'
    d.text((OW - m - 30 - fm.getlength(tc), top + 34), tc, font=fm, fill=(255, 255, 255, int(240 * p)))
    cx, cy = OW // 2, 700; s = 26
    d.line((cx - s, cy, cx + s, cy), fill=(255, 255, 255, int(150 * p)), width=3); d.line((cx, cy - s, cx, cy + s), fill=(255, 255, 255, int(150 * p)), width=3)
    a = np.asarray(im).astype(np.float32) / 255
    place(layer, a, OW / 2, OH / 2)

# ---------------- end card ----------------
def end_card(t, fi):
    e = t - END0
    x = np.zeros((OH, OW, 3), np.float32) + np.array([0.03, 0.02, 0.018], np.float32)
    glow = np.exp(-(((xx - OW / 2) / 620) ** 2 + ((yy - 760) / 560) ** 2))[..., None] * np.array([0.42, 0.13, 0.04], np.float32)
    x = x + glow * ease(e / 0.6)
    L = np.zeros((OH, OW, 4), np.float32)
    K = _brand('OMAX')
    if e > 0.06: place(L, rise(K, e, 0.06), OW / 2, 700, scale=1 + 0.03 * min(1, e / 2.5))
    p2 = ease((e - 0.38) / 0.4)
    if p2 > 0: place(L, _brand('Media'), OW / 2 + 150, 905 + (1 - p2) * 40, alpha=p2, blur=6 * (1 - p2))
    p3 = ease((e - 0.6) / 0.35)
    if p3 > 0: place(L, _brand('NOW'), OW / 2, 1075, alpha=p3)
    checklist(L, e, 0.8, 1240)
    p4 = ease((e - 1.25) / 0.35)
    if p4 > 0: place(L, _brand('CTA'), OW / 2, 1520 + (1 - p4) * 40, alpha=p4)
    a = L[..., 3:4]; x = L[..., :3] + x * (1 - a)
    x = x * VIG + GRAIN[fi % 6][..., None] * 0.016
    if e < 0.10:
        k = int(200 * (1 - e / 0.10)) | 1; x = cv2.blur(x, (k, 1))
    return np.clip(x, 0, 1)

_bc = {}
def _brand(k):
    if k in _bc: return _bc[k]
    if k == 'OMAX':
        img, cuts, g0, gb = T.big_word('OMAX', 400)
        _bc[k] = dict(img=img, cuts=cuts, g0=g0, fb=gb - 14, sz=400, small=None, pin=None); return _bc[k]
    if k == 'Media': im = text_rgba('Media', BSERIF, 210, CREAM, shadow=0.6)
    elif k == 'NOW':
        t = text_rgba('NOW IN HYDERABAD', MONO, 46, (255, 255, 255, 220), track=7); pn = pin_icon(42, ORANGE)
        im = Image.new('RGBA', (t.width + 60, t.height), (0, 0, 0, 0)); im.alpha_composite(pn, (10, (t.height - pn.height) // 2)); im.alpha_composite(t, (50, 0))
    else:
        img, cuts, g0, gb = T.big_word('GROW YOUR BUSINESS', 120, depth=5)
        b = T.small_line('reach out to us today', 84)
        H = img.shape[0] + b.shape[0] - 30; W = max(img.shape[1], b.shape[1])
        out = np.zeros((H, W, 4), np.float32)
        def put(o, src, y):
            x = (W - src.shape[1]) // 2; reg = o[y:y + src.shape[0], x:x + src.shape[1]]
            a = src[..., 3:4]; reg[..., :3] = src[..., :3] * a + reg[..., :3] * (1 - a); reg[..., 3:4] = a + reg[..., 3:4] * (1 - a)
        put(out, img, 0); put(out, b, img.shape[0] - 30)
        _bc[k] = out; return out
    _bc[k] = np.asarray(im).astype(np.float32) / 255
    return _bc[k]

SLAMS = [0.12, 1.44, 4.44, 7.16, 11.06, 13.08, 19.52, 22.68]
def slam_fx(x, t):
    for s0 in SLAMS:
        d = t - s0
        if 0 <= d < 0.22:
            amp = 16 * (1 - d / 0.22) ** 2
            dx, dy = amp * math.sin(d * 95), amp * 0.6 * math.cos(d * 120)
            M = np.float32([[1.02, 0, dx - OW * 0.01], [0, 1.02, dy - OH * 0.01]])
            x = cv2.warpAffine(x, M, (OW, OH), borderMode=cv2.BORDER_REFLECT)
            if d < 0.1: x = x + (0.10 * (1 - d / 0.1)) * np.array([1.0, 0.85, 0.7], np.float32)
    return x
PBG = T.vgrad(OW, [(0, (255, 214, 120)), (0.5, (255, 106, 36)), (1, (230, 30, 60))])
def progress(x, t):
    w = int(OW * min(1, t / END0)); h = 9
    x[:h, :w] = x[:h, :w] * 0.15 + PBG[:w][None] * 0.85
    x[h:h + 10, :w] = x[h:h + 10, :w] + PBG[:w][None] * 0.10
    x[:h, w:] = x[:h, w:] * 0.6 + 0.4 * 0.12
    return x

# ---------------- main loop ----------------
N = int(round(TOTAL * FPS))
step = 3 if PREVIEW else 1
enc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{OW}x{OH}',
                        '-r', str(FPS // step), '-i', '-', '-c:v', 'libx264', '-preset', 'medium' if not PREVIEW else 'veryfast',
                        '-crf', '16', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709',
                        '-color_trc', 'bt709', '-movflags', '+faststart', OUTV], stdin=subprocess.PIPE)
for i in range(0, N, step):
    t = i / FPS
    if t >= END0:
        x = end_card(t, i)
    else:
        card = next((c for c in CARDS if c[0] <= t < c[1]), None)
        if card:
            x = card_frame(t, card, i); m = None
        else:
            img, m, _ = talent_frame(t); x = grade(img, i)
            # synthetic whip out of the last line into the DOP shot (dead air removed here)
            if 20.30 <= t < 20.42:
                k = int(9 + 160 * (t - 20.30) / 0.12) | 1; x = cv2.blur(x, (k, 1))
        behind, front, used = keyword_layers(t)
        if used:
            if m is not None:
                behind[...] *= (1 - m)[..., None]
            else:
                front = behind[...] + front * (1 - behind[..., 3:4])
                behind[...] = 0
            for Lr in (behind, front):
                x = Lr[..., :3] + x * (1 - Lr[..., 3:4])
        L = np.zeros((OH, OW, 4), np.float32)
        caption_layer(L, t)
        if 15.94 <= t < 17.07: checklist(L, t, 15.98, 330)
        if 20.95 <= t < END0: viewfinder(L, t, 20.95)
        x = L[..., :3] + x * (1 - L[..., 3:4])
        x = slam_fx(x, t); x = progress(x, t)
    enc.stdin.write((np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())
    if i % 90 == 0: print('frame', i, N, flush=True)
enc.stdin.close(); enc.wait(); print('done', OUTV)
