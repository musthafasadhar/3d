# Clean, static desk mask per camera segment (temporal median of red-desk pixels -> filled, smoothed contour)
import sys, numpy as np, cv2
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
SEGS = [(1, 239), (240, 333), (334, 524), (525, 762), (763, 974), (975, 1257)]
for a, b in SEGS:
    acc = []
    for f in range(a, b + 1, 3):
        hsv = cv2.cvtColor(cv2.imread(f'{src}/{f:05d}.jpg'), cv2.COLOR_BGR2HSV).astype(np.float32)
        h = hsv[..., 0] * 2; s = hsv[..., 1] / 255
        hd = np.minimum(np.abs(h - 4), 360 - np.abs(h - 4))
        m = (s > 0.42) & (hd < 22)
        m[:1380] = False
        acc.append(m)
    med = (np.mean(acc, 0) > 0.5).astype(np.uint8)   # stable desk pixels (hands move, desk doesn't)
    # largest component, close gaps where arms/reflections break the desk, fill holes
    med = cv2.morphologyEx(med, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(med)
    k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); med = (lab == k).astype(np.uint8)
    cnts, _ = cv2.findContours(med, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    fill = np.zeros_like(med); cv2.drawContours(fill, cnts, -1, 1, -1)
    # robust top-edge fit (hands make upward bumps): quadratic, iteratively drop points above the fit
    H, Wd = fill.shape; xs = []; ys = []
    for x in range(Wd):
        col = np.nonzero(fill[:, x])[0]
        if len(col): xs.append(x); ys.append(col.min())
    xs = np.array(xs, float); ys = np.array(ys, float); keep = np.ones(len(xs), bool)
    for it in range(8):
        c = np.polyfit(xs[keep], ys[keep], 2); fit = np.polyval(c, xs)
        keep = ys >= fit - 6
    x0, x1 = int(xs.min()), int(xs.max())
    # side edges: columns near the sides where the desk top is far lower than the fit are the rounded corners
    fill = np.zeros_like(fill)
    for x, y, fy in zip(xs.astype(int), ys, np.polyval(c, xs)):
        fill[int(max(fy, y if y > fy + 40 else fy)):, x] = 1
    sm = cv2.GaussianBlur(fill.astype(np.float32), (0, 0), 9)
    sm = np.clip((sm - 0.5) * 6 + 0.5, 0, 1)            # crisp but anti-aliased edge
    Image.fromarray((sm * 255).astype(np.uint8)).save(f'{out}/desk_{a:05d}_{b:05d}.png')
    print(a, b, int(fill.sum()))
