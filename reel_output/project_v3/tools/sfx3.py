# Subtle UI sound bed for v3 (times given in ORIGINAL seconds, mapped through the EDL)
import numpy as np, wave, json, sys
SR = 48000
E = json.load(open(sys.argv[1])); OUT = sys.argv[2]
DUR = E['total'] + .5
def T(o):
    for s in E['segs']:
        if o < s['s']: return s['out_t0']
        if o <= s['e'] + 1e-6: return s['out_t0'] + (o - s['s'])
    l = E['segs'][-1]; return l['out_t0'] + l['e'] - l['s']
out = np.zeros((int(SR * DUR) + SR, 2), np.float32); R = np.random.default_rng(11)
def add(sig, t, g=1., pan=0.):
    i = int(t * SR); n = min(len(sig), len(out) - i)
    if n > 0: out[i:i + n, 0] += sig[:n] * g * (1 - max(0, pan)); out[i:i + n, 1] += sig[:n] * g * (1 + min(0, pan))
def lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); z = 0.
    for i in range(len(x)): z = (1 - a) * x[i] + a * z; y[i] = z
    return y
def pop(f=900, d=.09, k=45):
    t = np.arange(int(d * SR)) / SR; fr = f * (1 + 1.1 * np.exp(-t * 60)); return (np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * k)).astype(np.float32)
def click(d=.018):
    n = int(d * SR); x = R.standard_normal(n).astype(np.float32); x = x - lp(x, 2500); return x * np.exp(-np.arange(n) / SR * 260) * .8
def swish(d=.32, f0=900, f1=5000):
    n = int(d * SR); t = np.linspace(0, 1, n); x = R.standard_normal(n).astype(np.float32)
    hi = x - lp(x, f0 + (f1 - f0) * .5); env = np.sin(np.pi * t) ** 2; return (hi * env / (np.abs(hi).max() + 1e-9)).astype(np.float32)
def glitch(d=.35):
    n = int(d * SR); t = np.arange(n) / SR; sq = np.sign(np.sin(2 * np.pi * (180 + 900 * (np.floor(t * 40) % 5)) * t)) * .5
    gate = (np.floor(t * 60) % 3 != 0).astype(np.float32); return (sq * gate * np.exp(-t * 6)).astype(np.float32)
def scratch(d=.28):
    n = int(d * SR); x = R.standard_normal(n).astype(np.float32); x = x - lp(x, 3000); t = np.linspace(0, 1, n); return x * np.sin(np.pi * t) ** .7 * .7
def chime(f=1318.5, d=1.2):
    t = np.arange(int(d * SR)) / SR; s = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * (3 + k)) for k, a in [(1, 1), (2.01, .3), (3, .12)]); return (s * (1 - np.exp(-t * 400)) / 1.4).astype(np.float32)

for t in [1.0, 1.45, 2.9, 33.08, 35.06, 25.55]: add(pop(760, .1), T(t), .16, -.2)               # photo cards
for t in [4.72, 6.62, 8.2, 12.76, 17.9, 27.88]: add(pop(1050, .08), T(t), .15, .2)             # glass widgets
for t in [13.6, 14.3, 15.5]: add(pop(620, .14, 30), T(t), .17)                                    # bubbles
for t in [18.86, 20.48, 21.92]: add(pop(1500, .06, 70), T(t), .14, .15)                          # checkmarks
add(glitch(), T(1.7), .07)                                                                           # mosaic glitch on "Months"
for t in [6.62, 36.6]: add(scratch(), T(t), .12)                                                     # strike-throughs
for t in [23.2, 37.0]: add(swish(.3, 600, 3000), T(t) - .1, .12)                                    # typing bar opens
for k in range(6): add(click(), T(23.4) + k * (T(23.9) - T(23.4)) / 6, .22, (k % 2 - .5) * .3)      # typing "Kheyti"
for k in range(12): add(click(), T(37.1) + k * (T(37.9) - T(37.1)) / 12, .22, (k % 2 - .5) * .3)   # typing "Rental model"
for k in range(9): add(pop(2300, .025, 120), T(30.12) + k * .09, .07)                             # counter ticks
for t in [1.76, 3.02, 4.72, 5.95, 8.26, 9.64, 12.02, 12.76, 13.6, 15.5, 17.94, 19.3, 20.92, 21.8, 23.52, 26.28, 28.1, 30.12, 33.08, 34.6, 37.08, 39.66]:
    add(swish(.22, 1500, 6000), T(t) - .06, .055)                                                    # keyword reveals
add(chime(1318.5), T(39.66), .09); add(chime(1975.5), T(39.75), .06)
o = np.tanh(out[:int(SR * DUR)])
w = wave.open(OUT, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(o, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
print('ok', DUR)
