from lib import *
# long meadow strip, rendered tile by tile: tile i of n
i,n,W,H,S,out=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),sys.argv[6]
reset(W,H,S);TW=4.0;X=(i+.5)*TW
l=D.lights.new('s','SUN');l.energy=3.2;l.angle=.03;l.color=(1,.95,.82);o=D.objects.new('s',l);bpy.context.scene.collection.objects.link(o);o.rotation_euler=(math.radians(52),math.radians(14),math.radians(150))
l=D.lights.new('s2','SUN');l.energy=1.6;l.angle=.4;o=D.objects.new('s2',l);bpy.context.scene.collection.objects.link(o);o.rotation_euler=(math.radians(50),0,math.radians(-20))
cam((X,-10,3.3),(X,0,.62),TW)
rng=np.random.default_rng(100);
def hill(x,y):return .32*np.sin(x*.55+.6)*ss(y)+.16*np.sin(x*1.25+2)*ss(y)+.10*y*0+.62*ss(y)
def ss(y):t=np.clip((y+2.5)/5,0,1);return t*t*(3-2*t)
def grid(col):
    nx,ny=90,60;xs=np.linspace(X-3.2,X+3.2,nx);ys=np.linspace(-3.5,2.6,ny);V=[(x,y,float(hill(x,y))) for y in ys for x in xs];F=[(a*nx+b,a*nx+b+1,(a+1)*nx+b+1,(a+1)*nx+b) for a in range(ny-1) for b in range(nx-1)];me=D.meshes.new('g');me.from_pydata(V,[],F);link(D.objects.new('g',me),mat('soil',col,1))
grid('#2F6B1E')
# blades: positions seeded per unit cell so that neighbouring tiles agree
P=[]
for c in range(int(math.floor(X-3)),int(math.ceil(X+3))):
    g=np.random.default_rng(c+500);k=26000;x=c+g.random(k);y=-3.4+5.9*g.random(k)**1.0;P.append(np.c_[x,y,g.random((k,6))])
P=np.concatenate(P);N=len(P);seg=6;R=np.c_[P[:,0],P[:,1],hill(P[:,0],P[:,1])]
L=(.20+.26*P[:,2]**2)*(1-.25*ss(P[:,1]));a=P[:,3]*6.283;w=.35+.5*np.sin(P[:,0]*1.7+P[:,1]*1.3);d=np.c_[np.cos(a)*.5+w*.35,np.sin(a)*.5,np.ones(N)*1.5]
Q=np.zeros((N,seg,3))
for s in range(seg):
    t=s/(seg-1);Q[:,s]=R+np.c_[d[:,0]*t**1.8*L*.8,d[:,1]*t**1.8*L*.8,L*(t-.22*t*t*P[:,4])]
def blades(sel,col,rad,name):
    m=D.materials.new(name);m.use_nodes=True;t=m.node_tree;b=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED');b.inputs['Roughness'].default_value=.55;b.inputs['Specular IOR Level'].default_value=.25
    hi=t.nodes.new('ShaderNodeHairInfo');r=t.nodes.new('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].color=hx(col[0]);e[1].color=hx(col[2]);q=e.new(.45);q.color=hx(col[1]);t.links.new(hi.outputs['Intercept'],r.inputs[0]);h=t.nodes.new('ShaderNodeHueSaturation');mr=t.nodes.new('ShaderNodeMapRange');mr.inputs[3].default_value=.7;mr.inputs[4].default_value=1.35;t.links.new(hi.outputs['Random'],mr.inputs[0]);t.links.new(mr.outputs[0],h.inputs['Value']);t.links.new(r.outputs[0],h.inputs['Color']);t.links.new(h.outputs[0],b.inputs['Base Color'])
    tr=t.nodes.new('ShaderNodeBsdfTranslucent');t.links.new(h.outputs[0],tr.inputs[0]);mx=t.nodes.new('ShaderNodeMixShader');mx.inputs[0].default_value=.35;ou=next(x for x in t.nodes if x.type=='OUTPUT_MATERIAL');t.links.new(b.outputs[0],mx.inputs[1]);t.links.new(tr.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],ou.inputs[0])
    k=int(sel.sum());hc=D.hair_curves.new('b');hc.add_curves([seg]*k);hc.points.foreach_set('position',Q[sel].astype('f').ravel());hc.points.foreach_set('radius',np.tile(np.array([1,1,.9,.7,.42,.06])*rad,k).astype('f'));link(D.objects.new('b',hc),m)
s=P[:,5]
blades(s<.72,('#2C6A18','#5FB02A','#A9DE55'),.0075,'a');blades(s>=.72,('#2E7020','#7CC63A','#D3F07E'),.0095,'b')
# marigolds
def flower(c,r,cols,tilt,rot):
    m=[mat('f'+x,x,.6,sss=.2,scale=.02) for x in cols];g=np.random.default_rng(int(c[0]*997)%9999);M=Matrix.Translation(Vector(c))@Matrix.Rotation(rot,4,'Z')@Matrix.Rotation(tilt,4,'X')
    V=[];F=[];mi=[]
    for ring in range(6):
        k=20-ring*2;rr=r*(1-ring*.15);lift=math.radians(4+ring*15)
        for j in range(k):
            a=j/k*6.283+ring*.4+g.normal(0,.05);w=rr*.24;b=len(V)
            for u in(0,.45,.8,1):
                for v,z in((-1,.02),(0,0),(1,.02)):
                    ww=w*(.35 if u==0 else 1 if u<.9 else .72);x=u*rr*math.cos(lift);zz=u*rr*math.sin(lift)+ring*r*.035+z*r*2*(u>.4)+(.05*r*math.sin(j*2.1) if u==1 else 0);yy=v*ww;V.append(M@Vector((x*math.cos(a)-yy*math.sin(a),x*math.sin(a)+yy*math.cos(a),zz)))
            for p in range(3):
                for q in range(2):F.append((b+p*3+q,b+p*3+q+1,b+p*3+q+4,b+p*3+q+3));mi.append(ring%len(cols))
    me=D.meshes.new('f');me.from_pydata(V,[],F);o=link(D.objects.new('f',me));[o.data.materials.append(x) for x in m];me.polygons.foreach_set('material_index',mi);smooth(o)
for c in range(int(math.floor(X-3)),int(math.ceil(X+3))):
    g=np.random.default_rng(c+900)
    for j in range(5):
        x=c+g.random();y=-3.1+4.6*g.random();z=float(hill(np.array(x),np.array(y)));h=.30+.16*g.random();r=.075+.05*g.random();col=[('#FF9A00','#FFB51F'),('#FFC400','#FFD84A'),('#FF7A00','#FF9A1F')][g.integers(3)]
        tube([(x,y,z),(x+.02,y,z+h*.6),(x+.03,y-.01,z+h)],.008,mat('st','#4F9A2A',.6));flower((x+.03,y-.01,z+h),r,col,math.radians(38+g.normal(0,10)),g.normal(0,.5))
render(out)
