# rear light sources of the car and where they sit relative to the Caprice's outer skin. args S zip
import sys,zipfile,struct,collections,numpy as np;from mathutils import Vector;from mathutils.bvhtree import BVHTree
S,zp=sys.argv[-2:];z=zipfile.ZipFile(zp);O=zipfile.ZipFile('D:/SteamLibrary/steamapps/common/ForzaHorizon6/media/Cars/HOL_HSVGTS_14.zip');n=next(r for r in O.namelist() if r.split('/')[-1]=='Lights.bin');d=z.read(n);print('light file same as original',d==O.read(n),'stored size',O.getinfo(n).compress_size,O.getinfo(n).file_size)
NM=dict(zip('376fa7bc 98456acf da091b4d e22fbf73 ac2099c2 db9f5ce9 11e35526 d338a334 25890561 572abcbc e5ed152c 5fc63c13 3a8b1e0c d5adb8c5 944691fb dd074a1a 961dfb0a'.split(),'Amber_Halogen Amber_Near Interior LED_Red LED_White Proj_TAIL Proj_Plate Proj_Reverse AIL AIR FAR LEFT RIGHT WIDE ReverseGlow Xenon_A Xenon_A_Near'.split()))
Z=np.load(S+'/out/slots28.npz');P=[Z[k].astype(float) for k in Z.files if k.endswith('|0|p') and k.split('|')[1] in('paint','red','chrome','plastic')];P=np.concatenate(P);T=BVHTree.FromPolygons(P.reshape(-1,3).tolist(),np.arange(len(P)*3).reshape(-1,3).tolist())
c=collections.Counter();ex=collections.defaultdict(list)
for i in range(125):
    o=1058-12+76*i;h=d[o:o+4].hex();sc,me=struct.unpack_from('<2I',d,o+4);p=struct.unpack_from('<3f',d,o+12);q=struct.unpack_from('<4f',d,o+28);p2=struct.unpack_from('<3f',d,o+44);k=(NM.get(h,h),sc,me,'R' if p[0]>0 else 'L');c[k]+=1
    ins=''
    if p[2]<0:
        hit=T.ray_cast(Vector(p)+Vector((0,0,-1.)),Vector((0,0,1)),1.3);ins=round((p[2]-hit[0].z)*100,1) if hit[0] else None
    ex[k].append((np.round(p,3).tolist(),np.round(q,2).tolist(),np.round(np.array(p2)-p,3).tolist(),'cm behind skin',ins))
for k,v in c.items(): print(k,v,ex[k][0]); 
print('reverse entries:');[print(k,x) for k in ex if k[1]==1 for x in ex[k]]
