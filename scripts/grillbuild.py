# LTZ grille insert: slats and uprights close behind the chrome, dark panel behind. args: S
import bpy,sys,numpy as np
from mathutils import Vector;from mathutils.bvhtree import BVHTree
S=sys.argv[-1];R=dict(np.load(S+'/out/rawslots.npz'));O=np.load(S+'/out/rawslots_v23.npz');q,F=O['body|chrome|q'],O['body|chrome|F'];bv=BVHTree.FromPolygons(q.tolist(),F.tolist())
hit=lambda x,y:(lambda h:h[0][2] if h[0] is not None and h[0][2]>2.05 else None)(bv.ray_cast(Vector((x,y,3)),Vector((0,0,-1)),2))
# find the two openings column by column
X=np.round(np.arange(.004,.40,.006),4);Ys=np.arange(.415,.66,.0015);op=[]
for x in X:
    z=[hit(x,y) for y in Ys];c=np.array([a is not None and a>2.1 for a in z]);sg=[];i=0
    zc=np.array([a if a is not None else 0 for a in z])
    # an opening is where nothing chrome lies near the front surface
    fr=np.interp(Ys,Ys[c],zc[c]) if c.sum()>5 else None
    while i<len(Ys):
        if not c[i]:
            j=i
            while j<len(Ys) and not c[j]: j+=1
            if i>0 and j<len(Ys) and (j-i)>6: sg.append((Ys[i-1],Ys[j],zc[i-1],zc[j]))
            i=j
        else: i+=1
    op.append((x,sg))
for x,s in op[::8]: print(x,[tuple(round(float(v),3) for v in a) for a in s])
np.save(S+'/ss/gr_op.npy',np.array([[x]+list(s[0])+list(s[1]) for x,s in op if len(s)==2]))
