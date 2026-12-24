# Original cinematic score + sound design, fully synthesised (no samples).
import numpy as np,wave,sys
R=48000;N=R*10;rg=np.random.default_rng(5);dry=np.zeros((N+R*5,2));wet=np.zeros((N+R*5,2))
def add(s,t,g=1,p=0,w=.35):
    i=int(t*R);a=np.stack([s*np.sqrt((1-p)/2),s*np.sqrt((1+p)/2)],1)*g*1.41;a=a[:len(dry)-i];dry[i:i+len(a)]+=a;wet[i:i+len(a)]+=a*w
T=lambda d:np.arange(int(d*R))/R
hz=lambda m:440*2**((m-69)/12)
def bp(s,lo,hi):
    F=np.fft.rfft(s);f=np.fft.rfftfreq(len(s),1/R);return np.fft.irfft(F/(1+(f/hi)**4)*(f/lo)**2/(1+(f/lo)**2),len(s))
env=lambda t,d,a,r:np.minimum(1,t/a)*np.minimum(1,np.maximum(0,d-t)/r)
def boom(d=2.6,f1=36,hit=1.):
    t=T(d);f=f1+95*np.exp(-t*22);s=np.tanh(1.6*np.sin(2*np.pi*np.cumsum(f)/R))*np.exp(-t*2.1);return s+bp(rg.normal(size=len(t)),60,1800)*np.exp(-t*26)*hit+bp(rg.normal(size=len(t)),40,320)*np.exp(-t*7)*.7
def strings(ms,d,a,r,hi=1800,vib=.0035):
    t=T(d);o=np.zeros(len(t))
    for m in ms:
        for k in range(5):
            f=hz(m)*(1+(k-2)*.0022);ph=2*np.pi*f*(t+vib/5*np.sin(2*np.pi*(4.6+.3*k)*t+k)/5)+k*1.9
            for h in range(1,11):o+=np.sin(h*ph)/h**1.25
    return bp(o,60,hi)*env(t,d,a,r)/len(ms)/5
def choir(ms,d,a,r):
    s=strings(ms,d,a,r,5000,.008);return bp(s,450,850)*1.3+bp(s,950,1250)*.8+bp(s,90,300)*.5
def tanp(m,d=2.6):
    t=T(d);return sum(np.sin(2*np.pi*hz(m)*h*t*(1+.00004*h*h))*np.exp(-t*(1.0+.12*h))*(.4+.6*np.sin(np.pi*min(1,.1*h))) *np.minimum(1,t/(.002+.012*h))/h**.7 for h in range(1,24))*.25
def flute(notes):   # breathy bansuri-style line with glides: (start, midi)
    d=notes[-1][0];t=T(d);p=np.zeros(len(t));a=np.zeros(len(t))
    for (s,m),(e,_) in zip(notes,notes[1:]):p[int(s*R):int(e*R)]=m;a[int(s*R):int(e*R)]=m>0
    for i in range(1,len(notes)-1):
        if notes[i][1]==0:p[int(notes[i][0]*R):int(notes[i+1][0]*R)]=notes[i-1][1]
    k=int(.05*R);ker=np.hanning(k);ker/=ker.sum();p=np.convolve(np.pad(p,k,'edge'),ker,'same')[k:-k];a=np.convolve(a,ker,'same')
    f=hz(p)*(1+.006*np.sin(2*np.pi*5.2*t)*np.minimum(1,t));ph=2*np.pi*np.cumsum(f)/R;return (np.sin(ph)+.32*np.sin(2*ph)+.1*np.sin(3*ph)+bp(rg.normal(size=len(t)),1500,5000)*.09)*a
def whoosh(d,lo,hi,pk):
    t=T(d);return bp(rg.normal(size=len(t)),lo,hi)*np.exp(-((t-pk*d)/(.2*d))**2)*2
def bell(m,d=3.5):
    t=T(d);return sum(a*np.sin(2*np.pi*hz(m)*r*t)*np.exp(-t*k) for r,a,k in[(1,1,1.4),(2.003,.55,2),(3.01,.25,3.2),(4.7,.18,5)])
t=T(10);add(bp(rg.normal(size=N),120,700)*(.6+.4*np.sin(t*1.1)*np.sin(t*.7))*env(t,10,.5,1),0,.16)
# epic opening, D minor
add(strings([26,38,45],3.62,.5,.02,900),0,.34);add(choir([50,57,62],3.6,.7,.02),0,.4);add(strings([62,65,69],1.72,.8,.02),1.9,.16)
for q,g in[(.12,.75),(1.02,.6),(1.9,1.),(2.6,.55),(2.95,.6),(3.2,.65),(3.35,.7),(3.47,.8)]:add(boom(2.6 if q<2 else .6),q,g*.62)
t=T(1.5);horn=bp(sum(np.sin(2*np.pi*hz(50)*h*(t+.0007*np.sin(31*t)))/h**.8 for h in range(1,12)),90,1300)*env(t,1.5,.3,.5);add(horn,.35,.16,0,.6)
t=T(1.25);add((np.sin(2*np.pi*np.cumsum(70*2**(t*2.7))/R)*.4+bp(rg.normal(size=len(t)),300,6000)*.7)*(t/1.25)**2.5,2.35,.5)
t=T(1.3);cr=bp(rg.normal(size=len(t))*(rg.random(len(t))<.004)*9,700,7000)+bp(rg.normal(size=len(t)),80,500)*.9;add(cr*(t/1.3)**1.5,2.3,.4)
# flower lands: silence, soft thud, hiss
t=T(.35);add(np.sin(2*np.pi*(95+70*np.exp(-t*30))*t)*np.exp(-t*17)+bp(rg.normal(size=len(t)),500,3000)*np.exp(-t*60)*.5,3.6,.6,0,.5);t=T(.7);add(bp(rg.normal(size=len(t)),2500,9000)*np.exp(-t*6),3.66,.13)
# tender middle, D major
for i,m in enumerate([50,57,62,57,50,57,62,57,50]):add(tanp(m),4.0+i*.52,.2,(-1)**i*.3)
add(strings([50,57,66],4.6,.5,.5,1300),4.1,.17)
add(flute([(0,69),(.3,71),(.5,74),(1.0,73),(1.18,0),(1.95,69),(2.2,66),(2.75,0),(3.1,66),(3.28,69),(3.5,74),(3.95,78),(4.45,76),(4.6,0)]),4.12,.17,.12,.6)
add(whoosh(1.1,400,3500,.6),4.3,.3,-.3);add(whoosh(.8,300,2600,.4),5.2,.42,.3)
for i in range(16):t=T(.12);add((np.sin(2*np.pi*(150+60*rg.random())*t)+bp(rg.normal(size=len(t)),400,3000)*.4)*np.exp(-t*45),5.38+i*.034,.11,rg.uniform(-.7,.7))
add(bell(86,2),7.14,.055,-.2,.7);add(bell(90,2.5),7.45,.06,.2,.7);add(strings([62,69,74,78],1.4,.7,.25,2600),7.35,.15)
# title
add(boom(3,34),8.6,.6);add(boom(2.6),8.95,.6);add(strings([38,50,57,62,66],1.6,.12,.8,1800),8.55,.34);add(choir([62,66,69,74],1.6,.2,.8),8.6,.42);add(strings([74,78,81],1.5,.25,.8,3500),8.6,.12)
for m,q in((74,8.95),(81,9.1),(86,9.25)):add(bell(m),q,.07,0,.8)
# hall reverb
n=int(2.6*R);t=T(2.6)
for c in(0,1):
    ir=bp(rg.normal(size=n),150,5000)*np.exp(-t*2.6);ir/=np.sqrt((ir**2).sum());L=len(wet)+n;w=np.fft.irfft(np.fft.rfft(wet[:,c],L)*np.fft.rfft(ir,L),L)[:len(dry)]
    g=np.ones(len(w));a,b=int(3.6*R),int(4.05*R);g[a:b]=np.linspace(.45,.6,b-a);w*=g;dry[:,c]+=w*.75
o=dry[:N];o*=np.minimum(1,(N-np.arange(N))/(R*.5))[:,None];o/=np.percentile(abs(o),99.7);o=np.tanh(o*.95);o*=.84/abs(o).max()
w=wave.open(sys.argv[1],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((o*32767).astype('<i2').tobytes())
for i in range(0,20):print(i/2,round(20*np.log10(np.sqrt((o[i*R//2:(i+1)*R//2]**2).mean())),1),end=' | ')
