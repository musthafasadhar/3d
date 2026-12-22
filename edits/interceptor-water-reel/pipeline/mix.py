"""Sound design for edit1: dialogue (cleaned), ducked music bed, whooshes on transitions, UI ticks on graphics."""
import sys, subprocess, numpy as np
sys.path.insert(0, '.')
import edit1
from titles import Badge, Pill, Punch, Hook, EndCard

SR = 48000
RAW = '/root/.claude/uploads/714536cf-aa13-5a8e-be2d-fb617d9578f4/0bccfd77-VID-20261221-WA0035.mp4'
AUD = '../aud/'
UI = '/root/.claude/skills/real-sfx/vendor/node_modules/uisfx/sounds/studio/'
OUT = sys.argv[1] if len(sys.argv) > 1 else '../out/mix.wav'


def load(p, af=None, ss=None, t=None):
    cmd = ['ffmpeg', '-v', 'error'] + (['-ss', f'{ss:.4f}', '-t', f'{t:.4f}'] if ss is not None else []) + ['-i', p]
    if af: cmd += ['-af', af]
    cmd += ['-f', 'f32le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()


def db(x): return 10 ** (x / 20)


def fade(a, fi, fo):
    n = len(a); fi = min(int(fi * SR), n); fo = min(int(fo * SR), n)
    if fi: a[:fi] *= np.linspace(0, 1, fi)[:, None]
    if fo: a[n - fo:] *= np.linspace(1, 0, fo)[:, None]
    return a


N = int(round(edit1.TOTAL * SR)) + SR // 2
dlg = np.zeros((N, 2), np.float32)
sfx = np.zeros((N, 2), np.float32)

# ---------------------------------------------------------------- dialogue
VOICE_AF = ('highpass=f=85,afftdn=nr=8:nf=-30,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1.2:g=2.5,'
            'acompressor=threshold=-21dB:ratio=3:attack=6:release=140:makeup=2')
src = load(RAW, af=VOICE_AF)
t = 0.0
outro_start = None
for c in edit1.CLIPS:
    a, b = c['src_in'], c['src_out']
    if c.get('freeze'):                 # freeze frame: no source sound
        t += c['dur']; continue
    seg = src[int(a * SR):int(b * SR)].copy()
    if a >= 200.0:                      # starter-button press: lift the real engine crank
        seg *= db(9)
    seg = fade(seg, 0.012, 0.012)
    i = int(round(t * SR)); dlg[i:i + len(seg)] += seg[:N - i]
    if a >= 195.0 and outro_start is None:
        outro_start = t
    t += b - a

# ---------------------------------------------------------------- music bed (seamless 10-bar extension)
m = load(AUD + 'm_inspiring06_tyops_by.mp3')
L, X, XF = int(25.263 * SR), int(35.0 * SR), int(0.08 * SR)
ext = np.concatenate([m[:X], m[X - L:]])
w = np.linspace(0, 1, XF)[:, None]
ext[X - XF:X] = m[X - XF:X] * (1 - w) + m[X - L - XF:X - L] * w
music = np.zeros((N, 2), np.float32); music[:min(N, len(ext))] = ext[:N]
music = fade(music, 0.25, 0)

# sidechain-style duck from the dialogue envelope
mono = np.abs(dlg).mean(1)
win = int(0.03 * SR)
env = np.sqrt(np.convolve(mono ** 2, np.ones(win) / win, 'same'))
speech = (20 * np.log10(env + 1e-9) > -38).astype(np.float32)
# hold speech flag through short gaps (< 0.35 s) so the bed does not pump between words
hold = int(0.35 * SR)
speech = np.convolve(speech, np.ones(hold), 'same') > 0
g_db = np.where(speech, -19.0, -12.0)
eng_t = 83.96                            # engine crank on the timeline
tt = np.arange(N) / SR
g_db = np.where(tt >= outro_start - 0.2, -9.0, g_db)            # outro b-roll: bed comes up
g_db = np.where(tt >= eng_t - 0.15, -9.0 - np.clip((tt - eng_t + 0.15) / 0.9, 0, 1) * 13, g_db)  # make room for engine
# smooth: fast attack (duck), slower release
g = np.empty(N, np.float32); cur = g_db[0]
a_att, a_rel = 1 - np.exp(-1 / (0.05 * SR)), 1 - np.exp(-1 / (0.35 * SR))
for k in range(0, N, 48):               # 1 ms control rate
    tgt = g_db[k]; cur += (tgt - cur) * (1 - (1 - (a_att if tgt < cur else a_rel)) ** 48)
    g[k:k + 48] = cur
music *= db(g)[:, None]
music = fade(music, 0, 0.6)


# ---------------------------------------------------------------- sfx
def put(path, at, gain_db, peak=0.0, af=None):
    s = load(path, af=af) * db(gain_db)
    i = int(round((at - peak) * SR))
    if i < 0: s = s[-i:]; i = 0
    n = min(len(s), N - i)
    sfx[i:i + n] += s[:n]


WHIP, ZOOM, SOFT = AUD + 'w_swipe_qubodup_cc0.mp3', AUD + 'w_deep_kinoton_cc0.mp3', AUD + 'w_swosh_qubodup_cc0.mp3'
cues = []
t = 0.0
for c in edit1.CLIPS:
    if c['tin'] in ('whip', 'vwhip'): put(WHIP, t, -9, 0.057); cues.append((t, 'whip'))
    if c['tin'] == 'zoom': put(ZOOM, t, -13, 0.649); cues.append((t, 'zoom'))
    t += c.get('dur', c['src_out'] - c['src_in'])
clip_cuts = [c[0] for c in cues]
for b in edit1.BROLL:
    if any(abs(b['t'] - x) < 0.1 for x in clip_cuts): b = dict(b, tin='cut')
    if b['tin'] == 'whip': put(WHIP, b['t'], -10, 0.057); cues.append((b['t'], 'whip in'))
    if b['tin'] == 'zoom': put(ZOOM, b['t'], -15, 0.649); cues.append((b['t'], 'zoom in'))
    if b['tout'] == 'whip': put(WHIP, b['t'] + b['dur'], -10, 0.057, af='atempo=1.0,aecho=0.6:0.3:20:0.2'); cues.append((b['t'] + b['dur'], 'whip out'))
    if b['mode'] == 'pip': put(UI + 'swipe.mp3', b['t'], -14); cues.append((b['t'], 'pip'))

ACCENT = {'WATER?': (SOFT, -12), 'CRACKS': (SOFT, -12), 'PARK IT': (SOFT, -12)}
for x in edit1.make_texts():
    if isinstance(x, EndCard):
        pass                             # the real engine crank is the accent here
    elif isinstance(x, Badge):
        put(UI + 'select.mp3', x.t0, -15); cues.append((x.t0, 'badge'))
    elif isinstance(x, Pill):
        put(UI + 'progress-step.mp3', x.t0, -15); cues.append((x.t0, 'pill'))
    elif isinstance(x, Hook):
        word = getattr(x, 'big_text', None)
        if word in ACCENT:
            p, gdb = ACCENT[word]
            put(p, x.big_t, gdb, 0.649 if p == ZOOM else 0.07); cues.append((x.big_t, word))

# ---- comedy sounds supplied by the user
UP = '/root/.claude/uploads/714536cf-aa13-5a8e-be2d-fb617d9578f4/'
TALENT, FAH, TUM = UP + 'c88cc612-AUD-20261221-WA0094.m4a', UP + 'ae41edda-fahhh_KcgAXfs_1.mp3', UP + 'bad5bb34-AUD-20261221-WA0095.m4a'
holds = []
t = 0.0
for c in edit1.CLIPS:
    if c.get('freeze'): holds.append(t)
    t += c.get('dur', c['src_out'] - c['src_in'])
put(TALENT, holds[0], -9.5, 0.30); cues.append((holds[0], 'talented dialogue'))
fah_t = edit1.T(18.15) - 0.05                # right as "...with water." ends, flowing into the next shot
put(FAH, fah_t, 0.0, 0.33); cues.append((fah_t, 'fahhh'))
stop_t = [x.big_t for x in edit1.make_texts() if getattr(x, 'big_text', '') == 'STOP!'][0]
for at in (stop_t, edit1.T(13.0) - 0.04, edit1.T(66.74)):
    put(TUM, at, -14, 0.36); cues.append((at, 'tum'))
mix = dlg + sfx                          # music removed on request
import os
if os.environ.get("STEMS"):
    for nm, st in (("dlg", dlg), ("mus", music), ("sfx", sfx)):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", f"../out/stem_{nm}.wav"], input=st.astype("<f4").tobytes(), check=True)
mix = mix[:int(round(edit1.TOTAL * SR))]
tmp = OUT.replace('.wav', '_pre.wav')
mix *= 0.89 / max(np.abs(mix).max(), 1e-6)
pcm = (np.clip(mix, -1, 1) * 32767).astype('<i2')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', '-', tmp], input=pcm.tobytes(), check=True)
for c in sorted(cues): print(f'{c[0]:7.2f}  {c[1]}')
print('outro', outro_start, 'peak', np.abs(mix).max())

# two-pass loudness normalisation to -14 LUFS, -1.5 dBTP
import json, re
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', tmp, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
af = (f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
      f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', af, '-ar', '48000', OUT], check=True)
print('measured', j['input_i'], j['input_tp'])
