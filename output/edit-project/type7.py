"""v7 type (gold heroes, white lead-ins, for the original wall) (matches the earlier reference reel): Inter Tight, electric-lime hero words with a soft
diffuse shadow (no extrusion), compact bold lead-ins, defocus blur-in per word."""
import numpy as np, functools
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from engine import D, clamp, ease_out_cubic, ease_out_back

FNT = {"x": f"{D}/fonts/InterTight-800.ttf", "b": f"{D}/fonts/InterTight-700.ttf", "s": f"{D}/fonts/InterTight-600.ttf"}
for _k, _v in {"black": "x", "xbold": "x", "bold": "b", "semi": "s", "it": "s", "itb": "b", "itx": "x"}.items(): FNT[_k] = FNT[_v]
@functools.lru_cache(maxsize=256)
def fnt(name, size): return ImageFont.truetype(FNT[name], size)

LIME_TOP = np.array([255, 232, 140], np.float32)    # RGB  (v7: warm gold, pops on the cyan wall)
LIME = np.array([255, 204, 52], np.float32)
LIME_BOT = np.array([240, 160, 20], np.float32)
EDGE = (34, 58, 20)                                  # deep olive edge for contrast on beige
INK = (255, 255, 255)                                # white lead-ins on the real wall
PAD = 70

def _mask(txt, fname, size, tracking):
    f = fnt(fname, size); widths = [f.getlength(c) for c in txt]; tr = tracking * size
    w = int(sum(widths) + tr * max(len(txt) - 1, 0)) + 2 * PAD; asc, desc = f.getmetrics()
    m = Image.new("L", (max(w, 4), asc + desc + 2 * PAD), 0); d = ImageDraw.Draw(m); x = PAD
    for c, cw in zip(txt, widths): d.text((x, PAD), c, font=f, fill=255); x += cw + tr
    return m

@functools.lru_cache(maxsize=600)
def hero(txt, size=190, edge=0, shadow=0.85, fname="x", tracking=-0.035):
    m = _mask(txt, fname, size, tracking); w, h = m.size
    a = np.asarray(m).astype(np.float32) / 255
    ys = np.where(a.max(1) > 0.2)[0]; y0, y1 = (ys[0], ys[-1]) if len(ys) else (0, h)
    t = np.clip((np.arange(h, dtype=np.float32) - y0) / max(y1 - y0, 1), 0, 1)[:, None, None]
    col = np.where(t < 0.45, LIME_TOP + (LIME - LIME_TOP) * (t / 0.45), LIME + (LIME_BOT - LIME) * ((t - 0.45) / 0.55))
    col = np.broadcast_to(col, (h, w, 3))
    fill = Image.fromarray(np.dstack([col, a * 255]).astype(np.uint8), "RGBA")
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for off, blur, al in ((10, 22, shadow), (3, 4, shadow * 0.55)):        # soft diffuse shadow (reference)
        s = Image.new("RGBA", (w, h), (24, 14, 2, 0)); s.putalpha(m.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * al)))
        out.alpha_composite(s, (0, off))
    if edge:
        e = Image.new("RGBA", (w, h), EDGE + (0,)); e.putalpha(m.filter(ImageFilter.MaxFilter(2 * edge + 1)).filter(ImageFilter.GaussianBlur(0.6)))
        out.alpha_composite(e)
    out.alpha_composite(fill)
    return out

@functools.lru_cache(maxsize=600)
def lead(txt, size=58, color=INK, shadow=0.6, fname="b", tracking=-0.02):
    m = _mask(txt, fname, size, tracking); w, h = m.size
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if shadow:
        s = Image.new("RGBA", (w, h), (40, 30, 15, 0)); s.putalpha(m.filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * shadow))); out.alpha_composite(s, (0, 4))
    g = Image.new("RGBA", (w, h), color + (0,)); g.putalpha(m); out.alpha_composite(g)
    return out

@functools.lru_cache(maxsize=200)
def marker(txt, size=58, fname="b"):
    """lead word on a lime highlighter box (reference 'today' / 'live' marker)"""
    f = fnt(fname, size); tw = int(f.getlength(txt)); asc, desc = f.getmetrics()
    w, h = tw + int(size * 0.5), int(size * 1.18)
    out = Image.new("RGBA", (w + 2 * PAD, h + 2 * PAD), (0, 0, 0, 0)); d = ImageDraw.Draw(out)
    d.rounded_rectangle((PAD, PAD, PAD + w, PAD + h), int(size * 0.18), fill=tuple(int(v) for v in LIME) + (255,))
    d.text((PAD + w / 2, PAD + h / 2 + size * 0.02), txt, font=f, fill=(30, 20, 4, 255), anchor="mm")
    return out

@functools.lru_cache(maxsize=200)
def ghost(txt, size=330, alpha=0.07, color=(255, 255, 255)):
    m = _mask(txt, "x", size, -0.04).filter(ImageFilter.GaussianBlur(2))
    g = Image.new("RGBA", m.size, color + (0,)); g.putalpha(m.point(lambda v: int(v * alpha))); return g

def glyph_w(spr): return spr.width - 2 * PAD

WARM_SH = (40, 34, 18)
WHITE = (255, 255, 255)
FOREST = (16, 40, 26)

def serif(txt, size=60, fname="it", color=INK, shadow=0.6, tracking=-0.015):
    """lead-in line (replaces the old Playfair italic): Inter Tight SemiBold/Bold, a bit smaller"""
    return lead(txt, int(round(size * 0.84)), tuple(color), shadow, "b" if fname in ("itb", "itx", "b", "bold") else "s", tracking)

def with_alpha(spr, a):
    if a >= 0.999: return spr
    s = spr.copy(); s.putalpha(spr.getchannel("A").point(lambda v: int(v * a))); return s

def sweep(spr, q, strength=0.45):
    if q <= 0 or q >= 1: return spr
    w, h = spr.size
    xs = np.arange(w, dtype=np.float32)[None, :]; ys = np.arange(h, dtype=np.float32)[:, None]
    band = np.exp(-(((xs + ys * 0.45) - (-0.3 * w + q * 1.6 * w)) / (w * 0.07)) ** 2)
    arr = np.asarray(spr).astype(np.float32)
    arr[..., :3] = arr[..., :3] + (255 - arr[..., :3]) * band[..., None] * strength
    return Image.fromarray(arr.astype(np.uint8), "RGBA")

def _title(txt): return txt[:1].upper() + txt[1:] if txt[:1].isalpha() else txt

def hero_anim(txt, size, lt, fname=None):
    """reference reveal: each word comes in from defocus one after another, small scale settle, no bounce.
    returns (sprite, scale_mult, alpha, blur)"""
    txt = _title(txt); words = txt.split(" ")
    k = ease_out_cubic(clamp(lt / 0.32))
    if len(words) == 1:
        return hero(txt, size), 0.9 + 0.1 * k, clamp(lt / 0.12), int(round(14 * (1 - clamp(lt / 0.22))))
    sprs = [hero(w, size) for w in words]; gap = fnt("x", size).getlength(" ") * 0.85
    tw = sum(glyph_w(s) for s in sprs) + gap * (len(sprs) - 1); hh = sprs[0].height
    out = Image.new("RGBA", (int(tw) + 2 * PAD, hh), (0, 0, 0, 0)); x = PAD
    for i, s in enumerate(sprs):
        li = lt - i * 0.13
        if li > 0:
            b = 14 * (1 - clamp(li / 0.22)); a = clamp(li / 0.12)
            if b > 0.5: s = s.filter(ImageFilter.GaussianBlur(b))
            out.alpha_composite(with_alpha(s, a), (int(x - PAD), 0))
        x += glyph_w(s) + gap
    return out, 0.92 + 0.08 * k, 1.0, 0
