import numpy as np, subprocess, mediapipe as mp, json, cv2, sys
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision
opts=vision.ImageSegmenterOptions(base_options=mpt.BaseOptions(model_asset_path='models/selfie_multiclass.tflite'), running_mode=vision.RunningMode.VIDEO, output_category_mask=False, output_confidence_masks=True)
seg=vision.ImageSegmenter.create_from_options(opts)
W,H=1080,1920
p=subprocess.Popen(['ffmpeg','-v','error','-i','sdr.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
out=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','gray','-s','540x960','-r','30','-i','-','-c:v','libx264','-crf','8','-pix_fmt','yuv420p','mask.mp4'],stdin=subprocess.PIPE)
faces=[]; i=0
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    fr=np.frombuffer(b,np.uint8).reshape(H,W,3)
    small=np.ascontiguousarray(cv2.resize(fr,(540,960),interpolation=cv2.INTER_AREA))
    r=seg.segment_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=small), int(i*1000/30))
    cm=[np.squeeze(m.numpy_view()) for m in r.confidence_masks]
    person=1-cm[0]
    face=cm[3]
    m=(np.clip(person,0,1)*255).astype(np.uint8)
    out.stdin.write(m.tobytes())
    ys,xs=np.nonzero(face>0.5)
    faces.append([float(xs.mean()*2),float(ys.mean()*2),float(ys.min()*2),float(ys.max()*2)] if len(xs)>50 else None)
    i+=1
    if i%200==0: print(i,faces[-1],flush=True)
out.stdin.close(); out.wait()
json.dump(faces,open('faces.json','w'))
print('done',i)
