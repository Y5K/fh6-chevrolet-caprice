# Which kept HSV files stick out above the Caprice hood, seen from above?
import sys,os,collections;a=sys.argv[sys.argv.index('--')+1:];sys.path.insert(0,a[0]);from fz import *
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import zipfile
Z=np.load(a[2]);z=zipfile.ZipFile(a[1]);h=Z['hood|paint|0|p'];T=BVHTree.FromPolygons(h.reshape(-1,3).tolist(),np.arange(len(h)*3).reshape(-1,3).tolist())
print('Caprice hood box',h.reshape(-1,3).min(0).round(2),h.reshape(-1,3).max(0).round(2))
for rel in z.namelist():
    if not rel.endswith('.modelbin') or 'hood_a' in rel: continue
    open(a[3],'wb').write(z.read(rel));M=Model(a[3])
    if not hasattr(M,'ib'): continue
    for m in M.meshes:
        if m.mat<0 or not m.lod&3: continue
        p=M.geo(m)['pos'];w=p[(p[:,2]>.9)&(p[:,2]<2.3)&(abs(p[:,0])<.72)&(p[:,1]>.35)]
        if len(w)>6000: w=w[::len(w)//6000+1]
        up=[x[1]-t[0].y for x in w for t in[T.ray_cast(Vector((x[0],3,x[2])),Vector((0,-1,0)))] if t[0] and x[1]>t[0].y+.001]
        if up: print(rel.split('/')[-1],M.mats[m.mat][0],'lod',m.l1,'points above',len(up),'of',len(w),'highest cm',round(max(up)*100,1))
os.remove(a[3])
