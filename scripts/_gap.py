import sys,numpy as np
from mathutils.bvhtree import BVHTree;from mathutils import Vector
S=sys.argv[-1];Z=np.load(S+'/out/slots27.npz');bv=lambda k:BVHTree.FromPolygons(Z[k].reshape(-1,3).tolist(),np.arange(len(Z[k])*3).reshape(-1,3).tolist())
C,G,B=bv('headL|chrome|0|p'),bv('headglassL|glass|0|p'),bv('grille|plastic|0|p');P=Z['indL|amber|0|p'].reshape(-1,3);c=(P.min(0)+P.max(0))/2;print('bulb centre',c.round(4),'size',(P.max(0)-P.min(0)).round(4))
d=Vector((-.45,.25,1)).normalized();h=C.ray_cast(Vector(c),d,.5);print('strip in front of the bulb at mm',h[3] and round(h[3]*1e3,1),'normal',h[1] and [round(x,2) for x in h[1]])
print('gap strip to glass in mm, along the strip (x,y on strip):')
T=Z['headL|chrome|0|p'];m=T.mean(1);n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12);s=(m[:,1]>.5715)&(n[:,2]>.2)
for x0 in np.arange(.48,.775,.02):
    q=s&(np.abs(np.abs(m[:,0])-x0)<.012)
    if not q.any(): continue
    y0,y1=T[q][:,:,1].min(),T[q][:,:,1].max();o=[]
    for f in(.35,.5,.65):
        y=y0+(y1-y0)*f;r=C.ray_cast(Vector((-x0,y,2.4)),Vector((0,0,-1)),1)
        if r[0] is None: o.append(None);continue
        nn=r[1] if r[1][2]>0 else -r[1];g=G.ray_cast(r[0]+nn*1e-4,nn,.2);o.append((round(r[0][2],3),None if g[3] is None else round(g[3]*1e3,1)))
    print(round(x0,2),'y',round(float(y0),3),round(float(y1),3),o)
print(Z['indL|amber|0|p'].shape,Z['indL|amber|3|p'].shape)
