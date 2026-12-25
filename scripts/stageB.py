# mark triangles visible from outside; run in parallel shares: args out share nshares
import sys,numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
out,sh,ns=sys.argv[sys.argv.index('--')+1:][:3];sh,ns=int(sh),int(ns);Z=np.load(out+'/rawslots.npz');O=Z['occ']
bv=BVHTree.FromPolygons(O.reshape(-1,3).tolist(),np.arange(len(O)*3).reshape(-1,3).tolist())
i=np.arange(72)+.5;ph=np.arccos(1-2*i/72);th=np.pi*(1+5**.5)*i;D=np.column_stack([np.cos(th)*np.sin(ph),np.cos(ph),np.sin(th)*np.sin(ph)]);D=D[D[:,1]>-.25];DV=[Vector(d) for d in D];res={}
for key in [k[:-2] for k in Z.files if k.endswith('|F')]:
    q,F=Z[key+'|q'],Z[key+'|F'];idx=np.arange(sh,len(F),ns);r=np.zeros(len(idx),bool);T=q[F[idx]];C=T.mean(1);N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12);A=N@D.T
    W=np.array([(1/3,1/3,1/3),(.9,.05,.05),(.05,.9,.05),(.05,.05,.9),(.48,.48,.04),(.04,.48,.48),(.48,.04,.48),(.6,.2,.2),(.2,.6,.2),(.2,.2,.6)]);E=np.linalg.norm(T-np.roll(T,1,1),axis=2).max(1)
    for j in range(len(idx)):
        n=Vector(N[j]);o=np.argsort(-np.abs(A[j]));o=[e for e in o if abs(A[j,e])>=.06]
        for w in W[:1 if E[j]<.002 else 4 if E[j]<.006 else 10]:
            c=Vector(w@T[j]);p1,p2=c+n*.0006,c-n*.0006
            if any(bv.ray_cast(p1 if A[j,e]>0 else p2,DV[e],8)[0] is None for e in o): r[j]=True;break
    res[key]=r
np.savez(f'{out}/vis{sh}.npz',**res)
