import sys,numpy as np
S=sys.argv[1];sys.path.insert(0,S+'/scripts');from cull import comps
R=np.load(S+'/out/rawslots_v23.npz');q,F=R['body|chrome|q'],R['body|chrome|F'];_,w=np.unique(np.round(q*1e5).astype(int),axis=0,return_inverse=True);W=w.reshape(-1)[F];u=np.zeros((w.max()+1,3));u[w.reshape(-1)]=q;c=comps(u,W)
for k in np.unique(c[(q[F].mean(1)[:,2]>2.05)&(q[F].mean(1)[:,1]>.38)&(np.abs(q[F].mean(1)[:,0])<.4)]):
    p=q[F[c==k]].reshape(-1,3);print('comp',k,'faces',int((c==k).sum()),p.min(0).round(4),p.max(0).round(4))
k=max(np.unique(c),key=lambda k:(lambda p:len(p)*(np.abs(p[:,0]).max()>.37)*(p[:,2].min()>2.0)*(p[:,1].max()<.66))(q[F[c==k]].reshape(-1,3)));T=q[F[c==k]];print('surround',k,len(T))
def cut(ax,v):
    e=[]
    for t in T:
        for i in range(3):
            a,g=t[i],t[(i+1)%3]
            if (a[ax]-v)*(g[ax]-v)<0: e.append(a+(v-a[ax])/(g[ax]-a[ax])*(g-a))
    return np.array(e)
for x in(.0005,.1,.2,.3,.34):
    e=cut(0,x);e=np.unique(e.round(4),axis=0);
    for nm,m in(('low',e[:,1]<.52),('top',e[:,1]>=.52)): g=e[m];g=g[np.argsort(g[:,1])];print('x',x,nm,[(round(float(a),4),round(float(b),4)) for a,b in g[::max(1,len(g)//14),1:]])
for y in(.48,.52,.56,.60):
    e=cut(1,y);e=e[e[:,0]>0];e=np.unique(e.round(4),axis=0);e=e[np.argsort(e[:,0])];print('y',y,[(round(float(a),4),round(float(b),4)) for a,b in e[::max(1,len(e)//14)][:,[0,2]]])
h,G=R['hood|paint|q'],R['hood|paint|F']
T=h[G];T=T[(T[:,:,2].mean(1)>2.0)&(np.abs(T[:,:,0]).mean(1)<.42)]
for x in(.0005,.1,.2,.3,.34): e=np.unique(cut(0,x).round(4),axis=0);print('hood x',x,[(float(a),float(b)) for a,b in e[np.argsort(e[:,1])][::max(1,len(e)//12),1:]])
