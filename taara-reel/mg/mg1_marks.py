"""MG1 (reel 6.92-10.45 s): answer sheets fly in and land as marks in a Taara marks-entry panel,
then each subject row is entered and checked.  Usage: python mg1_marks.py <outdir> [f0 f1 step] [preview]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from mglib import *

PREVIEW = 'preview' in sys.argv
NFR = 108
sc = reset(samples=10 if PREVIEW else 16, exposure=0.55)
sc.render.resolution_percentage = 40 if PREVIEW else 80
studio()

SUBJ = [('Mathematics', 'M', 92, EMERALD), ('Science', 'S', 88, GREEN), ('English', 'E', 95, '#2b7a62'),
        ('Social Studies', 'SS', 84, SAGE), ('Telugu', 'T', 97, '#16a34a')]
T0, T2 = 0.0, 2.03          # phase 2 (subject wise entry) starts at 2.03 s local

# ---------------------------------------------------------------- panel
root = empty('root', (0, 0, 0.55))
P = card('panel', 3.5, 4.75, 0.10, 0.24, '#f3f4f3', 0.32, 0.6, root)
z = 0.051
hdr = card('pill', 1.55, 0.30, 0.02, 0.15, EMERALD, 0.35, 0.4, P, (-0.88, 1.98, z))
text('pillt', 'EXAMS · UNIT TEST 2', 0.115, '#ffffff', 'pj7', hdr, (0, 0, 0.011), 'CENTER', spacing=1.08)
text('title', 'Class 8 – B', 0.33, INK, 'pj8', P, (-1.58, 1.45, z))
text('sub', 'Marks entry · subject wise', 0.15, SAGE, 'pj6', P, (-1.57, 1.12, z))
dot = circle('dot', 0.11, 0.03, GREEN, P, (1.42, 1.98, z))

rows = []; boxes = []; nums = []; checks = []; chips = []
for i, (name, ini, mk, col) in enumerate(SUBJ):
    y = 0.70 - i * 0.565
    r = card(f'row{i}', 3.08, 0.52, 0.05, 0.14, MINT2, 0.45, 0.2, P, (0, y, z + 0.03))
    ic = circle(f'ic{i}', 0.18, 0.04, col, r, (-1.30, 0, 0.03))
    text(f'ini{i}', ini, 0.15 if len(ini) == 1 else 0.12, '#ffffff', 'pj8', ic, (0, -0.005, 0.021), 'CENTER')
    text(f'nm{i}', name, 0.17, INK, 'pj7', r, (-1.03, 0, 0.026))
    b = card(f'box{i}', 0.78, 0.36, 0.05, 0.10, '#ffffff', 0.3, 0.5, r, (0.62, 0, 0.03))
    n = text(f'num{i}', '', 0.20, EMERALD, 'pj8', b, (-0.06, -0.005, 0.026), 'CENTER')
    text(f'of{i}', '/100', 0.10, SAGE, 'pj6', b, (0.24, -0.02, 0.026), 'CENTER')
    ck = check(f'ck{i}', 0.26, GREEN, r, (1.27, 0, 0.06), 0.026)
    rows.append(r); boxes.append(b); nums.append(n); checks.append(ck)

# progress bar
pb = card('pb', 3.08, 0.10, 0.03, 0.05, MINT, 0.5, 0.1, P, (0, -2.16, z + 0.01))
pf = card('pf', 3.08, 0.10, 0.035, 0.05, EMERALD, 0.35, 0.3, P, (0, -2.16, z + 0.02))
pft = text('pft', 'Saving…', 0.12, SAGE, 'pj6', P, (-1.54, -1.98, z))

# answer-sheet chips that fly in and land in the mark boxes
for i, (name, ini, mk, col) in enumerate(SUBJ):
    c = card(f'chip{i}', 0.95, 1.22, 0.025, 0.07, '#ffffff', 0.55, 0.15, None)
    card(f'chh{i}', 0.95, 0.20, 0.03, 0.07, col, 0.4, 0.2, c, (0, 0.51, 0.0))
    text(f'cht{i}', name.upper()[:9], 0.07, '#ffffff', 'pj8', c, (-0.40, 0.505, 0.017))
    bars(f'chb{i}_', c, -0.38, 0.22, [0.62, 0.70, 0.48, 0.66, 0.40], h=0.03, gap=0.11, col='#d9dfdc', z=0.014)
    sc_ = text(f'chs{i}', f'{mk}', 0.17, RED, 'mx9i', c, (0.22, -0.40, 0.015), 'CENTER')
    chips.append(c)

# ---------------------------------------------------------------- camera
focus = empty('focus', (0, 0, 0.6))
cam = camera((0, -7.6, 9.6), (0, 0.1, 0.4), lens=52, fstop=3.2, focus=focus)

# ---------------------------------------------------------------- animation
F = lambda s: int(round(s * FPS))

def panel_fn(t):
    p = spring((t - 0.0) / 0.75, 1.6, 4.5)
    loc = (lerp(0.6, 0.0, p), lerp(-7.0, 0.0, p), 0.55 + 0.04 * math.sin(t * 2.0))
    rot = (lerp(-45, 0, p), lerp(14, 0, p), lerp(-28, -9, p) + 1.5 * math.sin(t * 1.3))
    return dict(loc=loc, rot=rot)
animate(root, 0, NFR, panel_fn)

for i, r in enumerate(rows):
    t_in = 0.30 + i * 0.09
    base = r.location.copy()
    def fn(t, t_in=t_in, base=base):
        p = spring((t - t_in) / 0.55, 1.4, 5.0); q = clamp((t - t_in) / 0.05)
        return dict(loc=(base.x, base.y, base.z + lerp(1.6, 0.0, p)), scale=max(0.001, q) * lerp(0.86, 1.0, eo((t - t_in) / 0.4)))
    animate(r, 0, NFR, fn)

# chips: from off-screen in an arc, land in box i, shrink away; number pops
LAND = [0.80, 0.98, 1.16, 1.34, 1.52]
START = [(-4.5, 3.5, 3.5), (4.8, 2.5, 4.0), (-5.0, -1.0, 3.2), (5.2, -2.5, 3.6), (-3.0, -5.5, 4.2)]
def box_world(i, t):
    sc.frame_set(F(t)); return boxes[i].matrix_world.translation.copy()
land_pos = [box_world(i, LAND[i]) for i in range(5)]
for i, c in enumerate(chips):
    t_l = LAND[i]; t_s = t_l - 0.62; sx, sy, sz = START[i]; L = land_pos[i]
    def fn(t, t_l=t_l, t_s=t_s, sx=sx, sy=sy, sz=sz, L=L, i=i):
        p = eo((t - t_s) / (t_l - t_s))
        x = lerp(sx, L.x, p); y = lerp(sy, L.y, p); zz = lerp(sz, L.z + 0.12, p) + 1.2 * math.sin(math.pi * p)
        sh = 1.0 - eo((t - t_l + 0.06) / 0.14)
        s = max(0.001, lerp(1.0, 0.45, p) * sh) if t > t_s else 0.001
        return dict(loc=(x, y, zz), rot=(lerp(-55 + 20 * i, -9, p), lerp(40 - 18 * i, 0, p), lerp(-120 + 50 * i, -9, p)), scale=s)
    animate(c, 0, NFR, fn)

# check marks during phase 2, one row at a time
for i, ck in enumerate(checks):
    t_c = T2 + 0.10 + i * 0.24; base = ck.location.copy()
    def fn(t, t_c=t_c, base=base):
        p = back((t - t_c) / 0.30, 2.2)
        return dict(loc=(base.x, base.y, base.z + 0.25 * (1 - eo((t - t_c) / 0.3))), scale=max(0.001, p) if t >= t_c else 0.001)
    animate(ck, 0, NFR, fn)

# selection lift: the active row rises a little while it is being entered
for i, r in enumerate(rows):
    pass

# progress fill (scale x from left edge)
def pf_fn(t):
    p = eio((t - T2) / 1.35)
    return dict(loc=(-1.54 + 1.54 * max(p, 0.001), -2.16, z + 0.02), scale=(max(p, 0.001), 1, 1))
animate(pf, 0, NFR, pf_fn)

# camera: slow push + orbit, then push toward rows in phase 2
def cam_fn(t):
    a = math.radians(lerp(-7, 5, eio(t / 3.6))); d = lerp(12.6, 11.0, eio(t / 2.0)) - 0.8 * eio((t - T2) / 1.4)
    el = math.radians(lerp(50, 56, eio(t / 3.6)))
    look = (lerp(0.0, -0.30, eio((t - T2) / 1.4)), lerp(0.1, -0.30, eio((t - T2) / 1.4)), 0.45)
    loc = (look[0] + d * math.cos(el) * math.sin(a), look[1] - d * math.cos(el) * math.cos(a), look[2] + d * math.sin(el))
    return loc, look
for f in range(-1, NFR + 2):
    l, k = cam_fn(f / FPS); aim(cam, l, k); cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
focus.location = (0, -0.2, 0.6)

def per_frame(t):
    for i, n in enumerate(nums):
        n.data.body = f'{SUBJ[i][2]}' if t >= LAND[i] - 0.02 else '–'
        # little pop when the number lands
        s = 1.0 + 0.35 * max(0.0, 1 - (t - LAND[i]) / 0.18) if t >= LAND[i] - 0.02 else 1.0
        n.scale = (s, s, s)
    pft.data.body = 'All 5 subjects entered' if t > T2 + 1.35 else ('Entering marks…' if t > T2 else 'Collecting answer sheets…')

if __name__ == '__main__':
    out = sys.argv[1]
    nums_ = [a for a in sys.argv[2:] if a.lstrip('-').isdigit()]
    f0, f1, step = (int(nums_[0]), int(nums_[1]), int(nums_[2])) if len(nums_) >= 3 else (0, NFR - 1, 1)
    render_frames(out, f0, f1, per_frame, step)
