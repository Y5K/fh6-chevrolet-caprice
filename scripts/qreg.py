# shading error of a slots file against the full-detail model: args scripts out slotsfile
import sys,numpy as np;a=sys.argv[sys.argv.index('--')+1:];sys.path.insert(0,a[0]);from cull import *
from mathutils.bvhtree import BVHTree
out=a[1];D=np.load(out+'/'+a[2]);R=load(out);Z=np.load(out+'/rawslots.npz');rng=np.random.default_rng(1);tot=[]
def fw(q,F):
    # area-weighted corner normals of the source, split at 40 degrees
    f=np.cross(q[F[:,1]]-q[F[:,0]],q[F[:,2]]-q[F[:,0]]);return f
bk={}
for k in D.files:
    if k.endswith('|0|p') and k.split('|')[1]=='paint': bk[k[:-4]]=1
S=[];N=[]
for k,(q,F) in R.items():
    if k.endswith('paint'): F=F[:,::-1];S.append(q[F])
S=np.concatenate(S);n=np.cross(S[:,1]-S[:,0],S[:,2]-S[:,0]);ar=np.linalg.norm(n,axis=1);n/=np.maximum(ar,1e-12)[:,None]
for s in bk:
    p,nn=D[s+'|0|p'],D[s+'|0|n'];mk=D[s+'|seen'] if s+'|seen' in D.files else np.ones(len(p),bool);p,nn=p[mk],nn[mk];g=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);w=np.linalg.norm(g,axis=1);i=rng.choice(len(p),4000,p=w/w.sum());r=np.sort(rng.random((4000,2)),1);b=np.column_stack([r[:,0],r[:,1]-r[:,0],1-r[:,1]]);x=np.einsum('ni,nij->nj',b,p[i]);m=np.einsum('ni,nij->nj',b,nn[i]);m/=np.linalg.norm(m,axis=1,keepdims=True)
    if 'bv' not in globals(): bv=BVHTree.FromPolygons(S.reshape(-1,3).tolist(),np.arange(len(S)*3).reshape(-1,3).tolist())
    e=[];d=[]
    for y,z in zip(x,m):
        c=bv.find_nearest(y);j=c[2];d.append(c[3]);e.append(np.degrees(np.arccos(np.clip(abs(n[j]@z),0,1))))
    e=np.array(e);ax=np.abs(x[:,0]);
    for nm,m_ in(('arch',(ax>.6)&(x[:,1]<.8)&(x[:,2]<-1)),('roof',x[:,1]>1.25),('rest',(x[:,1]>=.8)&(x[:,1]<=1.25))):
        if m_.any() and s=='body|paint': print('   ',nm,int(m_.sum()),'over 10deg %.1f%% over 5deg %.1f%%'%(100*(e[m_]>10).mean(),100*(e[m_]>5).mean()),'tris')
    print(f'{s:16s} tris {len(p):6d}  shading error median {np.median(e):4.1f}  95% {np.percentile(e,95):5.1f}  over 10deg {100*(e>10).mean():4.1f}%   surface error 95% {1000*np.percentile(d,95):.2f} mm')
