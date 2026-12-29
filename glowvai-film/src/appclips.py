# resample recorded app screens to 30 fps: appclips.py <recordings dir>
import json,glob,shutil,os,sys,bisect
S=sys.argv[1]; O=os.path.dirname(os.path.abspath(__file__))+'/../assets/app/'
C={'splash':(.15,3.3),'scan':(.3,8.6),'report':(.4,5),'cart':(.6,1.2),'placed':(.35,2.9),'ride':(.5,5.4),'delivered':(.4,1.2)}
M={}
for n,(a,b) in C.items():
    f=sorted(glob.glob(f'{S}/{n}/*.jpg')); t=json.load(open(f'{S}/{n}/t.json')); shutil.rmtree(O+n,ignore_errors=True); os.makedirs(O+n); k=int((b-a)*30)
    for i in range(k): shutil.copy(f[max(0,bisect.bisect_right(t,a+i/30)-1)],f'{O}{n}/{i:03d}.jpg')
    M[n]=k
open(O+'../../src/clips.js','w').write('const CLIPS='+json.dumps(M)+';\n'); print(M)
