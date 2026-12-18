# Decode source (content area only) into a memmap and compute a per-frame person matte with RVM.
import sys, subprocess, numpy as np, cv2, onnxruntime as ort
SRC, OUT = sys.argv[1], sys.argv[2]
W, H, X0, CW = 720, 1280, 88, 544
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', SRC, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                     capture_output=True, check=True).stdout
n = len(raw) // (W * H * 3)
fr = np.frombuffer(raw, np.uint8)[:n * W * H * 3].reshape(n, H, W, 3)
src = np.lib.format.open_memmap(f'{OUT}/src.npy', 'w+', np.uint8, (n, H, CW, 3))
src[:] = fr[:, :, X0:X0 + CW]
del raw, fr
mat = np.lib.format.open_memmap(f'{OUT}/matte.npy', 'w+', np.uint8, (n, H, CW))
m = ort.InferenceSession(sys.argv[3], providers=['CPUExecutionProvider'])
rec = [np.zeros((1, 1, 1, 1), np.float32)] * 4
for i in range(n):
    x = cv2.resize(src[i], (544, 1280)).transpose(2, 0, 1)[None].astype(np.float32) / 255
    _, pha, *rec = m.run(None, {'src': x, 'r1i': rec[0], 'r2i': rec[1], 'r3i': rec[2], 'r4i': rec[3],
                                'downsample_ratio': np.array([0.375], np.float32)})
    mat[i] = (np.clip(pha[0, 0], 0, 1) * 255).astype(np.uint8)
    if i % 100 == 0: print('matte', i, n, flush=True)
src.flush(); mat.flush(); print('frames', n)
