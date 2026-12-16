import sys, time, glob, numpy as np
from PIL import Image
from rembg import new_session, remove
for model in sys.argv[1:]:
    s=new_session(model); t=time.time()
    for f in sorted(glob.glob("f_*.png")):
        m=remove(Image.open(f), session=s, only_mask=True); m.save(f.replace("f_",f"m_{model}_"))
    print(model, round((time.time()-t)/4,2),"s/frame", flush=True)
