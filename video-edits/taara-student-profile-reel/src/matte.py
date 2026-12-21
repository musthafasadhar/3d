import numpy as np,cv2,subprocess,onnxruntime as ort,sys,time
k=int(sys.argv[1]); N=1509; a,b=[(0,503),(503,1006),(1006,N)][k]; W,H=720,1280; warm=min(a,25)
so=ort.SessionOptions(); so.intra_op_num_threads=1
s=ort.InferenceSession('models/rvm.onnx',so,providers=['CPUExecutionProvider'])
p=subprocess.Popen(['ffmpeg','-v','error','-i','raw/raw.mp4','-vf',f'select=gte(n\\,{a-warm})','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
rec=[np.zeros((1,1,1,1),np.float32)]*4; dr=np.array([0.4],np.float32); t0=time.time()
for i in range(a-warm,b):
  d=p.stdout.read(W*H*3)
  if len(d)<W*H*3: break
  f=np.frombuffer(d,np.uint8).reshape(H,W,3).astype(np.float32).transpose(2,0,1)[None]/255
  fg,al,*rec=s.run(None,{'src':f,'r1i':rec[0],'r2i':rec[1],'r3i':rec[2],'r4i':rec[3],'downsample_ratio':dr})
  if i>=a: cv2.imwrite(f'raw/m/{i:05d}.png',(np.clip(al[0,0],0,1)*255).round().astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1])
  if (i-a)%100==0: print(k,i,round((i-a+warm+1)/(time.time()-t0),2),flush=True)
print('done',k)
