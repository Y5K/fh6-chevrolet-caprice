import sys,numpy as np;from mathutils.bvhtree import BVHTree
S=sys.argv[-1];sys.path.insert(0,S+'/scripts');from cull import load
R=load(S+'/out');Z=np.load(S+'/out/slots24.npz');A=np.concatenate([Z[k] for k in Z.files if k.endswith('|0|p')]);b=BVHTree.FromPolygons(A.reshape(-1,3).tolist(),np.arange(len(A)*3).reshape(-1,3).tolist());rng=np.random.default_rng(3)
for k,(q,F) in R.items():
    if k.endswith('|ref') or len(F)==0: continue
    T=q[F];a=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1);n=4000;i=rng.choice(len(T),n,p=a/a.sum());r=np.sort(rng.random((n,2)),1);X=np.einsum('ni,nij->nj',np.column_stack([r[:,0],r[:,1]-r[:,0],1-r[:,1]]),T[i]);d=np.array([b.find_nearest(x)[3] for x in X])*1000;f=d>4
    if f.mean()>.002: print('COV v24',k,'over 4mm %.2f%%'%(100*f.mean()),'max %.1f'%d.max(),X[f].min(0).round(2),X[f].max(0).round(2))
print('COV done',len(R))
