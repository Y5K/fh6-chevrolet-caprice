import sys,numpy as np
from mathutils.bvhtree import BVHTree;from mathutils import Vector
S=sys.argv[-1];Z=np.load(S+'/out/slots27.npz')
for s in'LR':
    A=np.concatenate([Z[k] for k in(f'head{s}|chrome|0|p',f'head{s}|lamp|0|p','grille|plastic|0|p','bumperF|paint|0|p','fender|paint|0|p','hood|paint|0|p')]);b=BVHTree.FromPolygons(A.reshape(-1,3).tolist(),np.arange(len(A)*3).reshape(-1,3).tolist())
    for nm in('ind%s|amber'%s,'hb%s|bulb'%s):
        P=Z[nm+'|0|p'];c=P.mean(1)
        for lab,d in(('front',(0,.1,1)),('front quarter',((-1 if s=='L' else 1)*.7,.15,.7))):
            d=Vector(d).normalized();n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])@np.array(d);v=n>0;free=[b.ray_cast(Vector(x)+d*1e-4,d,3)[0] is None for x in c[v]];print(nm,lab,'visible %.0f%%'%(100*np.mean(free)))
