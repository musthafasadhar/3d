import cv2, numpy as np, sys, json
cap=cv2.VideoCapture(sys.argv[1]); fps=30; out=[]; i=0
while True:
    ok,f=cap.read()
    if not ok: break
    if i%5==0:
        s=cv2.resize(f,(270,480),interpolation=cv2.INTER_AREA)
        hsv=cv2.cvtColor(s,cv2.COLOR_BGR2HSV).astype(np.float32)
        h,sa,v=hsv[...,0]*2,hsv[...,1]/255,hsv[...,2]/255
        red=(((h<20)|(h>325))&(sa>0.45)&(v>0.3)).astype(np.uint8)
        red[:240]=0
        red=cv2.morphologyEx(red,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
        has=red.any(0); top=np.where(has,np.argmax(red,0),-1)
        # median over right-half cols (no laptop)
        q=top[135:]; q=q[q>0]
        ql=top[:60]; ql=ql[ql>0]
        out.append((i/fps, float(np.median(q)) if len(q) else -1, float(np.median(ql)) if len(ql) else -1, float(np.median(top[60:135][top[60:135]>0])) if (top[60:135]>0).any() else -1))
    i+=1
json.dump(out,open(sys.argv[2],'w'))
