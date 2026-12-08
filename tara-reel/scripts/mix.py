"""Final audio mix from src/timeline.json -> out/mix.wav, then mux with the rendered video."""
import json, os, subprocess, re
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
tl = json.load(open(f'{R}/src/timeline.json'))
D = tl['duration']; SE = tl['speechEnd']; MO = tl['musicOffset']
inputs = ['-i', f'{R}/public/raw/voice_raw.wav', '-i', f'{R}/public/music/720.mp3']
fc = []
# voice: clean, present, controlled
fc.append("[0:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=75,afftdn=nr=8:nf=-42,"
          "equalizer=f=260:t=q:w=1.2:g=-2.5,equalizer=f=3400:t=q:w=1.0:g=2.5,highshelf=f=9500:g=1.5,"
          "deesser=i=0.35,acompressor=threshold=-21dB:ratio=3.2:attack=4:release=90:makeup=3,"
          f"apad=whole_dur={D},atrim=0:{D},asplit=2[vo][vkey]")
# music: from the build into the groove, soft top end, ducked by the voice
fc.append(f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim={MO}:{MO + D},asetpts=PTS-STARTPTS,"
          f"lowpass=f=11000,equalizer=f=80:t=q:w=1:g=2,volume=3dB,afade=t=in:d=0.25,afade=t=out:st={D - 1.4}:d=1.4[mus]")
fc.append("[mus][vkey]sidechaincompress=threshold=0.06:ratio=3:attack=25:release=350:makeup=1[musd]")
sfx_labels = []
for i, s in enumerate(tl['sfx']):
    inputs += ['-i', f"{R}/public/sfx/{s['id']}.wav"]
    idx = len(inputs) // 2 - 1
    t = max(0.0, s['t']); delay = int(round(t * 1000))
    fc.append(f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=start={s['off']},asetpts=PTS-STARTPTS,"
              f"volume={s['db']}dB,afade=t=out:st=2.6:d=0.6,adelay={delay}|{delay},apad=whole_dur={D},atrim=0:{D}[s{i}]")
    sfx_labels.append(f"[s{i}]")
fc.append(''.join(sfx_labels) + f"amix=inputs={len(sfx_labels)}:normalize=0,highpass=f=40[sfxbus]")
fc.append("[vo][musd][sfxbus]amix=inputs=3:normalize=0:weights=1 1 1[pre]")

def run(extra_fc, out_args):
    cmd = ['ffmpeg', '-hide_banner', '-nostats', '-y'] + inputs + ['-filter_complex', ';'.join(fc + [extra_fc])] + out_args
    return subprocess.run(cmd, capture_output=True, text=True)

# pass 1: measure
r = run("[pre]loudnorm=I=-14:TP=-1.2:LRA=9:print_format=json[out]", ['-map', '[out]', '-f', 'null', '-'])
mm = re.search(r'\{[^{}]*"input_i"[^{}]*\}', r.stderr)
if not mm: print(r.stderr[-3000:]); raise SystemExit(1)
m = json.loads(mm.group(0))
ln = (f"loudnorm=I=-14:TP=-1.2:LRA=9:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
      f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
r = run(f"[pre]{ln},alimiter=limit=0.84:attack=3:release=60:level=false,aresample=48000[out]", ['-map', '[out]', '-c:a', 'pcm_s24le', f'{R}/out/mix.wav'])
print('rc', r.returncode, r.stderr[-600:] if r.returncode else 'mix ok', 'measured', m['input_i'])
