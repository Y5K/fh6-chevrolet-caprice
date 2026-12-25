# see-through spots over the bonnet from 7 player angles: rays that first meet the back of a bonnet face and then something else. args S set
import sys,collections,numpy as np;from mathutils import Vector;from mathutils.bvhtree import BVHTree
S,sl=sys.argv[-2:];Z=np.load(f'{S}/out/{sl}.npz');P,N,Q=[],[],[]
for k in Z.files:
    if k.endswith('|0|p') and k.split('|')[1] in('paint','chrome','plastic','gold','glass','under'): p=Z[k].astype(float);s=p.mean(1)[:,2]>.3;P.append(p[s]);N.append(Z[k[:-1]+'n'].astype(float)[s]);Q+=[k[:-4]]*int(s.sum())
P,N,Q=np.concatenate(P),np.concatenate(N),np.array(Q);g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);f=(g*N.mean(1)).sum(1)<0;g[f]*=-1;T=BVHTree.FromPolygons(P.reshape(-1,3).tolist(),np.arange(len(P)*3).reshape(-1,3).tolist());R=[]
h=Q=='hood|paint';H=P[h&(g[:,1]>0)];a=np.linalg.norm(np.cross(H[:,1]-H[:,0],H[:,2]-H[:,0]),axis=1);rng=np.random.default_rng(3)
for nm,o in(('front high',(0,2.2,4.2)),('front low',(0,1.1,4.6)),('left',(-2.6,1.7,3.2)),('right',(2.6,1.7,3.2)),('above',(0,3.6,1.7)),('cockpit',(-.35,1.15,-.2)),('side',(3.2,1.2,1.5))):
    o=np.array(o,float);j=rng.choice(len(H),24000,p=a/a.sum());w=rng.dirichlet((1,1,1),24000);t=(H[j]*w[:,:,None]).sum(1);n=0;C=collections.Counter()
    for q in t:
        v=Vector(q-o).normalized();c=Vector(o);back=False
        for _ in range(8):
            x=T.ray_cast(c,v,9)
            if x[0] is None: break
            if g[x[2]]@np.array(v)<0:
                if back and Q[x[2]]!='hood|paint': n+=1;C[Q[x[2]]]+=1
                break
            back|=Q[x[2]]=='hood|paint';c=x[0]+v*1e-5
    R.append((nm,n,dict(C.most_common(2))))
print(sl,'see-through of 24000 per angle:',R)
