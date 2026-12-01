import json, subprocess, numpy as np
SR=48000
def load(f, ss=None, dur=None):
    cmd=['ffmpeg','-v','error']+(['-ss',str(ss)] if ss is not None else [])+['-i',f]+(['-t',str(dur)] if dur else [])+['-ac','2','-ar',str(SR),'-f','f32le','-']
    return np.frombuffer(subprocess.run(cmd,capture_output=True).stdout,np.float32).reshape(-1,2).copy()
def write(a,f):
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-c:a','pcm_f32le',f],input=a.astype(np.float32).tobytes())
P=json.load(open('plate.json')); N=int(P['duration']*SR)
src=load('/root/.claude/uploads/ddcd6a9c-6515-531b-89ce-1fcc2b56d153/b5b45f41-IMG_3288.mov')
# ---- voice: cut segments, 12 ms equal-power crossfades
voice=np.zeros((N,2),np.float32); xf=int(0.012*SR); o=0
for a,b in P['segments']:
    seg=src[int(a*SR):int(b*SR)].copy(); n=len(seg)
    ramp=np.sin(np.linspace(0,np.pi/2,xf))[:,None]
    seg[:xf]*=ramp; seg[-xf:]*=ramp[::-1]
    s=int(o*SR); e=min(N,s+n); voice[s:e]+=seg[:e-s]; o+=b-a
write(voice,'a_voice.wav')
# ---- music: drop (12.0 s in track) lands on "NO." at 9.36 s
off=12.0-9.36
mus=load('music/m480.mp3',ss=off,dur=P['duration'])[:N]
m=np.zeros((N,2),np.float32); m[:len(mus)]=mus
t=np.arange(N)/SR
env=np.clip(t/0.25,0,1)*np.clip((P['duration']-t)/1.6,0,1)
m*=env[:,None]
write(m,'a_music.wav')
# ---- sfx
sfx=json.load(open('ov/sfx.json')); bus=np.zeros((N,2),np.float32); cache={}
for tt,name,g in sfx:
    if name not in cache:
        x=load(f'sfx_raw/{name}.mp3')
        lv=np.abs(x).max(1); thr=10**(-45/20)*max(1e-6,lv.max()/1.0)
        idx=np.argmax(lv>max(thr,1e-4)); x=x[max(0,idx-int(0.004*SR)):]
        x=x[:int(2.5*SR)]
        fade=min(len(x),int(0.3*SR)); x[-fade:]*=np.linspace(1,0,fade)[:,None]
        x/= (np.sqrt((x**2).mean())+1e-9); x*=0.12   # RMS-normalize, then per-cue gain
        cache[name]=x
    x=cache[name]*(10**(g/20)); s=int(tt*SR); e=min(N,s+len(x)); bus[s:e]+=x[:e-s]
write(bus,'a_sfx.wav')
print('ok', N/SR, 'cues', len(sfx), 'sfx peak', np.abs(bus).max())
