# Joins sentence recordings into audio/vo/<line>.wav and notes where each sentence sits (audio/vo/segments.json).
# usage: voice.py <folder with <line>_<sentence>_<take>.wav>
import sys,glob,os,re,json,subprocess,numpy as np,soundfile as sf
D=os.path.dirname(os.path.abspath(__file__)); O=D+'/../audio/vo/'; os.makedirs(O,exist_ok=True); SR=48000; G={}
def load(p):  # a touch deeper and a touch quicker than the raw voice
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-af',f'asetrate={22050*.955:.0f},aresample={SR}:resampler=swr,atempo=1.09,highpass=f=70','-f','f32le','-ac','1','-'],capture_output=True,check=True).stdout
    x=np.frombuffer(r,np.float32).astype(float); n=480; e=np.sqrt(np.convolve(x**2,np.ones(n)/n,'same')); k=np.where(e>.018*max(1e-9,e.max())/.3)[0]
    x=x[max(0,k[0]-900):k[-1]+2200].copy(); x[:240]*=np.linspace(0,1,240); x[-1200:]*=np.linspace(1,0,1200); a=abs(x)>.02*abs(x).max()
    return x*.11/np.sqrt((x[a]**2).mean())
for i,tx,_ in json.load(open(D+'/script.json')):
    out=[]; seg=[]; t=0; S=re.findall(r'[^.?]+[.?,]',tx.replace('\u200c','')); S=[s for s in S]
    for j,s in enumerate(S):
        T=[load(p) for p in sorted(glob.glob(f'{sys.argv[1]}/{i}_{j}_*.wav'))]; T.sort(key=len); x=T[len(T)//2]
        seg.append([round(t/SR,3),round((t+len(x))/SR,3),len(s.split())]); out.append(x); t+=len(x)
        if j<len(S)-1: g=int(SR*(.10 if s[-1]==',' else .20)); out.append(np.zeros(g)); t+=g
    sf.write(O+i+'.wav',np.clip(np.concatenate(out),-.98,.98),SR,subtype='PCM_16'); G[i]=seg
json.dump(G,open(O+'segments.json','w'))
