import subprocess as sp, os, sys
S=os.path.dirname(os.path.abspath(__file__)); RAW=sys.argv[1]; X=S+'/sfx/'
PK={'118934_643327':(.98,-20.4),'19307_84709':(.27,-11.5),'220191_4100837':(.32,-20.5),'351256_2247456':(.64,-14.2),'427823_2247456':(.22,-13.9),'561207_10825267':(1.97,-13.1),'60007_71257':(.07,-11.8),'60026_71257':(.09,-14.6),'drop':(.09,-13.5),'snap':(.03,-13.7),'progress-step':(.03,-14.5),'select':(.14,-13.7)}
cues=[]  # (event_time, file, target_peak_rms_dB)
cues.append((0.14,'118934_643327',-21))                      # opener: hit lands on "MotoGP" title
ins=[6.55,15.85,23.55,31.2,35.85,39.45,45.3,52.9]; wh=['427823_2247456','60026_71257','60007_71257','427823_2247456','60026_71257','60007_71257','427823_2247456','60026_71257']
for t,f in zip(ins,wh): cues.append((t,f,-27))                # into graphics
for t in [2.3,11.95,20.85,26.35,33.65,38.45,42.35,49.25,56.1]: cues.append((t,'220191_4100837',-31))  # back to A-roll
for t in [8.7,9.7,10.25,11.15,16.75]: cues.append((t+.05,'snap',-30))          # globe pins
for t in [23.67,31.32,39.57,45.42]: cues.append((t+.45,'progress-step',-31))  # card lands
for t in [4.05,13.95,58.95]: cues.append((t,'19307_84709',-32))            # key title hits
cues.append((21.95,'561207_10825267',-31))                    # riser into "4 STAGES"
cues.append((54.2,'351256_2247456',-23))                      # crossing the finish line
cues.append((61.2,'select',-31))                              # CTA
ins_args=['-i',RAW]; fl=["[0:a]aresample=48000,highpass=f=80,afftdn=nf=-30,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=150:makeup=3dB,equalizer=f=3500:t=q:w=1.2:g=2[v]"]
mix=['[v]']
for k,(t,f,tg) in enumerate(cues):
    pk,pr=PK[f]; start=t-pk; trim=max(0,-start); d=int(max(0,start)*1000)
    ins_args+=['-i',X+f+'.mp3']
    fl.append(f"[{k+1}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=start={trim},asetpts=PTS-STARTPTS,volume={tg-pr}dB,adelay={d}|{d}[s{k}]"); mix.append(f'[s{k}]')
fl.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[out]")
sp.run(['ffmpeg','-v','error','-y',*ins_args,'-filter_complex',';'.join(fl),'-map','[out]','-c:a','pcm_s16le',S+'/mix.wav'],check=True)
print('cues',len(cues))
