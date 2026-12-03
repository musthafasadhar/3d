"""The edit: Rayalaseema Founders Meetup reel.
All caption / graphic times are SOURCE seconds (from the Telugu dialogue) unless marked OUT.
Run:  python3 edit.py [--preview START END] [--stills t1,t2,...]
"""
import sys, json, subprocess, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gfx import *
import audio as A
import soundfile as sf

SRC = f"{D}/src.mp4"
OUT = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else f"{D}/render/final.mp4"

# ------------------------------------------------------------------ cut list (dead air removed)
GAPS = json.load(open(f"{D}/gaps.json"))
PAD_IN, PAD_OUT = 0.07, 0.06
def build_clips(end=64.98):
    clips, a = [], 0.0
    for g0, g1 in GAPS:
        if g0 >= end: break
        clips.append((a, g0 + PAD_OUT)); a = g1 - PAD_IN
    clips.append((a, end)); return [(round(x, 3), round(y, 3)) for x, y in clips if y - x > 0.1]
CLIPS = build_clips()
TAIL = 3.4                      # end-card hold after "let's build together"
TL = Timeline(CLIPS, TAIL)
O = TL.out                      # source -> output time

# ------------------------------------------------------------------ framing (source time, zoom, cx, cy)
WIDE, MID, CLOSE, XCU = (1.04, 560, 900), (1.24, 585, 820), (1.45, 590, 770), (1.72, 600, 735)
FRAMING = [
    (0.00, MID), (2.30, WIDE), (4.55, CLOSE), (7.76, XCU), (8.95, MID), (10.86, CLOSE), (12.44, WIDE),
    (15.78, CLOSE), (17.40, WIDE), (20.00, MID), (21.82, WIDE), (24.60, CLOSE), (26.90, MID), (28.80, WIDE),
    (35.38, WIDE), (40.28, MID), (43.16, CLOSE), (44.40, XCU), (47.00, MID), (50.46, WIDE), (53.74, CLOSE),
    (55.30, XCU), (57.82, MID), (60.62, WIDE), (63.55, CLOSE),
]
PUNCH = [0.94, 3.64, 6.44, 13.94, 16.34, 18.94, 25.32, 32.66, 46.38, 48.62, 54.38, 56.24, 58.86, 64.32]

# background treatment (source time ranges): (t0, t1, darken, desat)
MOOD = [(7.6, 15.3, 0.42, 0.55), (42.9, 46.6, 0.30, 0.35), (50.4, 57.5, 0.18, 0.15)]

NAME = None   # speaker's name for the intro caption (Whisper heard "Ashwan"; set the exact spelling to show it)

# ------------------------------------------------------------------ caption styles
STY = {"s": ("med", 54, WHITE), "m": ("xbold", 86, WHITE), "b": ("black", 150, LIME), "B": ("black", 196, LIME),
       "r": ("black", 150, RED), "w": ("black", 150, WHITE), "i": ("serif", 96, WHITE), "il": ("serif", 104, LIME)}
# block: (src_in, src_out, y, [[(text, style, src_time, fx)], ...])
def L(*words): return list(words)
CAPS = [
    (0.10, 2.25, 1330, [L(("no shortage of", "s", 1.66, "")), L(("TALENT", "B", 0.94, ""))]),
    (2.32, 4.50, 1330, [L(("when a", "s", 2.82, ""), ("business", "i", 3.08, "")), L(("IDEA", "B", 3.64, "")), L(("comes...", "s", 3.88, ""))]),
    (4.55, 7.42, 1360, [L(("to execute it,", "s", 4.76, "")), L(("how many get", "m", 5.72, "")), L(("SUPPORT?", "b", 6.44, ""))]),
    (12.44, 15.30, 1330, [L(("that's why", "s", 12.58, "")), L(("ideas", "i", 13.36, ""), ("stay", "m", 14.36, "")), L(("JUST IDEAS", "r", 13.94, ""))]),
    (15.80, 19.95, 1390, [L(("for aspiring", "s", 16.70, ""), ("founders", "il", 17.52, "")), L(("a special", "s", 18.32, "")), L(("MEETUP", "B", 18.94, ""))]),
    (20.00, 21.35, 1380, [L(("hi,", "il", 20.12, ""))] + ([L(("this is", "s", 20.36, "")), L((NAME, "m", 20.96, ""))] if NAME else [])),
    (21.85, 26.35, 1400, [L(("in just", "s", 21.90, ""), ("2 years", "il", 22.44, "")), L(("projects", "m", 25.32, "")), L(("DELIVERED", "w", 25.72, ""))]),
    (26.95, 31.15, 1400, [L(("and our new", "s", 26.95, ""), ("media wing", "il", 27.54, "")), L(("STARTED", "w", 28.40, ""))]),
    (31.20, 34.70, 1400, [L(("partnering with", "s", 31.20, "")), L(("BRANDS", "b", 31.44, "")), L(("serving", "i", 33.90, ""))]),
    (35.40, 40.20, 1530, [L(("for", "s", 35.40, ""), ("selected founders", "il", 35.84, ""))]),
    (40.28, 42.80, 1530, [L(("our team's", "s", 41.46, ""), ("full support", "il", 42.00, ""))]),
    (42.90, 46.62, 1350, [L(("we don't just", "s", 42.90, "")), L(("listen,", "m", 44.10, ""), ("suggest", "m", 44.36, "strike:46.38")), L(("& LEAVE.", "r", 45.38, "strike:46.46"))]),
    (47.00, 49.95, 1350, [L(("your business", "m", 47.14, "")), L(("with you,", "il", 48.06, "")), L(("we", "s", 48.45, ""), ("BUILD", "B", 48.62, ""))]),
    (50.46, 53.45, 1420, [L(("we select", "il", 50.80, "")), L(("startups & businesses", "s", 51.38, ""))]),
    (53.74, 57.50, 1350, [L(("₹0", "B", 56.24, "")), L(("until your", "s", 53.74, ""), ("first revenue", "il", 53.90, ""))]),
    (57.82, 59.90, 1360, [L(("bring your", "s", 57.88, ""), ("IDEA", "b", 58.26, "")), L(("+ COMMITMENT", "w", 58.86, ""))]),
    (60.62, 63.40, 1380, [L(("we run your", "s", 60.62, "")), L(("BRAND", "B", 60.72, "")), L(("in the market", "i", 61.94, ""))]),
    (63.55, 64.98, 1540, [L(("let's", "i", 63.62, ""), ("build", "b", 63.98, "")), L(("TOGETHER", "B", 64.32, ""))]),
]

# behind-the-subject titles (drawn only over the wall): (src_in, src_out, text, y, size)
BEHIND = [(0.05, 2.25, "RAYALASEEMA", 610, 205), (16.20, 18.85, "SUNDAY", 560, 330)]

# graphics cues (src_in, src_out, fn, kwargs) ; fn gets (canvas, lt, out_at=...)
def G_pills(cv, lt, out_at):
    problem_pills(cv, lt, [("No money to start", 0.0), ("No team to build with", 1.6), ("No tech know-how", 3.1)], out_at=out_at)
def G_cal(cv, lt, out_at): calendar(cv, lt, out_at=out_at)
def G_stats1(cv, lt, out_at): stat(cv, lt, 2, "YEARS", 290, 470, out_at=out_at); stat(cv, lt - 2.85, 33, "PROJECTS", 790, 470, out_at=out_at - 2.85 if out_at else None)
def G_stats2(cv, lt, out_at): stat(cv, lt, 7, "CLIENTS", 540, 470, out_at=out_at)
def G_services(cv, lt, out_at):
    service_chips(cv, lt, [("Research", 1.2), ("Marketing", 1.92), ("Branding", 2.6), ("Website", 3.48), ("Apps", 4.1)], out_at=out_at, y0=1110)
    browser(cv, lt - 3.4, out_at=out_at - 3.4 if out_at else None)
def G_notif(cv, lt, out_at): notification(cv, lt, out_at=out_at)
def G_pay(cv, lt, out_at):
    s, a = pop_in(lt, 0.3)
    if out_at is not None and lt > out_at: a *= 1 - ease_in_cubic((lt - out_at) / 0.25)
    t1, _ = text_sprite("after that,", "serif", 84, WHITE); t2, _ = text_sprite("you pay us.", "black", 96, LIME)
    cv.paste(t1, 540, 360, scale=s, alpha=a); cv.paste(t2, 540, 460, scale=s, alpha=a * clamp((lt - 0.25) / 0.2))
def G_seats(cv, lt, out_at): seats(cv, lt, y=290, out_at=out_at)
def G_rec(cv, lt, out_at): rec_overlay(cv, lt, tc0=20.0)
GFX = [
    (7.80, 12.44, G_pills), (18.90, 19.95, G_cal), (21.85, 26.35, G_stats1), (32.50, 34.70, G_stats2),
    (35.40, 42.80, G_services), (20.00, 26.35, G_rec), (53.74, 56.10, G_notif), (56.30, 58.20, G_pay),
    (60.62, 63.40, G_seats),
]

# transitions at OUTPUT time: whip / glitch / flash
WHIPS = [O(2.30), O(15.80), O(21.85), O(35.40), O(50.46), O(57.82)]
GLITCH = [O(7.78), O(43.18)]
FLASH = [O(15.80), TL.body]
LEAK = [O(15.80), O(48.5)]

# ------------------------------------------------------------------ helpers
def framing_at(ts):
    k = FRAMING[0]
    for f in FRAMING:
        if f[0] <= ts + 1e-6: k = f
    t0, (z, cx, cy) = k[0], k[1]
    z *= 1 + 0.018 * min(ts - t0, 3.0)                       # slow push within each shot
    for tp in PUNCH:                                          # emphasis punch (snaps in, eases back)
        if 0 <= ts - tp < 0.45: z *= 1 + 0.055 * (1 - (ts - tp) / 0.45) ** 2
    return z, cx, cy

def mood_at(ts):
    dk = ds = 0.0
    for t0, t1, d, s in MOOD:
        k = clamp((ts - t0) / 0.35) * clamp((t1 - ts) / 0.35); dk = max(dk, d * k); ds = max(ds, s * k)
    return dk, ds

def draw_caption(cv, to, block):
    ti, tt, y, lines = block
    ti, tt = O(ti), O(tt)
    if to < ti - 0.05 or to > tt + 0.2: return
    ex = clamp((to - tt) / 0.14)
    rows = []
    for line in lines:
        sprs = []
        for txt, st, tw, fx in line:
            fn, sz, col = STY[st]; spr, pad = text_sprite(txt, fn, sz, col); sprs.append((spr, pad, O(tw), fx, sz))
        width = sum(s.width - 2 * p for s, p, *_ in sprs) + 26 * (len(sprs) - 1)
        rows.append((sprs, width, max(sz for *_, sz in sprs)))
    total_h = sum(h * 0.98 for *_, h in rows); yy = y - total_h / 2
    for sprs, width, lh in rows:
        fit = min(1.0, 990 / max(width, 1)); x = 540 - width * fit / 2
        for spr, pad, tw, fx, sz in sprs:
            gw = (spr.width - 2 * pad) * fit
            lt = to - tw
            if lt >= 0:
                sc, al = pop_in(lt, 0.22); al *= 1 - ex; sc *= fit * (1 - 0.12 * ex)
                cx = x + gw / 2; cy = yy + lh * 0.49 + (1 - ease_out_cubic(lt / 0.25)) * 22 + (lh - sz) * 0.5
                cv.paste(spr, cx, cy, scale=sc, alpha=al, blur=int(4 * (1 - clamp(lt / 0.1))))
                st_t = (O(float(fx.split(":")[1])) - tw) if ":" in fx else 0.25
                if fx.startswith("strike") and lt > st_t:
                    q = ease_out_cubic((lt - st_t) / 0.2); d = cv.draw()
                    d.line((cx - gw / 2 - 10, cy + 6, cx - gw / 2 - 10 + (gw + 20) * q, cy - 6), fill=RED + (int(255 * (1 - ex)),), width=12)
            x += gw + 26 * fit
        yy += lh * 0.98

def draw_behind(cv, to):
    for ti, tt, txt, y, sz in BEHIND:
        a0, a1 = O(ti), O(tt); lt = to - a0
        if lt < 0 or to > a1 + 0.2: continue
        spr, _ = text_sprite(txt, "anton", sz, WHITE, shadow=False, tracking=6)
        fit = min(1.0, 1010 / (spr.width - 80))
        k = ease_out_cubic(lt / 0.6); ex = clamp((to - a1) / 0.15)
        cv.paste(spr, 540, y + (1 - k) * 120, scale=fit * (0.92 + 0.08 * k), alpha=0.93 * clamp(lt / 0.25) * (1 - ex))

def transitions(img, to, rng):
    for tc in WHIPS:
        d = (to - tc) / 0.12
        if -1 < d < 1:
            k = 1 - abs(d); img = motion_blur(img, 10 + 170 * k)
            M = np.float32([[1, 0, -d * 160], [0, 1, 0]]); img = cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    for tc in GLITCH:
        if 0 <= to - tc < 0.14:
            img = img.copy(); sh = int(rng.integers(12, 34))
            img[..., 2] = np.roll(img[..., 2], sh, 1); img[..., 0] = np.roll(img[..., 0], -sh, 1)
            for _ in range(7):
                y0 = int(rng.integers(0, H - 80)); hh = int(rng.integers(20, 120))
                img[y0:y0 + hh] = np.roll(img[y0:y0 + hh], int(rng.integers(-120, 120)), 1)
    for tc in FLASH:
        if 0 <= to - tc < 0.2: img = img + 255 * 0.6 * (1 - (to - tc) / 0.2)
    for tc in LEAK: img = light_leak(img, to - tc + 0.1)
    return img

# ------------------------------------------------------------------ video render
def render_video(path, t_from=0.0, t_to=None, stills=None):
    t_to = TL.dur if t_to is None else t_to
    cap = cv2.VideoCapture(SRC); src_fps = cap.get(cv2.CAP_PROP_FPS); cur_idx = -1; cur = None
    rng = np.random.default_rng(5)
    frames = [round(t * FPS) for t in stills] if stills else range(int(t_from * FPS), int(t_to * FPS))
    ff = None
    if not stills:
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    last_src = None
    for n, i in enumerate(frames):
        to = i / FPS
        tail = to >= TL.body
        ts, _ = TL.src(min(to, TL.body - 1e-3))
        want = int(round(ts * src_fps))
        if stills or want < cur_idx:
            cap.set(cv2.CAP_PROP_POS_FRAMES, want); ok, cur = cap.read(); cur_idx = want
        while cur_idx < want:
            ok, f = cap.read(); cur_idx += 1
            if ok: cur = f
        z, cx, cy = framing_at(ts)
        if tail: z *= 1 + 0.03 * (to - TL.body)
        fr = reframe(cur, z, cx, cy)
        mt = wall_matte(fr)
        dk, ds = mood_at(ts)
        if tail: dk, ds = 0.0, 0.0
        img = grade(fr, dk, mt, ds)
        # behind-subject titles
        cb = Canvas(); draw_behind(cb, to); img = cb.over(img, under_mask=mt)
        if tail:   # end card: blur + darken the last frame
            q = ease_out_cubic((to - TL.body) / 0.5)
            img = cv2.GaussianBlur(img, (0, 0), 1 + 22 * q) * (1 - 0.68 * q)
        cv_ = Canvas()
        for ti, tt, fn in GFX:
            a0, a1 = O(ti), O(tt)
            if a0 - 0.05 <= to <= a1 + 0.45: fn(cv_, to - a0, a1 - a0)
        for b in CAPS: draw_caption(cv_, to, b)
        if tail: end_card(cv_, to - TL.body - 0.25)
        img = cv_.over(img)
        img = transitions(img, to, rng)
        img = img + grain(i) * 5.5
        out = np.clip(img, 0, 255).astype(np.uint8)
        if stills: cv2.imwrite(f"{path}_{to:06.2f}.jpg", out[::2, ::2])
        else: ff.stdin.write(out.tobytes())
        if n % 150 == 0: print(f"frame {i} t={to:.2f}", flush=True)
    if ff: ff.stdin.close(); ff.wait()

# ------------------------------------------------------------------ sound design + mix
def sfx(name): return A.load(f"{D}/sfx/{name}.wav")
def build_audio(path):
    dur = TL.dur + 0.3; n = int(dur * A.SR)
    src = A.load(SRC)
    vox = A.voice_chain(A.cut_dialogue(src, CLIPS)); vox = vox / (np.abs(vox).max() + 1e-9) * 0.7
    vbus = np.zeros((n, 2), np.float32); vbus[:len(vox)] = vox[:n]
    # music: beat entry (23.38s in track) lands on the turn
    mus = A.load(f"{D}/music/Echoes_of_Time.mp3")
    off = 23.38 - O(15.80)
    m = mus[int(off * A.SR):int(off * A.SR) + n]; m = np.pad(m, ((0, n - len(m)), (0, 0)))
    t = np.arange(n) / A.SR
    level = np.full(n, -19.0)
    level = np.where(t < O(15.8), -23.0, level)                        # quieter under the problem
    level = np.where(t >= TL.body - 0.2, -11.0, level)                  # swell on the end card
    level = np.convolve(level, np.ones(int(0.4 * A.SR)) / int(0.4 * A.SR), "same")
    fade = np.clip((dur - 0.3 - t) / 1.4, 0, 1) * np.clip(t / 0.6, 0, 1)
    m = m * A.db(level)[:, None] * A.duck_curve(vbus, -8)[:, None] * fade[:, None]
    # brief music dip right before the turn for impact
    dip = 1 - 0.85 * np.exp(-((t - (O(15.8) - 0.12)) / 0.18) ** 2); m *= dip[:, None]
    fx = np.zeros((n, 2), np.float32)
    S = {k: sfx(k) for k in ["whoosh", "whoosh_long", "impact", "riser", "pop", "click", "glitch", "swipe", "ding", "shutter", "typing", "revswell"]}
    A.place(fx, S["whoosh_long"], O(0.05), -16); A.place(fx, S["impact"], 0.0, -15)
    for tc in WHIPS: A.place(fx, S["whoosh"], tc - 0.2, -13)
    for tc in GLITCH: A.place(fx, S["glitch"], tc, -17)
    A.place(fx, S["riser"], O(15.8) - 1.6, -17); A.place(fx, S["impact"], O(15.8), -9)
    for b in CAPS:
        for line in b[3]:
            for txt, st, tw, fxn in line:
                if st in ("B", "b", "r", "w"): A.place(fx, S["pop"], O(tw), -20)
                if fxn.startswith("strike"): A.place(fx, S["swipe"], (O(float(fxn.split(":")[1])) if ":" in fxn else O(tw) + 0.25), -15)
    for lt in (0.0, 1.6, 3.1): A.place(fx, S["click"], O(7.80) + lt, -12)
    A.place(fx, S["whoosh"], O(16.3) - 0.15, -16)
    A.place(fx, S["shutter"], O(20.0), -14)
    for lt in (1.2, 1.92, 2.6, 3.48, 4.1): A.place(fx, S["click"], O(35.40) + lt, -14)
    A.place(fx, S["typing"], O(35.40) + 3.5, -19)
    A.place(fx, S["ding"], O(53.74) + 0.1, -12)
    for i in range(10): A.place(fx, S["click"], O(60.62) + 0.3 + i * 0.07, -20)
    A.place(fx, S["impact"], O(48.62), -16)
    A.place(fx, S["revswell"], TL.body - 1.5, -16); A.place(fx, S["impact"], TL.body, -8)
    mix = vbus + m + fx
    tmp = path + ".raw.wav"; sf.write(tmp, np.clip(mix, -1, 1), A.SR); A.loudnorm_file(tmp, path, -14); os.remove(tmp)

if __name__ == "__main__":
    os.makedirs(f"{D}/render", exist_ok=True)
    print("clips:", CLIPS); print(f"body {TL.body:.2f}s total {TL.dur:.2f}s")
    if "--stills" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--stills") + 1].split(",")]
        render_video(f"{D}/render/still", stills=ts); sys.exit()
    a, b = 0.0, None
    if "--preview" in sys.argv:
        i = sys.argv.index("--preview"); a, b = float(sys.argv[i + 1]), float(sys.argv[i + 2])
    build_audio(f"{D}/render/mix.wav")
    render_video(f"{D}/render/video.mp4", a, b)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{D}/render/video.mp4", "-ss", str(a), "-i", f"{D}/render/mix.wav",
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", OUT], check=True)
    print("wrote", OUT)
