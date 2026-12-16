"""Video layer: renders the picture (main camera from the 4K source, b-roll, punch-in
zoom blur, whip pans, shake) at 1080x1920 for every output frame. No colour grading:
pixels are converted BT.709 limited <-> RGB exactly once each way, so skin tones are
left as shot."""
import subprocess, sys, os, math
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
import tl

OW, OH = 1080, 1920
SW, SH = 2160, 3840
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
NF = int(round(tl.DUR * tl.FPS))
ONLY = None
if len(sys.argv) > 2:  # optional frame range a:b for quick tests
    a, b = sys.argv[2].split(":"); ONLY = (int(a), int(b))

def reader(path, w, h, fps_filter=None):
    vf = f"scale={w}:{h}:in_color_matrix=bt709:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int+bicubic,format=rgb24"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-vf", vf, "-f", "rawvideo", "-"],
                         stdout=subprocess.PIPE, bufsize=10**8)
    n = 0
    while True:
        buf = p.stdout.read(w * h * 3)
        if len(buf) < w * h * 3:
            return
        yield n, np.frombuffer(buf, np.uint8).reshape(h, w, 3)
        n += 1

def frame_at_scale(img, z, ax, ay, dx=0.0, dy=0.0):
    """crop the region (1/z of the frame, anchored at ax,ay) and scale to output.
    Area-resample the whole frame first (sharp downscale), then a sub-pixel affine crop."""
    H, W = img.shape[:2]
    s = z * OW / W                     # output px per source px
    small = cv2.resize(img, (max(OW, int(round(W * s))) + 2, max(OH, int(round(H * s))) + 2), interpolation=cv2.INTER_AREA)
    sx = small.shape[1] / W; sy = small.shape[0] / H
    # top-left of crop in source coords
    x0 = ax * W * (1 - 1 / z); y0 = ay * H * (1 - 1 / z)
    M = np.float32([[1, 0, -x0 * sx + dx], [0, 1, -y0 * sy + dy]])
    return cv2.warpAffine(small, M, (OW, OH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

def radial_blur(img, cx, cy, amount, n=9):
    if amount <= 0.002:
        return img
    acc = np.zeros(img.shape, np.float32)
    for i in range(n):
        k = 1 + amount * i / (n - 1)
        M = np.float32([[k, 0, cx * (1 - k)], [0, k, cy * (1 - k)]])
        acc += cv2.warpAffine(img, M, (OW, OH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return (acc / n).clip(0, 255).astype(np.uint8)

def h_motion_blur(img, length, shift):
    M = np.float32([[1, 0, shift], [0, 1, 0]])
    img = cv2.warpAffine(img, M, (OW, OH), borderMode=cv2.BORDER_REFLECT)
    if length < 2:
        return img
    k = np.zeros((1, int(length)), np.float32); k[:] = 1.0 / int(length)
    return cv2.filter2D(img, -1, k, borderType=cv2.BORDER_REFLECT)

def shake(t):
    dx = dy = 0.0
    for t0, A in tl.SHAKE:
        u = t - t0
        if 0 <= u < 0.45:
            env = A * math.exp(-u * 9)
            dx += env * math.sin(u * 95); dy += env * math.cos(u * 77)
    return dx, dy

# ---------- which source frame each output frame needs ----------
need_main = {}
for i in range(NF):
    t = i / tl.FPS
    s = tl.out_to_src(t)
    need_main.setdefault(int(round(s * 50)), []).append(i)

broll_frames = {}  # (file) -> {src_frame_index: [out idx]}
for k, (b0, b1, f, cin, cx, z0, z1) in enumerate(tl.BROLL):
    for i in range(NF):
        t = i / tl.FPS
        if b0 - 1e-9 <= t < b1:
            sidx = int(math.floor((cin + (t - b0)) * 24000 / 1001 + 1e-6))
            broll_frames.setdefault(k, {}).setdefault(sidx, []).append(i)

def in_broll(t):
    for k, b in enumerate(tl.BROLL):
        if b[0] - 1e-9 <= t < b[1]:
            return k
    return None

def want(i):
    return ONLY is None or ONLY[0] <= i < ONLY[1]

# ---------- pass 1: decode b-roll frames needed (cropped 9:16 from 4K) ----------
broll_cache = {}
for k, mp in broll_frames.items():
    b0, b1, f, cin, cx, z0, z1 = tl.BROLL[k]
    need = set(mp)
    if not any(want(i) for v in mp.values() for i in v):
        continue
    for n, img in reader(f, 3840, 2160):
        if n in need:
            cw = 1215  # 9:16 of 2160 height
            x = int(round(cx * 3840 - cw / 2)); x = max(0, min(3840 - cw, x))
            broll_cache[(k, n)] = img[:, x:x + cw].copy()
        if n > max(need):
            break
print("broll frames cached", len(broll_cache), flush=True)

def render_broll(k, i):
    b0, b1, f, cin, cx, z0, z1 = tl.BROLL[k]
    t = i / tl.FPS
    sidx = int(math.floor((cin + (t - b0)) * 24000 / 1001 + 1e-6))
    src = broll_cache[(k, sidx)]
    u = (t - b0) / (b1 - b0)
    z = z0 + (z1 - z0) * u
    dx, dy = shake(t)
    return frame_at_scale(src, z, 0.5, 0.45, dx, dy)

def render_main(img, i):
    t = i / tl.FPS
    s = tl.out_to_src(t)
    ax, ay = tl.anchor_for_src(s)
    z = tl.main_z(t)
    dx, dy = shake(t)
    if abs(dx) + abs(dy) > 0:
        z += 0.03
    fr = frame_at_scale(img, z, ax, ay, dx, dy)
    # zoom-blur: intro and punch-ins (strong on the first frames of the new framing)
    amt = 0.0
    if t < 0.20:
        amt = 0.09 * (1 - t / 0.20) ** 1.5
    for p in tl.PUNCH:
        u = t - p
        if -1e-6 <= u < 3.5 / tl.FPS:
            amt = max(amt, 0.075 * (1 - u * tl.FPS / 3.5))
    if amt > 0:
        fr = radial_blur(fr, ax * OW, ay * OH, amt)
    return fr

def whip(fr, t):
    for w in tl.WHIPS:
        d = (t - w) * tl.FPS  # frames relative to the cut
        if -2.5 <= d < 0:      # outgoing: accelerate to the left
            k = (d + 2.5) / 2.5
            return h_motion_blur(fr, 40 + 260 * k, -260 * k ** 2)
        if 0 <= d < 3:        # incoming: decelerate from the right
            k = 1 - d / 3
            return h_motion_blur(fr, 40 + 260 * k, 260 * k ** 2)
    return fr

# ---------- pass 2: main camera, in decode order ----------
written = 0
pending_broll = [i for i in range(NF) if in_broll(i / tl.FPS) is not None and want(i)]
for i in pending_broll:
    fr = whip(render_broll(in_broll(i / tl.FPS), i), i / tl.FPS)
    cv2.imwrite(f"{OUT}/{i:05d}.png", cv2.cvtColor(fr, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_PNG_COMPRESSION, 1])
    written += 1
maxsrc = max(k for k, v in need_main.items() if any(want(i) for i in v)) if ONLY else max(need_main)
last = None
for n, img in reader(tl.SRC, SW, SH):
    last = img
    if n in need_main:
        for i in need_main[n]:
            if not want(i) or in_broll(i / tl.FPS) is not None:
                continue
            fr = whip(render_main(img, i), i / tl.FPS)
            cv2.imwrite(f"{OUT}/{i:05d}.png", cv2.cvtColor(fr, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_PNG_COMPRESSION, 1])
            written += 1
    if n >= maxsrc:
        break
# frames that point past the last decoded source frame (end hold)
for i in range(NF):
    if want(i) and not os.path.exists(f"{OUT}/{i:05d}.png") and last is not None:
        fr = render_main(last, i)
        cv2.imwrite(f"{OUT}/{i:05d}.png", cv2.cvtColor(fr, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_PNG_COMPRESSION, 1])
        written += 1
print("written", written, "of", NF)
