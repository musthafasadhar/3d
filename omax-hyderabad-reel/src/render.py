# Omax Media launch reel: compositor. Writes raw RGB frames to ffmpeg (video only; audio is built separately).
import sys, subprocess, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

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
def keyword(small, big, maxw=960, color=RED, pin=False):
    """Reference style: small heavy line over a huge heavy line, flat red. Returns RGBA ndarray (premult later)."""
    k = (small, big, color, pin)
    if k in _kc: return _kc[k]
    size = 260
    while font(HEAVY, size).getlength(big) > maxw: size -= 4
    B = text_rgba(big, HEAVY, size, color)
    parts = [B]
    if small:
        ss = max(64, int(size * 0.40))
        while font(HEAVY, ss).getlength(small) > maxw: ss -= 4
        parts.insert(0, text_rgba(small, HEAVY, ss, color))
    if pin: parts.insert(0, pin_icon(78, color))
    W = max(p.width for p in parts); gap = -52
    Hh = sum(p.height for p in parts) + gap * (len(parts) - 1)
    im = Image.new('RGBA', (W, Hh), (0, 0, 0, 0)); y = 0
    for p in parts:
        im.alpha_composite(p, ((W - p.width) // 2, y)); y += p.height + gap
    # soft legibility shadow (subtle; reference is flat)
    a = im.split()[3].filter(ImageFilter.GaussianBlur(14))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.putalpha(a.point(lambda v: int(v * 0.28)))
    im = Image.alpha_composite(sh, im)
    _kc[k] = np.asarray(im).astype(np.float32) / 255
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
    (17.80, 18.36, 'these', 'SERVICES', 930, False, False),
    (19.52, 20.30, 'please', 'REACH OUT', 930, False, False),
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
         (9.70, 10.00, 52094, 2.0), (10.00, 10.30, 43241, 3.0), (10.30, 10.60, 23889, 2.0), (10.60, 10.90, 21927, 2.0),
         (13.08, 13.84, 44080, 2.0), (13.84, 14.54, 44074, 3.0), (14.54, 15.94, 4915, 2.0),
         (17.80, 17.99, 44080, 6.0), (17.99, 18.18, 44074, 8.0), (18.18, 18.36, 4915, 7.0), (19.52, 20.30, 41165, 2.0)]
CW, CH1 = 1020, 676; CTOP = (OH - 2 * CH1) // 2 - 40

def load_clip(cid, start, dur):
    p = f'{SP}/assets/broll/{cid}.mp4'
    vf = f'fps={FPS},scale={CW}:{CH1}:force_original_aspect_ratio=increase,crop={CW}:{CH1}'
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(start), '-i', p, '-t', str(dur + 0.2), '-vf', vf,
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, CH1, CW, 3)
CLIPS = {(c[2], c[3]): load_clip(c[2], c[3], c[1] - c[0]) for c in CARDS}

def rounded_mask(w, h, r):
    im = Image.new('L', (w * 2, h * 2), 0); ImageDraw.Draw(im).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), r * 2, fill=255)
    return np.asarray(im.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255
CARDMASK = rounded_mask(CW, 2 * CH1 + 4, 34)

# ---------------- grade ----------------
rng = np.random.default_rng(7)
GRAIN = [cv2.resize(rng.normal(0, 1, (OH // 2, OW // 2)).astype(np.float32), (OW, OH)) for _ in range(6)]
yy, xx = np.mgrid[0:OH, 0:OW].astype(np.float32)
VIG = 1 - 0.30 * np.clip(((xx / OW - .5) ** 2 * 1.6 + (yy / OH - .42) ** 2 * 1.0) * 2.2, 0, 1) ** 1.4
VIG = VIG[..., None]

def grade(img, fi, strength=1.0):
    x = img.astype(np.float32) / 255
    x = x * 0.94 + 0.03                                        # gentle lift (filmic toe)
    s = x * x * (3 - 2 * x); x = x * 0.7 + s * 0.3            # contrast S
    warm = np.array([1.06, 1.0, 0.88], np.float32)            # reference's warm, creamy tone
    x = x * (1 + (warm - 1) * strength)
    lum = x.mean(2, keepdims=True); x = lum + (x - lum) * 1.06
    small = cv2.resize(np.clip(x - 0.72, 0, 1), (OW // 4, OH // 4))
    x = x + cv2.resize(cv2.GaussianBlur(small, (0, 0), 9), (OW, OH)) * 0.35 * np.array([1.0, .85, .65], np.float32)
    x = x * VIG
    x = x + GRAIN[fi % 6][..., None] * 0.016
    return np.clip(x, 0, 1)

def shot_for(s):
    cur = SHOTS[0]
    for sh in SHOTS:
        if s >= sh[0]: cur = sh
    return cur

def talent_frame(t):
    s = out_to_src(t); fi = min(NSRC - 1, int(round(s * FPS)))
    _, y0, cx = shot_for(s)
    z = 1.0
    for a, b, zz in PUNCH:
        if a <= t < b: z = zz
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
    clip = CLIPS[(cid, card[3])]; k = min(len(clip) - 1, int((t - a) * FPS))
    fr = clip[k]
    canvas = np.zeros((OH, OW, 3), np.float32)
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
    canvas[ya:yb, x0:x0 + st.shape[1]] = st[ya - y0:yb - y0] * mk[ya - y0:yb - y0, :, None]
    x = canvas * np.array([1.04, 1.0, 0.93], np.float32)
    x = x + GRAIN[fi % 6][..., None] * 0.012
    return np.clip(x, 0, 1)

# ---------------- overlays ----------------
def caption_layer(layer, t):
    for words, tend, red in CAP:
        if not (words[0][1] <= t < tend): continue
        col = (232, 46, 46) if red else WHITE
        sz = 70
        f = font(SERIF, sz); sp = f.getlength(' ')
        widths = [f.getlength(w) for w, _ in words]; total = sum(widths) + sp * (len(words) - 1)
        x = OW / 2 - total / 2
        for (w, tw), wd in zip(words, widths):
            p = (t - tw) / 0.18
            if p > 0:
                im = _cap(w, col)
                place(layer, im, x + wd / 2, CAPY - 10 * (1 - ease(p)), alpha=ease(p), blur=5 * (1 - ease(p)))
            x += wd + sp
_cc = {}
def _cap(w, col):
    if (w, col) not in _cc:
        _cc[(w, col)] = np.asarray(text_rgba(w, SERIF, 70, col, shadow=1.0)).astype(np.float32) / 255
    return _cc[(w, col)]

_ky = {}
def _kw_y(a, im):
    if a not in _ky:
        _, m, _ = talent_frame(a + 0.06)
        col = m[:, 320:760].max(1); r = np.nonzero(col > 0.5)[0]; ht = int(r[0]) if len(r) else 700
        h = im.shape[0] - 80                                   # visible glyph block height
        cy = ht + 26 - h / 2                                   # head overlaps the bottom ~75px, like the reference
        _ky[a] = max(cy, 150 + h / 2)
        print('kw', a, 'headtop', ht, 'cy', int(_ky[a]))
    return _ky[a]

def keyword_layers(t):
    """returns (behind_layer, front_layer)"""
    behind = np.zeros((OH, OW, 4), np.float32); front = np.zeros((OH, OW, 4), np.float32)
    used = False
    for a, b, small, big, cy, beh, pin in KW:
        if not (a <= t < b): continue
        im = keyword(small, big, pin=pin)
        if beh: cy = _kw_y(a, im)
        p = ease((t - a) / 0.2)
        out = ease((t - (b - 0.07)) / 0.07)                    # very quick exit
        place(behind if beh else front, im, OW / 2, cy, scale=1.14 - 0.14 * p, alpha=p * (1 - out), blur=9 * (1 - p))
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
    x = np.zeros((OH, OW, 3), np.float32) + np.array(INK, np.float32) / 255
    glow = np.exp(-(((xx - OW / 2) / 700) ** 2 + ((yy - 780) / 650) ** 2))[..., None] * np.array([0.20, 0.08, 0.02], np.float32)
    x = x + glow * ease(e / 0.6)
    L = np.zeros((OH, OW, 4), np.float32)
    # OMAX. wordmark — mask-up reveal
    p1 = ease((e - 0.08) / 0.45)
    if p1 > 0:
        om = _brand('OMAX')
        h = om.shape[0]; vis = int(h * p1)
        crop = om.copy(); crop[:h - vis] = 0 if p1 < 1 else crop[:h - vis]
        place(L, crop, OW / 2, 720 + (1 - p1) * 60)
    p2 = ease((e - 0.30) / 0.45)
    if p2 > 0: place(L, _brand('Media'), OW / 2 + 40, 900 + (1 - p2) * 50, alpha=p2)
    p3 = ease((e - 0.55) / 0.35)
    if p3 > 0: place(L, _brand('NOW'), OW / 2, 1070, alpha=p3, scale=0.96 + 0.04 * p3)
    checklist(L, e, 0.75, 1250)
    p4 = ease((e - 1.25) / 0.4)
    if p4 > 0: place(L, _brand('CTA'), OW / 2, 1500 + (1 - p4) * 30, alpha=p4)
    a = L[..., 3:4]; x = L[..., :3] + x * (1 - a)
    x = x + GRAIN[fi % 6][..., None] * 0.014
    # whip-in from previous shot
    if e < 0.10:
        k = int(200 * (1 - e / 0.10)) | 1; x = cv2.blur(x, (k, 1))
    return np.clip(x, 0, 1)

_bc = {}
def _brand(k):
    if k in _bc: return _bc[k]
    if k == 'OMAX':
        f = font(BRAND, 250); bb = f.getbbox('OMAX.')
        im = Image.new('RGBA', (bb[2] + 60, bb[3] - bb[1] + 80), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 30
        for ch in 'OMAX.':
            d.text((x, 40 - bb[1]), ch, font=f, fill=ORANGE if ch == '.' else CREAM); x += f.getlength(ch) - 12
    elif k == 'Media': im = text_rgba('Media', BSERIF, 190, CREAM)
    elif k == 'NOW':
        t = text_rgba('NOW IN HYDERABAD', MONO, 44, (255, 255, 255, 210), track=6); pn = pin_icon(40, ORANGE)
        im = Image.new('RGBA', (t.width + 60, t.height), (0, 0, 0, 0)); im.alpha_composite(pn, (10, (t.height - pn.height) // 2)); im.alpha_composite(t, (50, 0))
    else:
        a = text_rgba('Grow your business with us.', BRAND, 62, CREAM)
        b = text_rgba('Reach out today', BSERIF, 72, ORANGE)
        im = Image.new('RGBA', (max(a.width, b.width), a.height + b.height - 50), (0, 0, 0, 0))
        im.alpha_composite(a, ((im.width - a.width) // 2, 0)); im.alpha_composite(b, ((im.width - b.width) // 2, a.height - 50))
    _bc[k] = np.asarray(im).astype(np.float32) / 255
    return _bc[k]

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
    enc.stdin.write((np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())
    if i % 90 == 0: print('frame', i, N, flush=True)
enc.stdin.close(); enc.wait(); print('done', OUTV)
