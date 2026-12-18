import re
s = open('work/render2.py').read()
def R(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:60], s.count(a)); s = s.replace(a, b)
def repl_func(name, new):
    global s
    m = re.search(r'^(_\w+ = \{\}\n)?def ' + name + r'\(.*?(?=^(?:def |_\w+ = \{\}|# ---|[A-Z_]+ = ))', s, re.S | re.M)
    assert m, name; s = s[:m.start()] + new.strip('\n') + '\n\n' + s[m.end():]

R("ANTON = f'{F}/Anton-Regular.ttf';", "ANTON = f'{F}/Unbounded.ttf';")
R("ORANGE = (255, 90, 31)", "ORANGE = (236, 186, 92)")
R("np.asarray(pin_icon(70, (255, 120, 40)))", "np.asarray(pin_icon(70, (240, 196, 110)))")
R("PBG = T.vgrad(OW, [(0, (255, 214, 120)), (0.5, (255, 106, 36)), (1, (230, 30, 60))])",
  "PBG = T.vgrad(OW, [(0, (255, 244, 205)), (0.5, (240, 198, 110)), (1, (190, 132, 46))])")
R("* np.array([0.30, 0.09, 0.03], np.float32))", "* np.array([0.20, 0.13, 0.05], np.float32))")
R("np.array([1.0, 0.62, 0.3], np.float32)", "np.array([1.0, 0.85, 0.55], np.float32)")
R("* np.array([0.42, 0.13, 0.04], np.float32)", "* np.array([0.30, 0.20, 0.07], np.float32)")

repl_func('keyword', r'''
_kc = {}
def keyword(small, big, maxw=930, color=RED, pin=False):
    k = (small, big, pin)
    if k in _kc: return _kc[k]
    lines = [big]
    sz = T.fit_size(big, maxw, 230)
    if sz < 150 and ' ' in big:                     # long titles: two big lines instead of one small one
        w = big.split(' '); best = None
        for i in range(1, len(w)):
            a, b = ' '.join(w[:i]), ' '.join(w[i:]); z = min(T.fit_size(a, maxw, 230), T.fit_size(b, maxw, 230))
            if best is None or z > best[0]: best = (z, [a, b])
        sz, lines = best
    L = []
    for ln in lines:
        img, cuts, g0, gb = T.big_word(ln, sz)
        L.append(dict(img=img, cuts=cuts, g0=g0, fb=gb, sz=sz))
    sm = T.small_line(small, max(70, int(sz * 0.62))) if small else None
    pn = np.asarray(pin_icon(70, (240, 196, 110))).astype(np.float32) / 255 if pin else None
    _kc[k] = dict(lines=L, sz=sz, small=sm, pin=pn, lh=int(sz * 0.86))
    return _kc[k]
''')
repl_func('_kw_y', r'''
_ky = {}
def _kw_y(a, K):
    """y of the LAST line's glyph bottom: just touching the speaker's head top."""
    if a not in _ky:
        _, m, _ = talent_frame(a + 0.06)
        col = m[:, 300:780].max(1); r = np.nonzero(col > 0.5)[0]; ht = int(r[0]) if len(r) else 700
        bottom = ht + 14
        top = bottom - (len(K['lines']) - 1) * K['lh'] - (K['lines'][0]['fb'] - K['lines'][0]['g0'])
        if top < 200: bottom += 200 - top
        _ky[a] = bottom; print('kw', a, 'headtop', ht, 'bottom', int(bottom))
    return _ky[a]
''')
repl_func('rise', r'''
def rise(K, t, a):
    img = K['img']; H, W = img.shape[:2]; cuts = K['cuts']; clip = K['fb'] + int(K['sz'] * 0.12)
    faceH = K['fb'] - K['g0']
    out = np.zeros_like(img); n = len(cuts) - 1
    for i in range(n):
        x0 = 0 if i == 0 else cuts[i]; x1 = W if i == n - 1 else cuts[i + 1]
        p = ease((t - a - i * 0.018) / 0.2)
        if p <= 0: continue
        dy = int((1 - p) * faceH * 1.1)
        out[dy:, x0:x1] = img[:H - dy, x0:x1] if dy else img[:, x0:x1]
        if dy: out[clip:, x0:x1] = 0
    return T.shimmer(out, (t - a - 0.25) / 0.55)
''')
repl_func('keyword_layers', r'''
def keyword_layers(t):
    behind = np.zeros((OH, OW, 4), np.float32); front = np.zeros((OH, OW, 4), np.float32)
    used = False
    for a, b, small, big, cy, beh, pin in KW:
        if not (a <= t < b): continue
        K = keyword(small, big, pin=pin); Ls = K['lines']; n = len(Ls)
        fh = Ls[0]['fb'] - Ls[0]['g0']
        if beh: bottom = _kw_y(a, K)
        else: bottom = cy + ((n - 1) * K['lh'] + fh) / 2
        LY = behind if beh else front
        ex = ease((t - (b - 0.09)) / 0.09)
        sc = (1 + 0.035 * ((t - a) / max(0.4, b - a))) * (1 + 0.06 * ex)
        for j, Ln in enumerate(Ls):
            fb_y = bottom - (n - 1 - j) * K['lh']             # this line's glyph bottom
            H = Ln['img'].shape[0]; cyl = fb_y - (Ln['fb'] - H / 2)
            cyl = OH * 0.5 + (cyl - OH * 0.5)
            place(LY, rise(Ln, t, a + j * 0.07), OW / 2, cyl, scale=sc, alpha=1 - ex)
        face_top = bottom - (n - 1) * K['lh'] - fh
        if K['small'] is not None:
            p = ease((t - a - 0.08) / 0.25)
            place(LY, K['small'], OW / 2, face_top - K['small'].shape[0] * 0.22 + 26 * (1 - p), alpha=p * (1 - ex), blur=6 * (1 - p), scale=sc)
        if K['pin'] is not None:
            p = ease((t - a - 0.15) / 0.3)
            yoff = (K['small'].shape[0] * 0.7 if K['small'] is not None else 0) + 105
            place(LY, K['pin'], OW / 2, face_top - yoff - 60 * (1 - p), alpha=p * (1 - ex))
        used = True
    return behind, front, used
''')

# end card in the new type
R("""        img, cuts, g0, gb = T.big_word('OMAX', 400)
        _bc[k] = dict(img=img, cuts=cuts, g0=g0, fb=gb - 14, sz=400, small=None, pin=None); return _bc[k]""",
"""        z = T.fit_size('OMAX', 880, 300); img, cuts, g0, gb = T.big_word('OMAX', z)
        _bc[k] = dict(img=img, cuts=cuts, g0=g0, fb=gb, sz=z, small=None, pin=None); return _bc[k]""")
R("""        img, cuts, g0, gb = T.big_word('GROW YOUR BUSINESS', 120, depth=5)""",
  """        img, cuts, g0, gb = T.big_word('GROW YOUR BUSINESS', T.fit_size('GROW YOUR BUSINESS', 900, 110))""")
R("place(L, _brand('Media'), OW / 2 + 150, 905", "place(L, _brand('Media'), OW / 2 + 170, 880")

# gold light leak on slams
R("""            if d < 0.1: x = x + (0.10 * (1 - d / 0.1)) * np.array([1.0, 0.85, 0.7], np.float32)""",
"""            if d < 0.1: x = x + (0.08 * (1 - d / 0.1)) * np.array([1.0, 0.9, 0.75], np.float32)
        if 0 <= d < 0.45:
            cxl = -300 + (OW + 600) * (d / 0.45); env = math.sin(math.pi * d / 0.45)
            g = LEAK(cxl) * env
            x = x + g[..., None] * np.array([0.55, 0.38, 0.14], np.float32)""")
R("SLAMS = [0.12,", """_lk = np.exp(-(((np.arange(OW // 8)[None, :] * 8.0) ** 2) / (2 * 260 ** 2) + ((np.arange(OH // 8)[:, None] * 8.0 - OH * 0.35) ** 2) / (2 * 700 ** 2))).astype(np.float32)
def LEAK(cx):
    xs = (np.arange(OW) - cx); ys = (np.arange(OH) - OH * 0.35)
    return (np.exp(-(xs[None, :] ** 2) / (2 * 300 ** 2)) * np.exp(-(ys[:, None] ** 2) / (2 * 750 ** 2))).astype(np.float32)
SLAMS = [0.12,""")
R("SLAMS = [0.12, 1.44, 4.44, 7.16, 11.06, 13.08, 19.52, 22.68]", "SLAMS = [0.12, 1.44, 4.44, 7.16, 9.70, 11.06, 13.08, 17.80, 19.52, 22.68]")
open('work/render3.py', 'w').write(s); print('ok')
