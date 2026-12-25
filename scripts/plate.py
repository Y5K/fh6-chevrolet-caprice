import sys,os,zipfile;a=sys.argv[sys.argv.index('--')+1:];sys.path.insert(0,a[0]);from fz import *
from mathutils.bvhtree import BVHTree
from mathutils import Vector
z=zipfile.ZipFile(a[1]);t=a[2]
def V(rel): open(t,'wb').write(z.read(rel));return Model(t)
pl=[r for r in z.namelist() if '/plate/' in r and r.endswith('.modelbin')];T=[]
for r in z.namelist():
    if r.endswith(('BumperR/bumperR_a.modelbin','Trunk/trunk_a.modelbin')):
        M=V(r)
        for m in M.meshes:
            if m.mat>=0 and m.lod&2: g=M.geo(m);T.append(g['pos'][g['tri']])
T=np.concatenate(T);bv=BVHTree.FromPolygons(T.reshape(-1,3).tolist(),np.arange(len(T)*3).reshape(-1,3).tolist())
for r in pl:
    M=V(r)
    for m in M.meshes:
        if m.mat<0 or not m.lod&2: continue
        p=M.geo(m)['pos'];lo,hi=p.min(0),p.max(0);print(r.split('/')[-1],M.mats[m.mat][0],lo.round(3),hi.round(3))
        if 'Plate' in r and 'light' not in r:
            for y in np.linspace(lo[1],hi[1],5): print('   y',round(y,3),'bumper surface z',[round(h.z,3) if (h:=bv.ray_cast(Vector((x,y,-4)),Vector((0,0,1)))[0]) else None for x in np.linspace(lo[0],hi[0],5)])
os.remove(t)
