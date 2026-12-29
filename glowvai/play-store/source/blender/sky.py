# volumetric clouds, one bank per call
from lib import *
seed,W,H,S,out=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5];s=reset(W,H,S);s.cycles.volume_bounces=4;s.cycles.max_bounces=8
l=D.lights.new('s','SUN');l.energy=5;l.angle=.05;l.color=(1,.97,.9);o=D.objects.new('s',l);s.collection.objects.link(o);o.rotation_euler=(math.radians(38),math.radians(28),0)
cam((0,-20,-1.2),(0,0,0),6.4)
bpy.ops.mesh.primitive_cube_add(size=1);q=bpy.context.object;q.scale=(6.2,2.2,2.6);m=D.materials.new('v');m.use_nodes=True;t=m.node_tree;t.nodes.clear();N=t.nodes.new;K=t.links.new;q.data.materials.append(m)
ou=N('ShaderNodeOutputMaterial');v=N('ShaderNodeVolumePrincipled');K(v.outputs[0],ou.inputs['Volume']);v.inputs['Color'].default_value=(1,1,1,1);v.inputs['Anisotropy'].default_value=.35
tc=N('ShaderNodeTexCoord');ma=lambda op,a,b=None:(lambda n:(setattr(n,'operation',op),K(a,n.inputs[0]) if hasattr(a,'node') else setattr(n.inputs[0],'default_value',a),(K(b,n.inputs[1]) if hasattr(b,'node') else setattr(n.inputs[1],'default_value',b)) if b is not None else 0,n.outputs[0])[-1])(N('ShaderNodeMath'))
# union of soft balls
g=np.random.default_rng(seed);f=None;n=9
for i in range(n):
    x=(i/(n-1)*2-1)*2.1+g.normal(0,.12);r=(.32+.55*math.exp(-(x-g.normal(0,.5))**2/1.3))*g.uniform(.8,1.15);z=-.75+r*.75;d=N('ShaderNodeVectorMath');d.operation='DISTANCE';K(ob:=N('ShaderNodeMapping').outputs[0],d.inputs[0]) if 0 else K(tc.outputs['Object'],d.inputs[0]);d.inputs[1].default_value=(x/6.2,g.normal(0,.15)/2.2,z/2.6)
    # object coords of a scaled cube are 0..1: rescale by a mapping
    mp=N('ShaderNodeMapping');mp.inputs['Scale'].default_value=(6.2,2.2,2.6);K(tc.outputs['Object'],mp.inputs[0]);K(mp.outputs[0],d.inputs[0]);d.inputs[1].default_value=(x,g.normal(0,.15),z);e=ma('SUBTRACT',r,d.outputs['Value']);f=e if f is None else ma('SMOOTH_MAX',f,e)
ns=N('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=1.9;ns.inputs['Detail'].default_value=9;ns.inputs['Roughness'].default_value=.62;mp=N('ShaderNodeMapping');mp.inputs['Scale'].default_value=(6.2,2.2,2.6);mp.inputs['Location'].default_value=(seed*3.1,0,0);K(tc.outputs['Object'],mp.inputs[0]);K(mp.outputs[0],ns.inputs[0])
k=ma('ADD',f,ma('MULTIPLY',ma('SUBTRACT',ns.outputs[0],.52),1.7));k=ma('MULTIPLY',ma('MAXIMUM',k,0.),34.);K(ma('MINIMUM',k,16.),v.inputs['Density'])
s.cycles.volume_step_rate=2 if hasattr(s.cycles,'volume_step_rate') else 0
render(out)
