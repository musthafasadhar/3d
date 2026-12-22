import cv2,json,sys,subprocess,numpy as np
cv2.setNumThreads(1)
W,H,FPS,N=1080,1920,30,1286
SP=json.load(open('edit/sprites.json'))
cl=lambda x,a=0.,b=1.:max(a,min(b,x))
def eo(x,p=4): x=cl(x);return 1-(1-x)**p
def eio(x): x=cl(x);return x*x*x*(x*(6*x-15)+10)
def back(x,s=1.3): x=cl(x)-1;return x*x*((s+1)*x+s)+1
def lerp(a,b,t): return a+(b-a)*t
def prem(im):
    if im.shape[2]==3: im=np.dstack([im,np.full(im.shape[:2],255,np.uint8)])
    im=im.astype(np.float32);a=im[...,3:]/255; im[...,:3]*=a; return (im+.5).astype(np.uint8)
def load(f): return prem(cv2.imread(f,cv2.IMREAD_UNCHANGED))
def over(dst,src,op=1.,y0=0,x0=0):
    """premultiplied over, in place, dst float32 BGR"""
    h,w=src.shape[:2]; ya,xa=max(0,y0),max(0,x0); yb,xb=min(dst.shape[0],y0+h),min(dst.shape[1],x0+w)
    if yb<=ya or xb<=xa or op<=0: return
    s=src[ya-y0:yb-y0,xa-x0:xb-x0].astype(np.float32); d=dst[ya:yb,xa:xb]
    d*=1-s[...,3:]*(op/255); d+=s[...,:3]*op
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
# ---------- text ----------
class Word:
    def __init__(s,m): s.m=m; s.im=load(m['f']); s.blur={}
    def draw(s,dst,t):
        m=s.m; x=(t-m['t']+.05)
        if x<0 or t>=m['t1']: return
        big=m['c'] in 'bg'; d=.30 if big else .22; k=eo(x/d,3); op=cl(x/(d*.6))
        out=cl((m['t1']-t)/.10); op*=out
        b=(1-k)*(13 if big else 9)+(1-out)*8
        # slow settle like the reference: big words land oversized then drift down
        sc=(1+.16*(1-eo(x/.5,4)) + .02*(1-cl(x/2))) if big else 1
        dy=(1-k)*(10 if big else 20)
        im=s.im; h,w=im.shape[:2]
        if b>.6: im=cv2.GaussianBlur(im,(0,0),b)
        cx,cy=m['x']+w/2,m['y']+h/2
        gx,gy=540,m['y']+h/2
        M=np.float32([[sc,0,(m['x']-gx)*sc+gx],[0,sc,(m['y']-gy)*sc+gy+dy]])
        x0,y0=int(np.floor(M[0,2])),int(np.floor(M[1,2])); M[0,2]-=x0;M[1,2]-=y0
        im=cv2.warpAffine(im,M,(int(w*sc)+3,int(h*sc)+3),flags=cv2.INTER_LINEAR)
        over(dst,im,op,y0,x0)
WORDS=[Word(m) for m in SP['words']]
def text(dst,t,z):
    for w in WORDS:
        if w.m['z']==z: w.draw(dst,t)
PAD=None
def pad(dst,t):
    """soft darkness behind chest captions - no stroke, only legibility"""
    a=0
    for w in WORDS:
        if w.m['z']=='front' and w.m['t']-.05<=t<w.m['t1']: a=max(a,cl((t-w.m['t']+.05)/.25)*cl((w.m['t1']-t)/.12))
    a=max(a,.0)
    global PAD
    if PAD is None:
        yy=np.arange(H,dtype=np.float32); PAD=(np.exp(-((yy-1400)/250)**2)*.20)[:,None,None]
    if a>0: dst*=1-PAD*a
# ---------- 3D planes ----------
class Tex:
    def __init__(s,im):
        s.l=[im]
        while min(s.l[-1].shape[:2])>64 and len(s.l)<6: a=s.l[-1]; s.l.append(cv2.resize(a,(a.shape[1]//2,a.shape[0]//2),interpolation=cv2.INTER_AREA))
        s.h,s.w=im.shape[:2]
F=1900.
def plane(dst,tex,w,x,y,z=0,rx=0,ry=0,rz=0,op=1.,ay=.5,crop=None,sh=False,blur=0):
    """tex drawn w px wide, anchor at (x,y) on screen plane; ay= vertical anchor on texture (0..1)"""
    r=np.radians; h=w*tex.h/tex.w
    c=np.float64([[-w/2,-ay*h,0],[w/2,-ay*h,0],[w/2,(1-ay)*h,0],[-w/2,(1-ay)*h,0]])
    cx,sx,cy,sy,cz,sz=np.cos(r(rx)),np.sin(r(rx)),np.cos(r(ry)),np.sin(r(ry)),np.cos(r(rz)),np.sin(r(rz))
    R=np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
    # homography from plane coords (u,v) -> screen, exact (safe for very tall planes)
    s=w/tex.w; T=np.array([[s,0,-w/2],[0,s,-ay*h],[0,0,1]])
    P=np.column_stack([R[:,0],R[:,1],np.array([x-540,y-960,z+F])])@T
    K=np.array([[F,0,540],[0,F,960],[0,0,1.]])
    Hm=K@P
    # mip by scale at anchor
    k=w/tex.w*F/(F+z); L=0
    while k<.62 and L<len(tex.l)-1: k*=2;L+=1
    im=tex.l[L]; Hm=Hm@np.diag([tex.w/im.shape[1],tex.h/im.shape[0],1])
    # clip rows behind camera
    out=cv2.warpPerspective(im,Hm,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    if blur>.5: out=cv2.GaussianBlur(out,(0,0),blur)
    over(dst,out,op)
def card(im,rad=28,shadow=.30,p=70):
    """round corners + baked soft shadow"""
    if im.shape[2]==3: im=np.dstack([im,np.full(im.shape[:2],255,np.uint8)])
    h,w=im.shape[:2]; m=np.zeros((h*2,w*2),np.uint8); R=rad*2
    cv2.rectangle(m,(R,0),(w*2-R,h*2),255,-1);cv2.rectangle(m,(0,R),(w*2,h*2-R),255,-1)
    for a,b in((R,R),(w*2-R-1,R),(R,h*2-R-1),(w*2-R-1,h*2-R-1)): cv2.circle(m,(a,b),R,255,-1)
    m=cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA); im=im.copy(); im[...,3]=m
    c=prem(im); out=np.zeros((h+2*p,w+2*p,4),np.float32)
    s=np.zeros((h+2*p,w+2*p),np.float32); s[p+22:p+22+h-10,p+8:p+w-8]=m[5:h-5,8:w-8]; s=cv2.GaussianBlur(s,(0,0),26)*shadow
    out[...,3]=s; d=out[p:p+h,p:p+w]; a=c[...,3:].astype(np.float32)/255; d*=1-a; d+=c
    return Tex((out+.5).astype(np.uint8))
rd=lambda f:cv2.imread('web/v/'+f)
def pick(f,y0,y1,x0,x1): return rd(f)[y0:y1,x0:x1]
_c={}
def A(k):
    if k in _c: return _c[k]
    if k=='home': v=Tex(prem(rd('home.png')))
    elif k=='login': v=card(rd('login_m.png')[1240:3330,0:1440],60)
    elif k=='desk': v=card(rd('desk_w.png')[126:],40,.22)
    elif k[0]=='p' and k[1:].isdigit(): v=card(rd('k_'+k+'.png')[:,0:1330],30,.20,60)
    elif k=='prT': v=card(rd('pr.png')[185:565,62:1500],40)
    elif k=='prC': v=card(cv2.copyMakeBorder(rd('pr.png')[1262:2020,60:2140],24,24,24,24,cv2.BORDER_CONSTANT,value=(250,251,251)),40)
    elif k in('prF','saF','adF'): v=card(rd(k[:2]+'.png')[126:2560],44,.26)
    elif k=='tile': v=card(rd('tile.png')[20:147,24:582],30,.35)
    elif k=='logoC':
        l=A('logo'); p=np.full((l.shape[0]+260,l.shape[1]+220,3),np.uint8([250,252,252]),np.uint8); p[130:-130,110:-110]=l; v=card(p,90,.45)
    elif k[:2]=='ro':
        i=int(k[2:]); f=rd('k_roll.png'); y=192+128*i; v=card(cv2.copyMakeBorder(np.hstack([f[y+4:y+124,325:700],f[y+4:y+124,1580:2005]]),8,8,34,24,cv2.BORDER_REPLICATE),28,.35)
    elif k=='deskS': v=rd('desk_w.png')[126:2700]
    elif k=='q1': v=card(rd('k_p1.png')[:,0:672],30,.20,60)
    elif k=='syl':
        a,b=rd('k_s1.png'),rd('k_s2.png'); h=min(a.shape[0],b.shape[0]); g=np.full((h,26,3),251,np.uint8); r=np.hstack([a[:h],g,b[:h]])
        v=card(cv2.copyMakeBorder(r,26,26,26,26,cv2.BORDER_CONSTANT,value=(250,251,251)),40)
    elif k in('corr','stand','c1','c2','c3','roll'): v=card(rd(f'k_{k}.png'),30)
    elif k[:3]=='mod':
        i=int(k[3:]); X=[56,836][i%2]; Y=[1520,1777,2034,2291][i//2]*1; v=card(HOME()[Y:Y+242,X:X+756] if 0 else modcrop(i),26)
    elif k=='logo':
        l=cv2.imread('web/v/logo.png'); g=255-l.min(2); ys,xs=np.where(g>40); l=np.clip(l[ys.min():ys.max()+1,xs.min():xs.max()+1]*(np.float32([250,252,252])/np.median(l[:40,:40],(0,1))),0,255).astype(np.uint8); v=l
    elif k[:3]=='ui_': v=Tex(load(f'edit/sp/{k}.png'))
    _c[k]=v; return v
def modcrop(i):
    h=rd('home.png'); s=1640/475. # sheet->px
    x=[16,242][i%2]*s; y=[876,1024,1173,1322][i//2]*s
    return h[int(y):int(y+139*s),int(x):int(x+217*s)]
# ---------- scenes (full screen) ----------
BG=np.float32([250,252,252])
def fade(dst,y0,y1,top=True):
    a=np.clip((np.arange(H,dtype=np.float32)-y0)/(y1-y0),0,1)[:,None,None]
    if top: a=1-a
    dst*=1-a; dst+=BG*a
def scA(d,t):          # reference 2: tilted page fly-through -> login card -> click
    d[:]=BG
    u=t-7.85
    if u<1.75:
        s=eio(u/1.55); k=1-eo(u/1.6,3)
        w=lerp(1180,1000,s); rx=lerp(52,34,s)
        plane(d,A('home'),w,540,lerp(620,760,s),lerp(-120,220,s),-rx,0,lerp(-5,0,s),ay=lerp(.035,.60,s))
        fade(d,60,420)
    v=u-1.15
    if v>0:
        k=eo(v/.6,4); push=eo((u-2.02)/.3,3)
        plane(d,A('login'),lerp(900,960,k)+push*160,540,lerp(2300,860,k)-push*120,0,lerp(-38,0,k),0,0,ay=.55)
        c=eo((v-.25)/.55,3)
        if v>.25:
            hit=1-.16*np.exp(-((v-.90)/.05)**2)
            plane(d,A('ui_cursor'),170*hit,lerp(1040,752,c),lerp(1750,1092,c))
    a=np.clip((np.arange(H,dtype=np.float32)-1180)/170,0,1)[:,None,None]*.96*cl((t-8.05)/.25); d*=1-a; d+=BG*a
    text(d,t,'scene')
def scB(d,t):
    d[:]=BG; u=t-10.12
    for i in range(5):
        x=u+.13-.11*i; k=eo(x/.65,4)
        if x>0: 
            hl=np.exp(-((u-1.25-.0*i)/.4)**2) if i==0 else 0
            plane(d,A(f'p{i+1}'),1000+30*hl,540,lerp(2150,640+i*222,k)-u*10,lerp(-250,40*0,k),lerp(-46,-8,k),lerp(12,-5,k),lerp(4,0,k))
    text(d,t,'scene')
def scD(d,t):          # reference 2: dashboard pulls back from tilt to flat
    d[:]=BG; u=t-16.42; s=eio(u/1.5)
    plane(d,A('desk'),lerp(1500,1060,s)-u*8,lerp(620,540,s),lerp(900,700,s),lerp(-350,0,s),lerp(-50,-7,s),lerp(-10,4,s),lerp(6,-1,s),ay=lerp(.32,.10,s))
    fade(d,500,600); a=np.clip((np.arange(H,dtype=np.float32)-1500)/420,0,1)[:,None,None]*.9; d*=1-a; d+=BG*a
    text(d,t,'scene')
def scK(d,t):          # reference 2 ending: page rushes back up, lands flat under the logo
    d[:]=BG; u=t-35.5; s=eo(u/.85,4)
    plane(d,A('home'),lerp(860,980,s),540,lerp(500,760,s)-u*6,lerp(260,0,s),lerp(-30,0,s),0,0,ay=lerp(.72,.0135,s))
    fade(d,690,770)
    l=A('logo'); w=760; k=eo((u-.38)/.45,3)
    if k>0:
        h=int(w*l.shape[0]/l.shape[1]); im=cv2.resize(l,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)
        b=(1-k)*12
        if b>.6: im=cv2.GaussianBlur(cv2.copyMakeBorder(im,0,0,0,0,cv2.BORDER_REPLICATE),(0,0),b)
        y=int(300+(1-k)*30); x0=(W-w)//2; r=d[y:y+h,x0:x0+w]; r*=1-k; r+=im*k
    text(d,t,'scene')
GR=None
def green(d):
    global GR
    if GR is None:
        q=np.clip(((xx-540)/900)**2+((yy-880)/1250)**2,0,1)[...,None]; GR=np.float32([78,104,22])*(1-q)+np.float32([34,44,9])*q
    d[:]=GR
def scM(d,t):          # management: three real dashboards fan out in 3D
    d[:]=BG; u=t-1.36
    for k,i,dx,rz in(('adF',2,250,7),('saF',1,-250,-7),('prF',0,0,0)):
        k0=eo((u-.02-.06*(2-i))/.55,4); f=eo((u-.30)/.6,3)
        plane(d,A(k),860-50*i*0+u*26,540+dx*f,lerp(2300,1130+30*(i>0),k0)-u*14,120*(i>0)*f,lerp(-52,-9,k0),lerp(0,-.05*dx,f),rz*f,ay=.42)
    fade(d,470,620); text(d,t,'scene')
def scT(d,t):          # Taara logo: 3D flip in, real module cards burst out around it
    green(d); u=t-3.68
    P=[(215,330,-10),(865,300,8),(60,745,7),(930,700,-9),(190,1330,9),(890,1350,-8),(330,1640,-6),(770,1660,6)]
    for i,(x,y,rz) in enumerate(P):
        k=eo((u-.26-.025*i)/.6,4)
        if k>0: plane(d,A(f'mod{i}'),lerp(120,430,k)+u*18,lerp(540,x,k)+(x-540)*.10*u,lerp(960,y,k)+(y-960)*.08*u,lerp(700,0,k),0,(1-k)*60,rz*k,op=cl((u-.26-.025*i)/.12))
    k=back((u-.04)/.55,1.6) if u>.04 else 0
    if u>.04: plane(d,A('logoC'),780*lerp(.55,1,k)+u*14,540,985,0,0,lerp(-88,0,eo((u-.04)/.55,3)),0)
    text(d,t,'scene')
CUR=[None,None,None]; PIPC={}
def pip(t):
    i=int(round(CUR[2]*FPS))
    if i not in PIPC:
        PIPC.clear(); D=460; fr=cv2.warpAffine(CUR[0],np.float32([[1.22,0,-335*1.22+D/2],[0,1.22,-745*1.22+D/2]]),(D,D),flags=cv2.INTER_LANCZOS4)
        m=np.zeros((D*2,D*2),np.uint8); cv2.circle(m,(D,D),D-22,255,-1,cv2.LINE_AA); m=cv2.resize(m,(D,D),interpolation=cv2.INTER_AREA)
        o=np.zeros((D*2,D*2),np.uint8); cv2.circle(o,(D,D),D-4,255,-1,cv2.LINE_AA); o=cv2.resize(o,(D,D),interpolation=cv2.INTER_AREA)
        a=m[...,None]/255.; c=fr*a+np.float32([69,255,219])*(1-a); PIPC[i]=Tex(prem(np.dstack([c,o]).astype(np.uint8)))
    return PIPC[i]
LN={}
def scL(d,t):          # curiosity: dashboard hidden in blur, a lens reveals pieces, she stays on screen
    u=t-6.18
    if not LN:
        m=cv2.resize(A('deskS'),(1500,int(1500*2574/2200)),interpolation=cv2.INTER_AREA); m=cv2.copyMakeBorder(m,420,420,300,300,cv2.BORDER_REPLICATE)
        LN['s']=m; g=cv2.GaussianBlur(m,(0,0),17).astype(np.float32); LN['b']=(g*np.float32([.27,.34,.17])+np.float32([10,14,2])).astype(np.uint8)
    ox,oy=470+60*u,430+40*u; M=np.float32([[1,0,-ox],[0,1,-oy]])
    B=cv2.warpAffine(LN['b'],M,(W,H)); d[:]=B
    s=eio(u/1.35); lx=lerp(250,800,s); ly=900+150*np.sin(s*6.0)*(1-.3*s); R=300*back(u/.42,1.2) if u>0 else 0
    if u>1.28: R+=1700*eo((u-1.28)/.40,2)**2      # lens opens to full screen into the fly-through
    if R>4:
        z=1.18; S=cv2.warpAffine(LN['s'],np.float32([[z,0,-ox*z-(z-1)*lx],[0,z,-oy*z-(z-1)*ly]]),(W,H),flags=cv2.INTER_LINEAR).astype(np.float32)
        q=np.sqrt((xx-lx)**2+(yy-ly)**2); a=np.clip(R-q,0,1)[...,None]; ring=np.clip(7-np.abs(q-R),0,1)[...,None]; gl=np.exp(-np.maximum(q-R,0)/34)[...,None]*.35*(1-a)
        d*=1-gl; d+=np.float32([69,255,219])*gl; d*=1-a; d+=S*a; d*=1-ring; d+=np.float32([69,255,219])*ring
    k=back((u-.05)/.4,1.4) if u>.05 else 0; o=1-cl((u-1.30)/.12)
    if k>0: plane(d,pip(t),430*k,540,1530,op=o)
    text(d,t,'scene')
SC=[(1.36,2.62,scM),(3.68,4.98,scT),(6.18,7.85,scL),(7.85,10.12,scA),(10.12,12.24,scB),(16.42,19.37,scD),(35.5,37.32,scK)]
def scene(t):
    for a,b,f in SC:
        if a<=t<b:
            q=[np.zeros((H,W,3),np.float32) for _ in range(2)]
            f(q[0],t); f(q[1],t+.5/FPS); mv=float(np.abs(q[0][::8,::8]-q[1][::8,::8]).mean())
            if mv<.35: return q[0]
            n=6 if mv<1.5 else 16 if mv<4 else 44
            acc=np.zeros((H,W,3),np.float32); tmp=q[1]
            for i in range(n): f(tmp,t+(i/n)*.55/FPS); acc+=tmp
            return acc/n
# ---------- camera on the speaker ----------
def cam(t):
    """zoom + slow push; snap zoom-out hook as in reference 1"""
    z=1.20+.42*(1-eo(t/.62,4)) if t<3.68 else 0
    if t<1.36: return z+.05*t
    if t<3.68: return 1.36+.05*(t-2.62)+.14*(1-eo((t-2.62)/.35,3))
    for a,b,z0,z1 in [(3.68,7.85,1.16,1.20),(12.24,16.42,1.16,1.20),(19.37,23.68,1.16,1.19),(23.68,27.05,1.24,1.28),(27.05,30.82,1.18,1.23),(30.82,34.33,1.16,1.19),(34.33,35.5,1.26,1.30),(37.32,38.7,1.28,1.33),(38.7,99,1.18,1.25)]:
        if a<=t<b:
            p=sum(h*eo((t-c)/.10,2)*np.exp(-max(0,t-c-.10)/.22) for c,h in((5.36,.07),(12.98,.07),(13.66,.06),(14.8,.07)) if t>c)
            q=.16*(1-eo((t-4.98)/.35,3)) if 4.98<=t<6.2 else 0
            return lerp(z0,z1,cl((t-a)/min(b-a,4.5)))+.10*(1-eo((t-a)/.4,3))+p+q
    return 1.12
VIG=(np.clip(.50-.22*np.clip(((xx-540)/700)**2+((yy-820)/1150)**2,0,1.2),.2,1))[...,None]
def clut(t,i,n):
    pass
def behind(d,t):
    """real product UI floating behind the head"""
    def panel(k,a,b,w,y,ry=6,x=540):
        if a-.02<=t<b:
            i=eo((t-a)/.5,4); o=cl((b-t)/.12)
            plane(d,A(k),w,x,lerp(y+260,y,i)-(t-a)*5,lerp(-200,0,i)+(1-o)*-80,lerp(-28,-3,i),lerp(ry*3,ry*.5,i),0,op=cl((t-a)/.12)*o,blur=(1-o)*8)
    if t<1.36:
        for k,a,w,y,ry in(('prC',.22,1020,560,8),('prT',.42,800,255,-7)):
            i=eo((t-a)/.5,4)
            if t>a: plane(d,A(k),w+30*t,540,lerp(y+420,y,i),lerp(-300,0,i),lerp(-40,-3,i),lerp(ry*3,ry*.5,i),0,op=cl((t-a)/.1))
    if 4.98<=t<6.18:      # light burst behind the head on "Teacher Login"
        g=eo((t-4.98)/.35,3)*(.55+.45*np.exp(-max(0,t-5.36)/.3)); q=np.exp(-(((xx-540)/520)**2+((yy-700)/430)**2)*1.5)[...,None]
        d+=np.float32([30,190,150])*q*g*.62
    if 12.3<=t<13.66:
        for i in range(4):
            a=12.32+.13*i; k=eo((t-a)/.42,4); o=cl((13.66-t)/.12)
            if t>a: plane(d,A(f'ro{i}'),960,lerp(540+(700 if i%2 else -700),540,k),150+i*142-(t-12.3)*5,0,0,lerp(30 if i%2 else -30,0,k),lerp(6,0,k),op=o)
    panel('stand',13.66,14.76,980,430,-6); panel('syl',14.76,16.42,1090,430,6)
    # clutter: every module at once, blown away on the strike
    if 19.6<=t<23.0:
        P=[(250,240,-9),(800,215,7),(560,400,-3),(170,520,8),(905,500,-8),(330,690,-5),(850,760,5),(140,860,-7)]
        for i,(x,y,r) in enumerate(P):
            a=20.55+i*.10; k=back((t-a)/.42) if t>a else 0
            if t<=a: continue
            g=eo((t-22.36-.02*i)/.42,2) if t>22.36+.02*i else 0
            dx=(x-540)*1.6*g; dy=(y-700)*1.2*g-200*g
            plane(d,A(f'mod{i}'),470*lerp(.6,1,k),x+dx,y+dy+np.sin(t*1.5+i)*5,-400*g,0,0,r+r*3*g,op=cl((t-a)/.1)*(1-g),blur=g*14)
    panel('q1',24.85,26.98,960,430,5)
def front_ui(d,t):
    if 5.30<=t<6.18:
        k=back((t-5.30)/.36,1.3); hit=1-.06*np.exp(-((t-5.80)/.05)**2)
        if t>5.80:
            for dl in(0,.09):
                q=cl((t-5.80-dl)/.36); R=q*330
                if 0<q<1: cv2.ellipse(d,(690,1452),(int(R),int(R*.62)),0,0,360,(69*(1-q)+255*q*0+0,255*(1-q)+90*q,219*(1-q)+70*q),max(1,int(11*(1-q))),cv2.LINE_AA)
        plane(d,A('tile'),800*hit*lerp(.7,1,k),540,1440+(1-k)*90,op=cl((t-5.30)/.1)); c=eo((t-5.40)/.38,3)
        if t>5.40: plane(d,A('ui_cursor'),190*(1-.16*np.exp(-((t-5.80)/.05)**2)),lerp(1130,742,c),lerp(1860,1520,c))
    a=29.3
    if a<=t<30.8:
        k=back((t-a)/.38,1.1); o=cl((30.8-t)/.1)
        T=A('ui_pillbad'); w=920*lerp(.86,1,k); plane(d,T,w,540,1505+(1-k)*40,op=cl((t-a)/.12)*o)
    if 39.5<=t<40.9:
        k=eo((t-39.5)/.45,4); o=cl((40.9-t)/.12); pr=1-.05*np.exp(-((t-40.05)/.06)**2)
        plane(d,A('ui_comment'),980*pr,540,lerp(1900,1615,k),op=cl((t-39.5)/.1)*o)
    if t>=40.95:
        k=back((t-40.95)/.42,1.1); plane(d,A('ui_site'),780*lerp(.85,1,k),540,1655+(1-k)*40,op=cl((t-40.95)/.12)*(1 if t<41.76 else 1))
def strike(d,t):
    """red strike through Complexity, drawn on like reference 1"""
    k=eo((t-22.30)/.32,3)
    if 22.30<t<23.62:
        x0,y0,x1,y1=90,1425,990,1475; X=x0+(x1-x0)*k;Y=y0+(y1-y0)*k; o=cl((23.62-t)/.1)
        m=np.zeros((H,W),np.uint8); s=16
        cv2.line(m,(x0*s,y0*s),(int(X*s),int(Y*s)),255,13,cv2.LINE_AA,4); a=m[1380:1520,:,None].astype(np.float32)/255*o
        r=d[1380:1520]; r*=1-a; r+=np.float32([48,40,236])*a
SH=None
def speaker(fr,al,t):
    z=cam(t); s=1.5*z; ax,ay=517+18,1920.
    tx=540-ax*z + (0); M=np.float32([[s,0,tx+(z-1)*0],[0,s,ay-ay*z]])
    tx=cl(M[0,2],W-W*z,0); M[0,2]=tx
    # decontaminate the edge: solve foreground out of the old pink wall, then recomposite
    al=np.clip((al.astype(np.float32)/255-.14)/.78,0,1); al=cv2.GaussianBlur(al,(0,0),.7)[...,None]
    I=fr.astype(np.float32); w0=(1-al)**3+1e-4; w0[al>.03]*=.02
    B=cv2.GaussianBlur(I*w0,(0,0),9)/cv2.GaussianBlur(w0,(0,0),9)[...,None]
    q=np.clip(al/.08,0,1); q=cv2.dilate(q,np.ones((7,7),np.uint8))[...,None]; bgE=I*(1-q)+B*q
    fp=np.clip(I-(1-al)*bgE,0,255)
    f=cv2.warpAffine(fr,M,(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    a=np.clip(cv2.warpAffine(al,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),0,1)[...,None]
    fp=cv2.warpAffine(fp,M,(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE); bgE=cv2.warpAffine(bgE,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    # detail only: zero-mean luma sharpening, colour untouched
    y=f@np.float32([.0722,.7152,.2126]); dt=np.clip(y-cv2.GaussianBlur(y,(0,0),1.6),-14,14)*.55; fp+=dt[...,None]*a*a
    b=bgE*VIG              # only the wall gets darker
    layer=b; behind(layer,t); text(layer,t,'back')
    b=layer*(1-a)+fp
    pad(b,t); front_ui(b,t); text(b,t,'front'); strike(b,t)
    return b
def flash(d,t):
    """reference 1 transition: striped light flash"""
    x=min(abs(t-30.82),abs(t-4.98))
    if x<.13:
        k=(1-x/.13); s=((xx.astype(np.int32)//9)%2==0).astype(np.float32)[...,None]
        d+= (255-d)*s*k*.72; d+=(255-d)*k*.12
def trans(d,t):
    """2-3 frame blur-shake on hard changes, as in reference 1"""
    for c in (1.36,2.62,3.68,4.98,7.85,12.24,16.42,19.37,23.68,27.05,35.5,37.32,38.7):
        x=t-c
        if -.05<=x<.10:
            k=1-abs(x-.0)/.10 if x>=0 else 1-abs(x)/.07
            n=max(3,int(38*k))|1; ker=np.zeros((n,n),np.float32); ker[(slice(None),n//2) if c not in(1.36,2.62,4.98) else (n//2,slice(None))]=1./n
            if k>.05: return cv2.filter2D(d,-1,ker,borderType=cv2.BORDER_REFLECT)
    return d
def render(fr,al,t):
    CUR[:]=[fr,al,t]
    d=scene(t)
    if d is None: d=speaker(fr,al,t)
    flash(d,t); d=trans(d,t)
    return np.clip(d+.5,0,255).astype(np.uint8)
def reader(a,n):
    v=subprocess.Popen(['ffmpeg','-v','error','-i','raw/raw.mp4','-vf',f"select='between(n,{a},{a+n-1})',scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int+lanczos,format=bgr24",'-vsync','0','-f','rawvideo','-'],stdout=subprocess.PIPE)
    m=subprocess.Popen(['ffmpeg','-v','error','-i','matte/m.mkv','-vf',f"select='between(n,{a},{a+n-1})'",'-vsync','0','-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE)
    for _ in range(n):
        b=v.stdout.read(720*1280*3); g=m.stdout.read(720*1280)
        if len(g)<720*1280: break
        yield np.frombuffer(b,np.uint8).reshape(1280,720,3),np.frombuffer(g,np.uint8).reshape(1280,720)
    v.stdout.close();m.stdout.close();v.kill();m.kill()
if __name__=='__main__':
    if sys.argv[1]=='still':
        for T in sys.argv[2:]:
            i=round(float(T)*FPS)
            for fr,al in reader(i,1): cv2.imwrite(f'out/s_{float(T):06.2f}.png',render(fr,al,i/FPS))
    else:
        a,b,o=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
        e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','8','-threads','1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',o],stdin=subprocess.PIPE)
        for k,(fr,al) in enumerate(reader(a,b-a)): e.stdin.write(render(fr,al,(a+k)/FPS).tobytes())
        e.stdin.close();e.wait()
