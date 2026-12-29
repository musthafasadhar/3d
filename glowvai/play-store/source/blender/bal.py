from lib import *
# name w h samples out
k,W,H,S,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5];reset(W,H,S);lights(1.1)
M900='M900.ttf'
def up(o,rx=0,ry=0,rz=0):o.rotation_euler=(math.radians(90+rx),math.radians(ry),math.radians(rz))
if k in 'GLOW':
    cam((0,-9,.3),(0,0,0),1.02);o=glyph(k,M900,1.45,vox=.02);inflate(o,press=9,shrink=-.05)
    m={'G':mat('g','#FF2E93',.2,coat=.7),'L':mat('l','#FF6A13',.2,coat=.7),'O':mat('o','#ffffff',.2,coat=.6,img='p_dots.png'),'W':mat('w','#ffffff',.22,coat=.5,img='p_face.png')}[k];o.data.materials.append(m);up(o,-4,0,{'G':-12,'L':14,'O':-10,'W':12}[k])
elif k=='pin':
    cam((0,-9,.6),(0,0,0),2.5);c=D.curves.new('g','CURVE');c.dimensions='2D';c.fill_mode='BOTH';s=c.splines.new('POLY');P=[(.72*math.cos(a),.72*math.sin(a)+.3) for a in np.linspace(math.radians(-28),math.radians(208),50)]+[(-.10,-.98),(0,-1.04),(.10,-.98)];s.points.add(len(P)-1)
    for i,p in enumerate(P):s.points[i].co=(*p,0,1)
    s.use_cyclic_u=True;h=c.splines.new('POLY');Q=[(.27*math.cos(-a),.27*math.sin(-a)+.3) for a in np.linspace(0,6.283,40,endpoint=False)];h.points.add(len(Q)-1)
    for i,p in enumerate(Q):h.points[i].co=(*p,0,1)
    h.use_cyclic_u=True;c.extrude=.02;o=link(D.objects.new('p',c));act(o);bpy.ops.object.convert(target='MESH');o=bpy.context.object;r=o.modifiers.new('r','REMESH');r.mode='VOXEL';r.voxel_size=.026;bpy.ops.object.modifier_apply(modifier='r');inflate(o,press=7);o.data.materials.append(mat('m','#0050FF',.17,coat=.7));up(o,-4,0,-16)
elif k in('frame','rupee'):
    if k=='rupee':
        cam((0,-9,1.2),(0,0,0),2.35);R=Matrix.Rotation(math.radians(24),4,'Z')@Matrix.Rotation(math.radians(82),4,'X');gold=mat('gd','#FFBE1A',.2,1);g2=mat('gd2','#F29A00',.28,1)
        bpy.ops.mesh.primitive_cylinder_add(vertices=128,radius=.92,depth=.20);q=bpy.context.object;x=q.modifiers.new('b','BEVEL');x.width=.05;x.segments=6;x.limit_method='ANGLE';smooth(q);q.data.materials.append(g2);q.matrix_world=R
        bpy.ops.mesh.primitive_torus_add(major_radius=.86,minor_radius=.075,major_segments=128,minor_segments=24);q=bpy.context.object;smooth(q);q.data.materials.append(gold);q.matrix_world=R@Matrix.Translation((0,0,.10))
        c=D.curves.new('g','FONT');c.body='₹';c.font=D.fonts.load(os.path.abspath('rup.ttf'));c.size=1.55;c.extrude=.05;c.bevel_depth=.028;c.bevel_resolution=5;c.align_x='CENTER';o=link(D.objects.new('r',c),gold);act(o);bpy.ops.object.convert(target='MESH');o=bpy.context.object;bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY',center='BOUNDS');o.matrix_world=R@Matrix.Translation((0,0,.15))
    else:
        cam((0,-12,0),(0,0,0),2.62)   # balloon ring, opening = phone 1.0 x 2.06
        w,h=.62,1.10;r=.26;pts=[]
        for cx,cy,a0 in((w-r,h-r,0),(-w+r,h-r,90),(-w+r,-h+r,180),(w-r,-h+r,270)):
            pts+=[(cx+r*math.cos(math.radians(a0+t)),0,cy+r*math.sin(math.radians(a0+t))) for t in range(0,91,15)]
        c=D.curves.new('t','CURVE');c.dimensions='3D';c.bevel_depth=.085;c.bevel_resolution=10;s=c.splines.new('POLY');s.points.add(len(pts)-1)
        for i,p in enumerate(pts):s.points[i].co=(*p,1)
        s.use_cyclic_u=True;o=link(D.objects.new('t',c));act(o);bpy.ops.object.convert(target='MESH');o=bpy.context.object
        x=o.modifiers.new('r','REMESH');x.mode='VOXEL';x.voxel_size=.02;bpy.ops.object.modifier_apply(modifier='r');smooth(o)
        tx=D.textures.new('n','CLOUDS');tx.noise_scale=.16;d=o.modifiers.new('d','DISPLACE');d.texture=tx;d.strength=.035;sub(o,1)
        m=mat('m','#ffffff',.2,coat=.6);t=m.node_tree;b=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED');n=t.nodes.new('ShaderNodeTexImage');n.image=D.images.load(os.path.abspath('p_dots.png'));n.projection='BOX';n.projection_blend=.2;g=t.nodes.new('ShaderNodeTexCoord');mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1.7,1.7,1.7);t.links.new(g.outputs['Object'],mp.inputs[0]);t.links.new(mp.outputs[0],n.inputs[0]);t.links.new(n.outputs[0],b.inputs['Base Color']);o.data.materials.append(m)
render(out)
