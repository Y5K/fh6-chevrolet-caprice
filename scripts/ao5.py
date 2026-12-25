# sample every exterior shadow texture at the ORIGINAL car's coordinates and at the Caprice's chosen point
import sys,zipfile,os;sys.path.insert(0,sys.argv[1]);from fz import *
o,n=[zipfile.ZipFile(p) for p in sys.argv[2:4]];Z=np.load(sys.argv[4]);t=sys.argv[5];K=['bumperF_a','bumperR_a','fenders_a','rear_a','hood_a','skirtL_a','doorCardF_a','doorJambs_a','trunkBay_a','headlightL_a','taillightL_a','wing_a']
def smp(a,u): h,w=a.shape;return a[(u[:,1]*h).astype(int)%h,(u[:,0]*w).astype(int)%w]
print('part'.ljust(44),*[k[:9].rjust(16) for k in K])
for f in('Platform/body_a','BumperR/bumperR_a','Trunk/trunk_a','bumperf/bumperf_a','fenders/fenders_a','hood/hood_a','doors/doorhandlelf_a','doors/doorhandlelr_a','sideskirts/skirtl_a','bumperf/grille_a','primarylights/headlightl_a','SecondaryLights/taillightL_a'):
    rel=next(r for r in o.namelist() if r.endswith(f+'.modelbin'));A=[]
    for z in(o,n): open(t,'wb').write(z.read(rel));A.append(Model(t))
    for x,y in zip(A[0].meshes,A[1].meshes):
        if x.mat<0 or not x.lod&2 or y.count<=3: continue
        r=[]
        for M,m in((A[0],x),(A[1],y)): T=np.frombuffer(m.tail[16:-32],'<f4').reshape(5,4);g=M.geo(m);r.append((g['uv'][:,2]*T[2][[1,3]]+T[2][[0,2]],g))
        up=r[0][1]['n'][:,1]
        print((f.split('/')[-1]+' '+A[0].mats[x.mat][0])[:44].ljust(44),*[(lambda v:f"{np.percentile(v,5):.0f}/{np.median(v):.0f}/{v.max():.0f}>{smp(Z[k],r[1][0][:1])[0]:.0f}")(smp(Z[k],r[0][0])).rjust(16) for k in K])
os.remove(t)
