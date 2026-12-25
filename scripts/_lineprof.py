# where the visible shading steps near the fuel door are, by kind. args S set
import sys,numpy as np,collections
S,sl=sys.argv[-2:];Z=np.load(f'{S}/out/{sl}.npz');ks=[k for k in('qrt|paint','body|paint','bumperR|paint','rdoor|paint','trunk|paint') if k+'|0|p' in Z]
P=np.concatenate([Z[k+'|0|p'].astype(float) for k in ks]);N=np.concatenate([Z[k+'|0|n'].astype(float) for k in ks]);own=np.concatenate([[i]*len(Z[k+'|0|p']) for i,k in enumerate(ks)]);g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-12);c=P.mean(1)
s=(c[:,0]>.70)&(c[:,2]<-1.15)&(c[:,2]>-2.25)&(c[:,1]>.45)&(c[:,1]<1.0)&(N.mean(1)[:,0]>.3);P,N,own,c,g=P[s],N[s],own[s],c[s],g[s];print('outer faces',len(P),{k:int((own==i).sum()) for i,k in enumerate(ks)})
# mean angle between the flat face and its stored directions, and points whose direction is far from the face
d=np.degrees(np.arccos(np.clip((N*g[:,None]).sum(2),-1,1)));print('stored direction away from face >12 deg:',int((d.max(1)>12).sum()));r=np.hypot(c[:,1]-.768,c[:,2]+1.6955)
for i in np.nonzero((d.max(1)>12)&(r<.14))[0][:14]: print(ks[own[i]],c[i].round(3),'r',r[i].round(3),'deg',d[i].round(0),'size mm',(np.linalg.norm(P[i]-np.roll(P[i],1,0),axis=1)*1e3).round(1))
u,iv=np.unique(np.round(P.reshape(-1,3),4),axis=0,return_inverse=True);f=iv.reshape(-1,3);E=collections.defaultdict(list)
for i,t in enumerate(f):
    for a in range(3): E[tuple(sorted((t[a],t[(a+1)%3])))].append(i)
o=np.array([(u[a]+u[b])/2 for (a,b),v in E.items() if len(v)==1]);ln=np.array([np.linalg.norm(u[a]-u[b]) for (a,b),v in E.items() if len(v)==1])
# open edges that lie inside the panel: another open edge runs next to them within 2 mm
from itertools import islice
D=np.linalg.norm(o[:,None]-o[None],axis=2)+9*np.eye(len(o));print('open edges',len(o),'with a neighbour closer than 3 mm',int((D.min(1)<.003).sum()));h=np.histogram2d(o[:,1],o[:,2],bins=[np.arange(.45,1.01,.05),np.arange(-2.25,-1.14,.1)],weights=ln*1e3)[0].astype(int);print('open edge length mm by height (top row high) and rear to front');print(h[::-1])
