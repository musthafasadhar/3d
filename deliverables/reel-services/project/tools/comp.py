"""Compositor. usage:
  comp.py still MGDIR OUT.png          (uses MGDIR/meta.json from a list-mode render)
  comp.py full  MGDIR OUT.mp4          (full timeline, video only)
"""
import sys, json, subprocess, numpy as np, cv2, os
from PIL import Image

SRC = '/root/.claude/uploads/997b17a5-b0b1-58ef-85f8-817e96e7f0b3/f7477dff-ruffcut_3-1.mp4'
LEAK = '/tmp/claude-0/s/547781785289/scratchpad/leaks/l47259.mp4'
SW, SH, SFPS = 2160, 3840, 50
W, H, FPS = 1080, 1920, 30
SEG = [(0.00, 4.30, 0.00), (4.66, 4.99, 4.30), (5.33, 11.56, 4.63), (11.92, 17.72, 10.86),
       (18.08, 21.68, 16.66), (22.04, 26.02, 20.26)]
LEAK_OFF = [2.30, 3.10, 4.05, 6.20, 7.40, 9.30]  # where in the leak clip each burn starts


def src_time(t):
    for a, b, o in SEG:
        if o <= t < o + (b - a):
            return a + (t - o)
    if t < 0:
        return 0
    return min(SEG[-1][1], SEG[-1][0] + (t - SEG[-1][2]))


def face_anchor(st):
    # normalized face centre per raw-footage camera setup (measured)
    if st < 11.84: return 0.49, 0.55
    if st < 21.96: return 0.54, 0.50
    return 0.55, 0.49


def place(frame, v, Z=None):
    """frame: full-res source RGB. returns (canvas HxWx3 float32, alpha HxW) of the video window."""
    Z = v['Z'] if Z is None else Z
    x, y, w, h, r = v['x'], v['y'], v['w'], v['h'], v['r']
    s = Z * (W / SW)
    fx, fy = face_anchor(v['_st'])
    cx, cy = x + w / 2, y + h * v.get('focusY', .43)
    sw, sh = w / s, h / s
    sx0 = fx * SW - (cx - x) / s
    sy0 = fy * SH - (cy - y) / s
    sx0 = min(max(sx0, 0), SW - sw); sy0 = min(max(sy0, 0), SH - sh)
    ix0, iy0 = int(max(np.floor(sx0) - 4, 0)), int(max(np.floor(sy0) - 4, 0))
    ix1, iy1 = int(min(np.ceil(sx0 + sw) + 4, SW)), int(min(np.ceil(sy0 + sh) + 4, SH))
    crop = frame[iy0:iy1, ix0:ix1]
    tw, th = max(1, round((ix1 - ix0) * s)), max(1, round((iy1 - iy0) * s))
    sc = cv2.resize(crop, (tw, th), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LANCZOS4)
    ax, ay = tw / (ix1 - ix0), th / (iy1 - iy0)
    M = np.float32([[1, 0, (ix0 - sx0) * ax], [0, 1, (iy0 - sy0) * ay]])
    iw, ih = int(round(w)), int(round(h))
    win = cv2.warpAffine(sc, M, (iw, ih), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return win


def rr_mask(w, h, r):
    iw, ih = int(round(w)), int(round(h))
    if r < 0.5:
        return np.ones((ih, iw), np.float32)
    yy, xx = np.mgrid[0:ih, 0:iw].astype(np.float32)
    xx += .5; yy += .5
    dx = np.maximum(np.maximum(r - xx, xx - (iw - r)), 0)
    dy = np.maximum(np.maximum(r - yy, yy - (ih - r)), 0)
    d = np.sqrt(dx * dx + dy * dy) - r
    return np.clip(.5 - d, 0, 1)


def over(base, rgba):
    a = rgba[..., 3:4].astype(np.float32) / 255
    return base * (1 - a) + rgba[..., :3].astype(np.float32) * a


# ---------- leak grading: gradient map to warm film-burn ----------
RAMP_X = np.array([0, .22, .45, .68, .86, 1.0])
RAMP_C = np.array([[0, 0, 0], [70, 6, 0], [200, 45, 4], [255, 125, 25], [255, 205, 120], [255, 246, 225]], np.float32)
LUT = np.stack([np.interp(np.linspace(0, 1, 256), RAMP_X, RAMP_C[:, k]) for k in range(3)], 1).astype(np.float32)


class LeakReader:
    def __init__(self):
        cap = cv2.VideoCapture(LEAK)
        self.frames = []
        while True:
            ok, f = cap.read()
            if not ok: break
            f = cv2.rotate(f, cv2.ROTATE_90_CLOCKWISE)  # 720x1280 portrait
            f = cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC)
            f = cv2.GaussianBlur(f, (0, 0), 6)
            lum = f.max(axis=2)
            self.frames.append(lum)
        self.fps = 30

    def get(self, sec):
        i = int(np.clip(round(sec * self.fps), 0, len(self.frames) - 1))
        return LUT[self.frames[i]]


GRAIN = [np.random.default_rng(k).normal(0, 1, (H, W)).astype(np.float32) for k in range(12)]


def compose(t, m, frame_get, fg, bg, leak):
    st = src_time(t)
    canvas = np.zeros((H, W, 3), np.float32)
    if bg is not None:
        canvas = over(canvas, bg)
    v = m.get('video')
    if v:
        v['_st'] = st
        fr = frame_get(st)
        win = place(fr, v).astype(np.float32)
        # zoom motion blur on fast punches
        zp, zn = m.get('_zprev'), v['Z']
        if zp is not None and abs(zn - zp) > 0.012 and v.get('morph', 0) < .01:
            acc = win.copy(); n = 4
            for k in range(1, n):
                acc += place(fr, v, Z=zn + (zp - zn) * k / (n + 1) * .9).astype(np.float32)
            win = acc / n
        x, y = int(round(v['x'])), int(round(v['y']))
        mask = rr_mask(v['w'], v['h'], v['r'])[..., None]
        hh, ww = win.shape[:2]
        x1, y1 = min(x + ww, W), min(y + hh, H)
        sub = canvas[y:y1, x:x1]
        canvas[y:y1, x:x1] = sub * (1 - mask[:y1 - y, :x1 - x]) + win[:y1 - y, :x1 - x] * mask[:y1 - y, :x1 - x]
    if fg is not None:
        canvas = over(canvas, fg)
    lk = m.get('leak', 0)
    if lk > 0.003 and leak is not None:
        idx = m.get('leakIdx', 0)
        L = leak.get(LEAK_OFF[idx % len(LEAK_OFF)] + t * 0.6) / 255.0 * lk * 1.6
        c = canvas / 255.0
        canvas = (1 - (1 - c) * (1 - np.clip(L, 0, 1))) * 255
    g = GRAIN[int(t * FPS) % len(GRAIN)]
    canvas += g[..., None] * 2.2
    return np.clip(canvas, 0, 255).astype(np.uint8)


def load_png(p):
    if not os.path.exists(p): return None
    return np.array(Image.open(p).convert('RGBA'))


def grab_frame(st):
    cmd = ['ffmpeg', '-v', 'error', '-ss', f'{st:.3f}', '-i', SRC, '-frames:v', '1',
           '-vf', 'scale=in_color_matrix=bt709:in_range=tv', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-']
    b = subprocess.run(cmd, capture_output=True).stdout
    return np.frombuffer(b, np.uint8).reshape(SH, SW, 3)


def main():
    mode, mg, out = sys.argv[1], sys.argv[2], sys.argv[3]
    meta = json.load(open(os.path.join(mg, 'meta.json')))
    leak = LeakReader()
    if mode == 'still':
        tiles = []
        for m in meta:
            fg = load_png(f"{mg}/fg_{m['tag']}.png"); bg = load_png(f"{mg}/bg_{m['tag']}.png")
            img = compose(m['t'], m, grab_frame, fg, bg, leak)
            Image.fromarray(img).save(f"{out}_{m['tag']}.png")
            tiles.append(Image.fromarray(img).resize((360, 640)))
        cols = 6
        rows = (len(tiles) + cols - 1) // cols
        sheet = Image.new('RGB', (360 * cols, 640 * rows))
        for i, tl in enumerate(tiles): sheet.paste(tl, ((i % cols) * 360, (i // cols) * 640))
        sheet.save(out + '_sheet.jpg', quality=88)
        return
    # full render: stream source frames
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', SRC, '-vf', 'scale=in_color_matrix=bt709:in_range=tv',
                            '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE, bufsize=SW * SH * 3)
    state = {'idx': -1, 'frame': None}
    FS = SW * SH * 3

    def frame_get(st):
        want = min(int(round(st * SFPS)), 1300)
        while state['idx'] < want:
            b = dec.stdout.read(FS)
            if len(b) < FS: break
            state['frame'] = np.frombuffer(b, np.uint8).reshape(SH, SW, 3); state['idx'] += 1
        return state['frame']

    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                            '-r', str(FPS), '-i', '-',
                            '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
                            '-c:v', 'libx264', '-preset', 'slow', '-crf', '13', '-profile:v', 'high',
                            '-tune', 'film', '-x264-params', 'keyint=60:min-keyint=30',
                            '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                            '-color_range', 'tv', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    zprev = None; prevdark = False
    for m in meta:
        if m.get('video'):
            m['_zprev'] = zprev if not prevdark else None
            zprev = m['video']['Z']; prevdark = False
        else:
            prevdark = True
        fg = load_png(f"{mg}/fg_{m['tag']}.png"); bg = load_png(f"{mg}/bg_{m['tag']}.png")
        img = compose(m['t'], m, frame_get, fg, bg, leak)
        enc.stdin.write(img.tobytes())
        if m['i'] % 60 == 0: print('comp', m['i'], len(meta), flush=True)
    enc.stdin.close(); enc.wait(); dec.kill()


if __name__ == '__main__':
    main()
