"""Voice cut + clean-up, ducked music bed, sfx, -14 LUFS master -> work/mix.wav"""
import json, os, re, subprocess
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); WK = os.environ.get('MOTO_WORK', ROOT + '/work'); AS = os.environ.get('MOTO_ASSETS', ROOT + '/assets')
MUSIC, MUSIC_DB = '132', float(os.environ.get('MUSIC_DB', -14))
tl = json.load(open(f'{WK}/timeline.json')); D = tl['duration']; SE = tl['speechEnd']; K = tl['keep']
I = ['-i', f'{WK}/a48.wav', '-i', f'{AS}/{MUSIC}.mp3']; fc = []
fc.append(f'[0:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit={len(K)}' + ''.join(f'[k{i}]' for i in range(len(K))))
for i, (a, b) in enumerate(K): fc.append(f'[k{i}]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.010,afade=t=out:st={b-a-.014:.3f}:d=0.014[c{i}]')
fc.append(''.join(f'[c{i}]' for i in range(len(K))) + f'concat=n={len(K)}:v=0:a=1,highpass=f=80,afftdn=nr=9:nf=-45,equalizer=f=260:t=q:w=1.2:g=-2.5,equalizer=f=3400:t=q:w=1:g=2.5,'
          f'highshelf=f=9500:g=1.5,deesser=i=0.35,acompressor=threshold=-24dB:ratio=3.2:attack=4:release=110:makeup=3.4,apad=whole_dur={D},atrim=0:{D},asplit=2[vo][key]')
# music: soft low-end bed (Mixkit 132), kept well under the voice and ducked harder while he talks
fc.append(f'[1:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{D},highpass=f=38,equalizer=f=1800:t=q:w=0.8:g=-4,'
          f'volume={MUSIC_DB}dB,afade=t=in:d=0.6,afade=t=out:st={D-2}:d=2[mu];[mu][key]sidechaincompress=threshold=0.04:ratio=4:attack=20:release=450[md]')
L = []
for i, s in enumerate(tl['sfx']):
    I += ['-i', f"{AS}/sfx/{s['id']}.wav"]; ms = int(s['t'] * 1000)
    fc.append(f"[{i+2}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={s['db']}dB,afade=t=out:st=2.4:d=0.6,adelay={ms}|{ms},apad=whole_dur={D},atrim=0:{D}[s{i}]"); L.append(f'[s{i}]')
fc.append(''.join(L) + f'amix=inputs={len(L)}:normalize=0,highpass=f=40[fx];[vo][md][fx]amix=inputs=3:normalize=0[pre]')
run = lambda e, o: subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-y'] + I + ['-filter_complex', ';'.join(fc + [e])] + o, capture_output=True, text=True)
r = run('[pre]loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json[o]', ['-map', '[o]', '-f', 'null', '-']); j = re.search(r'\{[^{}]*input_i[^{}]*\}', r.stderr)
if not j: raise SystemExit(r.stderr[-2500:])
m = json.loads(j.group(0))
r = run(f"[pre]loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,alimiter=limit=0.83:level=false,aresample=48000[o]", ['-map', '[o]', '-c:a', 'pcm_s24le', f'{WK}/mix.wav'])
print('mix rc', r.returncode, r.stderr[-500:] if r.returncode else m['input_i'])
