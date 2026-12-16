import subprocess, numpy as np, json, sys
S = "/tmp/claude-0/s/628623854968/scratchpad"
SR = 48000
DUR = 48.6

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
N = int(DUR * SR)
def buf(): return np.zeros((N, 2), np.float32)

def place(bus, clip, t, gain_db=0.0, fade_out=None, max_len=None):
    if max_len: clip = clip[:int(max_len * SR)].copy()
    if fade_out and len(clip) > 0:
        n = min(len(clip), int(fade_out * SR)); clip = clip.copy(); clip[-n:] *= np.linspace(1, 0, n)[:, None]
    i = int(round(t * SR))
    if i < 0: clip = clip[-i:]; i = 0
    j = min(N, i + len(clip))
    if j > i: bus[i:j] += clip[:j - i] * db(gain_db)

# ---------------- voice ----------------
voice_chain = ("highpass=f=75,afftdn=nr=8:nf=-30:tn=1,"
               "equalizer=f=250:t=q:w=1.2:g=-2.5,equalizer=f=3800:t=q:w=1.0:g=2.5,equalizer=f=10000:t=q:w=0.8:g=1.5,"
               "acompressor=threshold=-20dB:ratio=3:attack=6:release=120:makeup=2,alimiter=limit=0.89")
voice = load(S + "/voice_repaired.wav", af=voice_chain)
vbus = buf(); place(vbus, voice, 0.0)
# small tail fade at the end of speech
e = int(45.93 * SR); vbus[e - int(0.08 * SR):e] *= np.linspace(1, 0, int(0.08 * SR))[:, None]; vbus[e:] = 0

# ---------------- music (edited on beats) ----------------
m1 = load(S + "/music/1167.mp3", ss=0, t=41.12)
# keep the bed under the voice into the drop: low-pass sweep closes 40.1 -> 41.1 s, then out
a0 = int(40.1 * SR); n = len(m1) - a0
fc = np.geomspace(14000, 380, n); alpha = 1 - np.exp(-2 * np.pi * fc / SR)
y = np.zeros(2, np.float64); tail = m1[a0:].astype(np.float64)
for i in range(n):
    y += alpha[i] * (tail[i] - y); tail[i] = y
m1[a0:] = tail * np.linspace(1, 0.55, n)[:, None]
m1[-int(0.02 * SR):] *= np.linspace(1, 0, int(0.02 * SR))[:, None]
m2 = load(S + "/music/1167.mp3", ss=52.69, t=DUR - 41.12)
fo = int(1.6 * SR); m2[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.5
mbus = buf(); place(mbus, m1, 0.0); place(mbus, m2, 41.12)

# duck music under voice (envelope follower)
mono = np.abs(vbus).mean(1)
win = int(0.06 * SR); env = np.sqrt(np.convolve(mono ** 2, np.ones(win) / win, "same"))
act = np.clip((20 * np.log10(env + 1e-9) + 42) / 14, 0, 1)        # 0 = silence, 1 = speaking
# smooth attack/release
att, rel = np.exp(-1 / (0.03 * SR)), np.exp(-1 / (0.35 * SR)); g = np.zeros_like(act); s = 0.0
for k in range(0, len(act), 64):
    a = act[k]; c = att if a > s else rel; s = a + (s - a) * (c ** 64); g[k:k + 64] = s
duck = db(-9.0) ** g        # up to -9 dB while talking
music_gain = db(-6.0)
mbus *= (duck * music_gain)[:, None]
# lift the music after the voice ends (outro)
t_out = int(45.95 * SR); mbus[t_out:] *= db(2.5)

# ---------------- SFX ----------------
def sfx(name):
    import os
    for ext in (".wav", ".mp3"):
        p = f"{S}/sfx/{name}{ext}"
        if os.path.exists(p): return load(p)
    raise FileNotFoundError(name)

def peak_time(c):
    m = np.abs(c).mean(1); w = int(0.01 * SR); env = np.convolve(m, np.ones(w) / w, "same"); return env.argmax() / SR

def norm(c, peak_db=-3.0):
    p = np.abs(c).max() + 1e-9; return c * (db(peak_db) / p)

sbus = buf()
CUES = []
def cue(t, name, gain, align="start", max_len=None, fade=0.15):
    c = norm(sfx(name))
    if max_len: c = c[:int(max_len * SR)]
    off = peak_time(c) if align == "peak" else (len(c) / SR if align == "end" else 0.0)
    place(sbus, c, t - off, gain, fade_out=fade if max_len else None)
    CUES.append({"t": round(t, 3), "sfx": name, "gain_db": gain, "align": align})

# HOOK
cue(0.00, "772", -7, "start")
cue(0.50, "1464", -13, "peak")
cue(1.60, "1143", -10, "peak", max_len=1.6)
cue(1.74, "2364", -17)
cue(2.95, "1490", -10, "peak")
cue(4.15, "166", -12, "peak")
for k, tt in enumerate([4.19, 4.24, 4.29, 4.34, 4.38]): cue(tt, "1120", -19 + k)
cue(4.42, "772", -9)
cue(5.32, "2946", -15, max_len=0.45)
cue(6.36, "1464", -15, "peak")
cue(6.42, "2870", -13)
# 01
cue(7.22, "2608", -11, "peak")
cue(7.27, "2902", -14, max_len=1.6, fade=0.6)
cue(8.46, "3005", -15)
cue(9.30, "3115", -12, "peak")
for k, ct in enumerate([9.34, 10.46, 11.78, 12.86]):
    cue(ct + 0.1, ["168", "174", "168", "174"][k], -15, "peak")
    cue(ct + 0.14, "2357", -18)
cue(14.62, "3161", -13, "peak")
cue(14.45, "2574", -16)
cue(15.84, "2867", -14)
# 02
cue(16.50, "1492", -10, "peak")
cue(16.58, "2902", -15, max_len=1.4, fade=0.5)
cue(16.75, "490", -15); cue(17.55, "490", -17)
cue(17.64, "3005", -17)
cue(18.40, "166", -12, "peak")
cue(18.46, "2356", -16); cue(18.98, "3120", -16, max_len=1.0); cue(19.60, "2357", -16)
cue(20.95, "2608", -12, "peak")
for k, nt in enumerate([20.96, 22.1, 22.72, 23.56, 24.3]): cue(nt + 0.02, ["2354", "2357", "2356", "2357", "2364"][k], -16)
cue(25.60, "2596", -19, max_len=1.2, fade=0.5)
cue(26.20, "2867", -14)
cue(27.78, "1492", -11, "peak")
# 03
cue(28.02, "2568", -17)
cue(28.12, "1464", -13, "peak")
cue(29.70, "3161", -17, "peak")
for k, wt in enumerate([30.2, 31.0, 32.06, 32.92]): cue(wt + 0.03, ["3124", "2577", "3124", "1109"][k], -16)
cue(33.95, "1490", -10, "peak")
cue(34.00, "490", -12)
cue(34.36, "1031", -18, max_len=0.35)
cue(35.25, "1133", -14); cue(35.70, "1133", -15); cue(36.12, "1432", -18, max_len=0.6)
cue(36.65, "166", -12, "peak")
cue(37.07, "3114", -18, max_len=0.8)
for k, nt in enumerate([38.16, 38.3, 38.62]): cue(nt + 0.12, "168", -16, "peak")
cue(39.02, "2867", -13)
cue(39.90, "3115", -16, "peak")
# brand
cue(41.12, "790", -15, "end")
cue(41.12, "2900", -11, max_len=3.0, fade=1.6)
cue(41.62, "2568", -19)
cue(42.76, "2358", -16)
cue(43.45, "166", -12, "peak")
cue(43.62, "1464", -13, "peak")
cue(45.06, "3120", -19, max_len=0.9)
cue(45.95, "2608", -12, "peak")
cue(46.05, "951", -15)
cue(46.78, "2356", -17)

sbus *= (db(-3.0) ** g)[:, None]
# ---------------- mix ----------------
mix = vbus + mbus + sbus
pk = np.abs(mix).max(); print("raw peak", pk)
if pk > 0.98: mix *= 0.98 / pk
mix.astype(np.float32).tofile(S + "/mix_raw.f32")
for nm, b in [("voice", vbus), ("music", mbus), ("sfx", sbus)]:
    b.astype(np.float32).tofile(S + f"/stem_{nm}.f32")
json.dump(CUES, open(S + "/sfx_cues.json", "w"), indent=0)
print("cues", len(CUES))
