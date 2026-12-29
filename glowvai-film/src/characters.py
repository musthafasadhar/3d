# Builds the paper-cut characters: enlarged head layer + body layer, from the founder photo cutouts (assets/raw/*.png)
import numpy as np, cv2, json
R=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../assets/'; rd=lambda p:cv2.imread(R+p,-1).astype(np.float32)
def poly(shape,pts,f=1.6):
    m=np.zeros(shape[:2],np.uint8); cv2.fillPoly(m,[np.array(pts,np.int32)],255,cv2.LINE_AA); return cv2.GaussianBlur(m,(0,0),f).astype(np.float32)/255
def over(dst,src,x,y,sc=1,shadow=None):
    src=src.copy(); src[...,:3]*=src[...,3:]/255
    s=cv2.resize(src,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA if sc<1 else cv2.INTER_CUBIC); s=np.clip(s,0,255); x,y=int(round(x)),int(round(y))
    X0,Y0=max(0,x),max(0,y); X1,Y1=min(dst.shape[1],x+s.shape[1]),min(dst.shape[0],y+s.shape[0]); s=s[Y0-y:Y1-y,X0-x:X1-x]; a=s[...,3:]/255
    d=dst[Y0:Y1,X0:X1]
    if shadow:
        r,dy,o=shadow; sh=cv2.GaussianBlur(np.roll(a[...,0],dy,0),(0,0),r)*o; d[...,:3]*=(1-sh)[...,None]
    d[...,:3]=s[...,:3]+d[...,:3]*(1-a); d[...,3:]=(a+d[...,3:]/255*(1-a))*255
def save(n,im):
    im=im.copy(); a=np.maximum(im[...,3:]/255,1e-4); im[...,:3]=np.clip(im[...,:3]/a,0,255); cv2.imwrite(R+'cut/'+n+'.png',im.astype(np.uint8))
def crisp(im): a=im[...,3]/255; im[...,3]=np.clip((a-.12)/.76,0,1)*255; return im
HEAD={'sardhar':[(340,110),(700,110),(700,432),(640,434),(632,452),(626,480),(606,505),(576,520),(540,525),(505,516),(480,497),(462,472),(450,448),(425,454),(340,440)],
 'rahimath':[(330,0),(800,0),(800,175),(745,232),(716,252),(702,292),(676,326),(655,350),(643,374),(613,393),(585,390),(558,377),(528,357),(502,331),(480,300),(462,284),(450,304),(436,300),(380,262),(380,170)],
 'satvik':[(330,0),(770,0),(770,300),(705,404),(674,404),(657,440),(641,470),(613,500),(580,516),(540,523),(500,521),(462,506),(430,490),(402,472),(377,432),(338,384),(334,240)]}
# pivot = where the chin meets the neck; big = head enlargement
CFG={'sardhar':dict(piv=(538,505),big=1.42,W=1100,oy=330),'rahimath':dict(piv=(600,372),big=1.36,W=1240,oy=420),'satvik':dict(piv=(535,505),big=1.18,W=1200,oy=260)}
meta={}
for n,c in CFG.items():
    im=crisp(rd('raw/%s.png'%n)); h,w=im.shape[:2]
    if n=='satvik':
        yy,xx=np.mgrid[:h,:w]; im[...,3]*=np.clip((505-np.hypot(xx-512,yy-512))/2,0,1)
    m=poly(im.shape,HEAD[n]); head=im.copy(); head[...,3]*=m
    pad=140; head=cv2.copyMakeBorder(head,pad,0,0,0,cv2.BORDER_CONSTANT,value=(0,0,0,0)); px,py=c['piv'][0],c['piv'][1]+pad
    if n=='rahimath':   # the photo crops the top of the cap: finish the crown in the cap's own cloth colour
        base=im[6:60,470:545,:3].reshape(-1,3).mean(0); yy,xx=np.mgrid[:pad+14,:w].astype(np.float32); cx=(452+712)/2; rx=130.
        e=np.sqrt(((xx-cx)/rx)**2+((yy-(pad+12))/78.)**2); a=np.clip((1-e)*60,0,1); sh=1.06-.30*np.abs((xx-cx+30)/rx)**2.2-.16*np.clip(1-(yy-60)/80,0,1)
        rng=np.random.default_rng(0); weave=cv2.GaussianBlur(rng.normal(size=xx.shape).astype(np.float32),(0,0),1.1)*7+cv2.GaussianBlur(rng.normal(size=xx.shape).astype(np.float32),(0,0),14)*60
        seam=1-.16*np.exp(-((xx-cx-18*np.sin((pad-yy)/60))/2.0)**2); col=(base[None,None]*(sh*seam)[...,None]+weave[...,None]).clip(0,255)
        t=head[:pad+14]; keep=t[...,3:]/255*np.clip((yy-pad)/13,0,1)[...,None]; t[...,:3]=t[...,:3]*keep+col*(1-keep); t[...,3]=np.maximum(t[...,3]*(yy>=pad),a*255)
        cv2.ellipse(head,(int(cx),pad-64),(13,6),0,0,360,(float(base[0]*.8),float(base[1]*.8),float(base[2]*.8),255),-1,cv2.LINE_AA)
    body=im.copy(); cut=poly(im.shape,[(x,min(y,c['piv'][1]-34)) if y>50 else (x,y) for x,y in HEAD[n]],3); body[...,3]*=1-cut
    if n=='rahimath': body[:300,:470,3]*=0; body[:270,:,3]*=0
    if n=='sardhar': body[:470,:,3]*=0
    if n=='satvik': body[:470,:,3]*=0
    W,ox,oy=c['W'],0,c['oy']; H=oy+3300; B=np.zeros((H,W,4),np.float32); ox=W/2-{'sardhar':520,'rahimath':560,'satvik':540}[n]
    legs=rd('sets/legs_%s.png'%('casual' if n=='rahimath' else 'suit'))
    ys,xs=np.where(legs[...,3]>128); lx0,lx1,ly1=xs.min(),xs.max(),ys.max()
    if n=='satvik':
        # the photo is a head-and-chest crop: finish the black suit below the chest with the same cloth
        k=1.30; sb=crisp(rd('raw/sardhar.png')); sh=sb.shape[0]; sx,sy=W/2-520*k-78,oy+640-560*k
        yy2,xx2=np.mgrid[:sh,:sb.shape[1]]; inner=sb.copy(); inner[:480,:,3]=0; gy=inner[...,:3].mean(2,keepdims=True); inner[...,:3]=gy+(inner[...,:3]-gy)*np.where(gy>120,.15,.35); inner[...,:3]*=np.where(gy>120,1,.82); inner[...,:3]*=np.array([.965,.955,.985])
        ed=np.clip((yy2-560-np.clip(xx2-560,0,400)*.35)/40,0,1); inner[...,3]*=np.where((xx2>640)|(xx2<430),ed,1)
        lk=.965*k; y0=ys.min()+36; ty=sy+(sh-64-y0*.965)*k; L=legs.copy(); L[:y0,:,3]=0; over(B,L,sx+519*k-legs.shape[1]*lk/2,ty,lk)
        fade=np.ones(sh,np.float32); fade[-64:]=np.linspace(1,0,64)**.8; inner[...,3]*=fade[:,None]; over(B,inner,sx,sy,k)
        cx,y1,y2=W/2-112,oy+930,oy+1440; T=np.zeros_like(B); Y,X=np.mgrid[:H,:W]; hw=np.interp(Y,[y1,y2-70,y2],[50,60,0]); c0=cx-20*(Y-y1)/(y2-y1); m=np.clip(hw-abs(X-c0)+1,0,1)*(Y>=y1)*(Y<=y2)*np.clip((np.interp(Y,[y1,y2+60],[536,498])-X)/2,0,1)
        st=((X+Y*.62)%92<5)*14.; T[...,:3]=(20+16*np.exp(-((X-c0+22)/20.)**2)+st)[...,None]; T[...,3]=m*255; over(B,T,0,0,1,shadow=(12,8,.5))
        yb,xb=np.mgrid[:h,:w]; d=505-np.hypot(xb-512,yb-512); b=im.copy(); b[:470,:,3]=0; b[...,3]*=np.clip(d/46,0,1)*np.clip((xb-60)/60,0,1); b[...,3]*=1-np.clip((xb-872)/24,0,1)*np.clip((yb-690)/30,0,1); b[...,3]*=1-np.clip((186-xb)/20,0,1)*np.clip((yb-740)/30,0,1)
        F=np.zeros_like(B); F[...,:3]=(26,24,25); F[...,3]=poly(B.shape,[(x,y+oy) for x,y in [(871, 632), (961, 642), (987, 674), (1002, 732), (995, 793), (1000, 858), (1004, 914), (903, 914)]],2)*255; over(B,F,0,0)
        over(B,b,ox,oy); foot=ty+ly1*lk
    else:
        k,rim,ov={'sardhar':(.965,36,64),'rahimath':(1.10,34,70)}[n]; y0=ys.min()+rim; ty=h-ov-y0*k; lw=legs.shape[1]*k; cx={'sardhar':ox+519,'rahimath':ox+584}[n]
        L=legs.copy(); L[:y0,:,3]=0
        ref=body[h-90:h-20]; q=ref[...,3]>250; tgt=ref[...,:3][q]; lr=L[y0:y0+80]; lq=lr[...,3]>250; src_=lr[...,:3][lq]
        gain=np.clip((tgt.mean(0)+1)/(src_.mean(0)+1),.7,2.6); L[...,:3]=np.where((np.arange(L.shape[0])<L.shape[0]-190)[:,None,None],L[...,:3]*gain,L[...,:3]) if 0 else L[...,:3]*(1+(gain-1)*np.clip((975-np.arange(L.shape[0]))/40,0,1)[:,None,None])
        rng=np.random.default_rng(2); tex=cv2.GaussianBlur(rng.normal(size=L.shape[:2]).astype(np.float32),(0,0),.9)*5; L[...,:3]=np.clip(L[...,:3]+tex[...,None],0,255)
        over(B,L,cx-lw/2,oy+ty,k); b=body.copy(); fade=np.ones(h,np.float32); fade[-ov:]=np.linspace(1,0,ov)**.8; b[...,3]*=fade[:,None]; over(B,b,ox,oy); foot=oy+ty+ly1*k
    # contact shadow of the big head on the body
    nh=head.copy(); nh[...,:3]*=0; hs=np.zeros((H,W),np.float32); T=np.float32([[c['big'],0,ox+c['piv'][0]-px*c['big']],[0,c['big'],oy+c['piv'][1]-py*c['big']+26]])
    hs=cv2.GaussianBlur(cv2.warpAffine(head[...,3]/255,T,(W,H)),(0,0),20); B[...,:3]*=(1-.55*hs)[...,None]
    B=B[:int(foot)+14]; save(n+'_body',B)
    hh=head.copy(); hh[...,:3]*=hh[...,3:]/255; hh=cv2.resize(hh,None,fx=c['big'],fy=c['big'],interpolation=cv2.INTER_CUBIC).clip(0,255)
    bl=cv2.GaussianBlur(hh,(0,0),1.4); hh[...,:3]=np.clip(hh[...,:3]+(hh[...,:3]-bl[...,:3])*.5,0,hh[...,3:]); ys,xs=np.where(hh[...,3]>20); x0,x1,y0,y1=xs.min()-6,xs.max()+7,max(0,ys.min()-6),ys.max()+7
    x0=max(0,x0); save(n+'_head',hh[y0:y1,x0:x1])
    meta[n]=dict(W=W,H=B.shape[0],hx=float(ox+c['piv'][0]-px*c['big']+x0),hy=float(oy+c['piv'][1]-py*c['big']+y0),px=float(px*c['big']-x0),py=float(py*c['big']-y0),hw=int(x1-x0),hh=int(y1-y0),foot=float(foot))
json.dump(meta,open(R+'cut/meta.json','w'),indent=1)
V=np.full((2900,3700,4),255,np.float32); V[...,:3]=(200,150,90); x=0
for n in meta:
    q=meta[n]; over(V,rd('cut/%s_body.png'%n),x,2850-q['H']); over(V,rd('cut/%s_head.png'%n),x+q['hx'],2850-q['H']+q['hy']); x+=1220
cv2.imwrite('/tmp/chars.png',cv2.resize(V[...,:3],None,fx=.4,fy=.4,interpolation=cv2.INTER_AREA))
