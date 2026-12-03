"""Render engine: talking-head reel compositor (1080x1920 @30fps).
Everything on the timeline is authored in SOURCE seconds and mapped to output time
through the cut list, so trimming pauses never desyncs captions/graphics.
"""
import numpy as np, cv2, math, os, functools
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
D = os.path.dirname(os.path.abspath(__file__))
FONT = {
    "black": f"{D}/fonts/Montserrat-Black.ttf",
    "xbold": f"{D}/fonts/Montserrat-ExtraBold.ttf",
    "med": f"{D}/fonts/Montserrat-Medium.ttf",
    "light": f"{D}/fonts/Montserrat-Light.ttf",
    "inter": f"{D}/fonts/Inter-Medium.ttf",
    "interb": f"{D}/fonts/Inter-ExtraBold.ttf",
    "anton": f"{D}/fonts/Anton-Regular.ttf",
    "serif": f"{D}/fonts/InstrumentSerif-Italic.ttf",
    "te": f"{D}/fonts/NotoSansTelugu-ExtraBold.ttf",
}
LIME = (220, 255, 64); WHITE = (255, 255, 255); RED = (255, 52, 52); INK = (14, 16, 18)

@functools.lru_cache(maxsize=256)
def font(name, size): return ImageFont.truetype(FONT[name], size)

# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out_cubic(t): t = clamp(t); return 1 - (1 - t) ** 3
def ease_in_out(t): t = clamp(t); return 3 * t * t - 2 * t * t * t
def ease_out_back(t, s=1.9):
    t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1
def ease_in_cubic(t): t = clamp(t); return t ** 3

# ---------------------------------------------------------------- timeline
class Timeline:
    def __init__(self, clips, tail_hold=0.0):
        self.clips = clips  # list of (src_a, src_b)
        self.starts = []; t = 0.0
        for a, b in clips: self.starts.append(t); t += b - a
        self.body = t; self.dur = t + tail_hold
    def src(self, to):
        for (a, b), s in zip(self.clips, self.starts):
            if to < s + (b - a): return a + (to - s), self.starts.index(s)
        a, b = self.clips[-1]; return b - 1e-3, len(self.clips) - 1
    def out(self, ts):
        """map a source time to output time (snaps into the nearest kept clip)."""
        best = None
        for (a, b), s in zip(self.clips, self.starts):
            if a <= ts <= b: return s + ts - a
            if ts < a: return s if best is None else best
            best = s + (b - a)
        return best
    def cut_times(self): return self.starts[1:]

# ---------------------------------------------------------------- matte (wall key)
def wall_matte(bgr):
    """1.0 where the cyan/green wall is (connected to top edge), feathered."""
    small = cv2.resize(bgr, (270, 480), interpolation=cv2.INTER_AREA)
    hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV).astype(np.float32)
    Hh, S, V = hsv[..., 0] * 2, hsv[..., 1] / 255, hsv[..., 2] / 255
    m = (((Hh > 70) & (Hh < 210) & (V > 0.42) & (S > 0.12)) | ((V > 0.72) & (S < 0.25))).astype(np.uint8)
    m[int(480 * 0.80):] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lab = cv2.connectedComponents(m)
    keep = np.unique(lab[0][lab[0] > 0])
    m = np.isin(lab, keep).astype(np.float32)
    m = cv2.erode(m, np.ones((3, 3), np.uint8))
    m = cv2.GaussianBlur(m, (7, 7), 0)
    return cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)

# ---------------------------------------------------------------- grade
_vig = None
def vignette():
    global _vig
    if _vig is None:
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((x - W / 2) / (W * 0.62)) ** 2 + ((y - H * 0.42) / (H * 0.62)) ** 2)
        _vig = (1 - 0.55 * np.clip(d - 0.35, 0, 1) ** 1.6)[..., None]
    return _vig

def make_lut():
    x = np.arange(256) / 255.0
    s = x + 0.10 * np.sin(2 * np.pi * x) * -0.5          # gentle S-curve
    s = np.clip((s - 0.03) / 0.97, 0, 1)                  # lift blacks slightly down
    r = np.clip(s * 1.03 + 0.012 * (1 - s), 0, 1)          # warm highs
    g = np.clip(s * 0.995, 0, 1)
    b = np.clip(s * 0.95 + 0.045 * (1 - s) ** 2, 0, 1)    # teal shadows
    lut = np.stack([b, g, r], 1)  # BGR
    return (lut * 255).astype(np.uint8)
LUT = make_lut()

def grade(bgr, bg_dark=0.0, matte=None, desat_bg=0.0):
    img = cv2.LUT(bgr, LUT.reshape(256, 1, 3))
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)
    Hh = hsv[..., 0] * 2
    # tame the neon wall + red table a little (cinematic, less "phone")
    cyan = ((Hh > 70) & (Hh < 210)).astype(np.float32)
    red = ((Hh < 12) | (Hh > 340)).astype(np.float32)
    hsv[..., 1] *= (1 - 0.28 * cyan - 0.18 * red)
    hsv[..., 2] *= (1 - 0.10 * cyan)
    img = cv2.cvtColor(np.clip(hsv, 0, [180, 255, 255]).astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
    if matte is not None and (bg_dark > 0 or desat_bg > 0):
        gray = img.mean(2, keepdims=True)
        m = matte[..., None]
        bg = img * (1 - desat_bg) + gray * desat_bg
        bg = bg * (1 - bg_dark)
        img = img * (1 - m) + bg * m
    img *= vignette()
    return img

_grain = None
def grain(i):
    global _grain
    if _grain is None:
        rng = np.random.default_rng(1)
        _grain = [cv2.resize(rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32), (W, H))[..., None] for _ in range(6)]
    return _grain[i % 6]

# ---------------------------------------------------------------- framing
def reframe(bgr, zoom, cx, cy, rot=0.0, shift=(0, 0)):
    M = cv2.getRotationMatrix2D((cx, cy), rot, zoom)
    M[0, 2] += W / 2 - cx + shift[0]; M[1, 2] += H * 0.5 - cy + shift[1]
    return cv2.warpAffine(bgr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def motion_blur(img, k, horizontal=True):
    k = int(k)
    if k < 3: return img
    return cv2.blur(img, (k, 1) if horizontal else (1, k))

# ---------------------------------------------------------------- text sprites
@functools.lru_cache(maxsize=512)
def text_sprite(txt, fname, size, color, stroke=0, shadow=True, tracking=0):
    f = font(fname, size)
    bbox = f.getbbox(txt, stroke_width=stroke)
    w = bbox[2] - bbox[0] + tracking * max(len(txt) - 1, 0); h = bbox[3] - bbox[1]
    pad = 40
    im = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    def put(dr, fill, off=(0, 0)):
        if tracking:
            x = pad - bbox[0]
            for ch in txt:
                dr.text((x + off[0], pad - bbox[1] + off[1]), ch, font=f, fill=fill, stroke_width=stroke, stroke_fill=fill)
                x += f.getlength(ch) + tracking
        else:
            dr.text((pad - bbox[0] + off[0], pad - bbox[1] + off[1]), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=fill)
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); put(ImageDraw.Draw(sh), (0, 0, 0, 150), (0, 6))
        sh = sh.filter(ImageFilter.GaussianBlur(10)); im = Image.alpha_composite(im, sh)
    put(ImageDraw.Draw(im), color + (255,))
    return im, pad  # pad = sprite margin around glyph box

class Canvas:
    """RGBA overlay for one frame, composited onto the BGR float frame at the end."""
    def __init__(self): self.im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    def paste(self, spr, cx, cy, scale=1.0, alpha=1.0, rot=0.0, blur=0):
        if alpha <= 0.01 or scale <= 0.01: return
        s = spr
        if abs(scale - 1) > 1e-3: s = s.resize((max(1, int(s.width * scale)), max(1, int(s.height * scale))), Image.BILINEAR)
        if rot: s = s.rotate(rot, resample=Image.BILINEAR, expand=True)
        if blur: s = s.filter(ImageFilter.BoxBlur(blur))
        if alpha < 1:
            a = s.getchannel("A").point(lambda v: int(v * alpha)); s = s.copy(); s.putalpha(a)
        self.im.alpha_composite(s, (int(cx - s.width / 2), int(cy - s.height / 2))) if (
            0 <= int(cx - s.width / 2) and 0 <= int(cy - s.height / 2)) else self._paste_clip(s, int(cx - s.width / 2), int(cy - s.height / 2))
    def _paste_clip(self, s, x, y):
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); layer.paste(s, (x, y), s); self.im = Image.alpha_composite(self.im, layer)
    def draw(self): return ImageDraw.Draw(self.im)
    def over(self, frame_f32, under_mask=None):
        a = np.asarray(self.im).astype(np.float32)
        al = a[..., 3:4] / 255.0
        if under_mask is not None: al = al * under_mask[..., None]
        rgb = a[..., :3][..., ::-1]
        return frame_f32 * (1 - al) + rgb * al

def rounded_panel(w, h, r, fill, outline=None, shadow=True, ow=3):
    pad = 50
    im = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 14, pad + w, pad + h + 14), r, fill=(0, 0, 0, 120))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(18)))
    ImageDraw.Draw(im).rounded_rectangle((pad, pad, pad + w, pad + h), r, fill=fill, outline=outline, width=ow if outline else 0)
    return im
