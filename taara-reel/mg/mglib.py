"""Small Blender (bpy) toolkit for the Taara reel's 3D motion graphics.

White studio floor, soft area lights, rounded glossy UI cards in Taara's palette, extruded type.
Animation is computed in Python (easing functions) and keyed every frame, so Cycles motion blur works.
"""
import bpy, math, os
from mathutils import Vector, Euler

ROOT = os.environ.get('REEL_ASSETS', '/tmp/claude-0/s/656709534057/scratchpad')
F2 = f'{ROOT}/fonts2'
W, H, FPS = 1080, 1920, 30

# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def eo5(x): x = clamp(x); return 1 - (1 - x) ** 5
def eio(x): x = clamp(x); return x * x * (3 - 2 * x)
def lerp(a, b, p): return a + (b - a) * p
def back(x, k=1.5):
    x = clamp(x); x -= 1; return x * x * ((k + 1) * x + k) + 1
def spring(x, f=2.2, d=5.0):
    """damped overshoot 0 -> 1"""
    x = max(0.0, x); return 1 - math.exp(-d * x) * math.cos(f * math.pi * x) if x < 3 else 1.0

# ---------------------------------------------------------------- colour
def lin(c):
    c = c / 255.0; return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
def hexc(h):
    h = h.lstrip('#'); return (lin(int(h[0:2], 16)), lin(int(h[2:4], 16)), lin(int(h[4:6], 16)), 1.0)

EMERALD, INK, GREEN, MINT, MINT2, SAGE, OFF = '#0e4b38', '#14241e', '#10b981', '#e2ece6', '#edf3ef', '#71877e', '#fbfbfa'
YELLOW, RED = '#e9f01d', '#d7261e'

_mats = {}
def mat(hexcol, rough=0.38, coat=0.35, metal=0.0, emit=0.0):
    key = (hexcol, rough, coat, metal, emit)
    if key in _mats: return _mats[key]
    m = bpy.data.materials.new(f'm{len(_mats)}'); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = hexc(hexcol)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Coat Roughness'].default_value = 0.08
    if emit:
        b.inputs['Emission Color'].default_value = hexc(hexcol); b.inputs['Emission Strength'].default_value = emit
    _mats[key] = m; return m

# ---------------------------------------------------------------- scene
def reset(samples=40, exposure=0.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear(); _fonts.clear()
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.cycles.samples = samples; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
    sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 2; sc.cycles.transparent_max_bounces = 4
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
    sc.render.fps = FPS
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    sc.view_settings.exposure = exposure
    sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.45
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'
    sc.render.threads_mode = 'AUTO'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = hexc('#ffffff'); bg.inputs['Strength'].default_value = 0.30
    return sc

def studio(floor_col='#f7f7f6', key=420, fill=110, rim=0, back=0):
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, 0))
    fl = bpy.context.active_object; fl.name = 'floor'
    fl.data.materials.append(mat(floor_col, rough=0.9, coat=0.0))
    def area(loc, power, size, rot):
        ld = bpy.data.lights.new('a', 'AREA'); ld.energy = power; ld.size = size; ld.color = (1, 0.985, 0.97)
        o = bpy.data.objects.new('L', ld); bpy.context.scene.collection.objects.link(o)
        o.location = loc; o.rotation_euler = Euler([math.radians(a) for a in rot]); return o
    area((-4.0, -2.0, 7.5), key, 4.5, (15, -30, 0))
    area((5.0, -4.0, 5.0), fill, 6.0, (45, 40, 0))
    area((0.0, 9.0, 7.0), back, 12.0, (-35, 0, 0))
    if rim: area((0, 6, 4), rim, 5.0, (-60, 0, 0))
    return fl

def camera(loc, look, lens=50, fstop=None, focus=None):
    cd = bpy.data.cameras.new('cam'); cd.lens = lens; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36
    o = bpy.data.objects.new('cam', cd); bpy.context.scene.collection.objects.link(o)
    bpy.context.scene.camera = o
    aim(o, loc, look)
    if fstop:
        cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
        if focus is not None: cd.dof.focus_object = focus
    return o

def aim(o, loc, look):
    o.location = Vector(loc)
    d = Vector(look) - Vector(loc)
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

# ---------------------------------------------------------------- geometry
def rrect_curve(name, w, h, r, depth, bevel, segs=10):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'
    cu.extrude = max(depth / 2 - bevel, 0.0); cu.bevel_depth = bevel; cu.bevel_resolution = 4
    sp = cu.splines.new('POLY'); pts = []
    r = min(r, w / 2, h / 2)
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(segs + 1):
            a = math.radians(a0 + 90 * i / segs); pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    sp.points.add(len(pts) - 1)
    for p, (x, y) in zip(sp.points, pts): p.co = (x, y, 0, 1)
    sp.use_cyclic_u = True
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o)
    return o

def card(name, w, h, d=0.06, r=0.12, col=OFF, rough=0.35, coat=0.5, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    """rounded slab in local XY, front face at +Z (d/2)."""
    o = rrect_curve(name, w, h, r, d, min(0.018, d / 3))
    o.data.materials.append(mat(col, rough, coat))
    if parent: o.parent = parent
    o.location = loc; o.rotation_euler = Euler([math.radians(a) for a in rot])
    return o

def circle(name, rad, d, col, parent=None, loc=(0, 0, 0), rough=0.3, coat=0.4):
    return card(name, 2 * rad, 2 * rad, d, rad, col, rough, coat, parent, loc)

_fonts = {}
def fnt(key):
    p = {'pj5': 'PJS-500', 'pj6': 'PJS-600', 'pj7': 'PJS-700', 'pj8': 'PJS-800', 'mx9': 'Montserrat-900',
         'mx9i': 'Montserrat-900i', 'mx8': 'Montserrat-800'}[key]
    if key not in _fonts: _fonts[key] = bpy.data.fonts.load(f'{F2}/{p}.ttf')
    return _fonts[key]

def text(name, body, size, col, font='pj7', parent=None, loc=(0, 0, 0), align='LEFT', valign='CENTER', extrude=0.004,
         bevel=0.0, rough=0.4, coat=0.2, spacing=1.0, emit=0.0):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.font = fnt(font); cu.size = size
    cu.align_x = align; cu.align_y = valign; cu.extrude = extrude; cu.bevel_depth = bevel; cu.bevel_resolution = 3
    cu.space_character = spacing
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat(col, rough, coat, emit=emit))
    if parent: o.parent = parent
    o.location = loc
    return o

def check(name, size, col, parent=None, loc=(0, 0, 0), thick=0.035):
    """3-D tube check mark."""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = thick; cu.bevel_resolution = 6
    cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); pts = [(-0.42, 0.02), (-0.12, -0.28), (0.45, 0.32)]
    sp.points.add(2)
    for p, (x, y) in zip(sp.points, pts): p.co = (x * size, y * size, 0, 1)
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat(col, 0.3, 0.3))
    if parent: o.parent = parent
    o.location = loc
    return o

def bars(prefix, parent, x0, y0, widths, h=0.035, gap=0.075, col='#dfe6e2', z=0.031):
    """grey placeholder text lines."""
    out = []
    for i, wd in enumerate(widths):
        out.append(card(f'{prefix}{i}', wd, h, 0.004, h / 2, col, 0.6, 0.0, parent, (x0 + wd / 2, y0 - i * gap, z)))
    return out

def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o)
    o.location = loc
    if parent: o.parent = parent
    return o

# ---------------------------------------------------------------- animation
def key(o, f, loc=None, rot=None, scale=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if rot is not None: o.rotation_euler = Euler([math.radians(a) for a in rot]); o.keyframe_insert('rotation_euler', frame=f)
    if scale is not None:
        o.scale = (scale, scale, scale) if isinstance(scale, (int, float)) else scale; o.keyframe_insert('scale', frame=f)

def animate(o, f0, f1, fn):
    """fn(t_seconds) -> dict(loc=..., rot=..., scale=...) ; keys every frame (plus one handle each side)."""
    for f in range(f0 - 1, f1 + 2):
        key(o, f, **fn(f / FPS))

def render_frames(outdir, f0, f1, per_frame=None, step=1):
    sc = bpy.context.scene; os.makedirs(outdir, exist_ok=True)
    for f in range(f0, f1 + 1, step):
        sc.frame_set(f)
        if per_frame: per_frame(f / FPS)
        sc.render.filepath = f'{outdir}/{f:04d}.png'
        bpy.ops.render.render(write_still=True)
