# rays from outside: does the reduced car show a gap where the full model has a surface? args out slots
import sys,numpy as np;from mathutils.bvhtree import BVHTree;from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:];out,npz=a[:2];Z=np.load(out+'/rawslots.npz');D=np.load(out+'/'+npz)
def tree(L): T=np.concatenate(L);return BVHTree.FromPolygons(T.reshape(-1,3).tolist(),np.arange(len(T)*3).reshape(-1,3).tolist())
ks=[k[:-2] for k in Z.files if k.endswith('|F')];raw=tree([Z[k+'|q'][Z[k+'|F']] for k in ks]);new=tree([D[k] for k in D.files if k.endswith('|0|p')]);rng=np.random.default_rng(3)
P=[k for k in ks if k.endswith('paint')];T=np.concatenate([Z[k+'|q'][Z[k+'|F']] for k in P]);w=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1);n=90000;t=T[rng.choice(len(T),n,p=w/w.sum())].mean(1);d=rng.normal(size=(n,3));d[:,1]=np.abs(d[:,1])*.7;d/=np.linalg.norm(d,axis=1)[:,None];c=bad=0;L=[]
for x,v in zip(t,d):
    o=Vector(x+v*6);v=-Vector(v);h=raw.ray_cast(o,v,12)
    if h[0] is None: continue
    c+=1;g=new.ray_cast(o,v,12)
    if g[0] is None or g[3]>h[3]+.012:
        # only count it if the full model is solid all around this ray (not a real seam between panels)
        s1=v.orthogonal().normalized();s2=v.cross(s1);J=[raw.ray_cast(o+s1*(.004*np.cos(q))+s2*(.004*np.sin(q)),v,12)[3] for q in np.arange(8)*np.pi/4]
        if any(x is None or abs(x-h[3])>.012 for x in J): continue
        bad+=1;L.append(h[0][:])
L=np.array(L);print('rays',c,'gaps',bad,f'{100*bad/c:.3f}%')
if bad:
    u,m=np.unique(np.round(L/.15).astype(int),axis=0,return_counts=True)
    for i in np.argsort(-m)[:14]: print('  near',(u[i]*.15).round(2).tolist(),m[i])
