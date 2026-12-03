"""Studio look v4: refined + temporally-stable person matte, wall -> clean light seamless,
desk kept real (fitted straight table edge, only the red tamed), laptop untouched geometry."""
import numpy as np, cv2
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
from engine import W, H, D

_seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
    base_options=BaseOptions(model_asset_path=f"{D}/models/selfie_multiclass.tflite"),
    output_confidence_masks=True, output_category_mask=False))

def _person(bgr):
    r = _seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))))
    return 1.0 - r.confidence_masks[0].numpy_view()[..., 0].astype(np.float32)

_rng = np.random.default_rng(11)
_tex = cv2.GaussianBlur(_rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32), (0, 0), 1.2)
_tex = cv2.resize(_tex / _tex.std(), (W, H), interpolation=cv2.INTER_LINEAR)
_yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]; _xx = np.linspace(-1, 1, W, dtype=np.float32)[None, :]

def wall_plate(cx=0.0, cy=0.30):
    """warm off-white seamless with a soft key-light pool, gentle falloff and paper-fine texture"""
    base = np.array([226, 230, 233], np.float32)           # BGR
    r2 = ((_xx - cx) / 1.35) ** 2 + ((_yy - cy) / 0.85) ** 2
    light = 1.03 - 0.13 * np.clip(r2, 0, 1.8) - 0.06 * _yy
    p = base[None, None, :] * light[..., None]
    return p + _tex[..., None] * 1.6

PLATE = wall_plate()

class Studio:
    def __init__(self):
        self.prev = None; self.curve = None

    def reset(self): self.prev = None; self.curve = None

    def _boundary(self, small, ps):
        """per-column row where the coloured wall ends (desk / laptop begin), smooth curve in small coords"""
        hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV).astype(np.float32)
        h, s, v = hsv[..., 0] * 2, hsv[..., 1] / 255, hsv[..., 2] / 255
        wallc = (h > 65) & (h < 215) & (s > 0.22) & (v > 0.38)
        bg = ps < 0.5
        nonwall = (bg & ~wallc).astype(np.float32)
        hh, ww = nonwall.shape
        run = cv2.filter2D(nonwall, -1, np.ones((10, 1), np.float32) / 10, anchor=(0, 0), borderType=cv2.BORDER_CONSTANT) >= 0.8
        run[: int(hh * 0.5)] = False
        has = run.any(0)
        first = np.where(has, np.argmax(run, 0), np.nan).astype(np.float32)
        xs = np.arange(ww, dtype=np.float32)
        good = np.isfinite(first)
        if good.sum() < 20: return None
        X, Y = xs[good], first[good]
        keep = np.ones(len(X), bool)
        for _ in range(4):                       # robust quadratic table edge
            c = np.polyfit(X[keep], Y[keep], 2)
            res = Y - np.polyval(c, X)
            keep = np.abs(res) < max(6.0, 2.5 * np.median(np.abs(res[keep])))
            if keep.sum() < 15: break
        fit = np.polyval(c, xs).astype(np.float32)
        curve = fit.copy()
        # laptop (always lower-left): the desk side may rise above the table edge there
        left = (xs < ww * 0.45) & good
        up = np.where(left, np.minimum(np.nan_to_num(first, nan=1e4), fit), fit)
        pad = np.pad(up, 4, mode="edge")
        up = np.array([np.median(pad[i:i + 9]) for i in range(ww)], np.float32)
        curve = np.minimum(curve, up)
        curve = cv2.GaussianBlur(curve.reshape(1, -1), (0, 0), 2.5).ravel()
        if np.median(curve) < hh * 0.66 or np.ptp(curve) > hh * 0.25: return None   # implausible -> keep last good edge
        return np.clip(curve, hh * 0.64, hh)

    def __call__(self, bgr):
        """returns (graded float32 BGR, wall_matte HxW, person_matte HxW)"""
        p = _person(bgr)
        g = cv2.resize(cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY), (W // 2, H // 2)).astype(np.float32) / 255
        ps2 = cv2.resize(p, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
        pr = cv2.ximgproc.guidedFilter(g, ps2, 6, 1e-3)
        pr = np.clip((pr - 0.12) / 0.76, 0, 1)
        pr = cv2.resize(pr, (W, H), interpolation=cv2.INTER_LINEAR)
        pr[:220] *= np.linspace(0, 1, 220, dtype=np.float32)[:, None] ** 4        # nothing of him lives this high
        # keep only the speaker (drop stray blobs the model calls "person")
        sm = (cv2.resize(pr, (270, 480), interpolation=cv2.INTER_AREA) > 0.4).astype(np.uint8)
        n, lab, stats, _ = cv2.connectedComponentsWithStats(sm)
        if n > 2:
            big = stats[1:, cv2.CC_STAT_AREA].max()
            keep = np.isin(lab, [i for i in range(1, n) if stats[i, cv2.CC_STAT_AREA] >= 0.08 * big]).astype(np.float32)
            keep = cv2.dilate(keep, np.ones((5, 5), np.uint8))
            keep = cv2.resize(cv2.GaussianBlur(keep, (0, 0), 1.5), (W, H), interpolation=cv2.INTER_LINEAR)
            pr = pr * np.clip(keep, 0, 1)
        if self.prev is not None: pr = 0.55 * pr + 0.45 * self.prev
        self.prev = pr
        small = cv2.resize(bgr, (270, 480), interpolation=cv2.INTER_AREA)
        ps = cv2.resize(pr, (270, 480), interpolation=cv2.INTER_AREA)
        cur = self._boundary(small, ps)
        if cur is not None:
            self.curve = cur if self.curve is None else 0.6 * self.curve + 0.4 * cur
        curve = self.curve if self.curve is not None else np.full(270, 480, np.float32)
        edge_y = cv2.resize((curve * 4).reshape(1, -1), (W, 1), interpolation=cv2.INTER_LINEAR)   # px, shape (1,W)
        ys = np.arange(H, dtype=np.float32)[:, None]
        below = np.clip((ys - edge_y + 4) / 8, 0, 1)
        f = bgr.astype(np.float32)
        hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV).astype(np.float32)
        hh, ss, vv = hsv[..., 0] * 2, hsv[..., 1], hsv[..., 2]
        # cyan/green spill (wall + laptop reflections) -> neutral, smooth & global
        cyan = np.clip(1 - np.abs(hh - 155) / 65, 0, 1)
        ss2 = ss * (1 - 0.9 * cyan)
        out = cv2.cvtColor(np.stack([hsv[..., 0], np.clip(ss2, 0, 255), vv], -1).astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
        lum = (0.114 * f[..., 0] + 0.587 * f[..., 1] + 0.299 * f[..., 2])[..., None]
        # desk: red lacquer -> deep warm charcoal (per-pixel colour op, stable, keeps reflections)
        reddish = np.clip(1 - np.minimum(hh, 360 - hh) / 38, 0, 1) + np.clip((hh - 300) / 30, 0, 1)
        reddish = np.clip(reddish, 0, 1) * np.clip((ss - 22) / 45, 0, 1)
        charcoal = (lum * 0.72 + 8) * np.array([0.95, 0.98, 1.02], np.float32)
        k = (reddish * (1 - pr) * np.clip(below + 0.0, 0, 1))[..., None]
        out = out * (1 - k) + charcoal * k
        # red bounce/spill on the underside of hands & forearms (skin keeps its R/G ratio)
        low = np.clip((ys - (edge_y - 220)) / 120, 0, 1)
        Bc, Gc, Rc = out[..., 0], out[..., 1], out[..., 2]
        Rlim = 1.45 * Gc + 14
        spill = np.clip((Rc - Rlim) / 40, 0, 1) * low * pr
        out[..., 2] = Rc - (Rc - np.minimum(Rc, Rlim)) * spill
        # wall replace (only above the boundary) + soft body shadow
        wall = (1 - pr) * (1 - below)
        sh = cv2.GaussianBlur(ps, (0, 0), 10)
        sh = np.pad(sh, ((8, 0), (10, 0)))[:-8 or None, :-10 or None]
        sh = cv2.resize(sh, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
        seam = np.exp(-((ys - edge_y + 3) / 6) ** 2)[..., None]
        plate = PLATE * (1 - 0.16 * sh) * (1 - 0.12 * seam)
        m = wall[..., None]
        out = out * (1 - m) + plate * m
        out = 255 * (np.clip(out, 0, 255) / 255) ** 0.97
        return out, wall, pr
