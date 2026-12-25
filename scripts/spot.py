# shading direction at given pixels: original model vs built slots
import sys,numpy as np;a=sys.argv[sys.argv.index('--')+1:]
from mathutils import Vector;from mathutils.bvhtree import BVHTree
Z=np.load(a[0]+'/rawslots.npz');D=np.load(a[0]+'/'+a[1])
def tree(T): return BVHTree.FromPolygons(T.reshape(-1,3).tolist(),np.arange(len(T)*3).reshape(-1,3).tolist())
RT=[];RL=[];RN=[]
for k in [k[:-2] for k in Z.files if k.endswith('|F')]: t=Z[k+'|q'][Z[k+'|F'][:,::-1]];RT.append(t);RL+=[k]*len(t)
RT=np.concatenate(RT);raw=tree(RT)
NT=[];NN=[];NL=[]
for k in D.files:
    if k.endswith('|0|p'): NT.append(D[k]);NN.append(D[k[:-1]+'n']);NL+=[(k[:-4],i) for i in range(len(D[k]))]
NT=np.concatenate(NT);NN=np.concatenate(NN);new=tree(NT)
V={'taillight':((.72,.7,-2.4),(.7,.2,-1),1.5),'roof':((.6,1.2,-.3),(1,.6,0),1.7)}
for v,px in(('taillight',[(160,308),(160,300),(160,318),(225,205),(215,215),(235,215),(150,205)]),('roof',[(385,100),(420,110),(490,130),(350,95),(300,60)])):
    tg,d,r=V[v];bl=lambda q:Vector((-q[0],-q[2],q[1]));d=bl(d).normalized();o=bl(tg)+d*r;R=(-d).to_track_quat('-Z','Y')
    for x,y in px:
        w=R@Vector(((x+.5-280)/933.3,-(y+.5-185)/933.3,-1));w.normalize();p=Vector((-o.x,o.z,-o.y));w=Vector((-w.x,w.z,-w.y))
        h=raw.ray_cast(p,w,6);g=new.ray_cast(p,w,6);f=lambda q:[round(e,2) for e in q]
        if h[0] is None or g[0] is None: print(v,(x,y),'miss');continue
        t=NT[g[2]];n=NN[g[2]];e=np.linalg.norm(t-np.roll(t,1,0),axis=1);fn=np.cross(t[1]-t[0],t[2]-t[0]);fn/=np.linalg.norm(fn)
        print(v,(x,y),'ORIG',RL[h[2]],'dist',round(h[3],4),'n',f(h[1]),'| NEW',NL[g[2]],'dist',round(g[3],4),'face',f(fn),'corners',[f(q) for q in n],'edges mm',(e*1000).round(1).tolist())
