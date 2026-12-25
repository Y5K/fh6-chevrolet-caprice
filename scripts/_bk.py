import sys,zipfile,numpy as np
a=sys.argv[sys.argv.index('--')+1:];S=a[0];sys.path.insert(0,S+'/scripts');from fz import *;from mathutils.kdtree import KDTree
D=np.load(S+'/out/slots26.npz');z=zipfile.ZipFile(S+'/build/caprice26.zip');t=S+'/ss/bk26.modelbin';open(t,'wb').write(z.read(next(n for n in z.namelist() if n.endswith('/hood_a.modelbin'))));M=Model(t)
for m in M.meshes:
    if m.mat<0: continue
    k=M.mats[m.mat][0]
    if 'hoodbadge' not in k or m.count<=3: continue
    g=M.geo(m);tr=g['tri'];p=g['pos'][tr].reshape(-1,3);n=g['n'][tr].reshape(-1,3);s='gold' if k.startswith('frame') else 'chrome';l={2:0,3:0}.get(m.lod&3 and 2,None) if m.lod&3 else 1 if m.lod&4 else 2 if m.lod&24 else 3
    P=D[f'orn|{s}|{l}|p'].reshape(-1,3);N=D[f'orn|{s}|{l}|n'].reshape(-1,3);kd=KDTree(len(P));[kd.insert(q,i) for i,q in enumerate(P)];kd.balance();d=max(kd.find(q)[2] for q in p);an=max(min(np.degrees(np.arccos(np.clip(n[j]@N[i]/np.linalg.norm(N[i]),-1,1))) for _,i,_ in kd.find_range(p[j],1e-4)) if kd.find_range(p[j],1e-4) else 99 for j in range(len(p)));print(k,'level mask',m.lod,'tris',len(tr),'design',len(P)//3,'max position error mm',round(d*1e3,3),'max shading error deg',round(float(an),2))
