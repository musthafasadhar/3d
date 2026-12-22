import subprocess,numpy as np,json
sr=48000
def rd(f,af=None): 
    c=['ffmpeg','-v','error','-i',f]+(['-af',af] if af else [])+['-ac','2','-ar',str(sr),'-f','f32le','-']; return np.frombuffer(subprocess.run(c,capture_output=True).stdout,np.float32).reshape(-1,2).copy()
v=rd('raw/raw.mp4','highpass=f=75,afftdn=nr=9:nf=-48,equalizer=f=250:t=q:w=1.1:g=-1.5,equalizer=f=3600:t=q:w=1:g=1.8,acompressor=threshold=-26dB:ratio=2.6:attack=8:release=140:makeup=1')
n=int(1286/30*sr); v=v[int(.028*sr):]  # denoiser latency
v=np.pad(v[:n],((0,max(0,n-len(v))),(0,0)))
sfx=np.zeros_like(v)
# (time of the picture event, file, peak dBFS) - deliberately few and quiet
C=[(.12,1490,-17),(1.46,1492,-21),(3.80,1461,-21),(5.80,1124,-16),(6.32,1464,-23),(7.95,1474,-19),(9.90,1117,-17),(16.55,1461,-20),(22.40,166,-20),(29.42,2364,-20),(30.82,3115,-18),(35.62,1490,-18),(40.98,1124,-17)]
for t,f,db in C:
    x=rd(f'sfx/{f}-preview.mp3','highpass=f=110'); e=np.convolve(np.abs(x).max(1),np.ones(480)/480,'same'); p=int(e.argmax()); x=x/np.abs(x).max()*10**(db/20)
    if len(x)>p+int(.7*sr): x=x[:p+int(.7*sr)]; k=int(.35*sr); x[-k:]*=np.linspace(1,0,k)[:,None]**2
    a=int(t*sr)-p; s=max(0,-a); a=max(a,0); m=min(len(x)-s,n-a); sfx[a:a+m]+=x[s:s+m]
def w(f,x): subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(sr),'-ac','2','-i','-','-c:a','pcm_f32le',f],input=x.astype(np.float32).tobytes())
w('work/voice.wav',v)
def lufs(f): 
    o=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.split('Summary')[-1]; import re; return float(re.search(r'I:\s+(-?[\d.]+)',o)[1]),float(re.search(r'Peak:\s+(-?[\d.]+)',o)[1])
g=10**((-14.0-lufs('work/voice.wav')[0])/20); v*=g
mix=v+sfx; mix[-int(.12*sr):]*=np.linspace(1,0,int(.12*sr))[:,None]
w('work/mix0.wav',mix)
subprocess.run('ffmpeg -v error -y -i work/mix0.wav -af alimiter=limit=0.84:attack=3:release=60:level=false work/mix.wav'.split()); print(lufs('work/mix.wav'))
