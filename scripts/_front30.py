# what sits between each lens and the new inside. args S set
import sys,numpy as np,collections;from mathutils import Vector;from mathutils.bvhtree import BVHTree
S,sl=sys.argv[-2:];Z=np.load(f'{S}/out/{sl}.npz')
for sd,sx in(('R',1),('L',-1)):
    D_=np.array([.5*sx,0,-.8660254]);E_=np.array([.8660254*sx,0,.5]);P,Q=[],[]
    for k in [k[:-4] for k in Z.files if k.endswith('|0|p')]:
        p=Z[k+'|0|p'].astype(float);c=p.mean(1);s=(c[:,0]*sx>.35)&(c[:,2]<-2.05)&(c[:,1]>.55)&(c[:,1]<1.);P.append(p[s]);Q+=[k]*int(s.sum())
    P=np.concatenate(P);Q=np.array(Q);g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);f=g@D_>0;P,Q=P[f],Q[f];T=BVHTree.FromPolygons(P.reshape(-1,3).tolist(),np.arange(len(P)*3).reshape(-1,3).tolist())
    for lens,good in((f'tail{sd}|red',f'tail{sd}|lamp'),(f'rev{sd}|clear',f'rev{sd}|lamp')):
        C=collections.Counter();ex=collections.defaultdict(list)
        for y in np.arange(.62,.93,.002):
            for a in np.arange(-.87,-.47,.002):
                o=Vector(a*E_+np.array([0,y,0])+D_*3.2);h=T.ray_cast(o,Vector(-D_),2)
                if not h[0] or Q[h[2]]!=lens: continue
                for _ in range(6):
                    h=T.ray_cast(h[0]-Vector(D_)*1e-5,Vector(-D_),1)
                    if not h[0] or Q[h[2]]!=lens: break
                k=Q[h[2]] if h[0] else 'nothing';C[k]+=1;ex[k].append((round(a,3),round(y,3)))
        n=sum(C.values());print(sd,lens,n,{k:(round(100*v/n,1),np.min(ex[k],0).round(3).tolist(),np.max(ex[k],0).round(3).tolist()) if k!=good else round(100*v/n,1) for k,v in C.most_common(8)})
