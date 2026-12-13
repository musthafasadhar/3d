"""MG2 (reel 10.45-13.44 s, plate behind the speaker): total marks counts up and gets verified,
then a chunky 3-D 'A+' grade badge drops in.  Elements live in the top ~40 % of the frame."""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from mglib import *

PREVIEW = 'preview' in sys.argv
NFR = 92
sc = reset(samples=10 if PREVIEW else 16, exposure=0.55)
sc.render.resolution_percentage = 40 if PREVIEW else 80
studio(back=260)

TV, TG = 0.0, 1.47          # verify phase, grade phase (local seconds)
# ---------------------------------------------------------------- total card
tc_root = empty('tcr', (-1.02, 2.55, 0.7))
TC = card('tc', 2.35, 1.45, 0.10, 0.22, INK, 0.22, 0.9, tc_root)
z = 0.051
text('tcl', 'TOTAL MARKS', 0.12, '#9fb8ad', 'pj7', TC, (-0.98, 0.45, z), spacing=1.12)
num = text('tcn', '0', 0.46, '#ffffff', 'pj8', TC, (-0.98, -0.07, z))
text('tco', '/ 500', 0.17, '#9fb8ad', 'pj7', TC, (0.52, -0.12, z))
vp = card('vp', 1.02, 0.28, 0.04, 0.14, '#dff3ea', 0.4, 0.2, TC, (-0.47, -0.50, z + 0.02))
vck = check('vck', 0.17, GREEN, vp, (-0.33, 0, 0.04), 0.02)
text('vpt', 'Verified', 0.12, EMERALD, 'pj8', vp, (-0.16, -0.005, 0.021))
bars('tcb', TC, 0.20, 0.45, [0.70], h=0.04, col='#2c3d36', z=z)

# subject mini chips that fly into the total
SUB = [('Maths', 92), ('Science', 88), ('English', 95), ('Social', 84), ('Telugu', 97)]
minis = []
for i, (nm, mk) in enumerate(SUB):
    m = card(f'mini{i}', 0.80, 0.34, 0.04, 0.12, '#ffffff', 0.4, 0.4)
    text(f'mn{i}', nm, 0.10, SAGE, 'pj7', m, (-0.31, 0, 0.022))
    text(f'mm{i}', str(mk), 0.13, EMERALD, 'pj8', m, (0.27, -0.004, 0.022), 'CENTER')
    minis.append(m)

# ---------------------------------------------------------------- grade badge
gb_root = empty('gbr', (1.22, 2.40, 0.9))
GB = card('gb', 1.55, 1.55, 0.36, 0.36, EMERALD, 0.25, 0.9, gb_root)
ap = text('ap', 'A+', 0.80, '#ffffff', 'mx9', GB, (0.0, 0.02, 0.18), 'CENTER', extrude=0.07, bevel=0.012, rough=0.25, coat=0.6)
gl = card('gl', 0.95, 0.26, 0.03, 0.13, '#ffffff', 0.4, 0.3, gb_root, (0, -1.08, -0.15))
text('glt', 'GRADE', 0.11, EMERALD, 'pj8', gl, (0, -0.004, 0.016), 'CENTER', spacing=1.2)

# ---------------------------------------------------------------- camera
focus = empty('focus', (0.0, 2.4, 0.8))
cam = camera((0, -6.5, 9.0), (0, 1.2, 0.4), lens=40, fstop=4.0, focus=focus)

F = lambda s: int(round(s * FPS))
def tc_fn(t):
    p = spring(t / 0.7, 1.5, 4.8)
    return dict(loc=(lerp(-5.5, -1.02, p), 2.55, 0.7 + 0.05 * math.sin(t * 2.2)),
                rot=(lerp(-10, 6, p), lerp(-30, -4, p), lerp(30, 4, p) + 1.2 * math.sin(t * 1.4)))
animate(tc_root, 0, NFR, tc_fn)

# minis: pop in a fan under the card, then fly into the number
FAN = [(-1.95, 1.25), (-1.20, 1.05), (-0.45, 1.00), (0.30, 1.12), (1.00, 1.35)]
for i, m in enumerate(minis):
    t_in = 0.18 + i * 0.07; t_go = 0.78 + i * 0.07
    fx_, fy = FAN[i]
    def fn(t, t_in=t_in, t_go=t_go, fx_=fx_, fy=fy, i=i):
        p = back((t - t_in) / 0.32, 1.8); q = eo((t - t_go) / 0.28)
        s = max(0.001, p * (1 - q)) if t >= t_in else 0.001
        x = lerp(fx_, -0.8, q); y = lerp(fy, 2.5, q); zz = lerp(0.55, 0.95, q) + 0.5 * math.sin(math.pi * q)
        return dict(loc=(x, y, zz), rot=(8, -6 + 4 * i, -8 + 5 * i), scale=s)
    animate(m, 0, NFR, fn)

def vp_fn(t):
    p = back((t - 1.12) / 0.32, 2.0)
    return dict(scale=max(0.001, p) if t >= 1.12 else 0.001)
animate(vp, 0, NFR, vp_fn)

def gb_fn(t):
    p = spring((t - TG) / 0.8, 1.3, 4.2); q = eo5((t - TG) / 0.9)
    zz = lerp(6.5, 0.95, p) + 0.06 * math.sin(t * 2.0)
    s = 0.001 if t < TG - 0.02 else 1.0
    return dict(loc=(1.22, 2.40, zz), rot=(lerp(-60, 8, q), lerp(200, 0, q), lerp(25, -6, q)), scale=s)
animate(gb_root, 0, NFR, gb_fn)

def cam_fn(t):
    a = math.radians(lerp(-5, 6, eio(t / 3.0))); d = lerp(8.9, 8.2, eio(t / 3.0)); el = math.radians(52)
    look = (0.05, 0.55, 0.4)
    return (look[0] + d * math.cos(el) * math.sin(a), look[1] - d * math.cos(el) * math.cos(a), look[2] + d * math.sin(el)), look
for f in range(-1, NFR + 2):
    l, k = cam_fn(f / FPS); aim(cam, l, k); cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)

def per_frame(t):
    p = eo((t - 0.80) / 0.62)
    num.data.body = str(int(round(456 * p)))
    s = 1.0 + 0.18 * max(0.0, 1 - abs(t - 1.42) / 0.12)
    num.scale = (s, s, s)

if __name__ == '__main__':
    out = sys.argv[1]
    nums_ = [a for a in sys.argv[2:] if a.lstrip('-').isdigit()]
    f0, f1, step = (int(nums_[0]), int(nums_[1]), int(nums_[2])) if len(nums_) >= 3 else (0, NFR - 1, 1)
    render_frames(out, f0, f1, per_frame, step)
