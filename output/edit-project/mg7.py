"""v6 (lime/forest palette, Inter Tight) full-screen 3D motion-graphics kit (reference style: paper set with soft key-light + faint chevrons,
glossy 3D star shards flying past the lens, glossy 3D app tiles, seals, defocus reveals, ghost echo words)."""
import math, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
from engine import W, H, D, clamp, ease_out_cubic, ease_in_cubic, ease_out_back, ease_in_out, Canvas
from style3 import _glyph
from type7 import *

# ------------------------------------------------------------------ paper set
_rng = np.random.default_rng(21)
_tex = cv2.GaussianBlur(_rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32), (0, 0), 1.0)
_tex = cv2.resize(_tex / _tex.std(), (W, H), interpolation=cv2.INTER_LINEAR)

def _chevrons(w, h, period=520, amp=300, band=150):
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    tri = np.abs(((xs / period) % 1.0) - 0.5) * 2              # 0..1 zigzag
    zz = ys + tri * amp
    ph = (zz / (band * 2)) % 1.0
    m = np.clip(1 - np.abs(ph - 0.5) / 0.5 * 1.3, 0, 1)
    side = np.where(((xs / period) % 1.0) < 0.5, 1.0, 0.55)     # lit / shaded faces -> folded-paper 3D
    return cv2.GaussianBlur((m * side).astype(np.float32), (0, 0), 6)

CHEV = _chevrons(W + 600, H + 600)
_yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]; _xx = np.linspace(-1, 1, W, dtype=np.float32)[None, :]
_GRID = np.zeros((H + 120, W + 120), np.float32); _GRID[::120, :] = 1; _GRID[:, ::120] = 1
_GRID = cv2.GaussianBlur(_GRID, (0, 0), 0.8) * 3

def paper(lt, cx=0.0, cy=0.30):
    """v7 MG set: deep teal-black gradient (matches the cyan wall light), soft cyan key glow, drifting grid (BGR float)"""
    top = np.array([54, 46, 12], np.float32); bot = np.array([22, 16, 4], np.float32)
    img = top * (1 - _yy[..., None]) + bot * _yy[..., None]
    r2 = ((_xx - cx) / 0.9) ** 2 + ((_yy - cy) / 0.45) ** 2
    img = img + np.array([120, 100, 30], np.float32) * np.exp(-r2 * 1.6)[..., None] * 0.45
    o = int(lt * 18) % 120
    g = _GRID[o:o + H, o:o + W] * np.clip(1.1 - _yy * 0.9, 0.2, 1)
    img = img + g[..., None] * np.array([60, 55, 30], np.float32) * 0.12
    return np.clip(img + _tex[..., None] * 1.2, 0, 255)

# ------------------------------------------------------------------ glossy 3D star shard (real mesh, lit, perspective)
def _rot(rx, ry, rz):
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]); Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]); return Rz @ Ry @ Rx

def _star_mesh(npts=8, r_in=0.36, hgt=0.34):
    V, F = [np.array([0, 0, hgt]), np.array([0, 0, -hgt])], []
    for i in range(npts):
        a = 2 * math.pi * i / npts; b = a + math.pi / npts
        V.append(np.array([math.cos(a), math.sin(a), 0.0])); V.append(np.array([math.cos(b) * r_in, math.sin(b) * r_in, 0.0]))
    for i in range(npts):
        tip, val, pval = 2 + 2 * i, 3 + 2 * i, 3 + 2 * ((i - 1) % npts)
        for c in (0, 1):
            F += [(c, pval, tip), (c, tip, val)]
    return np.array(V), F
_SV, _SF = _star_mesh()
LIGHT = np.array([-0.45, -0.75, 0.9]); LIGHT = LIGHT / np.linalg.norm(LIGHT)

def star_img(size, rx, ry, rz, base=(150, 104, 22)):
    ss = 2; S = size * ss
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    R = _rot(rx, ry, rz); P = _SV @ R.T
    proj = lambda p: p[..., :2] * (3.2 / (3.2 - p[..., 2]))[..., None] * S * 0.42 + S / 2
    polys = []; hv = LIGHT + np.array([0, 0, 1.0]); hv /= np.linalg.norm(hv)
    L2 = np.array([0.7, 0.5, 0.5]); L2 /= np.linalg.norm(L2)
    for f in _SF:
        p = P[list(f)]
        n = np.cross(p[1] - p[0], p[2] - p[0]); n = n / (np.linalg.norm(n) + 1e-9)
        if np.dot(n, p.mean(0)) < 0: n = -n
        if n[2] <= 0: continue
        dif = max(0.0, float(np.dot(n, LIGHT))); rim = max(0.0, float(np.dot(n, L2)))
        spec = max(0.0, float(np.dot(n, hv))) ** 18
        col = np.array(base, np.float32) * (0.25 + 1.5 * dif) + 255 * (0.62 * spec) + np.array([60, 70, 66]) * rim * 0.35
        polys.append((p[:, 2].mean(), [tuple(v) for v in proj(p)], tuple(int(c) for c in np.clip(col, 0, 255)) + (255,)))
    for _, pts, col in sorted(polys, key=lambda x: x[0]):
        d.polygon(pts, fill=col); d.line(pts + [pts[0]], fill=col, width=2)
    arr = np.asarray(im).astype(np.float32)
    # centre-bright / tip-dark falloff (curved, glossy read)
    c = proj(P[0]) if P[0][2] > P[1][2] else proj(P[1])
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    rr = np.sqrt((xx - c[0]) ** 2 + (yy - c[1]) ** 2) / (S * 0.45)
    arr[..., :3] *= np.clip(1.25 - 0.55 * rr, 0.55, 1.3)[..., None]
    # ridge glints
    gl = Image.new("L", (S, S), 0); gd = ImageDraw.Draw(gl); top = P[0] if P[0][2] > P[1][2] else P[1]; tc = proj(top)
    for i in range(8):
        tip = P[2 + 2 * i]; tp = proj(tip); dvec = (tp - tc); ang = math.atan2(dvec[1], dvec[0])
        lit = max(0.0, -math.cos(ang - math.radians(-120)))
        if lit > 0.2: gd.line((tc[0], tc[1], tp[0], tp[1]), fill=int(200 * lit), width=ss * 2)
    gl = np.asarray(gl.filter(ImageFilter.GaussianBlur(ss * 1.2))).astype(np.float32)[..., None] / 255
    arr[..., :3] = arr[..., :3] + (255 - arr[..., :3]) * gl * 0.75 * (arr[..., 3:4] > 0)
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
    return im.resize((size, size), Image.LANCZOS)

class Shard:
    """a star flying in from off-screen to rest partly out of frame, slow spin, defocus when close."""
    def __init__(self, p0, p1, size, t_in=0.0, dur=0.6, spin=(0.4, 0.9, 1.6), rot0=(0.5, 0.3, 0.0), blur=0, exit_to=None, t_out=None):
        self.p0, self.p1, self.size, self.t_in, self.dur, self.spin, self.rot0, self.blur = p0, p1, size, t_in, dur, spin, rot0, blur
        self.exit_to, self.t_out = exit_to, t_out
    def pos(self, lt):
        k = ease_out_cubic((lt - self.t_in) / self.dur)
        x = self.p0[0] + (self.p1[0] - self.p0[0]) * k; y = self.p0[1] + (self.p1[1] - self.p0[1]) * k
        if self.t_out is not None and lt > self.t_out:
            q = ease_in_cubic((lt - self.t_out) / 0.45); x += (self.exit_to[0] - self.p1[0]) * q; y += (self.exit_to[1] - self.p1[1]) * q
        return x, y
    def draw(self, cv, lt):
        if lt < self.t_in: return
        subs = []
        for j in range(3):                         # motion blur across 3 sub-frames
            l = lt - j / 90
            x, y = self.pos(l); r = [self.rot0[i] + self.spin[i] * l for i in range(3)]
            subs.append((x, y, r))
        x0, y0, _ = subs[0]; x2, y2, _ = subs[-1]; speed = math.hypot(x0 - x2, y0 - y2)
        if speed < 4:
            im = star_img(self.size, *subs[0][2])
        else:
            acc = None
            for (x, y, r) in subs:
                a = np.asarray(star_img(self.size, *r)).astype(np.float32)
                M = np.float32([[1, 0, x - x0], [0, 1, y - y0]])
                a = cv2.warpAffine(a, M, (self.size, self.size))
                acc = a if acc is None else acc + a
            acc /= len(subs); k = int(min(speed * 0.8, 60)) | 1
            ang = math.atan2(y0 - y2, x0 - x2)
            if k > 3:
                ker = np.zeros((k, k), np.float32); c = k // 2
                cv2.line(ker, (int(c - math.cos(ang) * c), int(c - math.sin(ang) * c)), (int(c + math.cos(ang) * c), int(c + math.sin(ang) * c)), 1.0, 1)
                acc = cv2.filter2D(acc, -1, ker / ker.sum())
            im = Image.fromarray(np.clip(acc, 0, 255).astype(np.uint8), "RGBA")
        # soft cast shadow on the paper
        sh = Image.new("RGBA", im.size, WARM_SH + (0,)); sh.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(self.size * 0.05)).point(lambda v: int(v * 0.30)))
        cv.paste(sh, x0 + self.size * 0.05, y0 + self.size * 0.09, blur=0)
        if self.blur: im = im.filter(ImageFilter.GaussianBlur(self.blur))
        cv.paste(im, x0, y0)


import re as _re
def _svg_poly(d, n=14):
    toks = _re.findall(r"[MmCcLlHhVvZz]|-?\d*\.?\d+(?:e-?\d+)?", d); i = 0; cmd = None; x = y = 0.0; pts = []
    def num():
        nonlocal i; v = float(toks[i]); i += 1; return v
    while i < len(toks):
        if _re.match(r"[A-Za-z]", toks[i]): cmd = toks[i]; i += 1
        if cmd in "Zz": continue
        rel = cmd.islower(); C = cmd.upper(); ox, oy = (x, y) if rel else (0.0, 0.0)
        if C in "ML": x, y = ox + num(), oy + num(); pts.append((x, y))
        elif C == "H": x = (x if rel else 0) + num(); pts.append((x, y))
        elif C == "V": y = (y if rel else 0) + num(); pts.append((x, y))
        elif C == "C":
            p = [(ox + num(), oy + num()) for _ in range(3)]; p0 = (x, y)
            for k in range(1, n + 1):
                t = k / n; u = 1 - t
                pts.append((u**3*p0[0] + 3*u*u*t*p[0][0] + 3*u*t*t*p[1][0] + t**3*p[2][0], u**3*p0[1] + 3*u*u*t*p[0][1] + 3*u*t*t*p[1][1] + t**3*p[2][1]))
            x, y = p[2]
    return pts
_CALL = _svg_poly("M20.01 15.38c-1.23 0-2.42-.2-3.53-.56-.35-.12-.74-.03-1.01.24l-1.57 1.97c-2.83-1.35-5.48-3.9-6.89-6.83l1.95-1.66c.27-.28.35-.67.24-1.02-.37-1.11-.56-2.3-.56-3.53 0-.54-.45-.99-.99-.99H4.19C3.65 3 3 3.24 3 3.99 3 13.28 10.73 21 20.01 21c.71 0 .99-.63.99-1.18v-3.45c0-.54-.45-.99-.99-.99z")

# ------------------------------------------------------------------ glyphs + glossy 3D app tiles
def glyph(kind, s, col=(255, 255, 255, 255)):
    if kind == "phone":                                   # standard handset (Material "call" icon path, Apache-2.0)
        ss = 4; S = s * ss; im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        pts = [(x * S / 24, y * S / 24) for x, y in _CALL]
        ImageDraw.Draw(im).polygon(pts, fill=col)
        return im.resize((s, s), Image.LANCZOS)
    if kind in ("bulb", "chip", "chart", "check", "x", "users", "calsun", "coin"):
        im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); w = max(3, s // 11); c = s / 2
        if kind == "bulb":
            d.ellipse((s * .27, s * .14, s * .73, s * .6), fill=col)
            d.rectangle((s * .39, s * .52, s * .61, s * .72), fill=col)
            for yy in (.76, .84): d.rounded_rectangle((s * .38, s * yy, s * .62, s * (yy + .05)), s * .02, fill=col)
        elif kind == "chip":
            d.rounded_rectangle((s * .3, s * .3, s * .7, s * .7), s * .05, outline=col, width=w)
            d.rectangle((s * .42, s * .42, s * .58, s * .58), fill=col)
            for i in range(3):
                o = s * (.38 + i * .12)
                for a, b, e, f in ((o, s * .16, o, s * .3), (o, s * .7, o, s * .84), (s * .16, o, s * .3, o), (s * .7, o, s * .84, o)):
                    d.line((a, b, e, f), fill=col, width=max(2, w // 2))
        elif kind == "chart":
            for i, hh in enumerate((.3, .45, .62)):
                x = s * (.22 + i * .2); d.rounded_rectangle((x, s * (.8 - hh), x + s * .14, s * .8), s * .03, fill=col)
            d.line((s * .2, s * .5, s * .45, s * .36, s * .58, s * .42, s * .82, s * .18), fill=col, width=w)
        elif kind == "check":
            d.line((s * .24, s * .52, s * .43, s * .7, s * .78, s * .3), fill=col, width=int(w * 1.6), joint="curve")
        elif kind == "x":
            ww = int(w * 1.5); d.line((s * .3, s * .3, s * .7, s * .7), fill=col, width=ww); d.line((s * .7, s * .3, s * .3, s * .7), fill=col, width=ww)
        elif kind == "users":
            for ox, sc in ((-.17, .8), (.17, .8), (0, 1.0)):
                r = s * .1 * sc; cx = c + s * ox; d.ellipse((cx - r, s * .3 - r, cx + r, s * .3 + r), fill=col)
                d.pieslice((cx - s * .19 * sc, s * .46, cx + s * .19 * sc, s * .46 + s * .38 * sc), 180, 360, fill=col)
        elif kind == "calsun":
            d.rounded_rectangle((s * .2, s * .22, s * .8, s * .8), s * .07, outline=col, width=w)
            d.rectangle((s * .2, s * .22, s * .8, s * .38), fill=col)
            d.text((c, s * .6), "SUN", font=fnt("black", int(s * .2)), fill=col, anchor="mm")
        elif kind == "coin":
            d.text((c, c), "₹", font=fnt("black", int(s * .56)), fill=col, anchor="mm")
        return im
    return _glyph(kind, s, col)

@functools.lru_cache(maxsize=64)
def tile(kind, s=300, hue="green"):
    pal = {"green": ((255, 234, 150), (255, 200, 50), (196, 124, 8)), "dark": ((70, 104, 112), (26, 54, 62), (8, 24, 30)),
           "red": ((240, 112, 96), (196, 46, 40), (120, 22, 22)), "gold": ((246, 210, 120), (214, 158, 52), (140, 92, 24))}[hue]
    c1, c2, c3 = [np.array(c, np.float32) for c in pal]
    pad = int(s * 0.35); T = s + 2 * pad; r = int(s * 0.24); th = int(s * 0.07)
    out = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    # cast shadow
    sh = Image.new("L", (T, T), 0); ImageDraw.Draw(sh).rounded_rectangle((pad + s * .04, pad + s * .14, pad + s * 1.02, pad + s * 1.08), r, fill=150)
    shc = Image.new("RGBA", (T, T), WARM_SH + (0,)); shc.putalpha(sh.filter(ImageFilter.GaussianBlur(s * 0.08)).point(lambda v: int(v * 0.5)))
    out.alpha_composite(shc)
    # thickness (3D slab)
    m = Image.new("L", (T, T), 0); ImageDraw.Draw(m).rounded_rectangle((pad, pad + th, pad + s, pad + s + th), r, fill=255)
    side = Image.new("RGBA", (T, T), tuple(int(v) for v in c3) + (0,)); side.putalpha(m); out.alpha_composite(side)
    # face gradient
    ys, xs = np.mgrid[0:s, 0:s].astype(np.float32) / s
    k = np.clip(ys * 0.75 + xs * 0.25, 0, 1)[..., None]
    face = np.where(k < 0.5, c1 + (c2 - c1) * (k / 0.5), c2 + (c3 - c2) * ((k - 0.5) / 0.5) * 0.6)
    gl = np.exp(-(((xs - 0.35) / 0.55) ** 2 + ((ys - 0.05) / 0.28) ** 2))[..., None]     # top gloss
    face = face + (255 - face) * gl * 0.28
    fm = Image.new("L", (s, s), 0); ImageDraw.Draw(fm).rounded_rectangle((0, 0, s - 1, s - 1), r, fill=255)
    fimg = Image.fromarray(np.dstack([np.clip(face, 0, 255), np.asarray(fm)]).astype(np.uint8), "RGBA")
    ImageDraw.Draw(fimg).rounded_rectangle((2, 2, s - 3, s - 3), r - 2, outline=(255, 255, 255, 110 if hue == "green" else 70), width=max(2, s // 90))
    gs = int(s * 0.56); g = glyph(kind, gs, (40, 24, 4, 255) if hue == "green" else (255, 255, 255, 255))
    gsh = Image.new("RGBA", g.size, (0, 0, 0, 0)); gsh.putalpha(g.getchannel("A").filter(ImageFilter.GaussianBlur(s * 0.015)).point(lambda v: int(v * 0.35)))
    fimg.alpha_composite(gsh, ((s - gs) // 2, (s - gs) // 2 + int(s * 0.02))); fimg.alpha_composite(g, ((s - gs) // 2, (s - gs) // 2))
    out.alpha_composite(fimg, (pad, pad))
    return out

@functools.lru_cache(maxsize=32)
def seal(label, d=170, hue="red"):
    col = {"red": (206, 44, 40), "green": (255, 200, 50), "gold": (214, 158, 52)}[hue]
    ink = (40, 24, 4, 255) if hue == "green" else (255, 255, 255, 255)
    pad = 40; T = d + 2 * pad; ss = 3
    im = Image.new("RGBA", (T * ss, T * ss), (0, 0, 0, 0)); dr = ImageDraw.Draw(im); c = T * ss / 2; R = d * ss / 2
    pts = [(c + (R * (1 if i % 2 == 0 else 0.9)) * math.cos(math.pi * i / 18), c + (R * (1 if i % 2 == 0 else 0.9)) * math.sin(math.pi * i / 18)) for i in range(36)]
    dr.polygon(pts, fill=col + (255,))
    dr.ellipse((c - R * .74, c - R * .74, c + R * .74, c + R * .74), outline=ink[:3] + (170,), width=int(ss * d * 0.022))
    im = im.resize((T, T), Image.LANCZOS)
    if label in ("x", "check"):
        g = glyph(label, int(d * 0.62), ink); im.alpha_composite(g, ((T - g.width) // 2, (T - g.height) // 2))
    else:
        ImageDraw.Draw(im).text((T / 2, T / 2), label, font=fnt("black", int(d * 0.26)), fill=ink, anchor="mm")
    arr = np.asarray(im).astype(np.float32); ys = np.linspace(0, 1, T)[:, None, None]
    arr[..., :3] = arr[..., :3] * (1.12 - 0.25 * ys)                # domed light
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
    out = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    sh = Image.new("RGBA", (T, T), WARM_SH + (0,)); sh.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * 0.4)))
    out.alpha_composite(sh, (0, 8)); out.alpha_composite(im); return out

# ------------------------------------------------------------------ perspective (3D card tilt)
def tilt(img, ry=0.0, rx=0.0, f=1600.0):
    """rotate an RGBA sprite in 3D about its centre (degrees) with perspective"""
    if abs(ry) < 0.3 and abs(rx) < 0.3: return img
    w, h = img.size; R = _rot(math.radians(rx), math.radians(ry), 0)
    pts = np.array([[-w / 2, -h / 2, 0], [w / 2, -h / 2, 0], [w / 2, h / 2, 0], [-w / 2, h / 2, 0]], np.float64) @ R.T
    z = f / (f + pts[:, 2]); dst = (pts[:, :2] * z[:, None]).astype(np.float32)
    mn = dst.min(0); dst -= mn; ow, oh = int(dst[:, 0].max()) + 2, int(dst[:, 1].max()) + 2
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), dst)
    arr = cv2.warpPerspective(np.asarray(img), M, (ow, oh), flags=cv2.INTER_LINEAR)
    return Image.fromarray(arr, "RGBA")

# ------------------------------------------------------------------ phone card (client pages)
@functools.lru_cache(maxsize=16)
def phone(path, w=470, crop=(0, 118, 1080, 2250), blur=0, dim=0.0):
    src = Image.open(path).convert("RGB").crop(crop)
    h = int(w * src.height / src.width)
    scr = src.resize((w, h), Image.LANCZOS)
    if blur: scr = scr.filter(ImageFilter.GaussianBlur(blur))
    if dim: scr = Image.blend(scr, Image.new("RGB", scr.size, (10, 34, 40)), dim)
    bz = max(10, w // 40); r = int(w * 0.11); pad = 70
    T = (w + 2 * bz + 2 * pad, h + 2 * bz + 2 * pad)
    out = Image.new("RGBA", T, (0, 0, 0, 0))
    sh = Image.new("L", T, 0); ImageDraw.Draw(sh).rounded_rectangle((pad + 10, pad + 34, pad + w + 2 * bz + 10, pad + h + 2 * bz + 34), r, fill=255)
    shc = Image.new("RGBA", T, WARM_SH + (0,)); shc.putalpha(sh.filter(ImageFilter.GaussianBlur(30)).point(lambda v: int(v * 0.42))); out.alpha_composite(shc)
    d = ImageDraw.Draw(out)
    d.rounded_rectangle((pad, pad, pad + w + 2 * bz, pad + h + 2 * bz), r, fill=(22, 26, 25, 255))
    d.rounded_rectangle((pad + 2, pad + 2, pad + w + 2 * bz - 2, pad + h + 2 * bz - 2), r - 2, outline=(110, 120, 116, 255), width=3)
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r - bz, fill=255)
    scr = scr.convert("RGBA"); scr.putalpha(m); out.alpha_composite(scr, (pad + bz, pad + bz))
    # glass reflection
    gl = Image.new("L", T, 0); gd = ImageDraw.Draw(gl)
    gd.polygon([(pad, pad + h * 0.05), (pad + w * 0.55, pad), (pad + w * 0.15, pad + h * 0.55), (pad, pad + h * 0.6)], fill=34)
    gl = gl.filter(ImageFilter.GaussianBlur(18)); white = Image.new("RGBA", T, (255, 255, 255, 0)); white.putalpha(gl); out.alpha_composite(white)
    return out

# ------------------------------------------------------------------ helpers for scene text
def put_hero(cv, txt, size, x, y, lt, maxw=960, fname="black"):
    if lt < 0: return 0
    spr, sc, al, bl = hero_anim(txt, size, lt, fname)
    fit = min(1.0, maxw / glyph_w(spr))
    cv.paste(spr, x, y + math.sin(lt * 2.0) * 3, scale=fit * sc, alpha=al, blur=bl)
    return glyph_w(spr) * fit

def put_serif(cv, txt, size, x, y, lt, fname="it", color=INK):
    if lt < 0: return
    k = ease_out_cubic(clamp(lt / 0.28)); s = serif(txt, size, fname, color)
    cv.paste(s, x, y + (1 - k) * 14, alpha=k, blur=int(round(6 * (1 - clamp(lt / 0.2)))))

def put_sprite(cv, spr, x, y, lt, dur=0.45, s0=0.4, back=1.8, scale=1.0, float_amp=5, alpha=1.0):
    if lt < 0: return
    k = ease_out_back(clamp(lt / dur), back)
    cv.paste(spr, x, y + math.sin(lt * 2.1) * float_amp, scale=scale * (s0 + (1 - s0) * k), alpha=clamp(lt / 0.1) * alpha,
             blur=int(round(8 * (1 - clamp(lt / 0.18)))))
