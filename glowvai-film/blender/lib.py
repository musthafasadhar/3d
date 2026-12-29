import bpy, sys, math, random
from mathutils import Vector
OUT=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../assets/sets/'
def reset(w=1080,h=1920,spp=48,alpha=False,world=(1,1,1),ws=.35,look='AgX - Medium High Contrast'):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; r=s.render
    r.engine='CYCLES'; s.cycles.samples=int(spp*.6); s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.06; s.cycles.use_denoising=True; s.cycles.max_bounces=5
    r.threads_mode='FIXED'; r.threads=2; r.resolution_x=w; r.resolution_y=h; r.resolution_percentage=int(__import__('os').environ.get('PCT','100')); r.film_transparent=alpha
    r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGBA' if alpha else 'RGB'
    s.view_settings.view_transform='AgX'
    try: s.view_settings.look=look
    except Exception: pass
    wd=bpy.data.worlds.new('w'); s.world=wd; wd.use_nodes=True; b=wd.node_tree.nodes['Background']; b.inputs[0].default_value=(*world,1); b.inputs[1].default_value=ws
    return s
def mat(name,col,rough=.5,metal=0,bump=0,scale=20,emit=0,var=0,coat=0,alpha=1,detail=6,stretch=(1,1,1),trans=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; p=nt.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value=(*col,1); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal
    p.inputs['Coat Weight'].default_value=coat; p.inputs['Transmission Weight'].default_value=trans
    if emit: p.inputs['Emission Color'].default_value=(*col,1); p.inputs['Emission Strength'].default_value=emit
    if bump or var:
        tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=stretch
        n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail
        nt.links.new(tc.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],n.inputs['Vector'])
        if bump:
            b=nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=bump; b.inputs['Distance'].default_value=.02
            nt.links.new(n.outputs[0],b.inputs['Height']); nt.links.new(b.outputs[0],p.inputs['Normal'])
        if var:
            mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.3; mr.inputs[2].default_value=.7; mr.inputs[3].default_value=1-var; mr.inputs[4].default_value=1+var
            h=nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Color'].default_value=(*col,1)
            n2=nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=scale/8; n2.inputs['Detail'].default_value=8
            nt.links.new(mp.outputs[0],n2.inputs['Vector']); nt.links.new(n2.outputs[0],mr.inputs[0]); nt.links.new(mr.outputs[0],h.inputs['Value']); nt.links.new(h.outputs[0],p.inputs['Base Color'])
    return m
def box(x,y,z,sx,sy,sz,m,bev=.01,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z),rotation=rot); o=bpy.context.object; o.scale=(sx,sy,sz)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3
    o.data.materials.append(m); return o
def cyl(x,y,z,r,d,m,rot=(0,0,0),v=48,bev=0,r2=None):
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d,location=(x,y,z),rotation=rot,vertices=v)
    else: bpy.ops.mesh.primitive_cone_add(radius1=r,radius2=r2,depth=d,location=(x,y,z),rotation=rot,vertices=v)
    o=bpy.context.object; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth=len(p.vertices)==4
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3; b.limit_method='ANGLE'
    return o
def sph(x,y,z,sx,sy,sz,m,rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1,location=(x,y,z),rotation=rot,segments=48,ring_count=24); o=bpy.context.object; o.scale=(sx,sy,sz); o.data.materials.append(m)
    for p in o.data.polygons:p.use_smooth=True
    return o
def area(x,y,z,tx,ty,tz,size,power,col=(1,1,1)):
    l=bpy.data.lights.new('a','AREA'); l.energy=power; l.size=size; l.color=col; o=bpy.data.objects.new('a',l); bpy.context.collection.objects.link(o)
    o.location=(x,y,z); o.rotation_euler=(Vector((tx,ty,tz))-Vector((x,y,z))).to_track_quat('-Z','Y').to_euler(); return o
def sun(rx,ry,rz,e,ang=.05,col=(1,1,1)):
    l=bpy.data.lights.new('s','SUN'); l.energy=e; l.angle=ang; l.color=col; o=bpy.data.objects.new('s',l); bpy.context.collection.objects.link(o); o.rotation_euler=(rx,ry,rz)
def cam(x,y,z,tx,ty,tz,lens=50,ortho=0,dof=None):
    c=bpy.data.cameras.new('c'); c.lens=lens; c.sensor_fit='VERTICAL'; c.sensor_height=36
    if ortho: c.type='ORTHO'; c.ortho_scale=ortho
    o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o); o.location=(x,y,z)
    o.rotation_euler=(Vector((tx,ty,tz))-Vector((x,y,z))).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.camera=o
    if dof: c.dof.use_dof=True; c.dof.focus_distance=dof[0]; c.dof.aperture_fstop=dof[1]
    return o
def render(n): bpy.context.scene.render.filepath=OUT+n+'.png'; bpy.ops.render.render(write_still=True); print('RENDERED',n,flush=True)
def text(s,x,y,z,size,m,font=None,ext=.02,rot=(math.pi/2,0,0),bev=.0):
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.size=size; c.extrude=ext; c.bevel_depth=bev; c.align_x='CENTER'
    if font: c.font=bpy.data.fonts.load(font)
    o=bpy.data.objects.new('t',c); bpy.context.collection.objects.link(o); o.location=(x,y,z); o.rotation_euler=rot; c.materials.append(m); return o
