# Studio plate compositor: person (+ real table, neutralised) over a seamless warm-grey backdrop.
# Face/body pixels are passed through untouched; only edge pixels use RVM's decontaminated foreground.
import sys, os, numpy as np
from PIL import Image, ImageFilter
src, mdir, out, frames = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
os.makedirs(out, exist_ok=True)
W, H = 1080, 1920
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
# --- seamless backdrop (sampled from reference: ~ (217,206,204) walls, lighter sweep near floor)
base = np.array([214, 203, 201], np.float32)
glow = np.exp(-(((xx - 560) / 620) ** 2 + ((yy - 760) / 820) ** 2))           # soft key light behind subject
vign = np.clip(1 - 0.10 * ((((xx - 540) / 760) ** 2 + ((yy - 900) / 1250) ** 2)), 0, 1)
sweep = np.clip((yy - 1250) / 670, 0, 1) ** 1.5                                  # floor sweep gets lighter
bg = base[None, None] * (0.965 + 0.075 * glow[..., None]) * vign[..., None]
bg = bg + (np.array([234, 226, 225], np.float32) - bg) * (sweep[..., None] * 0.55)
rng = np.random.default_rng(3); bg += rng.normal(0, 0.9, bg.shape).astype(np.float32)  # anti-banding dither
BG = np.clip(bg, 0, 255)

import glob
DESKS = []
for p_ in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'desk', 'desk_*.png'))):
    a_, b_ = [int(v) for v in os.path.basename(p_)[5:-4].split('_')]
    dk_ = np.asarray(Image.open(p_), np.float32) / 255
    has = dk_ > 0.5; Hh, Ww = dk_.shape
    top = np.where(has.any(0), has.argmax(0), -1).astype(np.float32)
    cols = np.nonzero(top >= 0)[0]; l, r = cols.min(), cols.max()
    top[:l] = top[l] + 40; top[r + 1:] = top[r] + 40            # beside the desk: allow elbows a little
    bel = np.clip((np.arange(Hh)[:, None] - (top[None, :] + 14)) / 10, 0, 1).astype(np.float32)
    DESKS.append((a_, b_, dk_, bel))
def smooth(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

for f in [int(v) for v in open(frames).read().split()]:
    o = np.asarray(Image.open(f'{src}/{f:05d}.jpg').convert('RGB'), np.float32)
    al = np.asarray(Image.open(f'{mdir}/pha/{f:05d}.png'), np.float32) / 255
    fg = np.asarray(Image.open(f'{mdir}/fgr/{f:05d}.png').convert('RGB'), np.float32)
    w = smooth(al, 0.88, 0.99)[..., None]
    col = o * w + fg * (1 - w)                       # interior = original pixels, edges = decontaminated
    # --- keep the real desk; mute its red slightly (max 40%), drop cyan wall spill in the desk zone
    hsv = np.asarray(Image.fromarray(o.astype(np.uint8)).convert('HSV'), np.float32)
    h = hsv[..., 0] * 360 / 255; s = hsv[..., 1] / 255
    hd = np.minimum(np.abs(h - 2), 360 - np.abs(h - 2))
    zone = smooth(yy, 1420, 1520)
    red_w = (smooth(s, 0.70, 0.86) * (1 - smooth(hd, 7, 13)) * zone * 0.40)[..., None]
    lum = (0.2126 * col[..., 0] + 0.7152 * col[..., 1] + 0.0722 * col[..., 2])[..., None]
    col = col * (1 - red_w) + (col * 0.55 + lum * 0.45) * red_w
    cy = smooth(s, 0.22, 0.40) * (1 - smooth(np.minimum(np.abs(h - 182), 360 - np.abs(h - 182)), 22, 40)) * zone
    al = np.clip((al - 0.20) / 0.74, 0, 1)                     # choke: no light halo on edges
    edge = (smooth(al, 0.02, 0.5) * (1 - smooth(al, 0.6, 0.98)))[..., None]
    col = col * (1 - 0.10 * edge)                              # tame the pink rim-light bloom on the outline
    d = [d for d in DESKS if d[0] <= f <= d[1]][0]; dk, below = d[2], d[3]
    al = np.maximum(al * (1 - below * (1 - dk)), dk)          # under the desk line: only the clean desk shape
    wall = smooth(s, 0.10, 0.22) * smooth(h, 140, 165) * (1 - smooth(h, 300, 325))  # cyan..lavender wall hues
    al = al * (1 - wall * below)
    col = col * np.array([0.988, 1.012, 1.0], np.float32)          # tiny magenta neutralisation to sit in the grey studio
    # --- soft cast shadow on the backdrop (from matte), then composite
    sh = Image.fromarray((al * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(38))
    sh = np.asarray(sh, np.float32) / 255
    sh = np.roll(sh, (26, 34), (0, 1)); sh[:26] = 0; sh[:, :34] = 0
    bgf = BG * (1 - 0.20 * sh[..., None])
    a3 = al[..., None]
    comp = col * a3 + bgf * (1 - a3)
    Image.fromarray(np.clip(comp + .5, 0, 255).astype(np.uint8)).save(f'{out}/{f:05d}.jpg', quality=97, subsampling=0)
