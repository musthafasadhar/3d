from lib import *
import sys
from mathutils import noise
k=sys.argv[-1]
reset(w=640,h=1200,spp=48,alpha=True,world=(.9,.95,1),ws=.16,look='AgX - Medium High Contrast')
suit=k=='suit'
T=mat('t',(.0075,.008,.012) if suit else (.030,.025,.031),.72,bump=.25,scale=220); S=mat('s',(.006,.006,.007),.16,coat=1) if suit else mat('s',(.72,.71,.68),.5,bump=.1,scale=80); SO=mat('so',(.01,.01,.01),.6) if suit else mat('so',(.85,.85,.83),.6)
LZ=3.55 if suit else 2.15
def leg(sx):
    n=96;R=200;vs=[];fs=[]
    for i in range(R+1):
        t=i/R; z=LZ*(1-t)+.17; cx=sx*((.44+.12*t) if suit else (.50+.05*t)); cy=.03*math.sin(t*3)
        rx=(.445*(1-t)**.8+.268) if False else ((.43-.155*t) if suit else (.385-.085*t)); ry=rx*.98
        for j in range(n):
            a=2*math.pi*j/n; x=math.cos(a);y=math.sin(a)
            kn=.35 if suit else -.1; knee=math.exp(-((t-kn)/.10)**2); ank=math.exp(-((t-1)/.16)**2)
            f=.014*noise.noise(Vector((x*1.2+sx*3,y*1.2,z*1.4)))+(.004+.020*knee+.030*ank)*noise.noise(Vector((x*.9+z*1.1*sx,y*.9,z*5.5)))+.010*noise.noise(Vector((x*2.2+z*.9*sx,y*2,z*2.6)))
            cre=.03*max(0,-y)**18
            vs.append((cx+x*(rx+f),cy+y*(ry+f)-cre,z))
    for i in range(R):
        for j in range(n): fs.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    me=bpy.data.meshes.new('l'); me.from_pydata(vs,[],fs); o=bpy.data.objects.new('l',me); bpy.context.collection.objects.link(o); me.materials.append(T)
    for p in me.polygons:p.use_smooth=True
    shoe(sx*(.57 if suit else .56),sx)
def loft(secs,m,rz,x0,name):
    n=64;vs=[];fs=[]
    for (y,w,z0,h,p,sk) in secs:
        for j in range(n):
            a=2*math.pi*j/n;c=math.cos(a);q=math.sin(a); X=math.copysign(abs(c)**(2/p),c)*w+sk; Z=z0+h/2+math.copysign(abs(q)**(2/p),q)*h/2
            vs.append((x0+X*math.cos(rz)-y*math.sin(rz),X*math.sin(rz)+y*math.cos(rz),Z))
    for i in range(len(secs)-1):
        for j in range(n): fs.append((i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n))
    fs.append(tuple(range(n)));fs.append(tuple(range((len(secs)-1)*n,len(secs)*n))[::-1])
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);me.materials.append(m)
    for p in me.polygons:p.use_smooth=len(p.vertices)==4
    bpy.context.view_layer.objects.active=o;me.validate();return o
def shoe(x,sx):
    rz=sx*.20;A=[];B=[]
    for i in range(41):
        t=i/40;y=.32-1.30*t                       # heel -> toe
        w=(.17+.07*math.sin(min(1,t*1.15)*math.pi*.78)**1.0)*(1-max(0,(t-.80)/.2)**2.6)**.5 if t<1 else .01
        w*=min(1,(t/.10+.02))**.35 if t<.1 else 1
        h=.30 if t<.35 else .30-.15*((t-.35)/.65)**.8; h*=(1-max(0,(t-.84)/.16)**3*.75)
        w=max(w,.012);sk=-sx*.02*math.sin(t*math.pi)
        A.append((y,w,.055,h,2.3,sk));B.append((y*1.02-.0,w+.018 if suit else w+.03,0 if suit else -.01,.06 if suit else .11,5,sk))
    loft(A,S,rz,x,'up');loft(B,SO,rz,x,'so')
    def at(X,y): return (x+X*math.cos(rz)-y*math.sin(rz),X*math.sin(rz)+y*math.cos(rz))
    lm=mat('lace',(.01,.01,.01) if suit else (.9,.9,.88),.7)
    for q in range(4):
        y=-.22-q*.085;p=at(-sx*.02,y);t=(.32-y)/1.30;z=.055+(.30-.15*((t-.35)/.65)**.8)+.004
        o=cyl(p[0],p[1],z,.013 if suit else .02,.15 if suit else .19,lm,(0,math.pi/2,rz+(.12 if q%2 else -.12)),v=12)
leg(-1); leg(1)

area(-3.5,-5,5,0,0,1.8,1.5,150); area(4,1.5,3,0,0,1.8,1.2,150,(.8,.9,1)); area(-4,1.5,3,0,0,1.8,1.2,90,(.8,.9,1)); area(0,-5,.6,0,0,.2,1.2,26)
cam(0,-15,5.4,0,0,1.80,50,ortho=4.3); render('legs_'+k)
