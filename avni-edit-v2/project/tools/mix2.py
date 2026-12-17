"""Avni reel v2 — voice, music edit and SFX mix.

Voice-led like ref A, with ref B's constant bass bed after the turn (28.78 s).
Only real recorded sounds (Mixkit, free licence). No comedy, no cartoon pops.
Writes stems + mix (f32, 48 kHz stereo) and the cue list.
"""
import subprocess, numpy as np, json, os, sys
S = "/tmp/claude-0/s/083268505630/scratchpad"
SR = 48000
DUR = 57.8
N = int(DUR * SR)
NO_MUSIC = "--no-music" in sys.argv

def load(path, ss=None, t=None, af=None):
    cmd = ["ffmpeg", "-nostdin", "-v", "error"]
    if ss is not None: cmd += ["-ss", str(ss)]
    if t is not None: cmd += ["-t", str(t)]
    cmd += ["-i", path]
    if af: cmd += ["-af", af]
    cmd += ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    a = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, dtype=np.float32)
    return a.reshape(-1, 2).copy()

def db(x): return 10 ** (x / 20)
def buf(): return np.zeros((N, 2), np.float32)
def ramp(bus, t0, t1, g0, g1):
    a, b = int(t0 * SR), int(t1 * SR); bus[a:b] *= np.linspace(g0, g1, b - a)[:, None]

def place(bus, clip, t, gain_db=0.0, fade_out=None, max_len=None, fade_in=0.0):
    clip = clip.copy()
    if max_len: clip = clip[:int(max_len * SR)]
    if fade_out and len(clip) > 0:
        n = min(len(clip), int(fade_out * SR)); clip[-n:] *= np.linspace(1, 0, n)[:, None] ** 1.5
    if fade_in:
        n = min(len(clip), int(fade_in * SR)); clip[:n] *= np.linspace(0, 1, n)[:, None]
    i = int(round(t * SR))
    if i < 0: clip = clip[-i:]; i = 0
    j = min(N, i + len(clip))
    if j > i: bus[i:j] += clip[:j - i] * db(gain_db)

# ---------------- voice ----------------
voice_chain = ("highpass=f=75,afftdn=nr=8:nf=-30:tn=1,"
               "equalizer=f=250:t=q:w=1.2:g=-2.5,equalizer=f=3800:t=q:w=1.0:g=2.5,equalizer=f=10000:t=q:w=0.8:g=1.5,"
               "acompressor=threshold=-20dB:ratio=3:attack=6:release=120:makeup=2,alimiter=limit=0.89")
voice = load(S + "/audio/voice_repaired.wav", af=voice_chain)
vbus = buf(); place(vbus, voice, 0.0)
e = int(56.05 * SR); vbus[e - int(0.08 * SR):e] *= np.linspace(1, 0, int(0.08 * SR))[:, None]; vbus[e:] = 0

# ---------------- music ----------------
mbus = buf()
# part 1: dark, sparse bed (ref A feel). Drops out for "But why?" and before the turn.
m1 = load(S + "/music/m609.mp3", ss=1.0, t=28.0)
place(mbus, m1, 0.0, fade_in=0.25)
ramp(mbus, 5.30, 5.42, 1, 0.0); mbus[int(5.42 * SR):int(6.30 * SR)] = 0; ramp(mbus, 6.30, 6.60, 0.0, 1)
ramp(mbus, 27.30, 27.90, 1, 0.0); mbus[int(27.90 * SR):int(28.78 * SR)] = 0
# B&W section: music sits lower and darker (it is the sad part)
a, b = int(20.30 * SR), int(27.90 * SR)
mbus[a:b] = load(S + "/music/m609.mp3", ss=1.0 + 20.30, t=(b - a) / SR, af="lowpass=f=1400")[: b - a] * 0.8
ramp(mbus, 20.30, 20.50, 0.2, 1)
# part 2: from the drop of the bass track exactly on the colour return
m2 = load(S + "/music/m726.mp3", ss=14.62, t=DUR - 28.78)
place(mbus, m2, 28.78)
# tight dip into the logo hit, and a short gap before "NEXT LEVEL"
ramp(mbus, 42.10, 42.50, 1, 0.15); ramp(mbus, 42.52, 43.2, 0.15, 1)
ramp(mbus, 57.0, 57.8, 1, 0)

# duck music under voice
mono = np.abs(vbus).mean(1)
win = int(0.06 * SR); env = np.sqrt(np.convolve(mono ** 2, np.ones(win) / win, "same"))
act = np.clip((20 * np.log10(env + 1e-9) + 42) / 14, 0, 1)
att, rel = np.exp(-1 / (0.03 * SR)), np.exp(-1 / (0.35 * SR)); g = np.zeros_like(act); s = 0.0
for k in range(0, len(act), 64):
    a_ = act[k]; c = att if a_ > s else rel; s = a_ + (s - a_) * (c ** 64); g[k:k + 64] = s
duck = db(-8.0) ** g
mg = np.full(N, db(-5.5), np.float32); mg[int(28.78 * SR):] = db(-8.0)
mbus *= (duck * mg)[:, None]
if NO_MUSIC: mbus[:] = 0

# ---------------- SFX ----------------
_cache = {}
def sfx(i):
    if i not in _cache: _cache[i] = load(f"{S}/sfx/{i}.mp3")
    return _cache[i]
def env_of(c):
    m = np.abs(c).mean(1); w = int(0.01 * SR); return np.convolve(m, np.ones(w) / w, "same")
def peak_time(c): return env_of(c).argmax() / SR
def arrive_time(c):
    e = env_of(c); return np.argmax(e > e.max() * db(-6)) / SR
def norm(c, peak_db=-3.0): return c * (db(peak_db) / (np.abs(c).max() + 1e-9))

sbus = buf(); CUES = []
def cue(t, i, gain, align="start", max_len=None, fade=0.12, hp=None, lp=None, note="", last=None):
    c = sfx(i)
    if hp or lp:
        af = ",".join(x for x in [f"highpass=f={hp}" if hp else "", f"lowpass=f={lp}" if lp else ""] if x)
        c = load(f"{S}/sfx/{i}.mp3", af=af)
    c = norm(c)
    if max_len: c = c[:int(max_len * SR)]
    if last:
        e_ = env_of(c); pe = int(e_.argmax()) + int(0.03 * SR); c = c[max(0, pe - int(last * SR)):pe].copy()
        n_ = int(0.4 * len(c)); c[:n_] *= np.linspace(0, 1, n_)[:, None] ** 2
    off = {"start": 0.0, "peak": peak_time(c), "arrive": arrive_time(c), "end": len(c) / SR}[align]
    place(sbus, c, t - off, gain, fade_out=fade if max_len else None)
    CUES.append({"t": round(t, 3), "sfx": i, "gain_db": gain, "align": align, "note": note})

W = [1490, 1492, 1468, 3115, 1471, 174, 1469, 3161, 2639, 1481, 168, 1464]   # whoosh family, rotated
wi = 0
def whip(t, gain=-11, note="whip"):
    global wi; cue(t, W[wi % len(W)], gain, "peak", note=note); wi += 1

# --- HOOK 0-15 s (densest) ---
cue(0.00, 2902, -9, "start", max_len=2.2, fade=1.2, note="open: cinematic impact under flash + punch-in")
cue(0.12, 1464, -15, "peak", note="punch settle")
cue(0.30, 3005, -20, note="YOUR PATIENT letters land")
whip(2.10, note="whip to waiting-room b-roll")
cue(2.47, 1031, -16, max_len=0.35, note="HOSPITAL glitch")
whip(3.85, note="whip back to camera")
cue(4.14, 2299, -12, "arrive", max_len=0.9, fade=0.4, note="NO MISTAKE hit")
cue(5.40, 784, -13, "end", last=1.4, note="reverse swell into the flash")
cue(5.62, 2303, -8, "arrive", max_len=1.8, fade=0.9, note="WHY? sub hit, music out")
cue(6.385, 1461, -14, "peak", note="colour back")
cue(7.56, 2568, -17, note="SIMPLE")
whip(8.10, note="whip to white 5-days scene")
for k in range(5): cue(8.62 + k * 0.17, 1061, -15 - (k % 2), "arrive", max_len=0.25, note=f"day dot {k+1}")
cue(9.10, 2998, -19, max_len=0.8, note="pen on calendar")
whip(10.20, note="whip back")
cue(10.30, 2299, -14, "arrive", max_len=0.7, fade=0.4, note="DAY 5")
cue(10.93, 1022, -15, max_len=0.4, note="FORGOT glitch")
whip(11.54, note="whip to phone b-roll")
cue(11.95, 2621, -18, note="ghost call card rises")
cue(13.27, 2952, -13, max_len=0.9, fade=0.4, note="NO CALL glitch break + flash")
cue(14.24, 2908, -10, "arrive", max_len=1.6, fade=0.9, note="DAY 10 slam")
cue(14.55, 1063, -20, max_len=0.5, note="clock run under the number")
whip(15.10, -12, note="whip to fever card")
cue(15.15, 490, -11, "arrive", note="heartbeat on FEVER")
whip(15.95, -13, note="whip to thermometer")
cue(16.30, 3120, -15, note="into the map")
cue(16.42, 2577, -19, note="home pin")
cue(16.60, 2637, -16, "start", note="route draws")
cue(17.02, 2577, -18, note="hospital pin")
cue(17.88, 2299, -15, "arrive", max_len=0.6, note="FAR")
cue(18.38, 166, -16, "peak", note="short route to clinic")
cue(18.57, 3124, -18, note="clinic pin")
cue(18.78, 2380, -17, max_len=0.6, note="clinic card")
cue(19.62, 2626, -15, "start", max_len=1.0, fade=0.4, note="circle wipe back to camera")

# --- B&W 20.3-28.8: slow, heavy ---
cue(20.40, 2919, -12, "arrive", max_len=2.0, fade=1.0, note="drop to B&W, NEVER")
for tt, gg in [(21.35, -16), (22.20, -14), (23.80, -15), (25.10, -16), (26.80, -15)]:
    cue(tt, 490, gg, "arrive", note="heartbeat")
cue(23.80, 2150, -16, "arrive", note="THEY LEFT")
cue(26.82, 1021, -15, max_len=0.45, note="NO ONE glitch")
cue(28.66, 790, -12, "end", last=2.0, note="riser into the turn")
cue(28.62, 1143, -9, "arrive", max_len=2.6, fade=1.2, note="flash + colour + music drop")

# --- 28.8-35.4 the turn ---
cue(30.18, 2299, -12, "arrive", max_len=0.8, fade=0.4, note="WINS")
cue(30.20, 3116, -20, note="WINS shimmer")
whip(31.155, -13, note="cut")
cue(31.40, 2618, -14, note="cut-out pops forward")
cue(32.16, 2655, -14, "arrive", max_len=0.9, fade=0.4, note="KEEPS THEM")
whip(33.82, -13, note="back from cut-out")
cue(34.12, 2669, -16, note="INTERESTING PART swell")

# --- 35.4-40.7 product UI ---
whip(35.40, -10, note="whip into the 3D card wall")
cue(35.45, 2578, -17, note="board opens")
for i in range(5): cue(35.75 + i * 0.13, 2568, -19 - (i % 2), note=f"row {i+1}")
cue(36.40, 2520, -18, note="DUE")
cue(38.02, 2946, -15, max_len=0.5, fade=0.25, note="MISSED shake")
whip(39.06, -12, note="to admin view")
cue(39.42, 2299, -14, "arrive", max_len=0.7, fade=0.3, note="CLEARLY")
cue(39.62, 2357, -20, note="chip")
whip(40.70, -12, note="back to camera")

# --- brand ---
cue(42.50, 645, -15, "end", last=2.2, note="synth riser into the logo")
cue(42.52, 2900, -8, "arrive", max_len=3.0, fade=1.5, note="LOGO impact")
cue(42.56, 2626, -17, note="logo strokes draw")
cue(43.00, 3123, -18, note="logo fills")
whip(44.17, -12, note="back to camera, new setup")
cue(44.32, 2299, -14, "arrive", max_len=0.7, fade=0.3, note="OUR")
cue(45.88, 2636, -14, "peak", note="OUR -> YOUR swap")
cue(45.92, 2655, -16, "arrive", max_len=0.6, note="YOUR")

# --- CTA ---
cue(47.48, 2573, -18, note="comment bar slides in")
for k in range(5): cue(48.78 + k * 0.11, 2541, -14, "arrive", max_len=0.15, note=f"key {'AVANI'[k]}")
cue(48.74, 2655, -16, "arrive", max_len=0.6, note="AVANI word lands")
cue(49.75, 2354, -15, note="send")
whip(50.45, -12, note="whip, new setup")
cue(51.62, 2303, -11, "arrive", max_len=1.4, fade=0.7, note="NEXT LEVEL")
cue(53.30, 2622, -14, note="frame shrinks to card")
cue(53.86, 3116, -18, note="end logo")
cue(54.32, 3124, -16, note="button")

sbus *= (db(-4.0) ** g)[:, None]      # sit under speech

# room tone bed so the silent gaps never go dead
rt = load(S + "/sfx/3199.mp3"); rt = np.tile(rt, (int(np.ceil(N / len(rt))) + 1, 1))[:N]
rt *= db(-34) / (np.sqrt((rt ** 2).mean()) + 1e-9) * db(-12)
bed = rt

mix = vbus + mbus + sbus + bed
pk = np.abs(mix).max(); print("raw peak", pk)
tag = "_nomusic" if NO_MUSIC else ""
out = S + "/audio"
mix.astype(np.float32).tofile(f"{out}/mix_raw{tag}.f32")
if not NO_MUSIC:
    for nm, b_ in [("voice", vbus), ("music", mbus), ("sfx", sbus)]: b_.astype(np.float32).tofile(f"{out}/stem_{nm}.f32")
    json.dump(CUES, open(f"{out}/sfx_cues.json", "w"), indent=1)
print("cues", len(CUES))
