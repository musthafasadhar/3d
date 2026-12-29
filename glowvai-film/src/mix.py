# python3 mix.py  -> audio/final.wav. Uses audio/vo/01.wav..16.wav (one per line in vo_lines.json) or one full-length audio/vo.wav if present.
import numpy as np, soundfile as sf, json, os, scipy.signal as ss, subprocess
A=os.path.dirname(os.path.abspath(__file__))+'/../audio/'; m,SR=sf.read(A+'score.wav'); N=len(m); v=np.zeros(N)
def load(p):
    x,r=sf.read(p); x=x.mean(1) if x.ndim>1 else x; return ss.resample_poly(x,SR,r) if r!=SR else x
if os.path.exists(A+'vo.wav'): x=load(A+'vo.wav')[:N]; v[:len(x)]=x
else:
    for i,(a,b,_) in enumerate(json.load(open(A+'vo_lines.json')),1):
        p=A+'vo/%02d.wav'%i
        if not os.path.exists(p): continue
        x=load(p); e=np.where(abs(x)>.012)[0]; x=x[e[0]:e[-1]+2400] if len(e) else x
        if len(x)/SR>b-a+.25: print('line',i,'runs long by',round(len(x)/SR-(b-a),2),'s')
        s=int(a*SR); x=x[:N-s]; v[s:s+len(x)]+=x
if abs(v).max()>0:
    v=ss.sosfilt(ss.butter(2,75,'high',fs=SR,output='sos'),v); v+=.35*ss.sosfilt(ss.butter(1,[110,240],'band',fs=SR,output='sos'),v)+.25*ss.sosfilt(ss.butter(1,[2800,6000],'band',fs=SR,output='sos'),v)
    r=np.sqrt(ss.fftconvolve(v**2,np.ones(2400)/2400,'same').clip(0)); g=np.minimum(1,(.09/np.maximum(r,1e-4))**.45); v=v*g; v/=np.sqrt((v[abs(v)>.01]**2).mean()); v*=.17
    env=np.clip(ss.sosfiltfilt(ss.butter(1,3,'low',fs=SR,output='sos'),(r>.01).astype(float)),0,1); m=m*(1-.62*env)[:,None]
out=np.tanh((m+v[:,None])*1.0); sf.write(A+'pre.wav',out,SR,subtype='PCM_24')
import re
q=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',A+'pre.wav','-af','ebur128=framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr; I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',q)[-1])
subprocess.run(['ffmpeg','-v','error','-y','-i',A+'pre.wav','-af',f'volume={-14-I}dB,alimiter=limit=0.86:attack=3:release=60:level=false','-ar','48000',A+'final.wav'],check=True); os.remove(A+'pre.wav'); print('loudness',I,'-> -14 LUFS')
