# Premium title / caption system: tall condensed heavy type with gradient fill, extrusion and depth shadow.
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ANTON = None; ISERIF = None; CAPF = None
def setup(anton, iserif, capf):
    global ANTON, ISERIF, CAPF; ANTON, ISERIF, CAPF = anton, iserif, capf

_fc = {}
def font(p, s):
    if (p, s) not in _fc: _fc[(p, s)] = ImageFont.truetype(p, s)
    return _fc[(p, s)]

# gradient stops (top -> bottom): warm cream, amber, Omax orange, deep red
GRAD = [(0.0, (255, 246, 222)), (0.38, (255, 196, 92)), (0.70, (255, 98, 36)), (1.0, (214, 22, 38))]
EXTRUDE = (92, 14, 8)

def vgrad(h, stops=GRAD):
    ys = np.linspace(0, 1, h)
    out = np.zeros((h, 3), np.float32)
    for c in range(3):
        out[:, c] = np.interp(ys, [s for s, _ in stops], [col[c] for _, col in stops])
    return out / 255

def big_word(text, size, stops=GRAD, depth=None):
    """Return (rgba float, letter_cuts_x, glyph_top, glyph_bottom)."""
    f = font(ANTON, size); bb = f.getbbox(text)
    pad = int(size * 0.35); D = depth if depth is not None else max(4, int(size * 0.035))
    W = bb[2] - bb[0] + 2 * pad; H = bb[3] - bb[1] + 2 * pad + D
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).text((pad - bb[0], pad - bb[1]), text, font=f, fill=255)
    mask = np.asarray(m).astype(np.float32) / 255
    g0, g1 = pad, pad + (bb[3] - bb[1])
    grad = np.zeros((H, 3), np.float32); grad[:] = vgrad(1, stops)[0]
    grad[g0:g1] = vgrad(g1 - g0, stops); grad[g1:] = vgrad(2, stops)[-1]
    rgb = np.zeros((H, W, 3), np.float32); a = np.zeros((H, W), np.float32)
    # depth shadow (long, soft)
    sh = np.roll(mask, D + int(size * 0.06), 0); sh = cv2.GaussianBlur(sh, (0, 0), size * 0.07) * 0.62
    a = sh.copy()
    # extrusion
    ex = np.array(EXTRUDE, np.float32) / 255
    for d in range(D, 0, -1):
        md = np.roll(mask, d, 0); shade = ex * (0.75 + 0.25 * (1 - d / D))
        rgb = md[..., None] * shade + rgb * (1 - md[..., None]); a = md + a * (1 - md)
    # face with gradient + subtle top highlight
    face = np.broadcast_to(grad[:, None, :], (H, W, 3)).copy()
    hl = np.clip(1 - np.abs(np.arange(H) - (g0 + (g1 - g0) * 0.12))[:, None, None] / ((g1 - g0) * 0.12 + 1), 0, 1) * 0.10
    face = np.clip(face + hl, 0, 1)
    rgb = mask[..., None] * face + rgb * (1 - mask[..., None]); a = mask + a * (1 - mask)
    rgba = np.dstack([rgb, a]).astype(np.float32)
    cuts = [pad + int(f.getlength(text[:i])) for i in range(len(text) + 1)]
    return rgba, cuts, g0, g1 + D

def small_line(text, size, col=(255, 243, 226)):
    f = font(ISERIF, size); bb = f.getbbox(text); pad = int(size * 0.4)
    im = Image.new('RGBA', (bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((pad - bb[0], pad - bb[1]), text, font=f, fill=col)
    a = im.split()[3].filter(ImageFilter.GaussianBlur(size * 0.10))
    s = Image.new('RGBA', im.size, (0, 0, 0, 0)); s.putalpha(a.point(lambda v: int(v * 0.85)))
    im = Image.alpha_composite(s, im)
    return np.asarray(im).astype(np.float32) / 255

def fit_size(text, maxw, maxs=400):
    s = maxs
    while font(ANTON, s).getlength(text) > maxw: s -= 4
    return s

def cap_word(text, size, fill_grad=False):
    """Bold caption word, white or gradient, with crisp dark outline + soft shadow."""
    f = font(CAPF, size); bb = f.getbbox(text); pad = int(size * 0.45)
    W, H = bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).text((pad - bb[0], pad - bb[1]), text, font=f, fill=255)
    st = Image.new('L', (W, H), 0); ImageDraw.Draw(st).text((pad - bb[0], pad - bb[1]), text, font=f, fill=255,
                                                             stroke_width=max(2, size // 22), stroke_fill=255)
    mask = np.asarray(m).astype(np.float32) / 255; stroke = np.asarray(st).astype(np.float32) / 255
    sh = cv2.GaussianBlur(np.roll(stroke, int(size * 0.06), 0), (0, 0), size * 0.12) * 0.75
    if fill_grad:
        g = np.zeros((H, 3), np.float32); g0, g1 = pad, pad + bb[3] - bb[1]
        g[:] = vgrad(1)[0]; g[g0:g1] = vgrad(g1 - g0, [(0, (255, 214, 120)), (0.55, (255, 120, 40)), (1, (240, 52, 40))]); g[g1:] = g[g1 - 1]
        face = np.broadcast_to(g[:, None, :], (H, W, 3))
    else:
        face = np.ones((H, W, 3), np.float32)
    rgb = np.zeros((H, W, 3), np.float32); a = sh
    rgb = stroke[..., None] * np.array([0.05, 0.03, 0.02], np.float32) + rgb * (1 - stroke[..., None]); a = stroke * 0.85 + a * (1 - stroke * 0.85)
    rgb = mask[..., None] * face + rgb * (1 - mask[..., None]); a = mask + a * (1 - mask)
    return np.dstack([rgb, a]).astype(np.float32)
