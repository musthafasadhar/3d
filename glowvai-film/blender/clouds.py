from lib import *
import sys
from mathutils import noise
sd=int(sys.argv[-1]); random.seed(sd)
reset(w=1100,h=640,spp=40,alpha=True,world=(.75,.85,1),ws=.55,look='AgX - Medium High Contrast')
m=mat('c',(.80,.81,.83),1)
mb=bpy.data.metaballs.new('m'); mb.resolution=.07; mb.render_resolution=.045; o=bpy.data.objects.new('m',mb); bpy.context.collection.objects.link(o)
W=[2.6,2.1,2.9][sd%3]
for i in range(64):
    x=random.gauss(0,W*.45); x=max(-W,min(W,x)); top=1.55*math.exp(-(x-(.4*(sd%3-1)))**2/(W*.75)**2)+.12*math.sin(x*4+sd)
    e=mb.elements.new(); e.co=(x,random.uniform(-.5,.5),random.uniform(0,max(.12,top))); e.radius=random.uniform(.38,.72)*(1-.35*abs(x)/W)
bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.convert(target='MESH'); o=bpy.context.object
for v in o.data.vertices: 
    if v.co.z<-.12: v.co.z=-.12+(v.co.z+.12)*.35
sub=o.modifiers.new('s','SUBSURF'); sub.levels=sub.render_levels=1; bpy.ops.object.modifier_apply(modifier='s')
o.data.update(); ns=[v.normal.copy() for v in o.data.vertices]
for v,n in zip(o.data.vertices,ns):
    p=v.co*1.0; d=0;a=.17;f=2.1
    for k in range(5): d+=a*(1-2*abs(noise.noise(p*f+Vector((sd*7,0,0))))); a*=.52; f*=2.05
    v.co+=n*(d-.08)
o.data.materials.clear(); o.data.materials.append(m)
for p in o.data.polygons:p.use_smooth=True
sun(.7,-.55,.2,3.4,.12,(1,.98,.94)); area(3,-3,-3,0,0,.5,3,40,(.6,.75,1))
cam(0,-14,.75,0,0,.72,50,ortho=6.6); bpy.context.scene.camera.data.sensor_fit='HORIZONTAL'; render('cloud%d'%sd)
