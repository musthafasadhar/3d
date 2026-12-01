"""Speaker plate + layer compositor for the Taara reel.

usage:
  python compose.py stills <overlayDir|-> <outDir> t1 t2 ...   # composite stills at given output times
  python compose.py video  <overlayDir> <out.mp4> [startFrame endFrame]
"""
import json, sys, os, subprocess, math
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(HERE, 'plate.json')))
FACES = json.load(open(os.path.join(HERE, 'faces.json')))
FPS, W, H = 30, 1080, 1920
NSRC = len(FACES)
SEGS = []
o = 0.0
for a, b in P['segments']:
    SEGS.append((a, b, o)); o += b - a
SPEECH_END = o
NOUT = int(round(P['duration'] * FPS))


def src_time(t):
    for a, b, oo in SEGS:
        if oo <= t < oo + (b - a):
            return a + (t - oo)
    return SEGS[-1][1] - 1 / FPS


def src_index(t):
    return min(NSRC - 1, int(round(src_time(t) * FPS)))


def ease_out3(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3


ZK = P['zoom']


def shot_anchor(k):
    """Mean face position over a shot (stable anchor; no jittery tracking)."""
    t0 = ZK[k]['t']; t1 = ZK[k + 1]['t'] if k + 1 < len(ZK) else P['duration']
    pts = [FACES[src_index(t)] for t in np.arange(t0, t1, 1 / FPS)]
    pts = [p for p in pts if p]
    return float(np.mean([p[0] for p in pts])), float(np.mean([p[1] for p in pts]))


ANCH = [shot_anchor(k) for k in range(len(ZK))]


def xform(t):
    k = max(i for i, z in enumerate(ZK) if z['t'] <= t + 1e-6)
    z = ZK[k]; t0 = z['t']; t1 = ZK[k + 1]['t'] if k + 1 < len(ZK) else P['duration']
    lt = t - t0
    s = z['s']
    if 'to' in z:
        s = z['s'] + (z['to'] - z['s']) * ease_out3(lt / z['ease_dur'])
    s *= 1 + z.get('push', 0) * (lt / max(0.01, t1 - t0))
    ax, ay = ANCH[k]
    tx = 540 - s * ax; ty = z.get('fy', 765) - s * ay
    for sh in P['shake']:
        if sh['t0'] <= t < sh['t1']:
            d = 1 - (t - sh['t0']) / (sh['t1'] - sh['t0'])
            tx += sh['amp'] * d * math.sin(t * 97); ty += sh['amp'] * d * math.cos(t * 131)
    tx = min(0, max(W - s * W, tx)); ty = min(0, max(H - s * H, ty))
    return s, tx, ty


def whip(t):
    for w in P['whip']:
        h = w['len'] / 2
        if abs(t - w['t']) < h:
            k = 1 - abs(t - w['t']) / h
            return w['dir'], w['amp'] * k
    return None, 0


def duo_alpha(t):
    a = 0.0
    for d in P['duotone']:
        f = d['fade']
        if d['t0'] <= t <= d['t1']:
            a = max(a, min(1, (t - d['t0']) / f, (d['t1'] - t) / f))
    return a


# duotone background (deep Taara green, keeps wall texture) + faint brand grid + glow behind head
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
GLOW = np.exp(-(((xx - 540) / 520) ** 2 + ((yy - 760) / 620) ** 2))[..., None]
GRID = (((xx % 60) < 1.5) | ((yy % 60) < 1.5)).astype(np.float32)[..., None]
C_DARK = np.array([6, 38, 29], np.float32); C_MID = np.array([22, 96, 72], np.float32); C_GLOW = np.array([52, 160, 115], np.float32)
VIG = (1 - 0.22 * np.clip(((xx - 540) / 760) ** 2 + ((yy - 900) / 1250) ** 2, 0, 1) ** 1.3)[..., None].astype(np.float32)


def duotone(fr):
    lum = (fr @ np.array([0.299, 0.587, 0.114], np.float32))[..., None] / 255.0
    lum = np.clip((lum - 0.35) / 0.6, 0, 1)
    col = C_DARK + (C_MID - C_DARK) * lum
    col = col + (C_GLOW - col) * (GLOW * 0.55)
    col = col + (np.array([200, 255, 225], np.float32) - col) * (GRID * 0.06)
    return col


class Reader:
    def __init__(self, path, w, h, ch):
        self.w, self.h, self.ch = w, h, ch
        fmt = 'rgb24' if ch == 3 else 'gray'
        self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', path, '-f', 'rawvideo', '-pix_fmt', fmt, '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
        self.idx = -1; self.cur = None

    def get(self, i):
        while self.idx < i:
            b = self.p.stdout.read(self.w * self.h * self.ch)
            if len(b) < self.w * self.h * self.ch: break
            self.cur = np.frombuffer(b, np.uint8).reshape(self.h, self.w, self.ch) if self.ch == 3 else np.frombuffer(b, np.uint8).reshape(self.h, self.w)
            self.idx += 1
        return self.cur


def plate(fr, mk, t):
    s, tx, ty = xform(t)
    M = np.float32([[s, 0, tx], [0, s, ty]])
    img = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    Mm = np.float32([[s * 2, 0, tx], [0, s * 2, ty]])
    m = cv2.warpAffine(mk, Mm, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32) / 255.0
    m = np.clip((m - 0.08) / 0.84, 0, 1)[..., None]
    img = img.astype(np.float32)
    a = duo_alpha(t)
    if a > 0:
        bg = duotone(img)
        img = img * m + (img * (1 - a) + bg * a) * (1 - m)
    img = img * VIG
    d, amp = whip(t)
    if amp > 2:
        k = int(amp) | 1
        img = cv2.blur(img, (k, 1) if d == 'x' else (1, k))
        m = cv2.blur(m, (k, 1) if d == 'x' else (1, k))[..., None] if m.ndim == 3 else m
        if m.ndim == 2: m = m[..., None]
    return img, m


def load_overlay(odir, i):
    if odir in (None, '-'): return None
    f = os.path.join(odir, f'{i:05d}.png')
    if not os.path.exists(f): return None
    im = cv2.imread(f, cv2.IMREAD_UNCHANGED)
    im = cv2.cvtColor(im, cv2.COLOR_BGRA2RGBA).astype(np.float32)
    return im[:H], im[H:]


def comp(img, m, ov):
    if ov is None: return img
    back, front = ov
    ab = back[..., 3:4] / 255.0 * (1 - m)
    img = img * (1 - ab) + back[..., :3] * ab
    af = front[..., 3:4] / 255.0
    img = img * (1 - af) + front[..., :3] * af
    return img


def main():
    mode = sys.argv[1]
    sdr = os.path.join(HERE, 'sdr.mp4'); msk = os.path.join(HERE, 'mask.mp4')
    if mode == 'stills':
        odir, outd = sys.argv[2], sys.argv[3]; ts = [float(x) for x in sys.argv[4:]]
        os.makedirs(outd, exist_ok=True)
        for t in ts:
            i = int(round(t * FPS)); si = src_index(t)
            fr = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{si / FPS:.4f}', '-i', sdr, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
            fr = np.frombuffer(fr, np.uint8).reshape(H, W, 3)
            mk = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{si / FPS:.4f}', '-i', msk, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
            mk = np.frombuffer(mk, np.uint8).reshape(960, 540)
            img, m = plate(fr, mk, t)
            img = comp(img, m, load_overlay(odir, i))
            cv2.imwrite(os.path.join(outd, f't{t:06.2f}.jpg'), cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
        return
    odir, out = sys.argv[2], sys.argv[3]
    a = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    b = int(sys.argv[5]) if len(sys.argv) > 5 else NOUT
    rs, rm = Reader(sdr, W, H, 3), Reader(msk, 540, 960, 1)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', out], stdin=subprocess.PIPE)
    for i in range(a, b):
        t = i / FPS; si = src_index(t)
        fr = rs.get(si); mk = rm.get(si)
        img, m = plate(fr, mk, t)
        img = comp(img, m, load_overlay(odir, i))
        enc.stdin.write(np.clip(img + np.random.uniform(-0.5, 0.5, (1, 1, 1)), 0, 255).astype(np.uint8).tobytes())
        if i % 150 == 0: print('frame', i, flush=True)
    enc.stdin.close(); enc.wait()


if __name__ == '__main__':
    main()
