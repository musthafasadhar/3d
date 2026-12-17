import subprocess, numpy as np, json, sys
SR = 48000
S = '/tmp/claude-0/s/547781785289/scratchpad'
SRC = '/root/.claude/uploads/997b17a5-b0b1-58ef-85f8-817e96e7f0b3/f7477dff-ruffcut_3-1.mp4'
SEG = [(0.00, 4.30, 0.00), (4.66, 4.99, 4.30), (5.33, 11.56, 4.63), (11.92, 17.72, 10.86),
       (18.08, 21.68, 16.66), (22.04, 26.02, 20.26)]
END = 24.70


def load(path, ss=None, dur=None, filt=None):
    cmd = ['ffmpeg', '-v', 'error']
    if ss is not None: cmd += ['-ss', str(ss)]
    if dur is not None: cmd += ['-t', str(dur)]
    cmd += ['-i', path]
    if filt: cmd += ['-af', filt]
    cmd += ['-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    a = np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
    return a


def trim_lead(a, thr=0.003):
    m = np.abs(a).max(1)
    i = np.argmax(m > thr)
    return a[max(0, i - 48):]


N = int(END * SR)
# ---------------- voice: EDL with micro-fades ----------------
vsrc = load(SRC, filt='highpass=f=75,lowpass=f=15500,acompressor=threshold=-24dB:ratio=2.2:attack=8:release=120:makeup=2')
voice = np.zeros((N, 2), np.float32)
F = int(0.012 * SR)
for a, b, o in SEG:
    seg = vsrc[int(a * SR):int(b * SR)].copy()
    ramp = np.linspace(0, 1, F)[:, None]
    seg[:F] *= ramp; seg[-F:] *= ramp[::-1]
    i0 = int(o * SR); i1 = min(N, i0 + len(seg))
    voice[i0:i1] += seg[:i1 - i0]
# mono-ize voice for centre focus
voice[:] = voice.mean(1, keepdims=True)

# ---------------- music bed ----------------
mus = load(f'{S}/sfx/music/m623.mp3', ss=21.30, dur=END + 1)[:N]
mus = np.pad(mus, ((0, N - len(mus)), (0, 0)))
# ducking envelope from voice
env = np.abs(voice[:, 0])
win = int(0.03 * SR)
env = np.convolve(env, np.ones(win) / win, 'same')
env = np.clip(env / 0.02, 0, 1)
# smooth attack/release
sm = np.zeros_like(env); a_c = np.exp(-1 / (0.02 * SR)); r_c = np.exp(-1 / (0.35 * SR)); v = 0
step = 64
for i in range(0, N, step):
    x = env[i:i + step].max()
    v = (a_c ** step) * v + (1 - a_c ** step) * x if x > v else (r_c ** step) * v + (1 - r_c ** step) * x
    sm[i:i + step] = v
mgain = 10 ** ((-14.0 - 7.0 * sm) / 20)     # -14 dB bed, -21 dB under speech
t = np.arange(N) / SR
# lift on full-screen cards (voice still present, small lift)
for t0, t1 in [(4.30, 4.63), (7.32, 9.60), (17.74, 20.26)]:
    mgain *= 1 + 0.25 * ((t >= t0) & (t < t1))
fade_in = np.clip(t / 0.05, 0, 1)
fade_out = np.clip((END - t) / 0.9, 0, 1) ** 1.5
mus *= (mgain * fade_in * fade_out)[:, None]

# ---------------- SFX cues: (time, file, gain_dB, options) ----------------
CUES = [
    (0.00, '772', -9), (0.00, '2299', -10),
    (0.94, '2608', -20), (1.90, '3120', -15),
    (2.10, '3005', -17), (2.185, '3005', -18), (2.27, '3005', -18), (2.355, '3005', -19), (2.44, '3005', -19),
    (3.00, '166', -16), (3.46, '2608', -21),
    (4.10, '1492', -14), (4.30, '2299', -6), (4.30, '772', -12),
    (4.60, '175', -16), (4.98, '2608', -21),
    (5.62, '3120', -15), (5.95, '2531@3.0', -20, 0.48), (6.02, '2357', -16), (6.46, '1120', -14), (6.47, '221', -20),
    (6.50, '3005', -18), (6.62, '3005', -18), (6.74, '3005', -19), (6.86, '1464', -22),
    (7.18, '1490', -13), (7.35, '2299', -8), (8.00, '1464', -18), (8.06, '2299', -9),
    (8.55, '1464', -18), (8.60, '1432', -9), (8.60, '2299', -10), (9.22, '1464', -18), (9.28, '2299', -8),
    (9.48, '1492', -14), (10.24, '2608', -21), (10.84, '3115', -16), (11.30, '2608', -21),
    (11.86, '3120', -15), (12.10, '2357', -17),
    (12.66, '2568', -21), (12.75, '2568', -22), (12.84, '2568', -22), (12.93, '2568', -22), (13.02, '2568', -22), (13.11, '2568', -20),
    (13.84, '2357', -16), (14.38, '1120', -13), (14.46, '3005', -17),
    (15.16, '166', -16), (15.70, '2608', -21), (16.64, '3115', -16), (17.24, '2608', -21),
    (17.60, '1492', -13), (17.85, '2299', -8), (18.60, '2637', -13), (19.04, '2902', -10), (19.04, '2299', -9), (19.74, '3005', -16),
    (20.14, '1492', -14), (20.90, '2608', -21),
    (21.72, '3120', -15), (22.30, '2364', -15), (22.80, '2568', -22), (23.10, '2568', -23),
]
sfx = np.zeros((N, 2), np.float32)
cache = {}
for c in CUES:
    tt, name, g = c[0], c[1], c[2]
    dur = c[3] if len(c) > 3 else None
    if name not in cache:
        if '@' in name:
            f, ss = name.split('@'); a = load(f'{S}/sfx/{f}.mp3', ss=float(ss), dur=dur)
        else:
            a = trim_lead(load(f'{S}/sfx/{name}.mp3'))
        if dur:
            fl = int(0.03 * SR); a[-fl:] *= np.linspace(1, 0, fl)[:, None]
        cache[name] = a
    a = cache[name]
    pk = np.abs(a).max() + 1e-9
    a = a / pk * 10 ** (g / 20)
    i0 = int(tt * SR); i1 = min(N, i0 + len(a))
    sfx[i0:i1] += a[:i1 - i0]
sfx *= fade_out[:, None] ** 0.5

mix = voice + mus + sfx
np.save(f'{S}/work/stems.npy', np.stack([voice, mus, sfx]))
pre = f'{S}/work/mix_pre.wav'
p = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', pre],
                   input=mix.astype(np.float32).tobytes())
# two-pass loudness to -14 LUFS, -1 dBTP
m = subprocess.run(['ffmpeg', '-hide_banner', '-i', pre, '-af', 'loudnorm=I=-14:TP=-1.0:LRA=9:print_format=json', '-f', 'null', '-'],
                   capture_output=True, text=True).stderr
js = json.loads(m[m.rfind('{'):m.rfind('}') + 1])
f = (f"loudnorm=I=-14:TP=-1.0:LRA=9:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
     f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f + ',aresample=48000', '-c:a', 'pcm_s16le', f'{S}/work/mix_final.wav'])
print('measured', js['input_i'], js['input_tp'], '->', 'done')
