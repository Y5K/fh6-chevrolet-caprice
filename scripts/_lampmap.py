# depth inside the right tail lamp seen from behind: lens, bowl. args S
import sys,numpy as np;from mathutils import Vector;from mathutils.bvhtree import BVHTree
S=sys.argv[-1];R=np.load(S+'/out/rawslots27.npz');T=lambda P:BVHTree.FromPolygons(P.reshape(-1,3).tolist(),np.arange(len(P)*3).reshape(-1,3).tolist());g=lambda k:R[k+'|q'].astype(float)[R[k+'|F']]
L=T(g('tailR|red'));lp=g('tailR|lamp');Lm=T(lp);c=g('body|chrome');c=c[(c.mean(1)[:,0]>.4)&(c.mean(1)[:,2]<-2.)];C=T(c);d=Vector((0,0,1));xs=np.arange(.50,.80,.015)
print('x      ',' '.join('%5d'%(x*1000) for x in xs))
for y in np.arange(.915,.70,-.0125):
    a,b=[],[]
    for x in xs:
        o=Vector((x,y,-2.8));l=L.ray_cast(o,d,1);m=Lm.ray_cast(o,d,1);k=C.ray_cast(o,d,1);a.append('  .  ' if l[0] is None else '%5d'%round(l[0].z*1000));q=[(h[0].z,n) for h,n in((m,'L'),(k,'c')) if h[0] is not None];b.append('  .  ' if not q else '%4d%s'%(round((min(q)[0]-(l[0].z if l[0] else 0))*1000),min(q)[1]))
    print('%.3f lens'%y,' '.join(a));print('      gap ',' '.join(b))
