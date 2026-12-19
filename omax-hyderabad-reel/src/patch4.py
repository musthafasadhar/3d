import sys
s = open('work/render3.py').read()
def R(a, b, n=1):
    global s
    assert s.count(a) == n, (a, s.count(a)); s = s.replace(a, b)
# drop the typed OMAX MEDIA title; the real logo pops in instead
R("    (1.44, 2.02, '', 'OMAX MEDIA', 600, True, False),\n", "")
R("    enc.stdin.write((np.clip(x, 0, 1) * 255",
"""    LG = np.zeros((OH, OW, 4), np.float32)
    if LOGO_A <= t < LOGO_B:
        e = t - LOGO_A; p = ease(e / 0.12); ex = ease((t - (LOGO_B - 0.08)) / 0.08)
        place(LG, logo(560), OW / 2, 450, scale=backout(e / 0.28) * (1 + 0.04 * e) * (1 + 0.08 * ex), alpha=p * (1 - ex))
    elif t >= END0 and t - END0 > 0.04:
        e = t - END0
        place(LG, logo(900), OW / 2, 820, scale=backout((e - 0.04) / 0.4) * (1 + 0.025 * min(1, e / 2.5)), alpha=ease((e - 0.04) / 0.12))
    x = LG[..., :3] + np.clip(x, 0, 1) * (1 - LG[..., 3:4])   # logo goes on last: no grade, vignette, grain or flash on it
    enc.stdin.write((np.clip(x, 0, 1) * 255""")
# end card: logo exactly as supplied + CTA
R("""    K = _brand('OMAX')
    if e > 0.06: place(L, rise(K, e, 0.06), OW / 2, 700, scale=1 + 0.03 * min(1, e / 2.5))
    p2 = ease((e - 0.38) / 0.4)
    if p2 > 0: place(L, _brand('Media'), OW / 2 + 170, 880 + (1 - p2) * 40, alpha=p2, blur=6 * (1 - p2))
    p3 = ease((e - 0.6) / 0.35)
    if p3 > 0: place(L, _brand('NOW'), OW / 2, 1075, alpha=p3)
    checklist(L, e, 0.8, 1240)
    p4 = ease((e - 1.25) / 0.35)""",
"""    p4 = ease((e - 0.7) / 0.35)""")
R("_bc = {}\ndef _brand(k):", '''LOGO_A, LOGO_B = 1.44, 2.02
_LOGO_SRC = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] != 'preview' else LOGO_PATH
_lg = {}
def logo(d):
    """The supplied badge, untouched; only the plain white outside its circle is made transparent."""
    if d not in _lg:
        im = cv2.cvtColor(cv2.imread(_LOGO_SRC), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
        n = im.shape[0]; ss = 4
        big = cv2.resize(im, (d * ss, d * ss), interpolation=cv2.INTER_AREA)
        yy_, xx_ = np.mgrid[0:d * ss, 0:d * ss]; r = d * ss / 2
        m = ((xx_ - r + .5) ** 2 + (yy_ - r + .5) ** 2 <= (r * 0.998) ** 2).astype(np.float32)
        rgb = cv2.resize(big, (d, d), interpolation=cv2.INTER_AREA); a = cv2.resize(m, (d, d), interpolation=cv2.INTER_AREA)
        sh = np.zeros((d + 80, d + 80, 4), np.float32); sh[40:40 + d, 40:40 + d, 3] = a * 0.55
        sh = cv2.GaussianBlur(sh, (0, 0), 18); sh[40:40 + d, 40:40 + d, :3] = rgb * a[..., None]
        out = sh.copy(); A = sh[..., 3:4].copy(); A[40:40 + d, 40:40 + d, 0] = a + A[40:40 + d, 40:40 + d, 0] * (1 - a)
        col = np.zeros_like(sh[..., :3]); col[40:40 + d, 40:40 + d] = rgb * a[..., None]
        out[..., :3] = np.where(A > 1e-4, col / np.maximum(A, 1e-4), 0); out[..., 3:4] = A
        _lg[d] = np.clip(out, 0, 1)
    return _lg[d]
def backout(x):
    x = min(max(x, 0.0), 1.0); c = 1.7; return 0.82 + 0.18 * (1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2)

_bc = {}
def _brand(k):''')
s = s.replace("import ", "LOGO_PATH = '/tmp/claude-0/s/176660692021/scratchpad/assets/logo/omax_logo.jpg'\nimport ", 1)
if "import sys" not in s.split("def ")[0]: s = "import sys\n" + s
open('work/render4.py', 'w').write(s); print('ok')
