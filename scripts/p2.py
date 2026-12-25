import sys,numpy as np;from mathutils.bvhtree import BVHTree;from mathutils import Vector
Z=np.load(sys.argv[-1]+'/slots5.npz');T=np.concatenate([Z[k] for k in('bumperR|paint|0|p','trunk|paint|0|p','trunk|chrome|0|p')]);b=BVHTree.FromPolygons(T.reshape(-1,3).tolist(),np.arange(len(T)*3).reshape(-1,3).tolist())
for y in np.arange(.26,.62,.02): print(round(y,2),[round(h.z,3) if (h:=b.ray_cast(Vector((x,y,-4)),Vector((0,0,1)))[0]) else None for x in(0,.1,.16,.2,.24,.28)])
