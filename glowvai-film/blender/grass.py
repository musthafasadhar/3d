from lib import *
import numpy as np
reset(w=1080,h=760,spp=36,alpha=True,world=(.6,.8,1),ws=.6)
rng=np.random.default_rng(1); G=[mat('g%d'%i,c,.55) for i,c in enumerate([(.13,.36,.02),(.2,.46,.03),(.09,.27,.015),(.32,.52,.06)])]
box(0,8,-.03,40,40,.02,mat('so',(.05,.12,.01),1),0)
for k in range(4):
    n=90000; y=-2.6+30*rng.random(n)**2.0; wd=2.6+(y+7)*.42; x=(rng.random(n)-.5)*2*wd; sc=1+np.maximum(y,0)*.07
    h=(.10+.13*rng.random(n))*sc; w=.0075*sc*(.7+.6*rng.random(n)); a=rng.random(n)*6.28; lx=rng.normal(0,.05,n)*sc; ly=rng.normal(0,.05,n)*sc
    dx=np.cos(a)*w; dy=np.sin(a)*w; V=np.zeros((n,5,3)); 
    V[:,0]=np.c_[x-dx,y-dy,0*x]; V[:,1]=np.c_[x+dx,y+dy,0*x]; V[:,2]=np.c_[x+dx*.8+lx*.4,y+dy*.8+ly*.4,h*.55]; V[:,3]=np.c_[x-dx*.8+lx*.4,y-dy*.8+ly*.4,h*.55]; V[:,4]=np.c_[x+lx*1.4,y+ly*1.4,h]
    b=np.arange(n)[:,None]*5; loops=np.hstack([b+0,b+1,b+2,b+3,b+3,b+2,b+4]).ravel()
    me=bpy.data.meshes.new('g'); me.vertices.add(n*5); me.vertices.foreach_set('co',V.ravel()); me.loops.add(len(loops)); me.loops.foreach_set('vertex_index',loops); me.polygons.add(2*n)
    st=np.empty(2*n,int); st[0::2]=np.arange(n)*7; st[1::2]=np.arange(n)*7+4; me.polygons.foreach_set('loop_start',st); me.update(calc_edges=True); me.materials.append(G[k]); o=bpy.data.objects.new('g',me); bpy.context.collection.objects.link(o)
sun(.75,-.5,.3,3.6,.05,(1,.96,.85)); cam(0,-7,2.1,0,2,.72,40); render('grass')
