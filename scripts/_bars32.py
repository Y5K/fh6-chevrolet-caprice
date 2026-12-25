# the bars in the middle of the grille: which slot, and what lies within 1.5 mm of their upper faces. args S set
import sys,collections,numpy as np;from mathutils import Vector;from mathutils.bvhtree import BVHTree
S,sl=sys.argv[-2:];Z=np.load(f'{S}/out/{sl}.npz');P,N,Q,I=[],[],[],[]
for k in Z.files:
    if k.endswith('|0|p') and not k.split('|')[1] in('glass',):
        p=Z[k].astype(float);c=p.mean(1);s=np.nonzero((c[:,2]>1.8)&(np.abs(c[:,0])<.5)&(c[:,1]>.25)&(c[:,1]<.72))[0]
        if len(s): P.append(p[s]);N.append(Z[k[:-1]+'n'].astype(float)[s]);Q+=[k[:-4]]*len(s);I+=list(s)
P,N,Q,I=np.concatenate(P),np.concatenate(N),np.array(Q),np.array(I);g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);A=np.linalg.norm(g,axis=1);f=(g*N.mean(1)).sum(1)<0;g[f]*=-1;g/=np.maximum(A,1e-12)[:,None]
print('slots near the grille',collections.Counter(Q).most_common(14))
T=BVHTree.FromPolygons(P.reshape(-1,3).tolist(),np.arange(len(P)*3).reshape(-1,3).tolist());F=collections.Counter()
for x in np.arange(-.30,.31,.02):
    for y in np.arange(.30,.70,.002):
        o=Vector((x,y+.35,3.2));v=(Vector((x,y,2.2))-o).normalized()
        for _ in range(6):
            h=T.ray_cast(o,v,3)
            if h[0] is None: break
            if g[h[2]]@np.array(v)<0: F[Q[h[2]]]+=1;break
            o=h[0]+v*1e-5
print('seen from above-front',F.most_common(8))
for slot in [q for q,_ in F.most_common(8) if q.split('|')[1]=='chrome']:
    s=np.nonzero((Q==slot)&(g[:,1]>.45)&(np.abs(P.mean(1)[:,0])<.45))[0]
    if not len(s): continue
    rng=np.random.default_rng(1);C=collections.Counter();nt=8000
    for j in rng.choice(s,nt,p=A[s]/A[s].sum()):
        p=rng.dirichlet((1,1,1))@P[j]
        for sg in(1,-1):
            h=T.ray_cast(Vector(p+sg*g[j]*2e-6),Vector(sg*g[j]),.0015)
            if h[0] and h[2]!=j and abs(g[h[2]]@g[j])>.5: C[(Q[h[2]],'over' if sg>0 else 'below','<.2' if h[3]<2e-4 else '<.6' if h[3]<6e-4 else '<1.5')]+=1
    m=N[s];an=np.degrees(np.arccos(np.clip((m*g[s][:,None]).sum(2),-1,1)));q=P[s].reshape(-1,3)
    print(slot,'upper faces',len(s),'y',np.unique(np.round(P[s].mean(1)[:,1],2)),'close faces of',nt,C.most_common(6),'shading off the face deg',np.percentile(an,[50,95,100]).round(1),'widest edge mm',round(np.linalg.norm(P[s]-np.roll(P[s],1,1),axis=2).max()*1e3))
