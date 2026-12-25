# point and accuracy audit of the bonnet and the filler flap. args S slots
import sys,numpy as np;from mathutils import Vector;from mathutils.bvhtree import BVHTree
S,sl=sys.argv[-2:];R=np.load(S+'/out/rawslots27.npz');D=np.load(f'{S}/out/{sl}.npz');T=lambda P:BVHTree.FromPolygons(P.reshape(-1,3).tolist(),np.arange(len(P)*3).reshape(-1,3).tolist())
pt=lambda k,l,m=None:len(np.unique(np.round(np.column_stack([(D[f'{k}|{l}|p'] if m is None else D[f'{k}|{l}|p'][m]).reshape(-1,3)*2e4,(D[f'{k}|{l}|n'] if m is None else D[f'{k}|{l}|n'][m]).reshape(-1,3)*60])).astype(int),axis=0))
P=D['hood|paint|0|p'].astype(float);n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12);N=D['hood|paint|0|n'].mean(1);n[(n*N).sum(1)<0]*=-1;c=P.mean(1);seen=D['hood|paint|seen'] if 'hood|paint|seen' in D.files else None
print('bonnet tris',len(P),'points',[pt('hood|paint',l) for l in range(4)],'facing up',int((n[:,1]>.3).sum()),'points up',pt('hood|paint',0,n[:,1]>.3),'down',int((n[:,1]<-.1).sum()),pt('hood|paint',0,n[:,1]<-.1),'rest',pt('hood|paint',0,(n[:,1]<=.3)&(n[:,1]>=-.1)))
print('hood parts',[(k,len(D[k])) for k in D.files if k.startswith('hood') and k.endswith('|p')])
q,F=R['hood|paint|q'] if 'hood|paint|q' in R.files else (None),R['hood|paint|F'] if 'hood|paint|F' in R.files else None
for k in R.files:
    if k.endswith('|F') and k.startswith(('hood','body|paint')): p=R[k[:-2]+'|q'][R[k]];cc=p.mean(1);print(k,len(p),p.reshape(-1,3).min(0).round(2),p.reshape(-1,3).max(0).round(2))
for k in D.files:
    if k.endswith('|0|p'):
        c=D[k].mean(1);m=(c[:,0]>.6)&(np.hypot(c[:,1]-.80,c[:,2]+1.44)<.11)
        if m.any(): print('flap area',k,int(m.sum()),'points',pt(k[:-4],0,m))
