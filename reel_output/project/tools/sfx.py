# Synthesises a subtle SFX bed (whooshes, pops, thunder, rain, impacts, ticks, riser, chime) timed to the edit.
import numpy as np, wave, sys
SR = 48000
DUR = 44.5
out = np.zeros((int(SR * DUR), 2), np.float32)
R = np.random.default_rng(7)

def add(sig, t, gain=1.0, pan=0.0):
    i = int(t * SR); n = min(len(sig), len(out) - i)
    if n <= 0: return
    l = np.cos((pan + 1) * np.pi / 4); r = np.sin((pan + 1) * np.pi / 4)
    out[i:i + n, 0] += sig[:n] * gain * l * 1.414
    out[i:i + n, 1] += sig[:n] * gain * r * 1.414

def onepole_lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.zeros_like(x); z = 0.0
    for i in range(len(x)): z = (1 - a) * x[i] + a * z; y[i] = z
    return y

def svf_bp(x, fcs, q=1.2):  # time-varying band-pass (state variable filter)
    y = np.zeros_like(x); lp = bp = 0.0
    for i in range(len(x)):
        f = 2 * np.sin(np.pi * min(fcs[i], SR / 6) / SR)
        hp = x[i] - lp - bp / q; bp += f * hp; lp += f * bp; y[i] = bp
    return y

def whoosh(d=0.45, f0=300, f1=3500):
    n = int(d * SR); t = np.linspace(0, 1, n)
    fc = f0 * (f1 / f0) ** np.sin(t * np.pi / 2)
    s = svf_bp(R.standard_normal(n).astype(np.float32), fc, 1.6)
    env = np.sin(np.pi * t) ** 1.6
    return (s * env / (np.abs(s).max() + 1e-9)).astype(np.float32)

def pop(f=900, d=0.09):
    n = int(d * SR); t = np.arange(n) / SR
    fr = f * (1 + 1.2 * np.exp(-t * 60))
    s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 45)
    return s.astype(np.float32)

def impact(d=1.1):
    n = int(d * SR); t = np.arange(n) / SR
    sub = np.sin(2 * np.pi * np.cumsum(55 + 60 * np.exp(-t * 18)) / SR) * np.exp(-t * 4.5)
    nz = onepole_lp(R.standard_normal(n).astype(np.float32), 900) * np.exp(-t * 14) * 2.5
    s = sub + nz
    return (s / np.abs(s).max()).astype(np.float32)

def thunder(d=3.2):
    n = int(d * SR); t = np.arange(n) / SR
    crack = R.standard_normal(n) * np.exp(-t * 22) * 0.9
    rumble = onepole_lp(R.standard_normal(n).astype(np.float32), 140) * 9
    rumble *= (1 - np.exp(-t * 12)) * np.exp(-t * 1.1) * (1 + 0.5 * np.sin(2 * np.pi * 3.1 * t) * np.exp(-t))
    s = onepole_lp(crack.astype(np.float32), 2500) * 2 + rumble
    return (s / np.abs(s).max()).astype(np.float32)

def rain(d):
    n = int(d * SR)
    s = R.standard_normal(n).astype(np.float32)
    hi = s - onepole_lp(s, 1500)
    drops = (R.random(n) > 0.9993).astype(np.float32) * R.random(n).astype(np.float32)
    drops = drops - onepole_lp(drops, 2500)
    x = hi * 0.6 + drops * 6
    t = np.linspace(0, 1, n); env = np.clip(t / 0.08, 0, 1) * np.clip((1 - t) / 0.18, 0, 1)
    return (x * env / np.abs(x).max()).astype(np.float32)

def riser(d=0.75):
    n = int(d * SR); t = np.linspace(0, 1, n)
    fc = 400 * (6000 / 400) ** (t ** 2)
    s = svf_bp(R.standard_normal(n).astype(np.float32), fc, 2.5)
    tone = np.sin(2 * np.pi * np.cumsum(220 * 2 ** (t * 2)) / SR) * 0.25
    x = (s / (np.abs(s).max() + 1e-9) + tone) * t ** 2.2
    return x.astype(np.float32)

def chime(f=1318.5, d=1.8):
    n = int(d * SR); t = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * (2.6 + k)) for k, a in [(1, 1), (2.01, .35), (3.0, .18), (4.2, .08)])
    s *= (1 - np.exp(-t * 400))
    return (s / np.abs(s).max()).astype(np.float32)

W = whoosh
# section entrances & cuts
# full cutaways (bigger whoosh), head cards (lighter), MG reveals
for t in [0.85, 3.95, 5.5, 12.68, 32.5, 33.87, 39.62]:
    add(W(0.55, 250, 4200), t - 0.22, .26, 0)
for k, t in enumerate([2.42, 7.45, 9.5, 17.5, 18.72, 20.32, 21.77, 25.42, 27.87, 36.0]):
    add(W(0.38, 500, 5200), t - 0.14, .15, -.35 if k % 2 else .35)
for t in [22.78, 30.05, 41.25]:
    add(W(0.6, 200, 3600), t - 0.25, .28, 0)
add(pop(620, .14), 12.85, .14, 0)
for t in [11.10, 17.47, 25.40, 32.47]:
    add(W(0.28, 600, 5000), t - 0.12, .14, 0)
# hero word pops (very soft)
for t in [1.76, 3.02, 7.94, 12.02, 12.76, 13.6, 14.3, 15.5, 17.94, 19.3, 20.92, 22.22, 26.28, 28.1, 33.08, 37.08]:
    add(pop(880 + 40 * (int(t * 10) % 5)), t, .10, 0)
# checkmarks / nodes / coins
for t in [19.02, 20.62, 22.07, 23.95, 24.09, 24.23]: add(pop(1400, .07), t, .12, .2)
for t in [36.05, 36.3, 37.08, 38.82]: add(pop(700, .12), t, .14, -.1)
for i in range(5): add(pop(1600 + i * 120, .05), 9.6 + i * .05, .07, .4 - i * .2)
# storm
add(rain(2.9), 4.62, .10, 0)
add(thunder(3.0), 4.70, .34, 0)
add(thunder(2.2), 5.06, .12, .4)
# impacts
for t, g in [(6.62, .30), (9.66, .26), (23.52, .30), (30.12, .26), (39.66, .28)]:
    add(impact(), t, g, 0)
add(riser(0.72), 22.80, .16, 0)
# counter ticks
for k in range(9):
    tt = 30.12 + 0.83 * (1 - (1 - k / 8) ** 0.2) if k else 30.12
    add(pop(2200, .03), 30.12 + k * 0.095, .07, 0)
# outro chime
add(chime(1318.5), 41.75, .16, -.15); add(chime(1975.5), 41.95, .10, .2)
out = np.tanh(out * 1.0)
pcm = (np.clip(out, -1, 1) * 32767).astype(np.int16)
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes()); w.close()
print('peak', float(np.abs(out).max()))
