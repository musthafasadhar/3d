# Robust Video Matting over a frame range; writes alpha (png) + decontaminated foreground (png)
import sys, os, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
import torch, numpy as np
from PIL import Image
from model import MattingNetwork

variant, ckpt, src, out, a, b = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]), int(sys.argv[6])
ds = float(sys.argv[7]) if len(sys.argv) > 7 else 0.25
torch.set_num_threads(int(os.environ.get('NT', '4')))
m = MattingNetwork(variant).eval(); m.load_state_dict(torch.load(ckpt, map_location='cpu'))
os.makedirs(out + '/pha', exist_ok=True); os.makedirs(out + '/fgr', exist_ok=True)
rec = [None] * 4
t0 = time.time()
with torch.no_grad():
    for f in range(a, b + 1):
        im = np.asarray(Image.open(f'{src}/{f:05d}.jpg').convert('RGB'), dtype=np.float32) / 255
        x = torch.from_numpy(im).permute(2, 0, 1)[None]
        fgr, pha, *rec = m(x, *rec, downsample_ratio=ds)
        p = (pha[0, 0].clamp(0, 1).numpy() * 255 + .5).astype(np.uint8)
        g = (fgr[0].permute(1, 2, 0).clamp(0, 1).numpy() * 255 + .5).astype(np.uint8)
        Image.fromarray(p).save(f'{out}/pha/{f:05d}.png')
        Image.fromarray(g).save(f'{out}/fgr/{f:05d}.png', compress_level=1)
        if f % 50 == 0 or f == a: print(f, f'{(time.time() - t0) / (f - a + 1):.2f}s/frame', flush=True)
