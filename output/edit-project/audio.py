import numpy as np, soundfile as sf, subprocess, os
from scipy.signal import butter, sosfilt, sosfiltfilt
SR = 48000
D = os.path.dirname(os.path.abspath(__file__))

def load(path, sr=SR):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(sr), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()

def db(x): return 10 ** (x / 20)

def voice_chain(x):
    """dialogue clean-up: HPF, mud cut, presence lift, gentle compression, de-ess-ish shelf."""
    hp = butter(2, 85, "high", fs=SR, output="sos"); x = sosfilt(hp, x, axis=0)
    mud = butter(2, [250, 450], "bandstop", fs=SR, output="sos")
    x = 0.82 * x + 0.18 * sosfilt(mud, x, axis=0)
    pres = butter(2, [2500, 5500], "band", fs=SR, output="sos"); x = x + 0.22 * sosfilt(pres, x, axis=0)
    # RMS compressor (4:1 above -24 dBFS), 10ms attack / 120ms release
    mono = np.abs(x).mean(1); env = np.zeros_like(mono); a, r = np.exp(-1 / (0.01 * SR)), np.exp(-1 / (0.12 * SR)); e = 0
    for i in range(0, len(mono), 64):
        v = mono[i:i + 64].max(); e = a * e + (1 - a) * v if v > e else r * e + (1 - r) * v; env[i:i + 64] = e
    lvl = 20 * np.log10(env + 1e-6); gr = np.where(lvl > -24, (lvl + 24) * (1 - 1 / 4), 0)
    x = x * db(-gr)[:, None]
    return x

def cut_dialogue(src, clips, xf=0.012):
    n = int(xf * SR); out = []
    for a, b in clips:
        seg = src[int(a * SR):int(b * SR)].copy()
        ramp = np.linspace(0, 1, n)[:, None]
        seg[:n] *= ramp; seg[-n:] *= ramp[::-1]
        out.append(seg)
    return np.concatenate(out)

def place(bus, clip, t, gain_db=0.0):
    i = int(t * SR)
    if i >= len(bus) or i + len(clip) <= 0: return
    c = clip * db(gain_db)
    if i < 0: c = c[-i:]; i = 0
    j = min(len(bus), i + len(c)); bus[i:j] += c[:j - i]

def envelope(x, win=0.05):
    m = np.abs(x).mean(1); k = int(win * SR)
    return np.convolve(m, np.ones(k) / k, "same")

def duck_curve(voice, depth_db=-13, thr=0.012, att=0.06, rel=0.45):
    env = envelope(voice); on = (env > thr).astype(np.float32)
    g = np.zeros_like(on); a, r = np.exp(-1 / (att * SR)), np.exp(-1 / (rel * SR)); s = 0.0
    step = 32
    for i in range(0, len(on), step):
        tgt = on[i]; s = (a * s + (1 - a) * tgt) if tgt > s else (r * s + (1 - r) * tgt); g[i:i + step] = s
    return db(depth_db * g)

def loudnorm_file(inp, outp, I=-14):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", inp, "-af", f"loudnorm=I={I}:TP=-1.0:LRA=9", "-ar", str(SR), outp], check=True)
