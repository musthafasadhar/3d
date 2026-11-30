# v4 SFX bed from Mixkit (free licence) samples; event times in ORIGINAL seconds mapped via EDL
import numpy as np, json, subprocess, wave, sys
SR = 48000; L = sys.argv[1]; E = json.load(open(sys.argv[2])); OUT = sys.argv[3]
BR = json.load(open(sys.argv[4]))['br']
def T(o):
    for s in E['segs']:
        if o < s['s']: return s['out_t0']
        if o <= s['e'] + 1e-6: return s['out_t0'] + (o - s['s'])
    l = E['segs'][-1]; return l['out_t0'] + l['e'] - l['s']
DUR = E['total'] + .5
def load(n):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{L}/{n}.mp3', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
S = {n: load(n) for n in ['whoosh_1492', 'whoosh_1490', 'swoosh_166', 'thunder_2390', 'impact_1143', 'impact_2908', 'glitch_2595', 'pop_2354', 'pop_3005', 'pop_2356',
                          'coins_1993', 'money_1999', 'riser_790', 'typing_1393', 'notification_2870', 'camera-shutter_1133']}
out = np.zeros((int(SR * (DUR + 2)), 2), np.float32)
def add(n, t, g, a=0., d=None, fade=.03):
    x = S[n][int(a * SR):]; x = x[:int(d * SR)] if d else x; x = x.copy()
    if d: f = int(fade * SR); x[-f:] *= np.linspace(1, 0, f)[:, None]
    i = int(round(t * SR))
    if i < 0: x = x[-i:]; i = 0
    n_ = min(len(x), len(out) - i); out[i:i + n_] += x[:n_] * g
# hook
add('impact_1143', 0.0, .28, a=.3); add('pop_2354', .05, .25)
# B-roll transitions
for b in BR:
    adj = any(abs(o['t1'] - b['t0']) < .05 for o in BR)
    if adj: add('swoosh_166', b['t0'] - .12, .35)
    else: add('whoosh_1492', b['t0'] - .28, .32)
for t0 in [T(22.75), T(30.05)]: add('whoosh_1490', t0 - .3, .3)
for t in [T(25.33), T(32.46)]: add('swoosh_166', t - .12, .35)
# story beats
add('thunder_2390', T(4.72) - .25, .55, a=1.25, d=2.4, fade=.5)
add('pop_2354', T(5.5), .22); add('pop_2354', T(6.62), .22)
add('impact_2908', T(6.62) - .85, .26); add('glitch_2595', T(6.62), .2)
add('impact_1143', T(9.64) - .35, .26); add('coins_1993', T(9.9), .3)
add('riser_790', T(12.68) - 2.3, .18); add('pop_3005', T(12.8), .3)
for t in [13.6, 14.3, 15.5]: add('pop_3005', T(t), .28)
for t in [18.86, 20.48, 21.92]: add('pop_2356', T(t), .3)
add('riser_790', T(23.52) - 2.3, .26); add('impact_1143', T(23.52) - .35, .36)
for i in range(3): add('pop_3005', T(24.0) + i * .13, .25)
add('camera-shutter_1133', T(25.6), .18)
for k in range(8): add('pop_3005', T(30.12) + k * .1, .07)
add('money_1999', T(30.95), .4)
add('glitch_2595', T(36.55), .12)
add('typing_1393', T(37.35), .32, a=2.55, d=.7, fade=.08)
add('impact_1143', T(39.66) - .35, .22); add('notification_2870', T(39.75), .16)
# rhythm: soft tick on each keyword reveal
for t in [1.76, 3.02, 8.26, 12.02, 17.94, 19.3, 20.92, 21.8, 26.28, 28.1, 33.08, 34.6, 37.08]: add('pop_3005', T(t), .08)
o = np.tanh(out[:int(SR * DUR)] * .9)
w = wave.open(OUT, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(o, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
print('ok', DUR)
