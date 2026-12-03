"""v4 type system: heavy Montserrat (Pinterest-reference weight) with a soft brand-green gradient,
paper-fine texture, top bevel highlight and layered soft shadows for depth."""
import numpy as np, functools, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
from engine import W, H, D, clamp, ease_out_cubic, ease_out_back, ease_in_cubic

FNT = {"black": f"{D}/fonts/Montserrat-Black.ttf", "xbold": f"{D}/fonts/Montserrat-ExtraBold.ttf",
       "bold": f"{D}/fonts/Montserrat-Bold.ttf", "semi": f"{D}/fonts/Montserrat-SemiBold.ttf",
       "med": f"{D}/fonts/Montserrat-Medium.ttf"}
@functools.lru_cache(maxsize=128)
def fnt(name, size): return ImageFont.truetype(FNT[name], size)

# palette pulled from the Mila / Omax logos, tuned to sit softly on the warm off-white set
G_TOP = np.array([62, 168, 98], np.float32)      # fresh green (RGB)
G_MID = np.array([22, 122, 84], np.float32)      # emerald
G_BOT = np.array([14, 70, 52], np.float32)       # deep forest
SUPPORT = (40, 62, 52)                           # soft green-charcoal for small words
SHADOW = (18, 52, 38)

PAD = 60
_noise = np.random.default_rng(3).normal(0, 1, (1200, 2400)).astype(np.float32)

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

@functools.lru_cache(maxsize=512)
def hero_sprite(txt, size=190, fname="black", tracking=-0.02):
    """gradient + texture + bevel + layered shadows. returns RGBA (glyph box offset PAD)."""
    m = _mask(txt, fname, size, tracking)
    w, h = m.size
    a = np.asarray(m).astype(np.float32) / 255
    ys = np.where(a.max(1) > 0.2)[0]
    y0, y1 = (ys[0], ys[-1]) if len(ys) else (0, h)
    t = np.clip((np.arange(h, dtype=np.float32) - y0) / max(y1 - y0, 1), 0, 1)[:, None]
    xs = np.linspace(0, 1, w, dtype=np.float32)[None, :]
    # vertical light->deep with a gentle diagonal drift
    k = np.clip(t * 0.85 + (1 - xs) * 0.15, 0, 1)[..., None]
    col = np.where(k < 0.5, G_TOP + (G_MID - G_TOP) * (k / 0.5), G_MID + (G_BOT - G_MID) * ((k - 0.5) / 0.5))
    col = col * (1 + 0.035 * _noise[:h, :w, None])                 # fine texture
    # top bevel: light rim on upper edges
    up = np.asarray(m.filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32) / 255
    sh = np.roll(up, 3, 0)
    rim = np.clip(up - sh, 0, 1)[..., None]
    col = col + (255 - col) * rim * 0.55
    # inner shade on lower edges
    low = np.clip(up - np.roll(up, -3, 0), 0, 1)[..., None]
    col = col * (1 - 0.25 * low)
    fill = np.dstack([np.clip(col, 0, 255), a[..., None] * 255]).astype(np.uint8)
    glyph = Image.fromarray(fill, "RGBA")
    # shadows (soft ambient + tight contact)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for off, blur, alpha in ((16, 22, 0.30), (5, 5, 0.28)):
        s = Image.new("RGBA", (w, h), SHADOW + (0,))
        sa = m.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * alpha))
        s.putalpha(sa); out.alpha_composite(s, (0, off) if off < h else (0, 0))
    out.alpha_composite(glyph)
    return out

@functools.lru_cache(maxsize=512)
def small_sprite(txt, size=58, fname="semi", color=SUPPORT, tracking=-0.005, shadow=0.16):
    m = _mask(txt, fname, size, tracking)
    w, h = m.size
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if shadow:
        s = Image.new("RGBA", (w, h), SHADOW + (0,)); s.putalpha(m.filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * shadow)))
        out.alpha_composite(s, (0, 4))
    g = Image.new("RGBA", (w, h), color + (0,)); g.putalpha(m); out.alpha_composite(g)
    return out

@functools.lru_cache(maxsize=512)
def white_sprite(txt, size, fname="black", tracking=-0.02):
    """for text over b-roll: warm white with soft dark shadow"""
    m = _mask(txt, fname, size, tracking); w, h = m.size
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for off, blur, alpha in ((10, 18, 0.45), (3, 4, 0.35)):
        s = Image.new("RGBA", (w, h), (8, 20, 14, 0)); s.putalpha(m.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * alpha)))
        out.alpha_composite(s, (0, off))
    g = Image.new("RGBA", (w, h), (252, 251, 247, 0)); g.putalpha(m); out.alpha_composite(g)
    return out

def glyph_w(spr): return spr.width - 2 * PAD

def with_alpha(spr, a):
    if a >= 0.999: return spr
    s = spr.copy(); s.putalpha(spr.getchannel("A").point(lambda v: int(v * a))); return s

def sweep(spr, q):
    """glossy light sweep across the glyphs, q in 0..1"""
    if q <= 0 or q >= 1: return spr
    w, h = spr.size
    xs = np.arange(w, dtype=np.float32)[None, :]; ys = np.arange(h, dtype=np.float32)[:, None]
    c = -0.3 * w + q * 1.6 * w
    band = np.exp(-(((xs + ys * 0.45) - c) / (w * 0.07)) ** 2)
    arr = np.asarray(spr).astype(np.float32)
    arr[..., :3] = arr[..., :3] + (255 - arr[..., :3]) * band[..., None] * 0.45
    return Image.fromarray(arr.astype(np.uint8), "RGBA")
