import sys,collections,numpy as np;from mathutils import Vector;from mathutils.bvhtree import BVHTree
S,sl=sys.argv[-2:];Z=np.load(f'{S}/out/{sl}.npz');P,N,Q,Gf=[],[],[],[]
for k in Z.files:
    if k.endswith('|0|p') and k.split('|')[1] in('paint','chrome','plastic','glass'):
        p=Z[k].astype(float);c=p.mean(1);s=(np.abs(c[:,0])<.8)&(c[:,2]>1.3)&(c[:,1]>.4);P.append(p[s]);N.append(Z[k[:-1]+'n'].astype(float)[s]);Q+=[k[:-4]]*int(s.sum());g=k[:-1]+'g';Gf.append(Z[g][s] if g in Z.files else np.zeros(int(s.sum()),bool))
P,N,Q,Gf=np.concatenate(P),np.concatenate(N),np.array(Q),np.concatenate(Gf);g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);f=(g*N.mean(1)).sum(1)<0;g[f]*=-1;T=BVHTree.FromPolygons(P.reshape(-1,3).tolist(),np.arange(len(P)*3).reshape(-1,3).tolist())
c0=np.array((-.47,.76,1.98));d=np.array((.12,.80,.62));d/=np.linalg.norm(d);o0=c0+d*1.2;R_=np.cross(d,[0,1,0]);R_/=np.linalg.norm(R_);U=np.cross(R_,d);C=collections.Counter();ex=[]
for py in np.arange(540,690,.5):
    for px in np.arange(375,412,.1):
        t=c0+R_*((px/900-.5)*.5)+U*((.5-py/760)*.5*760/900);v=t-o0;v/=np.linalg.norm(v);o=Vector(o0);seen=None;path=[]
        for _ in range(8):
            h=T.ray_cast(o,Vector(v),3)
            if h[0] is None: break
            path.append((Q[h[2]],int(h[2]),bool(g[h[2]]@v<0)))
            if g[h[2]]@v<0: seen=h;break
            o=h[0]+Vector(v)*1e-5
        k=(Q[seen[2]]+(' gap' if Gf[seen[2]] else '')) if seen else 'nothing';C[k]+=1
        if k!='hood|paint': ex.append((k+' gap?',round(seen[0].x,4) if seen else 0,round(seen[0].z,4) if seen else 0,round(seen[0].y,4) if seen else None,(px,py),path[:3]))
print(sl,C.most_common(8));e=ex;print(len(e),e[:6],e[-4:])
if e:
    m=e[len(e)//2];c=P.mean(1);w=np.array([(m[3] or .76)]);print('faces near',m)
    dd=np.min(np.hypot(P[:,:,0]-m[1],P[:,:,2]-m[2]),1);
    for i in np.argsort(np.hypot(c[:,0]-m[1],c[:,2]-m[2]))[:10]: print('  ',Q[i],'gap' if Gf[i] else '',P[i].round(4).tolist(),'n',(g[i]/np.linalg.norm(g[i])).round(2).tolist())
