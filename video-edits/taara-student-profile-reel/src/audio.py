import os,json,subprocess,numpy as np,re
SR=48000; E=json.load(open('edl.json')); SEG=E['SEG']; N=int(E['TOTALF']/30*SR)
def T(s):
    for g in SEG:
        if s<g['a']: return g['o']/30
        if s<=g['a']+g['n']/30: return g['o']/30+s-g['a']
    return E['VOICE_END']/30
def load(f,af=None):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f]+(['-af',af] if af else [])+['-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
src=load('raw/raw.mp4','highpass=f=75,equalizer=f=250:t=q:w=1.1:g=-1.5,equalizer=f=3600:t=q:w=1:g=1.5,acompressor=threshold=-21dB:ratio=2.5:attack=8:release=140:makeup=1.5')
v=np.zeros((N,2),np.float32); xf=int(.010*SR); r=np.sin(np.linspace(0,np.pi/2,xf))[:,None]
for g in SEG:
    a=int(g['a']*SR); n=int(g['n']/30*SR); s=src[a:a+n].copy(); s[:xf]*=r; s[-xf:]*=r[::-1]; o=int(g['o']/30*SR); v[o:o+len(s)]+=s
# (time, file, peak dB, align: 'p' peak on time / 's' start on time, max length)
C=[(T(.79),2356,-20,'s',.4),(T(1.45),1490,-18,'p',1.2),(T(1.80),1143,-19,'p',1.2),(T(3.70),2356,-23,'s',.4),
 (T(4.15),1492,-19,'p',1.1),(T(4.30),1530,-21,'s',.6),(T(5.66),1143,-17,'p',1.3),(T(7.14),1490,-19,'p',1.1),(T(7.16),1063,-15,'s',1.1),(T(9.6),1492,-19,'p',1.2),(T(9.62),871,-25,'s',1.1),
 (T(11.37),1490,-20,'p',1.3),(T(12.05),2531,-24,'s',.8),(T(13.55),1120,-19,'s',.3),(T(14.3),1461,-22,'p',1.3),(T(17.6),166,-24,'p',.8),(T(17.95),1464,-24,'p',.9),
 *[(T(x),2356,-24,'s',.35) for x in (19.12,20.02,21.1,22.08,23.1,24.12)],
 (T(25.13),1490,-20,'p',1.3),(T(28.0),1461,-24,'p',1.3),(T(30.75),1530,-23,'s',.6),*[(T(x),2585,-20,'s',.3) for x in (32.6,33.08,33.55)],(T(34.72),166,-20,'p',.8),(T(35.05),1143,-17,'p',1.2),
 (T(37.5),1464,-19,'p',1),(T(39.0),1530,-21,'s',.6),(T(42.4),2356,-22,'s',.4),(T(44.24),2356,-20,'s',.4),(T(46.6),1492,-19,'p',1.1),(T(47.15),2531,-26,'s',.7),(T(48.0),2354 if os.path.exists('sfx/2354.mp3') else 1120,-20,'s',.6),(T(49.32),871,-21,'s',1.2),(E['VOICE_END']/30,1490,-20,'p',1.3)]
fx=np.zeros((N,2),np.float32)
for t,n,db,al,ml in C:
    x=load(f'sfx/{n}.mp3'); m=np.abs(x).max(1); i=int(np.argmax(m>m.max()*.03)); x=x[i:i+int(ml*SR)]; m=np.abs(x).max(1)
    x*=10**(db/20)/m.max(); q=min(len(x)//3,int(.12*SR)); x[-q:]*=np.linspace(1,0,q)[:,None]
    s=int(t*SR)-(int(np.argmax(np.convolve(m,np.ones(960)/960,'same'))) if al=='p' else 0); o=max(0,-s); s=max(0,s); e=min(N,s+len(x)-o); fx[s:e]+=x[o:o+e-s]
def w(a,f): subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-c:a','pcm_s24le',f],input=a.tobytes())
def lufs(f):
    e=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; e=e[e.rfind('Summary'):]
    return float(re.search(r'I:\s+(-?[\d.]+)',e)[1]),float(re.search(r'Peak:\s+(-?[\d.]+)',e)[1])
w(v,'v.wav'); G=10**((-14-lufs('v.wav')[0])/20)
# sfx levels are set relative to the finished -14 LUFS voice
w(v*G+fx*1.6,'mix0.wav'); subprocess.run(['ffmpeg','-v','error','-y','-i','mix0.wav','-af','alimiter=limit=0.84:attack=3:release=60:level=0,aresample=48000','-c:a','pcm_s24le','mix.wav'])
print(len(C),'cues',lufs('v.wav'),'mix',lufs('mix.wav'),'sfx',lufs('mix0.wav'))
