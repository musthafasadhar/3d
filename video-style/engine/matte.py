import onnxruntime as ort,numpy as np,subprocess
so=ort.SessionOptions();so.intra_op_num_threads=3
s=ort.InferenceSession("work/rvm.onnx",so,providers=["CPUExecutionProvider"])
W,H=720,1280
p=subprocess.Popen("ffmpeg -v error -i raw/raw.mp4 -f rawvideo -pix_fmt rgb24 -".split(),stdout=subprocess.PIPE)
o=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt gray -s {W}x{H} -r 30 -i - -c:v ffv1 matte/m.mkv".split(),stdin=subprocess.PIPE)
r=[np.zeros((1,1,1,1),np.float32)]*4;n=0
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3:break
    x=(np.frombuffer(b,np.uint8).reshape(H,W,3).astype(np.float32)/255).transpose(2,0,1)[None]
    f,a,*r=s.run(None,{"src":x,"r1i":r[0],"r2i":r[1],"r3i":r[2],"r4i":r[3],"downsample_ratio":np.array([0.4],np.float32)})
    o.stdin.write((a[0,0]*255+.5).astype(np.uint8).tobytes());n+=1
    if n%100==0:print(n,flush=True)
o.stdin.close();o.wait();print("done",n)
