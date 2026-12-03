"""v6 full-screen 3D motion-graphics b-roll scenes. Cue times are SOURCE seconds; O() maps to output."""
import math, functools
import numpy as np, cv2
from PIL import Image, ImageFilter
from engine import W, H, D, clamp, ease_out_cubic, ease_in_cubic, ease_out_back, ease_in_out, Canvas
from edit3 import O
from mg6 import *

LOGO = {"mila": Image.open(f"{D}/logos/mila_card.png").convert("RGBA"), "omax": Image.open(f"{D}/logos/omax_badge.png").convert("RGBA")}
CL = {"arise": f"{D}/clients/arise.jpg", "dandapani": f"{D}/clients/dandapani.jpg"}

def logo_sprite(name, size):
    src = LOGO[name]; s = size / max(src.size)
    img = src.resize((int(src.width * s), int(src.height * s)), Image.LANCZOS)
    pad = 60; out = Image.new("RGBA", (img.width + 2 * pad, img.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", out.size, WARM_SH + (0,)); a = Image.new("L", out.size, 0); a.paste(img.getchannel("A"), (pad + 8, pad + 24))
    sh.putalpha(a.filter(ImageFilter.GaussianBlur(22)).point(lambda v: int(v * 0.45))); out.alpha_composite(sh)
    # thickness for a physical card / coin
    dark = Image.new("RGBA", img.size, (14, 40, 30, 255)); dark.putalpha(img.getchannel("A"))
    for i in range(10, 0, -1): out.alpha_composite(dark, (pad, pad + i))
    out.alpha_composite(img, (pad, pad)); return out

_yy, _xx = np.mgrid[0:900, 0:900]
GLOW = Image.fromarray(np.dstack([np.full((900, 900), 255), np.full((900, 900), 236), np.full((900, 900), 150),
                                  np.exp(-((_xx - 450) ** 2 + (_yy - 450) ** 2) / (2 * 190.0 ** 2)) * 150]).astype(np.uint8), "RGBA")

def cue(to, ts): return to - O(ts)

class Scene:
    def __init__(self, t_in, t_out, fn, name):
        self.t_in, self.t_out, self.fn, self.name = t_in, t_out, fn, name
    def render(self, to):
        lt = to - O(self.t_in); dur = O(self.t_out) - O(self.t_in)
        cv = Canvas(); self.fn(cv, to, lt)
        img = cv.over(paper(lt))
        z = 1.0 + 0.035 * clamp(lt / max(dur, 0.1))                 # slow camera push
        M = cv2.getRotationMatrix2D((W / 2, H * 0.45), 0.3 * math.sin(lt * 0.8), z)
        return cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)

# ------------------------------------------------------------------ 1. idea
def sc_idea(cv, to, lt):
    for y, txt, sp in ((1090, "idea idea idea", -40), (1470, "idea idea idea", 40)):
        cv.paste(ghost(txt, 330), 540 + sp * lt - sp, y)
    Shard((1400, -300), (950, 150), 560, 0.0, 0.55, spin=(0.3, 0.6, 0.9)).draw(cv, lt)
    Shard((-400, 2200), (90, 1760), 680, 0.08, 0.6, spin=(0.2, -0.5, -0.7), blur=2).draw(cv, lt)
    put_serif(cv, "but when a business", 74, 540, 470, cue(to, 2.82))
    l = cue(to, 3.64)
    if l > 0:                                                         # glow behind the bulb once the idea lands
        cv.paste(GLOW, 540, 1180, alpha=clamp(l / 0.3))
    put_sprite(cv, tile("bulb", 340, "gold" if l > 0 else "green"), 540, 1180, cue(to, 3.05), dur=0.5)
    put_hero(cv, "idea", 300, 540, 690, l)
    put_serif(cv, "comes up...", 66, 540, 880, cue(to, 3.88), "itb")

# ------------------------------------------------------------------ 2. money / team / tech
ROWS = [("coin", "gold", "money", 8.12, 640), ("users", "dark", "team", 10.12, 1010), ("chip", "green", "tech", 10.88, 1380)]
def sc_lack(cv, to, lt):
    cv.paste(ghost("NO", 900, alpha=0.12), 560, 1050)
    Shard((1500, 900), (1060, 1180), 420, 0.0, 0.6, spin=(0.5, 0.3, 1.1)).draw(cv, lt)
    Shard((-300, -300), (40, 160), 380, 0.1, 0.6, spin=(-0.4, 0.6, -0.8), blur=2).draw(cv, lt)
    put_serif(cv, "at home, we can't ask for", 66, 540, 330, cue(to, 7.76))
    for kind, hue, word, t, y in ROWS:
        l = cue(to, t)
        put_sprite(cv, tile(kind, 240, hue), 250, y, l + 0.18, dur=0.45)
        put_hero(cv, word, 170, 680, y - 6, l, maxw=520)
        if l > 0.45:
            k = ease_out_back(clamp((l - 0.45) / 0.3), 2.4)
            cv.paste(seal("x", 120), 340, y - 85, scale=0.3 + 0.7 * k, alpha=clamp((l - 0.45) / 0.08), rot=-12 * (1 - k))
    put_serif(cv, "no one to work with", 50, 660, 1135, cue(to, 10.3))
    put_serif(cv, "no idea where to start", 50, 660, 1505, cue(to, 11.42))

# ------------------------------------------------------------------ 3. meetup
def sc_meet(cv, to, lt):
    cv.paste(ghost("meetup", 420, alpha=0.13), 540 - 30 * lt, 1500)
    Shard((-400, 600), (60, 420), 460, 0.0, 0.55, spin=(0.4, 0.8, 1.2)).draw(cv, lt)
    Shard((1500, 2100), (1020, 1720), 600, 0.05, 0.6, spin=(-0.3, 0.4, -1.0), blur=2).draw(cv, lt)
    put_serif(cv, "this Sunday, a special", 70, 540, 440, cue(to, 18.30))
    l = cue(to, 18.26)
    if l > 0:
        ang = 70 * (1 - ease_out_cubic(clamp(l / 0.6)))
        t = tilt(tile("calsun", 380, "green"), ry=ang, rx=6)
        cv.paste(t, 540, 1080 + math.sin(l * 2) * 6, scale=0.6 + 0.4 * ease_out_back(clamp(l / 0.5), 1.6), alpha=clamp(l / 0.1))
    put_hero(cv, "meetup", 225, 540, 640, cue(to, 18.94))
    put_serif(cv, "for aspiring founders of Rayalaseema", 54, 540, 1400, cue(to, 19.30), "itb")

# ------------------------------------------------------------------ 4. Mila: 2 years, 33 projects
def sc_mila(cv, to, lt):
    Shard((1500, -200), (1000, 210), 420, 0.0, 0.55, spin=(0.4, 0.5, 0.9)).draw(cv, lt)
    Shard((-300, 2000), (60, 1640), 520, 0.1, 0.6, spin=(-0.3, 0.6, -0.8), blur=2).draw(cv, lt)
    put_serif(cv, "for 2 years at", 66, 540, 300, cue(to, 23.70))
    l = cue(to, 23.72)
    if l > 0:
        ang = -65 * (1 - ease_out_cubic(clamp(l / 0.6)))
        sp = logo_sprite("mila", 520)
        q = (l - 0.5) / 0.6
        if 0 < q < 1: sp = sweep(sp, q, 0.35)
        sc = 1.0 - 0.28 * ease_in_out(clamp(cue(to, 25.05) / 0.4))
        cv.paste(tilt(sp, ry=ang, rx=8), 540, 720 - 150 * ease_in_out(clamp(cue(to, 25.05) / 0.4)) + math.sin(l * 2) * 5,
                 scale=sc * (0.6 + 0.4 * ease_out_back(clamp(l / 0.5), 1.5)), alpha=clamp(l / 0.1))
    l2 = cue(to, 25.20)
    if l2 > 0:
        n = max(1, int(round(33 * ease_out_cubic(clamp(l2 / 0.8)))))
        put_hero(cv, str(n), 380, 540, 1060, l2)
        put_serif(cv, "projects delivered", 64, 540, 1280, cue(to, 25.32), "itb")
        for i in range(33):                                          # 33 mini tiles assembling
            li = l2 - 0.05 - i * 0.022
            if li < 0: continue
            r_, c_ = divmod(i, 11); x = 540 + (c_ - 5) * 78; y = 1420 + r_ * 78
            k = ease_out_back(clamp(li / 0.3), 2.0)
            cv.paste(tile("check", 90, "green"), x, y, scale=0.62 * k, alpha=clamp(li / 0.08))

# ------------------------------------------------------------------ 5. Omax Media
def sc_omax(cv, to, lt):
    cv.paste(ghost("media media", 360, alpha=0.12), 540 + 30 * lt, 1560)
    Shard((-400, -200), (70, 230), 480, 0.0, 0.55, spin=(0.5, 0.4, 1.0)).draw(cv, lt)
    Shard((1500, 1900), (1010, 1500), 520, 0.1, 0.6, spin=(-0.4, 0.5, -0.9), blur=2).draw(cv, lt)
    put_serif(cv, "and now we've started", 70, 540, 380, cue(to, 27.10))
    l = cue(to, 26.90)
    if l > 0:
        spin = 540 * (1 - ease_out_cubic(clamp(l / 0.85)))               # coin flip
        ang = ((spin + 90) % 180) - 90
        sp = logo_sprite("omax", 470)
        q = (l - 0.8) / 0.6
        if 0 < q < 1: sp = sweep(sp, q, 0.35)
        cv.paste(tilt(sp, ry=ang * 0.95, rx=6), 540, 860 + math.sin(l * 2.2) * 6, scale=0.7 + 0.3 * ease_out_back(clamp(l / 0.5), 1.4), alpha=clamp(l / 0.1))
    put_hero(cv, "omax media", 190, 540, 1280, cue(to, 27.60))
    l3 = cue(to, 28.05)
    if l3 > 0:
        k = ease_out_back(clamp(l3 / 0.3), 2.4)
        cv.paste(seal("NEW", 170, "gold"), 800, 640, scale=0.3 + 0.7 * k, alpha=clamp(l3 / 0.08), rot=-14 + 8 * (1 - k))
    put_serif(cv, "just launched", 62, 540, 1440, cue(to, 28.20), "itb")

# ------------------------------------------------------------------ 6. clients wall
BACK = [  # (src, crop, x, y, scale, blur, t_in)  -> soft-focus channels behind (real pages only)
    ("arise", (0, 900, 1080, 2250), 120, 900, 0.50, 9, 31.30), ("dandapani", (0, 118, 1080, 1500), 960, 860, 0.50, 9, 31.36),
    ("dandapani", (0, 900, 1080, 2250), 70, 1480, 0.55, 8, 31.42), ("arise", (0, 118, 1080, 1500), 1010, 1460, 0.55, 8, 31.48),
    ("arise", (0, 300, 1080, 1800), 540, 760, 0.40, 11, 31.54), ("dandapani", (0, 600, 1080, 2100), 300, 1760, 0.45, 10, 31.60),
    ("arise", (0, 600, 1080, 2100), 800, 1780, 0.45, 10, 31.66),
]
def sc_clients(cv, to, lt):
    fo = clamp(cue(to, 32.45) / 0.2)
    if fo < 1:
        c2 = Canvas(); put_serif(c2, "partnering with brands like", 66, 540, 330, cue(to, 29.06))
        cv.paste(c2.im, 540, 960, alpha=1 - fo, blur=int(8 * fo))
    for src, crop, x, y, s, bl, t in BACK:
        l = cue(to, t)
        if l < 0: continue
        k = ease_out_cubic(clamp(l / 0.5)); dx = (x - 540) * 0.35 * (1 - k)
        sp = phone(CL[src], 470, crop, bl, 0.12)
        cv.paste(sp, x + dx - 14 * lt, y + 60 * (1 - k), scale=s, alpha=0.85 * clamp(l / 0.2))
    for key, t, x, y, ry in (("dandapani", 29.30, 760, 1230, -13), ("arise", 30.50, 320, 1270, 13)):
        l = cue(to, t)
        if l < 0: continue
        k = ease_out_cubic(clamp(l / 0.55))
        sp = tilt(phone(CL[key], 470), ry=ry + 35 * (1 - k), rx=5)
        bl = int(round(10 * (1 - clamp(l / 0.25))))
        cv.paste(sp, x, y + 700 * (1 - k) + math.sin(l * 1.8) * 6, scale=0.9, alpha=clamp(l / 0.08), blur=bl)
    l = cue(to, 32.66)
    if l > 0:
        n = max(1, int(round(7 * ease_out_cubic(clamp(l / 0.6)))))
        put_hero(cv, f"{n} clients", 210, 540, 330, l)
        put_serif(cv, "& counting", 60, 540, 490, cue(to, 33.92), "itb")

# ------------------------------------------------------------------ 7. services
SERV = [("search", "research", 36.60), ("mega", "marketing", 37.32), ("star", "branding", 38.00), ("web", "websites", 38.88), ("app", "apps", 39.50)]
def sc_serv(cv, to, lt):
    Shard((1500, 300), (1040, 330), 400, 0.0, 0.55, spin=(0.4, 0.5, 1.0)).draw(cv, lt)
    Shard((-300, 2100), (50, 1780), 520, 0.1, 0.6, spin=(-0.3, 0.6, -0.8), blur=2).draw(cv, lt)
    put_serif(cv, "selected founders get", 66, 540, 300, cue(to, 36.20))
    for i, (ic, word, t) in enumerate(SERV):
        l = cue(to, t); y = 540 + i * 235
        put_sprite(cv, tile(ic, 190, "green" if i % 2 == 0 else "dark"), 230, y, l + 0.12, dur=0.42)
        put_hero(cv, word, 140, 640, y - 4, l, maxw=600)

# ------------------------------------------------------------------ 8. first revenue -> ₹0
def sc_rev(cv, to, lt):
    lb = cue(to, 56.10); out = ease_in_cubic(clamp(lb / 0.25))
    if out < 1:
        c2 = Canvas()
        Shard((1500, -200), (1000, 220), 420, 0.0, 0.55, spin=(0.4, 0.5, 0.9)).draw(c2, lt)
        put_serif(c2, "until your", 70, 540, 420, cue(to, 53.90))
        put_hero(c2, "first revenue", 170, 540, 580, cue(to, 54.38))
        l = cue(to, 53.75)
        if l > 0:
            t = tilt(tile("chart", 360, "green"), ry=-50 * (1 - ease_out_cubic(clamp(l / 0.6))), rx=8)
            c2.paste(t, 540, 1050 + math.sin(l * 2) * 6, scale=0.6 + 0.4 * ease_out_back(clamp(l / 0.5), 1.5), alpha=clamp(l / 0.1))
        put_serif(c2, "we charge", 64, 540, 1420, cue(to, 55.72), "itb")
        a = np.asarray(c2.im).copy()
        if out > 0:
            a = cv2.GaussianBlur(a, (0, 0), 0.5 + 18 * out); a[..., 3] = (a[..., 3] * (1 - out)).astype(np.uint8)
        cv.im.alpha_composite(Image.fromarray(a))
    l = cue(to, 56.24)
    if l > 0:
        cv.paste(ghost("₹0 ₹0", 600, alpha=0.12), 540 - 20 * l, 1500)
        Shard((-400, 2200), (80, 1720), 640, 0.0, 0.45, spin=(-0.3, 0.6, -0.8), blur=2).draw(cv, l)
        Shard((1500, -300), (980, 200), 460, 0.05, 0.45, spin=(0.4, 0.5, 1.0)).draw(cv, l)
        put_hero(cv, "₹0", 480, 540, 900, l)
        k = ease_out_back(clamp((l - 0.35) / 0.3), 2.4)
        if l > 0.35: cv.paste(seal("FREE", 210, "green"), 840, 640, scale=0.3 + 0.7 * k, alpha=clamp((l - 0.35) / 0.08), rot=-14)
        put_serif(cv, "not even a single rupee", 62, 540, 1240, cue(to, 56.82), "itb")

SCENES = [
    Scene(2.80, 4.52, sc_idea, "idea"),
    Scene(7.69, 12.40, sc_lack, "lack"),
    Scene(18.24, 19.98, sc_meet, "meetup"),
    Scene(23.70, 26.48, sc_mila, "mila"),
    Scene(26.86, 29.00, sc_omax, "omax"),
    Scene(29.04, 34.82, sc_clients, "clients"),
    Scene(36.56, 40.20, sc_serv, "services"),
    Scene(53.67, 57.62, sc_rev, "revenue"),
]

# ------------------------------------------------------------------ end card v6 (reference-style: deep forest set, lime hero, white cards)
from PIL import ImageDraw
_ey = np.linspace(0, 1, H, dtype=np.float32)[:, None]; _ex = np.linspace(-1, 1, W, dtype=np.float32)[None, :]
_GRID = np.zeros((H + 120, W + 120), np.float32); _GRID[::120, :] = 1; _GRID[:, ::120] = 1
_GRID = cv2.GaussianBlur(_GRID, (0, 0), 0.8) * 3

def end_bg(lt):
    """deep forest gradient + faint drifting grid + soft lime key glow (BGR float)"""
    top = np.array([30, 56, 22], np.float32); bot = np.array([10, 24, 8], np.float32)     # BGR
    img = top * (1 - _ey[..., None]) + bot * _ey[..., None]
    r2 = ((_ex - 0.0) / 0.9) ** 2 + ((_ey - 0.28) / 0.45) ** 2
    img = img + np.array([30, 70, 60], np.float32) * np.exp(-r2 * 1.6)[..., None] * 0.55
    o = int(lt * 18) % 120
    g = _GRID[o:o + H, o:o + W] * np.clip(1.1 - _ey * 0.9, 0.2, 1)
    img = img + g[..., None] * np.array([40, 60, 50], np.float32) * 0.11
    return np.clip(img, 0, 255)

LIME_T = (218, 245, 74)
DARK_T = (22, 36, 14)

@functools.lru_cache(maxsize=8)
def info_card(icon, title, sub, w=860, h=150):
    pad = 60; out = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("L", out.size, 0); ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 16, pad + w, pad + h + 16), 34, fill=150)
    shc = Image.new("RGBA", out.size, (0, 10, 4, 0)); shc.putalpha(sh.filter(ImageFilter.GaussianBlur(22))); out.alpha_composite(shc)
    d = ImageDraw.Draw(out)
    d.rounded_rectangle((pad, pad, pad + w, pad + h), 34, fill=(250, 248, 240, 255))
    s = h - 40; x0, y0 = pad + 20, pad + 20
    d.rounded_rectangle((x0, y0, x0 + s, y0 + s), 26, fill=LIME_T + (255,))
    g = glyph(icon, int(s * 0.66), DARK_T + (255,)); out.alpha_composite(g, (x0 + (s - g.width) // 2, y0 + (s - g.height) // 2))
    tx = x0 + s + 30
    d.text((tx, pad + h * 0.40), title, font=fnt("x", 54), fill=(20, 30, 16, 255), anchor="lm")
    d.text((tx, pad + h * 0.74), sub, font=fnt("s", 32), fill=(96, 104, 90, 255), anchor="lm")
    return out

@functools.lru_cache(maxsize=4)
def cta_pill(txt, label):
    f = fnt("x", 66); tw = int(f.getlength(txt)); ic = 92; w, h = tw + ic + 150, 140; pad = 70
    out = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    gl = Image.new("L", out.size, 0); ImageDraw.Draw(gl).rounded_rectangle((pad, pad, pad + w, pad + h), h // 2, fill=120)
    glc = Image.new("RGBA", out.size, LIME_T + (0,)); glc.putalpha(gl.filter(ImageFilter.GaussianBlur(30))); out.alpha_composite(glc)
    grad = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    col = np.array([238, 252, 140], np.float32) * (1 - grad) + np.array([200, 236, 50], np.float32) * grad
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=255)
    body = Image.fromarray(np.dstack([np.broadcast_to(col, (h, w, 3)), np.asarray(m)]).astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(body)
    d.ellipse((24, (h - ic) // 2, 24 + ic, (h + ic) // 2), fill=DARK_T + (255,))
    g = glyph("phone", int(ic * 0.62), LIME_T + (255,)); body.alpha_composite(g, (24 + (ic - g.width) // 2, (h - g.height) // 2))
    d.text((24 + ic + 30 + tw / 2, h / 2 + 2), txt, font=f, fill=DARK_T + (255,), anchor="mm")
    out.alpha_composite(body, (pad, pad)); return out

def _reveal(cv, spr, x, y, l, dy=40, dur=0.42, blur0=12):
    if l < 0: return
    k = ease_out_cubic(clamp(l / dur))
    cv.paste(spr, x, y + dy * (1 - k), alpha=clamp(l / 0.12), blur=int(round(blur0 * (1 - clamp(l / 0.25)))), scale=0.94 + 0.06 * k)

def end_card(cv, lt):
    if lt < 0: return
    cv.paste(ghost("FOUNDERS", 340, alpha=0.07, color=LIME_T), 560 - 26 * lt, 1830)
    put_serif(cv, "this time, only", 74, 540, 300, lt - 0.0, "itb", WHITE)
    put_hero(cv, "10 founders", 230, 540, 450, lt - 0.15)
    l = lt - 0.5
    if l >= 0:                                               # "for our [first cohort]" with lime marker
        a = serif("for our", 62, "itb", WHITE); b = marker("first cohort", 54)
        aw, bw = glyph_w(a), b.width - 2 * PAD; tot = aw + 18 + bw; x0 = 540 - tot / 2
        k = ease_out_cubic(clamp(l / 0.28)); bl = int(round(6 * (1 - clamp(l / 0.2))))
        cv.paste(a, x0 + aw / 2, 610 + (1 - k) * 14, alpha=k, blur=bl)
        lb = l - 0.12
        if lb >= 0:
            kb = ease_out_back(clamp(lb / 0.35), 1.6)
            cv.paste(b, x0 + aw + 18 + bw / 2, 610, scale=0.6 + 0.4 * kb, alpha=clamp(lb / 0.1))
    for i in range(10):                                      # ten seats filling up
        li = lt - 0.75 - i * 0.07
        if li < 0: continue
        k = ease_out_back(clamp(li / 0.4), 2.2)
        cv.paste(tile("users", 80, "green"), 540 + (i - 4.5) * 90, 760, scale=0.78 * k, alpha=clamp(li / 0.08))
    _reveal(cv, info_card("calsun", "This Sunday", "Founders meetup · everyone's welcome"), 540, 930, lt - 1.40)
    _reveal(cv, info_card("pin", "Proddatur, Cini Hub", "Rayalaseema"), 540, 1105, lt - 1.55)
    l = lt - 1.9
    if l >= 0:
        put_serif(cv, "call to register", 56, 540, 1265, l, "itb", WHITE)
        k = ease_out_back(clamp(l / 0.45), 1.6); im = cta_pill("94404 63292", "")
        if 0 < (l - 0.5) / 0.6 < 1: im = sweep(im, (l - 0.5) / 0.6, 0.5)
        cv.paste(im, 540, 1380 + math.sin(l * 2.2) * 3, scale=0.85 + 0.15 * k, alpha=clamp(l / 0.15))
    l = lt - 2.5
    if l >= 0:
        put_serif(cv, "presented by", 44, 540, 1525, l, "it", (200, 214, 190))
        for name, x, sz in (("mila", 380, 250), ("omax", 700, 225)):
            put_sprite(cv, logo_sprite(name, sz), x, 1660, l, scale=0.85)
