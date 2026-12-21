"""Frame compositor for the vertical edit: 1080x1920 @ 30 fps.

Video layers are read from the source with ffmpeg pipes (native size), graded,
reframed with sub-pixel zoom boxes and upscaled once. Text is rendered with PIL
into cached RGBA sprites and animated per frame.
"""
import math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

W, H, FPS = 1080, 1920, 30
FONTS = '/tmp/claude-0/s/862156480309/scratchpad/fonts/'


def font(name, size):
    return _font(name, int(size))


@functools.lru_cache(maxsize=256)
def _font(name, size):
    return ImageFont.truetype(FONTS + name + '.ttf', size)


# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def ease_out_cubic(x):
    x = clamp(x); return 1 - (1 - x) ** 3


def ease_out_expo(x):
    x = clamp(x); return 1.0 if x >= 1 else 1 - 2 ** (-10 * x)


def ease_in_out(x):
    x = clamp(x); return x * x * (3 - 2 * x)


def ease_out_back(x, s=1.6):
    x = clamp(x) - 1; return 1 + x * x * ((s + 1) * x + s)


def lerp(a, b, t):
    return a + (b - a) * t


# ---------------------------------------------------------------- source
class Source:
    """Sequential reader of native frames for [start, start+dur) of a file."""

    def __init__(self, path, start, dur, size=(478, 850)):
        self.path, self.start, self.dur = path, start, dur
        self.w, self.h = size
        self.p = None
        self.idx = -1
        self.last = None

    def _open(self):
        cmd = ['ffmpeg', '-v', 'error', '-ss', f'{self.start:.4f}', '-i', self.path,
               '-t', f'{self.dur + 0.2:.4f}', '-vf', f'fps={FPS},scale={self.w}:{self.h}',
               '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
        self.p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=10 ** 7)

    def frame(self, i):
        """Frame i (0-based, relative to start). Holds the last frame past the end."""
        if self.p is None:
            self._open()
        n = self.w * self.h * 3
        while self.idx < i:
            buf = self.p.stdout.read(n)
            if len(buf) < n:
                break
            self.last = np.frombuffer(buf, np.uint8).reshape(self.h, self.w, 3)
            self.idx += 1
        return self.last

    def close(self):
        if self.p:
            self.p.stdout.close(); self.p.kill(); self.p.wait(); self.p = None


# ---------------------------------------------------------------- grade
def _curve_lut():
    x = np.linspace(0, 1, 256)
    s = x * x * (3 - 2 * x)
    y = x * 0.62 + s * 0.38            # gentle S contrast
    y = np.clip((y - 0.02) / 0.98, 0, 1)  # slightly deeper blacks
    y = 1 - (1 - y) ** 1.06              # soft highlight roll-off
    return y


CURVE = _curve_lut()


def grade(img, sat=1.14, warm=1.0):
    """img uint8 HxWx3 -> graded float32 0..1 (warm, punchy, clean)."""
    x = CURVE[img]                       # float64 via LUT
    lum = x[..., 0] * 0.299 + x[..., 1] * 0.587 + x[..., 2] * 0.114
    x = lum[..., None] + (x - lum[..., None]) * sat
    if warm:
        x[..., 0] *= 1 + 0.025 * warm
        x[..., 2] *= 1 - 0.035 * warm
    return np.clip(x, 0, 1).astype(np.float32)


def reframe(gimg, scale=1.0, cx=0.5, cy=0.5, rot=0.0):
    """graded float native -> PIL RGB 1080x1920 cropped by zoom box (sub-pixel)."""
    h, w = gimg.shape[:2]
    pil = Image.fromarray((gimg * 255 + 0.5).astype(np.uint8))
    bw, bh = w / scale, h / scale
    x0 = clamp(cx * w - bw / 2, 0, w - bw); y0 = clamp(cy * h - bh / 2, 0, h - bh)
    out = pil.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + bw, y0 + bh))
    out = out.filter(ImageFilter.UnsharpMask(radius=2.0, percent=55, threshold=2))
    if rot:
        out = out.rotate(rot, resample=Image.BICUBIC, expand=False)
    return out


def _vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
    v = 1 - 0.22 * np.clip(d - 0.55, 0, 1) ** 1.6
    return v[..., None]


VIG = None


def finish(arr):
    """Vignette + fine grain on the final float frame (0..255)."""
    global VIG
    if VIG is None:
        VIG = _vignette()
    arr = arr * VIG
    grain = np.random.default_rng().normal(0, 2.2, (H // 2, W // 2, 1)).astype(np.float32)
    grain = np.repeat(np.repeat(grain, 2, 0), 2, 1)
    return np.clip(arr + grain, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- effects
def directional_blur(img, dx, dy=0, n=9):
    """img PIL RGB, motion blur along (dx, dy) pixels."""
    if abs(dx) < 1 and abs(dy) < 1:
        return img
    a = np.asarray(img, dtype=np.float32)
    acc = np.zeros_like(a)
    for k in range(n):
        f = (k / (n - 1) - 0.5)
        sx, sy = int(round(dx * f)), int(round(dy * f))
        acc += np.roll(np.roll(a, sx, 1), sy, 0)
    return Image.fromarray((acc / n).astype(np.uint8))


def zoom_blur(img, strength, n=7):
    """Radial zoom blur around centre."""
    if strength < 0.004:
        return img
    a = np.zeros((H, W, 3), np.float32)
    for k in range(n):
        s = 1 + strength * k / (n - 1)
        bw, bh = W / s, H / s
        a += np.asarray(img.resize((W, H), Image.BILINEAR,
                                   box=((W - bw) / 2, (H - bh) / 2, (W + bw) / 2, (H + bh) / 2)), np.float32)
    return Image.fromarray((a / n).astype(np.uint8))


def light_leak(t, seed=3):
    """Warm film light-leak layer (float 0..1, HxWx3) for normalised t in 0..1."""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32)
    out = np.zeros((H // 4, W // 4, 3), np.float32)
    env = math.sin(math.pi * clamp(t)) ** 1.3
    cols = [(1.0, 0.55, 0.18), (1.0, 0.82, 0.55), (1.0, 0.35, 0.22), (1.0, 0.70, 0.40)]
    for i in range(4):
        cx = (rng.uniform(-0.2, 1.2) + (t - 0.5) * rng.uniform(0.6, 1.4)) * W / 4
        cy = rng.uniform(0.1, 0.9) * H / 4
        r = rng.uniform(0.35, 0.7) * W / 4
        g = np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * r * r)))
        out += g[..., None] * np.array(cols[i], np.float32)
    out = np.clip(out * env * 0.72, 0, 0.85)
    img = Image.fromarray((out * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
    return np.asarray(img, np.float32) / 255


def screen(base, layer):
    """base, layer float 0..255 / 0..1"""
    b = base / 255
    return (1 - (1 - b) * (1 - layer)) * 255


# ---------------------------------------------------------------- text sprites
def text_mask(txt, fnt, tracking=0):
    """L mask of the text tightly cropped (with padding)."""
    pad = int(fnt.size * 0.35)
    if tracking == 0:
        bbox = fnt.getbbox(txt)
        w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
        m = Image.new('L', (w + pad * 2, h + pad * 2), 0)
        ImageDraw.Draw(m).text((pad - bbox[0], pad - bbox[1]), txt, font=fnt, fill=255)
        return m
    widths = [fnt.getlength(c) + tracking for c in txt]
    asc, desc = fnt.getmetrics()
    m = Image.new('L', (int(sum(widths)) + pad * 2, asc + desc + pad * 2), 0)
    d = ImageDraw.Draw(m); x = pad
    for c, cw in zip(txt, widths):
        d.text((x, pad), c, font=fnt, fill=255); x += cw
    bb = m.getbbox()
    return m.crop((max(bb[0] - pad, 0), max(bb[1] - pad, 0), min(bb[2] + pad, m.width), min(bb[3] + pad, m.height)))


def fill_sprite(mask, fill, shadow=0.45, shadow_blur=None, shadow_off=(0, 6), glow=None):
    """Make an RGBA sprite from a mask. fill = (r,g,b) or ('grad', top, bottom) or ('img', PIL)."""
    w, h = mask.size
    if fill[0] == 'grad':
        top, bot = np.array(fill[1], np.float32), np.array(fill[2], np.float32)
        bb = mask.getbbox() or (0, 0, w, h)
        t = np.clip((np.arange(h) - bb[1]) / max(bb[3] - bb[1], 1), 0, 1)[:, None, None]
        rgb = top * (1 - t) + bot * t
        rgb = np.broadcast_to(rgb, (h, w, 3)).astype(np.uint8)
        col = Image.fromarray(rgb)
    else:
        col = Image.new('RGB', (w, h), fill)
    spr = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    if shadow:
        sb = shadow_blur if shadow_blur is not None else max(3, h * 0.06)
        sh = mask.filter(ImageFilter.GaussianBlur(sb)).point(lambda v: int(v * shadow))
        shl = Image.new('RGBA', (w, h), (0, 0, 0, 0)); shl.putalpha(sh)
        spr.alpha_composite(shl, (shadow_off[0], shadow_off[1]) if False else (0, 0))
        spr = ImageChops.offset(spr, *shadow_off)
    if glow:
        gm = mask.filter(ImageFilter.GaussianBlur(glow[1])).point(lambda v: int(v * glow[2]))
        gl = Image.new('RGBA', (w, h), glow[0] + (0,)); gl.putalpha(gm)
        spr.alpha_composite(gl)
    body = col.convert('RGBA'); body.putalpha(mask)
    spr.alpha_composite(body)
    return spr


class Sprite:
    """A cached RGBA image with blur variants."""

    def __init__(self, img):
        self.img = img
        self._blur = {}

    def blurred(self, r):
        r = int(round(r))
        if r <= 0:
            return self.img
        if r not in self._blur:
            pad = r * 3
            big = Image.new('RGBA', (self.img.width + pad * 2, self.img.height + pad * 2), (0, 0, 0, 0))
            big.alpha_composite(self.img, (pad, pad))
            self._blur[r] = big.filter(ImageFilter.GaussianBlur(r))
        return self._blur[r]


def place(canvas, spr, cx, cy, scale=1.0, alpha=1.0, blur=0, hblur=0, anchor='c'):
    """Alpha-composite sprite centred at (cx, cy) on RGBA canvas."""
    if alpha <= 0.003:
        return
    im = spr.blurred(blur) if isinstance(spr, Sprite) else spr
    if hblur >= 2:
        im = directional_blur_rgba(im, hblur)
    if abs(scale - 1) > 0.002:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if alpha < 0.999:
        a = im.getchannel('A').point(lambda v: int(v * alpha))
        im = im.copy(); im.putalpha(a)
    if anchor == 'c':
        x, y = int(cx - im.width / 2), int(cy - im.height / 2)
    elif anchor == 'l':
        x, y = int(cx), int(cy - im.height / 2)
    else:
        x, y = int(cx - im.width), int(cy - im.height / 2)
    canvas.alpha_composite(im, (x, y)) if (x >= 0 and y >= 0 and x + im.width <= W and y + im.height <= H) \
        else _safe_composite(canvas, im, x, y)


def _safe_composite(canvas, im, x, y):
    x0, y0 = max(x, 0), max(y, 0)
    x1, y1 = min(x + im.width, W), min(y + im.height, H)
    if x1 <= x0 or y1 <= y0:
        return
    canvas.alpha_composite(im.crop((x0 - x, y0 - y, x1 - x, y1 - y)), (x0, y0))


def directional_blur_rgba(im, dx, n=9):
    a = np.asarray(im, np.float32)
    pad = int(abs(dx)) + 2
    a = np.pad(a, ((0, 0), (pad, pad), (0, 0)))
    acc = np.zeros_like(a)
    for k in range(n):
        acc += np.roll(a, int(round(dx * (k / (n - 1) - 0.5))), 1)
    return Image.fromarray((acc / n).astype(np.uint8), 'RGBA')


def rounded_mask(w, h, r):
    m = Image.new('L', (w * 2, h * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), r * 2, fill=255)
    return m.resize((w, h), Image.LANCZOS)


_RM = None
def red_mask(img, a, flash=0.0):
    """Red heat fade: a tints the frame red (strongest at the edges); flash pushes toward flat red."""
    global _RM
    if _RM is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / math.sqrt(2)
        _RM = (np.clip((r - 0.22) / 0.6, 0, 1) ** 1.5)[..., None]
    arr = np.asarray(img, np.float32)
    lum = arr @ np.array([0.3, 0.59, 0.11], np.float32)
    tint = np.stack([np.minimum(255, lum * 1.25 + 40), lum * 0.22, lum * 0.24], -1)
    al = a * (0.30 + 0.70 * _RM)
    out = arr * (1 - al) + tint * al
    if flash > 0:
        out = out * (1 - flash) + np.array([214, 22, 34], np.float32) * flash
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
