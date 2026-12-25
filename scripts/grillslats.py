import sys,numpy as np
S=sys.argv[1];R=dict(np.load(S+'/out/rawslots_v23.npz'));A=np.load(S+'/ss/gr_op.npy');A=A[A[:,0]<.318]
Zf=lambda x,y:2.2515-.165*np.abs(x)-.42*(y-.52)
xs=A[:,0]
def edge(col,xe):
    c=np.polynomial.polynomial.polyfit(xs[xs>.05],A[xs>.05,col],2);return lambda x:np.polynomial.polynomial.polyval(np.abs(x),c)
lo=(edge(1,0),edge(2,0),.335);up=(edge(5,0),edge(6,0),.360)
P_,F_=[],[];n=0
def put(p,t,out):
    global n
    p,t=np.asarray(p,float),np.asarray(t,int);f=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]);s=(f*out).sum(1)<0;t[s]=t[s][:,::-1];P_.append(p);F_.append(t+n);n+=len(p)
def tube(ring): # list of cross-sections (k points each), open ends
    k=len(ring[0]);p=np.vstack(ring);t=[]
    for a in range(len(ring)-1):
        for i in range(k): j=(i+1)%k;t+=[(a*k+i,a*k+j,(a+1)*k+j),(a*k+i,(a+1)*k+j,(a+1)*k+i)]
    t=np.array(t);c=np.vstack([np.repeat(r.mean(0)[None],k,0) for r in ring]);put(p,t,p[t].mean(1)-c[t].mean(1))
prof=[(-.0034,-.0012),(-.0022,0),(.0022,0),(.0034,-.0012),(.0026,-.025),(-.0030,-.025)]
for y0,y1,xe in(lo,up):
    X=np.concatenate([-np.linspace(0,xe,13)[::-1],np.linspace(0,xe,13)[1:]])
    for fr in(1/3,2/3):
        y=y0(X)+(y1(X)-y0(X))*fr;tube([np.array([[x,yy+dy,Zf(x,yy)-.009+dz] for dy,dz in prof]) for x,yy in zip(X,y)])
    for x in np.arange(-5,6)*.0585+0.:
        if abs(x)>xe-.02: continue
        a,b=y0(x)-.004,y1(x)+.004;tube([np.array([[x+dx,yy,Zf(x,yy)-.0125+dz] for dx,dz in((-.0016,0),(.0016,0),(.0016,-.020),(-.0016,-.020))]) for yy in(a,b)])
    a,b=y0(X)-.010,y1(X)+.010;p=np.vstack([np.column_stack([X,a,Zf(X,a)-.034]),np.column_stack([X,b,Zf(X,b)-.034])]);m=len(X);i=np.arange(m-1);t=np.vstack([np.column_stack([i,i+1,i+1+m]),np.column_stack([i,i+1+m,i+m])]);put(p,t,np.tile([0,0,1.],(len(t),1)))
p,t=np.vstack(P_),np.vstack(F_);g=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]);t=t[g[:,2]>-.8*np.linalg.norm(g,axis=1)];print('insert faces',len(t),'y',p[:,1].min().round(3),p[:,1].max().round(3),'z',p[:,2].min().round(3),p[:,2].max().round(3))
q,F=R['body|plastic|q'],R['body|plastic|F'];c=q[F].mean(1);x=np.abs(c[:,0]);y=c[:,1]
inside=lambda o,g:(x<o[2]+.022)&(y>o[0](x)-g)&(y<o[1](x)+g)
drop=(c[:,2]>Zf(x,y)-.075)&(c[:,2]<2.4)&(inside(lo,.004)|inside(up,.004));print('old blurred mesh faces dropped',int(drop.sum()))
R['drop_plastic']=drop;R['body|plastic|q']=np.vstack([q,p]);R['body|plastic|F']=np.vstack([F,t[:,::-1]+len(q)])
# plain centre: the bowtie and its chrome edge come off, the bar behind stays
sys.path.insert(0,S+'/scripts');from cull import comps
q,F=R['body|chrome|q'],R['body|chrome|F'];_,w=np.unique(np.round(q*1e5).astype(int),axis=0,return_inverse=True);W=w.reshape(-1)[F];u=np.zeros((w.max()+1,3));u[w.reshape(-1)]=q;c=comps(u,W);d=np.zeros(len(F),bool)
for k in np.unique(c[(q[F].mean(1)[:,2]>2.2)&(np.abs(q[F].mean(1)[:,0])<.1)]):
    p=q[F[c==k]].reshape(-1,3)
    if np.abs(p[:,0]).max()<.09 and p[:,1].min()>.48 and p[:,1].max()<.56: d|=c==k
print('logo chrome faces off',int(d.sum()));assert 300<d.sum()<900
bar=[k for k in np.unique(c) if .33<np.abs(q[F[c==k]].reshape(-1,3)[:,0]).max()<.35 and .485<q[F[c==k]].reshape(-1,3)[:,1].min()<.495 and q[F[c==k]].reshape(-1,3)[:,1].max()<.545];assert len(bar)==1
T=q[F[c==bar[0]]];rows=[]
for x0 in np.arange(.10,.325,.015):
    e=[]
    for t in T:
        for i in range(3):
            a,g=t[i],t[(i+1)%3]
            if (a[0]-x0)*(g[0]-x0)<0: e.append((a+(x0-a[0])/(g[0]-a[0])*(g-a))[1:])
    e=np.array(e);sl=e[:,1]+.36*e[:,0];f=e[sl>sl.max()-.0035];lo_=f[f[:,0].argmin()];hi_=f[f[:,0].argmax()];rows.append((x0,*lo_,*hi_))
rows=np.array(rows);fit=[np.polyfit(rows[:,0],rows[:,i],1) for i in range(1,5)];print('bar fit error mm',[round(float(np.abs(np.polyval(fit[i-1],rows[:,0])-rows[:,i]).max()*1000),2) for i in range(1,5)],'middle',[round(float(np.polyval(g,0)),4) for g in fit])
xe=.342;xh=np.concatenate([[0,.0008,.002],np.linspace(.012,xe,14)]);xb=np.concatenate([-xh[::-1],xh[1:]]);ring=[]
for x in xb:
    y0_,z0_,y1_,z1_=[np.polyval(g,abs(x)) for g in fit];h=y1_-y0_
    ring.append(np.array([[x,y0_-.0045,z0_-.030],[x,y0_-.0008,z0_-.0035],[x,y0_+.0006,z0_-.0006],[x,y0_+.0022,z0_+.0002],[x,y0_+h*.5,(z0_+z1_)/2+.0009],[x,y1_-.0022,z1_+.0008],[x,y1_-.0006,z1_],[x,y1_+.0006,z1_-.0025],[x,y1_-.002,z1_-.032]]))
n9=9;bp=np.vstack(ring);bt=np.array([v for a in range(len(ring)-1) for i in range(n9-1) for v in((a*n9+i,(a+1)*n9+i,(a+1)*n9+i+1),(a*n9+i,(a+1)*n9+i+1,a*n9+i+1))]);nn=np.cross(bp[bt[:,1]]-bp[bt[:,0]],bp[bt[:,2]]-bp[bt[:,0]]);
if nn[:,2].sum()<0: bt=bt[:,::-1]
d|=c==bar[0];R['drop_chrome']=d;R['body|chrome|q']=np.vstack([q,bp]);R['body|chrome|F']=np.vstack([F,bt[:,::-1]+len(q)]);print('new bar faces',len(bt))
q,F=R['body|gold|q'],R['body|gold|F'];d=q[F].mean(1)[:,2]>1.6;print('logo gold faces off',int(d.sum()));R['drop_gold']=d
t=np.array([[0,.5,2.09],[.002,.5,2.09],[0,.502,2.09],[0,.5,2.092]]);R['body|gold|q']=np.vstack([q,t]);R['body|gold|F']=np.vstack([F,np.array([[0,2,1],[0,1,3],[1,2,3],[0,3,2]])[:,::-1]+len(q)]) # speck out of sight keeps the file's gold part valid
B=np.load(S+'/ss/ss_parts.npz');occ=R['occ'];m=sum(len(R[f'bumperF|{k}|F']) for k in('paint','plastic','chrome'));tl=[]
for k in('paint','plastic','chrome'): a,b=B[k+'|q'],B[k+'|F'];R[f'bumperF|{k}|q'],R[f'bumperF|{k}|F']=a,b[:,::-1];tl.append(a[b])
R['occ']=np.concatenate([occ[:-m],np.concatenate(tl)])
N=np.load(S+'/ss/orn_parts24.npz')
for k in('chrome','gold'): R[f'orn|{k}|q']=N[k+'|q'];R[f'orn|{k}|F']=N[k+'|F'][:,::-1]
# fog lamp lenses follow the bumper surface
O=np.load(S+'/out/rawslots_ppv.npz')
for s in'LR':
    k=f'headglass{s}|glass';q0,F0=O[k+'|q'],O[k+'|F'];R[k+'|q'],R[k+'|F']=np.vstack([q0,B[f'lens{s}|q']]),np.vstack([F0,B[f'lens{s}|F'][:,::-1]+len(q0)])
np.savez(S+'/out/rawslots.npz',**R)
