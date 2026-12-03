"""Studio look v5: ONLY the wall behind the speaker becomes a warm beige seamless.
- desk + laptop + everything on/below the table edge = untouched raw pixels
- table edge is a LOCKED line per camera take (camera is static inside a take) -> zero jitter
- person matte is per-frame (no temporal smoothing on moving parts -> no hand ghosting)
"""
import json, numpy as np, cv2
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
from engine import W, H, D

_seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
    base_options=BaseOptions(model_asset_path=f"{D}/models/selfie_multiclass.tflite"),
    output_confidence_masks=True, output_category_mask=False))

def _person(bgr):
    r = _seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))))
    return 1.0 - r.confidence_masks[0].numpy_view()[..., 0].astype(np.float32)

# ---- per-take table edge (line in 540x960 coords: y = a*x + b)
TAKES = []
for r in json.load(open(f"{D}/v5/takes.json")):
    a, b = r["coef"][1], r["coef"][2]
    if abs(r["a"] - 57.75) < 0.1: a, b = 0.0, 700.5
    TAKES.append((r["a"], r["b"], a, b))

def take_of(ts):
    for t0, t1, a, b in TAKES:
        if t0 - 1e-3 <= ts < t1: return t0, a, b
    return TAKES[-1][0], TAKES[-1][2], TAKES[-1][3]

def edge_line(ts, b=None):
    _, a, b0 = take_of(ts)
    xs = np.arange(W, dtype=np.float32) / 2
    return ((a * xs + (b0 if b is None else b)) * 2).reshape(1, W)          # full-res px

_X540 = np.arange(540, dtype=np.float32)
def measure_offset(bgr, a, b0):
    """desk top in this frame: upper envelope of the strict-red run tops, slope fixed to the take's"""
    s = cv2.resize(bgr, (540, 960), interpolation=cv2.INTER_AREA)
    lo, hi = int(max(0, b0 - 90)), int(min(960, b0 + 120))
    hsv = cv2.cvtColor(s[lo:hi], cv2.COLOR_BGR2HSV).astype(np.float32)
    h, sa, v = hsv[..., 0] * 2, hsv[..., 1] / 255, hsv[..., 2] / 255
    red = (((h < 9) | (h > 325)) & (sa > 0.62) & (v > 0.30)).astype(np.float32)
    run = cv2.filter2D(red, -1, np.ones((14, 1), np.float32) / 14, anchor=(0, 0), borderType=cv2.BORDER_CONSTANT) >= 0.9
    has = run.any(0)
    if has.sum() < 40: return None
    top = np.argmax(run, 0).astype(np.float32) + lo
    r = (top - a * _X540)[has]
    return float(np.percentile(r, 4))

# ---- beige plate
_rng = np.random.default_rng(11)
_tex = cv2.GaussianBlur(_rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32), (0, 0), 1.1)
_tex = cv2.resize(_tex / _tex.std(), (W, H), interpolation=cv2.INTER_LINEAR)
_yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]; _xx = np.linspace(-1, 1, W, dtype=np.float32)[None, :]
BEIGE = np.array([196, 222, 238], np.float32)      # BGR  (warm beige ~ #EEDEC4)

def wall_plate(cx=0.05, cy=0.30):
    r2 = ((_xx - cx) / 1.25) ** 2 + ((_yy - cy) / 0.80) ** 2
    light = 1.045 - 0.15 * np.clip(r2, 0, 1.8) - 0.05 * _yy
    p = BEIGE[None, None, :] * light[..., None]
    # warmer in the falloff, a touch cooler/brighter in the key-light pool
    p[..., 0] -= 8 * np.clip(r2, 0, 1.5)
    return p + _tex[..., None] * 1.5

PLATE = wall_plate()
_ys = np.arange(H, dtype=np.float32)[:, None]

class Studio:
    def __init__(self):
        self.prev = None; self.prev_g = None; self.off = None; self.take = None

    def reset(self): self.prev = None; self.prev_g = None

    def edge(self, bgr, ts):
        t0, a, b0 = take_of(ts)
        if self.take != t0: self.take, self.off = t0, None
        m = measure_offset(bgr, a, b0)
        if m is not None and abs(m - b0) < 45:
            self.off = m if self.off is None else (0.75 * self.off + 0.25 * m if abs(m - self.off) < 6 else 0.5 * self.off + 0.5 * m)
        return edge_line(ts, self.off if self.off is not None else b0)

    def __call__(self, bgr, ts):
        """returns (out float32 BGR, wall matte HxW, person matte HxW)"""
        p = _person(bgr)
        half = cv2.resize(bgr, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
        guide = half.astype(np.float32) / 255
        ps2 = cv2.resize(p, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
        pr = cv2.ximgproc.guidedFilter(guide, ps2, 8, 2e-3)
        # colour assists: bright saturated cyan/green or bright pale cream = wall ; dark = person
        hsv = cv2.cvtColor(half, cv2.COLOR_BGR2HSV).astype(np.float32)
        h, s, v = hsv[..., 0] * 2, hsv[..., 1] / 255, hsv[..., 2] / 255
        wallc = (((h > 70) & (h < 210) & (s > 0.30) & (v > 0.55)) | ((s < 0.22) & (v > 0.80))).astype(np.float32)
        wallc = cv2.GaussianBlur(wallc, (0, 0), 1.0)
        dark = np.clip((0.30 - v) / 0.12, 0, 1)
        near = cv2.GaussianBlur((ps2 > 0.55).astype(np.float32), (0, 0), 1.2)
        pr = np.clip((pr - 0.15) / 0.7, 0, 1)
        pr = np.maximum(pr, dark * near)
        pr = pr * (1 - 0.85 * wallc * (pr < 0.97))
        # lower body zone: only skin or dark shirt can be "person" (kills the chair arm / props)
        _, ta, tb = take_of(ts)
        eyh = (ta * np.arange(W // 2, dtype=np.float32) + tb)[None, :]          # half-res edge approx
        low = np.clip((np.arange(H // 2, dtype=np.float32)[:, None] - (eyh - 170)) / 30, 0, 1)
        skin = ((h < 48) | (h > 335)) & (s > 0.16) & (v > 0.22)
        junk = np.clip((v - 0.30) / 0.07, 0, 1) * (~skin)
        junk = cv2.GaussianBlur(junk.astype(np.float32), (0, 0), 1.0)
        pr = pr * (1 - junk * low)
        # keep only the speaker
        sm = (cv2.resize(pr, (270, 480), interpolation=cv2.INTER_AREA) > 0.4).astype(np.uint8)
        n, lab, stats, _ = cv2.connectedComponentsWithStats(sm)
        if n > 2:
            big = stats[1:, cv2.CC_STAT_AREA].max()
            keep = np.isin(lab, [i for i in range(1, n) if stats[i, cv2.CC_STAT_AREA] >= 0.08 * big]).astype(np.float32)
            keep = cv2.resize(cv2.GaussianBlur(cv2.dilate(keep, np.ones((5, 5), np.uint8)), (0, 0), 1.5), (W // 2, H // 2))
            pr = pr * np.clip(keep, 0, 1)
        # motion-adaptive temporal smoothing: only where the image did NOT change (kills edge flicker, never ghosts hands)
        g = cv2.cvtColor(half, cv2.COLOR_BGR2GRAY).astype(np.float32)
        if self.prev is not None:
            still = np.clip(1 - np.abs(cv2.GaussianBlur(g - self.prev_g, (0, 0), 2)) / 6, 0, 1) * 0.5
            pr = pr * (1 - still) + self.prev * still
        self.prev, self.prev_g = pr, g
        pr = cv2.resize(pr, (W, H), interpolation=cv2.INTER_LINEAR)
        # table edge: below it is raw, always
        ey = self.edge(bgr, ts)
        above = np.clip((ey - 14 - _ys) / 4, 0, 1)           # 1 clearly above the edge
        # seam band (edge-16 .. edge+8): per-pixel decision -> wall unless it is desk-red or laptop
        y0 = int(max(0, ey.min() - 20)); y1 = int(min(H, ey.max() + 10))
        hb = cv2.cvtColor(bgr[y0:y1], cv2.COLOR_BGR2HSV).astype(np.float32)
        hh_, ss_, vv_ = hb[..., 0] * 2, hb[..., 1], hb[..., 2]
        red = ((hh_ < 22) | (hh_ > 325)) & (ss_ > 110) & (vv_ > 55)
        lap = (hh_ > 80) & (hh_ < 130) & (ss_ > 120) & (vv_ < 175)
        keep = cv2.GaussianBlur((red | lap).astype(np.float32), (0, 0), 1.2)
        keep = np.maximum(keep, np.clip((_ys[y0:y1] - ey - 4) / 4, 0, 1))
        band_ = np.clip(1 - keep, 0, 1)
        above[y0:y1] = np.maximum(above[y0:y1], band_ * np.clip((ey + 8 - _ys[y0:y1]) / 4, 0, 1))
        wall = (1 - pr) * above
        f = bgr.astype(np.float32)
        # despill only in the person edge band (cyan/green fringe -> neutral)
        band = np.clip(1 - np.abs(pr - 0.5) * 2, 0, 1)
        band = cv2.GaussianBlur(band, (0, 0), 3) * above
        B, G, R = f[..., 0], f[..., 1], f[..., 2]
        lim = np.maximum(R, (R + B) * 0.5)
        Gd = np.minimum(G, lim); Bd = np.minimum(B, np.maximum(R * 1.05, G * 0.9))
        f = np.stack([B + (Bd - B) * band, G + (Gd - G) * band, R], -1)
        # gentle warm correction on the speaker only (above the table edge) to tame the green wall-light cast
        pw = (pr * above)[..., None]
        f = f * (1 - pw) + f * np.array([0.985, 0.955, 1.035], np.float32) * pw
        # beige plate with soft body shadow and contact shading at the table seam
        sh = cv2.GaussianBlur(cv2.resize(pr, (270, 480), interpolation=cv2.INTER_AREA), (0, 0), 9)
        sh = np.pad(sh, ((6, 0), (12, 0)))[:-6, :-12]
        sh = cv2.resize(sh, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
        seam = np.exp(-np.clip(ey - _ys, 0, None) / 26)[..., None]
        plate = PLATE * (1 - 0.13 * sh) * (1 - 0.16 * seam)
        m = wall[..., None]
        out = f * (1 - m) + plate * m
        return np.clip(out, 0, 255), wall, pr
