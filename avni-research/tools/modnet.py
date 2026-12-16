import sys, time, numpy as np, onnxruntime as ort
from PIL import Image
sess=ort.InferenceSession(sys.argv[1],providers=["CPUExecutionProvider"])
inp=sess.get_inputs()[0]; print(inp.name, inp.shape, [o.name for o in sess.get_outputs()])
for f in sys.argv[2:]:
    t=time.time(); im=Image.open(f).convert("RGB"); W,H=im.size
    h=768; w=int(round(W*h/H/32))*32
    x=np.asarray(im.resize((w,h),Image.BILINEAR),dtype=np.float32)/255.; x=(x-0.5)/0.5; x=x.transpose(2,0,1)[None]
    m=sess.run(None,{inp.name:x})[0][0,0]
    Image.fromarray((np.clip(m,0,1)*255).astype(np.uint8)).resize((W,H),Image.BILINEAR).save(f.replace("f_","mm_"))
    print(f, round(time.time()-t,2),"s")
