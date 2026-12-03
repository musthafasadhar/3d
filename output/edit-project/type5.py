"""v5 type: 3D extruded Montserrat Black hero words (brand-green face, deep-forest extrusion,
bevel light, warm cast shadow for the beige set) + Playfair Display Italic lead-ins (reference style)."""
import numpy as np, functools, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from engine import W, H, D, clamp, ease_out_cubic, ease_out_back, ease_in_cubic

FNT = {"black": f"{D}/fonts/Montserrat-Black.ttf", "xbold": f"{D}/fonts/Montserrat-ExtraBold.ttf",
       "bold": f"{D}/fonts/Montserrat-Bold.ttf", "semi": f"{D}/fonts/Montserrat-SemiBold.ttf",
       "it": f"{D}/fonts/PlayfairDisplay-Italic400.ttf", "itb": f"{D}/fonts/PlayfairDisplay-Italic700.ttf",
       "itx": f"{D}/fonts/PlayfairDisplay-Italic900.ttf"}
@functools.lru_cache(maxsize=256)
def fnt(name, size): return ImageFont.truetype(FNT[name], size)

F_TOP = np.array([104, 186, 122], np.float32)     # face gradient (RGB)
F_MID = np.array([34, 136, 92], np.float32)
F_BOT = np.array([18, 94, 66], np.float32)
X_NEAR = np.array([14, 66, 46], np.float32)       # extrusion near the face
X_FAR = np.array([6, 34, 24], np.float32)         # extrusion back
INK = (46, 40, 34)                                # warm charcoal for serif lead-ins
WARM_SH = (70, 48, 26)                            # shadow colour on beige
PAD = 90
_noise = np.random.default_rng(3).normal(0, 1, (1400, 2800)).astype(np.float32)

def _mask(txt, fname, size, tracking):
    f = fnt(fname, size)
    widths = [f.getlength(c) for c in txt]
    tr = tracking * size
    w = int(sum(widths) + tr * max(len(txt) - 1, 0)) + 2 * PAD
    asc, desc = f.getmetrics()
    m = Image.new("L", (max(w, 4), asc + desc + 2 * PAD), 0); d = ImageDraw.Draw(m)
    x = PAD
    for c, cw in zip(txt, widths): d.text((x, PAD), c, font=f, fill=255); x += cw + tr
    return m

def _shift(a, dx, dy):
    out = np.zeros_like(a); h, w = a.shape
    dx, dy = int(round(dx)), int(round(dy))
    out[max(dy, 0):h + min(dy, 0), max(dx, 0):w + min(dx, 0)] = a[max(-dy, 0):h - max(dy, 0), max(-dx, 0):w - max(dx, 0)]
    return out

@functools.lru_cache(maxsize=600)
def hero3d(txt, size=190, dq=8, fname="black", tracking=-0.025):
    """dq 0..8 = extrusion depth step (animate the pop-out). returns RGBA, glyph box at PAD."""
    m = _mask(txt, fname, size, tracking); w, h = m.size
    a = np.asarray(m).astype(np.float32) / 255
    k = size / 190.0
    n = int(round(dq * 2.2 * k)) + 1
    dx, dy = 0.42, 1.0
    rgb = np.zeros((h, w, 3), np.float32); al = np.zeros((h, w), np.float32)
    # extrusion back -> front
    for i in range(n, 0, -1):
        s = _shift(a, dx * i, dy * i); t = i / max(n, 1)
        col = X_NEAR * (1 - t) + X_FAR * t
        rgb = rgb * (1 - s[..., None]) + col * s[..., None]; al = np.maximum(al, s)
    # ambient occlusion line where the face meets the extrusion
    if n > 1:
        ao = _shift(a, dx * 2, dy * 2) * (1 - a)
        rgb = rgb * (1 - 0.35 * ao[..., None])
    # face
    ys = np.where(a.max(1) > 0.2)[0]; y0, y1 = (ys[0], ys[-1]) if len(ys) else (0, h)
    tt = np.clip((np.arange(h, dtype=np.float32) - y0) / max(y1 - y0, 1), 0, 1)[:, None]
    xs = np.linspace(0, 1, w, dtype=np.float32)[None, :]
    kk = np.clip(tt * 0.82 + (1 - xs) * 0.18, 0, 1)[..., None]
    face = np.where(kk < 0.5, F_TOP + (F_MID - F_TOP) * (kk / 0.5), F_MID + (F_BOT - F_MID) * ((kk - 0.5) / 0.5))
    face = face * (1 + 0.03 * _noise[:h, :w, None])
    up = np.asarray(m.filter(ImageFilter.GaussianBlur(1.4 * k))).astype(np.float32) / 255
    rim = np.clip(up - _shift(up, 2 * k, 3 * k), 0, 1)[..., None]          # top-left bevel light
    face = face + (255 - face) * rim * 0.62
    low = np.clip(up - _shift(up, -2 * k, -3 * k), 0, 1)[..., None]        # lower inner shade
    face = face * (1 - 0.22 * low)
    rgb = rgb * (1 - a[..., None]) + face * a[..., None]; al = np.maximum(al, a)
    glyph = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), al * 255]).astype(np.uint8), "RGBA")
    # warm cast shadow (grows with depth) + contact shadow
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    deep = Image.fromarray((np.clip(_shift(a, dx * n, dy * n) + a, 0, 1) * 255).astype(np.uint8))
    for off, blur, alpha in ((n * 1.2 + 12 * k, 20 * k, 0.26 * (0.5 + dq / 16)), (n * 0.6 + 3, 5 * k, 0.24)):
        s = Image.new("RGBA", (w, h), WARM_SH + (0,))
        s.putalpha(deep.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * alpha)))
        out.alpha_composite(s, (int(off * 0.5), int(off)))
    out.alpha_composite(glyph)
    return out

@functools.lru_cache(maxsize=600)
def serif(txt, size=60, fname="it", color=INK, shadow=0.14, tracking=0.0):
    m = _mask(txt, fname, size, tracking); w, h = m.size
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if shadow:
        s = Image.new("RGBA", (w, h), WARM_SH + (0,)); s.putalpha(m.filter(ImageFilter.GaussianBlur(5)).point(lambda v: int(v * shadow)))
        out.alpha_composite(s, (0, 4))
    g = Image.new("RGBA", (w, h), color + (0,)); g.putalpha(m); out.alpha_composite(g)
    return out

@functools.lru_cache(maxsize=200)
def ghost(txt, size=300, fname="black", alpha=0.15, color=(34, 136, 92)):
    """big faded echo word for the background (reference 'Doctor Doctor' layer)"""
    m = _mask(txt, fname, size, -0.03).filter(ImageFilter.GaussianBlur(2.5))
    g = Image.new("RGBA", m.size, color + (0,)); g.putalpha(m.point(lambda v: int(v * alpha))); return g

@functools.lru_cache(maxsize=200)
def white3d(txt, size=150):
    return hero3d(txt, size)

def glyph_w(spr): return spr.width - 2 * PAD

def with_alpha(spr, a):
    if a >= 0.999: return spr
    s = spr.copy(); s.putalpha(spr.getchannel("A").point(lambda v: int(v * a))); return s

def sweep(spr, q, strength=0.45):
    if q <= 0 or q >= 1: return spr
    w, h = spr.size
    xs = np.arange(w, dtype=np.float32)[None, :]; ys = np.arange(h, dtype=np.float32)[:, None]
    c = -0.3 * w + q * 1.6 * w
    band = np.exp(-(((xs + ys * 0.45) - c) / (w * 0.07)) ** 2)
    arr = np.asarray(spr).astype(np.float32)
    arr[..., :3] = arr[..., :3] + (255 - arr[..., :3]) * band[..., None] * strength
    return Image.fromarray(arr.astype(np.uint8), "RGBA")

def hero_anim(txt, size, lt, fname="black"):
    """3D pop-out: depth grows, defocus -> sharp, light sweep. returns (sprite, scale_mult, alpha, blur)"""
    dq = int(round(8 * ease_out_cubic(clamp(lt / 0.45))))
    spr = hero3d(txt, size, dq, fname)
    q = (lt - 0.35) / 0.6
    if 0 < q < 1: spr = sweep(spr, q)
    k = ease_out_back(clamp(lt / 0.34), 1.8)
    blur = int(round(10 * (1 - clamp(lt / 0.16))))
    return spr, 0.62 + 0.38 * k, clamp(lt / 0.09), blur
