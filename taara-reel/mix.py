#!/usr/bin/env python3
"""Audio mix for the reel: voice (normalised) + music bed ducked under the voice + SFX bus.

Usage: python3 mix.py <assets_dir> <sfx.json> <out.wav> [music, relative to assets_dir] [music start, s]
Default music: audio/mus/m_363.mp3 (dark trap, ~143 BPM, matched to STYLE_REFERENCE_2.md).
"""
import sys, json, subprocess
import numpy as np

A, CUES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
MUSIC = sys.argv[4] if len(sys.argv) > 4 else 'audio/mus/m_363.mp3'
MUSIC_START = float(sys.argv[5]) if len(sys.argv) > 5 else 13.70   # m_363: skip the intro, beat drops on frame 0
SR, DUR = 48000, 45.2
N = int(SR * DUR)

def decode(path):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32).reshape(-1, 2)

bus = np.zeros((N, 2), np.float32)
cache = {}
for c in json.load(open(CUES)):
    if c['file'] not in cache: cache[c['file']] = decode(f"{A}/audio/{c['file']}")
    clip = cache[c['file']] * c['vol']
    st = int(round(c['t'] * SR)); off = 0
    if st < 0: off, st = -st, 0
    seg = clip[off:off + N - st].copy()
    if 'dur' in c:                       # trim long tails with a short fade
        n = int(c['dur'] * SR); seg = seg[:n]
        f = min(len(seg), int(0.25 * SR)); seg[len(seg) - f:] *= np.linspace(1, 0, f, dtype=np.float32)[:, None]
    bus[st:st + len(seg)] += seg
# gentle bus limiter so stacked hits never clip
peak = np.abs(bus).max()
if peak > 0.8: bus *= 0.8 / peak
sfx_path = OUT.replace('.wav', '_sfx.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', sfx_path],
               input=bus.tobytes(), check=True)

flt = (f"[0:a]aresample={SR},highpass=f=75,acompressor=threshold=-24dB:ratio=2.5:attack=8:release=120:makeup=2,"
       f"loudnorm=I=-14:TP=-1.5:LRA=9,aresample={SR},apad=whole_dur={DUR},asplit=2[vo][vk];"
       f"[1:a]aresample={SR},atrim={MUSIC_START}:{MUSIC_START + DUR},asetpts=PTS-STARTPTS,volume=0.30,afade=t=in:d=0.05,afade=t=out:st=43.9:d=1.3[m];"
       f"[m][vk]sidechaincompress=threshold=0.015:ratio=6:attack=25:release=400[md];"
       f"[2:a]aresample={SR},lowpass=f=5000,volume=0.55[fx];"
       f"[vo][md][fx]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.84:level=disabled,atrim=0:{DUR}[out]")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{A}/raw.mov', '-i', f'{A}/{MUSIC}', '-i', sfx_path,
                '-filter_complex', flt, '-map', '[out]', '-ac', '2', '-ar', str(SR), OUT], check=True)
print('wrote', OUT)
