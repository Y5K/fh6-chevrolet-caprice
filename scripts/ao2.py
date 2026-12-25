import sys,collections;sys.path.insert(0,sys.argv[1]);from fz import *
import zipfile
o=zipfile.ZipFile(sys.argv[2]);n=zipfile.ZipFile(sys.argv[3]);t=sys.argv[4]
for f in('Platform/body_a','BumperR/bumperR_a','Trunk/trunk_a','bumperf/bumperf_a','bumperf/grille_a','fenders/fenders_a','hood/hood_a','doors/doorhandlelf_a','doors/doorhandlelr_a','sideskirts/skirtl_a'):
    rel=next(r for r in o.namelist() if r.endswith(f+'.modelbin'));print('==',f)
    A=[]
    for z in(o,n): open(t,'wb').write(z.read(rel));A.append(Model(t))
    for x,y in zip(A[0].meshes,A[1].meshes):
        if x.mat<0 or not x.lod&2: continue
        T=np.frombuffer(x.tail[16:-32],'<f4').reshape(5,4)
        g,h=A[0].geo(x),A[1].geo(y);T2=np.frombuffer(y.tail[16:-32],'<f4').reshape(5,4);u=g['uv'][:,2]*T[2][[1,3]]+T[2][[0,2]];v=h['uv'][:,2]*T2[2][[1,3]]+T2[2][[0,2]]
        c=lambda q:None if q['col'] is None else (q['col'].min(0).tolist(),np.median(q['col'],axis=0).tolist(),q['col'].max(0).tolist())
        print(' ',A[0].mats[x.mat][0],'ntri',len(h['tri']),'uv2 orig',u.min(0).round(3),u.max(0).round(3),'new',v[0].round(3),'col orig',c(g),'new',c(h) and c(h)[1])
import os;os.remove(t)
