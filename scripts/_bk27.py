# reads the finished file back and compares it with the design. args: S
import sys,zipfile,numpy as np
S=sys.argv[-1];sys.path.insert(0,S+'/scripts');from fz import *;from mathutils.kdtree import KDTree
D=np.load(S+'/out/slots27.npz');z=zipfile.ZipFile(S+'/build/caprice27.zip')
J={'headlightl_a':['headL|chrome','orng|chrome','grille|chrome','headL|lamp'],'headlightr_a':['headR|chrome','orngs|chrome','headR|lamp','bumperF|plastic'],'grille_a':['grille|plastic','grins|plastic'],'headlightlbulbs_a':['indL|amber','hbL|bulb'],'headlightrbulbs_a':['indR|amber','hbR|bulb']}
for f,ks in J.items():
    t=S+'/ss/bk27.modelbin';open(t,'wb').write(z.read(next(n for n in z.namelist() if n.endswith('/'+f+'.modelbin'))));M=Model(t);Q=[];mats={}
    for m in M.meshes:
        if m.mat<0 or not m.lod&2 or m.count<=3: continue
        g=M.geo(m);p=g['pos'][g['tri']];Q.append(p.reshape(-1,3));mats[M.mats[m.mat][0]]=mats.get(M.mats[m.mat][0],0)+len(p)
    Q=np.concatenate(Q);kd=KDTree(len(Q));[kd.insert(q,i) for i,q in enumerate(Q)];kd.balance()
    for k in ks: P=np.unique(D[k+'|0|p'].reshape(-1,3),axis=0);d=np.array([kd.find(q)[2] for q in P])*1e3;print(f,k,'points',len(P),'worst distance to the file mm',d.max().round(3))
    print('   ',mats)
