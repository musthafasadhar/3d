"""Average motion-blur sub-frames and encode. usage: encode.py <framedir> <out.mp4>"""
import sys,os,subprocess,concurrent.futures as cf
import cv2,numpy as np
d,out=sys.argv[1:3]; N=round(__import__('json').load(open('src/info.json'))['dur']*30); cv2.setNumThreads(1)
def load(i):
    p=f'{d}/f{i:05d}.jpg'
    if os.path.exists(p): im=cv2.imread(p)
    else:
        acc=0; n=12 if os.path.exists(f'{d}/f{i:05d}_4.jpg') else 4
        for k in range(n):
            s=cv2.imread(f'{d}/f{i:05d}_{k}.jpg')
            if s is None: raise SystemExit(f'missing frame {i}')
            acc=acc+(s.astype(np.float32)/255)**2.2      # average in linear light
        im=((acc/n)**(1/2.2)*255+.5).astype(np.uint8)
    assert im.shape==(1920,1080,3),(i,im.shape)
    return im.tobytes()
ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-',
 '-i','audio/final.wav','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','fast','-crf','21',
 '-maxrate','6M','-bufsize','12M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-aac_coder','fast','-aac_tns','0','-aac_pns','0','-aac_is','0','-b:a','320k','-shortest','-movflags','+faststart',out],stdin=subprocess.PIPE)
with cf.ThreadPoolExecutor(3) as ex:
    for s in range(0,N,24):
        for b in ex.map(load,range(s,min(N,s+24))): ff.stdin.write(b)
ff.stdin.close(); sys.exit(ff.wait())
