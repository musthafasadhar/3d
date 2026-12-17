import subprocess, numpy as np, soundfile as sf
S="/tmp/claude-0/s/196359302746/scratchpad"; SR=48000; DUR=50.87+1.098; N=int(DUR*SR)
def load(path, ss=None, t=None, af=None):
    cmd=["ffmpeg","-nostdin","-v","error"]
    if ss is not None: cmd+=["-ss",str(ss)]
    if t is not None: cmd+=["-t",str(t)]
    cmd+=["-i",path]
    if af: cmd+=["-af",af]
    cmd+=["-f","f32le","-ac","2","-ar",str(SR),"-"]
    return np.frombuffer(subprocess.run(cmd,capture_output=True,check=True).stdout,np.float32).reshape(-1,2).copy()
db=lambda x:10**(x/20)
raw=load(S+"/work/raw48.wav")
# restore the zeroed first hole from the recovered clip (identical recording, lag 14.11773 s)
newc=load(S+"/clip2/new48.wav"); lag=14.11773; a0,a1=16.40,17.60; X0=int(0.010*SR)
i0,i1=int(a0*SR),int(a1*SR); j0=int((a0-lag)*SR); seg=newc[j0:j0+(i1-i0)].copy()
seg=seg[:i1-i0]
fi=np.linspace(0,1,X0)[:,None]; fo=1-fi
seg[:X0]=raw[i0:i0+X0]*fo+seg[:X0]*fi; seg[-X0:]=seg[-X0:]*fo+raw[i1-X0:i1]*fi
raw[i0:i1]=seg
# remove the two damaged holes (source seconds), 12 ms equal-power crossfades
cuts=[(33.142,33.357)]
X=int(0.012*SR); segs=[]; prev=0
for a,b in cuts: segs.append(raw[int(prev*SR):int(a*SR)]); prev=b
segs.append(raw[int(prev*SR):])
v=segs[0]
for s in segs[1:]:
    fo=np.cos(np.linspace(0,np.pi/2,X))[:,None]; fi=np.sin(np.linspace(0,np.pi/2,X))[:,None]
    v=np.concatenate([v[:-X], v[-X:]*fo+s[:X]*fi, s[X:]])
print("voice len",len(v)/SR)
sf.write(S+"/aud2/voice_spliced.wav",v,SR,subtype="FLOAT")
chain=("highpass=f=75,afftdn=nr=8:nf=-30:tn=1,equalizer=f=250:t=q:w=1.2:g=-2.5,equalizer=f=3800:t=q:w=1.0:g=2.5,"
       "equalizer=f=10000:t=q:w=0.8:g=1.5,acompressor=threshold=-20dB:ratio=3:attack=6:release=120:makeup=2,alimiter=limit=0.89")
vc=load(S+"/aud2/voice_spliced.wav",af=chain)
vb=np.zeros((N,2),np.float32); n=min(N,len(vc)); vb[:n]=vc[:n]
e=int((49.21+1.098)*SR); f=int(0.06*SR); vb[e-f:e]*=np.linspace(1,0,f)[:,None]; vb[e:]=0
sf.write(S+"/aud2/voice.wav",vb,SR,subtype="FLOAT")
# music bed
m=load(S+"/music/1167.mp3",t=DUR)
m=np.pad(m,((0,max(0,N-len(m))),(0,0)))[:N]
# dip at "breaks it" (31.95-32.75): lowpass + down, back in on the cut
def lp(x,fc):
    a=1-np.exp(-2*np.pi*fc/SR); y=np.zeros_like(x); s=np.zeros(2)
    for i in range(len(x)): s+=a*(x[i]-s); y[i]=s
    return y
a0,a1=int((31.9+1.098)*SR),int((32.75+1.098)*SR); seg=lp(m[a0:a1].astype(np.float64),420).astype(np.float32)
r=int(0.05*SR); w=np.ones(len(seg)); w[:r]=np.linspace(0,1,r); w[-r:]=np.linspace(1,0,r)
m[a0:a1]=m[a0:a1]*(1-w)[:,None]+seg*db(-4)*w[:,None]
# duck under voice
mono=np.abs(vb).mean(1); win=int(0.06*SR); env=np.sqrt(np.convolve(mono**2,np.ones(win)/win,"same"))
act=np.clip((20*np.log10(env+1e-9)+42)/14,0,1)
att,rel=np.exp(-1/(0.03*SR)),np.exp(-1/(0.35*SR)); g=np.zeros_like(act); s=0.0
for k in range(0,len(act),64):
    x=act[k]; c=att if x>s else rel; s=x+(s-x)*(c**64); g[k:k+64]=s
m*=(db(-9.0)**g*db(-5.0))[:,None]
# outro lift and fade
o=int((49.25+1.098)*SR); m[o:]*=db(3)
fo=int(0.9*SR); m[-fo:]*=(np.linspace(1,0,fo)**1.6)[:,None]
fi=int(0.15*SR); m[:fi]*=np.linspace(0,1,fi)[:,None]
sf.write(S+"/aud2/music.wav",m,SR,subtype="FLOAT")
base=vb+m; print("peak",20*np.log10(np.abs(base).max()))
sf.write(S+"/aud2/base.wav",base,SR,subtype="FLOAT")
