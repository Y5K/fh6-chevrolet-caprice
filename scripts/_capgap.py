# open spots around the fuel door: old skin against new. args S new
import sys,numpy as np;from mathutils import Vector;from mathutils.bvhtree import BVHTree
S,nw=sys.argv[-2:];d=Vector((-1,0,0));cy,cz=.768,-1.6955
def L(sl): Z=np.load(f'{S}/out/{sl}.npz');P=np.concatenate([Z[k+'|0|p'].astype(float) for k in('qrt|paint','body|paint','bumperR|paint')]);c=P.mean(1);P=P[(c[:,0]>.5)&(np.hypot(c[:,1]-cy,c[:,2]-cz)<.4)];n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);return P,BVHTree.FromPolygons(P.reshape(-1,3).tolist(),np.arange(len(P)*3).reshape(-1,3).tolist())
(A,a),(B,b)=L('slots28'),L(nw);bad=[]
for y in np.arange(cy-.16,cy+.16,.0008):
    for z in np.arange(cz-.16,cz+.16,.0016):
        h,g=a.ray_cast(Vector((1.2,y,z)),d,.9),b.ray_cast(Vector((1.2,y,z)),d,.9)
        if h[0] and (not g[0] or h[0].x-g[0].x>.008) and np.hypot(y-cy,z-cz)>.095: bad.append((y,z,h[2]))
bad=np.array(bad);print('open spots',len(bad))
if len(bad):
    print('y',bad[:,0].min().round(4),bad[:,0].max().round(4),'z',bad[:,1].min().round(4),bad[:,1].max().round(4))
    for f in np.unique(bad[:,2]).astype(int)[:12]: t=A[f];ex=(np.abs(B-t[None]).max((1,2))<1e-6).any();print('old face',f,'spots',int((bad[:,2]==f).sum()),t.round(4).tolist(),'min r',np.hypot(t[:,1]-cy,t[:,2]-cz).min().round(4),'still there',bool(ex))
