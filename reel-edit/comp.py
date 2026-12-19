import subprocess as sp, numpy as np, cv2, os, sys, math
S=os.path.dirname(os.path.abspath(__file__)); RAW=sys.argv[1]; OUT=sys.argv[2]
FR=[int(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else None
W,H,FPS,N=1080,1920,30,1900
GRADE="colortemperature=temperature=4300:mix=0.7,colorbalance=rm=0.04:bm=-0.04,eq=contrast=1.1:saturation=0.95"
G=[(0,2.3),(6.55,11.95),(15.85,20.85),(23.55,26.35),(31.2,33.65),(35.85,38.45),(39.45,42.35),(45.3,49.25),(52.9,56.1)]
BASE=[(2.3,1.08),(5.67,1.0),(11.95,1.08),(20.85,1.0),(26.35,1.08),(33.65,1.0),(38.45,1.08),(42.35,1.0),(49.25,1.08),(56.1,1.0)]
TIT=[(4.05,5.55),(13.95,15.8),(21.95,23.5),(26.6,28.9),(34.05,35.8),(44.6,45.25),(49.45,51.7),(57.55,60.4),(61.2,63.4)]
TR=.12
oc=lambda p:1-(1-min(1,max(0,p)))**3
ss=lambda p:(lambda q:q*q*(3-2*q))(min(1,max(0,p)))
def ascale(t):
    st,b=BASE[0]
    for s0,bb in BASE:
        if t>=s0: st,b=s0,bb
    s=b+.012*max(0,t-st)
    pu=0
    for a,e in TIT: pu=max(pu,.05*oc((t-a)/.35)*(1-ss((t-e)/.4)))
    return s+pu
def xf(img,s,cy=.40):
    if abs(s-1)<1e-4: return img
    ax,ay=W/2,H*cy; M=np.float32([[s,0,ax*(1-s)],[0,s,ay*(1-s)]])
    return cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def vblur(img,k):
    k=int(k)|1
    return img if k<3 else cv2.blur(img,(1,k))
def gframe(i):
    f=f"{S}/gfr/{i:05d}.jpg"; im=cv2.imread(f)
    return None if im is None else cv2.cvtColor(im,cv2.COLOR_BGR2RGB)
rng=np.random.default_rng(7); GR=[rng.normal(0,3.2,(H//2,W//2)).astype(np.float32) for _ in range(10)]
dec=sp.Popen(['ffmpeg','-v','error','-i',RAW,'-vf',GRADE,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=sp.PIPE)
enc=None if FR else sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',OUT],stdin=sp.PIPE)
for i in range(N):
    raw=dec.stdout.read(W*H*3)
    if len(raw)<W*H*3: break
    if FR and i not in FR: continue
    t=i/FPS; A=np.frombuffer(raw,np.uint8).reshape(H,W,3)
    out=None
    for s,e in G:
        if s-TR<=t<=e+TR:
            gi=gframe(i)
            if gi is None: continue
            if s>0 and t<s+TR:      # A-roll -> graphics
                p=(t-(s-TR))/(2*TR); m=ss(p); bl=1+70*math.sin(math.pi*p)
                a=vblur(xf(A,ascale(t)*(1+.14*p)),bl); g=vblur(xf(gi,1.12-.12*oc(p),.5),bl)
                out=(a*(1-m)+g*m).astype(np.uint8)
            elif t>e-TR and e not in (20.85,56.1):   # graphics -> A-roll
                p=(t-(e-TR))/(2*TR); m=ss(p); bl=1+70*math.sin(math.pi*p)
                g=vblur(xf(gi,1+.14*p,.5),bl); a=vblur(xf(A,ascale(t)*(1.12-.12*oc(p))),bl)
                out=(g*(1-m)+a*m).astype(np.uint8)
            else: out=gi
            break
    if out is None: out=xf(A,ascale(t))
    tp=f"{S}/tfr/{i:05d}.png"
    if os.path.exists(tp):
        o=cv2.imread(tp,cv2.IMREAD_UNCHANGED); al=o[...,3:4].astype(np.float32)/255
        out=(out.astype(np.float32)*(1-al)+o[...,2::-1][...,:3].astype(np.float32)*al)
    gr=cv2.resize(GR[i%10],(W,H),interpolation=cv2.INTER_LINEAR)[...,None]
    out=np.clip(out.astype(np.float32)+gr,0,255).astype(np.uint8)
    if FR: cv2.imwrite(f"{OUT}_{i}.jpg",cv2.cvtColor(out,cv2.COLOR_RGB2BGR),[cv2.IMWRITE_JPEG_QUALITY,85])
    else: enc.stdin.write(out.tobytes())
if enc: enc.stdin.close(); enc.wait()
print('ok')
