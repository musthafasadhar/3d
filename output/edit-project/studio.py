"""Studio look: AI person matte -> clean warm-grey seamless wall, graphite desk, natural skin."""
import numpy as np, cv2, os
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
from engine import W, H, D
_seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
    base_options=BaseOptions(model_asset_path=f"{D}/models/selfie_multiclass.tflite"), output_confidence_masks=True, output_category_mask=False))

def person_bg(bgr):
    r = _seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))))
    return r.confidence_masks[0].numpy_view()[..., 0].astype(np.float32)

_yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]; _xx = np.linspace(-1, 1, W, dtype=np.float32)[None, :]
def wall_plate(head_x=540, head_y=520):
    # warm light-grey seamless with a soft key-light pool behind the subject
    base = np.array([214, 218, 222], np.float32)            # BGR (warm grey)
    r2 = ((_xx - (head_x / W * 2 - 1)) / 1.25) ** 2 + ((_yy - head_y / H) / 0.75) ** 2
    light = 1.06 - 0.16 * np.clip(r2, 0, 1.6) - 0.05 * _yy
    return base[None, None, :] * light[..., None]

def studio(bgr):
    """returns (graded float32 BGR, wall matte float32 HxW)"""
    bg = person_bg(bgr)
    small = cv2.resize(bgr, (270, 480), interpolation=cv2.INTER_AREA)
    hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV).astype(np.float32)
    h, s, v = hsv[..., 0] * 2, hsv[..., 1], hsv[..., 2]
    bgs = cv2.resize(bg, (270, 480), interpolation=cv2.INTER_AREA)
    reddish = ((np.minimum(h, 360 - h) < 40) | (h > 290)) & (s > 45)
    # desk = background region connected to the bottom edge through reddish / low pixels
    cand = ((bgs > 0.5) & (reddish | (np.arange(480)[:, None] > 480 * 0.93))).astype(np.uint8)
    cand = cv2.morphologyEx(cand, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    n, lab = cv2.connectedComponents(cand)
    keep = np.unique(lab[-1][lab[-1] > 0]); desk = np.isin(lab, keep).astype(np.uint8)
    # anything background that sits below the desk's top edge stays "desk side" (laptop etc.)
    rows = np.where(desk.any(1))[0]
    below = np.zeros_like(desk)
    if len(rows):
        top = np.full(270, 480)
        cols = np.where(desk.any(0))[0]
        for c in cols: top[c] = np.argmax(desk[:, c] > 0)
        top = cv2.blur(top.astype(np.float32)[None], (1, 41))[0] if len(cols) > 40 else top
        below = (np.arange(480)[:, None] >= top[None, :]).astype(np.uint8)
    deskside = cv2.GaussianBlur(np.maximum(desk, below).astype(np.float32), (0, 0), 1.5)
    deskside = cv2.resize(deskside, (W, H), interpolation=cv2.INTER_LINEAR)
    wall = np.clip(bg * (1 - deskside), 0, 1)
    wall = np.clip((wall - 0.15) / 0.7, 0, 1)
    # ---------------- grade the plate
    f = bgr.astype(np.float32)
    hsvf = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV).astype(np.float32)
    hh, ss, vv = hsvf[..., 0] * 2, hsvf[..., 1], hsvf[..., 2]
    cyan = np.clip(1 - np.abs(hh - 150) / 70, 0, 1)
    ss = ss * (1 - 0.85 * cyan)
    pers = cv2.cvtColor(np.stack([hsvf[..., 0], np.clip(ss, 0, 255), vv], -1).astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
    # desk -> graphite: keep luminance texture, kill the red / pink
    lum = (0.11 * f[..., 0] + 0.59 * f[..., 1] + 0.30 * f[..., 2])[..., None]
    graphite = lum * np.array([0.62, 0.64, 0.68], np.float32) + 8
    dk = (deskside * (1 - np.clip((1 - bg - 0.3) / 0.4, 0, 1)))[..., None]   # never touch the person (hands)
    out = pers * (1 - dk) + graphite * dk
    # despill: background light wrapping the person's edges -> neutral & slightly darker
    edge = cv2.GaussianBlur(bg, (0, 0), 3) * (1 - bg) * 4
    edge = np.clip(edge, 0, 1)[..., None]
    out = out * (1 - edge) + (lum * 0.85) * edge
    # wall replace + soft contact shadow
    plate = wall_plate()
    pm = cv2.resize(1 - bg, (270, 480), interpolation=cv2.INTER_AREA)
    sh = cv2.GaussianBlur(np.roll(pm, (6, 10), (0, 1)), (0, 0), 9)
    sh = cv2.resize(sh, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    plate = plate * (1 - 0.22 * sh)
    m = wall[..., None]
    out = out * (1 - m) + plate * m
    out = out * np.array([0.99, 1.0, 1.015], np.float32)
    return 255 * (np.clip(out, 0, 255) / 255) ** 0.96, wall
