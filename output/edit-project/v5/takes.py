import cv2, numpy as np, json
S='/tmp/claude-0/-home-user-3d/5ef0e241-f5bc-513c-a240-670e25ce2146/scratchpad'
d=json.load(open(f'{S}/v5/desk.json'))
L=np.array([x[2] for x in d]); T=np.array([x[0] for x in d])
cuts=[0.0]
for i in range(1,len(L)):
    if abs(L[i]-L[i-1])>5 and T[i]-cuts[-1]>0.8: cuts.append(round((T[i]+T[i-1])/2,3))
cuts.append(35.4); cuts=sorted(cuts); cuts.append(66.3)
takes=[(cuts[i],cuts[i+1]) for i in range(len(cuts)-1)]
print(takes)
cap=cv2.VideoCapture(f'{S}/src.mp4'); res=[]
frames={}
i=0
while True:
    ok,f=cap.read()
    if not ok: break
    if i%3==0: frames[i/30]=cv2.resize(f,(540,960),interpolation=cv2.INTER_AREA)
    i+=1
for a,b in takes:
    fs=[v for t,v in frames.items() if a+0.1<=t<b-0.1]
    tops=[]
    for s in fs:
        hsv=cv2.cvtColor(s,cv2.COLOR_BGR2HSV).astype(np.float32)
        h,sa,v=hsv[...,0]*2,hsv[...,1]/255,hsv[...,2]/255
        red=(((h<9)|(h>325))&(sa>0.62)&(v>0.30)).astype(np.uint8); red[:480]=0
        red=cv2.morphologyEx(red,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
        # require a solid red run of 8px below
        run=cv2.filter2D(red.astype(np.float32),-1,np.ones((14,1),np.float32)/14,anchor=(0,0),borderType=cv2.BORDER_CONSTANT)>=0.9
        has=run.any(0); tops.append(np.where(has,np.argmax(run,0),960).astype(np.float32))
    tops=np.array(tops); p=np.percentile(tops,5,axis=0)
    xs=np.arange(540,dtype=np.float32)
    good=(p<955)
    X,Y=xs[good],p[good]; keep=np.ones(len(X),bool)
    # near-horizontal line on the upper envelope: try slopes, pick the one hugging the most points from above
    best=None
    for sl in np.linspace(-0.05,0.05,41):
        b0=np.percentile(Y-sl*X,6)
        r=Y-(sl*X+b0); sc=((r>-1.5)&(r<3)).sum()
        if best is None or sc>best[0]: best=(sc,sl,b0)
    _,sl,b0=best; keep=(Y-(sl*X+b0)>-2)&(Y-(sl*X+b0)<4)
    c=np.array([0.0,*np.polyfit(X[keep],Y[keep],1)]) if keep.sum()>20 else np.array([0.0,sl,b0])
    fit=np.polyval(c,xs)
    med=np.median(np.array(fs[::max(1,len(fs)//15)]),axis=0).astype(np.uint8)
    res.append(dict(a=a,b=b,coef=[float(v) for v in c],p=p.tolist(),n=len(fs)))
    o=med.copy()
    for x in range(540):
        cv2.circle(o,(x,int(fit[x])),1,(255,0,255),-1)
        if p[x]<955: cv2.circle(o,(x,int(p[x])),1,(0,255,255),-1)
    cv2.imwrite(f'{S}/v5/take_{a:05.1f}.jpg',o[600:960])
json.dump(res,open(f'{S}/v5/takes.json','w'))
