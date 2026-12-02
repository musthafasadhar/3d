"""Reference-style kit (clean 'Apple-minimal' kinetic type over a light studio)."""
import numpy as np, cv2, math, functools, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from engine import W, H, D, Canvas, clamp, ease_out_cubic, ease_in_out, ease_out_back, ease_in_cubic

INKC = (20, 20, 22); GREY = (150, 150, 150); WHITE = (255, 255, 255)
F3 = {
    "hero": f"{D}/fonts/Poppins-Bold.ttf", "heroX": f"{D}/fonts/PoppinsExtraBold-Regular.ttf",
    "semi": f"{D}/fonts/PoppinsSemiBold-Regular.ttf", "med": f"{D}/fonts/PoppinsMedium-Regular.ttf",
    "it": f"{D}/fonts/PoppinsLight-Italic.ttf", "itm": f"{D}/fonts/Poppins-Italic.ttf", "reg": f"{D}/fonts/Poppins-Regular.ttf",
    "ui": f"{D}/fonts/Inter-Medium.ttf", "uib": f"{D}/fonts/Inter-ExtraBold.ttf",
}
@functools.lru_cache(maxsize=256)
def f3(name, size): return ImageFont.truetype(F3[name], size)

@functools.lru_cache(maxsize=1024)
def word_sprite(txt, fname, size, color=INKC, tracking=0.0):
    """tight text sprite; returns (img, ascent-offset). tracking in em fraction (negative = tighter)."""
    f = f3(fname, size); pad = 24
    widths = [f.getlength(c) for c in txt]
    tr = tracking * size
    w = int(sum(widths) + tr * max(len(txt) - 1, 0)) + 2 * pad
    asc, desc = f.getmetrics()
    im = Image.new("RGBA", (max(w, 2), asc + desc + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x = pad
    for c, cw in zip(txt, widths): d.text((x, pad), c, font=f, fill=color + (255,)); x += cw + tr
    return im

def reveal(spr, lt, dur=0.2, hero=False):
    """grey -> ink colour reveal with soft blur, like the reference. returns (sprite, alpha, scale)"""
    if lt < 0: return None, 0, 1
    k = clamp(lt / dur)
    a = 0.35 + 0.65 * ease_out_cubic(k) if k < 1 else 1.0
    if k < 1:
        g = spr.copy(); arr = np.asarray(g).copy()
        tint = int(165 * (1 - ease_out_cubic(k)))
        arr[..., :3] = np.clip(arr[..., :3].astype(int) + tint, 0, 255).astype(np.uint8)
        g = Image.fromarray(arr)
        b = int(5 * (1 - k)) if hero else int(2 * (1 - k))
        if b: g = g.filter(ImageFilter.GaussianBlur(b))
        return g, a, (1.05 - 0.05 * ease_out_cubic(k)) if hero else 1.0
    return spr, 1.0, 1.0

def paste_tl(cv, spr, x, y, alpha=1.0, scale=1.0):
    """paste by top-left of the glyph box (sprite has 24px pad)"""
    if spr is None or alpha <= 0: return
    cx = x - 24 + spr.width / 2; cy = y - 24 + spr.height / 2
    cv.paste(spr, cx, cy, scale=scale, alpha=alpha)

# ----------------------------------------------------------------------------- hero phrase
class Phrase:
    """pre (small italic) above-left, HERO big bold, post (small italic) below-right."""
    def __init__(self, t_in, t_out, hero, t_hero, pre=None, post=None, x=None, y=330, align="C", size=178,
                 strike=None, arc=None, count=None, maxw=980):
        self.t_in, self.t_out, self.hero, self.t_hero = t_in, t_out, hero, t_hero
        self.pre, self.post = pre or [], post or []     # lists of (text, t)
        self.y, self.align, self.size, self.strike, self.arc, self.count = y, align, size, strike, arc, count
        hs = word_sprite(hero, "hero", size, tracking=-0.035)
        hw = hs.width - 48
        self.scale = min(1.0, maxw / hw); self.hw = hw * self.scale; self.hh = size * 1.0 * self.scale
        if x is None: x = {"L": 70, "C": (W - self.hw) / 2, "R": W - 70 - self.hw}[align]
        self.x = x

    def draw(self, cv, to, O, front=None):
        a, b = O(self.t_in), O(self.t_out)
        if to < a - 0.02 or to > b: return
        sm = int(self.size * 0.27 * max(self.scale, 0.75))
        # hero
        lt = to - O(self.t_hero)
        txt = self.hero
        if self.count and lt >= 0:
            n = int(round(self.count * ease_out_cubic(lt / 0.8))); txt = self.hero.replace(str(self.count), str(n))
        spr = word_sprite(txt, "hero", self.size, tracking=-0.035)
        g, al, sc = reveal(spr, lt, 0.22, hero=True)
        top = self.y
        if g is not None:
            cx = self.x + self.hw / 2; cy = top + self.hh * 0.5
            cv.paste(g, cx + (spr.width - 48) * self.scale * 0 , cy, scale=self.scale * sc, alpha=al)
        fc = front if front is not None else cv
        gap = sm * 0.28
        def row(items):
            ws = [word_sprite(t, "it", sm).width - 48 for t, _ in items]
            return ws, sum(ws) + gap * max(len(ws) - 1, 0)
        # pre words: above, from the hero's left (clamped on screen)
        ws, tot = row(self.pre)
        px = self.x + self.hw * 0.06 if tot < self.hw * 0.94 else self.x + (self.hw - tot) / 2
        px = min(max(px, 50), W - 50 - tot); py = top - sm * 0.55
        for (txt_, t_), w_ in zip(self.pre, ws):
            s = word_sprite(txt_, "it", sm); g, al, _ = reveal(s, to - O(t_), 0.18)
            paste_tl(fc, g, px, py - sm * 0.9, al); px += w_ + gap
        # post words: below, right aligned to hero (centered if wider)
        ws, tot = row(self.post)
        px = self.x + self.hw * 0.98 - tot if tot < self.hw * 0.9 else self.x + (self.hw - tot) / 2
        px = min(max(px, 50), W - 50 - tot); py = top + self.hh * 0.98
        for (txt_, t_), w_ in zip(self.post, ws):
            s = word_sprite(txt_, "it", sm); g, al, _ = reveal(s, to - O(t_), 0.18)
            paste_tl(fc, g, px, py - sm * 0.35, al); px += w_ + gap
        d = cv.draw()
        if self.strike is not None and to > O(self.strike):
            q = ease_out_cubic((to - O(self.strike)) / 0.25)
            yy = top + self.hh * 0.56
            d.line((self.x - 10, yy, self.x - 10 + (self.hw + 20) * q, yy - 8), fill=INKC + (255,), width=9)
        if self.arc is not None and to > O(self.arc):
            q = ease_in_out((to - O(self.arc)) / 0.6)
            bx = (self.x - 90, top - 110, self.x + self.hw + 90, top + self.hh + 110)
            d.arc(bx, 200, 200 + 330 * q, fill=(60, 60, 60, 200), width=3)

class Line:
    """single line sentence: [(text, style, t)] style in it/semi/hero"""
    def __init__(self, t_in, t_out, words, y=330, size=64, align="C"):
        self.t_in, self.t_out, self.words, self.y, self.size, self.align = t_in, t_out, words, y, size, align
    def draw(self, cv, to, O):
        if to < O(self.t_in) - 0.02 or to > O(self.t_out): return
        sprs = [(word_sprite(t, {"it": "it", "semi": "semi", "hero": "hero"}[s], self.size if s != "it" else int(self.size * 0.8),
                             tracking=-0.02 if s != "it" else 0), tt) for t, s, tt in self.words]
        gap = self.size * 0.28; total = sum(s.width - 48 for s, _ in sprs) + gap * (len(sprs) - 1)
        x = {"L": 70, "C": (W - total) / 2, "R": W - 70 - total}[self.align]
        for s, tt in sprs:
            g, al, _ = reveal(s, to - O(tt), 0.18)
            paste_tl(cv, g, x, self.y + (self.size - (s.height - 48)) * 0.75, al); x += s.width - 48 + gap

# ----------------------------------------------------------------------------- b-roll sources
class Clip:
    def __init__(self, cid, start=0.0, speed=1.0):
        self.path = f"{D}/broll/hd/{cid}.mp4"; self.cap = cv2.VideoCapture(self.path)
        self.fps = self.cap.get(cv2.CAP_PROP_FPS) or 30; self.n = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.start, self.speed, self.idx, self.frame = start, speed, -1, None
    def at(self, lt):
        want = int((self.start + max(lt, 0) * self.speed) * self.fps) % max(self.n - 2, 1)
        if want < self.idx or self.frame is None or want - self.idx > 40:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, want); ok, f = self.cap.read(); self.idx = want
            if ok: self.frame = f
        while self.idx < want:
            ok, f = self.cap.read(); self.idx += 1
            if ok: self.frame = f
        return self.frame
_clips = {}
def clip(cid, start=0.0, speed=1.0):
    k = (cid, start, speed)
    if k not in _clips: _clips[k] = Clip(cid, start, speed)
    return _clips[k]

def crop_fill(bgr, w, h, fx=0.5):
    ih, iw = bgr.shape[:2]; s = max(w / iw, h / ih)
    rw, rh = int(iw * s + 1), int(ih * s + 1)
    r = cv2.resize(bgr, (rw, rh), interpolation=cv2.INTER_AREA)
    x0 = int((rw - w) * fx); y0 = (rh - h) // 2
    return r[y0:y0 + h, x0:x0 + w]

def rgba_from_bgr(bgr, mask):
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    return Image.fromarray(np.dstack([rgb, mask]))

@functools.lru_cache(maxsize=32)
def rr_mask(w, h, r):
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); return np.asarray(m)

@functools.lru_cache(maxsize=32)
def circle_mask(d):
    m = Image.new("L", (d * 4, d * 4), 0); ImageDraw.Draw(m).ellipse((0, 0, d * 4 - 1, d * 4 - 1), fill=255)
    return np.asarray(m.resize((d, d), Image.LANCZOS))

@functools.lru_cache(maxsize=32)
def shadow_sprite(w, h, r, blur=22, alpha=70, circle=False):
    pad = blur * 3; im = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    box = (pad, pad + blur // 2, pad + w, pad + h + blur // 2)
    (d.ellipse if circle else (lambda b, **k: d.rounded_rectangle(b, r, **k)))(box, fill=(0, 0, 0, alpha))
    return im.filter(ImageFilter.GaussianBlur(blur))

def video_card(cv, bgr, cx, cy, w, h, alpha=1.0, scale=1.0, r=26, fx=0.5):
    w2, h2 = max(8, int(w * scale)), max(8, int(h * scale))
    img = rgba_from_bgr(crop_fill(bgr, w2, h2, fx), rr_mask(w2, h2, int(r * scale)))
    cv.paste(shadow_sprite(w2, h2, int(r * scale)), cx, cy, alpha=alpha)
    cv.paste(img, cx, cy, alpha=alpha)

def card_wall(cv, lt, cards, out_at=None, drift=-55):
    """cards: list of (cid, x, y, w, h, delay, clip_start). drifting wall of playing b-roll 'reels'."""
    for i, (cid, x, y, w, h, dl, cs) in enumerate(cards):
        l = lt - dl
        if l < 0: continue
        k = ease_out_back(l / 0.45, 1.3); a = clamp(l / 0.2)
        if out_at is not None and lt > out_at - 0.05:
            q = ease_in_cubic((lt - out_at + 0.05 - 0.03 * i) / 0.3); a *= 1 - q; k *= 1 - 0.2 * q
        if a <= 0: continue
        fr = clip(cid, cs).at(l)
        video_card(cv, fr, x + drift * lt, y + (1 - ease_out_cubic(l / 0.5)) * 60, w, h, alpha=a, scale=0.85 + 0.15 * k)

def bubble(cv, lt, cid, cx, cy, d, delay=0.0, out_at=None, cs=0.0, label=None):
    l = lt - delay
    if l < 0: return
    k = ease_out_back(l / 0.5, 1.8); a = clamp(l / 0.2)
    if out_at is not None and lt > out_at - 0.05:
        q = ease_in_cubic((lt - out_at + 0.05) / 0.25); a *= 1 - q
    if a <= 0: return
    cy = cy + math.sin(lt * 1.6 + cx * 0.01) * 10
    dd = max(10, int(d * (0.6 + 0.4 * k)))
    if cid is not None:
        fr = clip(cid, cs).at(l); img = rgba_from_bgr(crop_fill(fr, dd, dd), circle_mask(dd))
    else:
        img = Image.new("RGBA", (dd, dd), (0, 0, 0, 0)); ImageDraw.Draw(img).ellipse((0, 0, dd - 1, dd - 1), fill=(250, 250, 250, 255))
    cv.paste(shadow_sprite(dd, dd, 0, 20, 60, True), cx, cy, alpha=a)
    cv.paste(img, cx, cy, alpha=a)
    gl = glass(dd); cv.paste(gl, cx, cy, alpha=a)
    if label:
        s = word_sprite(label, "semi", 30); cv.paste(s, cx, cy + dd / 2 + 26, alpha=a)

@functools.lru_cache(maxsize=32)
def glass(d):
    im = Image.new("RGBA", (d, d), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    dr.ellipse((2, 2, d - 3, d - 3), outline=(255, 255, 255, 190), width=max(3, d // 40))
    hl = Image.new("RGBA", (d, d), (0, 0, 0, 0)); ImageDraw.Draw(hl).ellipse((d * .18, d * .08, d * .62, d * .36), fill=(255, 255, 255, 120))
    return Image.alpha_composite(im, hl.filter(ImageFilter.GaussianBlur(d // 14)))

def small_bubble(cv, lt, cx, cy, d, delay):
    l = lt - delay
    if l < 0: return
    k = ease_out_back(l / 0.5, 2.0); dd = max(4, int(d * k))
    cv.paste(glass(dd), cx, cy + math.sin(lt * 2 + cx) * 8, alpha=clamp(l / 0.2) * 0.9)

# ----------------------------------------------------------------------------- UI pieces
def _glyph(kind, s, col=(255, 255, 255, 255)):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); w = max(2, s // 12)
    c = s / 2
    if kind == "search":
        d.ellipse((s * .2, s * .2, s * .62, s * .62), outline=col, width=w); d.line((s * .56, s * .56, s * .8, s * .8), fill=col, width=w)
    elif kind == "mega":
        d.polygon([(s * .2, s * .42), (s * .45, s * .42), (s * .75, s * .22), (s * .75, s * .78), (s * .45, s * .58), (s * .2, s * .58)], fill=col)
    elif kind == "star":
        pts = [(c + s * .32 * math.cos(math.radians(-90 + i * 36)) * (1 if i % 2 == 0 else .45), c + s * .32 * math.sin(math.radians(-90 + i * 36)) * (1 if i % 2 == 0 else .45)) for i in range(10)]
        d.polygon(pts, fill=col)
    elif kind == "web":
        d.ellipse((s * .2, s * .2, s * .8, s * .8), outline=col, width=w); d.line((s * .2, c, s * .8, c), fill=col, width=w)
        d.ellipse((s * .38, s * .2, s * .62, s * .8), outline=col, width=w)
    elif kind == "app":
        d.rounded_rectangle((s * .32, s * .18, s * .68, s * .82), s * .08, outline=col, width=w); d.line((s * .45, s * .72, s * .55, s * .72), fill=col, width=w)
    elif kind == "cal":
        d.rounded_rectangle((s * .22, s * .26, s * .78, s * .78), s * .06, outline=col, width=w); d.line((s * .22, s * .42, s * .78, s * .42), fill=col, width=w)
    elif kind == "pin":
        d.ellipse((s * .3, s * .18, s * .7, s * .58), fill=col); d.polygon([(s * .33, s * .48), (s * .67, s * .48), (c, s * .84)], fill=col)
        d.ellipse((s * .43, s * .31, s * .57, s * .45), fill=(20, 20, 22, 255))
    elif kind == "rocket":
        d.ellipse((s * .38, s * .16, s * .62, s * .7), fill=col); d.polygon([(s * .38, s * .55), (s * .26, s * .74), (s * .4, s * .66)], fill=col)
        d.polygon([(s * .62, s * .55), (s * .74, s * .74), (s * .6, s * .66)], fill=col)
    elif kind == "rupee":
        d.text((c, c), "₹", font=f3("semi", int(s * .62)), fill=col, anchor="mm")
    elif kind == "people":
        d.ellipse((s * .37, s * .2, s * .63, s * .46), fill=col); d.pieslice((s * .24, s * .5, s * .76, s * 1.0), 180, 360, fill=col)
    return im

@functools.lru_cache(maxsize=64)
def pill_sprite(label, icon, w=None, h=92):
    f = f3("med", 34); tw = int(f.getlength(label))
    w = w or tw + h + 56
    pad = 40; im = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 8, pad + w, pad + h + 8), h // 2, fill=(0, 0, 0, 55))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(14))); d = ImageDraw.Draw(im)
    d.rounded_rectangle((pad, pad, pad + w, pad + h), h // 2, fill=(252, 252, 251, 255), outline=(228, 228, 228, 255), width=2)
    ic = h - 26; d.ellipse((pad + 13, pad + 13, pad + 13 + ic, pad + 13 + ic), fill=INKC + (255,))
    im.alpha_composite(_glyph(icon, ic), (pad + 13, pad + 13))
    d.text((pad + h + 8, pad + h / 2), label, font=f, fill=INKC + (255,), anchor="lm")
    return im

def pill(cv, lt, label, icon, x, y, delay=0.0, out_at=None, w=None):
    """x,y = left/centre-y of the pill"""
    l = lt - delay
    if l < 0: return
    spr = pill_sprite(label, icon, w)
    k = ease_out_back(l / 0.4, 1.6); a = clamp(l / 0.15)
    if out_at is not None and lt > out_at - 0.05:
        q = ease_in_cubic((lt - out_at + 0.05) / 0.2); a *= 1 - q
    cv.paste(spr, x + spr.width / 2 - 40, y, scale=0.8 + 0.2 * k, alpha=a)

@functools.lru_cache(maxsize=32)
def notif_sprite(sender, msg, app="msg", w=900):
    h = 168; pad = 44
    im = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 10, pad + w, pad + h + 10), 40, fill=(0, 0, 0, 60))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(18))); d = ImageDraw.Draw(im)
    d.rounded_rectangle((pad, pad, pad + w, pad + h), 40, fill=(246, 246, 245, 250))
    col = (52, 199, 89) if app == "msg" else (30, 30, 32)
    d.rounded_rectangle((pad + 28, pad + 34, pad + 124, pad + 130), 24, fill=col + (255,))
    if app == "msg":
        d.ellipse((pad + 46, pad + 52, pad + 106, pad + 104), fill=(255, 255, 255, 255)); d.polygon([(pad + 54, pad + 96), (pad + 48, pad + 114), (pad + 70, pad + 102)], fill=(255, 255, 255, 255))
    else:
        d.text((pad + 76, pad + 82), "₹", font=f3("semi", 62), fill=(255, 255, 255, 255), anchor="mm")
    d.text((pad + 152, pad + 56), sender, font=f3("uib", 36), fill=INKC + (255,), anchor="lm")
    d.text((w + pad - 34, pad + 56), "now", font=f3("ui", 28), fill=(140, 140, 140, 255), anchor="rm")
    d.text((pad + 152, pad + 108), msg, font=f3("ui", 32), fill=(55, 55, 58, 255), anchor="lm")
    return im

def notification(cv, lt, sender, msg, label, x, y, delay=0.0, out_at=None, app="msg", label_align="L"):
    l = lt - delay
    if l < 0: return
    spr = notif_sprite(sender, msg, app)
    k = ease_out_cubic(l / 0.35); a = clamp(l / 0.15)
    if out_at is not None and lt > out_at - 0.05:
        q = ease_in_cubic((lt - out_at + 0.05) / 0.2); a *= 1 - q
    cv.paste(spr, x, y - (1 - k) * 70, scale=0.92 + 0.08 * k, alpha=a)
    if label:
        s = word_sprite(label, "hero", 64, tracking=-0.03); g, al, _ = reveal(s, l - 0.3, 0.18)
        if g is not None:
            lx = x - 450 + 20 if label_align == "L" else x + 450 - (s.width - 48) - 20
            paste_tl(cv, g, lx, y + 112, al * a)

# ----------------------------------------------------------------------------- perspective grid floor
def grid_floor(cv, lt, cx, y0, w=1300, depth=330, n_h=7, n_v=13, out_at=None, col=(40, 40, 42)):
    if lt < 0: return
    a = clamp(lt / 0.3)
    if out_at is not None and lt > out_at - 0.05: a *= 1 - ease_in_cubic((lt - out_at + 0.05) / 0.25)
    if a <= 0: return
    q = ease_out_cubic(lt / 0.9)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    vx, vy = cx, y0 - depth * 1.6           # vanishing point
    for j in range(n_v):                     # converging lines
        xb = cx - w / 2 + w * j / (n_v - 1)
        x1 = xb + (vx - xb) * (depth / (y0 + depth - vy))
        yb = y0 + depth
        xe, ye = xb + (x1 - xb) * q, yb + (y0 - yb) * q
        d.line((xb, yb, xe, ye), fill=col + (int(150 * a),), width=2)
    for i in range(n_h):                     # horizontals (perspective spaced)
        k = (i / (n_h - 1)) ** 1.8; yy = y0 + depth * k
        if (1 - k) > q * 1.05: continue
        half = (w / 2) * ((yy - vy) / (y0 + depth - vy))
        d.line((cx - half, yy, cx + half, yy), fill=col + (int(150 * a),), width=2)
    # fade the far edge
    fade = np.ones((H, W), np.float32)
    ys = np.arange(H)[:, None]
    fade = np.clip((ys - y0 + 10) / (depth * 0.7), 0, 1) * np.clip(1 - np.abs(np.arange(W)[None, :] - cx) / (w * 0.55), 0, 1) ** 0.6
    arr = np.asarray(layer).copy(); arr[..., 3] = (arr[..., 3] * fade).astype(np.uint8)
    cv.im.alpha_composite(Image.fromarray(arr))

def fullscreen_broll(img, bgr, k=1.0, zoom=1.0, dark=0.0):
    """replace frame with a full-bleed b-roll (crossfade k)"""
    fr = crop_fill(bgr, int(W * zoom), int(H * zoom))
    if zoom != 1.0:
        y0 = (fr.shape[0] - H) // 2; x0 = (fr.shape[1] - W) // 2; fr = fr[y0:y0 + H, x0:x0 + W]
    f = fr.astype(np.float32)
    g = f.mean(2, keepdims=True); f = g + (f - g) * 0.82          # slightly muted to sit with the studio look
    f = f * (1 - dark)
    return img * (1 - k) + f * k
