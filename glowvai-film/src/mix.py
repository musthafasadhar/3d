# python3 mix.py -> audio/final.wav. Places audio/vo/<line id>.wav at the times in timeline.json and ducks the music.
import numpy as np, soundfile as sf, json, os, scipy.signal as ss, subprocess
A=os.path.dirname(os.path.abspath(__file__))+'/../audio/'; m,SR=sf.read(A+'score.wav'); N=len(m); v=np.zeros(N)
def load(p):
    x,r=sf.read(p); x=x.mean(1) if x.ndim>1 else x; return ss.resample_poly(x,SR,r) if r!=SR else x
TL=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/timeline.json'))['lines']
for i,L in TL.items():
    p=A+'vo/%s.wav'%i
    if os.path.exists(p): x=load(p)*(1.5 if i=='t2' else 1); s=int(L['a']*SR); x=x[:N-s]; v[s:s+len(x)]+=x
    else: print('no voice for',i)
if abs(v).max()>0:
    v=ss.sosfilt(ss.butter(2,75,'high',fs=SR,output='sos'),v); v+=.35*ss.sosfilt(ss.butter(1,[110,240],'band',fs=SR,output='sos'),v)+.25*ss.sosfilt(ss.butter(1,[2800,6000],'band',fs=SR,output='sos'),v)
    r=np.sqrt(ss.fftconvolve(v**2,np.ones(2400)/2400,'same').clip(0)); g=np.minimum(1,(.09/np.maximum(r,1e-4))**.45); v=v*g; v/=np.sqrt((v[abs(v)>.01]**2).mean()); v*=.20
    env=np.clip(ss.sosfiltfilt(ss.butter(1,3,'low',fs=SR,output='sos'),(r>.01).astype(float)),0,1); m=m*(1-.80*env)[:,None]
    for i,L in TL.items(): # how far each line sits above the music and effects under it
        a,b=int(L['a']*SR),int(L['b']*SR); q=lambda x:10*np.log10((x**2).mean()+1e-12); print(i,'%+.1f'%(q(v[a:b])-q(m[a:b].mean(1))),end='  ')
    print('(voice minus bed, dB)')
out=np.tanh((m+v[:,None])*1.0); sf.write(A+'pre.wav',out,SR,subtype='PCM_24')
import re
q=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',A+'pre.wav','-af','ebur128=framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr; I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',q)[-1])
subprocess.run(['ffmpeg','-v','error','-y','-i',A+'pre.wav','-af',f'volume={-14-I}dB,aresample=192000,alimiter=limit=0.71:attack=2:release=50:level=false','-ar','48000',A+'final.wav'],check=True); os.remove(A+'pre.wav'); print('loudness',I,'-> -14 LUFS')
