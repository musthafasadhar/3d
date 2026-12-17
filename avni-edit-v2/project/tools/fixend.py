import numpy as np, subprocess, soundfile as sf, sys
S="/tmp/claude-0/s/083268505630/scratchpad"; SR=48000
semi=float(sys.argv[1]); a0=float(sys.argv[2]); a1=float(sys.argv[3]); join=float(sys.argv[4]); out=sys.argv[5]
v,_=sf.read(S+"/audio/voice_repaired.wav",dtype='float32')
src=v[int(a0*SR):int(a1*SR)].copy()
sf.write(S+"/audio/_g.wav",src,SR)
subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-i",S+"/audio/_g.wav","-af",f"rubberband=pitch={2**(semi/12):.5f}:formant=preserved:pitchq=quality","-ar",str(SR),S+"/audio/_g2.wav"],check=True)
g,_=sf.read(S+"/audio/_g2.wav",dtype='float32')
# level: match the 80 ms of voice just before the join
ref=v[int((join-0.14)*SR):int((join-0.06)*SR)]; e=np.convolve((g**2).mean(1),np.ones(3840)/3840,'same'); k=int(e.argmax()); cur=g[max(0,k-1920):k+1920]
gain=np.sqrt((ref**2).mean())/(np.sqrt((cur**2).mean())+1e-9); gain=float(np.clip(gain,0.3,2.0)); g*=gain
n=len(g); fi=int(0.012*SR); fo=int(0.09*SR)
g[:fi]*=np.linspace(0,1,fi)[:,None]; g[-fo:]*=(np.linspace(1,0,fo)**1.5)[:,None]
total=int(join*SR)+n+int(1.0*SR)
outv=np.zeros((max(len(v),total),2),np.float32); outv[:len(v)]=v
j=int(join*SR); xf=int(0.012*SR)
outv[j:j+xf]*=np.linspace(1,0,xf)[:,None]; outv[j+xf:]=0
outv[j:j+n]+=g
# keep a whisper of room tone after the word so it doesn't go dead
rt=v[int(5.20*SR):int(5.24*SR)]
print("gain",round(gain,2),"syllable ms",round(n/SR*1000))
sf.write(out,outv,SR,subtype='PCM_16')
