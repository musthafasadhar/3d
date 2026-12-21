"""composite.py WORK OVDIR OUT f0 f1 [step]  - speaker + matte + overlay layers -> video chunk (or stills with step)"""
import cv2,numpy as np,json,subprocess,sys,os
cv2.setNumThreads(1)
W,OV,OUT,A,B=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5]);ST=int(sys.argv[6]) if len(sys.argv)>6 else 0
tl=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/timeline.json'));N=round(tl['dur']*30);B=min(B,N)
def src(t):
    acc=0
    for a,b in tl['keep']:
        if t<acc+b-a-1e-6: return round((a+t-acc)*30)
        acc+=b-a
    return round(tl['keep'][-1][1]*30)-1
raw=cv2.VideoCapture(W+'/raw/raw.mp4');mt=[cv2.VideoCapture(W+f'/matte/{i}.mkv') for i in(0,1)]
pos={}
def rd(cap,k,n):
    p=pos.get(k,0)
    if n<p or n-p>200: cap.set(cv2.CAP_PROP_POS_FRAMES,n);p=n
    while p<n: cap.grab();p+=1
    ok,f=cap.read();pos[k]=n+1;assert ok,(k,n);return f
yy,xx=np.mgrid[0:1280,0:720].astype(np.float32)
vig=0.76-0.28*np.clip(np.hypot((xx-380)/520,(yy-640)/760),0,1.25)**1.6;vig=vig[...,None]
last={}
def speaker(n):
    if last.get('n')==n: return last['v']
    f=rd(raw,'r',n);a=rd(mt[n>=724],'m%d'%(n>=724),n-724*(n>=724))[:,:,0].astype(np.float32)/255
    if f.shape[1]==1280: f=cv2.rotate(f,cv2.ROTATE_90_CLOCKWISE)
    a=np.clip((a-.12)/.80,0,1)
    ycc=cv2.cvtColor(f,cv2.COLOR_BGR2YCrCb);w=(a<.05).astype(np.float32);den=cv2.GaussianBlur(w,(0,0),16)+1e-3
    bg=ycc.astype(np.float32)
    for c in(1,2): bg[...,c]=cv2.GaussianBlur(bg[...,c]*w,(0,0),16)/den   # wall chroma only: removes blotches
    bad=den<.02
    bg[bad]=ycc[bad];bg=cv2.cvtColor(np.clip(bg,0,255).astype(np.uint8),cv2.COLOR_YCrCb2BGR)
    last.update(n=n,v=(f,bg,a));return last['v']
def cam(t):
    s=[x for x in tl['shots'] if x[0]<=t+1e-3][-1];i=tl['shots'].index(s);e=tl['shots'][i+1][0] if i+1<len(tl['shots']) else tl['speech']
    u=t-s[0];d=max(e-s[0],.5);p=min(u/d,1)
    if s[3]=='pull': k=1-2**(-10*min(u/.75,1)) if u<.75 else 1;return s[1]+(s[2]-s[1])*k+.015*p
    k=p*p*(3-2*p) if s[3]=='push' else 1-(1-p)**2
    return s[1]+(s[2]-s[1])*k
def over(b,o): 
    a=o[...,3:].astype(np.float32)/255;return b*(1-a)+o[...,:3].astype(np.float32)*a
def frame(f):
    t=f/30+1e-4
    if any(a-1e-3<=t<b-1e-3 for a,b in tl['full']):
        m=[f'{OV}/m{s}_{f:05d}.jpg' for s in range(12)]
        if os.path.exists(m[0]): return np.mean([cv2.imread(x).astype(np.float32) for x in m],axis=0)
        return cv2.imread(f'{OV}/f_{f:05d}.jpg').astype(np.float32)
    im,bg,a=speaker(src(t));z=cam(t);S=1.5*z;vw,vh=720/z,1280/z
    x0=min(max(380-vw/2,0),720-vw);y0=min(195+(z-1.18)*560,1280-vh)
    M=np.float32([[S,0,-x0*S],[0,S,-y0*S]]);wp=lambda i,m=cv2.INTER_LANCZOS4:cv2.warpAffine(i,M,(1080,1920),flags=m,borderMode=cv2.BORDER_REPLICATE)
    fg=wp(im).astype(np.float32);sharp=np.clip(fg+.35*(fg-cv2.GaussianBlur(fg,(0,0),1.6)),0,255)
    b=wp(np.clip(bg*vig,0,255).astype(np.float32),cv2.INTER_CUBIC);al=wp(a,cv2.INTER_LINEAR)[...,None]
    p=f'{OV}/b_{f:05d}.png'
    if os.path.exists(p): b=over(b,cv2.imread(p,-1))
    r=b*(1-al)+sharp*al
    p=f'{OV}/f_{f:05d}.png'
    if os.path.exists(p): r=over(r,cv2.imread(p,-1))
    return r
rng=np.random.default_rng(A)
if ST:
    for f in range(A,B,ST): cv2.imwrite(f'{OUT}/s_{f:05d}.jpg',np.clip(frame(f),0,255).astype(np.uint8),[1,93])
else:
    q=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-threads','2','-preset','medium','-crf','13','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',OUT],stdin=subprocess.PIPE)
    for f in range(A,B):
        r=frame(f);q.stdin.write(np.clip(r+rng.uniform(-.5,.5,r.shape[:2]+(1,)).astype(np.float32),0,255).round().astype(np.uint8).tobytes())  # dither: no banding
    q.stdin.close();sys.exit(q.wait())
