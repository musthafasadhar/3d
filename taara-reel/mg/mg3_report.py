"""MG3 (reel 14.75-17.45 s): a report card flies into a phone showing Taara's parent portal,
the report populates and a 'sent to parents' notification drops in."""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from mglib import *

PREVIEW = 'preview' in sys.argv
NFR = 84
sc = reset(samples=10 if PREVIEW else 16, exposure=0.55)
sc.render.resolution_percentage = 40 if PREVIEW else 80
studio(back=260)

T_IN, T_DOC, T_ROWS, T_NOTE = 0.0, 0.55, 1.20, 1.74
# ---------------------------------------------------------------- phone
root = empty('root', (0, 0, 0.9))
body = card('body', 2.10, 4.30, 0.24, 0.36, '#1b2a24', 0.18, 1.0, root)
scr = card('scr', 1.94, 4.14, 0.02, 0.29, '#fbfbfa', 0.3, 0.6, body, (0, 0, 0.125))
card('isl', 0.52, 0.13, 0.01, 0.065, '#0b0f0d', 0.3, 0.5, scr, (0, 1.89, 0.012))
zs = 0.012
hd = card('hd', 1.80, 0.92, 0.02, 0.18, EMERALD, 0.35, 0.5, scr, (0, 1.32, zs))
text('hd1', 'Parent portal', 0.10, '#bfe3d3', 'pj7', hd, (-0.76, 0.24, 0.011))
text('hd2', 'Aarav Kumar', 0.19, '#ffffff', 'pj8', hd, (-0.76, 0.01, 0.011))
text('hd3', 'Class 8 – B  ·  Roll 14', 0.095, '#bfe3d3', 'pj6', hd, (-0.76, -0.22, 0.011))
av = circle('av', 0.20, 0.02, '#e2ece6', hd, (0.62, 0.05, 0.012))
text('avt', 'AK', 0.11, EMERALD, 'pj8', av, (0, -0.003, 0.011), 'CENTER')
text('rc', 'Report card · Unit Test 2', 0.115, INK, 'pj8', scr, (-0.86, 0.66, zs))
GR = [('Mathematics', 'A+'), ('Science', 'A'), ('English', 'A+'), ('Social Studies', 'A'), ('Telugu', 'A+')]
rows = []
for i, (nm, g) in enumerate(GR):
    r = card(f'r{i}', 1.76, 0.36, 0.02, 0.10, '#e2ece6', 0.45, 0.2, scr, (0, 0.33 - i * 0.43, zs + 0.01))
    text(f'rn{i}', nm, 0.115, INK, 'pj7', r, (-0.76, 0, 0.011))
    gc = card(f'g{i}', 0.40, 0.22, 0.02, 0.11, EMERALD if g == 'A+' else GREEN, 0.35, 0.4, r, (0.60, 0, 0.012))
    text(f'gt{i}', g, 0.11, '#ffffff', 'pj8', gc, (0, -0.004, 0.011), 'CENTER')
    rows.append(r)
pct = card('pct', 1.76, 0.42, 0.02, 0.12, '#ffffff', 0.3, 0.5, scr, (0, -1.83, zs + 0.01))
text('pct1', 'Overall', 0.10, SAGE, 'pj7', pct, (-0.76, 0, 0.011))
text('pct2', '91.2 %', 0.17, EMERALD, 'pj8', pct, (0.74, -0.005, 0.011), 'RIGHT')

# ---------------------------------------------------------------- flying report-card paper
doc = card('doc', 1.55, 2.05, 0.02, 0.06, '#ffffff', 0.6, 0.1)
card('dh', 1.55, 0.34, 0.025, 0.06, EMERALD, 0.4, 0.3, doc, (0, 0.86, 0.0))
text('dht', 'REPORT CARD', 0.10, '#ffffff', 'pj8', doc, (-0.62, 0.855, 0.016), spacing=1.1)
bars('db', doc, -0.62, 0.45, [1.0, 0.85, 1.1, 0.7, 1.0, 0.9, 0.6], h=0.035, gap=0.15, col='#d9dfdc', z=0.012)
dg = card('dg', 0.46, 0.30, 0.02, 0.15, GREEN, 0.4, 0.3, doc, (0.40, -0.75, 0.012))
text('dgt', 'A+', 0.14, '#ffffff', 'pj8', dg, (0, -0.004, 0.011), 'CENTER')

# ---------------------------------------------------------------- notification
note = card('note', 2.55, 0.66, 0.08, 0.20, '#ffffff', 0.25, 0.8)
ic = card('nic', 0.40, 0.40, 0.05, 0.11, EMERALD, 0.3, 0.6, note, (-1.0, 0, 0.045))
text('nit', 'T', 0.22, '#ffffff', 'pj8', ic, (0, -0.005, 0.026), 'CENTER')
text('nt1', 'Taara ERP  ·  now', 0.085, SAGE, 'pj7', note, (-0.70, 0.12, 0.041))
text('nt2', 'Report card sent to parents', 0.125, INK, 'pj8', note, (-0.70, -0.09, 0.041))
nck = check('nck', 0.18, GREEN, note, (1.06, 0, 0.06), 0.02)

# ---------------------------------------------------------------- camera
focus = empty('focus', (0, 0, 1.0))
cam = camera((0, -7.0, 8.5), (0, 0, 0.6), lens=45, fstop=3.5, focus=focus)

def root_fn(t):
    p = spring((t - T_IN) / 0.8, 1.3, 4.5)
    return dict(loc=(lerp(1.2, 0.15, p), lerp(-6.0, -0.15, p), 0.9 + 0.05 * math.sin(t * 2.1)),
                rot=(lerp(-55, 14, p), lerp(-25, 3, p), lerp(35, -10, p) + 1.5 * math.sin(t * 1.2)))
animate(root, 0, NFR, root_fn)

for i, r in enumerate(rows):
    t_r = T_ROWS + i * 0.07; base = r.location.copy()
    def fn(t, t_r=t_r, base=base):
        p = back((t - t_r) / 0.30, 1.8)
        return dict(loc=(base.x, base.y, base.z + 0.15 * (1 - eo((t - t_r) / 0.3))), scale=max(0.001, p) if t >= t_r else 0.001)
    animate(r, 0, NFR, fn)

def doc_target(t):
    sc.frame_set(int(round(t * FPS))); return scr.matrix_world.translation.copy()
D = doc_target(T_DOC + 0.55)
def doc_fn(t):
    p = eo((t - T_DOC) / 0.55); gone = t > T_DOC + 0.58
    x = lerp(-3.8, D.x, p); y = lerp(3.0, D.y, p); zz = lerp(4.5, D.z + 0.2, p) + 0.8 * math.sin(math.pi * p)
    s = 0.001 if (t < T_DOC or gone) else lerp(1.0, 0.75, p)
    return dict(loc=(x, y, zz), rot=(lerp(-30, 14, p), lerp(50, 3, p), lerp(60, -10, p)), scale=s)
animate(doc, 0, NFR, doc_fn)

def note_fn(t):
    p = spring((t - T_NOTE) / 0.7, 1.4, 4.8)
    s = 0.001 if t < T_NOTE else 1.0
    return dict(loc=(0.45, lerp(5.5, 2.55, p), lerp(3.4, 1.95, p)), rot=(lerp(40, 16, p), 0, lerp(8, -6, p)), scale=s)
animate(note, 0, NFR, note_fn)

def nck_fn(t):
    p = back((t - T_NOTE - 0.35) / 0.3, 2.2)
    return dict(scale=max(0.001, p) if t >= T_NOTE + 0.35 else 0.001)
animate(nck, 0, NFR, nck_fn)

def cam_fn(t):
    a = math.radians(lerp(8, -4, eio(t / 2.8))); d = lerp(10.0, 8.9, eio(t / 2.8)); el = math.radians(lerp(52, 56, eio(t / 2.8)))
    look = (0.1, 0.25, 0.8)
    return (look[0] + d * math.cos(el) * math.sin(a), look[1] - d * math.cos(el) * math.cos(a), look[2] + d * math.sin(el)), look
for f in range(-1, NFR + 2):
    l, k = cam_fn(f / FPS); aim(cam, l, k); cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)

def per_frame(t):
    pass

if __name__ == '__main__':
    out = sys.argv[1]
    nums_ = [a for a in sys.argv[2:] if a.lstrip('-').isdigit()]
    f0, f1, step = (int(nums_[0]), int(nums_[1]), int(nums_[2])) if len(nums_) >= 3 else (0, NFR - 1, 1)
    render_frames(out, f0, f1, per_frame, step)
