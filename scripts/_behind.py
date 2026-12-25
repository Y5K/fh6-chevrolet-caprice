# what is seen through the red lenses and the windows: raw against game model. args S slots
import sys,numpy as np;from mathutils.bvhtree import BVHTree;from mathutils import Vector
S,sl=sys.argv[-2:];sys.path.insert(0,S+'/scripts');Z=np.load(S+'/out/rawslots27.npz');D=np.load(f'{S}/out/{sl}.npz')
def tr(L):
    T=np.concatenate(L);return BVHTree.FromPolygons(T.reshape(-1,3).tolist(),np.arange(len(T)*3).reshape(-1,3).tolist()),T
def near(T): return T[(np.abs(T.mean(1)[:,0])>.45)&(T.mean(1)[:,2]<-1.6)&(T.mean(1)[:,1]>.55)]
rk=[k[:-2] for k in Z.files if k.endswith('|F') and not k.startswith('new27') and 'red' not in k and 'glass' not in k];dk=[k for k in D.files if k.endswith('|0|p') and 'red' not in k and 'glass|' not in k and not k.startswith('ref')]
def lab(ks,g):
    L=[near(g(k)) for k in ks];n=np.concatenate([np.full(len(x),i) for i,x in enumerate(L)]);b,T=tr(L);return b,T,n
rb,rT,rn=lab(rk,lambda k:Z[k+'|q'][Z[k+'|F']].astype(float));dk+=[k for k in D.files if k.startswith('ref') and k.endswith('|0|p')];db,dT,dn=lab(dk,lambda k:D[k].astype(float));G=np.cross(dT[:,1]-dT[:,0],dT[:,2]-dT[:,0])
NN=np.concatenate([near(D[k].astype(float)) for k in []]) if 0 else None
rng=np.random.default_rng(2)
for s,sg in(('L',-1),('R',1)):
    P=D[f'tail{s}|red|0|p'].astype(float);w=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1);n=9000;t=P[rng.choice(len(P),n,p=w/w.sum())];r=rng.dirichlet((1,1,1),n);q=(t*r[:,:,None]).sum(1);a={};b={}
    for i in range(n):
        d=np.array([sg*rng.uniform(.1,1.2),rng.uniform(-.1,.5),-1+rng.uniform(0,.9)]);d/=np.linalg.norm(d);o=q[i]-d*.0008;h=rb.ray_cast(Vector(o),Vector(-d),3);k=rk[rn[h[2]]]+(' far' if h[3]>.13 else '') if h[0] is not None else 'nothing';a[k]=a.get(k,0)+1
        o_=Vector(o);t_=0;k='nothing'
        for _ in range(12):
            h=db.ray_cast(o_,Vector(-d),3)
            if h[0] is None: break
            t_+=h[3]
            if G[h[2]]@d>0: k=dk[dn[h[2]]][:-4]+(' far' if t_>.13 else '');break
            o_=h[0]-Vector(d)*1e-5
        b[k]=b.get(k,0)+1
    f=lambda x:{k:round(100*v/n,1) for k,v in sorted(x.items(),key=lambda q:-q[1])[:9]};print(s,'full model:',f(a));print(s,'game model:',f(b))
