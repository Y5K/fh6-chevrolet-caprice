import sys,numpy as np;from mathutils.bvhtree import BVHTree
S=sys.argv[-1];sys.path.insert(0,S+'/scripts');from cull import load
R=load(S+'/out');rng=np.random.default_rng(2)
def sm(T,n=6000):
    a=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1);i=rng.choice(len(T),n,p=a/a.sum());r=np.sort(rng.random((n,2)),1);return np.einsum('ni,nij->nj',np.column_stack([r[:,0],r[:,1]-r[:,0],1-r[:,1]]),T[i])
def bv(T): return BVHTree.FromPolygons(T.reshape(-1,3).tolist(),np.arange(len(T)*3).reshape(-1,3).tolist())
q,F=R['body|chrome'];T=q[F];c=T.mean(1);T=T[(c[:,2]>1.6)&(np.abs(c[:,0])>.42)];X=sm(T)
for v in('24','25'):
    Z=np.load(f'{S}/out/slots{v}.npz');p=Z['grille|chrome|0|p'];b=bv(p);d=np.array([b.find_nearest(x)[3] for x in X])*1000;print('v'+v,'headlamp chrome tris',int((np.abs(p.mean(1)[:,0])>.42).sum()),'distance mm median %.2f 95%% %.2f max %.2f'%(np.median(d),np.percentile(d,95),d.max()))
f=d>1.5;print('v2 far samples',int(f.sum()),'of',len(d),X[f].min(0).round(3),X[f].max(0).round(3))
from cull import comps
u,w=np.unique(np.round(T.reshape(-1,3)*1e5).astype(int),axis=0,return_inverse=True);k=comps(u/1e5,w.reshape(-1,3));tc=T.mean(1)
for g in np.unique(k):
    m=k==g;e=np.array([b.find_nearest(x)[3] for x in tc[m]])*1000
    if e.max()>1.5: print('v2 part',int(m.sum()),'faces, off',int((e>1.5).sum()),tc[m].min(0).round(3),tc[m].max(0).round(3),'area cm2',round(float(np.linalg.norm(np.cross(T[m][:,1]-T[m][:,0],T[m][:,2]-T[m][:,0]),axis=1).sum()*5000),1))
