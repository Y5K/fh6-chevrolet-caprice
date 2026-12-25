# outline of the red lens seen from the rear corner, and the metal parts right behind it. args S
import sys,numpy as np;from mathutils import Vector;from mathutils.bvhtree import BVHTree
S=sys.argv[-1];Z=np.load(S+'/out/slots29.npz');T=lambda P:BVHTree.FromPolygons(P.reshape(-1,3).tolist(),np.arange(len(P)*3).reshape(-1,3).tolist())
P=Z['tailR|red|0|p'].astype(float);d=np.array([.5,0,-.8660254]);e=np.array([.8660254,0,.5]);t=T(P);A=P@e;B=P[:,:,1];print('a',A.min().round(3),A.max().round(3),'y',B.min().round(3),B.max().round(3));xs=np.arange(A.min()-.004,A.max()+.006,.006)
for y in np.arange(B.max()+.003,B.min()-.008,-.008): print('%.3f '%y+''.join('#' if t.ray_cast(Vector(a*e+np.array([0,y,0])+d*3.2),Vector(-d),3)[0] else '.' for a in xs))
for k in('refR|chrome','refaR|chrome','body|chrome','tailR|lamp','chrR|chrome','revR|lamp','revR|clear','pilR|plastic','refR|under'):
    if k+'|0|p' in Z:
        q=Z[k+'|0|p'];c=q.mean(1);s=(c[:,0]>.4)&(c[:,2]<-2.1);print(k,'tris in lamp area',int(s.sum()),'of',len(q),'y range',q[s][:,:,1].min().round(3) if s.any() else '',q[s][:,:,1].max().round(3) if s.any() else '','below .722:',int((c[s][:,1]<.722).sum()))
