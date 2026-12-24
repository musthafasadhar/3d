# Original score + sound design, fully synthesised (no samples).
import numpy as np,wave,os
R=48000;N=R*10;rg=np.random.default_rng(3);o=np.zeros((N+R*4,2))
def add(s,t,g=1,p=0):
    i=int(t*R);s=s[:len(o)-i];o[i:i+len(s),0]+=s*g*np.sqrt((1-p)/2)*1.41;o[i:i+len(s),1]+=s*g*np.sqrt((1+p)/2)*1.41
T=lambda d:np.arange(int(d*R))/R
hz=lambda m:440*2**((m-69)/12)
def lp(s,fc):
    F=np.fft.rfft(s);f=np.fft.rfftfreq(len(s),1/R);return np.fft.irfft(F/(1+(f/fc)**4),len(s))
def drum(d=1.6,f0=120,f1=42):
    t=T(d);f=f1+(f0-f1)*np.exp(-t*18);b=np.sin(2*np.pi*np.cumsum(f)/R)*np.exp(-t*3.2);return b+lp(rg.normal(size=len(t)),900)*np.exp(-t*45)*.9
def pluck(m,d=1.2,br=.5):
    n=int(R/hz(m));buf=lp(rg.uniform(-1,1,n*8),6000)[:n];y=np.zeros(int(d*R))
    for i in range(0,len(y),n):
        k=min(n,len(y)-i);y[i:i+k]=buf[:k];buf=.994*(br*buf+(1-br)*np.roll(buf,1))
    return y*np.minimum(1,(len(y)-np.arange(len(y)))/2000)
def tabla(p=0):
    t=T(.35);return np.sin(2*np.pi*(260+p*90)*t+2*np.exp(-t*60))*np.exp(-t*16)+rg.normal(size=len(t))*np.exp(-t*200)*.3
def bell(m,d=2.5):
    t=T(d);return sum(a*np.sin(2*np.pi*hz(m)*r*t)*np.exp(-t*k) for r,a,k in[(1,1,2),(2.01,.5,3),(3.9,.3,6),(5.4,.15,9)])
def drone(ms,d,a,rl,fc):
    t=T(d);s=sum(np.sin(2*np.pi*hz(m)*h*t*(1+dt)+m)/h**1.3 for m in ms for h in range(1,9) for dt in(-.002,.002));return lp(s,fc)*np.minimum(1,t/a)*np.minimum(1,(d-t)/rl)
wind=lp(rg.normal(size=N),500);add(wind*(.6+.4*np.sin(T(10)*1.3)),0,.10)
add(drone([26,38,45],4.25,.6,.07,700),0,.085)
for t,g in[(.15,.6),(1.15,.7),(2.2,1),(2.95,.5),(3.2,.55),(3.42,.6),(3.6,.65),(3.75,.7),(3.88,.75),(3.98,.8)]:add(drum(),t,g*.75)
for i in range(18):add(tabla(i%2),.45+i*.0833*(1-i*.012),.07+.008*i,(-1)**i*.5)     # damaru rattle
t=T(1.5);conch=lp(sum(np.sin(2*np.pi*hz(50)*h*(t+.0006*np.sin(33*t)))/h for h in range(1,7)),1500)*np.minimum(1,t/.35)*np.minimum(1,(1.5-t)/.5);add(conch,.75,.13)
t=T(1.35);rise=np.sin(2*np.pi*np.cumsum(90*2**(t*2.6))/R)*(t/1.35)**2*.35+lp(rg.normal(size=len(t)),3500)*(t/1.35)**3*.45;add(rise,2.83,.5)
# bonk! everything stops
t=T(.3);add(np.sin(2*np.pi*np.cumsum(520*np.exp(-t*7)+150)/R)*np.exp(-t*15),4.18,.6);add(lp(rg.normal(size=R//2),2500)*np.exp(-T(.5)*9),4.24,.18)
# playful section
b=.2625
for i,m in enumerate([62,None,69,66,None,69,71,None]):
    if m:add(pluck(m,.7),4.8+i*b,.38,-.25);add(pluck(m-12,.7),4.8+i*b,.2,.25)
for i in range(8):add(tabla(i%4==2),4.8+i*b,.2 if i%2 else .32,.2)
t=T(.35)
for q in(5.36,6.22):add(np.sin(2*np.pi*np.cumsum(500+1500*t/.35)/R)*np.sin(np.pi*t/.35)*.3,q,.22,.3)
add(tabla(1),5.75,.5,-.3);add(pluck(81,.4),5.75,.3,-.3)
for i in range(9):add(pluck(74+[0,4,7,9,12][int(rg.integers(5))],.5),6.75+i*.045,.10,rg.uniform(-.6,.6))
for i,m in enumerate([69,66,62]):add(pluck(m,.9,.6),7.0+i*.16,.34)     # deflate
add(bell(86,1.4),7.42,.12,-.2);add(bell(90,2),7.66,.13,.1)               # eye opens, smile
for i,m in enumerate([62,66,69,74]):add(pluck(m,1.2),8.08+i*.07,.34)
add(drum(),8.95,.7);add(drone([38,50,57,62,66],3,.25,1.6,1100),8.5,.045)
for i,m in enumerate([50,57,62,66,69,74,78]):add(pluck(m,2.4),8.95+i*.02,.34,(i-3)/6)
add(bell(74,3),8.95,.14);add(bell(81,3),9.15,.08)
d=o.copy()
for k in range(1,14):
    n=int(R*(.037*k+.011*(k%3)));o[n:]+=d[:-n][:,::(-1 if k%2 else 1)]*.17*.8**k
q=int(4.3*R);o[q:int(4.78*R)]*=.35
o=o[:N];o*=np.minimum(1,(N-np.arange(N))/(R*.35))[:,None];o=np.tanh(o*1.25);o*=.89/abs(o).max()
w=wave.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'music.wav'),'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((o*32767).astype('<i2').tobytes())
