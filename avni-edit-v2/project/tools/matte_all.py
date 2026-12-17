import sys, glob, numpy as np, onnxruntime as ort
from PIL import Image
S=sys.argv[1]
so=ort.SessionOptions(); so.intra_op_num_threads=2
sess=ort.InferenceSession(S+"/models/modnet.onnx",so,providers=["CPUExecutionProvider"]); name=sess.get_inputs()[0].name
fs=sorted(glob.glob(S+"/frames/*.jpg")); raw=[]
for i,f in enumerate(fs):
    im=Image.open(f).convert("RGB"); x=np.asarray(im.resize((448,768),Image.BILINEAR),dtype=np.float32)/255.
    x=((x-0.5)/0.5).transpose(2,0,1)[None]; m=sess.run(None,{name:x})[0][0,0]; raw.append(np.clip(m,0,1).astype(np.float16))
    if i%100==0: print(i,flush=True)
np.save(S+"/mattes_raw.npy",np.stack(raw))
for i in range(len(raw)):
    a=raw[max(i-1,0)].astype(np.float32); b=raw[i].astype(np.float32); c=raw[min(i+1,len(raw)-1)].astype(np.float32)
    m=0.25*a+0.5*b+0.25*c; m=np.clip((m-0.04)/0.92,0,1)
    Image.fromarray((m*255).astype(np.uint8)).resize((720,1280),Image.BICUBIC).save(S+f"/mattes/{i+1:05d}.png")
print("done",len(raw))
