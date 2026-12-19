import sys,glob,numpy as np,cv2
d=sys.argv[1]; fs=sorted(glob.glob(d+'/*.jpg')); prev=None
print("t   diff  bright sat  hue_dom")
for i,f in enumerate(fs):
    im=cv2.imread(f); hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(float)
    diff=0 if prev is None else np.abs(g-prev).mean(); prev=g
    hue=np.bincount((hsv[...,0][hsv[...,1]>80]//15).ravel(),minlength=12).argmax()*15*2
    if diff>18 or i%12==0: print(f"{i/12:5.2f} {diff:5.1f} {g.mean():5.0f} {hsv[...,1].mean():4.0f} {hue:4d}{'  <CUT' if diff>18 else ''}")
