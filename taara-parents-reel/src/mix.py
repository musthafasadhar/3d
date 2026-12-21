"""mix.py RAW OUTDIR -> mix.wav (voice+sfx+quiet music), mix_nomusic.wav"""
import json,subprocess,numpy as np,sys,os
from timeline import o,tl,keep
H=os.path.dirname(os.path.abspath(__file__));A=H+'/../assets/audio/';SR=48000
def load(f,af=None): 
    c=['ffmpeg','-v','error','-i',f]+(['-af',af] if af else [])+['-ac','2','-ar',str(SR),'-f','f32le','-']
    return np.frombuffer(subprocess.run(c,capture_output=True,check=True).stdout,np.float32).reshape(-1,2).copy()
N=int(tl['dur']*SR)
v=load(sys.argv[1],'highpass=f=80,afftdn=nr=8:nf=-45,equalizer=f=260:t=q:w=1.2:g=-2,equalizer=f=3400:t=q:w=1:g=2,deesser=i=0.3,acompressor=threshold=-22dB:ratio=2.8:attack=5:release=110:makeup=3')
out=np.zeros((N,2),np.float32);p=0;F=int(.010*SR)
for a,b in keep:
    n=int(round((b-a)*SR));s=v[int(round(a*SR)):int(round(a*SR))+n].copy();r=np.linspace(0,1,F)[:,None];s[:F]*=r;s[-F:]*=r[::-1]
    out[p:p+len(s)]+=s;p+=n
sfx=np.zeros_like(out)
# (source time, file, offset of its peak, gain dB)
Q=[(.80,'166',.33,-13),(3.24,'2568',0,-21),(5.33,'2568',0,-21),(7.04,'2568',0,-21),(10.95,'1468',.30,-17),(18.14,'1464',.11,-15),(20.62,'166',.33,-13),
   (22.62,'1468',.30,-17),(28.86,'3005',.02,-20),(29.52,'3005',.02,-20),(29.94,'3005',.02,-20),(30.48,'3005',.02,-20),(33.92,'1468',.30,-18),(45.0,'3124',.01,-21),(99,'1468',.30,-18)]
for t,f,pk,g in Q:
    s=load(A+f+'.wav');s=s/np.abs(s).max()*10**(g/20);i=int((o(t)-pk)*SR);j=0
    if i<0: j=-i;i=0
    m=min(len(s)-j,N-i);sfx[i:i+m]+=s[j:j+m]
mu=load(A+'music.mp3','lowpass=f=9000')[int(8*SR):int(8*SR)+N];mu=mu/np.sqrt((mu**2).mean())
e=np.convolve(np.abs(out).max(1),np.ones(SR//5)/(SR//5),'same');duck=1/(1+e*5)
vr=np.sqrt((out[np.abs(out).max(1)>.02]**2).mean())
g=vr*10**(-23/20)*duck*np.minimum(1,np.arange(N)/SR/.3)*np.clip((N-np.arange(N))/SR/1.2,0,1)
print('voice rms dB',20*np.log10(vr))
import wave
for name,m in(('mix',out+sfx+mu*g[:,None]*1.6),('mix_nomusic',out+sfx)):
    m=(np.clip(m*.6,-1,1)*32767).astype('<i2');w=wave.open(f'{sys.argv[2]}/{name}_pre.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(m.tobytes());w.close()
    r=subprocess.run(['ffmpeg','-hide_banner','-i',f'{sys.argv[2]}/{name}_pre.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=8:print_format=json','-f','null','-'],capture_output=True,text=True).stderr
    j=json.loads(r[r.rindex('{'):r.rindex('}')+1])
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'{sys.argv[2]}/{name}_pre.wav','-af',f"loudnorm=I=-14:TP=-1.5:LRA=8:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true",'-ar','48000',f'{sys.argv[2]}/{name}.wav'],check=True)
