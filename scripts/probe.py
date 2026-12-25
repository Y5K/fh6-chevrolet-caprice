# what is in front at given pixels of a close-up? args scripts folder
import sys,os,numpy as np;a=sys.argv[sys.argv.index('--')+1:];sys.path.insert(0,a[0]);from fz import *
from mathutils import Vector;from mathutils.bvhtree import BVHTree
T=[];L=[]
for r,_,c in os.walk(a[1]+'/Scene'):
    for x in c:
        if not x.endswith('.modelbin') or any(w in r+x for w in('Wheels','_race','ProxyLOD','InteriorLOD','__SLOD','skeleton')): continue
        M=Model(r+'/'+x)
        for m in M.meshes:
            if m.mat>=0 and m.lod&2: g=M.geo(m);t=g['pos'][g['tri']];T.append(t);L+=[(x[:-9],M.mats[m.mat][0])]*len(t)
T=np.concatenate(T);bv=BVHTree.FromPolygons(T.reshape(-1,3).tolist(),np.arange(len(T)*3).reshape(-1,3).tolist())
V={'taillight':((.72,.7,-2.4),(.7,.2,-1),1.5),'roof':((.6,1.2,-.3),(1,.6,0),1.7),'exhaust':((.5,.22,-2.6),(.3,.15,-1),1.)}
for v,px in(('taillight',[(160,308),(150,308),(172,308),(160,300),(160,318)]),('roof',[(530,92),(526,93),(533,91),(528,96)])):
    tg,d,r=V[v];B=lambda q:Vector((-q[0],-q[2],q[1]));d=B(d).normalized();o=B(tg)+d*r;R=(-d).to_track_quat('-Z','Y')
    for x,y in px:
        w=R@Vector(((x+.5-280)/933.3,-(y+.5-185)/933.3,-1));w.normalize();p=Vector((-o.x,o.z,-o.y));w=Vector((-w.x,w.z,-w.y));out=[]
        for _ in range(4):
            h=bv.ray_cast(p,w,6)
            if h[0] is None: break
            out.append((L[h[2]],[round(q,3) for q in h[0]],'front' if h[1].dot(w)<0 else 'back'));p=h[0]+w*.0002
        print(v,(x,y),out)
