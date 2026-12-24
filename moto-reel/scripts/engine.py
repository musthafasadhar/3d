"""Frame compositor for the moto intro reel (Skia + OpenCV). Reads timeline.json, renders a frame range."""
import cv2, json, math, os, subprocess, sys
import numpy as np, skia
W, H, FPS = 1080, 1920, 30
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
WK = os.environ.get('MOTO_WORK', os.path.join(ROOT, 'work'))
F = lambda n: skia.Typeface.MakeFromFile(f'{WK}/fonts/{n}.ttf')
TF = dict(k=F('inter-latin-900-normal'), b=F('inter-latin-800-normal'), s=F('inter-latin-700-normal'),
          i=F('instrument-serif-latin-400-italic'))
GOLD = [(255, 246, 205), (255, 212, 82), (247, 158, 22)]
TL = json.load(open(f'{WK}/timeline.json'))
clamp = lambda x, a=0., b=1.: max(a, min(b, x))
eo = lambda x: 1 - (1 - clamp(x)) ** 3
eio = lambda x: (lambda x: 3 * x * x - 2 * x ** 3)(clamp(x))
def back(x, s=1.4):
    x = clamp(x) - 1
    return 1 + (s + 1) * x ** 3 + s * x * x
col = lambda r, g, b, a=1.: skia.Color(int(r), int(g), int(b), int(255 * clamp(a)))

# ---------- video sources ----------
class Clip:
    def __init__(s, p):
        s.c = cv2.VideoCapture(p); s.fps = s.c.get(5); s.n = int(s.c.get(7)); s.i = -1; s.f = None
    def at(s, t):
        k = int(clamp(round(t * s.fps), 0, s.n - 2))
        if k == s.i: return s.f
        if k < s.i or k > s.i + 45: s.c.set(1, k); s.i = k - 1
        while s.i < k:
            s.c.grab(); s.i += 1
        ok, f = s.c.retrieve()
        if ok: s.f = f
        return s.f
CL = {}
def clip(n):
    if n not in CL: CL[n] = Clip(f'{WK}/src.mp4' if n == 'src' else f'{WK}/stock/{n}.mp4')
    return CL[n]
def fit(img, w, h, z=1., fx=.5, fy=.5, rot=0.):
    """cover-crop img to w x h, focus (fx,fy) in source fractions, extra zoom z"""
    ih, iw = img.shape[:2]; k = max(w / iw, h / ih) * z
    cx = clamp(fx * iw, w / 2 / k, iw - w / 2 / k); cy = clamp(fy * ih, h / 2 / k, ih - h / 2 / k)
    M = cv2.getRotationMatrix2D((cx, cy), rot, k); M[0, 2] += w / 2 - cx; M[1, 2] += h / 2 - cy
    return cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_CUBIC if k > 1.01 else cv2.INTER_AREA if k < .6 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

# ---------- grade ----------
x = np.arange(256) / 255.
CURVE = np.clip((.5 + (x - .5) * 1.0 + .022 * np.sin((x - .5) * 2 * np.pi)) * 1.0 - .004, 0, 1)
LUT = np.stack([np.clip(CURVE * g * 255, 0, 255) for g in (.985, .995, 1.0)], -1).astype(np.uint8)[None]
yy, xx = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32)
def up(m): return cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)
VIG = 1 - .30 * np.clip((((xx / (W / 8) - .5) / .75) ** 2 + ((yy / (H / 8) - .45) / .72) ** 2), 0, 1)
FADE = 1 - .90 * np.clip((yy / (H / 8) - .50) / .46, 0, 1) ** 1.2
def grade(img, face=None, fade=True, lift=0., sat=1., protect=0.):
    img = cv2.LUT(img, LUT)
    if sat != 1: g_ = cv2.cvtColor(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR); img = cv2.addWeighted(img, sat, g_, 1 - sat, 0)
    m = VIG * (FADE if fade else 1)
    if face and lift:   # soft power window on the face
        g8 = cv2.GaussianBlur(cv2.resize(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), (W // 8, H // 8), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, (0, 0), 1.2)
        keep = 1 - protect * np.clip((g8 - .34) / .22, 0, 1)      # bright wall behind him is left alone
        m = m * (1 + lift * keep * np.exp(-(((xx * 8 - face[0]) / 240) ** 2 + ((yy * 8 - face[1]) / 300) ** 2)))
    m = (up(m) * 256).astype(np.uint16)[..., None]
    return np.minimum((img.astype(np.uint16) * (m >> 1)) >> 7, 255).astype(np.uint8)

# ---------- speaker framing ----------
FT = np.array(TL['face'])  # t, cx, cy, h (source px, smoothed)
def speaker(t, out_t):
    sh = [s for s in TL['shots'] if s['o0'] <= out_t + .001][-1]
    st = sh['s0'] + (out_t - sh['o0'])
    img = clip('src').at(st)
    fx, fy, fh = (np.interp(st, FT[:, 0], FT[:, k]) for k in (1, 2, 3))
    p = (out_t - sh['o0']) / max(.01, sh['o1'] - sh['o0'])
    z = sh['z'] * (1 + .035 * p)
    for q in TL['punch']:
        d = out_t - q
        if 0 <= d < 1.4: z *= 1 + .07 * eo(d / .14) * (1 - eio((d - .9) / .5))
    ty = 640  # desired face height on canvas
    k = z
    cy = (fy + (H / 2 - ty) / k) / H if sh['track'] else .5
    cx = fx / W if sh['track'] else .5
    out = fit(img, W, H, z, clamp(cx), clamp(cy))
    cxp = clamp(cx * W, W / 2 / k, W - W / 2 / k); cyp = clamp(cy * H, H / 2 / k, H - H / 2 / k)
    face = ((fx - cxp) * k + W / 2, (fy - cyp) * k + H / 2)
    return grade(out, face, True, .34 + .42 * clamp((st - 55.6) / .8) * clamp((60 - st) / .8) if st < 60 else .14, .84 if st < 57 else 1., clamp((st - 55.6) / .5) if st < 60 else 0.)

# ---------- text ----------
def font(st, sz):
    f = skia.Font(TF[st], sz); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); return f
TRK = dict(k=-.052, b=-.035, s=-.02, i=-.012)
def measure(txt, st, sz):
    f = font(st, sz); return sum(f.getWidths(f.textToGlyphs(txt))) + TRK[st] * sz * (len(txt) - 1)
def grad(x0, x1, y0=0, y1=0, cs=GOLD, pos=None):
    return skia.GradientShader.MakeLinear([(x0, y0), (x1, y1)], [col(*c) for c in cs], pos)
def text(cv, txt, xl, y, st, sz, a=1., blur=0., shader=None, color=(255, 255, 255), shadow=.75, sc=1.):
    """left-aligned at xl, baseline y"""
    if a <= 0: return
    f = font(st, sz); g = f.textToGlyphs(txt); ws = f.getWidths(g); xs = []; cx_ = xl
    for w in ws: xs.append(skia.Point(cx_, y)); cx_ += w + TRK[st] * sz
    b = skia.TextBlobBuilder(); b.allocRunPos(f, g, xs); blob = b.make(); w = cx_ - xl
    cv.save()
    if sc != 1: cv.translate(xl + w / 2, y - sz * .35); cv.scale(sc, sc); cv.translate(-xl - w / 2, -y + sz * .35)
    if shadow:
        p = skia.Paint(AntiAlias=True, Color=col(0, 0, 0, a * shadow), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, sz * .075 + blur))
        cv.drawTextBlob(blob, 0, sz * .05, p)
        p = skia.Paint(AntiAlias=True, Color=col(0, 0, 0, a * shadow * .5), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, sz * .3 + blur))
        cv.drawTextBlob(blob, 0, sz * .04, p)
    p = skia.Paint(AntiAlias=True, Color=col(*color, a))
    if shader: p.setShader(shader); p.setAlphaf(a)
    if blur > .3: p.setImageFilter(skia.ImageFilters.Blur(blur, blur))
    cv.drawTextBlob(blob, 0, 0, p); cv.restore()
SZ = dict(k=128, b=70, s=58, i=80)
def caption(cv, c, t):
    """rows of words; each word racks from blur to sharp on its spoken time"""
    if not c['o0'] <= t < c['o1']: return
    al = c.get('al', 'c'); y = c['y']; rows = c['rows']
    out = clamp((c['o1'] - t) / .07)
    for r in rows:
        st = r['st']; sz = r.get('sz', SZ[st]); sp = sz * (.235 if st != 'i' else .22)
        full = sum(measure(w['t'], st, sz) for w in r['w']) + sp * (len(r['w']) - 1)
        mx = c.get('mx', 960)
        if full > mx: sz *= mx / full; sp *= mx / full; full = mx
        x0 = W / 2 - full / 2 if al == 'c' else c.get('x', 100)
        y += sz * (.86 if st == 'k' else .98); xw = x0
        sh = grad(x0, x0 + full, y - sz * .75, y + sz * .05) if st == 'k' and not r.get('white') else None
        for w in r['w']:
            p = (t - w['o'] + .06) / .16
            if p > 0:
                e = eo(p)
                text(cv, w['t'], xw, y, st, sz, min(1, p * 1.8) * out, (1 - e) * sz * .16, sh, (255, 255, 255), .8, 1.08 - .08 * e if st == 'k' else 1)
            xw += measure(w['t'], st, sz) + sp
        y += sz * .16 if st == 'k' else sz * .08

# ---------- shapes ----------
def img_card(cv, arr, x, y, w, h, r=46, a=1., rot=0, sc=1., border=True, blur=0, inner=True):
    im = skia.Image.fromarray(np.dstack([arr[..., ::-1], np.full(arr.shape[:2], 255, np.uint8)]).copy(order='C'), skia.kRGBA_8888_ColorType)
    cv.save(); cv.translate(x + w / 2, y + h / 2); cv.rotate(rot); cv.scale(sc, sc); cv.translate(-w / 2, -h / 2)
    if a < 1 or blur > .3:
        p = skia.Paint(Alphaf=a)
        if blur > .3: p.setImageFilter(skia.ImageFilters.Blur(blur, blur))
        cv.saveLayer(None, p)
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeWH(w, h), r, r)
    cv.drawRRect(rr, skia.Paint(AntiAlias=True, Color=col(0, 0, 0, .55), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 30)))
    cv.save(); cv.clipRRect(rr, True); cv.drawImageRect(im, skia.Rect.MakeWH(w, h), skia.SamplingOptions(skia.FilterMode.kLinear))
    if inner: cv.drawRect(skia.Rect.MakeWH(w, h), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, h * .45), (0, h)], [col(0, 0, 0, 0), col(0, 0, 0, .88)])))
    cv.restore()
    if border: cv.drawRRect(rr, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.5, Shader=skia.GradientShader.MakeLinear([(0, 0), (w, h)], [col(255, 220, 120, .75), col(255, 255, 255, .10), col(247, 158, 22, .55)])))
    if a < 1 or blur > .3: cv.restore()
    cv.restore()
def arc(cv, p, cx, cy, r, a0, sweep, w=7, a=1.):
    if p <= 0: return
    path = skia.Path(); path.addArc(skia.Rect.MakeLTRB(cx - r, cy - r, cx + r, cy + r), a0, sweep * eio(p))
    cv.drawPath(path, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, Shader=grad(cx - r, cx + r), Alphaf=a))
def stage(cv, t):
    """near-black stage with a warm glow and slow gold arcs"""
    cv.clear(col(7, 6, 5))
    cv.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial((W * .5, H * .42), 1050, [col(104, 60, 14, .60), col(40, 22, 6, .35), col(0, 0, 0, 0)])))
def pill(cv, txt, cx, y, a=1., dx=0., sz=40):
    if a <= 0: return
    w = measure(txt, 'b', sz) + 92; h = sz * 1.85; x = cx - w / 2 + dx
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), h / 2, h / 2)
    cv.drawRRect(rr, skia.Paint(AntiAlias=True, Color=col(12, 10, 8, .78 * a)))
    cv.drawRRect(rr, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2, Color=col(255, 206, 92, .65 * a)))
    cv.drawCircle(x + 36, y + h / 2, 8, skia.Paint(AntiAlias=True, Color=col(255, 190, 50, a)))
    text(cv, txt, x + 58, y + h * .5 + sz * .35, 'b', sz, a, 0, None, (255, 255, 255), 0)
def frame_of(v, t, w, h, k=0):
    c = v['clips'][k]; p = clamp((t - v['o0']) / (v['o1'] - v['o0'])); z0, z1 = c.get('z', [1.02, 1.10])
    im = clip(c['c']).at(c['ss'] + (t - v['o0']) * c.get('sp', 1))
    if c['c'] != 'src': im = cv2.convertScaleAbs(im, alpha=1.22, beta=4)
    f0 = c.get('f', [.5, .5]); f1 = c.get('f2', f0)          # f -> f2 pans with a moving subject
    return fit(im, w, h, z0 + (z1 - z0) * p, *(a + (b - a) * p for a, b in zip(f0, f1)))
def to_canvas(arr):
    a = np.dstack([arr[..., ::-1], np.full(arr.shape[:2], 255, np.uint8)]).copy(order='C'); s = skia.Surface(a); return a, s, s.getCanvas()

# ---------- frame ----------
def render(n):
    t = n / FPS + .002; v = next((v for v in TL['vis'] if v['o0'] <= t < v['o1']), None); k = v and v['kind']
    lt = t - v['o0'] if v else 0
    if not v or k == 'over':
        base = speaker(None, t)
        nx = next((u for u in TL['vis'] if u['kind'] != 'over' and 0 < u['o0'] - t <= .1), None)
        if nx: base = cv2.GaussianBlur(cv2.resize(base, (W // 4, H // 4)), (0, 0), 2 + (0.1 - (nx['o0'] - t)) * 70); base = cv2.resize(base, (W, H), interpolation=cv2.INTER_CUBIC)
    elif k == 'full':
        base = frame_of(v, t, W, H); e = eo(lt / .2)
        if e < 1: base = fit(base, W, H, 1 + .10 * (1 - e)); base = cv2.GaussianBlur(base, (0, 0), .1 + 9 * (1 - e))
        base = grade(base, None, True)
    elif k == 'bw':
        base = np.zeros((H, W, 3), np.uint8)
    else: base = np.zeros((H, W, 3), np.uint8)
    a, s, cv = to_canvas(base)
    if k in ('card', 'trio', 'rename', 'end'): stage(cv, t)
    if k == 'full':
        for i, L in enumerate(v.get('pills', [])):
            e = back((t - L['o']) / .28); pill(cv, L['t'], L['x'], L['y'], clamp((t - L['o']) / .12), 40 * (1 - e))
    elif k == 'bw':
        g = cv2.cvtColor(frame_of(v, t, W, H), cv2.COLOR_BGR2GRAY); sp = cv2.cvtColor(cv2.convertScaleAbs(g, alpha=1.12, beta=-22), cv2.COLOR_GRAY2BGR)
        e = eo(lt / .2); sp = grade(fit(sp, W, H, 1 + .10 * (1 - e)), None, False)      # full frame, footage keeps moving
        cv.drawImage(skia.Image.fromarray(np.dstack([sp, np.full((H, W), 255, np.uint8)]).copy(order='C'), skia.kRGBA_8888_ColorType), 0, 0)
    elif k == 'card':
        arc(cv, lt / .8, W * .5, 880, 760, 200, 95); arc(cv, (lt - .1) / .9, W * .5, 900, 800, 20, 80, 5, .6)
        w, h, y = v.get('w', 900), v.get('h', 1180), v.get('y', 330); e = eo(lt / .24)
        img_card(cv, cv2.LUT(frame_of(v, t, w, h), LUT), (W - w) / 2, y, w, h, 50, clamp(lt / .1), v.get('rot', 0) * e, .90 + .10 * e, True, (1 - e) * 14)
    elif k == 'trio':
        n_ = len(v['clips']); gap = 26; top = v.get('y', 290); hh = (v.get('h', 1330) - gap * (n_ - 1)) // n_
        for i, c in enumerate(v['clips']):
            d = lt - (c['o'] - v['o0'])
            if d <= -.05: continue
            e = eo((d + .05) / .3); sx = (-1 if i % 2 else 1) * 120 * (1 - e)
            img_card(cv, cv2.LUT(frame_of(v, t, 940, hh, i), LUT), 70 + sx, top + i * (hh + gap), 940, hh, 42, clamp((d + .05) / .12), 0, .94 + .06 * e, True, (1 - e) * 12)
            text(cv, c['t'], 118 + sx, top + i * (hh + gap) + hh - 44, 'k', 82, clamp(d / .12), (1 - eo(d / .18)) * 12, grad(118, 118 + measure(c['t'], 'k', 82), 0, 0))
    elif k == 'rename':
        bg = cv2.GaussianBlur(cv2.resize(frame_of(v, t, W, H), (W // 4, H // 4)), (0, 0), 4); bg = (cv2.resize(bg, (W, H)) * .20).astype(np.uint8)
        im = skia.Image.fromarray(np.dstack([bg[..., ::-1], np.full((H, W), 255, np.uint8)]).copy(order='C'), skia.kRGBA_8888_ColorType); cv.drawImage(im, 0, 0, skia.SamplingOptions(), skia.Paint(BlendMode=skia.BlendMode.kPlus))
        arc(cv, lt / 1., W * .5, 900, 640, 195, 150, 7); arc(cv, (lt - .15) / 1., W * .5, 900, 640, 15, 150, 7, .7)
        d2 = t - v['new']; m = eio(d2 / .32); nm = v['name']
        old = f'{nm} {v["old"]}'; sz = 104; sz *= min(1, 860 / measure(old, 'k', sz)); w = measure(old, 'k', sz); yo = 900 - 190 * m; sc = 1 - .38 * m; aa = 1 - .45 * m
        cv.save(); cv.translate(W / 2, yo); cv.scale(sc, sc)
        text(cv, old, -w / 2, 30, 'k', sz, clamp(lt / .14) * aa, (1 - eo(lt / .2)) * 16, None, (255, 255, 255))
        ds = eio((t - v['strike']) / .22)
        if ds > 0: cv.drawLine(-w / 2 - 16, -6, -w / 2 - 16 + (w + 32) * ds, -6, skia.Paint(AntiAlias=True, StrokeWidth=11, StrokeCap=skia.Paint.kRound_Cap, Color=col(236, 64, 40, 1)))
        cv.restore()
        if d2 > 0:
            e = eo(d2 / .3); w1 = measure(nm, 'i', 150); text(cv, nm, W / 2 - w1 / 2, 905, 'i', 150, clamp(d2 / .1), (1 - e) * 16)
            wd = v['neww']; sz = 190; sz *= min(1, 960 / measure(wd, 'k', sz)); w2 = measure(wd, 'k', sz); d3 = t - v['new2']; e = eo(d3 / .26)
            shx = clamp((d3 - .35) / .7); g = grad(W / 2 - w2 / 2, W / 2 + w2 / 2, 900, 1080)
            text(cv, wd, W / 2 - w2 / 2, 1075, 'k', sz, clamp(d3 / .1), (1 - e) * 26, g, sc=1.18 - .18 * e)
            if 0 < shx < 1:
                X = W / 2 - w2 / 2 + (w2 + 200) * shx - 100
                text(cv, wd, W / 2 - w2 / 2, 1075, 'k', sz, .9, 0, skia.GradientShader.MakeLinear([(X - 70, 960), (X + 70, 1000)], [col(255, 255, 255, 0), col(255, 255, 255, 1), col(255, 255, 255, 0)]), shadow=0)
    elif k == 'end':
        fr = cv2.LUT(frame_of(v, t, W, H), LUT); e = eo(lt / .3)
        im = skia.Image.fromarray(np.dstack([cv2.GaussianBlur(fr, (0, 0), .1 + 6 * (1 - e))[..., ::-1], np.full((H, W), 255, np.uint8)]).copy(order='C'), skia.kRGBA_8888_ColorType); cv.drawImage(im, 0, 0)
        cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (0, H)], [col(0, 0, 0, .72), col(0, 0, 0, .10), col(0, 0, 0, .55)])))
        nm, wd = v['name'], v['neww']; w1 = measure(nm, 'i', 128); text(cv, nm, W / 2 - w1 / 2, 330, 'i', 128, clamp(lt / .15), (1 - eo(lt / .25)) * 14)
        sz = 168; w2 = measure(wd, 'k', sz); e = eo((lt - .12) / .28); text(cv, wd, W / 2 - w2 / 2, 480, 'k', sz, clamp((lt - .12) / .1), (1 - e) * 22, grad(W / 2 - w2 / 2, W / 2 + w2 / 2, 350, 480), sc=1.12 - .12 * e)
        if v.get('sub'):
            w3 = measure(v['sub'], 'b', 48); text(cv, v['sub'], W / 2 - w3 / 2, 572, 'b', 48, clamp((lt - .45) / .2))
        f_ = clamp((v['o1'] - t) / .4)
        if f_ < 1: cv.drawColor(col(0, 0, 0, 1 - f_))
    for c in TL['caps']: caption(cv, c, t)
    if k == 'full' and v.get('flash') and lt < .1: cv.drawColor(col(255, 214, 130, .30 * (1 - lt / .1)))
    s.flushAndSubmit() if hasattr(s, 'flushAndSubmit') else None
    return a[..., :3]

if __name__ == '__main__':
    cv2.setNumThreads(1)
    if sys.argv[1] == 'still':
        for t in sys.argv[2:]:
            cv2.imwrite(f'{WK}/still_{float(t):07.2f}.jpg', cv2.resize(render(int(float(t) * FPS))[..., ::-1], (540, 960), interpolation=cv2.INTER_AREA))
    else:
        a, b, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'faster', '-crf', '20', '-threads', '1', '-g', '60', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', out], stdin=subprocess.PIPE)
        for n in range(a, b): p.stdin.write(render(n).tobytes())
        p.stdin.close(); sys.exit(p.wait())
