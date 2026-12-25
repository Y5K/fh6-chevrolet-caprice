import sys,numpy as np;sys.path.insert(0,sys.argv[1]);from fz import *
for f in sys.argv[2:]:
    M=Model(f);print('==',f.split('/')[-1],len(M.d),'mats',{i:m[0] for i,m in M.mats.items()},'vb',{k:v.shape for k,v in M.vb.items()},'ib',len(M.ib),'mbuf',list(getattr(M,'mb',{})))
    print('bones',[(b[0],b[1],M.W[i][3,:3].round(3).tolist()) for i,b in enumerate(M.bones)])
    for m in M.meshes:
        g=M.geo(m);p=g['pos'];print(m.name,'mat',m.mat,'bone',m.bone,'lod',m.lod,m.l1,m.l2,'vbs',[v[:4] for v in m.vbs],'base',m.base,'start',m.start,'tri',len(g['tri']),'pts',len(p),'mb',m.mbuf,'lo',p.min(0).round(3),'hi',p.max(0).round(3))
