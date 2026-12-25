# how far the simplified paint is from the full model, per zone (mm). args S file...
import sys,numpy as np;from mathutils.bvhtree import BVHTree
a=sys.argv[sys.argv.index('--')+1:];S=a[0];sys.path.insert(0,S+'/scripts');from cull import load
R=load(S+'/out');BASE=np.load(S+'/out/slots27.npz');q,F=R['body|paint'];key=lambda t:np.sort((np.round(np.asarray(t,float)*1e5).astype(np.int64)*np.array([7,1000003,998244353])).sum(2),1)
hk=[]
for n_ in('body','fender','rdoor'):
    z=np.load(f'{S}/out/hid28_{n_}_paint.npz');hk.append(key(z['q'][z['F']]))
hk={tuple(x) for x in np.concatenate(hk).tolist()};F=F[np.array([tuple(x) not in hk for x in key(q[F]).tolist()])];print('reference faces',len(F))
for fn in a[1:]:
    D=np.load(f'{S}/out/{fn}.npz');ks=[k for k in D.files if k.endswith('|0|p') and k.split('|')[1]=='paint']
    if not ks: continue
    mine=set(ks);T=np.concatenate([D[k] for k in ks]+[BASE[k] for k in BASE.files if k.endswith('|0|p') and k.split('|')[1]=='paint' and k not in mine]);b=BVHTree.FromPolygons(T.reshape(-1,3).tolist(),np.arange(len(T)*3).reshape(-1,3).tolist());
    t=q[F];c=t.mean(1);n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12);p=np.unique(np.round(t.reshape(-1,3),6),axis=0);X=np.abs(p[:,0]);Y,Z=p[:,1],p[:,2]
    zn={'rear arch lip':(X>.76)&(np.abs(np.hypot(Y-.363,Z+1.495)-.40)<.02)&(Y>.35),'front arch lip':(X>.76)&(np.abs(np.hypot(Y-.344,Z-1.409)-.385)<.02)&(Y>.35),'filler flap':(p[:,0]>.7)&(np.hypot(Y-.80,Z+1.44)<.13),'window edges':(Y>.95)&(X>.5)&(Z<.6)&(Z>-1.6),'quarter skin':(X>.7)&(Z<-1.2)&(Y>.5)&(Y<.95)}
    o=[]
    for z,m in zn.items():
        w=p[m];
        if len(w)>2500: w=w[::len(w)//2500+1]
        d=np.array([b.find_nearest(x)[3] or 9 for x in w])*1e3 if len(w) else np.zeros(1);d=d[d<12]
        if len(d)>20: o.append(f'{z} mean {d.mean():.2f} 95% {np.percentile(d,95):.2f}')
    print(fn,[(k,len(D[k])) for k in ks],' | '.join(o))
