# Original score + sound design, synthesised from scratch. 120 BPM, locked to src/timeline.
import numpy as np, scipy.signal as ss, soundfile as sf, json, sys
SR=48000; DUR=69.0; N=int(SR*DUR); rng=np.random.default_rng(7)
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
for bi in range(0,35):
    T=bi*2.0; r,n=bar(bi)
    if T<8:                                       # curious intro
        for k,s in enumerate((0,1,2,1,3,2,1,2)): put('mus',pluck(n[s]+12,.6),T+k*.25,.13,.5*(-1)**k)
        put('mus',ep(r+12,2),T,.10)
        if T>=2: [put('drum',S,T+x,.30) for x in(.5,1.5)]
        if T>=4: [put('drum',K,T+x,.55) for x in(0,.75)]; [put('drum',SH,T+x*.25,.10+.05*(x%2),.3) for x in range(8)]
    elif T<30 or 44<=T<62:                        # groove
        hi=T>=44
        for x in((0,.75,1.25) if not hi else (0,.5,1,1.5)): put('drum',K,T+x,.80)
        for x in(.5,1.5): put('drum',C,T+x,.42)
        for x in range(8): put('drum',H,T+x*.25+(.02 if x%2 else 0),.13 if x%2 else .08,-.3)
        if bi%2: put('drum',OH,T+1.75,.11,-.3)
        if bi%4==3:
            for x in(1.625,1.75,1.875): put('drum',S,T+x,.3,.3)
        for x,d,o in((0,.42,0),(.75,.2,0),(1,.2,12),(1.25,.3,0),(1.75,.2,7)): put('bass',bass(r-12+o if r-12+o>30 else r+o,d),T+x,.30)
        for x in(0,.625,1.25): 
            for j,m in enumerate(n): put('mus',ep(m+(0 if j else 12),.55),T+x,.055,(-.5,.5,-.2,.2)[j])
        for k,s in enumerate((0,2,1,3,2,1,3,0)): put('mus',pluck(n[s]+12,.4),T+k*.25,.065,.6*(-1)**k)
        if hi:
            for j,m in enumerate(n[:3]): put('mus',strings(m+12,2.2,3200,.05),T,.035,(-.6,0,.6)[j])
    elif T<37:                                    # tension in the lift
        pass
    elif 62<=T:                                   # resolve
        if T<67:
            for j,m in enumerate(n): put('mus',ep(m+12,2.4),T+j*.03,.075,(-.5,.5,-.2,.2)[j]); put('mus',strings(m,2.4,1800),T,.035)
            for k,s in enumerate((0,1,2,1,3,2,1,2)): put('mus',pluck(n[s]+12,.6),T+k*.25,.10,.5*(-1)**k)
            for x in(0,.75): put('drum',K,T+x,.5)
            for x in(.5,1.5): put('drum',S,T+x,.28)
            put('bass',bass(r-12 if r-12>30 else r,1.2),T,.24)
def drone(m,d,c=500): q=t(d); return lp(sum(ss.sawtooth(2*np.pi*mtof(m)*k*q+k) for k in(1,1.003,.5)),c)*np.minimum(1,q/1.2)*np.minimum(1,(d-q)/.3)
put('mus',drone(33,7.9,420),30.4,.10); put('mus',strings(57,7.6,900,2),30.6,.05,-.4); put('mus',strings(60,7.6,900,2),30.6,.05,.4)
def thump(): q=t(.5); return np.sin(2*np.pi*(42*q+20*.05*(1-np.exp(-q/.05))))*np.exp(-q/.12)
for k in range(7):
    T0=31+k*1.0
    if T0<37.6: put('drum',thump(),T0,.55+.05*k); put('drum',thump(),T0+.28,.38+.05*k)
# riser into the reveal, a breath of silence, impact at 38.5
q=t(3.2); ri=rng.normal(size=len(q)); out=np.zeros_like(ri); seg=1200
for i in range(0,len(ri)-seg,seg): f=300+7000*(i/len(ri))**2; out[i:i+seg]=bp(ri[max(0,i-2400):i+seg],f*.6,f*1.5)[-seg:]
out*= (q/3.2)**2.2; put('fx',out,35.1,.55); put('fx',np.sin(2*np.pi*np.cumsum(110*2**(q/3.2*2.5))/SR)*(q/3.2)**3,35.1,.10)
q=t(4.5); boom=np.sin(2*np.pi*(34*q+60*.12*(1-np.exp(-q/.12))))*np.exp(-q/1.1); crash=hp(rng.normal(size=len(q)),1800)*np.exp(-q/.8)*.22; I=38.5
put('fx',np.tanh(1.6*boom),I,.95); put('fx',crash,I,.7,-.3); put('fx',crash[::-1][::-1]*.8,I+.01,.6,.3)
for bi,(r,n) in enumerate([CH['F'],CH['G'],CH['Am']]):
    T=38.5+bi*2-(0); 
    if T>=44: continue
    d=min(2.0,44-T)+.1
    for j,m in enumerate(n): put('mus',strings(m+12,d,3800,.04),T,.075,(-.7,-.2,.2,.7)[j]); put('mus',strings(m,d,2600,.04),T,.055,(.6,.2,-.2,-.6)[j])
    put('mus',strings(r,d,1100,.03),T,.13)
    for x in(0,.75,1.0,1.75): put('drum',thump(),T+x,.95); put('drum',K,T+x,.45)
    for x in(.5,1.5): put('drum',C,T+x,.5)
    for k in range(int(d/.25)): put('mus',strings(n[(k*2)%4]+12,.24,4200,.01),T+k*.25,.07,.4*(-1)**k)
for j,m in enumerate([57,60,64,69,76]): put('mus',ep(m,3.2),67-1,.0); put('mus',ep([48,55,60,64,72][j],3),66,.10,(-.5,.5,-.2,.2,0)[j])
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
E=json.load(open('../src/sfx.json')); F={'whoosh':(lambda:whoosh(),.26),'long':(lambda:whoosh(.95,200,3000),.34),'pop':(lambda:pop(),.30),'pop2':(lambda:pop(700),.26),'flick':(flick,.32),'shutter':(shutter,.38),'stamp':(stamp,.75),'key':(key,.18),'ding':(ding,.13),'door':(lambda:slide(1.1),.55),'clunk':(lambda:np.concatenate([stamp()]),.6),'scan':(lambda:np.sin(2*np.pi*np.cumsum(500+900*np.sin(np.pi*t(1.2)/1.2)**2)/SR)*np.sin(np.pi*t(1.2)/1.2)**2,.05),'tick':(lambda:pop(1500),.10)}
for tm,n in E: f,g=F[n]; put('fx',f(),tm,g,rng.uniform(-.25,.25))
def verb(x,d,wet):
    L=int(SR*d); ir=rng.normal(size=(L,2))*np.exp(-np.arange(L)/SR/(d/5))[:,None]; ir=np.stack([lp(hp(ir[:,c],250),6500) for c in(0,1)],1); ir/=np.sqrt((ir**2).sum(0))
    return x+wet*np.stack([ss.fftconvolve(x[:,c],ir[:,c])[:N] for c in(0,1)],1)
# sidechain pump
env=np.ones(N)
for bi in range(35):
    T=bi*2
    if T<30 or 44<=T<62:
        for x in(0,.5,1,1.5): i=int((T+x)*SR); k=np.arange(min(int(.22*SR),N-i)); env[i:i+len(k)]=np.minimum(env[i:i+len(k)],.55+.45*k/(.22*SR))
m=verb(B['mus']*env[:,None],1.8,.35)+verb(B['drum'],.7,.10)+B['bass']*env[:,None]+verb(B['fx'],1.4,.18)
# breath before the impact
i0,i1=int(38.22*SR),int(38.5*SR); m[i0:i1]*=np.linspace(1,0,i1-i0)[:,None]**3*.6
m[-int(1.2*SR):]*=np.linspace(1,0,int(1.2*SR))[:,None]
m=hp(m.T,28).T; m/=np.percentile(abs(m),99.7); m=np.tanh(m*.95)*.82
sf.write('../audio/score.wav',m,SR,subtype='PCM_24'); print('rms by 4s',[round(float(np.sqrt((m[i*4*SR:(i+1)*4*SR]**2).mean())),3) for i in range(17)])
