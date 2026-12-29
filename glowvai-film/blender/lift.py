from lib import *
import sys
def lines(o,seed,m,w,h,y,cx,cz):
    random.seed(seed)
    def ln(x1,z1,x2,z2):
        L=math.hypot(x2-x1,z2-z1)
        if L>.02: box((x1+x2)/2,y,(z1+z2)/2,L,.004,.011,m,0,rot=(0,-math.atan2(z2-z1,x2-x1),0))
    for _ in range(26):
        x=cx+random.uniform(-w/2,w/2*.7); z=cz+random.uniform(-h/2,h/2*.85); a=random.choice([.25,.4,.6,.9]); b=random.choice([.3,.5,.8,1.2])
        k=random.random()
        if k<.5: ln(x,z,x+a,z);ln(x+a,z,x+a,z+b);ln(x+a,z+b,x,z+b);ln(x,z+b,x,z)
        elif k<.75: ln(x,z,x+b,z+b); ln(x+b,z+b,x+b,z+b+a)
        else:
            for i in range(5): ln(x+i*.12,z+i*.12,x+i*.12+.12,z+i*.12); ln(x+i*.12+.12,z+i*.12,x+i*.12+.12,z+i*.12+.12)
mode=sys.argv[-1]
B=(.006,.11,.42)
if mode=='in':
    reset(world=(.7,.85,1),ws=.25)
    WL=mat('b',B,.4,bump=.04,scale=70,var=.08); LN=mat('ln',(.45,.7,.95),.6,emit=.12); ST=mat('st',(.62,.62,.6),.24,1,bump=.12,scale=30,stretch=(1,1,14)); FL=mat('fl',(.36,.38,.41),.3,bump=.15,scale=40,var=.1); L=mat('l',(1,1,1),emit=7)
    box(0,2.5,3.2,4.2,.1,6.6,WL,0); box(-1.98,1.2,3.2,.1,2.8,6.6,WL,0); box(1.98,1.2,3.2,.1,2.8,6.6,WL,0); lines(None,3,LN,3.8,6,2.44,0,3.4)
    box(0,1.2,-.03,4.2,3.2,.08,FL,0); box(0,1.2,6.45,4.2,3.2,.1,WL,0)
    for i in range(3): box(0,.35+i*.75,6.33,3.3,.6,.06,L,.02)
    cyl(0,2.28,2.35,.055,3.6,ST,(0,math.pi/2,0)); cyl(-1.8,1.2,2.35,.055,2.2,ST,(math.pi/2,0,0)); cyl(1.8,1.2,2.35,.055,2.2,ST,(math.pi/2,0,0))
    for x in(-1.4,0,1.4): cyl(x,2.38,2.35,.03,.2,ST,(math.pi/2,0,0))
    for x in(-2.02,2.02): box(x,-.25,3.25,.2,.35,6.9,ST,.03)
    box(0,-.25,6.62,4.3,.35,.24,ST,.03); box(0,-.35,-.05,4.3,.3,.06,ST,.01)
    area(0,-6,5,0,1,2.6,3,240); cam(0,-15.2,3.2,0,0,3.22,75); render('lift')
else:
    reset(w=560,h=1920,world=(.7,.85,1),ws=.35)
    WL=mat('b',B,.3,bump=.05,scale=60,coat=.4,var=.08); LN=mat('ln',(.45,.7,.95),.6,emit=.12); ST=mat('st',(.62,.62,.6),.24,1,bump=.12,scale=30,stretch=(1,1,14))
    box(0,0,3.2,2.02,.1,6.8,WL,.0); lines(None,11,LN,1.7,6.2,-.055,-.05,3.4); box(.955,-.04,3.2,.11,.12,6.8,ST,.02)
    area(-2.5,-6,7,0,0,3,2.5,520); area(3,-4,2,0,0,2,2,90,(.6,.8,1)); cam(0,-15.2,3.2,0,0,3.2,75,ortho=6.8); bpy.context.scene.camera.data.sensor_fit='VERTICAL'; render('door')
