import re
s = open('work/render.py').read()
def repl_func(name, new):
    global s
    m = re.search(r'^(_\w+ = \{\}\n)?def ' + name + r'\(.*?(?=^(?:def |_\w+ = \{\}|# ---|[A-Z_]+ = ))', s, re.S | re.M)
    assert m, name
    s = s[:m.start()] + new.strip('\n') + '\n\n' + s[m.end():]

s = s.replace("from PIL import Image, ImageDraw, ImageFont, ImageFilter",
 "from PIL import Image, ImageDraw, ImageFont, ImageFilter\nsys.path.insert(0, sys.argv[1] + '/work'); import titles as T")
s = s.replace("RED = (236, 28, 36);", "ANTON = f'{F}/Anton-Regular.ttf'; CAPF = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'\nT.setup(ANTON, BSERIF, CAPF)\nRED = (236, 28, 36);")

# ---- keyword system: build + letter-rise animation
repl_func('keyword', r'''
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
''')

repl_func('_kw_y', r'''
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
''')

repl_func('keyword_layers', r'''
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
''')

# ---- captions: Inter Display Black, pop-in, active word in gradient
repl_func('caption_layer', r'''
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
''')
repl_func('_cap', r'''
_cc = {}
def _cap(w, sz, g):
    if (w, sz, g) not in _cc: _cc[(w, sz, g)] = T.cap_word(w, sz, g)
    return _cc[(w, sz, g)]
''')

# ---- grade: cinematic teal/orange night look
repl_func('grade', r'''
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
''')
s = s.replace("VIG = 1 - 0.30 *", "VIG = 1 - 0.40 *")

# ---- card background: deep warm radial gradient + light rim on the cards
s = s.replace("CARDMASK = rounded_mask(CW, 2 * CH1 + 4, 34)", """CARDMASK = rounded_mask(CW, 2 * CH1 + 4, 34)
_yy, _xx = np.mgrid[0:OH, 0:OW].astype(np.float32)
CARDBG = (np.array([0.035, 0.022, 0.02], np.float32) + np.exp(-(((_xx - OW / 2) / 650) ** 2 + ((_yy - OH * 0.48) / 900) ** 2))[..., None]
          * np.array([0.30, 0.09, 0.03], np.float32))
_rim = cv2.dilate((CARDMASK > 0.5).astype(np.uint8), np.ones((7, 7), np.uint8)).astype(np.float32) - (CARDMASK > 0.5)
CARDRIM = cv2.GaussianBlur(_rim, (0, 0), 1.2) * 0.55""")
s = s.replace("    canvas = np.zeros((OH, OW, 3), np.float32)\n    stack", "    canvas = CARDBG.copy()\n    stack")
s = s.replace("""    canvas[ya:yb, x0:x0 + st.shape[1]] = st[ya - y0:yb - y0] * mk[ya - y0:yb - y0, :, None]
    x = canvas * np.array([1.04, 1.0, 0.93], np.float32)""", """    region = canvas[ya:yb, x0:x0 + st.shape[1]]; mm = mk[ya - y0:yb - y0, :, None]
    gst = st[ya - y0:yb - y0]; l = gst.mean(2, keepdims=True); gst = np.clip(l + (gst - l) * 1.1, 0, 1)
    gst = gst * 0.9 + (gst * gst * (3 - 2 * gst)) * 0.1
    region[:] = gst * mm + region * (1 - mm)
    if p > 0.9:
        rim = cv2.resize(CARDRIM, (st.shape[1], st.shape[0]))[ya - y0:yb - y0, :, None] if st.shape[1] == CW else 0
        region[:] = region + rim * np.array([1.0, 0.62, 0.3], np.float32)
    x = canvas""")

# ---- slow push inside every talking shot
s = s.replace("""    _, y0, cx = shot_for(s)
    z = 1.0""", """    s0, y0, cx = shot_for(s)
    z = 1.0 + 0.045 * min(1.0, (s - s0) / 4.0)""")
s = s.replace("        if a <= t < b: z = zz\n", "        if a <= t < b: z *= zz\n")

# ---- end card: tall gradient wordmark
repl_func('_brand', r'''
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
''')
repl_func('end_card', r'''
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
''')

# ---- retention: slam shake + flash, progress bar
s = s.replace("# ---------------- main loop ----------------", r'''SLAMS = [0.12, 1.44, 4.44, 7.16, 11.06, 13.08, 19.52, 22.68]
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

# ---------------- main loop ----------------''')
s = s.replace("        x = L[..., :3] + x * (1 - L[..., 3:4])\n    enc.stdin.write", "        x = L[..., :3] + x * (1 - L[..., 3:4])\n        x = slam_fx(x, t); x = progress(x, t)\n    enc.stdin.write")
open('work/render2.py', 'w').write(s)
print('ok')
