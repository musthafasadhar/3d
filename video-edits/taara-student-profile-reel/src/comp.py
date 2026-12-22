import math,numpy as np,cv2,json,subprocess,sys,os,glob
cv2.setNumThreads(1)
W,H,FPS=1080,1920,30
E=json.load(open('edl.json')); SEG=E['SEG']; TOTAL=E['TOTALF']; VE=E['VOICE_END']
def T(s):
    for g in SEG:
        e=g['a']+g['n']/FPS
        if s<g['a']: return g['o']/FPS
        if s<=e: return (g['o']+(s-g['a'])*FPS)/FPS
    return VE/FPS
def srcf(f):
    for g in SEG:
        if g['o']<=f<g['o']+g['n']: return min(1508,int(round(g['a']*FPS))+f-g['o'])
    return 1507
cl=lambda x,a=0.,b=1.:max(a,min(b,x)); P=lambda t,a,d:cl((t-a)/d)
oc=lambda u:1-(1-u)**3; ox=lambda u:1. if u>=1 else 1-2**(-10*u); ioc=lambda u:4*u**3 if u<.5 else 1-(-2*u+2)**3/2
# camera keyframes: (raw start, raw end, z0, z1)
Z=[(0.36,2.76,1.14,1.17),(3.02,5.40,1.14,1.17),(5.40,6.90,1.33,1.36),(7.14,8.27,1.46,1.49),(8.59,11.02,1.14,1.18),(17.88,18.82,1.36,1.38),
   (19.12,24.85,1.16,1.22),(30.65,32.56,1.33,1.36),(32.56,35.79,1.16,1.20),(36.06,38.39,1.14,1.18),(38.70,41.36,1.33,1.36),(41.36,43.10,1.16,1.18),(43.10,45.64,1.36,1.40),(45.89,49.12,1.15,1.19),(49.12,50.25,1.30,1.33)]
ZT=[(T(a),T(b),z0,z1) for a,b,z0,z1 in Z]
CLEAN={5,7}  # first shot after a full-screen b-roll: no carry-over zoom
def zoom(t):
    for i,(a,b,z0,z1) in enumerate(ZT):
        if a-1e-6<=t<b-1e-6 or i==len(ZT)-1:
            z=z0+(z1-z0)*P(t,a,b-a)
            if i==0: z*=1+(0.36)*(1-ox(P(t,0,.62)))          # reference opening: fast pull-out
            elif i in CLEAN: z*=1+0.10*(1-ox(P(t,a,.45)))
            else: pz=ZT[i-1][3]; z=pz+(z-pz)*oc(P(t,a,.17))   # 5-frame eased punch
            return z
CUTIN=[T(2.76),T(5.40),T(8.27)]
SHAKE=[(.79,7),(5.66,17),(9.60,15),(35.05,17),(37.5,9),(46.60,12)]
def shake(t):
    x=y=0.
    for s,A in SHAKE:
        d=t-T(s)
        if 0<=d<.4: e=A*(1-d/.4)**2; x+=e*math.sin(d*62); y+=e*math.cos(d*53)
    return x,y
def affine(z,cx=505.,t=None):
    hw=540/z; cx=cl(cx,hw,W-hw); k=1.5*z
    sx,sy=shake(t) if t is not None else (0,0)
    if sx or sy: q=1+2.4*max(abs(sx),abs(sy))/540; k*=q; return np.float32([[k,0,540-z*q*cx+sx],[0,k,H-z*q*H+(q-1)*H*.5+sy]])
    return np.float32([[k,0,540-z*cx],[0,k,H-z*H]])
BACK=[(T(3.02),T(4.15)),(T(8.59),T(11.02)),(T(36.06),T(38.39))]
def dim(t):
    d=0.
    for a,b in BACK: d=max(d,ioc(P(t,a-.02,.28))*(1-ioc(P(t,b-.06,.16))))
    return d
yy=np.linspace(0,1,H,dtype=np.float32)[:,None]; xx=np.linspace(-1,1,W,dtype=np.float32)[None]
GRAD=np.clip(1.0-0.42*np.clip((yy-.22)/.6,0,1)+.12*np.abs(xx)**2,0,1)[...,None]
WALL=np.array([0.80,0.90,1.0],np.float32)  # rgb: dimmed wall drifts slightly deep, person untouched
def rd(p,fl=cv2.IMREAD_UNCHANGED): return cv2.imread(p,fl)
def layer(d,L,f):
    s=glob.glob(f'{d}/{L}/{f:05d}*.png')
    if not s: return None
    acc=0
    for p in s:
        a=rd(p).astype(np.float32)/255
        if a.shape[2]==3: a=np.dstack([a,np.ones(a.shape[:2],np.float32)])
        al=a[...,3:4]; acc=acc+np.dstack([a[...,2::-1]*al,al])
    return acc/len(s)
def frame(f,ov):
    t=f/FPS; fr=layer(ov,'front',f)
    if fr is not None and fr[...,3].min()>.999: return fr[...,:3]
    si=srcf(f); img=rd(f'raw/f/{si:05d}.png')[...,::-1]
    z=zoom(t); z2=zoom(min(t+(.25 if f<12 else .5)/FPS,TOTAL/FPS)); n=1 if abs(z2-z)<.004 else 9
    base=0
    for k in range(n): base=base+cv2.warpAffine(img,affine(z+(z2-z)*k/n,t=t+k/n*.5/FPS),(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)/255
    base/=n
    if n==1:
        Y=base@np.float32([.2126,.7152,.0722]); base=base+(0.38*(Y-cv2.GaussianBlur(Y,(0,0),1.7)))[...,None]
    d=dim(t); bk=layer(ov,'back',f)
    if d>0 or bk is not None:
        ms=[rd(f'raw/m/{j:05d}.png',0).astype(np.float32) for j in (max(0,si-1),si,min(1508,si+1))]
        m=cv2.warpAffine((ms[0]+2*ms[1]+ms[2])/1020,affine(z,t=t),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        m=np.clip((m-.06)/.88,0,1)[...,None]
        k=1-d*0.60*GRAD*(1.0-0.10*WALL); bg=base*k
        if bk is not None: bg=bg*(1-bk[...,3:4])+bk[...,:3]
        base=bg*(1-m)+base*m
    if fr is not None: base=base*(1-fr[...,3:4])+fr[...,:3]
    return base
if __name__=='__main__':
    if sys.argv[1]=='still':
        for f in map(int,sys.argv[3].split(',')):
            cv2.imwrite(f'pv/c{f:05d}.jpg',(np.clip(frame(f,sys.argv[2]),0,1)[...,::-1]*255).round().astype(np.uint8),[1,93])
    else:
        a,b,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        o=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p','-c:v','libx264','-preset','medium','-crf','14','-profile:v','high','-threads','1','-g','30','-bf','2','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',out],stdin=subprocess.PIPE)
        rng=np.random.default_rng(a)
        for f in range(a,b):
            x=np.clip(frame(f,'ov'),0,1)*255+rng.random((H,W,1),np.float32)-.0
            o.stdin.write(np.clip(x,0,255).astype(np.uint8).tobytes())
        o.stdin.close(); o.wait(); print('done',a,b)
