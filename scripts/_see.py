# sight lines into the grille and headlamps; only faces turned to the viewer count, as in the game. args: S slots level
import sys,numpy as np;from mathutils.bvhtree import BVHTree;from mathutils import Vector
S,sl,l=sys.argv[-3:];D=np.load(f'{S}/out/{sl}.npz');ks=[k[:-4] for k in D.files if k.endswith(f'|{l}|p') and not k.endswith('ref') and 'glass|' not in k and '|glass' not in k];T=np.concatenate([D[f'{k}|{l}|p'] for k in ks]).astype(float);nm=np.concatenate([np.full(len(D[f'{k}|{l}|p']),i) for i,k in enumerate(ks)]);s=T.mean(1)[:,2]>.6;T,nm=T[s],nm[s];n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);b=BVHTree.FromPolygons(T.reshape(-1,3).tolist(),np.arange(len(T)*3).reshape(-1,3).tolist());rng=np.random.default_rng(5)
def go(lab,box,zt,N,deep,spread):
    miss=0;L=[];C={}
    for _ in range(N):
        x=rng.uniform(box[0],box[1])*(1 if lab=='grille' else rng.choice([-1,1]));y=rng.uniform(box[2],box[3]);p=np.array([x,y,zt(x,y)]);d=np.array([rng.normal()*spread+(0 if lab=='grille' else np.sign(x)*.3),rng.uniform(-.15,.9),1.]);d/=np.linalg.norm(d);o=p+d*3;t=0
        for _k in range(40):
            h=b.ray_cast(Vector(o-d*t),Vector(-d),8)
            if h[0] is None: hit=None;break
            t+=h[3]+1e-5;i=h[2]
            if n[i]@d>0: hit=i;break
        else: hit=None
        if hit is None or t-3>deep: miss+=1;L.append(p)
        else: C[ks[nm[hit]]]=C.get(ks[nm[hit]],0)+1
    print(lab,'level',l,'lines',N,'see-through',miss,'| seen:',{k:round(100*v/N,1) for k,v in sorted(C.items(),key=lambda q:-q[1])[:7]})
    if miss: L=np.array(L);print('   at',L[:6].round(3).tolist())
go('grille',(-.33,.33,.45,.60),lambda x,y:2.2798-.348*(y-.4269)-.0905*abs(x)-.17*x*x,15000,.22,.7);go('lamps',(.47,.76,.50,.64),lambda x,y:2.33-.5*abs(x),15000,.45,.35)
