from lib import *
import sys
k=sys.argv[-1]
def base(w,h,ws=.6): reset(w=w,h=h,spp=48,alpha=True,world=(.85,.92,1),ws=ws)
def lights(p=1): area(-3,-5,5,0,0,0,2.5,420*p); area(4,-3,2,0,0,0,2,200*p,(.75,.87,1)); area(0,3,4,0,0,0,2,200*p)
if k=='laptop':
    base(1000,760); A=mat('a',(.62,.63,.65),.3,1,bump=.03,scale=200); D=mat('d',(.05,.05,.05),.5); L=mat('l',(.85,.9,1),emit=1.5)
    box(0,0,0,3.3,.05,2.15,A,.09); box(0,.35,-1.12,3.3,.9,.09,A,.04); cyl(0,.03,-1.08,.05,2.9,D,(0,math.pi/2,0)); lights(); area(0,-6,-2,0,0,0,2,90)
    cam(0,-9,.25,0,0,-.03,60,ortho=3.55); bpy.context.scene.camera.data.sensor_fit='HORIZONTAL'
if k=='icon':
    base(900,900); B=mat('b',(.0,.06,.95),.18,coat=1); o=box(0,0,0,2,.42,2,B,0); o.modifiers.new('x','BEVEL'); m=o.modifiers[0]; m.width=.2; m.segments=10
    # rounded-square: extruded curve
    bpy.data.objects.remove(o); c=bpy.data.curves.new('c','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=.17; c.bevel_depth=.07; c.bevel_resolution=8; sp=c.splines.new('POLY'); P=[]
    for i in range(160): a=2*math.pi*i/160; e=2/4.6; P.append((math.copysign(abs(math.cos(a))**e,math.cos(a))*.95,math.copysign(abs(math.sin(a))**e,math.sin(a))*.95))
    sp.points.add(159); [setattr(sp.points[i],'co',(*p,0,1)) for i,p in enumerate(P)]; sp.use_cyclic_u=True
    o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o); o.rotation_euler=(math.pi/2,0,0); c.materials.append(B)
    lights(.8); area(-1.5,-2.2,2.6,0,0,.3,1.1,60); cam(0,-9,0,0,0,0,60,ortho=2.5)
if k=='pin':
    base(400,560); R=mat('r',(.85,.03,.03),.18,coat=1); W=mat('w',(1,1,1),.3); sph(0,0,1.15,.62,.62,.62,R); cyl(0,0,.42,.02,1.1,R,r2=.52,v=96); sph(0,-.5,1.18,.25,.16,.25,W); lights(); cam(0,-9,.8,0,0,.78,50,ortho=2.2)
if k=='bulb':
    base(500,500); G=mat('g',(1,.72,.12),.1,emit=2.4); S=mat('s',(.7,.7,.72),.25,1); sph(0,0,.35,.6,.6,.62,G); cyl(0,0,-.25,.24,.35,G,r2=.48); 
    for i in range(4): cyl(0,0,-.47-i*.09,.25,.07,S,bev=.02)
    lights(); cam(0,-9,0,0,0,.05,50,ortho=2.0)
if k=='map':
    import json; reset(w=1080,h=1080,spp=48,alpha=True,world=(.7,.85,1),ws=.5); P=json.load(open('map.json')); cols={'ap':(.0,.10,.95),'ts':(.80,.86,.95)}
    for n,subs in P.items():
        c=bpy.data.curves.new(n,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=.12; c.bevel_depth=.018; c.bevel_resolution=3
        for s in subs:
            sp=c.splines.new('POLY'); sp.points.add(len(s)-1); sp.use_cyclic_u=True
            for i,p in enumerate(s): sp.points[i].co=(*p,0,1)
        o=bpy.data.objects.new(n,c); bpy.context.collection.objects.link(o); o.location=(0,0,.14 if n=='ap' else .1); c.materials.append(mat(n,cols[n],.45,bump=.25,scale=35,coat=.3,var=.05))
    pl=box(0,0,-.05,30,30,.02,mat('p',(1,1,1),1),0); pl.is_shadow_catcher=True
    sun(.65,-.6,0,3.2,.12); area(3,-4,5,0,0,0,3,160,(.7,.85,1)); cam(0,-4.4,9.2,0,-.08,0,50,ortho=5.2)
render(k)
