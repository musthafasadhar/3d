from lib import *
random.seed(4); reset(world=(.75,.82,.9),ws=.75)
P=mat('p',(.36,.34,.30),.9,bump=.5,scale=14,var=.35); P2=mat('p2',(.20,.29,.30),.85,bump=.5,scale=14,var=.4); C=mat('c',(.24,.235,.225),.9,bump=.7,scale=25,var=.3); S=mat('s',(.20,.27,.33),.42,.75,bump=.15,scale=30,var=.35); A=mat('a',(.045,.047,.05),.85,bump=1,scale=90,var=.25); K=mat('k',(.33,.32,.29),.9,bump=.6,scale=30,var=.35)
W=mat('w',(.02,.02,.02),.6); T=mat('t',(.12,.06,.03),.6,bump=.3,scale=30); G=mat('g',(.03,.05,.07),.1); Y=mat('y',(.7,.5,.05),.7,var=.3)
box(0,.5,6.6,14,1,6,P,.02); box(-3.6,.5,1.8,3.2,1,3.6,P2,.02); box(3.6,.5,1.8,3.2,1,3.6,P2,.02); box(0,1.1,1.8,4.2,.1,3.6,W)
box(0,-.35,3.78,14,1.3,.2,C,.03); box(0,.2,9.2,14,.5,.2,C,.03)
for i in range(34): cyl(0,.32,.12+i*.1,.052,4.0,S,(0,math.pi/2,0),v=12)
box(0,.26,.1,4.05,.12,.16,S,.02); box(0,.18,3.5,4.2,.4,.32,S,.03); cyl(0,.2,.16,.05,.4,W,(0,math.pi/2,0))
for x in(-2.03,2.03): box(x,.24,1.8,.1,.2,3.6,C,.02)
for x in(-2.6,2.6):
    box(x,.02,6.4,1.7,.12,2.1,T,.03); box(x,-.02,6.4,1.45,.1,1.85,G,0); box(x,-.06,6.4,.06,.06,1.85,T,0); box(x,-.35,7.65,2.1,.8,.1,C,.02)
    for k in range(9): cyl(x-.66+k*.165,-.09,6.4,.014,1.9,W,v=8)
box(0,.0,6.5,1.1,.1,.75,Y,.02)
box(4.1,-.1,5.5,.9,.5,.6,mat('ac',(.7,.7,.67),.6),.05)
cyl(-1.75,-.02,6,.05,7,mat('pp',(.3,.32,.33),.6))
for k in range(7):
    z=5.0+k*.13+random.random()*.12; cu=bpy.data.curves.new('w','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.014; sp=cu.splines.new('BEZIER'); sp.bezier_points.add(2)
    for j,(x,zz) in enumerate(((-7,z+.25),(random.uniform(-.8,.8),z-.35-random.random()*.25),(7,z+random.uniform(0,.5)))):
        b=sp.bezier_points[j]; b.co=(x,-.8-random.random()*.3,zz); b.handle_left_type=b.handle_right_type='AUTO'
    o=bpy.data.objects.new('w',cu); bpy.context.collection.objects.link(o); cu.materials.append(W)
for i in range(-9,10): box(i*.75,-1.1,-.03,.73,1.2,.14,K,.02); box(i*1.0,-1.8,-.06,.97,.2,.2,mat('kb%d'%i,(.5,.42,.05) if i%2 else (.03,.03,.03),.8,var=.3,bump=.4,scale=30),.02)
box(0,-9,-.2,30,14.3,.1,A,0)
sun(.75,.25,.4,2.2,.3,(1,.95,.88)); area(0,-7,6,0,0,2,6,260)
cam(0,-14.5,3.0,0,0,3.35,55); render('street')
