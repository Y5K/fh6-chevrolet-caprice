# outline and profile of the fuel door, and the crease line of the bonnet, from the full model. args S
import sys,numpy as np;from mathutils import Vector;from mathutils.bvhtree import BVHTree
S=sys.argv[-1];R=np.load(S+'/out/rawslots27.npz')
def tr(k,f): q=R[k+'|q'].astype(float)[R[k+'|F']];q=q[f(q.mean(1))];return q,BVHTree.FromPolygons(q.reshape(-1,3).tolist(),np.arange(len(q)*3).reshape(-1,3).tolist())
q,T=tr('body|paint',lambda c:(c[:,0]>.6)&(c[:,2]<-1.4)&(c[:,2]>-2.0)&(c[:,1]>.6)&(c[:,1]<1.0));n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
def X(y,z):
    h=T.ray_cast(Vector((1.2,y,z)),Vector((-1,0,0)),.6);return (h[0].x,h[2]) if h[0] is not None else (np.nan,-1)
Y=np.arange(.68,.94,.002);Zs=np.arange(-1.86,-1.5,.002);H=np.array([[X(y,z)[0] for z in Zs] for y in Y])
# groove: lower than the median of the neighbourhood by over 1.5 mm
from numpy.lib.stride_tricks import sliding_window_view as sw
P=np.pad(H,12,mode='edge');med=np.nanmedian(sw(P,(25,25)).reshape(*H.shape,-1),-1);g=(med-H)>.0015;yy,zz=np.nonzero(g);py,pz=Y[yy],Zs[zz];rng=np.random.default_rng(0);best=(0,)
for _ in range(3000):
    i=rng.choice(len(py),3,replace=False);A=np.column_stack([2*py[i],2*pz[i],np.ones(3)]);
    if abs(np.linalg.det(A))<1e-7: continue
    s=np.linalg.solve(A,py[i]**2+pz[i]**2);r=np.sqrt(max(s[2]+s[0]**2+s[1]**2,0));
    if not .05<r<.11: continue
    k=(np.abs(np.hypot(py-s[0],pz-s[1])-r)<.003).sum()
    if k>best[0]: best=(k,s[0],s[1],r)
_,cy,cz,r=best;print('circle fit',best,'groove cells',len(py))
for deg in range(0,360,45):
    a=np.radians(deg);rr=np.arange(r-.016,r+.0165,.0015);print(deg,[round((X(cy+t*np.sin(a),cz+t*np.cos(a))[0])*1e3,1) for t in rr])
d=np.hypot(q.mean(1)[:,1]-cy,q.mean(1)[:,2]-cz);out=np.array([T.ray_cast(Vector(c+m*2e-4*(1 if m[0]>0 else -1)),Vector((1,0,0)),.6)[0] is None for c,m in zip(q.mean(1),n)])
print('outer faces by radius',[(round(x,3),int(((d>=x)&(d<x+.004)&out).sum())) for x in np.arange(r-.03,r+.04,.004)])
np.save(S+'/out/flap29.npy',np.array([cy,cz,r]))
# bonnet: from above, slope jump over x
q,T=tr('hood|paint',lambda c:c[:,1]>.3);n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
for z in np.arange(1.0,2.2,.1):
    xs=np.arange(.25,.72,.004);sl=[]
    for x in xs:
        h=T.ray_cast(Vector((x,1.3,z)),Vector((0,-1,0)),1);m=n[h[2]]*np.sign(n[h[2]][1]) if h[0] is not None else None;sl.append(np.degrees(np.arctan2(m[0],m[1])) if m is not None else np.nan)
    sl=np.array(sl);print('z',round(z,2),'slope',' '.join('.' if np.isnan(v) else str(int(round(v))) for v in sl[::3]),'| steepest at x',round(xs[int(np.nanargmax(sl))],3) if np.isfinite(sl).any() else '')
