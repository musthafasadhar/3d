from people import *
W,H,S,out=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
reset(W,H,S);lights(1.15,(0,0,0));cam((0,-12,.1),(0,0,-.30),4.45)
sk='#C68A5E';o,bv=head(sk,'#E0705A',1.0,.92,1.0,.64);skm=mat('sk2',sk,.46,sss=.18,scale=.06);inn=mat('in','#A95B3C',.6,sss=.2,scale=.05)
for x in(-.655,.655):ear(skm,x,-.02,.95,inn);sph((x*1.07,-.05,-.24),(.05,.05,.05),mat('gold','#F2B632',.2,1))
p,n=front(bv,0,-.02);sph(p+np.array([0,-.035,0]),(.115,.11,.10),mat('nose','#CF8C62',.4,sss=.25,scale=.08))
hm=hairmat('#1d110c',.32,.3);eyes(bv,'happy',x=.235,z=.13,r=.125)
brows(bv,hm,z=.36,arch=.055,x0=.12,x1=.37,thick=.018,L=.07)
line(bv,[(x,-.36+.115*(x/.25)**2) for x in np.linspace(-.25,.25,11)],.015,mat('lip','#8A2F28',.5),.006,lambda t:.55+.45*math.sin(math.pi*t))
# hair combed up into a bun
def T(c):
    x,y,z=c.T;return (((y<-.1)&(z>.52+.10*np.cos(x*3.2)-.26*ss(.28,.62,np.abs(x))))|((y>=-.1)&(z>lerp(.12,-.5,ss(0,.4,y))))).astype(float)
P,N=scatter(o,17000,2,T);top=np.array([0,.12,1.12]);f=top-P;f/=np.linalg.norm(f,axis=1,keepdims=True);d=np.linalg.norm(top-P,axis=1)
g=np.random.default_rng(1);n=len(P);seg=14;Q=np.zeros((n,seg,3));C0=np.array([0,.05,.12])
for i in range(seg):
    t=i/(seg-1);p=lerp(P,top+g.normal(0,.05,(1,3))*0,t);q=p-C0;rr=np.linalg.norm(q,axis=1,keepdims=True);r0=np.linalg.norm(P-C0,axis=1,keepdims=True);r1=np.linalg.norm(top-C0);R=lerp(r0,r1,t)+.075*math.sin(math.pi*min(1,t*1.15))+g.random((n,1))*0;Q[:,i]=C0+q/rr*R+N*0
off=g.random((n,1,1))*.05;Q+=off*((Q-C0)/np.linalg.norm(Q-C0,axis=2,keepdims=True))*np.linspace(.2,1,seg)[None,:,None]
h=D.hair_curves.new('h');h.add_curves([seg]*n);h.points.foreach_set('position',Q.astype('f').ravel());h.points.foreach_set('radius',np.full(n*seg,.0062,'f'));link(D.objects.new('h',h),hm)
core=sph((0,.10,1.32),(.33,.31,.29),mat('core','#140b08',.6));g=np.random.default_rng(6);n=9000;seg=18;a0=g.uniform(0,6.28,n);k=g.integers(0,9,n);Q=np.zeros((n,seg,3))
for j in range(9):
    s=k==j;ax=g.normal(size=3);ax/=np.linalg.norm(ax);u=np.cross(ax,[0,0,1.]);u/=np.linalg.norm(u);v=np.cross(ax,u);w=g.normal(0,.05,(s.sum(),1));lift=g.uniform(-.13,.13);R=.335+g.random((s.sum(),1))*.045
    for i in range(seg):
        a=a0[s][:,None]+i/(seg-1)*2.6;q=(u*np.cos(a)+v*np.sin(a))*R+ax*(w+lift);q=q/np.linalg.norm(q,axis=1,keepdims=True)*R;Q[np.where(s)[0],i]=q*np.array([1,1,.92])+np.array([0,.10,1.32])
h=D.hair_curves.new('h2');h.add_curves([seg]*n);h.points.foreach_set('position',Q.astype('f').ravel());h.points.foreach_set('radius',np.full(n*seg,.0062,'f'));link(D.objects.new('h2',h),hm)
sc=[(.235*math.cos(a),.10+.23*math.sin(a),1.09+.03*math.sin(3*a)) for a in np.linspace(0,6.28,16)];tube(sc,.05,mat('tie','#0050FF',.8,sheen=.5))
# cream dots
cr=mat('cream','#ffffff',.28,sss=.3,sssr=(1,1,1),scale=.05,coat=.4)
for x,z,r in((-.42,-.10,.062),(.41,-.13,.058),(.0,.47,.055)):p,q=front(bv,x,z);e=Vector(q).to_track_quat('Z','Y').to_euler();[sph(p+q*r*(.16+.34*k)+np.array([r*.10*math.sin(k*2.2),0,r*.10*math.cos(k*2.2)]),(r*(1.05-.27*k),r*(1.05-.27*k),r*.30),cr,e) for k in range(4)]
col='#FFB0D2' if len(sys.argv)<6 else sys.argv[5];m=torso(col,.96,-1.16,skm)
arm([(-.54,.0,-1.42),(-.96,-.06,-1.56),(-1.24,-.30,-1.88),(-1.10,-.66,-1.62),(-.80,-.84,-1.02)],m,col,.20)
arm([(.54,.0,-1.42),(.96,-.06,-1.56),(1.24,-.30,-1.88),(1.10,-.66,-1.62),(.80,-.84,-1.02)],m,col,.20)
for s in(-1,1):hand((s*.69,-.84,-.80),skm,(0,s*.3,0),[[(s*.70,-.82,-.76),(s*.655,-.80,-.58),(s*.585,-.74,-.45)],[(s*.62,-.84,-.76),(s*.565,-.83,-.60),(s*.50,-.79,-.49)],[(s*.77,-.79,-.78),(s*.74,-.77,-.62),(s*.67,-.70,-.50)],[(s*.60,-.87,-.86),(s*.51,-.88,-.80),(s*.44,-.86,-.72)]],1)
render(out)
