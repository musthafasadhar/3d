import numpy as np, cv2, json
R=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../assets/'; g=np.random.default_rng(5)
def fbm(w,h,s0,o=6,p=.55,sx=1):
    y=np.zeros((h,w),np.float32);a=1
    for k in range(o):
        s=s0/2**k; n=g.random((int(h/s)+3,int(w/(s*sx))+3)).astype(np.float32); y+=a*cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC); a*=p
    return (y-y.min())/(y.max()-y.min())
W,H=1080,1920
# sky: deep blue print with soft paint-like haze
yy=np.linspace(0,1,H,dtype=np.float32)[:,None]; top=np.array([172,110,18.]);bot=np.array([226,178,96.])
c=top*(1-yy[...,None])+bot*yy[...,None]; c=np.repeat(c,W,1); hz=np.clip((fbm(W,H,520,7,.58)-.50)*2.6,0,1)[...,None]*.75; c=c*(1-hz)+np.array([250,240,228.])*hz; c*=(.97+.06*fbm(W,H,3,2))[...,None]; cv2.imwrite(R+'tex/sky.jpg',c.clip(0,255),[1,94])
# blue paper
b=np.array([232,92,8.])*np.ones((H,W,1)); v=1-.42*np.clip(np.hypot(np.linspace(-1,1,W)[None],np.linspace(-1.1,.9,H)[:,None])-.25,0,1); b*=(v*(.92+.16*fbm(W,H,300,5))*(.96+.08*fbm(W,H,4,2)))[...,None]; cv2.imwrite(R+'tex/paper.jpg',b.clip(0,255),[1,94])
# smoke sheets (white w/ alpha, wide for drift)
for i in range(2):
    s=np.clip((fbm(1500,1100,420,7,.55,1.5)-.42)*2.3,0,1)**1.4; e=np.minimum(1,np.linspace(0,4,1100))*np.minimum(1,np.linspace(4,0,1100)); ex=np.minimum(1,np.linspace(0,5,1500))*np.minimum(1,np.linspace(5,0,1500)); s=s*e[:,None]*ex[None]
    cv2.imwrite(R+'tex/smoke%d.png'%i,np.dstack([np.full((1100,1500,3),255,np.uint8),(s*255).astype(np.uint8)]))
# leaf light
L=np.zeros((1300,1000),np.float32)
for _ in range(95):
    p=(int(g.uniform(0,1000)),int(g.uniform(0,1300))); cv2.ellipse(L,p,(int(g.uniform(50,120)),int(g.uniform(14,34))),float(g.normal(-38,22)),0,360,1,-1)
L=1-cv2.GaussianBlur(L,(0,0),11); cv2.imwrite(R+'tex/leaf.png',np.dstack([np.full((1300,1000,3),255,np.uint8),(L*255).astype(np.uint8)]))
# grain (neutral grey, overlay blend) - 6 plates
for i in range(6):
    n=g.normal(size=(960,540)).astype(np.float32); n=cv2.GaussianBlur(n,(0,0),.55)*30+cv2.GaussianBlur(g.normal(size=(960,540)).astype(np.float32),(0,0),1.6)*26
    cv2.imwrite(R+'tex/grain%d.png'%i,(128+n).clip(0,255).astype(np.uint8))
# lighter-weight character plates + blurred shadow plates
m=json.load(open(R+'cut/meta.json')); K=.62
for n in m:
    for p in('body','head'):
        q=cv2.imread(R+'cut/%s_%s.png'%(n,p),-1).astype(np.float32); a=q[...,3:]/255; q[...,:3]*=a; q=cv2.resize(q,None,fx=K,fy=K,interpolation=cv2.INTER_AREA); a=np.maximum(q[...,3:]/255,1e-3); q[...,:3]/=a; cv2.imwrite(R+'cut/%s_%s_s.png'%(n,p),q.clip(0,255).astype(np.uint8))
    b=cv2.imread(R+'cut/%s_body.png'%n,-1)[...,3].astype(np.float32); h=cv2.imread(R+'cut/%s_head.png'%n,-1)[...,3].astype(np.float32); x,y=int(m[n]['hx']),int(m[n]['hy']); b[y:y+h.shape[0],x:x+h.shape[1]]=np.maximum(b[y:y+h.shape[0],x:x+h.shape[1]],h)
    f=cv2.resize(b,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA); f=cv2.copyMakeBorder(f,40,40,40,40,cv2.BORDER_CONSTANT); f1=cv2.GaussianBlur(f,(0,0),3);f2=cv2.GaussianBlur(f,(0,0),14); t=np.linspace(1,0,f.shape[0])[:,None]; f=f2*t+f1*(1-t)
    cv2.imwrite(R+'cut/%s_shadow.png'%n,np.dstack([np.zeros(f.shape+(3,),np.uint8),f.astype(np.uint8)]))
# brand icon: recolour render to the exact brand blue family, add mark
ic=cv2.imread(R+'sets/icon.png',-1).astype(np.float32); l=ic[...,:3].mean(2)/255; hi=np.clip((l-.72)/.28,0,1)[...,None]; base=np.array([255,80,0.])*(.55+.75*np.clip((l-.25)/.45,0,1))[...,None]; ic[...,:3]=(base*(1-hi)+255*hi).clip(0,255)
g_=cv2.imread(R+'markwhite.png',-1).astype(np.float32); k=440/g_.shape[0]; g_=cv2.resize(g_,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); y,x=225,(900-g_.shape[1])//2; a=g_[...,3:]/255
sh=np.zeros((900,900),np.float32); sh[y+12:y+12+g_.shape[0],x:x+g_.shape[1]]=a[...,0]; ic[...,:3]*=(1-.35*cv2.GaussianBlur(sh,(0,0),12))[...,None]; ic[y:y+g_.shape[0],x:x+g_.shape[1],:3]=ic[y:y+g_.shape[0],x:x+g_.shape[1],:3]*(1-a)+255*a; cv2.imwrite(R+'tex/icon.png',ic.clip(0,255).astype(np.uint8))
