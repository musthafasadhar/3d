"""v7 — original video untouched (no wall replace), Inter Tight gold captions (soft shadow, no extrusion) behind the speaker,
full-screen 3D motion-graphics b-roll (reference style), client pages, hook-heavy first 15 s, full sound design.
Run: python3 edit5.py [--stills t1,t2] [--chunk a b out.mp4] [--audio]   (times = OUTPUT seconds)
"""
import sys, os, subprocess, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from PIL import Image
from engine import W, H, FPS, D, Canvas, grain, clamp, ease_out_cubic, ease_in_cubic, ease_in_out, ease_out_back, reframe
from edit3 import CLIPS, TL, O, framing_at
from studio5 import Studio, PLATE
from type7 import *
from mg7 import Shard, paper
from scenes7 import SCENES, end_card, end_bg
import audio as A
import soundfile as sf

SRC = f"{D}/src.mp4"
OUT = f"{D}/render7"

# ------------------------------------------------------------------ talking-head captions (source times)
class Cap:
    def __init__(self, t_in, t_out, hero, t_hero, pre=(), post=(), size=200, strike=None):
        self.t_in, self.t_out, self.hero, self.t_hero, self.pre, self.post, self.size, self.strike = t_in, t_out, hero, t_hero, list(pre), list(post), size, strike

CAPS = [
    Cap(0.00, 2.28, "talent", 0.94, pre=[("in Rayalaseema,", 0.16)], post=[("is never missing", 1.66)], size=215),
    Cap(4.55, 7.46, "support?", 6.44, pre=[("to execute it,", 4.76), ("how many get", 5.72)], size=190),
    Cap(12.44, 15.36, "ideas", 13.36, pre=[("that's why", 12.58)], post=[("stay just ideas", 13.94)], size=220, strike=14.80),
    Cap(15.74, 18.22, "sunday", 16.34, pre=[("that's why this", 16.14)], post=[("we're hosting a", 16.70)], size=235),
    Cap(20.00, 21.70, "hi!", 20.12, post=[("this is us", 20.36)], size=170),
    Cap(21.80, 23.66, "2 years", 22.44, pre=[("for the past", 21.82)], size=205),
    Cap(35.34, 36.55, "founders", 35.84, pre=[("our team backs", 35.38)], size=200),
    Cap(40.24, 42.94, "full support", 42.00, pre=[("and more, with our team's", 41.46)], size=180),
    Cap(43.12, 46.74, "& leave", 45.38, pre=[("we don't just listen,", 44.10), ("suggest", 44.36)], post=[("that's not us", 46.40)], strike=46.38),
    Cap(46.96, 50.06, "with you", 48.06, pre=[("your business,", 47.14)], post=[("we build it", 48.62)]),
    Cap(50.42, 53.56, "selected", 50.80, post=[("startups & businesses", 51.38)]),
    Cap(57.78, 60.00, "commitment", 58.86, pre=[("bring your idea &", 57.88)], post=[("that's all it takes", 59.58)], size=175),
    Cap(60.58, 63.46, "market", 61.94, pre=[("let's run your brand", 60.72), ("in the", 61.70)], post=[("together", 62.62)]),
    Cap(63.58, 64.98, "together", 64.32, pre=[("let's build", 63.62)], size=215),
]
PRE_Y, HERO_Y, POST_Y = 215, 350, 478

# hook flybys over the talking head: (src time, from, to, size, y)
FLYBYS = [(0.90, (1450, 160), (-500, 380), 380), (6.36, (-450, 120), (1500, 320), 340), (13.30, (1450, 300), (-450, 120), 360),
          (16.30, (-500, 260), (1550, 80), 420), (42.0, (1450, 160), (-500, 360), 320), (64.28, (-450, 140), (1500, 300), 360)]
IMPACTS = [0.0, 16.34, 64.32]          # camera shake moments (source)

def serif_row(cv, items, y, to, size=62):
    sprs = [serif(t, size) for t, _ in items]; gap = size * 0.30
    total = sum(glyph_w(s) for s in sprs) + gap * (len(sprs) - 1)
    fit = min(1.0, 960 / max(total, 1)); x = 540 - total * fit / 2
    for s, (_, tw) in zip(sprs, items):
        l = to - O(tw); gw = glyph_w(s) * fit
        if l >= 0:
            k = ease_out_cubic(clamp(l / 0.26))
            cv.paste(s, x + gw / 2, y + (1 - k) * 16, scale=fit, alpha=k, blur=int(round(6 * (1 - clamp(l / 0.18)))))
        x += gw + gap * fit

def draw_caption(cb, cf, to, c):
    a0, a1 = O(c.t_in), O(c.t_out)
    if to < a0 - 0.02 or to > a1 + 0.16: return
    kout = ease_in_cubic((to - a1) / 0.16) if to > a1 else 0.0
    lt = to - O(c.t_hero)
    if lt >= 0:
        spr, sc, al, bl = hero_anim(c.hero, c.size, lt)
        fit = min(1.0, 980 / glyph_w(spr))
        fy = HERO_Y + (c.size - 200) * 0.25 + math.sin(lt * 2.0) * 3
        cb.paste(spr, 540, fy - 30 * kout, scale=fit * sc * (1 - 0.05 * kout), alpha=al * (1 - kout), blur=max(bl, int(10 * kout)))
        if c.strike is not None and to > O(c.strike):
            qq = ease_out_cubic(clamp((to - O(c.strike)) / 0.26)); gw = glyph_w(spr) * fit
            d = cf.draw(); x0 = 540 - gw / 2 - 20
            d.line((x0, fy + 16, x0 + (gw + 40) * qq, fy - 6), fill=(150, 34, 30, int(240 * (1 - kout))), width=16)
    if kout < 1:
        tmp = Canvas()
        if c.pre: serif_row(tmp, c.pre, PRE_Y, to)
        if c.post: serif_row(tmp, c.post, POST_Y + (c.size - 200) * 0.3, to)
        cf.paste(tmp.im, 540, 960, alpha=1 - kout, blur=int(8 * kout)) if kout > 0 else cf.im.alpha_composite(tmp.im)

def scene_weights(to):
    """[(scene, weight)], th_weight. Adjacent scenes (gap < 0.4 s) dissolve straight into each other."""
    ws = []
    for i, sc in enumerate(SCENES):
        a, b = O(sc.t_in), O(sc.t_out)
        prev_adj = i > 0 and a - O(SCENES[i - 1].t_out) < 0.4
        next_adj = i + 1 < len(SCENES) and O(SCENES[i + 1].t_in) - b < 0.4
        if prev_adj: a = (a + O(SCENES[i - 1].t_out)) / 2
        if next_adj: b = (b + O(SCENES[i + 1].t_in)) / 2
        w = clamp((to - (a - 0.1)) / 0.2) * (1 - clamp((to - (b - 0.1)) / 0.2))
        if w > 0: ws.append((sc, w, prev_adj and to < a + 0.1, next_adj and to > b - 0.1))
    if not ws: return [], 1.0
    tot = sum(w for _, w, *_ in ws)
    adj = any(p or n for _, _, p, n in ws)
    th = 0.0 if adj else 1 - min(1.0, tot)
    return [(sc, w / tot if adj else w) for sc, w, *_ in ws], th

def scene_mix(to):
    ws, th = scene_weights(to)
    return (ws, 1 - th)

def shake(to):
    dx = dy = 0.0
    for t in IMPACTS:
        l = to - O(t)
        if 0 <= l < 0.35: d = (1 - l / 0.35) ** 2; dx += 14 * d * math.sin(l * 90); dy += 10 * d * math.cos(l * 70)
    return dx, dy

def th_framing(ts, to):
    z, cx, cy = framing_at(ts)
    if to < 0.45: z *= 1 + 0.30 * (1 - ease_out_cubic(to / 0.45))     # opening slam-in
    return z, cx, cy

# ------------------------------------------------------------------ render
def render(path, t_from=0.0, t_to=None, stills=None):
    t_to = TL.dur if t_to is None else t_to
    cap = cv2.VideoCapture(SRC); sfps = cap.get(cv2.CAP_PROP_FPS); cur_idx = -1; cur = None
    frames = [round(t * FPS) for t in stills] if stills else range(int(round(t_from * FPS)), int(round(t_to * FPS)))
    ff = None
    if not stills:
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    st = Studio(); last_src = None; last_body = None
    for n, i in enumerate(frames):
        to = i / FPS; tail = to >= TL.body
        ts, ci = TL.src(min(to, TL.body - 1e-3))
        sc, mix = ([], 0.0) if tail else scene_mix(to)
        img = None
        if (mix < 0.999 and not tail) or (tail and last_body is None):
            want = int(round(ts * sfps))
            if last_src is None or want != last_src + 1: st.reset()
            if stills or want < cur_idx or want - cur_idx > 60:
                start = max(want - 4, 0) if stills else want
                cap.set(cv2.CAP_PROP_POS_FRAMES, start); cur_idx = start - 1
            while cur_idx < want:
                ok, f = cap.read(); cur_idx += 1
                if ok: cur = f
                if stills and cur_idx < want: st(cur, cur_idx / sfps)
            last_src = want
            _, wall, _ = st(cur, ts); raw = cur.astype(np.float32)      # v7: original wall, untouched (matte only for text-behind-head)
            z, cx, cy = th_framing(ts, to); sh = shake(to)
            img = reframe(raw, z, cx, cy, shift=sh); wall = reframe(wall, z, cx, cy, shift=sh)
            if tail: last_body = img
            else:
                cb, cf = Canvas(), Canvas()
                for c in CAPS: draw_caption(cb, cf, to, c)
                for t, p0, p1, size in FLYBYS:
                    l = to - O(t)
                    if -0.01 < l < 0.8: Shard(p0, p1, size, 0.0, 0.75, spin=(1.2, 2.0, 3.0)).draw(cf, l)
                img = cb.over(img, under_mask=wall)
                img = cf.over(img)
        else:
            last_src = None
        if tail:
            img = last_body
            q = ease_out_cubic((to - TL.body) / 0.5)
            pp = end_bg(to - TL.body)
            img = cv2.GaussianBlur(img, (0, 0), 0.5 + 30 * q) * (1 - q) + pp * q
            ce = Canvas(); end_card(ce, to - TL.body - 0.25); img = ce.over(img)
        elif mix > 0:
            if len(sc) == 2:     # scene -> scene defocus dissolve
                (s1, w1), (s2, w2) = sc
                m1 = cv2.GaussianBlur(s1.render(to), (0, 0), 0.5 + 22 * (1 - w1))
                m2 = cv2.GaussianBlur(s2.render(to), (0, 0), 0.5 + 22 * (1 - w2))
                mg = m1 * w1 + m2 * w2
            else:
                mg = sc[0][0].render(to)
            if mix < 1 and img is not None:     # defocus dissolve (reference transition)
                th = cv2.GaussianBlur(img, (0, 0), 0.5 + 22 * mix)
                mgb = cv2.GaussianBlur(mg, (0, 0), 0.5 + 22 * (1 - mix))
                zz = 1.06 - 0.06 * mix
                mgb = cv2.warpAffine(mgb, cv2.getRotationMatrix2D((W / 2, H / 2), 0, zz), (W, H), borderMode=cv2.BORDER_REFLECT)
                img = th * (1 - mix) + mgb * mix
            else:
                img = mg
        img = img + grain(i) * 2.0
        out = np.clip(img, 0, 255).astype(np.uint8)
        if stills: cv2.imwrite(f"{path}_{to:06.2f}.jpg", out[::2, ::2])
        else: ff.stdin.write(out.tobytes())
        if n % 120 == 0: print(f"{os.path.basename(path)} frame {i} t={to:.2f}", flush=True)
    if ff: ff.stdin.close(); ff.wait()

# ------------------------------------------------------------------ sound design
def _env(n, a, d): t = np.arange(n) / A.SR; return np.clip(t / a, 0, 1) * np.exp(-t / d)
def st2(y): return np.stack([y, y], 1).astype(np.float32)
def sfx_pop():
    n = int(0.09 * A.SR); t = np.arange(n) / A.SR
    f = 1400 * np.exp(-t / 0.018) + 380
    return st2(np.sin(2 * np.pi * np.cumsum(f) / A.SR) * _env(n, 0.001, 0.025) * 0.55)
def sfx_hit():
    rng = np.random.default_rng(1); n1 = int(0.16 * A.SR); from scipy.signal import butter, sosfilt
    w = sosfilt(butter(2, [700, 5000], "band", fs=A.SR, output="sos"), rng.normal(0, 1, n1)) * np.linspace(0, 1, n1) ** 2.2 * 0.5
    n2 = int(0.22 * A.SR); t = np.arange(n2) / A.SR
    f = 170 * np.exp(-t / 0.05) + 55
    body = np.sin(2 * np.pi * np.cumsum(f) / A.SR) * _env(n2, 0.001, 0.07)
    click = rng.normal(0, 1, n2) * _env(n2, 0.0005, 0.004) * 0.6
    return st2(np.concatenate([w, body * 0.95 + click]))
def sfx_stamp():
    rng = np.random.default_rng(5); n = int(0.2 * A.SR); t = np.arange(n) / A.SR
    f = 120 * np.exp(-t / 0.03) + 60
    y = np.sin(2 * np.pi * np.cumsum(f) / A.SR) * _env(n, 0.0008, 0.05) + rng.normal(0, 1, n) * _env(n, 0.0005, 0.008) * 0.5
    return st2(y * 0.9)
def sfx_swoosh(d=0.42, seed=2):
    rng = np.random.default_rng(seed); n = int(d * A.SR); from scipy.signal import butter, sosfilt
    y = rng.normal(0, 1, n); out = np.zeros(n)
    for i in range(0, n, 512):
        fc = 400 + 3200 * math.sin(math.pi * i / n)
        out[i:i + 512] = sosfilt(butter(2, [fc * 0.6, min(fc * 1.6, 20000)], "band", fs=A.SR, output="sos"), y[i:i + 512])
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
    level = np.full(n, -19.0); level = np.where(t >= TL.body - 0.1, -12.5, level)
    k = int(0.5 * A.SR); level = np.convolve(np.pad(level, (k, k), mode="edge"), np.ones(k) / k, "same")[k:-k]
    fade = np.clip((dur - 0.3 - t) / 1.6, 0, 1) * np.clip(t / 0.05, 0, 1)
    m = m * A.db(level)[:, None] * A.duck_curve(vbus, -7)[:, None] * fade[:, None]
    fx = np.zeros((n, 2), np.float32)
    POP, HIT, SW, CH, TK, STP = sfx_pop(), sfx_hit(), sfx_swoosh(), sfx_chime(), sfx_tick(), sfx_stamp()
    SW2 = sfx_swoosh(0.3, 7)
    SWIPE, IMPACT, RISER = sfx("swipe"), sfx("impact"), sfx("riser")
    P = lambda clip, ts, g: A.place(fx, clip, O(ts), g)
    hp = 0.16
    # talking-head captions
    for c in CAPS:
        for _, tw in c.pre + c.post: P(POP, tw, -15)
        A.place(fx, HIT, O(c.t_hero) - hp, -10)
        if c.strike is not None: P(SWIPE, c.strike, -12)
    for tt, *_ in FLYBYS: A.place(fx, SW2, O(tt) - 0.05, -15)
    # opening slam + sunday riser/impact + final impact
    A.place(fx, IMPACT, 0.0, -14); A.place(fx, SW, 0.0, -16)
    A.place(fx, RISER, O(16.34) - 1.5, -19); P(IMPACT, 16.34, -14)
    # scene transitions
    for sc in SCENES:
        A.place(fx, SW, O(sc.t_in) - 0.2, -13); A.place(fx, SW * 0.6, O(sc.t_out) - 0.15, -18)
    cues = [  # (src time, clip, dB)
        (2.82, POP, -15), (3.05, POP, -12), (3.64 - hp, HIT, -9), (3.70, CH, -13), (3.88, POP, -15),
        (7.76, POP, -15), (8.0, POP, -13), (8.12 - hp, HIT, -10), (8.57, STP, -11), (9.95, POP, -13), (10.12 - hp, HIT, -10), (10.57, STP, -11),
        (10.3, POP, -16), (10.75, POP, -13), (10.88 - hp, HIT, -10), (11.33, STP, -11), (11.42, POP, -16),
        (18.26, SW2, -14), (18.30, POP, -15), (18.94 - hp, HIT, -9), (19.30, POP, -15),
        (23.70, POP, -15), (23.72, SW2, -14), (24.10, CH, -12), (25.20 - hp, HIT, -9), (25.32, POP, -15),
        (26.90, SW2, -13), (27.10, POP, -15), (27.40, CH, -12), (27.60 - hp, HIT, -9), (28.05, STP, -10), (28.20, POP, -15),
        (29.06, POP, -15), (29.30, SW2, -13), (30.50, SW2, -13), (31.30, SW * 0.7, -17), (32.66 - hp, HIT, -9), (33.92, POP, -15),
        (36.20, POP, -15), (53.75, SW2, -14), (53.90, POP, -15), (54.38 - hp, HIT, -9), (55.72, POP, -15),
        (56.24, IMPACT, -12), (56.62, STP, -10), (56.82, POP, -15),
    ]
    for ts, clip, g in cues: A.place(fx, clip, O(ts), g)
    for j in range(16): A.place(fx, TK, O(25.20) + j * 0.05, -18)
    for j in range(7): A.place(fx, TK, O(32.66) + j * 0.08, -17)
    for tt in (36.60, 37.32, 38.00, 38.88, 39.50): A.place(fx, POP, O(tt) - 0.1, -13); A.place(fx, HIT, O(tt) - hp, -11)
    A.place(fx, RISER, O(56.24) - 1.4, -20)
    # end card
    e = TL.body + 0.25
    A.place(fx, SW, TL.body - 0.1, -13); A.place(fx, POP, e, -15); A.place(fx, HIT, e + 0.15 - hp, -9); A.place(fx, POP, e + 0.5, -15)
    for i in range(10): A.place(fx, POP, e + 0.75 + i * 0.07, -18)
    for i in range(2): A.place(fx, SW2, e + 1.32 + i * 0.15, -17); A.place(fx, POP, e + 1.4 + i * 0.15, -14)
    A.place(fx, HIT, e + 1.9 - hp, -11); A.place(fx, CH, e + 2.5, -12)
    mix = vbus + m + fx
    tmp = path + ".raw.wav"; sf.write(tmp, np.clip(mix, -1, 1), A.SR); A.loudnorm_file(tmp, path, -14); os.remove(tmp)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(f"body {TL.body:.2f}s total {TL.dur:.2f}s")
    if "--stills" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--stills") + 1].split(",")]
        render(f"{OUT}/st", stills=ts); sys.exit()
    if "--chunk" in sys.argv:
        i = sys.argv.index("--chunk"); render(sys.argv[i + 3], float(sys.argv[i + 1]), float(sys.argv[i + 2])); sys.exit()
    if "--audio" in sys.argv:
        build_audio(f"{OUT}/mix.wav"); sys.exit()
