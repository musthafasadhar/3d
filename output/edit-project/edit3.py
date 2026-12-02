"""v3 edit — clean 'minimal studio' kinetic style (light grey seamless, Poppins hero words,
b-roll card walls behind the speaker, iOS notifications, pill chips, perspective grid).
All cue times are SOURCE seconds unless noted.
Run: python3 edit3.py [--stills t1,t2] [--chunk a b out.mp4] [--audio]
"""
import sys, os, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from engine import W, H, FPS, D, Timeline, Canvas, reframe, grain, clamp, ease_out_cubic, ease_in_cubic, ease_in_out
from style3 import *
from studio import studio
import audio as A
import soundfile as sf

SRC = f"{D}/src.mp4"
GAPS = json.load(open(f"{D}/gaps.json"))
def build_clips(end=64.98, pin=0.07, pout=0.06):
    clips, a = [], 0.0
    for g0, g1 in GAPS:
        if g0 >= end: break
        clips.append((a, g0 + pout)); a = g1 - pin
    clips.append((a, end)); return [(round(x, 3), round(y, 3)) for x, y in clips if y - x > 0.1]
CLIPS = build_clips()
TAIL = 4.2
TL = Timeline(CLIPS, TAIL)
O = TL.out

# ------------------------------------------------------------------ framing (src t, zoom, cx, cy) — head-top lands ~y430
WIDE, MID, CLOSE = (1.02, 545, 880), (1.13, 560, 860), (1.30, 575, 815)
FRAMING = [(0.00, MID), (2.30, WIDE), (4.55, CLOSE), (12.44, MID), (15.78, WIDE), (18.20, MID), (20.00, CLOSE),
           (21.82, WIDE), (24.60, MID), (26.90, WIDE), (32.60, CLOSE), (35.38, WIDE), (40.28, MID), (43.16, CLOSE),
           (47.00, MID), (50.46, WIDE), (53.74, MID), (56.10, CLOSE), (57.82, MID), (60.62, WIDE), (63.55, CLOSE)]
PUNCH = [0.94, 3.64, 6.44, 16.34, 25.32, 32.66, 48.06, 56.24, 58.86, 64.32]

def framing_at(ts):
    k = FRAMING[0]
    for f in FRAMING:
        if f[0] <= ts + 1e-6: k = f
    t0, (z, cx, cy) = k[0], k[1]
    z *= 1 + 0.012 * min(ts - t0, 4.0)
    for tp in PUNCH:
        if 0 <= ts - tp < 0.5: z *= 1 + 0.035 * (1 - (ts - tp) / 0.5) ** 2
    return z, cx, cy

# ------------------------------------------------------------------ type (hero sandwich), drawn BEHIND the speaker
P = Phrase
PHRASES = [
    P(0.00, 2.28, "Talent", 0.94, pre=[("Rayalaseema has", 0.16)], post=[("no shortage of it.", 1.66)], align="L", y=205),
    P(2.32, 4.52, "Idea", 3.64, pre=[("but when a business", 2.82)], post=[("comes...", 3.88)], align="R", y=205, arc=3.70),
    P(4.55, 7.46, "Support?", 6.44, pre=[("to execute it,", 4.76), ("how many get", 5.72)], align="C", y=205),
    P(12.44, 15.36, "Ideas", 13.36, pre=[("that's why", 12.58)], post=[("stay just ideas.", 13.94)], align="L", y=205, strike=14.80),
    P(15.74, 18.22, "Sunday", 16.34, pre=[("that's why this", 16.14)], post=[("for aspiring founders", 16.70)], align="C", y=180, size=220),
    P(18.24, 19.98, "Meetup", 18.94, pre=[("a special", 18.32)], align="R", y=205),
    P(21.80, 24.62, "2 Years", 22.44, pre=[("for the past", 21.82)], post=[("Mila Innovations", 23.76)], align="L", y=205),
    P(24.62, 26.48, "33", 25.20, pre=[("we've completed", 24.66)], post=[("projects", 25.32)], align="C", y=165, size=250, count=33),
    P(26.86, 29.00, "Media", 28.14, pre=[("and now our new", 27.22)], post=[("just launched.", 28.40)], align="R", y=205),
    P(32.60, 34.82, "7 Clients", 32.66, pre=[("serving", 32.62)], post=[("and counting.", 33.92)], align="C", y=205, count=7),
    P(35.34, 36.55, "Selected", 35.38, post=[("founders get", 35.84)], align="C", y=205),
    P(40.24, 42.94, "Full Support", 42.00, pre=[("all backed by our team's", 41.46)], align="C", y=205),
    P(43.12, 46.74, "& Leave", 45.38, pre=[("we don't just listen,", 44.10), ("suggest", 44.36)], post=[("not us.", 46.40)], align="L", y=205, strike=46.38),
    P(46.96, 50.06, "With You", 48.06, pre=[("your business,", 47.14)], post=[("we build it.", 48.62)], align="R", y=205, arc=48.62),
    P(50.42, 53.56, "Selected", 50.80, post=[("startups & businesses", 51.38)], align="L", y=205),
    P(55.40, 57.62, "₹0", 56.24, pre=[("we charge", 55.72)], post=[("you pay only after.", 56.90)], align="C", y=150, size=270),
    P(57.78, 60.00, "Commitment", 58.86, pre=[("bring your idea &", 57.88)], post=[("that's all.", 59.58)], align="C", y=205),
    P(60.58, 63.46, "Market", 61.94, pre=[("your brand,", 60.72), ("live in the", 61.32)], post=[("together.", 62.62)], align="L", y=205),
    P(63.58, 64.98, "Together", 64.32, pre=[("let's build", 63.62)], align="C", y=205, arc=64.32),
]
LINES = [Line(20.00, 21.70, [("hi,", "it", 20.12), ("this is", "it", 20.36), ("us.", "semi", 20.80)], y=300, size=72)]

# ------------------------------------------------------------------ b-roll: walls of playing cards behind him, bubbles, fullscreen
CW, CH = 280, 498
def wall_a(cv, lt, out_at):     # talent wall (opening)
    cards = [(253, 120, 760, CW, CH, 0.00, 2), (3257, 1040, 700, CW, CH, 0.08, 1), (1800, 140, 1290, CW, CH, 0.16, 3),
             (6364, 1010, 1250, CW, CH, 0.22, 2), (9087, 420, 760, CW, CH, 0.30, 4), (9180, 720, 760, CW, CH, 0.36, 1),
             (8842, 1310, 980, CW, CH, 0.44, 2)]
    card_wall(cv, lt, cards, out_at=out_at, drift=-38)
def wall_meet(cv, lt, out_at):
    cards = [(46750, 130, 780, CW, CH, 0.00, 2), (4547, 1000, 760, CW, CH, 0.10, 1), (5609, 140, 1300, CW, CH, 0.20, 2),
             (4813, 990, 1290, CW, CH, 0.28, 3), (46680, 1290, 1020, CW, CH, 0.36, 1)]
    card_wall(cv, lt, cards, out_at=out_at, drift=-34)
def wall_web(cv, lt, out_at):
    cards = [(3257, 135, 880, CW, CH, 0.0, 4), (8842, 985, 860, CW, CH, 0.12, 1), (4801, 150, 1390, CW, CH, 0.24, 2), (253, 990, 1380, CW, CH, 0.32, 6)]
    card_wall(cv, lt, cards, out_at=out_at, drift=-30)
def wall_startups(cv, lt, out_at):
    cards = [(5679, 125, 780, CW, CH, 0.0, 1), (9180, 1000, 760, CW, CH, 0.1, 5), (36908, 140, 1300, CW, CH, 0.2, 1),
             (6364, 990, 1290, CW, CH, 0.3, 6), (9124, 1290, 1000, CW, CH, 0.38, 1)]
    card_wall(cv, lt, cards, out_at=out_at, drift=-36)
def wall_brand(cv, lt, out_at):
    cards = [(46680, 130, 800, CW, CH, 0.0, 3), (3257, 1000, 780, CW, CH, 0.1, 7), (5679, 150, 1320, CW, CH, 0.2, 4),
             (9124, 980, 1310, CW, CH, 0.3, 4), (4813, 1300, 1050, CW, CH, 0.38, 5)]
    card_wall(cv, lt, cards, out_at=out_at, drift=-32)
def bulb(cv, lt, out_at): bubble(cv, lt, 47241, 860, 640, 250, out_at=out_at, cs=1.0); small_bubble(cv, lt, 700, 520, 70, 0.25); small_bubble(cv, lt, 1000, 820, 46, 0.4)
def brands(cv, lt, out_at):
    for i, (cid, x, y, d, dl) in enumerate([(4801, 190, 640, 230, 0.0), (46750, 900, 600, 250, 0.7), (8842, 150, 1080, 190, 1.7), (9124, 940, 1060, 200, 2.4)]):
        bubble(cv, lt, cid, x, y, d, delay=dl, out_at=out_at, cs=1 + i)
    small_bubble(cv, lt, 330, 470, 60, 0.4); small_bubble(cv, lt, 780, 470, 44, 1.1); small_bubble(cv, lt, 1010, 870, 70, 2.0)
    s = word_sprite("partnering with brands", "it", 50); g, al, _ = reveal(s, lt - 2.2, 0.2)
    if g is not None: paste_tl(cv, g, (W - s.width + 48) / 2, 300, al * (1 - clamp((lt - out_at + 0.2) / 0.2)))
def grid33(cv, lt, out_at): grid_floor(cv, lt, 540, 505, w=1250, depth=300, out_at=out_at)
def grid0(cv, lt, out_at): grid_floor(cv, lt, 540, 525, w=1250, depth=300, out_at=out_at)

BEHIND_GFX = [(0.00, 2.28, wall_a), (3.50, 4.52, bulb), (18.30, 19.98, wall_meet), (24.70, 26.48, grid33), (29.00, 32.58, brands),
              (38.80, 42.94, wall_web), (50.42, 53.56, wall_startups), (56.10, 57.62, grid0), (60.58, 63.46, wall_brand)]

# front graphics (pills, notifications)
def g_meetpills(cv, lt, out_at):
    for i, (lab, ic, dl) in enumerate([("This Sunday", "cal", 0.0), ("Rayalaseema", "pin", 0.55), ("Aspiring founders", "people", 1.1)]):
        pill(cv, lt, lab, ic, 60, 1470 + i * 112, delay=dl, out_at=out_at)
def g_services(cv, lt, out_at):
    items = [("Research", "search", 36.60), ("Marketing", "mega", 37.32), ("Branding", "star", 38.00), ("Website", "web", 38.88), ("Apps", "app", 39.50)]
    for i, (lab, ic, t) in enumerate(items):
        col, row = i % 2, i // 2
        pill(cv, lt, lab, ic, 70 + col * 480, 250 + row * 118, delay=t - 36.55, out_at=out_at, w=420)
def g_pay(cv, lt, out_at):
    notification(cv, lt, "Payment received", "₹25,000 credited · your first revenue", "Your first revenue", 540, 330, out_at=out_at, app="pay")
def g_seats(cv, lt, out_at): pass

FRONT_GFX = [(15.95, 18.22, g_meetpills), (36.55, 40.20, g_services), (53.74, 55.36, g_pay)]

# full-screen cutaways: (src_in, src_out, [(src_t, clip_id, clip_start)], notifications)
CUTAWAY = (7.76, 12.42, [(7.76, 34180, 1.0), (8.98, 5601, 2.0), (10.86, 25575, 1.5)])
NOTIFS = [  # (src_t, sender, msg, label)
    (7.80, "Dad", "Business?? First get a proper job.", "No money"),
    (8.98, "Friends", "Bro, too busy this month. Sorry!", "No team"),
    (10.88, "Developer", "App quote: ₹2,50,000 + hosting", "No tech"),
]

# ------------------------------------------------------------------ helpers
def in_cut(ts): return CUTAWAY[0] <= ts < CUTAWAY[1]

def draw_cutaway(img, to, ts):
    a0, a1 = O(CUTAWAY[0]), O(CUTAWAY[1])
    k = clamp((to - a0) / 0.12) * clamp((a1 - to) / 0.12)
    if k <= 0: return img
    seg = [s for s in CUTAWAY[2] if s[0] <= ts + 1e-6][-1] if ts >= CUTAWAY[2][0][0] else CUTAWAY[2][0]
    lt = to - O(seg[0])
    fr = clip(seg[1], seg[2]).at(lt)
    img = fullscreen_broll(img, fr, k, zoom=1.0 + 0.05 * clamp(lt / 2.0), dark=0.28)
    cv = Canvas()
    for i, (t, snd, msg, lab) in enumerate(NOTIFS):
        nxt = NOTIFS[i + 1][0] if i + 1 < len(NOTIFS) else CUTAWAY[1]
        l = to - O(t)
        if l < 0 or to > O(nxt) + 0.05: continue
        notification(cv, l, snd, msg, None, 540, 700, out_at=O(nxt) - O(t))
        s = word_sprite(lab, "heroX", 150, color=(255, 255, 255), tracking=-0.03)
        g, al, sc = reveal(s, l - 0.25, 0.2, hero=True)
        if g is not None:
            ex = 1 - clamp((l - (O(nxt) - O(t)) + 0.08) / 0.1)
            cv.paste(g, 540, 940, scale=min(1, 960 / (s.width - 48)) * sc, alpha=al * ex)
    return cv.over(img)

def end_card(cv, lt):
    if lt < 0: return
    def hero(txt, y, t, size=150, col=INKC, f="hero"):
        s = word_sprite(txt, f, size, color=col, tracking=-0.035); g, al, sc = reveal(s, lt - t, 0.25, hero=True)
        if g is not None: cv.paste(g, 540, y, scale=min(1, 980 / (s.width - 48)) * sc, alpha=al)
    def small(txt, y, t, size=50):
        s = word_sprite(txt, "it", size); g, al, _ = reveal(s, lt - t, 0.2)
        if g is not None: cv.paste(g, 540, y, alpha=al)
    small("this time, only", 470, 0.0)
    hero("10 Founders", 580, 0.15, 165)
    small("for our first cohort", 690, 0.45)
    # seats
    for i in range(10):
        l = lt - 0.7 - i * 0.07
        if l < 0: continue
        k = ease_out_back(l / 0.4, 2.0); x = 540 + (i - 4.5) * 84
        d = cv.draw(); r = 26 * k
        d.ellipse((x - r, 800 - r, x + r, 800 + r), fill=INKC + (255,))
    for i, (lab, ic) in enumerate([("Sunday Meetup", "cal"), ("Rayalaseema", "pin")]):
        pill(cv, lt, lab, ic, 95 + i * 470, 935, delay=1.3 + i * 0.15, w=420)
    # CTA (dark pill)
    l = lt - 1.8
    if l >= 0:
        k = ease_out_back(l / 0.45, 1.6); a = clamp(l / 0.15)
        f = f3("semi", 46); txt = "DM “FOUNDER” to apply"; tw = int(f.getlength(txt)); w, h = tw + 120, 120
        im = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((40, 50, 40 + w, 50 + h), h // 2, fill=(0, 0, 0, 80))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(16))); dd = ImageDraw.Draw(im)
        dd.rounded_rectangle((40, 40, 40 + w, 40 + h), h // 2, fill=INKC + (255,))
        dd.text((40 + w / 2, 40 + h / 2), txt, font=f, fill=(255, 255, 255, 255), anchor="mm")
        cv.paste(im, 540, 1110, scale=0.85 + 0.15 * k, alpha=a)
    small("everyone's welcome at the meetup", 1235, 2.2, 42)

# ------------------------------------------------------------------ render
def render(path, t_from=0.0, t_to=None, stills=None):
    t_to = TL.dur if t_to is None else t_to
    cap = cv2.VideoCapture(SRC); sfps = cap.get(cv2.CAP_PROP_FPS); cur_idx = -1; cur = None
    frames = [round(t * FPS) for t in stills] if stills else range(int(round(t_from * FPS)), int(round(t_to * FPS)))
    ff = None
    if not stills:
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    last_body = None
    for n, i in enumerate(frames):
        to = i / FPS; tail = to >= TL.body
        ts, _ = TL.src(min(to, TL.body - 1e-3))
        if not tail or last_body is None:
            want = int(round(ts * sfps))
            if stills or want < cur_idx or want - cur_idx > 60:
                cap.set(cv2.CAP_PROP_POS_FRAMES, want); ok, cur = cap.read(); cur_idx = want
            while cur_idx < want:
                ok, f = cap.read(); cur_idx += 1
                if ok: cur = f
            z, cx, cy = framing_at(ts)
            img, wall = studio(reframe(cur, z, cx, cy))
            if tail: last_body = (img, wall)
        else:
            img, wall = last_body
        if tail:   # end card: soft push + blur of the studio frame (stays light)
            q = ease_out_cubic((to - TL.body) / 0.6)
            img = cv2.GaussianBlur(img, (0, 0), 0.5 + 30 * q); img = img * (1 - q) + (img * 0.25 + np.array([214, 218, 222], np.float32) * 0.75) * q
        else:
            # behind-subject layer
            cb = Canvas()
            for ti, tt, fn in BEHIND_GFX:
                a0, a1 = O(ti), O(tt)
                if a0 - 0.05 <= to <= a1 + 0.4: fn(cb, to - a0, a1 - a0)
            cf = Canvas()
            for p in PHRASES: p.draw(cb, to, O, front=cf)
            for l in LINES: l.draw(cf, to, O)
            img = cb.over(img, under_mask=wall)
            # front layer
            for ti, tt, fn in FRONT_GFX:
                a0, a1 = O(ti), O(tt)
                if a0 - 0.05 <= to <= a1 + 0.4: fn(cf, to - a0, a1 - a0)
            img = cf.over(img)
            if in_cut(ts) or O(CUTAWAY[0]) - 0.02 <= to <= O(CUTAWAY[1]) + 0.13: img = draw_cutaway(img, to, ts)
        if tail:
            ce = Canvas(); end_card(ce, to - TL.body - 0.35); img = ce.over(img)
        img = img + grain(i) * 3.0
        out = np.clip(img, 0, 255).astype(np.uint8)
        if stills: cv2.imwrite(f"{path}_{to:06.2f}.jpg", out[::2, ::2])
        else: ff.stdin.write(out.tobytes())
        if n % 120 == 0: print(f"{os.path.basename(path)} frame {i} t={to:.2f}", flush=True)
    if ff: ff.stdin.close(); ff.wait()

# ------------------------------------------------------------------ sound
def tone(freqs, dur, decay, gain=0.5):
    t = np.arange(int(dur * A.SR)) / A.SR; y = sum(np.sin(2 * np.pi * f * t) * np.exp(-t / decay) for f in freqs) / len(freqs)
    y *= np.clip(t / 0.003, 0, 1); return np.stack([y, y], 1).astype(np.float32) * gain
def sfx(name): return A.load(f"{D}/sfx/{name}.wav")
def build_audio(path):
    dur = TL.dur + 0.3; n = int(dur * A.SR); t = np.arange(n) / A.SR
    src = A.load(SRC)
    vox = A.voice_chain(A.cut_dialogue(src, CLIPS)); vox = vox / (np.abs(vox).max() + 1e-9) * 0.7
    vbus = np.zeros((n, 2), np.float32); vbus[:len(vox)] = vox[:n]
    mus = A.load(f"{D}/music/Inspired.mp3")
    off = 2.0
    m = mus[int(off * A.SR):int(off * A.SR) + n]; m = np.pad(m, ((0, n - len(m)), (0, 0)))
    level = np.full(n, -21.0)
    level = np.where((t >= O(7.76)) & (t < O(12.42)), -25.0, level)
    level = np.where(t >= TL.body - 0.1, -13.0, level)
    k = int(0.5 * A.SR); level = np.convolve(np.pad(level, (k, k), mode="edge"), np.ones(k) / k, "same")[k:-k]
    fade = np.clip((dur - 0.3 - t) / 1.6, 0, 1) * np.clip(t / 0.25, 0, 1)
    m = m * A.db(level)[:, None] * A.duck_curve(vbus, -7)[:, None] * fade[:, None]
    dip = 1 - 0.8 * np.exp(-((t - (O(15.78) - 0.1)) / 0.2) ** 2); m *= dip[:, None]
    fx = np.zeros((n, 2), np.float32)
    S = {k_: sfx(k_) for k_ in ["whoosh", "whoosh_long", "impact", "riser", "pop", "click", "swipe", "ding", "revswell"]}
    tick = tone([2400, 3600], 0.06, 0.012, 0.35); bloop = tone([880, 1320], 0.25, 0.06, 0.3)
    chime = np.concatenate([tone([1318, 2637], 0.12, 0.05, 0.3), tone([1760, 3520], 0.5, 0.12, 0.3)])
    for p in PHRASES:
        A.place(fx, S["pop"], O(p.t_hero) - 0.01, -24)
        for _, tw in p.pre + p.post: A.place(fx, tick, O(tw), -24)
        if p.strike is not None: A.place(fx, S["swipe"], O(p.strike), -17)
        if p.arc is not None: A.place(fx, S["whoosh"], O(p.arc) - 0.1, -26)
    for ti, tt, fn in BEHIND_GFX:
        if fn.__name__.startswith("wall"): A.place(fx, S["whoosh_long"], O(ti) - 0.15, -22)
    for i in range(4): A.place(fx, bloop, O(29.00) + [0, 0.7, 1.7, 2.4][i], -20)
    A.place(fx, bloop, O(3.5), -20)
    for dl in (0.0, 0.55, 1.1): A.place(fx, tick, O(15.95) + dl, -16)
    for tt in (36.60, 37.32, 38.00, 38.88, 39.50): A.place(fx, tick, O(tt) - 36.55 + O(36.55) - O(36.55), -15)
    for t_, *_ in NOTIFS: A.place(fx, chime, O(t_) + 0.02, -15)
    A.place(fx, S["whoosh"], O(7.76) - 0.15, -18); A.place(fx, S["whoosh"], O(12.42) - 0.15, -20)
    A.place(fx, S["riser"], O(15.78) - 1.4, -21); A.place(fx, S["impact"], O(16.34), -14)
    A.place(fx, chime, O(53.74) + 0.02, -13); A.place(fx, S["impact"], O(56.24), -15)
    A.place(fx, S["impact"], O(25.20), -20); A.place(fx, S["impact"], O(32.66), -21)
    A.place(fx, S["revswell"], TL.body - 1.5, -18); A.place(fx, S["impact"], TL.body + 0.4, -12)
    for i in range(10): A.place(fx, tick, TL.body + 0.35 + 0.7 + i * 0.07, -20)
    A.place(fx, S["pop"], TL.body + 0.35 + 1.8, -16)
    mix = vbus + m + fx
    tmp = path + ".raw.wav"; sf.write(tmp, np.clip(mix, -1, 1), A.SR); A.loudnorm_file(tmp, path, -14); os.remove(tmp)

if __name__ == "__main__":
    os.makedirs(f"{D}/render3", exist_ok=True)
    print(f"body {TL.body:.2f}s total {TL.dur:.2f}s")
    if "--stills" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--stills") + 1].split(",")]
        render(f"{D}/render3/st", stills=ts); sys.exit()
    if "--chunk" in sys.argv:
        i = sys.argv.index("--chunk"); render(sys.argv[i + 3], float(sys.argv[i + 1]), float(sys.argv[i + 2])); sys.exit()
    if "--audio" in sys.argv:
        build_audio(f"{D}/render3/mix.wav"); sys.exit()
