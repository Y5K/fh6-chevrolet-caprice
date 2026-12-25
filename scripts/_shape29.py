import sys,numpy as np
S=sys.argv[-1];R=np.load(S+'/out/rawslots27.npz')
def weld(q,F):
    u,iv=np.unique(np.round(q[F].reshape(-1,3),5),axis=0,return_inverse=True);f=iv.reshape(-1,3);f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])];_,k=np.unique(np.sort(f,1),axis=0,return_index=True);return u,f[np.sort(k)]
def edges(u,f):
    n=np.cross(u[f[:,1]]-u[f[:,0]],u[f[:,2]]-u[f[:,0]]);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12);e=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1);k=np.tile(np.arange(len(f)),3);o=np.lexsort(e.T[::-1]);e,k=e[o],k[o];s=(e[1:]==e[:-1]).all(1);i=np.nonzero(s)[0];a=np.degrees(np.arccos(np.clip((n[k[i]]*n[k[i+1]]).sum(1),-1,1)));_,ct=np.unique(e,axis=0,return_counts=True);b=np.unique(e,axis=0)[ct==1];return n,e[i],a,b
q,F=R['hood|paint|q'].astype(float),R['hood|paint|F'];u,f=weld(q,F);n,e,a,b=edges(u,f);print('bonnet welded',len(u),len(f),'border edges',len(b))
c=u[f].mean(1);print('faces up',int((n[:,1]>.3).sum()),'down',int((n[:,1]<-.1).sum()))
m=u[e].mean(1);top=(np.abs(m[:,0])>.28)&(np.abs(m[:,0])<.64)&(m[:,2]>1.0)&(m[:,2]<2.15)
# keep only edges on the outer skin: nothing above
ez=u[e];L=np.linalg.norm(ez[:,1]-ez[:,0],axis=1)
for lo,hi in((2,4),(4,8),(8,15),(15,30),(30,180)): s=top&(a>=lo)&(a<hi);print('edges bending',lo,hi,int(s.sum()),'length m',round(L[s].sum(),2),'mean mm',round(L[s].mean()*1e3,1) if s.any() else '')
# cross sections of the bonnet at some lengthways positions: height and slope over x
up=n[:,1]>.5;P=u[f[up]]
from collections import defaultdict
for z0 in(1.05,1.25,1.45,1.65,1.85,2.0):
    s=((P[:,:,2].min(1)<z0)&(P[:,:,2].max(1)>z0)&(P[:,:,0].mean(1)>.25)&(P[:,:,0].mean(1)<.72));rows=[]
    for t,nn in zip(P[s],n[up][s]):
        pts=[]
        for i,j in((0,1),(1,2),(2,0)):
            if (t[i,2]-z0)*(t[j,2]-z0)<0: w=(z0-t[i,2])/(t[j,2]-t[i,2]);pts.append(t[i]+w*(t[j]-t[i]))
        if len(pts)==2: x=sorted(p[0] for p in pts);rows.append((round(x[0],3),round(x[1],3),round(float(np.degrees(np.arctan2(nn[0],nn[1]))),1),round(float(np.mean([p[1] for p in pts])),4)))
    print('z',z0,[r for r in sorted(rows)][:34])
q,F=R['body|paint|q'].astype(float),R['body|paint|F'];t=q[F];c=t.mean(1);m=(c[:,0]>.68)&(c[:,2]<-1.5)&(c[:,2]>-1.95)&(c[:,1]>.65)&(c[:,1]<.95);u,f=weld(q,F[m]);n,e,a,b=edges(u,f);me=u[e].mean(1);s=a>25;print('flap: welded',len(u),len(f),'sharp edges',int(s.sum()),'at',me[s].min(0).round(3),me[s].max(0).round(3))
sp=me[s];cz,cy=(sp[:,2].min()+sp[:,2].max())/2,(sp[:,1].min()+sp[:,1].max())/2;r=np.hypot(sp[:,1]-cy,sp[:,2]-cz);print('centre y z',round(cy,4),round(cz,4),'radii',np.unique(r.round(3),return_counts=True))
rf=np.hypot(u[f].mean(1)[:,1]-cy,u[f].mean(1)[:,2]-cz);print('faces by radius',[(round(x,3),int(((rf>=x)&(rf<x+.005)).sum())) for x in np.arange(.04,.11,.005)])
