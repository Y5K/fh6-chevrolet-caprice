# where the lens shows nothing: is there a full-model face there, and does the game model have it turned away? args S slots
import sys,numpy as np;from mathutils import Vector;from mathutils.bvhtree import BVHTree
S,sl=sys.argv[-2:];Z=np.load(f'{S}/out/{sl}.npz');R=np.load(S+'/out/rawslots27.npz')
def T(P): return BVHTree.FromPolygons(P.reshape(-1,3).tolist(),np.arange(len(P)*3).reshape(-1,3).tolist())
ks=[k[:-4] for k in Z.files if k.endswith('|0|p') and k.split('|')[1] not in('glass','red')];P=[Z[k+'|0|p'].astype(float) for k in ks];ow=np.repeat(np.arange(len(ks)),[len(p) for p in P]);P=np.concatenate(P);s=P.mean(1)[:,2]<-1.6;P,ow=P[s],ow[s];n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12);N=np.concatenate([Z[k+'|0|n'] for k in ks])[s].mean(1);n[(n*N).sum(1)<0]*=-1;G=T(P)
kr=[k[:-2] for k in R.files if k.endswith('|F') and not k.startswith('new27') and k.split('|')[1] not in('glass','red')];Q=[R[k+'|q'][R[k+'|F']].astype(float) for k in kr];oq=np.repeat(np.arange(len(kr)),[len(q) for q in Q]);Q=np.concatenate(Q);s=Q.mean(1)[:,2]<-1.6;Q,oq=Q[s],oq[s];F=T(Q)
rng=np.random.default_rng(1)
for sd in 'LR':
    L=Z[f'tail{sd}|red|0|p'].astype(float);a=np.linalg.norm(np.cross(L[:,1]-L[:,0],L[:,2]-L[:,0]),axis=1);x=-1 if sd=='L' else 1;C={};pts=[]
    for i in rng.choice(len(L),6000,p=a/a.sum()):
        w=rng.dirichlet([1,1,1]);p=w@L[i];d=np.array([x*rng.uniform(0,1.6),rng.uniform(-.1,.5),-1]);d/=np.linalg.norm(d);o=p-d*.0005;v=-d
        # game: skip faces turned away, note the first of them
        away=None;q=Vector(o);hit=None;dist=0
        for _ in range(12):
            h=G.ray_cast(q,Vector(v),.45)
            if h[0] is None: break
            if n[h[2]]@v<0: hit=h;break
            if away is None: away=ks[ow[h[2]]]
            q=h[0]+Vector(v)*2e-5
        f=F.ray_cast(Vector(o),Vector(v),.45)
        if hit is None:
            k=('game: turned away '+away if away else 'game: no face','full: '+(kr[oq[f[2]]] if f[0] is not None else 'nothing'));C[k]=C.get(k,0)+1
    print(sd,{' / '.join(k):round(100*c/6000,2) for k,c in sorted(C.items(),key=lambda t:-t[1])[:8]})
