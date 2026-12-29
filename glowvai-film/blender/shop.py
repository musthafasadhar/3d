from lib import *
random.seed(9); reset(world=(1,1,1),ws=.45,spp=56)
W=mat('w',(.82,.83,.85),.35,coat=.3); FL=mat('fl',(.72,.74,.78),.09,coat=.6,bump=.02,scale=5); L=mat('l',(1,1,1),emit=5); CE=mat('ce',(.8,.82,.85),.8); BL=mat('bl',(.004,.08,.75),.3,coat=.5)
cols=[(.9,.25,.3),(.95,.6,.2),(.98,.82,.3),(.15,.55,.5),(.1,.3,.85),(.9,.85,.78),(.55,.25,.65),(.95,.55,.6),(.2,.6,.3),(.92,.92,.92),(.35,.12,.03),(.02,.05,.2)]
M=[mat('m%d'%i,c,.28,coat=.5) for i,c in enumerate(cols)]; CP=[mat('c1',(.9,.9,.9),.3),mat('c2',(.02,.02,.02),.3),mat('c3',(.85,.6,.25),.2,1)]; LB=mat('lb',(.93,.92,.88),.6)
protos=[]
def proto(kind,m,c):
    bpy.ops.object.select_all(action='DESELECT'); a=[]
    if kind==0: a=[cyl(0,0,.17,.075,.34,m,bev=.02),cyl(0,0,.38,.035,.09,c,bev=.006),cyl(0,0,.17,.0765,.17,LB)]
    if kind==1: a=[box(0,0,.2,.16,.1,.4,m,.03),box(0,-.02,.42,.07,.09,.05,c,.01),box(0,-.052,.2,.11,.002,.18,LB,0)]
    if kind==2: a=[cyl(0,0,.07,.1,.14,m,bev=.02),cyl(0,0,.165,.103,.06,c,bev=.012)]
    if kind==3: a=[box(0,0,.17,.15,.13,.34,m,.006),box(0,-.066,.2,.1,.002,.12,LB,0)]
    if kind==4: a=[cyl(0,0,.05,.05,.1,c),cyl(0,0,.27,.052,.34,m,r2=.075)]
    for o in a:
        bpy.context.view_layer.objects.active=o
        for md in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
        o.select_set(True)
    bpy.context.view_layer.objects.active=a[0]; bpy.ops.object.join(); o=bpy.context.object; bpy.ops.object.origin_set(type='ORIGIN_CURSOR'); return o.data,o
bpy.context.scene.cursor.location=(0,0,0)
for i,m in enumerate(M):
    for k in range(5):
        d,o=proto(k,m,CP[(i+k)%3]); bpy.data.objects.remove(o); protos.append(d)
def put(d,x,y,z,rz):
    o=bpy.data.objects.new('p',d); bpy.context.collection.objects.link(o); o.location=(x,y,z); o.rotation_euler=(0,0,rz)
for side in(-1,1):
    for y0 in range(0,7):
        box(side*2.45,y0*2+1,2.6,.9,.06,5.2,W,.01)
        for s in range(8):
            z=.35+s*.62; box(side*2.45,y0*2+2,z,.95,2,.05,W,.01); 
            box(side*1.98,y0*2+2,z,.03,2,.09,BL if s%2 else W,.005)
            y=y0*2+1.1
            d=random.choice(protos); n=0
            while y<y0*2+2.9:
                if n<=0: d=random.choice(protos); n=random.randint(3,7)
                put(d,side*(2.1),y,z+.025,-side*math.pi/2); put(d,side*2.33,y,z+.025,-side*math.pi/2); y+=.235; n-=1
    box(side*2.95,7,3,.05,16,6,W,0)
for s in range(8):
    z=.35+s*.62; box(0,13.6,z,3.8,.8,.05,W,.01); x=-1.8;n=0
    while x<1.85:
        if n<=0: d=random.choice(protos); n=random.randint(4,8)
        put(d,x,13.3,z+.025,0); x+=.24;n-=1
box(0,14.1,3,6,.1,7,W,0)
box(0,3,-.05,8,30,.1,FL,0); box(0,5,5.9,8,24,.1,CE,0)
for y in range(0,14,2): box(0,y+.5,5.82,1.9,.55,.06,L,.02)
area(0,-5,4.6,0,3,1.6,4,330)
cam(0,-7.2,2.35,0,8,2.62,40); render('shop')
