import numpy as np, soundfile as sf, os
from scipy.signal import butter, sosfilt
SR=48000; rng=np.random.default_rng(3); out=os.path.dirname(os.path.abspath(__file__))
def env(n,a,d,curve=3):
    t=np.linspace(0,1,n); e=np.minimum(t/a if a>0 else 1, 1)*np.exp(-curve*np.maximum(t-a,0)/max(d,1e-3)); return e
def bp(x,lo,hi): return sosfilt(butter(2,[lo,hi],btype='band',fs=SR,output='sos'),x)
def lp(x,f): return sosfilt(butter(2,f,btype='low',fs=SR,output='sos'),x)
def hp(x,f): return sosfilt(butter(2,f,btype='high',fs=SR,output='sos'),x)
def norm(x,p=0.9): return x/np.max(np.abs(x)+1e-9)*p
def st(x,w=0.0):  # stereo with slight width
    d=int(SR*0.008); r=np.concatenate([np.zeros(d),x[:-d]]); return np.stack([x*(1-w)+r*w, x*(1-w)+np.roll(x,0)*w],1)
def sweep_noise(dur,f0,f1,peak=0.5):
    n=int(SR*dur); noise=rng.standard_normal(n); y=np.zeros(n); blk=1024
    for i in range(0,n,blk):
        p=i/n; fc=f0*(f1/f0)**p; seg=noise[max(0,i-4096):i+blk]
        f=bp(seg,max(40,fc*0.6),min(SR/2-100,fc*1.6))[-min(blk,n-i):]; y[i:i+len(f)]=f
    t=np.linspace(0,1,n); e=np.sin(np.pi*np.clip(t/peak,0,1)/2)**2*np.where(t>peak,np.exp(-4*(t-peak)/(1-peak)),1)
    return y*e
# whoosh (fast whip)
w=sweep_noise(0.45,300,5000,0.55)+0.5*sweep_noise(0.45,150,1200,0.6); sf.write(f"{out}/whoosh.wav",st(norm(w,0.8),0.3),SR)
w=sweep_noise(0.8,200,3500,0.7); sf.write(f"{out}/whoosh_long.wav",st(norm(w,0.7),0.3),SR)
# sub impact / boom
n=int(SR*2.2); t=np.arange(n)/SR; f=55*np.exp(-t*1.2)+32; ph=2*np.pi*np.cumsum(f)/SR
boom=np.sin(ph)*np.exp(-t*2.2)+0.25*lp(rng.standard_normal(n),900)*np.exp(-t*18)+0.15*np.tanh(3*np.sin(ph))*np.exp(-t*4)
sf.write(f"{out}/impact.wav",st(norm(boom,0.95)),SR)
# riser (1.6s) ending at its end
n=int(SR*1.6); t=np.arange(n)/SR; r=sweep_noise(1.6,400,9000,0.98)
tone=np.sin(2*np.pi*np.cumsum(220*2**(t/1.6*2))/SR)*0.25*(t/1.6)**2
sf.write(f"{out}/riser.wav",st(norm(r*(t/1.6)**1.5+tone,0.6),0.4),SR)
# pop (text appear)
n=int(SR*0.09); t=np.arange(n)/SR; p=np.sin(2*np.pi*(900*np.exp(-t*30)+300)*t)*np.exp(-t*60)+0.3*hp(rng.standard_normal(n),3000)*np.exp(-t*200)
sf.write(f"{out}/pop.wav",st(norm(p,0.5)),SR)
# soft tick / click (ui)
n=int(SR*0.05); t=np.arange(n)/SR; c=hp(rng.standard_normal(n),2500)*np.exp(-t*250)+0.4*np.sin(2*np.pi*2400*t)*np.exp(-t*120)
sf.write(f"{out}/click.wav",st(norm(c,0.45)),SR)
# glitch burst
n=int(SR*0.35); g=np.zeros(n)
for k in range(9):
    s=rng.integers(0,n-2000); L=rng.integers(400,2400); fr=rng.choice([120,440,880,1760,3500])
    g[s:s+L]+=np.sign(np.sin(2*np.pi*fr*np.arange(L)/SR))*0.5+hp(rng.standard_normal(L),2000)*0.4
sf.write(f"{out}/glitch.wav",st(norm(g,0.45),0.5),SR)
# strike (swipe for strikethrough)
s=sweep_noise(0.22,2000,7000,0.3); sf.write(f"{out}/swipe.wav",st(norm(s,0.45),0.3),SR)
# ding / notification (soft bell)
n=int(SR*1.2); t=np.arange(n)/SR
d=sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*dc) for f,a,dc in [(1318.5,1,3.5),(1975.5,0.5,4.5),(2637,0.25,6),(659.25,0.3,3)])
sf.write(f"{out}/ding.wav",st(norm(d,0.4)),SR)
# camera shutter
n=int(SR*0.18); t=np.arange(n)/SR; sh=bp(rng.standard_normal(n),1500,6000)*(np.exp(-t*90)+0.7*np.exp(-np.maximum(t-0.07,0)*110)*(t>0.07))
sf.write(f"{out}/shutter.wav",st(norm(sh,0.5)),SR)
# typing (keyboard clicks, 1.2s)
n=int(SR*1.2); ty=np.zeros(n)
for s in np.cumsum(rng.uniform(0.06,0.14,14)):
    i=int(s*SR); 
    if i+1500<n: L=1500; tt=np.arange(L)/SR; ty[i:i+L]+=bp(rng.standard_normal(L),1800,5000)*np.exp(-tt*180)*rng.uniform(0.5,1)
sf.write(f"{out}/typing.wav",st(norm(ty,0.35)),SR)
# low drone hit for end (reverse swell into boom)
n=int(SR*1.5); t=np.arange(n)/SR; rv=lp(rng.standard_normal(n),3000)*(t/1.5)**3
sf.write(f"{out}/revswell.wav",st(norm(rv,0.5),0.4),SR)
print(sorted(os.listdir(out)))
