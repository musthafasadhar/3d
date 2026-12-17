"""Repair the hard splices in the raw voice track.

The uploaded clip was already jump-cut: each join is a ~30 ms run of digital
silence, and at several joins a word is chopped mid-vowel. For each splice:
  * a chopped vowel gets a natural release: its own last pitch periods are
    overlap-added (PSOLA-style) and decay to nothing over 60-90 ms,
  * the dead digital silence is filled with the recording's own room tone,
  * the next phrase starts with a click-free 4 ms fade-in.
"""
import subprocess, numpy as np, json
S = "/tmp/claude-0/s/083268505630/scratchpad"
SR = 48000

raw = np.frombuffer(subprocess.run(
    ["ffmpeg", "-nostdin", "-v", "error", "-i", S + "/raw.mp4", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
    capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
mono = raw.mean(1)

def rms_db(y): return 20 * np.log10(np.sqrt((y.astype(np.float64) ** 2).mean()) + 1e-12)

# ---- find splices (runs of digital silence > 8 ms)
quiet = np.abs(mono) < 3e-4
d = np.diff(np.r_[0, quiet.astype(np.int8), 0]); st = np.where(d == 1)[0]; en = np.where(d == -1)[0]
gaps = [(s, e) for s, e in zip(st, en) if e - s > 0.008 * SR and s > 0.2 * SR]

# ---- room tone: quietest 250 ms window of real (non-digital) signal
w = int(0.04 * SR); best = None
for i in range(int(0.2 * SR), len(mono) - w, int(0.005 * SR)):
    seg = raw[i:i + w]
    if (np.abs(seg.mean(1)) < 2e-5).mean() > 0.002: continue
    r = rms_db(seg)
    if best is None or r < best[0]: best = (r, i)
tone = raw[best[1]:best[1] + w].copy()
tone -= tone.mean(0)
print(f"room tone from {best[1]/SR:.2f}s at {best[0]:.1f} dB")

def room(n, rng):
    # random-phase looping of the room tone with crossfades
    out = np.zeros((n, 2), np.float32); hop = len(tone) // 2; win = np.hanning(len(tone))[:, None]
    k = -rng.integers(0, hop)
    while k < n:
        a, b = max(k, 0), min(k + len(tone), n)
        out[a:b] += (tone * win)[a - k:b - k]
        k += hop
    return out

def period(x):
    x = x - x.mean(); ac = np.correlate(x, x, "full")[len(x) - 1:]
    lo, hi = int(SR / 380), int(SR / 75)
    p = lo + int(np.argmax(ac[lo:hi])); conf = ac[p] / (ac[0] + 1e-12)
    return p, conf

rng = np.random.default_rng(7)
out = raw.copy()
log = []
def lvl(i, n=96): return rms_db(mono[i:i + n])
for s, e in gaps:
    # true hole: walk back over the source's own fade-out, forward over its near-silent fade-in
    c = s
    while c > s - int(0.04 * SR) and lvl(c - 96) < -40: c -= 48
    e2 = e
    while e2 < e + int(0.15 * SR) and lvl(e2) < -45: e2 += 48
    pre_db = rms_db(mono[c - int(0.03 * SR):c]); post_db = rms_db(mono[e2:e2 + int(0.03 * SR)])
    chopped = pre_db > -30
    hole = e2 - c
    # 1) room tone across the whole hole, 3 ms crossfades at both edges
    rt = room(hole, rng); out[c:e2] = rt
    xf = 144; r = np.linspace(0, 1, xf)[:, None]
    out[c - xf:c] = raw[c - xf:c] * (1 - r) + room(xf, rng) * r
    out[e2:e2 + xf] = raw[e2:e2 + xf] * r + room(xf, rng) * (1 - r)
    rel_len = 0.0
    if chopped:
        # 2) natural release from the speaker's own last pitch periods (taken before the fade)
        q = c - 96
        p, conf = period(mono[q - int(0.04 * SR):q])
        rel_len = float(np.clip(hole / SR * 0.9, 0.05, 0.11))
        L = int(rel_len * SR)
        if conf > 0.3:
            grain = raw[q - 2 * p:q].copy() * np.hanning(2 * p)[:, None]
            ext = np.zeros((L + 2 * p, 2), np.float32); k = -p
            while k < L:
                a0 = max(k, 0); g0 = a0 - k; b0 = min(k + 2 * p, L + 2 * p)
                ext[a0:b0] += grain[g0:g0 + (b0 - a0)]; k += p
            ext = ext[:L]
        else:
            ext = raw[q - L:q][::-1].copy()
        tt = np.linspace(0, 1, L); ext *= ((0.5 * (1 + np.cos(np.pi * tt))) ** 1.4)[:, None]
        ref = np.sqrt((raw[q - 480:q] ** 2).mean()); cur = np.sqrt((ext[:480] ** 2).mean()) + 1e-12
        ext *= min(ref / cur, 2.5)
        # start the release 2 ms before the source fade (crossfade) and run into the hole
        st0 = q; xf2 = 96; r2 = np.linspace(0, 1, xf2)[:, None]
        seg = out[st0:st0 + L].copy()
        seg[:xf2] = raw[st0:st0 + xf2] * (1 - r2) + ext[:xf2] * r2 + room(xf2, rng) * 0.5 * r2
        seg[xf2:] = seg[xf2:] * 0.7 + ext[xf2:len(seg)]
        out[st0:st0 + len(seg)] = seg
    log.append({"t": round(s / SR, 3), "hole_ms": round(hole / SR * 1000, 1), "pre_db": round(float(pre_db), 1),
                "post_db": round(float(post_db), 1), "chopped": bool(chopped), "release_ms": round(rel_len * 1000)})
    print(log[-1])

import wave
pcm = (np.clip(out, -1, 1) * 32767).astype(np.int16)
with wave.open(S + "/audio/voice_repaired.wav", "wb") as wv:
    wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes(pcm.tobytes())
json.dump(log, open(S + "/audio/splices.json", "w"), indent=0)
