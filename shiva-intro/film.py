# 2.5D animation of the realistic plates.  python3 film.py PLATES OUTDIR start end step | python3 film.py PLATES OUTDIR t=1.5 t=3.4
import cv2,numpy as np,sys,os,math
cv2.setNumThreads(1)
PL,OUT=sys.argv[1:3];W,H=1080,1920;K=3.24;FPS=24;Z4=4
def ss(a,b,t):t=np.clip((t-a)/(b-a),0,1);return t*t*(3-2*t)
def mix(a,b,k):return a+(b-a)*k
cache={}
def pl(n):
    if n not in cache:cache[n]=cv2.imread(f'{PL}/{n}.jpg').astype(np.float32)/255
    return cache[n]
yy,xx=np.mgrid[0:2880,0:1620].astype(np.float32)/K
def msk(n,b=14):
    k=('m',n,b)
    if k not in cache:cache[k]=cv2.GaussianBlur(cv2.imread(f'{PL}/m_{n}.png',0).astype(np.float32)/255,(0,0),b)
    return cache[k]
def comp(a,b,m):return (a*(1-m[...,None])+b*m[...,None]).astype(np.float32)
def smileC():
    if 'smC' not in cache:cache['smC']=comp(pl('flower'),pl('smile'),ss(205,250,yy))
    return 'smC'
def playE():   # playful face, emptied bowl
    if 'plE' not in cache:cache['plE']=comp(pl('pplay'),pl('psad'),ss(518,542,yy))
    return 'plE'
def flow(a,b):
    k=('f',a,b)
    if k not in cache:
        g=[cv2.cvtColor((cv2.resize(pl(n),(405,720),interpolation=cv2.INTER_AREA)*255).astype(np.uint8),cv2.COLOR_BGR2GRAY) for n in(a,b)]
        d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);f=d.calc(g[0],g[1],None);cache[k]=cv2.GaussianBlur(f,(0,0),5)*(500/405)
    return cache[k]
gy,gx=np.mgrid[0:H//Z4,0:W//Z4].astype(np.float32);gx=(gx+.5)*Z4;gy=(gy+.5)*Z4
def samp(f,X,Y):
    h,w=f.shape[:2];return cv2.remap(f,(X*w/500).astype(np.float32),(Y*h/888.9).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
up=lambda a:cv2.resize(a.astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR)
def take(n,X,Y):return cv2.remap(pl(n),up(X)*K,up(Y)*K,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def bump(X,Y,cx,cy,rx,ry):return np.exp(-((X-cx)/rx)**2-((Y-cy)/ry)**2)
def lids(X,Y,w,e,eyes,opening):
    # inside each eye the change travels as a lid edge instead of a dissolve
    if e<=0 or e>=1:return w
    for cx,cy,rx,ry in eyes:
        reg=ss(1.25,.95,np.sqrt(((X-cx)/rx)**2+((Y-cy)/ry)**2));edge=cy+ry-(2*ry)*e if opening else cy-ry+(2*ry)*e
        lid=ss(edge-1.6,edge+1.6,Y) if opening else ss(edge+1.6,edge-1.6,Y);w=w*(1-reg)+lid*reg
    return up(w)[...,None] if np.ndim(w) else w
class Cam:
    def __init__(s,cx,cy,z,t,amp=1):
        s.z=z*2.16;hw,hh=540/s.z,960/s.z
        s.cx=float(np.clip(cx+amp*(.9*math.sin(t*1.1)+.4*math.sin(t*2.7+1)),hw,500-hw));s.cy=float(np.clip(cy+amp*(.8*math.sin(t*.9+2)+.35*math.sin(t*2.3)),hh,888.9-hh))
        s.X=s.cx+(gx-540)/s.z;s.Y=s.cy+(gy-960)/s.z
    def p(s,x,y):return 540+(x-s.cx)*s.z,960+(y-s.cy)*s.z
rng=np.random.default_rng(7)
def disc(im,x,y,r,c,a,soft=1.0):
    R=int(r*(1+soft)+2);x0,y0=int(x)-R,int(y)-R;X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(W,x0+2*R),min(H,y0+2*R)
    if X1<=X0 or Y1<=Y0:return
    q=np.mgrid[Y0:Y1,X0:X1].astype(np.float32);d=np.hypot(q[0]-y,q[1]-x);m=np.clip((r*(1+soft)-d)/(2*r*soft+1e-3),0,1);m=m*m*(3-2*m)*a
    im[Y0:Y1,X0:X1]+=m[...,None]*np.array(c,np.float32)
P=rng.random((400,6))
def snow(im,t,n=90,wind=60,a=.55):
    for i in range(n):
        p=P[i];z=.3+p[2]**3*2.6;y=(p[1]*2100+t*(120+150*z))%2100-90;x=(p[0]*1300+t*wind*z+math.sin(t*1.2+i)*18)%1300-110
        r=1.3+z*2.1;big=z>2;disc(im,x,y,r*(3 if big else 1),(1,.95,.88),a*(.16 if big else .75)*(.5+.5*p[3]),1 if not big else .5)
def embers(im,t,k,n=110):
    if k<.02:return
    for i in range(n):
        p=P[i+150];z=.4+p[2]*1.4;y=2000-(p[1]*2100+t*(420+260*z))%2100;x=p[0]*1080+math.sin(t*3+i)*45*z
        for j in range(3):disc(im,x-math.cos(t*3+i)*j*2,y+j*6*z,1.4+z*1.8,(.10,.42,1.),k*(.9-.25*j)*(.6+.4*math.sin(t*19+i)),1.2)
def spr():
    if 'spr' in cache:return cache['spr']
    c=pl('flower');cx,cy,r=int(253*K),int(141*K),int(38*K);a=c[cy-r:cy+r,cx-r:cx+r].copy();h=cv2.cvtColor((a*255).astype(np.uint8),cv2.COLOR_BGR2HSV)
    m=((h[...,0]<24)&(h[...,1]>150)&(h[...,2]>70)).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((13,13)));n,l,st,_=cv2.connectedComponentsWithStats(m);m=(l==1+np.argmax(st[1:,4])).astype(np.float32)
    m=cv2.GaussianBlur(m,(0,0),1.6);m=np.clip(m*2-.95,0,1);cache['spr']=np.dstack([a*m[...,None],m]);return cache['spr']
def petal():
    if 'pet' in cache:return cache['pet']
    s=spr();n=s.shape[0];q=np.mgrid[0:n,0:n].astype(np.float32)/n-.5;d=(q[1]/.17)**2+(q[0]/(.075+.03*q[1]))**2;m=np.clip((1-d)*3,0,1)[...,None]
    g=(.55+.9*(q[1]+.17)/.34)[...,None];b=np.dstack([np.full((n,n),.05),np.full((n,n),.36),np.full((n,n),.95)]).astype(np.float32)*g;cache['pet']=np.dstack([b*m,m]);return cache['pet']
def put(im,s,x,y,sc,rot,v=(0,0),tilt=1.,blur=0,lum=1.):
    """sprite with shutter blur; v is px moved during the shutter"""
    n=s.shape[0];N=1+int(min(7,math.hypot(*v)/7));R=int(n*sc*.75+math.hypot(*v)/2+blur*3+3);x0,y0=int(x)-R,int(y)-R
    X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(W,x0+2*R),min(H,y0+2*R)
    if X1<=X0 or Y1<=Y0:return
    acc=np.zeros((2*R,2*R,4),np.float32);c,q=math.cos(rot)*sc,math.sin(rot)*sc
    for i in range(N):
        u=(i/(N-1)-.5) if N>1 else 0;A=np.array([[c,-q*tilt,0],[q,c*tilt,0]],np.float32);A[:,2]=np.array([x-x0+v[0]*u,y-y0+v[1]*u])-A[:,:2]@np.array([n/2,n/2]);acc+=cv2.warpAffine(s,A,(2*R,2*R),flags=cv2.INTER_AREA if sc<.5 else cv2.INTER_LINEAR)
    acc/=N
    if blur:acc=cv2.GaussianBlur(acc,(0,0),blur)
    acc=acc[Y0-y0:Y1-y0,X0-x0:X1-x0];im[Y0:Y1,X0:X1]=im[Y0:Y1,X0:X1]*(1-acc[...,3:])+acc[...,:3]*lum
# ---- living warps (all in 500-unit plate space) ----
def shivaD(X,Y,t,m,par):
    br=math.sin(t*2.0);dx=np.zeros_like(X);dy=np.zeros_like(X)
    ch=ss(560,760,Y)*m;dy-=ch*br*2.6;dx+=ch*(X-250)/250*br*1.8
    hd=bump(X,Y,250,280,210,300)*m;dy-=hd*br*.9;dx+=hd*math.sin(t*.8)*1.1
    side=ss(105,190,np.abs(X-258))*ss(330,480,Y)*m*(1-.6*ss(640,800,Y))
    dx+=side*(3.6*np.sin(t*2.1+Y*.014+np.sign(X-250))+1.6*np.sin(t*3.7+Y*.03));dy+=side*1.2*np.sin(t*2.6+X*.03)
    sn=bump(X,Y,128,520,34,55);dx+=sn*5.5*math.sin(t*1.7);dy+=sn*2.6*math.sin(t*2.3+1)
    bg=1-m;dx+=bg*par[0];dy+=bg*par[1];return dx,dy
def parvD(X,Y,t,m,par,tilt=0):
    br=math.sin(t*2.6);dx=np.zeros_like(X);dy=np.zeros_like(X);dy-=m*bump(X,Y,250,470,190,130)*br*2.0;dx+=m*bump(X,Y,250,470,190,120)*(X-250)/200*br*1.4
    hd=ss(395,330,Y)*m;a=.012*math.sin(t*1.5)+tilt;dx+=hd*-(Y-390)*a;dy+=hd*(X-262)*a
    lk=(bump(X,Y,185,330,26,90)+bump(X,Y,345,300,22,80))*m;dx+=lk*2.8*np.sin(t*3.1+Y*.035)
    dx+=bump(X,Y,215,480,32,110)*1.5*np.sin(t*1.8+Y*.012);dx+=bump(X,Y,440,560,45,150)*3*np.sin(t*2.2+Y*.02)*m
    bg=1-m;dx+=bg*par[0];dy+=bg*par[1];return dx,dy
def clouds(n,X,Y,t,y0,y1,tx):
    M=(1-samp(msk(n,8),X,Y));b=ss(y0,y0+45,Y)*(1-ss(y1-50,y1,Y))*M*(1-np.exp(-((X-tx)/42)**4))
    r=None
    for o in(0,.5):
        p=(t*.33+o)%1;w=1-abs(2*p-1);i=take(n,X-b*(p-.5)*30,Y-b*(p-.5)*-4);r=i*w if r is None else r+i*w
    return r
def frame(t):
    fire=0.;x=None
    if t<1.9:
        k=t/1.9;c=Cam(250,mix(445,400,k),mix(1.02,1.24,ss(-.4,1.2,k)),t,.5);m=samp(msk('wide'),c.X,c.Y);br=math.sin(t*2)*.9;Y=c.Y+m*bump(c.X,c.Y,250,470,90,70)*br;X=c.X+(1-m)*(k-.5)*-1.5
        im=clouds('wide',X,Y,t,378,640,104);mx,my=c.p(250,320)
        x=lambda im:snow(im,t,110,90,.6)
    elif t<4.1:
        k=(t-1.9)/2.2;fire=ss(2.35,3.35,t)*(1-ss(3.6,3.72,t));sh=fire**2*1.5;c=Cam(250+math.sin(t*61)*sh,mix(372,318,ss(0,.8,k))+math.cos(t*53)*sh,mix(1.06,1.34,ss(0,.85,k)),t,.6)
        m=samp(msk('shut'),c.X,c.Y);dx,dy=shivaD(c.X,c.Y,t,m,((k-.5)*5,(k-.5)*-9))
        hit=t-3.6
        if hit>0:dy+=bump(c.X,c.Y,250,250,170,260)*m*5*math.exp(-hit*8)*math.cos(hit*22)
        X,Y=c.X-dx,c.Y-dy
        if hit<0:
            im=take('shut',X,Y)
            if fire>0:
                fl=fire*(.88+.12*math.sin(t*47)*math.sin(t*29));im=mix(im,take('fire',X,Y),min(1,fl));M=up(m)[...,None]
                red=im.mean(2,keepdims=True)*np.array([.12,.42,1.55],np.float32);im=mix(im,red,(1-M)*.85*fl);im=mix(im,im*np.array([.6,.85,1.25],np.float32),M*.6*fl)
                ex,ey=c.p(252,281);gy2,gx2=np.mgrid[0:H,0:W].astype(np.float32);d=np.hypot(gx2-ex,(gy2-ey)*.85);g=np.exp(-d/70)*1.0+np.exp(-d/260)*.42;a=np.arctan2(gy2-ey,gx2-ex);g*=1+.22*np.sin(a*9+t*5)*np.sin(a*5-t*7)
                im+=(g*fl)[...,None]*np.array([.03,.33,1.],np.float32);s=c.z/2.16;u=np.clip(1-((gy2-ey)/(44*s))**2,0,1);w=np.clip(1-np.abs(gx2-ex)/(13*s*u*fl+.1),0,1);im+=np.minimum(w*1.8,1)[...,None]*np.array([.45,.85,1.],np.float32)*fl
            if t>3.36:
                u=(t-3.36)/.24;fx,fy=c.p(253,141);put(im,spr(),fx+(1-u)*60,fy-(1-u*u)*620,c.z/K*1.0,(1-u)*2.6,(-8,50*u+12))
        else:im=take('flower',X,Y)
        def x(im):
            embers(im,t,fire);snow(im,t,70,60,.5*(1-fire))
            if 0<hit<.5:
                ex,ey=c.p(252,262)
                for i in range(9):
                    v=hit-i*.018
                    if v>0:disc(im,ex+math.sin(v*8+i*1.7)*(26+90*v),ey-v*330-i*6,16+v*170,(.75,.72,.7),.055*(1-v/.5)*min(1,v*14),1)
                for i in range(12):
                    a=i*.52+.3;put(im,petal(),*(np.array(c.p(253,150))+np.array([math.cos(a)*420*hit,math.sin(a)*260*hit+700*hit*hit])),.42,a*3+hit*9,(math.cos(a)*10,8),.7)
    elif t<5.3:
        k=(t-4.1)/1.2;c=Cam(mix(262,250,k),mix(430,405,k),mix(1.07,1.17,k),t);m=samp(msk('pplay'),c.X,c.Y);dx,dy=parvD(c.X,c.Y,t,m,((k-.5)*7,(k-.5)*-5),mix(-.02,.03,ss(.1,.8,k)))
        im=take('pplay',c.X-dx,c.Y-dy)
        def x(im):
            snow(im,t,70,60,.5);L=[]
            for i in range(26):
                p=P[i+300];s0=4.2+.75*p[0];v=t-s0
                if v<0:continue
                def pos(v):
                    q=v/.95;return 245+p[1]*150+math.sin(v*5+i)*22-q*q*(330+p[2]*160),583+p[3]*22-250*q*(1.3-.25*q)-p[4]*90*q
                a=pos(v);b=pos(v+1/48);A=c.p(*a);B=c.p(*b);gr=.42+1.0*(v/.95)**2*(.4+p[5]);L.append((gr,A,(B[0]-A[0],B[1]-A[1]),i,v))
            for gr,A,V,i,v in sorted(L):
                f=min(1,v*9);put(im,spr(),*A,gr*.72*f,i+v*4*(1 if i%2 else -1),V,.8+.2*math.sin(v*6+i),max(0,(gr-1.1)*6),1.25)
    elif t<6.0:
        k=(t-5.3)/.7;c=Cam(250,mix(325,320,k),mix(1.2,1.26,k),t);m=samp(msk('shut'),c.X,c.Y);dx,dy=shivaD(c.X,c.Y,t,m,(k*3,0));im=take('flower',c.X-dx,c.Y-dy)
        def x(im):
            snow(im,t,60,60,.45)
            for i in sorted(range(34),key=lambda i:P[i+340 if i<60 else i][2]):
                p=P[340+i];z=.45+p[2]*1.25;v=t-5.25-p[0]*.35
                if v<0:continue
                x0=1240-v*(900+500*p[1])*(.7+.3*z);y0=-60+p[3]*900+v*250+v*v*1150;sp=petal() if i%3==0 else spr();put(im,sp,x0,y0,z*.62,i+v*7,(-13*z,(6+28*v)*z),.85,max(0,z-1.2)*9,1.25)
    elif t<6.9:
        k=(t-6.0)/.9;c=Cam(262,mix(330,345,k),mix(1.3,1.4,k),t);e=ss(6.24,6.56,t);A=playE();F=samp(flow(A,'psad'),c.X,c.Y);m=samp(msk('pplay'),c.X,c.Y)*(1-e)+samp(msk('psad'),c.X,c.Y)*e;dx,dy=parvD(c.X,c.Y+e*0,t,m,((k-.5)*5,0),.015*e);dy=dy+m*bump(c.X,c.Y,250,470,220,140)*ss(6.5,6.85,t)*5
        X,Y=c.X-dx,c.Y-dy;w=lids(X,Y,ss(.3,.7,e),e,((mix(226,255,e),268,21,12),(mix(287,312,e),268,21,12)),False);im=take(A,X-F[...,0]*e,Y-F[...,1]*e)*(1-w)
        if e>0:im=im+take('psad',X+F[...,0]*(1-e),Y+F[...,1]*(1-e))*w
        x=lambda im:snow(im,t,60,40,.5)
    elif t<8.0:
        k=(t-6.9)/1.1;c=Cam(258,mix(318,322,k),mix(1.46,1.62,ss(0,1,k)),t,.8);e=ss(7.12,7.36,t);sm=ss(7.35,7.75,t);B=smileC();F=samp(flow('flower',B),c.X,c.Y);m=samp(msk('shut'),c.X,c.Y);dx,dy=shivaD(c.X,c.Y,t,m,((k-.5)*5,(k-.5)*-3))
        for a,b,s in((233,424,-1),(318,417,1)):
            g=bump(c.X,c.Y,a,b,20,15);dy-=g*7.5*sm;dx+=g*s*4*sm;g=bump(c.X,c.Y,a+s*14,b-42,26,22);dy-=g*3.4*sm
        for a,b in((218,331),(312,327)):dy-=bump(c.X,c.Y,a,b+12,26,8)*2.0*sm
        X,Y=c.X-dx,c.Y-dy;w=lids(X,Y,ss(.2,.8,e),e,((219,328,30,15),(313,325,30,15)),True);im=take('flower',X-F[...,0]*e,Y-F[...,1]*e)*(1-w)
        if e>0:im=im+take(B,X+F[...,0]*(1-e),Y+F[...,1]*(1-e))*w
        x=lambda im:snow(im,t,60,40,.45)
    elif t<8.6:
        k=(t-8.0)/.6;c=Cam(262,mix(320,312,k),mix(1.36,1.44,k),t);e=ss(7.95,8.3,t);m=samp(msk('pjoy'),c.X,c.Y);dx,dy=parvD(c.X,c.Y,t,m,(k*3,0),mix(.055,-.02,e));dy=dy+m*ss(560,380,c.Y)*(1-e)*7;im=take('pjoy',c.X-dx,c.Y-dy)
        x=lambda im:snow(im,t,60,40,.5)
    else:
        k=(t-8.6)/1.4;q=1-(1-k)**2.2;c=Cam(255,mix(520,445,q),mix(1.02,1.03,q),t,.4);m=samp(msk('two'),c.X,c.Y);br=math.sin(t*2)*.8;im=clouds('two',c.X,c.Y+m*bump(c.X,c.Y,240,560,140,70)*br,t,440,640,64)
        def x(im):
            snow(im,t,110,70,.55)
            for i in range(26):
                p=P[i+200];v=(p[1]*2100+t*(150+120*p[2]))%2100-90;put(im,petal(),(p[0]*1300+t*70)%1300-100,v,.22+.4*p[2],i+t*2.2,(3,7),.4+.5*abs(math.sin(t*2+i)),2 if p[2]>.8 else 0)
    if x:x(im)
    # grade: bloom, contrast, warm/cool split, vignette, grain
    im=np.clip(im,0,4);s=cv2.resize(im,(W//4,H//4),interpolation=cv2.INTER_AREA);b=cv2.GaussianBlur(np.maximum(s-.74,0),(0,0),9)+.6*cv2.GaussianBlur(np.maximum(s-.74,0),(0,0),30);im+=cv2.resize(b,(W,H))*.42
    im=1-np.exp(-im*1.02);im=im/(1-math.exp(-1.02));L=im.mean(2,keepdims=True);im=im*(1+.10*(L-.35)*np.array([-1,.1,1],np.float32));im=np.clip(im,0,1);im=mix(im,im*im*(3-2*im),.22)
    if 'vig' not in cache:
        q=np.mgrid[0:H,0:W].astype(np.float32);cache['vig']=(1-.5*ss(.62,1.25,np.hypot((q[1]-540)/760,(q[0]-960)/1130)))[...,None]
    im=im*cache['vig'];r=np.random.default_rng(int(t*FPS)+1);n=cv2.resize(r.normal(0,1,(H//2,W//2)).astype(np.float32),(W,H));im+=n[...,None]*.014
    def txt(n,y,a,sc=1.):
        q=cv2.imread(f'{PL}/{n}.png',-1).astype(np.float32)/255;h,w=q.shape[:2];A=np.array([[sc,0,540-w*sc/2],[0,sc,y-h*sc/2]],np.float32);q=cv2.warpAffine(q,A,(W,H),flags=cv2.INTER_AREA);al=q[...,3:];g=cv2.GaussianBlur(al,(0,0),14)[...,None]
        return im*(1-.55*g*a)*(1-al*a)+q[...,:3]*al*a+g*a*np.array([.05,.13,.22],np.float32)*.7
    if t<1.9:im=txt('ta',330,ss(.35,.9,t)*(1-ss(1.65,1.88,t)),mix(.94,1.03,t/1.9))
    if t>8.9:im=txt('tb',320,ss(8.95,9.3,t),.86*(1+.05*math.exp(-(t-8.95)*4)))
    im=im*ss(-.05,.45,t)
    for c0 in(1.9,8.6):
        if 0<=t-c0<.16:im=im+(1-(t-c0)/.16)*.35*np.array([.7,.88,1],np.float32)
    return (np.clip(im,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    a=sys.argv[3:];os.makedirs(OUT,exist_ok=True)
    if a[0].startswith('t='):
        for q in a:v=float(q[2:]);cv2.imwrite(f'{OUT}/s{v:05.2f}.png',frame(v))
    else:
        for i in range(*map(int,a)):cv2.imwrite(f'{OUT}/{i:04d}.jpg',frame(i/FPS),[cv2.IMWRITE_JPEG_QUALITY,97])
