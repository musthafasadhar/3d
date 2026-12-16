"""Audio: voice (cut to the EDL, 10 ms crossfades), ducked music bed, real SFX on cue.
Writes a 48 kHz stereo float WAV (pre-loudness) and the cue list."""
import sys, os, subprocess, json, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import tl
SR = 48000
OUT = sys.argv[1]
W = json.load(open("work/tl.json"))

def load(path, ch=2):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", str(ch), "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, ch).copy()

N = int(round(tl.DUR * SR))
# ---------------- voice ----------------
src = load(tl.SRC)
voice = np.zeros((N, 2), np.float32)
xf = int(0.010 * SR)
pos = 0
for k, (a, b) in enumerate(tl.SEGS):
    seg = src[int(round(a * SR)):int(round(b * SR))].copy()
    ramp = np.linspace(0, 1, xf, dtype=np.float32)[:, None]
    if k > 0: seg[:xf] *= ramp
    if k < len(tl.SEGS) - 1: seg[-xf:] *= ramp[::-1]
    voice[pos:pos + len(seg)] += seg[:N - pos]
    pos += len(seg) - (xf if k < len(tl.SEGS) - 1 else 0)
# ---------------- music ----------------
BEAT = 60 / 123.0
drop_out = 2.16 - 4 * BEAT
m0 = 14.672 - drop_out
mus = load("music/132.mp3")[int(m0 * SR):][:N]
music = np.zeros((N, 2), np.float32); music[:len(mus)] = mus
# ducking from the voice envelope (attack 40 ms, release 350 ms)
env = np.abs(voice).max(1)
hop = 240
e = env[:len(env) // hop * hop].reshape(-1, hop).max(1)
edb = 20 * np.log10(e + 1e-6)
target = np.where(edb > -38, -7.0, 0.0)  # dB of extra reduction while speaking
g = np.zeros_like(target); cur = 0.0
for i, tg in enumerate(target):
    c = 1 - np.exp(-hop / SR / (0.04 if tg < cur else 0.35))
    cur += (tg - cur) * c; g[i] = cur
gain = np.repeat(10 ** (g / 20), hop)
gain = np.pad(gain, (0, N - len(gain)), constant_values=gain[-1])[:, None]
fade = np.ones((N, 1), np.float32)
fl = int(1.4 * SR); fade[-fl:, 0] = np.linspace(1, 0, fl) ** 2
fi = int(0.05 * SR); fade[:fi, 0] = np.linspace(0, 1, fi)
music = music * gain * fade * 10 ** (-16 / 20)  # bed level under voice
# ---------------- SFX ----------------
cache = {}
def sfx(id_):
    if id_ not in cache:
        x = load(f"sfx/{id_}.mp3")
        pk = np.abs(x).max() + 1e-9
        x = x / pk  # peak-normalised
        on = np.argmax(np.abs(x).max(1) > 0.03)   # trim leading silence
        x = x[on:]
        env = np.abs(x).max(1)
        cache[id_] = (x, int(np.argmax(env)))
    return cache[id_]
bus = np.zeros((N, 2), np.float32)
cues = []
def cue(t, id_, db, align="onset", maxlen=None):
    x, pk = sfx(id_)
    if maxlen:
        L = int(maxlen * SR); x = x[:L].copy(); x[-int(.04*SR):] *= np.linspace(1, 0, int(.04*SR))[:, None]
    st = int(round(t * SR)) - (pk if align == "peak" else 0)
    a, b = max(st, 0), min(st + len(x), N)
    if b <= a: return
    bus[a:b] += x[a - st:b - st] * 10 ** (db / 20)
    cues.append({"t": round(t, 3), "sfx": id_, "db": db, "align": align})

WH, IMP, POP, CLK, TYP, SHUT, SPK = -17, -15, -19, -22, -27, -20, -21
cue(0.0, 772, IMP + 2)                          # intro zoom
cue(W["mkt"], 772, IMP); cue(W["mkt"], 2364, POP)
cue(W["team"], 2358, POP - 2)
cue(W["three"], 1133, SHUT); cue(W["three"], 1143, IMP - 1)
cue(W["things"], 1464, WH - 2)
cue(W["assalu"], 1492, WH, "peak")
cue(W["miss"], 2655, IMP); cue(W["miss"], 2180, IMP - 4)
cue(W["card"][1][0], 166, WH, "peak")
for i in range(5): cue(W["brand"] + i * .045, 1125 if i % 2 == 0 else 1366, TYP)
cue(W["identity"], 1464, WH - 2)
cue(W["card1_out"], 1489, WH, "peak")
cue(W["p1_biz"], 2364, POP)
cue(W["p1_not"], 2569, CLK + 2); cue(W["p1_not"] + .04, 2655, IMP - 3)
cue(W["why"], 772, IMP); cue(W["why"], 2180, IMP - 5)
cue(W["special"], 3062, SPK)
cue(W["card"][2][0], 1133, SHUT); cue(W["card"][2][0], 1490, WH, "peak")
for i in range(8): cue(W["personal"] + i * .038, 1125 if i % 2 == 0 else 1366, TYP)
for i in range(8): cue(W["branding"] + i * .038, 1125 if i % 2 == 0 else 1366, TYP)
cue(W["card2_out"], 3115, WH, "peak")
cue(W["product"], 2364, POP)
cue(tl.o(12.90), 1490, WH, "peak")
cue(W["founder"], 2358, POP)
cue(tl.o(14.85), 166, WH, "peak")
cue(W["strong"], 1109, CLK); cue(W["identity2"], 2997, CLK - 2); cue(W["create"], 2354, POP - 1)
cue(W["third"] - .04, 1464, WH - 2)
cue(W["strategy"], 1120, CLK + 1)
cue(tl.o(18.16), 1492, WH, "peak")
cue(W["views"], 2357, POP)
cue(W["dont"], 2569, CLK + 2)
cue(tl.o(19.92), 166, WH, "peak")
cue(W["right"], 3124, CLK); cue(W["target"], 2857, CLK + 1)
cue(W["t_biz"], 1464, WH - 3)
cue(W["trust"], 2903, IMP + 1, "onset", maxlen=1.6)
cue(tl.o(24.10), 1490, WH, "peak")
cue(W["marketing"], 772, IMP); cue(W["marketing"], 2364, POP - 2)
cue(W["seen_not"], 2569, CLK + 2)
cue(W["end"], 1133, SHUT); cue(W["end"], 3115, WH, "peak")
cue(W["remembered"], 3083, SPK); cue(W["underline"], 1461, WH - 5)

mix = voice + music + bus
peak = np.abs(mix).max()
print("peak before norm", 20 * np.log10(peak))
import wave
for name, sig in [("mix", mix), ("sfx", bus), ("music", music), ("voice", voice)]:
    s16 = (np.clip(sig / max(peak, 1e-6) * 0.89, -1, 1) * 32767).astype(np.int16)
    with wave.open(f"{OUT}_{name}.wav", "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(s16.tobytes())
json.dump(cues, open(f"{OUT}_cues.json", "w"), indent=0)
print("cues", len(cues), "music offset", round(m0, 3))
