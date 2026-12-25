# how far the original car's red light sources sit from its own lamp surfaces. args S
import sys;S=sys.argv[-1];sys.path.insert(0,S+'/scripts');from fz import *;import zipfile,struct,numpy as np;from mathutils import Vector;from mathutils.bvhtree import BVHTree
z=zipfile.ZipFile('D:/SteamLibrary/steamapps/common/ForzaHorizon6/media/Cars/HOL_HSVGTS_14.zip');d=z.read(next(r for r in z.namelist() if r.split('/')[-1]=='Lights.bin'));L=[]
for i in range(125):
    o=1046+76*i
    if d[o:o+4].hex()=='e22fbf73': L.append((struct.unpack_from('<2I',d,o+4),struct.unpack_from('<3f',d,o+12),struct.unpack_from('<4f',d,o+28)))
print(len(L),L[0]);T={}
for n in z.namelist():
    f=n.split('/')[-1]
    if not f.lower().startswith('taillight') or not f.endswith('.modelbin'): continue
    t=S+'/ss/ol.modelbin';open(t,'wb').write(z.read(n));M=Model(t)
    for m in M.meshes:
        if not(m.lod&3) : continue
        try: g=M.geo(m)
        except Exception as e: print(f,e);continue
        nm=M.mats.get(m.mat,('none',))[0];T.setdefault((f,str(nm)),[]).append(g['pos'][g['tri']])
for k,v in T.items():
    try: P=np.concatenate([np.asarray(x).reshape(-1,3,3) for x in v])
    except Exception as e: print(k,type(v[0]),e if not isinstance(v[0],dict) else list(v[0]));continue
    b=BVHTree.FromPolygons(P.reshape(-1,3).tolist(),np.arange(len(P)*3).reshape(-1,3).tolist());ds=[b.find_nearest(Vector(p)) for _,p,_ in L];r=np.array([h[3]*1e3 for h in ds]);dz=np.array([(p[2]-h[0].z)*1e3 for (_,p,_),h in zip(L,ds)])
    if np.median(r)<150: print(k,len(P),'mm nearest: middle %.0f min %.0f | light z minus surface z %.0f'%(np.median(r),r.min(),np.median(dz)))
