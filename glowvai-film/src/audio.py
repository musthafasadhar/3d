# Original score + sound design, synthesised from scratch. Sections follow the film's own marks (info.json).
import numpy as np, scipy.signal as ss, soundfile as sf, json, sys
SR=48000; I=json.load(open('info.json')); K_=I['marks']; DUR=I['dur']; N=int(SR*DUR); rng=np.random.default_rng(7)
def t(d): return np.arange(int(SR*d))/SR
def mtof(m): return 440*2**((m-69)/12)
def lp(x,f,o=2): return ss.sosfilt(ss.butter(o,min(f,SR*.45),'low',fs=SR,output='sos'),x)
def hp(x,f,o=2): return ss.sosfilt(ss.butter(o,f,'high',fs=SR,output='sos'),x)
def bp(x,a,b): return ss.sosfilt(ss.butter(2,[a,b],'band',fs=SR,output='sos'),x)
B={k:np.zeros((N,2)) for k in('drum','bass','mus','fx')}
def put(bus,x,at,g=1,pan=0):
    i=int(at*SR)
    if i>=N or i<0: return
    x=x[:N-i]; a=(pan+1)*np.pi/4; B[bus][i:i+len(x),0]+=x*g*np.cos(a)*1.414; B[bus][i:i+len(x),1]+=x*g*np.sin(a)*1.414
def kick():
    q=t(.42); return np.sin(2*np.pi*(46*q+ (150-46)*.035*(1-np.exp(-q/.035))))*np.exp(-q/.15)+.25*hp(rng.normal(size=len(q)),2500)*np.exp(-q/.004)
def clap():
    q=t(.3); n=bp(rng.normal(size=len(q)),900,5200); e=sum(np.where(q>d,np.exp(-(q-d)/.009),0) for d in(0,.011,.022))*.5+np.where(q>.03,np.exp(-(q-.03)/.075),0); return n*e
def snap():
    q=t(.16); return (bp(rng.normal(size=len(q)),1500,4500)*np.exp(-q/.02)+.25*np.sin(2*np.pi*1750*q)*np.exp(-q/.012))
def hat(d=.03): q=t(d*6); return hp(rng.normal(size=len(q)),7500,4)*np.exp(-q/d)
def shaker(): q=t(.09); return bp(rng.normal(size=len(q)),5000,11000)*np.sin(np.pi*q/.09)**2
def pluck(m,d=.7,br=2600):
    q=t(d); f=mtof(m); y=sum(np.sin(2*np.pi*f*k*q)*np.exp(-q*(3.5+2.2*k))/k**1.15 for k in range(1,9)); return y*(1-np.exp(-q/.0015))
def ep(m,d=1.6):
    q=t(d); f=mtof(m); I=2.0*np.exp(-q/.35); y=np.sin(2*np.pi*f*q+I*np.sin(2*np.pi*f*q))+.25*np.sin(2*np.pi*f*2*q)*np.exp(-q/.2); return y*np.exp(-q/.75)*(1-np.exp(-q/.004))*np.minimum(1,(d-q)/.05)
def strings(m,d,cut=2400,a=.35):
    q=t(d); y=0
    for k in(-9,-4,3,8): f=mtof(m+k/100); y=y+ss.sawtooth(2*np.pi*(f*q+.0025*np.sin(2*np.pi*5.1*q+k)/1)+k)
    return lp(y/4,cut)*np.minimum(1,q/a)*np.minimum(1,(d-q)/.4)
def bass(m,d):
    q=t(d); f=mtof(m); return np.tanh(1.8*(np.sin(2*np.pi*f*q)+.35*np.sin(4*np.pi*f*q)+.12*ss.sawtooth(2*np.pi*f*q)))*np.minimum(1,q/.006)*np.minimum(1,np.maximum(0,(d-q))/.03)*np.exp(-q/1.2)
# harmony: Am F C G  /  lift: F G Am C
CH={'Am':(45,[57,60,64,67]),'F':(41,[57,60,65,69]),'C':(48,[55,60,64,67]),'G':(43,[55,59,62,67]),'Dm':(38,[57,60,62,65])}
P=['Am','F','C','G']; b=.5
def bar(i): return CH[P[i%4]]
K,C,S,H,OH,SH=kick(),clap(),snap(),hat(.022),hat(.09),shaker()
def drone(m,d,c=500): q=t(d); return lp(sum(ss.sawtooth(2*np.pi*mtof(m)*k*q+k) for k in(1,1.003,.5)),c)*np.minimum(1,q/1.2)*np.minimum(1,(d-q)/.3)
def thump(): q=t(.5); return np.sin(2*np.pi*(42*q+20*.05*(1-np.exp(-q/.05))))*np.exp(-q/.12)
def bars(a,z): # bars that start on a scene cut and stop at the next one
    n=max(1,round((z-a)/2)); L=(z-a)/n; return [(a+i*L,i,L) for i in range(n)]
PUMP=[]
def groove(a,z,hi,lead=1):
    for T,bi,L in bars(a,z):
        r,n=bar(bi); u=L/2
        for x in((0,.75,1.25) if not hi else (0,.5,1,1.5)): put('drum',K,T+x*u,.80); PUMP.append(T+x*u)
        for x in(.5,1.5): put('drum',C,T+x*u,.42)
        for x in range(8): put('drum',H,T+(x*.25+(.02 if x%2 else 0))*u,.13 if x%2 else .08,-.3)
        if bi%2: put('drum',OH,T+1.75*u,.11,-.3)
        for x,d,o in((0,.42,0),(.75,.2,0),(1,.2,12),(1.25,.3,0),(1.75,.2,7)): put('bass',bass(r-12+o if r-12+o>30 else r+o,d*u),T+x*u,.30)
        for x in(0,.625,1.25):
            for j,m in enumerate(n): put('mus',ep(m+(0 if j else 12),.55),T+x*u,.055,(-.5,.5,-.2,.2)[j])
        for k,s in enumerate((0,2,1,3,2,1,3,0)): put('mus',pluck(n[s]+12,.4),T+k*.25*u,.065*lead,.6*(-1)**k)
        if hi:
            for j,m in enumerate(n[:3]): put('mus',strings(m+12,L+.2,3200,.05),T,.035,(-.6,0,.6)[j])
def soft(a,z,g=1):
    for T,bi,L in bars(a,z):
        r,n=bar(bi); u=L/2
        for k,s in enumerate((0,1,2,1,3,2,1,2)): put('mus',pluck(n[s]+12,.6),T+k*.25*u,.12*g,.5*(-1)**k)
        put('mus',ep(r+12,L),T,.10*g)
        for j,m in enumerate(n): put('mus',strings(m,L+.3,1500),T,.028*g,(-.5,.5,-.2,.2)[j])
        for x in(.5,1.5): put('drum',S,T+x*u,.22*g)
        put('drum',K,T,.5*g); put('bass',bass(r-12 if r-12>30 else r,1.1*u),T,.2*g)
k=K_; T0=k['TR']
groove(0,k['tMap'],0,1.4)                                  # hook starts at full energy
soft(k['tMap'],k['tSt']); groove(k['tSt'],k['tB'],0,.8)
# betrayal: everything drops to a low drone, slow piano and heartbeat
T=k['tB']; d=k['tD']-T; put('mus',drone(33,d+.4,360),T,.13)
for i,(m,x) in enumerate([(69,0),(72,.9),(71,1.8),(64,2.7),(65,3.6),(64,4.4)]):
    if x<d: put('mus',ep(m,2.6),T+x,.13,(-1)**i*.25); put('mus',ep(m-12,2.6),T+x,.07)
for x in np.arange(0,d,1.0): put('drum',thump(),T+x,.6); put('drum',thump(),T+x+.26,.4)
for T,bi,L in bars(k['tD'],k['tV']):                         # delays: ticking clock
    r,n=['Dm','Am'][bi%2],0; r,n=CH[r]; put('mus',strings(n[0],L,1300,.2),T,.06,-.3); put('mus',strings(n[1],L,1300,.2),T,.06,.3); put('bass',bass(r-12 if r-12>30 else r,L*.8),T,.22)
    for x in range(8): put('drum',S if x%2==0 else H,T+x*L/8,.20)
groove(k['tV'],k['tJ'],0,1.2)
for T,bi,L in bars(k['tJ'],k['tL']): put('mus',drone(38 if bi%2 else 33,L+.1,600),T,.12); [put('drum',thump(),T+x*L/2,.8) for x in(0,.75,1)]
a=k['tL']; z=T0-.3; put('mus',drone(33,z-a,420),a,.11)
for m,p in((57,-.4),(60,.4),(64,0)): put('mus',strings(m,z-a,900,2.5),a,.05,p)
for i,x in enumerate(np.arange(a+.6,z-.5,1.0)): put('drum',thump(),x,.5+.05*i); put('drum',thump(),x+.27,.35+.05*i)
q=t(2.2); put('fx',bp(rng.normal(size=len(q)),500,7000)*(q/2.2)**3+.35*np.sin(2*np.pi*np.cumsum(180+700*(q/2.2)**2)/SR)*(q/2.2)**3,z-2.2,.34)
q=t(3.5); put('fx',np.sin(2*np.pi*np.cumsum(30+70*np.exp(-q/.12))/SR)*np.exp(-q/.9)+.4*lp(rng.normal(size=len(q)),2600)*np.exp(-q/.35),T0,1.25)
for T,bi,L in bars(T0,k['tTm']):                             # reveal: strings and drums at full size
    r,n=CH[['F','G','Am','C'][bi%4]]; u=L/2
    for j,m in enumerate(n): put('mus',strings(m+12,L+.1,3800,.04),T,.075,(-.7,-.2,.2,.7)[j]); put('mus',strings(m,L+.1,2600,.04),T,.055,(.6,.2,-.2,-.6)[j])
    put('mus',strings(r,L+.1,1100,.03),T,.13)
    for x in(0,.75,1.0,1.75): put('drum',thump(),T+x*u,.95); put('drum',K,T+x*u,.45)
    for x in(.5,1.5): put('drum',C,T+x*u,.5)
    for q_ in range(8): put('mus',strings(n[(q_*2)%4]+12,.24,4200,.01),T+q_*.25*u,.07,.4*(-1)**q_)
groove(k['tTm'],k['tE'],1); soft(k['tE'],DUR-2.6,1.25)
for j,m in enumerate([48,55,60,64,72]): put('mus',ep(m,3),DUR-2.6,.11,(-.5,.5,-.2,.2,0)[j])
# ---------- sound design
def whoosh(d=.55,a=350,c=4200,rev=False):
    q=t(d); n=rng.normal(size=len(q)); o=np.zeros_like(n); s=480
    for i in range(0,len(n)-s,s): x=np.sin(np.pi*i/len(n)); f=a+(c-a)*x; o[i:i+s]=bp(n[max(0,i-1200):i+s],f*.6,f*1.6)[-s:]
    return o*np.sin(np.pi*q/d)**2
def pop(f=520): q=t(.12); return np.sin(2*np.pi*(f*q+f*1.2*.02*(1-np.exp(-q/.02))))*np.exp(-q/.03)
def flick(): q=t(.12); return bp(rng.normal(size=len(q)),1800,7000)*np.exp(-q/.02)*(1+.6*np.sin(2*np.pi*60*q))
def shutter(): q=t(.16); return hp(rng.normal(size=len(q)),2200)*(np.exp(-q/.006)+.8*np.where(q>.06,np.exp(-(q-.06)/.008),0))
def stamp(): q=t(.35); return np.sin(2*np.pi*70*q)*np.exp(-q/.07)+.5*lp(rng.normal(size=len(q)),1200)*np.exp(-q/.03)
def key(): q=t(.04); return bp(rng.normal(size=len(q)),1500,5000)*np.exp(-q/.006)
def ding(f=1318): q=t(1.1); return (np.sin(2*np.pi*f*q)+.5*np.sin(2*np.pi*f*1.5*q)+.2*np.sin(2*np.pi*f*2.76*q))*np.exp(-q/.28)
def slide(d): q=t(d); return (lp(rng.normal(size=len(q)),700)*.7+.3*np.sin(2*np.pi*58*q))*np.sin(np.pi*q/d)**.6
def tear():
    q=t(.75); n=hp(rng.normal(size=len(q)),900); cr=np.repeat(rng.random(len(q)//240+1),240)[:len(q)]**2; return n*cr*np.minimum(1,q/.03)*np.exp(-q/.45)*1.6
E=I['sfx']; F={'tear':(tear,.55),'whoosh':(lambda:whoosh(),.26),'long':(lambda:whoosh(.95,200,3000),.34),'pop':(lambda:pop(),.30),'pop2':(lambda:pop(700),.26),'flick':(flick,.32),'shutter':(shutter,.38),'stamp':(stamp,.75),'key':(key,.18),'ding':(ding,.13),'door':(lambda:slide(1.1),.55),'clunk':(lambda:np.concatenate([stamp()]),.6),'scan':(lambda:np.sin(2*np.pi*np.cumsum(500+900*np.sin(np.pi*t(1.2)/1.2)**2)/SR)*np.sin(np.pi*t(1.2)/1.2)**2,.05),'tick':(lambda:pop(1500),.10)}
for tm,n in E: f,g=F[n]; put('fx',f(),tm,g,rng.uniform(-.25,.25))
def verb(x,d,wet):
    L=int(SR*d); ir=rng.normal(size=(L,2))*np.exp(-np.arange(L)/SR/(d/5))[:,None]; ir=np.stack([lp(hp(ir[:,c],250),6500) for c in(0,1)],1); ir/=np.sqrt((ir**2).sum(0))
    return x+wet*np.stack([ss.fftconvolve(x[:,c],ir[:,c])[:N] for c in(0,1)],1)
# sidechain pump
env=np.ones(N)
for x in PUMP: i=int(x*SR); k_=np.arange(max(0,min(int(.22*SR),N-i))); env[i:i+len(k_)]=np.minimum(env[i:i+len(k_)],.55+.45*k_/(.22*SR))
m=verb(B['mus']*env[:,None],1.8,.35)+verb(B['drum'],.7,.10)+B['bass']*env[:,None]+verb(B['fx'],1.4,.18)
# breath before the impact
i0,i1=int((T0-.3)*SR),int(T0*SR); m[i0:i1]*=np.linspace(1,0,i1-i0)[:,None]**3*.6
m[-int(.9*SR):]*=np.linspace(1,0,int(.9*SR))[:,None]
m=hp(m.T,28).T; m/=np.percentile(abs(m),99.7); m=np.tanh(m*.95)*.82
sf.write('../audio/score.wav',m,SR,subtype='PCM_24'); print('rms by 4s',[round(float(np.sqrt((m[i*4*SR:(i+1)*4*SR]**2).mean())),3) for i in range(int(DUR//4))])
