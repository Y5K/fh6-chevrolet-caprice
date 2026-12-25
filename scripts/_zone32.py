# shading error against the full model by slot in the front corner area. args S set
import sys,numpy as np;from mathutils import Vector;from mathutils.bvhtree import BVHTree
S,sl=sys.argv[-2:];Z=np.load(f'{S}/out/{sl}.npz');RW=np.load(S+'/out/rawslots27.npz');nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
box=lambda c:(np.abs(c[:,0])<.95)&(c[:,2]>1.2)&(c[:,1]>.55)
P,N,Q=[],[],[]
for k in Z.files:
    if k.endswith('|0|p'):
        p=Z[k].astype(float);s=box(p.mean(1))
        if k.split('|')[1] in('paint','chrome','plastic','glass'): P.append(p[s]);N.append(Z[k[:-1]+'n'].astype(float)[s]);Q+=[k[:-4]]*int(s.sum())
P,N,Q=np.concatenate(P),np.concatenate(N),np.array(Q);g=nz(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]));f=(g*N.mean(1)).sum(1)<0;g[f]*=-1;T=BVHTree.FromPolygons(P.reshape(-1,3).tolist(),np.arange(len(P)*3).reshape(-1,3).tolist())
RP,RN,RQ=[],[],[]
for k in [k[:-2] for k in RW.files if k.endswith('|F') and not k.startswith('new27')]:
    t=RW[k+'|q'][RW[k+'|F']].astype(float);n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);u,iv=np.unique(np.round(t.reshape(-1,3)*2e4).astype(int),axis=0,return_inverse=True);iv=iv.reshape(-1,3);vn=np.zeros((len(u),3));[np.add.at(vn,iv[:,j],n) for j in range(3)];m=nz(vn)[iv];fn=nz(n);bad=(m*fn[:,None]).sum(2)<.8;m[bad]=np.repeat(fn[:,None],3,1)[bad];s=box(t.mean(1));RP.append(t[s]);RN.append(m[s]);RQ+=[k]*int(s.sum())
RP,RN,RQ=np.concatenate(RP),np.concatenate(RN),np.array(RQ);RT=BVHTree.FromPolygons(RP.reshape(-1,3).tolist(),np.arange(len(RP)*3).reshape(-1,3).tolist())
def hit(T,P,N,x,z):
    h=T.ray_cast(Vector((x,1.6,z)),Vector((0,-1,0)),1.2)
    if h[0] is None: return None
    j=h[2];a,b,c=P[j];M=np.column_stack([b-a,c-a]);w=np.linalg.lstsq(M,np.array(h[0])-a,rcond=None)[0];n=nz((1-w.sum())*N[j,0]+w[0]*N[j,1]+w[1]*N[j,2]);return h[0].y,(n if n[1]>0 else -n),j
E={}
for x in np.arange(-.80,.80,.006):
    for z in np.arange(1.25,2.16,.006):
        a,b=hit(T,P,N,x,z),hit(RT,RP,RN,x,z)
        if a and b and abs(a[0]-b[0])<.006 and Q[a[2]].split('|')[1]=='paint': E.setdefault((Q[a[2]],RQ[b[2]]),[]).append((x,z,np.degrees(np.arccos(np.clip(a[1]@b[1],-1,1))),(a[0]-b[0])*1e3))
for k,v in sorted(E.items(),key=lambda t:-len(t[1])):
    v=np.array(v)
    if len(v)<40: continue
    fr=(np.abs(v[:,0])>.25)&(np.abs(v[:,0])<.62)&(v[:,1]>1.80);w=v[fr];print(k,'samples',len(v),'error deg median/95/99',np.percentile(v[:,2],[50,95,99]).round(2),'mm',np.abs(v[:,3]).max().round(2),'| front corners',len(w),np.percentile(w[:,2],[50,95,99]).round(2) if len(w) else '')
for s in('hood|paint','bumperF|paint','fender|paint','cowl|paint'):
    p=Z[s+'|0|p'];n=Z[s+'|0|n'];pc=lambda p,n:len(np.unique(np.round(np.column_stack([p.reshape(-1,3)*2e4,n.reshape(-1,3)*60])).astype(int),axis=0));c=p.mean(1);r=(np.abs(c[:,0])>.25)&(np.abs(c[:,0])<.62)&(c[:,2]>1.8)&(c[:,1]>.62);print(s,'tris',len(p),'points',pc(p,n),'in corners tris',int(r.sum()),'points',pc(p[r],n[r]) if r.any() else 0,'box',p.reshape(-1,3).min(0).round(2),p.reshape(-1,3).max(0).round(2))
