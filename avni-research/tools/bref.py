import sys, time, resource, numpy as np, onnxruntime as ort
from PIL import Image
from rembg import new_session, remove
so=ort.SessionOptions(); so.enable_cpu_mem_arena=False; so.intra_op_num_threads=4
s=new_session("birefnet-portrait", sess_opts=so)
print("loaded", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,"GB",flush=True)
for f in sys.argv[1:]:
    t=time.time(); m=remove(Image.open(f),session=s,only_mask=True); m.save(f.replace("f_","mb_"))
    print(f, round(time.time()-t,2),"s", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,"GB",flush=True)
