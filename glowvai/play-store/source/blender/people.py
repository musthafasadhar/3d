from lib import *
from mathutils.bvhtree import BVHTree
def lerp(a,b,t):return a+(b-a)*t
def ss(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def head(skin,blush,jaw=1.0,top=.86,long=1.0,W=.66):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=160,ring_count=110);o=bpy.context.object;n=len(o.data.vertices);v=np.empty(n*3,'f');o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);z=v[:,2].copy()
    # squarer ellipsoid: full jaw, narrower crown
    k=lerp(jaw,top,ss(-.7,.9,z));r=np.sqrt(v[:,0]**2+v[:,1]**2);sq=np.where(r>1e-6,np.clip((1-np.abs(z)**2.7),0,1)**(1/2.35)/np.maximum(r,1e-6),0)
    v[:,0]*=sq*k*W;v[:,1]*=sq*k*W*.92;v[:,2]=z*.98*long
    v[:,1]-=.05*ss(.1,-.8,z)*(v[:,1]<0)
    o.data.vertices.foreach_set('co',v.ravel());smooth(o)
    a=o.data.color_attributes.new('c','FLOAT_COLOR','POINT');s=np.array(hx(skin));b=np.array(hx(blush));col=np.tile(s,(n,1))
    f=v[:,1]<0;m=np.zeros(n)
    for sx in(-1,1):m+=.75*np.exp(-(((v[:,0]-sx*.40)/.17)**2+((v[:,2]+.13)/.13)**2))*f
    m+=.25*np.exp(-((v[:,0]/.2)**2+((v[:,2]-.02)/.2)**2))*f;m=np.clip(m,0,1)[:,None];col=col*(1-m)+b*m;a.data.foreach_set('color',col.astype('f').ravel())
    mt=mat('skin',skin,.46,sss=.18,scale=.06,bump=.12,bscale=55,spec=.4);t=mt.node_tree;at=t.nodes.new('ShaderNodeVertexColor');at.layer_name='c';pb=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED');t.links.new(at.outputs[0],pb.inputs['Base Color']);o.data.materials.append(mt)
    bpy.context.view_layer.update();bv=BVHTree.FromPolygons([tuple(p) for p in v],[tuple(p.vertices) for p in o.data.polygons]);return o,bv
def front(bv,x,z,off=0):
    p,n,_,_=bv.ray_cast(Vector((x,-4,z)),Vector((0,1,0)));return np.array(p+n*off),np.array(n)
def line(bv,pts,r,m,off=.004,taper=None):return tube([front(bv,x,z,off)[0] for x,z in pts],r,m,taper)
def brows(bv,hm,x0=.13,x1=.40,z=.38,arch=.05,thick=.028,seed=5,raise_=(0,0),n=420,L=.085):
    g=np.random.default_rng(seed);R=[];N=[];F=[]
    for i,s in enumerate((-1,1)):
        t=g.random(n);x=s*lerp(x0,x1,t);zz=z+raise_[i]+arch*np.sin(t*2.2)-.03*t+g.normal(0,1,n)*thick*(1-.55*t)
        for a,b,c in zip(x,zz,t):
            p,q=front(bv,a,b,.0);R.append(p);N.append(q);F.append((s*1.0,-.12,.25-.5*c))
    return hair(np.array(R),np.array(N),L,hm,seg=6,rad=.0042,flow=np.array(F),stiff=1.6,seed=seed)
def ear(skinm,x,z=.02,s=1,tone=None):
    g=(1 if x>0 else -1);o=sph((x,.04,z),(.075*s,.13*s,.175*s),skinm,(0,0,g*math.radians(28)));i=sph((x+g*.028,-.045,z),(.05*s,.075*s,.105*s),tone,(0,0,g*math.radians(28)));return o
def eyes(bv,style,white=None,look=(0,0),x=.225,z=.16,r=.115):
    blk=mat('blk','#120c0a',.08,coat=1);w=mat('w','#ffffff',.18,coat=.5);irm=mat('iris','#4a2a18',.15,coat=1)
    for s in(-1,1):
        if style=='happy':line(bv,[(s*x+r*1.05*math.cos(a),z-.03+r*.85*math.sin(a)) for a in np.linspace(math.pi*.96,math.pi*.04,9)],.017,blk,.006,lambda t:.45+.55*math.sin(math.pi*t))
        elif style=='dot':p,n=front(bv,s*x,z);sph(p+n*.012,(.066,.05,.084),blk);q=p+np.array([-.022,-.052,.034]);sph(q,(.014,.008,.016),mat('hl','#ffffff',.3))
        else:
            p,n=front(bv,s*x,z);c=np.array([p[0],p[1]+r*.45,p[2]]);sph(c,(r,r,r*1.12),w);d=np.array([look[0],-1,look[1]]);d/=np.linalg.norm(d)
            q=c+d*r*.90;e=Vector(-d).to_track_quat('Z','Y').to_euler();sph(q,(.062,.062,.024),irm,e);sph(q+d*.018,(.036,.036,.014),blk,e);sph(q+d*.03+np.array([-.02,0,.024]),(.011,.011,.011),mat('hl','#ffffff',.3))
def scalp(o,bv,n,hm,L,curl,freq,line_z=.52,seed=1,rad=.005,seg=14,sides=.0,back=-.55,grav=0,flow=None,clumps=260,cl_t=.45):
    def T(c):
        x,y,z=c.T;edge=line_z-.10*np.clip(-(np.abs(x)-.30)/.3,0,1)*0+.06*np.cos(x*9)
        fr=(y<-.12)&(z>edge);sd=(y>=-.12)&(z>lerp(sides,back,ss(-.05,.35,y)));return (fr|sd).astype(float)
    P,N=scatter(o,n,seed,T);g=np.random.default_rng(seed);cl=None
    if clumps:
        c=P[g.choice(n,clumps,False)];k=np.argmin(((P[:,None,:]-c[None])**2).sum(2),1);cl=g.uniform(0,6.28,clumps)[k]+g.normal(0,.22,n)
        CN=N[g.choice(n,clumps,False)]*0;P=lerp(P,c[k],cl_t)
    return hair(P,N,L,hm,seg=seg,curl=curl,freq=freq,rad=rad,clump=cl,seed=seed,grav=grav,flow=flow)
def beard(o,n,hm,L=.13,seed=8):
    def T(c):
        x,y,z=c.T;ax=np.abs(x);low=(z<-.33+1.25*np.clip(ax-.36,0,1)**1.15)&(y<.12)&(z<.02);side=low;mst=(np.abs(z+.265-.05*np.cos(x*5))<.035)&(ax<.27)&(y<0);mouth=(ax<.21)&(np.abs(z+.40)<.045)&(y<0);return ((low|side|mst)&~mouth).astype(float)
    P,N=scatter(o,n,seed,T);f=np.tile([0,-.15,-1.],(n,1));return hair(P,N,L,hm,seg=8,curl=.012,freq=1.6,rad=.0042,flow=f,stiff=.55,seed=seed)
def lathe(prof,m,sx=1,sy=.8,seg=96):
    P=np.array(prof);t=np.linspace(0,2*math.pi,seg,endpoint=False);V=[(r*math.cos(a)*sx,r*math.sin(a)*sy,z) for r,z in P for a in t];n=len(P);F=[(i*seg+j,(i+1)*seg+j,(i+1)*seg+(j+1)%seg,i*seg+(j+1)%seg) for i in range(n-1) for j in range(seg)];me=D.meshes.new('l');me.from_pydata(V,[],F);o=link(D.objects.new('l',me),m);smooth(o);sub(o,1);return o
def fuzz(o,col,n=26000,L=.034,seed=4,rad=.0036):
    n=int(n*3.4)
    P,N=scatter(o,n,seed);return hair(P,N,L,hairmat(col,.9,.05),seg=4,curl=.004,freq=1,rad=rad,seed=seed)
def torso(col,W=1.0,z0=-1.12,neckm=None,hood=True,fz=True,shirt='#ffffff'):
    m=mat('cloth',col,.95,bump=.25,bscale=60)
    prof=[(.28,.02),(.44,-.03),(.66,-.12),(.84,-.28),(.93,-.52),(.95,-.85),(.93,-1.2),(.93,-1.9)]
    b=lathe([(r*W,z0+z) for r,z in prof],m,1,.68)
    tube([(0,0,z0+.35),(0,.0,z0+.1),(0,0,z0-.15)],.24,neckm)
    c=[(.30*W*math.cos(a),.24*W*math.sin(a)-.02,z0-.01+.06*math.sin(a)) for a in np.linspace(0,2*math.pi,14)];tube(c,.05,mat('tee',shirt,.8,sheen=.3))
    out=[b]
    if hood:
        # hood roll: open at the front, thick behind
        h=[(.47*W*math.sin(a),.02+.36*W*math.cos(a)*1,z0-.02+.07*math.cos(a)-.13*max(0,-math.cos(a))) for a in np.linspace(-2.75,2.75,15)];out.append(tube(h,.17,m,lambda t:.55+.55*math.sin(math.pi*t)))
        for s in(-1,1):tube([(s*.15,-.545*W,z0-.18),(s*.17,-.65*W,z0-.36),(s*.16,-.70*W,z0-.62)],.017,mat('cord','#ffffff',.7))
    if fz:
        for o in out:fuzz(o,col,30000 if o is b else 14000)
    return m
def arm(pts,m,col,r=.21,fz=True):
    o=tube(pts,r,m,lambda t:1.12-.26*t+.10*max(0,1-abs(t-.86)/.10),18)
    if fz:fuzz(o,col,14000,seed=9)
    return o
def hand(p,m,rot=(0,0,0),fingers=(),s=1):
    tube([np.array(p)+[0,.02,.02],np.array(p)+[0,.04,-.14],np.array(p)+[0,.05,-.34]],.098*s,m);sph(p,(.145*s,.105*s,.15*s),m,rot)
    for f in fingers:tube(f,.055*s,m,lambda t:1-.10*t);sph(f[-1],(.0497*s,)*3,m,seg=32)
