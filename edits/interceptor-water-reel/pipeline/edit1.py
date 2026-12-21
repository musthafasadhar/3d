"""Edit decision list for the Interceptor 'don't pour water on a hot engine' reel."""
import subprocess, numpy as np
from titles import *

# ------------------------------------------------------------------ A-roll (source in/out, framing)
def C(a, b, z=(1.0, 1.05), c0=(0.5, 0.45), c1=None, tin='cut', dir=1, **kw):
    d = dict(src_in=a, src_out=b, z=z, c0=c0, c1=c1 or c0, tin=tin, dir=dir); d.update(kw); return d


WIDE, TIGHT = (1.0, 1.045), (1.16, 1.2)
CLIPS = [
    # hook skit
    C(0.30, 2.55, (1.02, 1.10), (0.58, 0.44), (0.60, 0.42)),
    C(2.55, 4.72, (1.10, 1.14), (0.60, 0.42), (0.60, 0.41)),
    C(4.66, 4.66, (1.24, 1.42), (0.66, 0.30), freeze=True, dur=2.75),       # freeze: "who are you, so talented?"
    C(4.74, 8.40, (1.14, 1.18), (0.60, 0.41), (0.60, 0.40)),
    # the mistake
    C(8.62, 10.38, (1.04, 1.08), (0.42, 0.42), tin='whip'),
    C(10.38, 13.00, (1.18, 1.22), (0.40, 0.38)),
    C(13.28, 15.98, WIDE, (0.5, 0.42)),
    C(16.08, 18.20, TIGHT, (0.5, 0.36)),
    C(16.90, 16.90, (1.20, 1.36), (0.45, 0.30), freeze=True, dur=1.10),     # freeze on the presenter: "fahhh"
    # air-cooled engine
    C(33.02, 35.05, (1.0, 1.05), (0.5, 0.5)),
    C(35.10, 39.92, (1.06, 1.14), (0.45, 0.52)),
    C(39.98, 44.75, (1.14, 1.20), (0.45, 0.55)),
    # cracks
    C(61.50, 63.86, (1.0, 1.05), (0.55, 0.45), tin='whip'),
    C(64.04, 66.80, (1.04, 1.08), (0.56, 0.42)),
    C(66.86, 69.85, (1.16, 1.20), (0.58, 0.36)),
    C(70.02, 71.95, (1.08, 1.14), (0.5, 0.5)),
    # the fix: cooling times
    C(83.58, 85.50, (1.02, 1.06), (0.52, 0.42), tin='zoom'),
    C(85.82, 90.96, (1.14, 1.19), (0.52, 0.36)),
    C(91.02, 92.22, (1.0, 1.03), (0.52, 0.42)),
    C(92.74, 96.82, (1.0, 1.04), (0.52, 0.42)),
    C(97.26, 98.95, (1.16, 1.2), (0.52, 0.36)),
    C(99.22, 101.06, (1.02, 1.06), (0.52, 0.42)),
    # drawback 2: chrome
    C(102.34, 105.30, (1.04, 1.08), (0.5, 0.4), tin='whip', dir=-1),
    C(105.46, 109.52, (1.14, 1.18), (0.5, 0.36)),
    C(109.70, 112.30, (1.0, 1.05), (0.5, 0.45)),
    C(112.44, 114.58, (1.08, 1.14), (0.5, 0.55)),
    C(114.70, 118.10, (1.06, 1.12), (0.5, 0.55)),
    C(118.22, 119.88, (1.14, 1.2), (0.5, 0.55)),
    C(120.03, 121.80, (1.0, 1.06), (0.5, 0.55)),
    # close
    C(132.44, 136.32, (1.02, 1.07), (0.5, 0.42), tin='vwhip'),
    C(136.42, 140.68, (1.08, 1.13), (0.5, 0.40)),
    # outro b-roll as base
    C(195.86, 197.70, (1.0, 1.08), (0.5, 0.5), tin='zoom'),
    C(200.64, 203.36, (1.0, 1.10), (0.5, 0.45), tin='cut'),
]

# timeline map ----------------------------------------------------------------
_T = []
_t = 0.0
for c in CLIPS:
    if not c.get('freeze'):
        _T.append((c['src_in'], c['src_out'], _t))
    _t += c.get('dur', c['src_out'] - c['src_in'])
TOTAL = _t


def T(s):
    """source seconds -> timeline seconds"""
    for a, b, t0 in _T:
        if a - 1e-6 <= s <= b + 1e-6:
            return t0 + (s - a)
    best = min(_T, key=lambda r: min(abs(s - r[0]), abs(s - r[1])))
    return best[2] + (0 if s < best[0] else best[1] - best[0])


def B(at, src, dur, z=(1.0, 1.1), c0=(0.5, 0.5), c1=None, tin='cut', tout='cut', mode='full', **kw):
    d = dict(t=T(at), src_in=src, dur=dur, z=z, c0=c0, c1=c1 or c0, tin=tin, tout=tout, mode=mode); d.update(kw)
    return d


BROLL = [
    B(3.05, 143.40, 1.15, (1.10, 1.24), (0.5, 0.55), tin='zoom'),                     # hook: hot engine close-up (red heat)
    B(5.62, 148.00, 1.05, (1.12, 1.26), (0.5, 0.5)),                                  # hook: punch-in on the bike, red builds
    B(14.05, 161.00, 1.80, (1.04, 1.16), (0.5, 0.5)),                                 # Interceptor badge @ "lakhs"
    B(33.02, 141.30, 2.03, (1.0, 1.12), (0.5, 0.55), tin='zoom'),                     # engine fins
    B(61.50, 156.10, 2.36, (1.0, 1.10), (0.5, 0.5), tin='zoom'),                       # chrome engine @ aluminium
    B(92.74, 177.75, 4.08, (1.0, 1.06), (0.5, 0.5), (0.5, 0.48), tin='whip', tout='whip'),  # tank + fort pan @ long ride
    B(105.62, 191.15, 3.80, (1.05, 1.15), (0.5, 0.5), mode='pip', size=(470, 610), pos=(300, 790), rot=0),  # chrome PIP
    B(136.48, 146.00, 1.39, (1.0, 1.06), (0.5, 0.5)),
    B(87.00, 164.60, 1.50, (1.02, 1.10), (0.5, 0.5)),                                  # dials/key @ "park it 20 minutes"
    B(103.00, 187.60, 1.60, (1.0, 1.08), (0.5, 0.5), tin='whip'),                       # side profile @ "another drawback"
    B(138.00, 172.00, 1.60, (1.0, 1.08), (0.5, 0.5), tin='zoom'),                       # riding POV @ "then ride as normal"                                  # front view @ cools on its own
]
CUT_BROLL_T = [b['t'] for b in BROLL if b['mode'] == 'full']

SHAKES = [(T(7.80), 16), (T(70.10), 12), (T(114.80), 10)]
LEAKS = [(T(83.50) - 0.12, 0.42), (T(195.86) - 0.1, 0.40)]
FADE_OUT = 0.35
# red "heat" mask envelopes: (in, full, hold_end, out, strength) and red flashes: (t, strength, decay)
RED_MASK = [(T(3.05) - 0.05, T(3.05) + 0.15, T(3.05) + 1.0, T(3.05) + 1.3, 0.55),
       (T(4.80), T(7.30), T(7.80), T(8.40) + 0.25, 0.75),
       (T(70.10) - 0.05, T(70.20), T(71.6), T(71.95), 0.45)]
RED_FLASH = [(7.46, 0.55, 0.40), (T(70.12) + 0.05, 0.35, 0.35)]

# ------------------------------------------------------------------ captions (English translation)
_wav = None


def _energy():
    global _wav
    if _wav is None:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', '/tmp/claude-0/s/862156480309/scratchpad/raw16k.wav',
                              '-f', 'f32le', '-'], capture_output=True).stdout
        x = np.frombuffer(raw, np.float32)
        fr = x[:len(x) // 160 * 160].reshape(-1, 160)
        _wav = np.sqrt((fr ** 2).mean(1))  # 10 ms frames
    return _wav


def split_phrase(a, b, text, maxw=3):
    """Split english phrase into chunks timed over [a, b] (source s), snapping to quiet points."""
    words = text.split()
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= maxw or w.rstrip('*').endswith((',', '.', '?', '!', '—')):
            chunks.append(cur); cur = []
    if cur:
        chunks.append(cur)
    lens = np.array([sum(len(w) for w in c) + 2 for c in chunks], np.float32)
    bounds = a + (b - a) * np.concatenate([[0], np.cumsum(lens) / lens.sum()])
    e = _energy()
    for i in range(1, len(bounds) - 1):          # snap to the quietest 10 ms within ±0.18 s
        c = int(bounds[i] * 100); lo, hi = max(c - 18, 0), c + 18
        bounds[i] = (lo + int(np.argmin(e[lo:hi]))) / 100
    return [(bounds[i], bounds[i + 1], ' '.join(chunks[i])) for i in range(len(chunks))]


LINES = [  # source start, end, english (translation of the Telugu speech)
    (0.39, 2.24, 'What are you *doing?*'),
    (2.54, 4.72, "Engine's *hot* — I'm cooling it."),
    (4.75, 7.72, 'Who told you to pour *water* on the engine?'),
    (8.69, 10.31, 'Make this same *mistake* too,'),
    (10.45, 13.0, "and your bike's going straight to the *garage.*"),
    (13.32, 15.90, 'You spend *lakhs* on a bike —'),
    (16.14, 18.15, 'not to cool it down with *water.*'),
    (33.09, 34.98, 'This is an *air-cooled* parallel twin.'),
    (35.17, 39.86, 'Look — there are *gaps* between the fins.'),
    (40.05, 42.33, '*Air* passes through them'),
    (42.54, 44.69, 'and *cools* the engine.'),
    (61.56, 63.81, 'The engine body is *aluminium.*'),
    (64.10, 66.74, 'Pour water on it randomly,'),
    (66.92, 69.80, 'the aluminium gets *stressed* inside'),
    (70.08, 71.89, 'and *cracks* form on the body.'),
    (83.64, 85.45, 'So when you feel the *heat,*'),
    (85.88, 88.90, 'short ride? Park it *20 minutes.*'),
    (89.10, 90.92, 'For city rides —'),
    (91.08, 92.16, '*40 minutes.*'),
    (92.81, 96.77, 'Long ride outside the city?'),
    (97.33, 98.90, '*50 to 60 minutes.*'),
    (99.29, 101.00, 'Let it cool. That’s *enough.*'),
    (102.40, 105.27, "Here's another *drawback.*"),
    (105.52, 106.94, 'You pay *lakhs*'),
    (107.29, 109.46, 'for that *chrome* finish.'),
    (109.76, 112.24, 'Pour water on the engine and'),
    (112.49, 114.52, '*water marks* form fast,'),
    (114.77, 118.04, 'the body starts to *rust,*'),
    (118.28, 119.82, 'turns *black,*'),
    (120.09, 121.73, 'and gets *ruined.*'),
    (132.51, 136.28, 'No other fix — just *park* the bike,'),
    (136.48, 137.87, 'the engine *cools* on its own,'),
    (138.10, 140.59, 'then ride as *normal.*'),
]


def captions():
    ch = []
    for a, b, txt in LINES:
        for x, y, w in split_phrase(a, b, txt):
            ch.append((T(x), T(y) if y < b - 0.01 else T(b) + 0.12, w))
    # keep each chunk on screen until the next one starts if the gap is short
    out = []
    for i, (x, y, w) in enumerate(ch):
        if i + 1 < len(ch) and ch[i + 1][0] - y < 0.45:
            y = ch[i + 1][0]
        out.append((x, y, w))
    return out


def make_texts():
    t = []
    # --- hook
    t.append(Shade(T(0.30), T(2.4), strength=0.38))
    t.append(Hook(T(0.30), T(2.40), 'Cooling your engine with', 'WATER?', y=390, big_size=250,
                  behind=True, region=(0, 760), small_t=T(0.30), big_t=T(0.45), small_dy=-165))
    t.append(Shade(T(7.70), T(8.40), strength=0.35))
    t.append(Punch(T(7.74), T(8.40), 'STOP!', y=440, size=290, fill=RED, behind=True, region=(0, 700)))
    # --- mistake
    t.append(Badge(T(8.70), T(10.35), 'THE #1 MISTAKE', 330))
    t.append(Shade(T(10.45), T(13.0), strength=0.35))
    t.append(Punch(T(10.45), T(13.0), '100%', y=290, size=210, small='GARAGE VISIT', behind=True, region=(0, 600)))
    t.append(Punch(T(14.10), T(15.85), 'LAKHS', y=430, size=250, small='you paid', small_below=False))
    # --- air-cooled
    t.append(Shade(T(33.02), T(35.0), strength=0.4))
    t.append(Punch(T(33.10), T(35.0), 'AIR-COOLED', y=420, size=170, small='parallel twin', small_below=True))
    t.append(Punch(T(37.0), T(39.9), 'FINS', y=400, size=260, small='gaps between the', small_below=False))
    t.append(Strokes(T(40.10), T(42.40), wave_paths(540, 980, n=3, length=640, amp=30, gap=90), width=11, draw_time=0.8))
    t.append(Punch(T(42.54), T(44.70), 'COOLING', y=420, size=210, small='natural air', small_below=False))
    # --- cracks
    t.append(Punch(T(61.56), T(63.84), 'ALUMINIUM', y=430, size=170, small='engine body', small_below=False))
    t.append(Punch(T(66.95), T(69.82), 'STRESS', y=420, size=230, fill=RED, behind=True, region=(0, 620)))
#    t.append(Strokes(T(70.10), T(71.95), crack_paths(470, 1010, scale=1.3), width=7, color=(255, 255, 255), draw_time=0.45))
    t.append(Punch(T(70.12), T(71.95), 'CRACKS', y=420, size=230, fill=RED, behind=True, region=(0, 700)))
    # --- the fix
    t.append(Badge(T(83.64), T(85.48), 'THE FIX', 330, fill=(255, 200, 74), fg=(20, 20, 20)))
    end_fix = T(101.04)
    t.append(Pill(T(86.45), end_fix, 'Short ride', '20 MIN', 235))
    t.append(Pill(T(91.10), end_fix, 'City ride', '40 MIN', 365))
    t.append(Pill(T(97.36), end_fix, 'Long ride', '50–60 MIN', 495))
    # --- drawback 2
    t.append(Badge(T(102.42), T(105.28), 'DRAWBACK #2', 330))
    t.append(Badge(T(107.30), T(109.5), 'CHROME FINISH', 440, fill=(255, 200, 74), fg=(20, 20, 20), x=300))
    t.append(Punch(T(112.50), T(114.56), 'WATER MARKS', y=420, size=150))
    t.append(Punch(T(114.78), T(118.08), 'RUST', y=420, size=280, fill=RED))
    t.append(Punch(T(118.30), T(119.86), 'BLACK', y=420, size=250, fill=('grad', (255, 255, 255), (196, 198, 206))))
    # --- close
    t.append(Shade(T(132.46), T(136.3), strength=0.35))
    t.append(Hook(T(132.50), T(136.30), 'No other fix —', 'PARK IT', y=450, big_size=230, behind=True,
                  region=(0, 640), big_t=T(134.3)))
    t.append(Punch(T(138.10), T(140.66), 'LET IT COOL', y=430, size=160, small='then ride', small_below=False))
    t.append(Captions(captions()))
    t.append(EndCard(T(201.30), TOTAL + 1, [('Save this for your', 'mid'), ('NEXT RIDE', 'big'),
                                              ('Share it with a rider who does this', 'small')]))
    return t
