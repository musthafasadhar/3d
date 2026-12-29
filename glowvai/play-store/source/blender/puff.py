from lib import *
W,H,S,out=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4];reset(W,H,S);lights(1.15);cam((0,-11,.5),(0,0,-.10),3.5)
bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=64);b=bpy.context.object;n=len(b.data.vertices);v=np.empty(n*3,'f');b.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);z=v[:,2];k=.80+.16*np.clip(-z,-1,1)-.10*z*z;v[:,0]*=k*1.02;v[:,1]*=k*.95;b.data.vertices.foreach_set('co',v.ravel());smooth(b);b.data.materials.append(mat('b','#E8A800',.9));bpy.context.view_layer.update()
hm=hairmat('#FFCF1C',.65,.10);er=.255;E=[np.array([s*.30,-.66,.26]) for s in(-1,1)]
def T(c):
    m=np.ones(len(c))
    for e in E:m*=(np.hypot(c[:,0]-e[0],c[:,2]-e[2])>er*1.02)|(c[:,1]>0)
    m*=~((np.abs(c[:,0])<.13)&(np.abs(c[:,2]-.02)<.06)&(c[:,1]<0));return m
P,N=scatter(b,64000,1,T);hair(P,N,.21,hm,seg=8,curl=.02,freq=1.3,grav=.32,rad=.0042,seed=2)
# wings
for s in(-1,1):
    w=sph((s*.93,-.10,-.22),(.17,.27,.44),b.data.materials[0],(math.radians(8),math.radians(s*-20),0));bpy.context.view_layer.update();P,N=scatter(w,15000,4);hair(P,N,.17,hm,seg=7,curl=.018,freq=1.2,grav=.5,rad=.0042,seed=5)
rim=mat('rim','#2E7D32',.35,coat=.5);fl=mat('fl','#CFEFA0',.25,sss=.4,sssr=(.6,1,.4),scale=.08,coat=.7,bump=.15,bscale=40);core=mat('core','#E6F8C4',.2,sss=.4,coat=.8);seed=mat('sd','#F7FBDD',.25,coat=.6)
for i,e in enumerate(E):
    R=Matrix.Translation(Vector(e+np.array([0,-.10,0])))@Matrix.Rotation(math.radians(-10 if i else 8),4,'Z')@Matrix.Rotation(math.radians(90-12),4,'X')
    def cy(r,h,m,z=0,bv=.012):
        bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=r,depth=h);q=bpy.context.object;q.matrix_world=R@Matrix.Translation((0,0,z));x=q.modifiers.new('b','BEVEL');x.width=bv;x.segments=4;x.limit_method='ANGLE';smooth(q);q.data.materials.append(m)
    cy(.285,.085,rim);cy(.268,.092,fl);cy(.165,.098,core)
    for j in range(15):
        a=j/15*6.283+i*.2;rr=.105+.022*(j%2);q=sph((0,0,0),(.030,.0125,.008),seed,seg=20);q.matrix_world=R@Matrix.Translation((rr*math.cos(a),rr*math.sin(a),.050))@Matrix.Rotation(a,4,'Z')@Matrix.Diagonal((.030,.0125,.008,1))
bk=mat('beak','#FF7A2E',.35,sss=.2,scale=.05);sph((0,-.92,.05),(.135,.17,.07),bk);tube([(x,-.93+abs(x)*.5,-.06+2.2*x*x) for x in np.linspace(-.17,.17,9)],.016,mat('mth','#7A2A12',.5),lambda t:.4+.6*math.sin(math.pi*t))
for s in(-1,1):
    tube([(s*.30,-.05,-.9),(s*.31,-.08,-1.30)],.055,bk)
    for a in(-32,0,32):r=math.radians(a);tube([(s*.31,-.08,-1.32),(s*.31+.12*math.sin(r),-.08-.14*math.cos(r),-1.33),(s*.31+.21*math.sin(r),-.08-.27*math.cos(r),-1.36)],.052,bk)
render(out)
