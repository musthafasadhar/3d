"""Animated text / graphics modelled on the reference reel's typography."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from engine import *
from engine import _safe_composite

CREAM = (247, 240, 228)
GOLD = ('grad', (255, 247, 210), (226, 176, 74))
GOLD_DEEP = ('grad', (255, 236, 170), (212, 150, 48))
RED = ('grad', (255, 108, 96), (206, 32, 44))
WHITE = (255, 255, 255)
HL = (255, 210, 90)          # caption highlight


class Base:
    behind = False
    t0 = t1 = 0

    def draw(self, can, t, person=None, plate=None):
        raise NotImplementedError


def _behind(can, layer, person, plate, region=None):
    """Composite text layer under the person (text-behind-subject)."""
    if person is None:
        can.alpha_composite(layer); return
    a = np.asarray(layer.getchannel('A'), np.float32) / 255
    m = np.asarray(person, np.float32) / 255
    if region is not None:           # only let the head/shoulders occlude, keep the rest readable
        y0, y1 = region
        ramp = np.zeros(H, np.float32); ramp[:y1] = 1
        ramp[y1:min(y1 + 120, H)] = np.linspace(1, 0, min(120, H - y1))
        m = m * ramp[:, None]
    a2 = a * (1 - m)
    l2 = layer.copy(); l2.putalpha(Image.fromarray((a2 * 255).astype(np.uint8)))
    can.alpha_composite(l2)


class Shade(Base):
    """Soft dark gradient at top (or bottom) to lift text off bright skies."""

    def __init__(self, t0, t1, top=True, strength=0.42, height=820):
        self.t0, self.t1, self.top, self.s, self.h = t0, t1, top, strength, height
        g = np.linspace(1, 0, height) ** 1.6
        a = (g * 255 * strength).astype(np.uint8)
        col = np.zeros((height, W, 4), np.uint8); col[..., 3] = a[:, None]
        self.img = Image.fromarray(col, 'RGBA')
        if not top:
            self.img = self.img.transpose(Image.FLIP_TOP_BOTTOM)

    def draw(self, can, t, **k):
        if not (self.t0 <= t < self.t1 + 0.3):
            return
        f = min(clamp((t - self.t0) / 0.25), clamp((self.t1 + 0.3 - t) / 0.3))
        im = self.img if f >= 0.99 else self.img.copy()
        if f < 0.99:
            im.putalpha(im.getchannel('A').point(lambda v: int(v * f)))
        can.alpha_composite(im, (0, 0 if self.top else H - self.h))


class Hook(Base):
    """Small light line + huge bold word (reference: 'Wanna get in / TOUCH')."""

    def __init__(self, t0, t1, small, big, y=420, big_size=250, small_size=78, fill=GOLD, behind=False,
                 region=None, small_t=None, big_t=None, small_dy=-150):
        self.t0, self.t1, self.y, self.behind, self.region = t0, t1, y, behind, region
        self.big_text = big
        self.small = Sprite(fill_sprite(text_mask(small, font('Poppins-SemiBold', small_size)), CREAM, shadow=0.55)) if small else None
        m = text_mask(big, font('Poppins-Black', big_size), tracking=-4)
        while m.width > 1010 and big_size > 60:
            big_size = int(big_size * 0.94); m = text_mask(big, font('Poppins-Black', big_size), tracking=-4)
        self.big = Sprite(fill_sprite(m, fill, shadow=0.6))
        self.small_t = small_t if small_t is not None else t0
        self.big_t = big_t if big_t is not None else t0 + 0.22
        self.small_dy = small_dy

    def draw(self, can, t, person=None, plate=None):
        out = clamp((t - self.t1) / 0.22)
        if out >= 1:
            return
        if t >= self.big_t:
            layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            u = clamp((t - self.big_t) / 0.30)
            e = ease_out_cubic(u)
            hold = clamp((t - self.big_t) / max(self.t1 - self.big_t, 0.1))
            sc = lerp(1.28, 1.0, e) * (1 + 0.035 * hold) * (1 + 0.06 * out)
            place(layer, self.big, W / 2, self.y - out * 50, scale=sc,
                  alpha=min(1, u * 2) * (1 - out), blur=(1 - e) * 14 + out * 12)
            if self.behind:
                _behind(can, layer, person, plate, self.region)
            else:
                can.alpha_composite(layer)
        if self.small and t >= self.small_t:      # the small line always stays on top (readable)
            u = clamp((t - self.small_t) / 0.32)
            e = ease_out_expo(u)
            x = lerp(-420, 0, e)
            place(can, self.small, W / 2 + x, self.y + self.small_dy - out * 40,
                  alpha=min(1, u * 2.5) * (1 - out), hblur=(1 - e) * 120, blur=out * 8)


class Punch(Hook):
    """One giant word, optional small kicker under it."""

    def __init__(self, t0, t1, big, y=430, size=230, fill=GOLD, small=None, behind=False, region=None,
                 small_below=True, small_size=70):
        super().__init__(t0, t1, small, big, y=y, big_size=size, small_size=small_size, fill=fill, behind=behind,
                         region=region, small_t=t0 + 0.18, big_t=t0, small_dy=(size * 0.62 if small_below else -size * 0.62))


class Captions(Base):
    """Reference-style small words at chest height; chunk pops in, key words in gold."""

    def __init__(self, chunks, y=1210, size=68):
        # chunks: list of (t0, t1, text) ; '*word*' marks highlight
        self.chunks = chunks
        self.t0 = chunks[0][0] if chunks else 0
        self.t1 = chunks[-1][1] if chunks else 0
        self.y, self.size = y, size
        self.cache = {}

    def sprite(self, text):
        if text in self.cache:
            return self.cache[text]
        f = font('Poppins-SemiBold', self.size)
        words = text.split()
        parts = []
        for w in words:
            hl = w.startswith('*') and w.endswith('*')
            w2 = w.strip('*')
            parts.append((w2, hl))
        space = f.getlength(' ')
        widths = [f.getlength(w) for w, _ in parts]
        tw = int(sum(widths) + space * (len(parts) - 1))
        asc, desc = f.getmetrics()
        pad = 30
        m_white = Image.new('L', (tw + pad * 2, asc + desc + pad * 2), 0)
        m_gold = m_white.copy()
        dw, dg = ImageDraw.Draw(m_white), ImageDraw.Draw(m_gold)
        x = pad
        for (w, hl), ww in zip(parts, widths):
            (dg if hl else dw).text((x, pad), w, font=f, fill=255)
            x += ww + space
        full = ImageChops.lighter(m_white, m_gold)
        spr = fill_sprite(full, (0, 0, 0), shadow=0.75, shadow_blur=7, shadow_off=(0, 4))
        # recolour body
        body_w = Image.new('RGBA', full.size, WHITE + (0,)); body_w.putalpha(m_white)
        body_g = Image.new('RGBA', full.size, HL + (0,)); body_g.putalpha(m_gold)
        spr.alpha_composite(body_w); spr.alpha_composite(body_g)
        s = Sprite(spr)
        self.cache[text] = s
        return s

    def draw(self, can, t, **k):
        for a, b, txt in self.chunks:
            if a <= t < b:
                u = clamp((t - a) / 0.16)
                sc = lerp(0.78, 1.0, ease_out_back(u, 2.0))
                place(can, self.sprite(txt), W / 2, self.y + (1 - ease_out_cubic(u)) * 18, scale=sc,
                      alpha=min(1, u * 3))
                return


class Pill(Base):
    """Glass UI pill (reference: phone-number call pill / DM card)."""

    def __init__(self, t0, t1, label, value, y, icon='timer', accent=(255, 196, 70)):
        self.t0, self.t1, self.y, self.icon, self.accent = t0, t1, y, icon, accent
        self.label, self.value = label, value
        fl, fv = font('Poppins-Medium', 46), font('Poppins-Bold', 54)
        lw, vw = fl.getlength(label), fv.getlength(value)
        self.w = int(150 + lw + 40 + vw + 60); self.h = 124
        self.fl, self.fv, self.lw = fl, fv, lw

    def draw(self, can, t, plate=None, **k):
        if t >= self.t1 + 0.3:
            return
        u = clamp((t - self.t0) / 0.35); e = ease_out_back(u, 1.4)
        out = clamp((t - self.t1) / 0.25)
        w, h = self.w, self.h
        x0 = int(W / 2 - w / 2); y0 = int(self.y - h / 2 + (1 - ease_out_cubic(u)) * 70 - out * 30)
        alpha = min(1, u * 2.5) * (1 - out)
        if alpha <= 0:
            return
        # frosted glass: blur what is underneath
        region = can.crop((x0, y0, x0 + w, y0 + h)).filter(ImageFilter.GaussianBlur(18))
        glass = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        glass.alpha_composite(region)
        tint = Image.new('RGBA', (w, h), (18, 18, 20, 150)); glass.alpha_composite(tint)
        d = ImageDraw.Draw(glass)
        d.rounded_rectangle((1, 1, w - 2, h - 2), h // 2, outline=(255, 255, 255, 70), width=2)
        # icon circle
        cx, cy, r = 66, h // 2, 38
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=self.accent + (255,))
        prog = clamp((t - self.t0 - 0.15) / 0.6)
        if self.icon == 'timer':
            d.ellipse((cx - 22, cy - 20, cx + 22, cy + 24), outline=(25, 25, 25, 255), width=5)
            d.line((cx - 7, cy - 30, cx + 7, cy - 30), fill=(25, 25, 25, 255), width=5)
            ang = -90 + 360 * prog
            d.line((cx, cy + 2, cx + 14 * math.cos(math.radians(ang)), cy + 2 + 14 * math.sin(math.radians(ang))),
                   fill=(25, 25, 25, 255), width=5)
        d.text((130, h / 2), self.label, font=self.fl, fill=(235, 235, 235, 255), anchor='lm')
        d.text((130 + self.lw + 40, h / 2 + 2), self.value, font=self.fv, fill=self.accent + (255,), anchor='lm')
        mask = rounded_mask(w, h, h // 2)
        a = ImageChops.multiply(mask, glass.getchannel('A')).point(lambda v: int(v * alpha))
        glass.putalpha(a)
        sc = lerp(0.85, 1.0, e)
        if abs(sc - 1) > 0.003:
            g2 = glass.resize((int(w * sc), int(h * sc)), Image.BICUBIC)
            _safe_composite(can, g2, int(W / 2 - g2.width / 2), int(y0 + (h - g2.height) / 2))
        else:
            _safe_composite(can, glass, x0, y0)


class Badge(Base):
    """Small rounded label (e.g. 'MISTAKE #1')."""

    def __init__(self, t0, t1, text, y, fill=(214, 36, 48), fg=(255, 255, 255), size=44, x=W / 2):
        self.t0, self.t1, self.y, self.x = t0, t1, y, x
        f = font('Poppins-Bold', size)
        tw = int(f.getlength(text)); asc, desc = f.getmetrics()
        w, h = tw + 64, asc + desc + 26
        img = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0))
        sh = Image.new('L', img.size, 0); ImageDraw.Draw(sh).rounded_rectangle((20, 26, 20 + w, 26 + h), h // 2, fill=110)
        img.putalpha(sh.filter(ImageFilter.GaussianBlur(10)))
        body = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(body)
        d.rounded_rectangle((20, 20, 20 + w, 20 + h), h // 2, fill=fill + (255,))
        d.text((20 + w / 2, 20 + h / 2), text, font=f, fill=fg + (255,), anchor='mm')
        img.alpha_composite(body)
        self.spr = Sprite(img)

    def draw(self, can, t, **k):
        if not (self.t0 <= t < self.t1 + 0.25):
            return
        u = clamp((t - self.t0) / 0.3); out = clamp((t - self.t1) / 0.25)
        place(can, self.spr, self.x, self.y, scale=lerp(0.6, 1, ease_out_back(u, 2.2)) * (1 - 0.15 * out),
              alpha=min(1, u * 3) * (1 - out))


class Strokes(Base):
    """Line-art that draws itself on (reference: phone outline icon)."""

    def __init__(self, t0, t1, paths, width=10, color=CREAM, draw_time=0.7, glow=True):
        self.t0, self.t1, self.paths, self.width, self.color, self.dt = t0, t1, paths, width, color, draw_time
        self.lens = [np.sum(np.hypot(*np.diff(np.array(p), axis=0).T)) for p in paths]
        self.glow = glow

    def draw(self, can, t, **k):
        if not (self.t0 <= t < self.t1 + 0.3):
            return
        prog = ease_in_out(clamp((t - self.t0) / self.dt))
        out = clamp((t - self.t1) / 0.3)
        layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        for p, L in zip(self.paths, self.lens):
            p = np.array(p, np.float32); target = L * prog; acc = 0
            pts = [tuple(p[0])]
            for a, b in zip(p, p[1:]):
                seg = float(np.hypot(*(b - a)))
                if acc + seg <= target:
                    pts.append(tuple(b)); acc += seg
                else:
                    f = (target - acc) / max(seg, 1e-6); pts.append(tuple(a + (b - a) * f)); break
            if len(pts) > 1:
                d.line(pts, fill=self.color + (255,), width=self.width, joint='curve')
                for q in (pts[0], pts[-1]):
                    r = self.width / 2; d.ellipse((q[0] - r, q[1] - r, q[0] + r, q[1] + r), fill=self.color + (255,))
        if out > 0:
            layer.putalpha(layer.getchannel('A').point(lambda v: int(v * (1 - out))))
        if self.glow:
            sh = layer.getchannel('A').filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * 0.5))
            s = Image.new('RGBA', (W, H), (0, 0, 0, 0)); s.putalpha(sh)
            can.alpha_composite(s, (0, 4))
        can.alpha_composite(layer)


def wave_paths(cx, cy, n=3, length=520, amp=26, gap=70, phase=0.0):
    out = []
    for k in range(n):
        y = cy + (k - (n - 1) / 2) * gap
        xs = np.linspace(cx - length / 2, cx + length / 2, 60)
        ys = y + amp * np.sin((xs - xs[0]) / length * 2 * math.pi * 1.5 + phase + k * 0.8)
        out.append(list(zip(xs, ys)))
    return out


def crack_paths(cx, cy, seed=7, scale=1.0):
    rng = np.random.default_rng(seed)
    paths = []
    main = [(cx, cy)]
    x, y = cx, cy
    for _ in range(9):
        x += rng.uniform(25, 55) * scale; y += rng.uniform(-30, 40) * scale; main.append((x, y))
    paths.append(main)
    for i in (2, 4, 6):
        bx, by = main[i]; br = [(bx, by)]
        for _ in range(4):
            bx += rng.uniform(10, 35) * scale; by += rng.uniform(15, 45) * scale * (1 if i % 4 else -1); br.append((bx, by))
        paths.append(br)
    x, y = cx, cy; back = [(x, y)]
    for _ in range(6):
        x -= rng.uniform(25, 50) * scale; y += rng.uniform(-35, 30) * scale; back.append((x, y))
    paths.append(back)
    return paths


class EndCard(Base):
    """Blurred backdrop with stacked typography (reference end card)."""

    def __init__(self, t0, t1, lines):
        self.t0, self.t1, self.lines = t0, t1, lines
        self.sprites = []
        for txt, style in lines:
            if style == 'big':
                s = fill_sprite(text_mask(txt, font('Poppins-Black', 150), tracking=-3), GOLD, shadow=0.55)
            elif style == 'mid':
                s = fill_sprite(text_mask(txt, font('Poppins-SemiBold', 64)), CREAM, shadow=0.5)
            else:
                s = fill_sprite(text_mask(txt, font('Poppins-Medium', 44)), (220, 220, 220), shadow=0.5)
            self.sprites.append((Sprite(s), style))

    def draw(self, can, t, **k):
        if t < self.t0:
            return
        u = clamp((t - self.t0) / 0.5)
        bl = can.filter(ImageFilter.GaussianBlur(int(2 + 26 * ease_in_out(u))))
        dark = Image.new('RGBA', (W, H), (8, 8, 10, int(120 * ease_in_out(u))))
        bl.alpha_composite(dark)
        can.paste(bl)
        y = 760
        for i, (s, style) in enumerate(self.sprites):
            ui = clamp((t - self.t0 - 0.2 - i * 0.12) / 0.35)
            hgt = s.img.height
            place(can, s, W / 2, y + hgt / 2 + (1 - ease_out_cubic(ui)) * 40, alpha=ui, blur=(1 - ui) * 8)
            y += hgt - (40 if style == 'big' else 10)
