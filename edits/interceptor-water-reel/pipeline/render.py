"""Timeline renderer. Usage: python render.py edit_module out.mp4 [start_s end_s] [--preview]"""
import sys, importlib, subprocess, math, time
sys.path.insert(0, '/tmp/claude-0/s/862156480309/scratchpad/tools')
from engine import *
from engine import _safe_composite

RAW = '/root/.claude/uploads/714536cf-aa13-5a8e-be2d-fb617d9578f4/0bccfd77-VID-20261221-WA0035.mp4'
SEGMODEL = '/tmp/claude-0/s/862156480309/scratchpad/selfie_multiclass.tflite'


# ---------------------------------------------------------------- segmentation
class Segmenter:
    def __init__(self):
        import mediapipe as mp
        from mediapipe.tasks import python as mpt
        from mediapipe.tasks.python import vision
        self.mp = mp
        opts = vision.ImageSegmenterOptions(base_options=mpt.BaseOptions(model_asset_path=SEGMODEL),
                                            output_confidence_masks=True)
        self.seg = vision.ImageSegmenter.create_from_options(opts)
        self.prev = None

    def person(self, native):
        r = self.seg.segment(self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=np.ascontiguousarray(native)))
        m = 1 - np.squeeze(r.confidence_masks[0].numpy_view()).astype(np.float32)
        m = np.clip((m - 0.35) / 0.4, 0, 1)
        if self.prev is not None and self.prev.shape == m.shape:
            m = 0.55 * m + 0.45 * self.prev          # temporal smoothing
        self.prev = m
        return m


# ---------------------------------------------------------------- timeline helpers
def kf(keys, t):
    """keys: list of (t, value) sorted; smooth interpolation (ease in-out)."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = ease_in_out((t - t0) / max(t1 - t0, 1e-6))
            if isinstance(v0, tuple):
                return tuple(lerp(a, b, u) for a, b in zip(v0, v1))
            return lerp(v0, v1, u)
    return keys[-1][1]


class Layer:
    """A video item on the timeline: base clip or b-roll."""

    def __init__(self, d, t0):
        self.d = d
        self.t0 = t0
        self.dur = d['dur'] if 'dur' in d else d['src_out'] - d['src_in']
        self.t1 = t0 + self.dur
        self.speed = d.get('speed', 1.0)
        self.src = None

    def frame(self, t):
        if self.src is None:
            self.src = Source(RAW, self.d['src_in'], 0.1 if self.d.get('freeze') else self.dur * self.speed + 0.3)
        i = int(round((t - self.t0) * FPS * self.speed))
        return self.src.frame(i)

    def zoom(self, t):
        u = (t - self.t0) / max(self.dur, 1e-6)
        d = self.d
        if 'zk' in d:   # explicit keyframes in local seconds: (t, (scale, cx, cy))
            return kf(d['zk'], t - self.t0)
        s0, s1 = d.get('z', (1.0, 1.06))
        c0 = d.get('c0', (0.5, 0.45)); c1 = d.get('c1', c0)
        e = u  # linear slow push like a gimbal drift
        return (lerp(s0, s1, e), lerp(c0[0], c1[0], e), lerp(c0[1], c1[1], e))

    def close(self):
        if self.src:
            self.src.close(); self.src = None


def build(edit):
    base, t = [], 0.0
    for c in edit.CLIPS:
        L = Layer(c, t); base.append(L); t = L.t1
    total = t
    brolls = [Layer(b, b['t']) for b in edit.BROLL]
    return base, brolls, total


def transition_fx(img, t, cuts):
    """Apply whip/zoom transitions around cut points. cuts: list of (time, kind, dir)."""
    for tc, kind, sgn in cuts:
        dt = t - tc
        if kind == 'whip' and -0.17 < dt < 0.17:
            u = 1 - abs(dt) / 0.17          # 0..1 peak at the cut
            amt = ease_in_out(u)
            shift = int(sgn * amt * W * 0.22 * (1 if dt < 0 else -1))
            img = Image.fromarray(np.roll(np.asarray(img), -shift, 1))
            img = directional_blur(img, sgn * amt * 240, n=11)
        elif kind == 'zoom' and -0.14 < dt < 0.14:
            u = 1 - abs(dt) / 0.14
            img = zoom_blur(img, 0.16 * ease_in_out(u), n=8)
            s = 1 + 0.10 * ease_in_out(u)
            bw, bh = W / s, H / s
            img = img.resize((W, H), Image.BILINEAR, box=((W - bw) / 2, (H - bh) / 2, (W + bw) / 2, (H + bh) / 2))
        elif kind == 'vwhip' and -0.17 < dt < 0.17:
            u = 1 - abs(dt) / 0.17
            amt = ease_in_out(u)
            shift = int(sgn * amt * H * 0.18 * (1 if dt < 0 else -1))
            img = Image.fromarray(np.roll(np.asarray(img), -shift, 0))
            img = directional_blur(img, 0, sgn * amt * 260, n=11)
    return img


def shake(t, shakes):
    """Small impact shake offsets (dx, dy, scale)."""
    dx = dy = 0.0; sc = 1.0
    for ts, amp in shakes:
        dt = t - ts
        if 0 <= dt < 0.35:
            k = math.exp(-dt * 12)
            dx += amp * k * math.sin(dt * 90); dy += amp * 0.6 * k * math.cos(dt * 77)
            sc += 0.03 * k * (amp / 14)
    return dx, dy, sc


def render(edit, out, a=None, b=None, preview=False):
    base, brolls, total = build(edit)
    a = a or 0.0; b = min(b or total, total)
    cuts = []
    for L in base[1:]:
        k = L.d.get('tin', 'cut')
        if k != 'cut':
            cuts.append((L.t0, k, L.d.get('dir', 1)))
    for B in brolls:
        for when, key in ((B.t0, 'tin'), (B.t1, 'tout')):
            k = B.d.get(key, 'cut')
            if k != 'cut':
                cuts.append((when, k, B.d.get('dir', 1)))
    texts = edit.make_texts()
    seg = Segmenter() if any(getattr(x, 'behind', False) for x in texts) else None
    outw, outh = (W // 2, H // 2) if preview else (W, H)
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{outw}x{outh}',
           '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast' if preview else 'slow',
           '-crf', '23' if preview else '15', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n0, n1 = int(round(a * FPS)), int(round(b * FPS))
    t_start = time.time()
    for n in range(n0, n1):
        t = n / FPS
        # ---- base layer
        L = next((x for x in base if x.t0 <= t < x.t1), base[-1])
        for x in base:
            if x is not L and x.src and (x.t1 < t - 0.5):
                x.close()
        native = L.frame(t)
        s, cx, cy = L.zoom(t)
        dx, dy, sc = shake(t, edit.SHAKES)
        img = reframe(grade(native), s * sc, cx + dx / 478 / s, cy + dy / 850 / s)
        mask_native, mask_zoom = native, (s * sc, cx + dx / 478 / s, cy + dy / 850 / s)
        # ---- full-frame b-roll
        full = [B for B in brolls if B.t0 <= t < B.t1 and B.d.get('mode', 'full') == 'full']
        for B in brolls:
            if B.src and t > B.t1 + 0.1:
                B.close()
        covered = False
        for B in full:
            nb = B.frame(t)
            bs, bcx, bcy = B.zoom(t)
            img = reframe(grade(nb, sat=B.d.get('sat', 1.16)), bs * sc, bcx, bcy)
            covered = True
        img = transition_fx(img, t, cuts)
        ra = 0.0
        for a0, a1, a2, a3, st in getattr(edit, 'RED_MASK', []):
            if a0 <= t < a3:
                ra = max(ra, st * (ease_in_out(clamp((t - a0) / max(a1 - a0, 1e-3))) if t < a1 else
                                   1.0 if t < a2 else 1 - ease_in_out(clamp((t - a2) / max(a3 - a2, 1e-3)))))
        fl = sum(st * math.exp(-(t - t0) / dc * 3) for t0, st, dc in getattr(edit, 'RED_FLASH', []) if t0 <= t < t0 + dc * 2)
        if ra > 0.004 or fl > 0.004:
            img = red_mask(img, ra, min(fl, 0.8))
        can = img.convert('RGBA')
        # ---- pip cards
        for B in brolls:
            if B.d.get('mode') == 'pip' and B.t0 <= t < B.t1:
                draw_pip(can, B, t)
        # ---- text
        person = None
        for tx in texts:
            if tx.t0 - 0.01 <= t < tx.t1 + 0.6:
                if getattr(tx, 'behind', False) and not covered:
                    if person is None:
                        person = person_mask(seg, mask_native, *mask_zoom)
                    tx.draw(can, t, person=person, plate=img)
                else:
                    tx.draw(can, t)
        frame = np.asarray(can.convert('RGB'), np.float32)
        # ---- light leaks
        for tl, dur in edit.LEAKS:
            if tl <= t < tl + dur:
                frame = screen(frame, light_leak((t - tl) / dur, seed=int(tl * 10)))
        # ---- fade in/out
        if t < 0.0:
            pass
        fo = getattr(edit, 'FADE_OUT', None)
        if fo and t > total - fo:
            frame *= clamp((total - t) / fo)
        out_fr = finish(frame)
        if preview:
            out_fr = np.asarray(Image.fromarray(out_fr).resize((outw, outh), Image.BILINEAR))
        enc.stdin.write(out_fr.tobytes())
        if n % 60 == 0:
            el = time.time() - t_start
            print(f'{t:6.2f}/{b:.2f}s  {(n - n0 + 1) / max(el, 1e-3):.1f} fps', flush=True)
    enc.stdin.close(); enc.wait()
    for x in base + brolls:
        x.close()
    return total


def person_mask(seg, native, s, cx, cy):
    m = seg.person(native)
    h, w = m.shape
    pil = Image.fromarray((m * 255).astype(np.uint8))
    bw, bh = w / s, h / s
    x0 = clamp(cx * w - bw / 2, 0, w - bw); y0 = clamp(cy * h - bh / 2, 0, h - bh)
    mm = pil.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + bw, y0 + bh)).filter(ImageFilter.GaussianBlur(2))
    return mm


def draw_pip(can, B, t):
    d = B.d
    u_in = clamp((t - B.t0) / 0.35); u_out = clamp((B.t1 - t) / 0.3)
    nb = B.frame(t)
    bs, bcx, bcy = B.zoom(t)
    pw, ph = d.get('size', (560, 720))
    g = grade(nb, sat=1.16)
    h, w = g.shape[:2]
    # crop to card aspect
    ar = pw / ph
    bw = w / bs; bh = bw / ar
    if bh > h / bs:
        bh = h / bs; bw = bh * ar
    x0 = clamp(bcx * w - bw / 2, 0, w - bw); y0 = clamp(bcy * h - bh / 2, 0, h - bh)
    card = Image.fromarray((g * 255).astype(np.uint8)).resize((pw, ph), Image.LANCZOS, box=(x0, y0, x0 + bw, y0 + bh))
    card = card.filter(ImageFilter.UnsharpMask(1.5, 50, 2)).convert('RGBA')
    mask = rounded_mask(pw, ph, d.get('radius', 46))
    # venetian-stripe reveal (as in the reference)
    stripes = Image.new('L', (pw, ph), 0)
    dr = ImageDraw.Draw(stripes)
    nst = 14; sh = ph / nst
    p = ease_out_cubic(u_in) * ease_out_cubic(u_out)
    for k in range(nst):
        local = clamp(p * 1.6 - k / nst * 0.6)
        hh = sh * local
        y = k * sh
        dr.rectangle((0, y, pw, y + hh + 1), fill=255)
    a = ImageChops.multiply(mask, stripes)
    card.putalpha(a)
    # white rim + shadow
    rim = Image.new('RGBA', (pw + 12, ph + 12), (0, 0, 0, 0))
    rm = rounded_mask(pw + 12, ph + 12, d.get('radius', 46) + 6)
    rm = ImageChops.multiply(rm, stripes.resize((pw + 12, ph + 12)))
    shadow = Image.new('RGBA', (pw + 80, ph + 80), (0, 0, 0, 0))
    shm = Image.new('L', (pw + 80, ph + 80), 0); shm.paste(rm, (34, 46))
    shadow.putalpha(shm.filter(ImageFilter.GaussianBlur(22)).point(lambda v: int(v * 0.45)))
    white = Image.new('RGBA', rim.size, (250, 246, 238, 255)); white.putalpha(rm)
    cxp, cyp = d.get('pos', (W * 0.5, H * 0.36))
    sc = lerp(0.9, 1.0, ease_out_back(u_in, 1.2))
    comp = Image.new('RGBA', shadow.size, (0, 0, 0, 0))
    comp.alpha_composite(shadow); comp.alpha_composite(white, (34, 34)); comp.alpha_composite(card, (40, 40))
    if abs(sc - 1) > 0.003:
        comp = comp.resize((int(comp.width * sc), int(comp.height * sc)), Image.BICUBIC)
    rot = d.get('rot', 0)
    if rot:
        comp = comp.rotate(rot, Image.BICUBIC, expand=True)
    _safe_composite(can, comp, int(cxp - comp.width / 2), int(cyp - comp.height / 2))


if __name__ == '__main__':
    mod = importlib.import_module(sys.argv[1])
    args = [x for x in sys.argv[3:] if not x.startswith('--')]
    a = float(args[0]) if args else None
    b = float(args[1]) if len(args) > 1 else None
    tot = render(mod, sys.argv[2], a, b, preview='--preview' in sys.argv)
    print('timeline total', round(tot, 3))
