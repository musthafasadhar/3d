"""v4 — production pass.
Heavy Montserrat captions (Pinterest-reference weight) in a soft brand-green gradient with depth,
clean studio set (stable matte, real desk & laptop), floating b-roll cards, Mila / Omax logo moments,
per-word sound design. All cue times are SOURCE seconds.
Run: python3 edit4.py [--stills t1,t2] [--chunk a b out.mp4] [--audio]
"""
import sys, os, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, math
from PIL import Image, ImageDraw, ImageFilter
from engine import W, H, FPS, D, Canvas, grain, clamp, ease_out_cubic, ease_in_cubic, ease_in_out, ease_out_back, reframe
from edit3 import CLIPS, TL, O, framing_at, FRAMING
from style3 import crop_fill, rr_mask, _glyph
from type4 import *
from studio4 import Studio, PLATE
import audio as A
import soundfile as sf

SRC = f"{D}/src.mp4"

# ------------------------------------------------------------------ captions
class Cap:
    def __init__(self, t_in, t_out, hero, t_hero, pre=(), post=(), size=180, count=None, strike=None, cycle=None):
        self.t_in, self.t_out, self.hero, self.t_hero = t_in, t_out, hero, t_hero
        self.pre, self.post, self.size, self.count, self.strike, self.cycle = list(pre), list(post), size, count, strike, cycle

CAPS = [
    Cap(0.00, 2.28, "talent", 0.94, pre=[("in Rayalaseema,", 0.16)], post=[("is never missing", 1.66)], size=200),
    Cap(2.32, 4.52, "idea", 3.64, pre=[("but when a business", 2.82)], post=[("comes up...", 3.88)], size=210),
    Cap(4.55, 7.46, "support?", 6.44, pre=[("to execute it,", 4.76), ("how many get", 5.72)]),
    Cap(7.69, 8.95, "money", 8.12, pre=[("at home, we can't ask for", 7.76)]),
    Cap(8.98, 10.62, "no team", 10.12, pre=[("no one to work with,", 8.98)]),
    Cap(10.80, 12.40, "no tech", 10.88, post=[("no idea where to start", 11.42)]),
    Cap(12.44, 15.36, "ideas", 13.36, pre=[("that's why", 12.58)], post=[("stay just ideas", 13.94)], strike=14.80),
    Cap(15.74, 18.22, "sunday", 16.34, pre=[("that's why this", 16.14)], post=[("for aspiring founders", 16.70)], size=200),
    Cap(18.24, 19.98, "meetup", 18.94, pre=[("a special", 18.32)], post=[("is happening", 19.30)]),
    Cap(20.00, 21.70, "hi!", 20.12, post=[("this is us", 20.36)], size=150),
    Cap(21.80, 24.62, "2 years", 22.44, pre=[("for the past", 21.82)], post=[("at Mila Innovations", 23.76)]),
    Cap(24.62, 26.48, "33", 25.20, pre=[("we've completed", 24.66)], post=[("projects", 25.32)], size=230, count=33),
    Cap(26.86, 29.00, "omax media", 27.54, pre=[("and now we've started", 27.22)]),
    Cap(29.04, 32.58, "top brands", 31.44, pre=[("partnering with", 29.06)]),
    Cap(32.60, 34.82, "7 clients", 32.66, pre=[("serving", 32.62)], post=[("and counting", 33.92)], count=7),
    Cap(35.34, 36.55, "founders", 35.84, pre=[("selected", 35.38)], post=[("get support in", 36.38)]),
    Cap(36.56, 40.20, "research", 36.60, pre=[("we help with", 36.56)],
        cycle=[("research", 36.60), ("marketing", 37.32), ("branding", 38.00), ("websites", 38.88), ("apps", 39.50)]),
    Cap(40.24, 42.94, "full support", 42.00, pre=[("and more, with our team's", 41.46)]),
    Cap(43.12, 46.74, "& leave", 45.38, pre=[("we don't just listen,", 44.10), ("suggest", 44.36)], post=[("that's not us", 46.40)], strike=46.38),
    Cap(46.96, 50.06, "with you", 48.06, pre=[("your business,", 47.14)], post=[("we build it", 48.62)]),
    Cap(50.42, 53.56, "selected", 50.80, post=[("startups & businesses", 51.38)]),
    Cap(53.67, 55.36, "first revenue", 54.38, pre=[("until your", 53.90)]),
    Cap(55.40, 57.62, "₹0", 56.24, pre=[("we charge", 55.72)], post=[("not even a rupee", 56.82)], size=250),
    Cap(57.78, 60.00, "commitment", 58.86, pre=[("bring your idea &", 57.88)], post=[("that's all", 59.58)]),
    Cap(60.58, 63.46, "market", 61.94, pre=[("let's run your brand", 60.72), ("in the", 61.70)], post=[("together", 62.62)]),
    Cap(63.58, 64.98, "together", 64.32, pre=[("let's build", 63.62)], size=200),
]

# ------------------------------------------------------------------ b-roll cards (src_in, src_out, clip, clip_start)
CARDS = [
    (1.30, 2.28, "23006", 3.0),
    (4.70, 6.36, "101543", 1.0),
    (8.98, 10.56, "101541", 2.0),
    (10.86, 12.38, "1728", 3.0),
    (18.30, 19.96, "48712", 4.0),
    (29.10, 31.36, "46755", 1.3),
    (41.40, 42.92, "33426", 2.0),
    (50.80, 53.50, "21225", 1.0),
    (53.74, 55.32, "21629", 2.0),
    (60.62, 62.40, "42666", 1.0),
]
CW, CH, CCY = 940, 1100, 1160
class BClip:
    def __init__(self, cid, start):
        p = f"{D}/broll2/{cid}.mp4"
        self.cap = cv2.VideoCapture(p); self.fps = self.cap.get(cv2.CAP_PROP_FPS) or 30
        self.n = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT)); self.start = start; self.idx = -1; self.frame = None
    def at(self, lt):
        want = min(int((self.start + max(lt, 0)) * self.fps), self.n - 2)
        if self.frame is None or want < self.idx or want - self.idx > 30:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, want); ok, f = self.cap.read(); self.idx = want
            if ok: self.frame = f
        while self.idx < want:
            ok, f = self.cap.read(); self.idx += 1
            if ok: self.frame = f
        return self.frame
_bc = {}
def bclip(cid, start):
    k = (cid, start)
    if k not in _bc: _bc[k] = BClip(cid, start)
    return _bc[k]

def broll_grade(bgr):
    f = bgr.astype(np.float32)
    g = f.mean(2, keepdims=True); f = g + (f - g) * 0.88
    f = f * np.array([0.97, 1.0, 1.03], np.float32)
    f = 18 + f * 0.93                                      # soft, lifted blacks to sit on the light set
    return np.clip(f, 0, 255).astype(np.uint8)

_card_shadow = {}
def card_shadow(w, h):
    k = (w, h)
    if k not in _card_shadow:
        pad = 90; im = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
        ImageDraw.Draw(im).rounded_rectangle((pad, pad + 26, pad + w, pad + h + 26), 56, fill=SHADOW + (95,))
        _card_shadow[k] = im.filter(ImageFilter.GaussianBlur(34))
    return _card_shadow[k]

def card_state(to):
    """returns (k_in 0..1, card, lt) for the active card"""
    for c in CARDS:
        a0, a1 = O(c[0]), O(c[1])
        if a0 - 0.01 <= to <= a1 + 0.30:
            kin = ease_out_cubic((to - a0) / 0.32); kout = ease_in_cubic((to - a1) / 0.26) if to > a1 else 0.0
            return kin, kout, c, to - a0
    return None

def draw_card(cv, to, st):
    kin, kout, c, lt = st
    fr = bclip(c[2], c[3]).at(lt)
    z = 1.0 + 0.06 * clamp(lt / 2.5)                          # slow push inside the card
    inner = crop_fill(broll_grade(fr), int(CW * z), int(CH * z))
    y0 = (inner.shape[0] - CH) // 2; x0 = (inner.shape[1] - CW) // 2; inner = inner[y0:y0 + CH, x0:x0 + CW]
    img = Image.fromarray(np.dstack([cv2.cvtColor(inner, cv2.COLOR_BGR2RGB), rr_mask(CW, CH, 56)]))
    # thin light border for a glassy edge
    ImageDraw.Draw(img).rounded_rectangle((1, 1, CW - 2, CH - 2), 56, outline=(255, 255, 255, 120), width=3)
    sc = (0.86 + 0.14 * ease_out_back(clamp((to - O(c[0])) / 0.42), 1.5)) * (1 - 0.06 * kout)
    a = clamp(kin * 1.4) * (1 - kout)
    yy = CCY + (1 - kin) * 260 - kout * 120
    cv.paste(card_shadow(CW, CH), 540, yy, scale=sc, alpha=a)
    cv.paste(img, 540, yy, scale=sc, alpha=a)

# ------------------------------------------------------------------ logos
LOGO = {"mila": Image.open(f"{D}/logos/mila_card.png").convert("RGBA"), "omax": Image.open(f"{D}/logos/omax_badge.png").convert("RGBA")}
LOGOS = [("mila", 23.70, 26.46, 190, 660, 250), ("omax", 27.36, 29.02, 190, 660, 250)]
_lshadow = {}
def logo_shadow(name, w, h, circle):
    k = (name, w, h)
    if k not in _lshadow:
        pad = 70; im = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        box = (pad, pad + 22, pad + w, pad + h + 22)
        (d.ellipse(box, fill=SHADOW + (110,)) if circle else d.rounded_rectangle(box, 60, fill=SHADOW + (110,)))
        _lshadow[k] = im.filter(ImageFilter.GaussianBlur(26))
    return _lshadow[k]

def persp_y(img, ang):
    """rotate a sprite around its vertical axis (simple perspective), ang in degrees"""
    if abs(ang) < 0.5: return img
    w, h = img.size; c = math.cos(math.radians(ang)); s = math.sin(math.radians(ang))
    nw = max(2, int(w * abs(c))); d = 0.22 * s
    src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    l, r = (w - nw) / 2, (w + nw) / 2
    dst = np.float32([[l, h * d], [r, -h * d], [r, h + h * d], [l, h - h * d]]) if s > 0 else \
          np.float32([[l, h * d], [r, -h * d], [r, h + h * d], [l, h - h * d]])
    dst[:, 1] = np.clip(dst[:, 1], -h * 0.3, h * 1.3) + h * 0.15
    M = cv2.getPerspectiveTransform(src, dst)
    arr = cv2.warpPerspective(np.asarray(img), M, (w, int(h * 1.3)), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    return Image.fromarray(arr, "RGBA")

def draw_logo(cv, to, name, ti, tt, cx, cy, size):
    a0, a1 = O(ti), O(tt); lt = to - a0
    if lt < 0 or to > a1 + 0.3: return
    src = LOGO[name]; s = size / max(src.size)
    k = ease_out_back(clamp(lt / 0.55), 1.7); kout = ease_in_cubic((to - a1) / 0.28) if to > a1 else 0
    ang = (1 - ease_out_cubic(clamp(lt / 0.6))) * 75
    img = src.resize((int(src.width * s), int(src.height * s)), Image.LANCZOS)
    # glossy sweep once it lands
    q = (lt - 0.45) / 0.55
    if 0 < q < 1: img = sweep(img, q)
    img = persp_y(img, ang)
    sc = (0.55 + 0.45 * k) * (1 - 0.25 * kout); a = clamp(lt / 0.18) * (1 - kout)
    fy = cy + math.sin(lt * 2.2) * 6 - kout * 40
    cv.paste(logo_shadow(name, int(src.width * s), int(src.height * s), name == "omax"), cx, fy, scale=sc, alpha=a * clamp((lt - 0.15) / 0.3))
    cv.paste(img, cx, fy, scale=sc, alpha=a)

# ------------------------------------------------------------------ pills (services)
_pills = {}
def pill_sprite4(label, icon, w=430, h=104):
    k = (label, icon, w)
    if k in _pills: return _pills[k]
    pad = 50; im = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 12, pad + w, pad + h + 12), h // 2, fill=SHADOW + (70,))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(16))); d = ImageDraw.Draw(im)
    d.rounded_rectangle((pad, pad, pad + w, pad + h), h // 2, fill=(253, 253, 251, 255), outline=(225, 232, 228, 255), width=2)
    ic = h - 28
    circ = Image.new("RGBA", (ic, ic), (0, 0, 0, 0)); cd = ImageDraw.Draw(circ)
    for i in range(ic):   # gradient dot
        t = i / ic; col = tuple(int(v) for v in (G_TOP * (1 - t) + G_BOT * t))
        cd.line((0, i, ic, i), fill=col + (255,))
    m = Image.new("L", (ic * 4, ic * 4), 0); ImageDraw.Draw(m).ellipse((0, 0, ic * 4 - 1, ic * 4 - 1), fill=255)
    circ.putalpha(m.resize((ic, ic), Image.LANCZOS)); circ.alpha_composite(_glyph(icon, ic))
    im.alpha_composite(circ, (pad + 14, pad + 14))
    d.text((pad + h + 10, pad + h / 2), label, font=fnt("bold", 38), fill=SUPPORT + (255,), anchor="lm")
    _pills[k] = im; return im

SERVICES = [("Research", "search", 36.60), ("Marketing", "mega", 37.32), ("Branding", "star", 38.00), ("Websites", "web", 38.88), ("Apps", "app", 39.50)]
def draw_services(cv, to):
    a0, a1 = O(36.56), O(40.20)
    if to < a0 or to > a1 + 0.3: return
    kout = ease_in_cubic((to - a1) / 0.25) if to > a1 else 0
    for i, (lab, ic, t) in enumerate(SERVICES):
        l = to - O(t)
        if l < 0: continue
        spr = pill_sprite4(lab, ic)
        col, row = i % 2, i // 2
        x = 290 + col * 500 if i < 4 else 540; y = 1420 + row * 128
        k = ease_out_back(clamp(l / 0.4), 1.8)
        cv.paste(spr, x, y + (1 - ease_out_cubic(clamp(l / 0.3))) * 40, scale=(0.7 + 0.3 * k) * (1 - 0.1 * kout), alpha=clamp(l / 0.12) * (1 - kout))

# ------------------------------------------------------------------ caption renderer
PRE_Y, HERO_Y, POST_Y = 186, 300, 420
def word_row(cv, items, y, to, size=56, on_broll=False):
    sprs = [small_sprite(t, size) for t, _ in items]
    gap = size * 0.32
    total = sum(glyph_w(s) for s in sprs) + gap * (len(sprs) - 1)
    fit = min(1.0, 980 / max(total, 1)); x = 540 - total * fit / 2
    for s, (_, tw) in zip(sprs, items):
        l = to - O(tw); gw = glyph_w(s) * fit
        if l >= 0:
            k = ease_out_cubic(clamp(l / 0.2))
            cv.paste(s, x + gw / 2, y + (1 - k) * 18, scale=fit * (0.94 + 0.06 * k), alpha=k)
        x += gw + gap * fit

def draw_caption(cb, cf, to, c, behind_ok):
    a0, a1 = O(c.t_in), O(c.t_out)
    if to < a0 - 0.02 or to > a1 + 0.14: return
    kout = ease_in_cubic((to - a1) / 0.14) if to > a1 else 0.0
    # hero (behind the speaker when on the studio shot)
    txt, th = c.hero, c.t_hero
    if c.cycle:
        for w_, t_ in c.cycle:
            if to >= O(t_): txt, th = w_, t_
    lt = to - O(th)
    if lt >= 0:
        if c.count:
            n = int(round(c.count * ease_out_cubic(clamp(lt / 0.75)))); txt = txt.replace(str(c.count), str(n))
        spr = hero_sprite(txt, c.size)
        fit = min(1.0, 960 / glyph_w(spr))
        k = ease_out_back(clamp(lt / 0.32), 2.0)
        sc = fit * (0.5 + 0.5 * k) * (1 - 0.06 * kout)
        q = (lt - 0.3) / 0.55
        if 0 < q < 1: spr = sweep(spr, q)
        al = clamp(lt / 0.1) * (1 - kout)
        fy = HERO_Y + (c.size - 180) * 0.25 + math.sin(lt * 2.0) * 3
        if lt < 0.12: spr = spr.filter(ImageFilter.GaussianBlur(6 * (1 - lt / 0.12)))
        (cb if behind_ok else cf).paste(spr, 540, fy, scale=sc, alpha=al)
        if c.strike is not None and to > O(c.strike):
            qq = ease_out_cubic(clamp((to - O(c.strike)) / 0.28)); gw = glyph_w(spr) * fit
            d = cf.draw(); x0 = 540 - gw / 2 - 16
            d.line((x0, fy + 10, x0 + (gw + 32) * qq, fy - 4), fill=(14, 70, 52, int(235 * (1 - kout))), width=15)
    if kout < 1:
        tmp = Canvas() if kout > 0 else cf
        if c.pre: word_row(tmp, c.pre, PRE_Y + (0 if lt >= 0 else 0), to)
        if c.post: word_row(tmp, c.post, POST_Y + (c.size - 180) * 0.5, to)
        if kout > 0:
            a = np.asarray(tmp.im).copy(); a[..., 3] = (a[..., 3] * (1 - kout)).astype(np.uint8); cf.im.alpha_composite(Image.fromarray(a))

# ------------------------------------------------------------------ end card
def end_card(cv, lt):
    if lt < 0: return
    def hero(txt, y, t, size=170):
        l = lt - t
        if l < 0: return
        s = hero_sprite(txt, size); k = ease_out_back(clamp(l / 0.32), 2.0)
        q = (l - 0.3) / 0.55
        if 0 < q < 1: s = sweep(s, q)
        cv.paste(s, 540, y, scale=min(1, 960 / glyph_w(s)) * (0.5 + 0.5 * k), alpha=clamp(l / 0.1))
    def small(txt, y, t, size=54):
        l = lt - t
        if l < 0: return
        k = ease_out_cubic(clamp(l / 0.2)); s = small_sprite(txt, size); cv.paste(s, 540, y + (1 - k) * 16, alpha=k)
    small("this time, only", 420, 0.0)
    hero("10 founders", 545, 0.15, 190)
    small("for our first cohort", 670, 0.5)
    for i in range(10):
        l = lt - 0.75 - i * 0.07
        if l < 0: continue
        k = ease_out_back(clamp(l / 0.4), 2.2); x = 540 + (i - 4.5) * 86; r = 27 * k
        d = cv.draw(); t = i / 9
        col = tuple(int(v) for v in (G_TOP * (1 - t) + G_MID * t))
        d.ellipse((x - r, 785 - r, x + r, 785 + r), fill=col + (255,))
    for i, (lab, ic) in enumerate([("Sunday meetup", "cal"), ("Rayalaseema", "pin")]):
        l = lt - 1.4 - i * 0.15
        if l < 0: continue
        spr = pill_sprite4(lab, ic, w=440); k = ease_out_back(clamp(l / 0.4), 1.8)
        cv.paste(spr, 300 + i * 480, 920, scale=0.7 + 0.3 * k, alpha=clamp(l / 0.12))
    l = lt - 1.9
    if l >= 0:
        k = ease_out_back(clamp(l / 0.45), 1.6); a = clamp(l / 0.15)
        f = fnt("bold", 48); txt = "DM “FOUNDER” to apply"; tw = int(f.getlength(txt)); w, h = tw + 130, 124
        im = Image.new("RGBA", (w + 100, h + 100), (0, 0, 0, 0))
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((50, 66, 50 + w, 66 + h), h // 2, fill=SHADOW + (110,))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(18)))
        gr = Image.new("RGBA", (w, h)); gd = ImageDraw.Draw(gr)
        for x in range(w):
            t = x / w; col = tuple(int(v) for v in (G_MID * (1 - t) + G_BOT * t)); gd.line((x, 0, x, h), fill=col + (255,))
        m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=255); gr.putalpha(m)
        im.alpha_composite(gr, (50, 50)); ImageDraw.Draw(im).text((50 + w / 2, 50 + h / 2), txt, font=f, fill=(255, 255, 255, 255), anchor="mm")
        if 0 < (l - 0.5) / 0.6 < 1: im = sweep(im, (l - 0.5) / 0.6)
        cv.paste(im, 540, 1100, scale=0.85 + 0.15 * k, alpha=a)
    small("everyone's welcome at the meetup", 1235, 2.3, 44)
    # logos footer
    l = lt - 2.5
    if l >= 0:
        k = ease_out_back(clamp(l / 0.45), 1.6); a = clamp(l / 0.2)
        small("presented by", 1430, 2.5, 40)
        for name, x, sz in (("mila", 380, 250), ("omax", 700, 230)):
            src = LOGO[name]; s = sz / max(src.size); img = src.resize((int(src.width * s), int(src.height * s)), Image.LANCZOS)
            cv.paste(logo_shadow(name, img.width, img.height, name == "omax"), x, 1600, scale=0.7 + 0.3 * k, alpha=a)
            cv.paste(img, x, 1600, scale=0.7 + 0.3 * k, alpha=a)

# ------------------------------------------------------------------ render
def render(path, t_from=0.0, t_to=None, stills=None):
    t_to = TL.dur if t_to is None else t_to
    cap = cv2.VideoCapture(SRC); sfps = cap.get(cv2.CAP_PROP_FPS); cur_idx = -1; cur = None
    frames = [round(t * FPS) for t in stills] if stills else range(int(round(t_from * FPS)), int(round(t_to * FPS)))
    ff = None
    if not stills:
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    st = Studio(); last_key = None; last_body = None
    # warm-up: prime the temporal filters with the frames just before the chunk
    for n, i in enumerate(frames):
        to = i / FPS; tail = to >= TL.body
        ts, ci = TL.src(min(to, TL.body - 1e-3))
        key = (ci, framing_at(ts)[1:])
        if key != last_key or stills: st.reset(); last_key = key
        if not tail or last_body is None:
            want = int(round(ts * sfps))
            if stills or want < cur_idx or want - cur_idx > 60:
                cap.set(cv2.CAP_PROP_POS_FRAMES, max(want - (2 if stills else 0), 0)); cur_idx = max(want - (2 if stills else 0), 0) - 1
            while cur_idx < want:
                ok, f = cap.read(); cur_idx += 1
                if ok: cur = f
                if stills and cur_idx < want: st(reframe(cur, *framing_at(ts)))
            img, wall, pm = st(reframe(cur, *framing_at(ts)))
            if tail: last_body = (img, wall)
        else:
            img, wall = last_body
        cb, cf = Canvas(), Canvas()
        if tail:
            q = ease_out_cubic((to - TL.body) / 0.6)
            img = cv2.GaussianBlur(img, (0, 0), 0.5 + 34 * q)
            img = img * (1 - q) + (img * 0.18 + PLATE * 0.82) * q
            ce = Canvas(); end_card(ce, to - TL.body - 0.3); img = ce.over(img)
        else:
            cs = card_state(to)
            if cs is not None:          # depth: soften the set behind the floating card
                kin, kout, *_ = cs; b = kin * (1 - kout)
                if b > 0.01:
                    img = cv2.GaussianBlur(img, (0, 0), 0.5 + 16 * b); img = img * (1 - 0.18 * b) + PLATE * 0.18 * b
            behind_ok = cs is None or (cs[0] * (1 - cs[1])) < 0.05
            for c in CAPS: draw_caption(cb, cf, to, c, behind_ok)
            img = cb.over(img, under_mask=wall)
            ck = Canvas()
            if cs is not None: draw_card(ck, to, cs)
            for lg in LOGOS: draw_logo(ck, to, *lg)
            draw_services(ck, to)
            img = ck.over(img)
            img = cf.over(img)
        img = img + grain(i) * 2.2
        out = np.clip(img, 0, 255).astype(np.uint8)
        if stills: cv2.imwrite(f"{path}_{to:06.2f}.jpg", out[::2, ::2])
        else: ff.stdin.write(out.tobytes())
        if n % 120 == 0: print(f"{os.path.basename(path)} frame {i} t={to:.2f}", flush=True)
    if ff: ff.stdin.close(); ff.wait()

# ------------------------------------------------------------------ sound design
def _env(n, a, d): t = np.arange(n) / A.SR; return np.clip(t / a, 0, 1) * np.exp(-t / d)
def st2(y): return np.stack([y, y], 1).astype(np.float32)
def sfx_pop():                       # soft bubbly pop for small words
    n = int(0.09 * A.SR); t = np.arange(n) / A.SR
    f = 1400 * np.exp(-t / 0.018) + 380
    y = np.sin(2 * np.pi * np.cumsum(f) / A.SR) * _env(n, 0.001, 0.025)
    return st2(y * 0.55)
def sfx_hit():                       # whoosh-in + punchy thock for hero words
    rng = np.random.default_rng(1); n1 = int(0.16 * A.SR)
    w = rng.normal(0, 1, n1); from scipy.signal import butter, sosfilt
    w = sosfilt(butter(2, [700, 5000], "band", fs=A.SR, output="sos"), w) * np.linspace(0, 1, n1) ** 2.2 * 0.5
    n2 = int(0.22 * A.SR); t = np.arange(n2) / A.SR
    f = 170 * np.exp(-t / 0.05) + 55
    body = np.sin(2 * np.pi * np.cumsum(f) / A.SR) * _env(n2, 0.001, 0.07)
    click = rng.normal(0, 1, n2) * _env(n2, 0.0005, 0.004) * 0.6
    return st2(np.concatenate([w, body * 0.95 + click]))
def sfx_swoosh(d=0.42):
    rng = np.random.default_rng(2); n = int(d * A.SR); from scipy.signal import butter, sosfilt
    y = rng.normal(0, 1, n); out = np.zeros(n)
    for i in range(0, n, 512):
        fc = 400 + 3200 * math.sin(math.pi * i / n)
        seg = y[i:i + 512]; out[i:i + 512] = sosfilt(butter(2, [fc * 0.6, min(fc * 1.6, 20000)], "band", fs=A.SR, output="sos"), seg)
    return st2(out * np.sin(np.linspace(0, math.pi, n)) ** 1.5 * 0.7)
def sfx_chime():
    n = int(0.9 * A.SR); t = np.arange(n) / A.SR
    y = sum(np.sin(2 * np.pi * f * t) * np.exp(-t / dcy) * g for f, dcy, g in ((1046, 0.5, 0.5), (1568, 0.4, 0.35), (2093, 0.25, 0.25), (3136, 0.15, 0.12)))
    return st2(y * 0.45 * np.clip(t / 0.004, 0, 1))
def sfx_tick():
    n = int(0.03 * A.SR); t = np.arange(n) / A.SR
    return st2(np.sin(2 * np.pi * 3200 * t) * np.exp(-t / 0.005) * 0.5)
def sfx(name): return A.load(f"{D}/sfx/{name}.wav")

def build_audio(path):
    dur = TL.dur + 0.3; n = int(dur * A.SR); t = np.arange(n) / A.SR
    src = A.load(SRC)
    vox = A.voice_chain(A.cut_dialogue(src, CLIPS)); vox = vox / (np.abs(vox).max() + 1e-9) * 0.7
    vbus = np.zeros((n, 2), np.float32); vbus[:len(vox)] = vox[:n]
    mus = A.load(f"{D}/music/Inspired.mp3"); off = 2.0
    m = mus[int(off * A.SR):int(off * A.SR) + n]; m = np.pad(m, ((0, n - len(m)), (0, 0)))
    level = np.full(n, -20.0); level = np.where(t >= TL.body - 0.1, -12.5, level)
    k = int(0.5 * A.SR); level = np.convolve(np.pad(level, (k, k), mode="edge"), np.ones(k) / k, "same")[k:-k]
    fade = np.clip((dur - 0.3 - t) / 1.6, 0, 1) * np.clip(t / 0.2, 0, 1)
    m = m * A.db(level)[:, None] * A.duck_curve(vbus, -7)[:, None] * fade[:, None]
    fx = np.zeros((n, 2), np.float32)
    POP, HIT, SW, CH, TK = sfx_pop(), sfx_hit(), sfx_swoosh(), sfx_chime(), sfx_tick()
    SWIPE, IMPACT, RISER = sfx("swipe"), sfx("impact"), sfx("riser")
    hit_pre = 0.16
    for c in CAPS:
        for _, tw in c.pre + c.post: A.place(fx, POP, O(tw), -15)
        heroes = c.cycle if c.cycle else [(c.hero, c.t_hero)]
        for _, th in heroes: A.place(fx, HIT, O(th) - hit_pre, -10)
        if c.count:
            for j in range(10): A.place(fx, TK, O(c.t_hero) + j * 0.07, -17)
        if c.strike is not None: A.place(fx, SWIPE, O(c.strike), -12)
    for c in CARDS:
        A.place(fx, SW, O(c[0]) - 0.12, -14); A.place(fx, SW * 0.6, O(c[1]) - 0.05, -18)
    for name, ti, *_ in LOGOS:
        A.place(fx, SW, O(ti) - 0.1, -14); A.place(fx, CH, O(ti) + 0.35, -11)
    for lab, ic, tt in SERVICES: A.place(fx, POP, O(tt) + 0.02, -13)
    A.place(fx, RISER, O(16.34) - 1.5, -20); A.place(fx, IMPACT, O(16.34), -15); A.place(fx, IMPACT, O(56.24), -15)
    # end card
    e = TL.body + 0.3
    A.place(fx, SW, TL.body - 0.1, -13); A.place(fx, HIT, e + 0.15 - hit_pre, -9)
    for _, tt in ((0, 0.0), (0, 0.5)): A.place(fx, POP, e + tt, -15)
    for i in range(10): A.place(fx, POP, e + 0.75 + i * 0.07, -18)
    for i in range(2): A.place(fx, POP, e + 1.4 + i * 0.15, -14)
    A.place(fx, HIT, e + 1.9 - hit_pre, -11); A.place(fx, CH, e + 2.5, -12)
    mix = vbus + m + fx
    tmp = path + ".raw.wav"; sf.write(tmp, np.clip(mix, -1, 1), A.SR); A.loudnorm_file(tmp, path, -14); os.remove(tmp)

if __name__ == "__main__":
    os.makedirs(f"{D}/render4", exist_ok=True)
    print(f"body {TL.body:.2f}s total {TL.dur:.2f}s")
    if "--stills" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--stills") + 1].split(",")]
        render(f"{D}/render4/st", stills=ts); sys.exit()
    if "--chunk" in sys.argv:
        i = sys.argv.index("--chunk"); render(sys.argv[i + 3], float(sys.argv[i + 1]), float(sys.argv[i + 2])); sys.exit()
    if "--audio" in sys.argv:
        build_audio(f"{D}/render4/mix.wav"); sys.exit()
