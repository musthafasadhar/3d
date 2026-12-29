import bpy,math,random,sys,os,numpy as np
from mathutils import Vector,Matrix
C=bpy.context;D=bpy.data
def reset(w,h,samples=48,pct=100):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=samples;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.03
    s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.max_bounces=6;s.cycles.transparent_max_bounces=6
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=pct;s.render.film_transparent=True;s.view_settings.view_transform='Khronos PBR Neutral';s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
    w_=D.worlds.new('w');s.world=w_;w_.use_nodes=True;n=w_.node_tree;bg=n.nodes['Background'] if 'Background' in n.nodes else n.nodes.new('ShaderNodeBackground')
    # soft studio: white top, sky blue horizon, white floor bounce
    tc=n.nodes.new('ShaderNodeTexCoord');sp=n.nodes.new('ShaderNodeSeparateXYZ');cr=n.nodes.new('ShaderNodeValToRGB');mr=n.nodes.new('ShaderNodeMapRange');mr.inputs[1].default_value=-1
    n.links.new(tc.outputs['Generated'],sp.inputs[0]);n.links.new(sp.outputs[2],mr.inputs[0]);n.links.new(mr.outputs[0],cr.inputs[0]);n.links.new(cr.outputs[0],bg.inputs[0])
    e=cr.color_ramp.elements;e[0].color=(.86,.93,1,1);e[0].position=.3;e[1].color=(1,1,1,1);e[1].position=.95;m=e.new(.55);m.color=(.35,.62,1,1)
    bg.inputs[1].default_value=.75
    o=n.nodes.get('World Output') or n.nodes.new('ShaderNodeOutputWorld');n.links.new(bg.outputs[0],o.inputs[0]);return s
def area(loc,size,power,color=(1,1,1),target=(0,0,0)):
    l=D.lights.new('a','AREA');l.size=size;l.energy=power;l.color=color;o=D.objects.new('a',l);bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
def lights(k=1,t=(0,0,0)):
    area((-4,-5,6),2.2,620*k,(1,.97,.92),t);area((5,-3,3),4,160*k,(.85,.92,1),t);area((2,5,5),2.5,480*k,(1,1,1),t)
def cam(loc,target,ortho=None,lens=70):
    c=D.cameras.new('c');o=D.objects.new('c',c);bpy.context.scene.collection.objects.link(o);bpy.context.scene.camera=o;o.location=loc;o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler();c.lens=lens
    if ortho:c.type='ORTHO';c.ortho_scale=ortho
    return o
def hx(h,a=1):
    h=h.lstrip('#');v=[int(h[i:i+2],16)/255 for i in(0,2,4)];return tuple(x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in v)+(a,)
def mat(name,col='#ffffff',rough=.4,metal=0,sss=0,sssr=(1,.4,.25),scale=.05,coat=0,sheen=0,img=None,bump=0,bscale=200,spec=.5):
    m=D.materials.new(name);m.use_nodes=True;t=m.node_tree;b=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED');I=b.inputs
    I['Base Color'].default_value=hx(col);I['Roughness'].default_value=rough;I['Metallic'].default_value=metal;I['Subsurface Weight'].default_value=sss;I['Subsurface Radius'].default_value=sssr;I['Subsurface Scale'].default_value=scale;I['Coat Weight'].default_value=coat;I['Coat Roughness'].default_value=.06;I['Sheen Weight'].default_value=sheen;I['Specular IOR Level'].default_value=spec
    if img:
        n=t.nodes.new('ShaderNodeTexImage');n.image=D.images.load(os.path.abspath(img),check_existing=True);t.links.new(n.outputs[0],I['Base Color'])
    if bump:
        n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=bscale;n.inputs['Detail'].default_value=3;q=t.nodes.new('ShaderNodeBump');q.inputs['Strength'].default_value=bump;q.inputs['Distance'].default_value=.02;t.links.new(n.outputs[0],q.inputs['Height']);t.links.new(q.outputs[0],I['Normal'])
    return m
def link(o,m=None):
    bpy.context.scene.collection.objects.link(o)
    if m:o.data.materials.append(m)
    return o
def act(o):
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
def smooth(o):
    o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));o.data.update()
def sph(loc,scale,m,rot=(0,0,0),seg=64):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,location=loc,rotation=rot);o=bpy.context.object;o.scale=scale;smooth(o);o.data.materials.append(m);return o
def sub(o,n=2):
    x=o.modifiers.new('s','SUBSURF');x.levels=x.render_levels=n;return x
def tube(pts,r,m,taper=None,res=10):
    c=D.curves.new('t','CURVE');c.dimensions='3D';c.bevel_depth=1;c.bevel_resolution=6;c.resolution_u=res;c.use_fill_caps=True;s=c.splines.new('BEZIER') if 0 else c.splines.new('NURBS');s.points.add(len(pts)-1)
    for i,p in enumerate(pts):s.points[i].co=(*p,1);s.points[i].radius=r*(taper(i/(len(pts)-1)) if taper else 1)
    s.use_endpoint_u=True;s.order_u=4;return link(D.objects.new('t',c),m)
def glyph(ch,font,size=1.0,depth=.02,vox=.022,path=None):
    c=D.curves.new('g','FONT')
    if path is None:c.body=ch;c.font=D.fonts.load(os.path.abspath(font),check_existing=True)
    c.size=size;c.align_x='CENTER';c.extrude=depth;c.resolution_u=8;o=link(D.objects.new('g',c));act(o);bpy.ops.object.convert(target='MESH');o=bpy.context.object
    r=o.modifiers.new('r','REMESH');r.mode='VOXEL';r.voxel_size=vox;bpy.ops.object.modifier_apply(modifier='r');bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY',center='BOUNDS');o.location=(0,0,0);return o
def inflate(o,press=8,frames=34,shrink=-.05,stiff=12,bend=.4,wrinkle=1):
    uv=o.data.uv_layers.new(name='uv');bb=np.array([v.co[:] for v in o.data.vertices]);mn,mx=bb.min(0),bb.max(0);S=max(mx-mn);lp=np.empty(len(o.data.loops),int);o.data.loops.foreach_get('vertex_index',lp);U=(bb[lp][:,:2]-mn[:2])/S;uv.data.foreach_set('uv',U.astype('f').ravel())
    act(o);m=o.modifiers.new('c','CLOTH');s=m.settings;s.quality=6;s.mass=.3;s.use_pressure=True;s.uniform_pressure_force=press;s.tension_stiffness=s.compression_stiffness=stiff;s.shear_stiffness=stiff/2;s.bending_stiffness=bend;s.shrink_min=shrink;s.effector_weights.gravity=0;s.air_damping=2;m.collision_settings.use_collision=False;m.point_cache.frame_end=frames
    sc=bpy.context.scene
    for f in range(1,frames+1):sc.frame_set(f)
    act(o);bpy.ops.object.modifier_apply(modifier='c');x=o.modifiers.new('sm','SMOOTH');x.factor=.5;x.iterations=2;sub(o,1);smooth(o);sc.frame_set(1);return o
def hair(roots,normals,length,m,seg=8,curl=0,freq=3,grav=0,rad=.004,clump=None,seed=0,flow=None,stiff=.5,var=.3):
    """roots Nx3; makes curve strands; curl = coil radius; flow=(N,3) direction mixed in along the strand"""
    g=np.random.default_rng(seed);N=len(roots);L=length*(1+g.uniform(-var,var,(N,1)));P=np.zeros((N,seg,3));P[:,0]=roots;d=normals.copy();a=g.normal(size=(N,3));a-= (a*d).sum(1,keepdims=True)*d;a/=np.linalg.norm(a,axis=1,keepdims=True)+1e-9;b=np.cross(d,a);ph=g.uniform(0,6.28,(N,1))
    if clump is not None:ph=clump[:,None]
    base=roots.copy()
    for i in range(1,seg):
        t=i/(seg-1)
        if flow is not None:d=d*(1-stiff*t)+flow*stiff*t
        d=d+np.array([0,0,-grav*t]);d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;base=base+d*L/(seg-1);th=ph+freq*6.28*t;P[:,i]=base+curl*min(1,t*2)*(a*np.cos(th)+b*np.sin(th))
    h=D.hair_curves.new('h');h.add_curves([seg]*N);h.points.foreach_set('position',P.astype('f').ravel());r=np.tile(np.linspace(1,.35,seg),N)*rad;h.points.foreach_set('radius',r.astype('f'));return link(D.objects.new('h',h),m)
def hairmat(col='#1a1210',rough=.35,var=.15):
    m=D.materials.new('hair');m.use_nodes=True;t=m.node_tree;b=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=hx(col);b.inputs['Roughness'].default_value=rough;b.inputs['Specular IOR Level'].default_value=.4
    i=t.nodes.new('ShaderNodeHairInfo');h=t.nodes.new('ShaderNodeHueSaturation');h.inputs['Color'].default_value=hx(col);mr=t.nodes.new('ShaderNodeMapRange');mr.inputs[3].default_value=1-var;mr.inputs[4].default_value=1+var*2;t.links.new(i.outputs['Random'],mr.inputs[0]);t.links.new(mr.outputs[0],h.inputs['Value']);t.links.new(h.outputs[0],b.inputs['Base Color']);return m
def scatter(o,n,seed=0,test=None):
    """area weighted points on an evaluated mesh, world space"""
    dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);me=e.to_mesh();me.calc_loop_triangles();M=np.array(o.matrix_world);V=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',V);V=V.reshape(-1,3)@M[:3,:3].T+M[:3,3];T=np.empty(len(me.loop_triangles)*3,int);me.loop_triangles.foreach_get('vertices',T);T=T.reshape(-1,3)
    a,b,c=V[T[:,0]],V[T[:,1]],V[T[:,2]];nr=np.cross(b-a,c-a);A=np.linalg.norm(nr,axis=1);nr/=A[:,None]+1e-12
    if test is not None:A=A*test((a+b+c)/3)
    g=np.random.default_rng(seed);k=g.choice(len(T),n,p=A/A.sum());u,v=g.random((2,n,1));f=(u+v)>1;u=np.where(f,1-u,u);v=np.where(f,1-v,v);P=a[k]+u*(b-a)[k]+v*(c-a)[k];e.to_mesh_clear();return P,nr[k]
def render(p):bpy.context.scene.render.filepath=os.path.abspath(p);bpy.ops.render.render(write_still=True)
