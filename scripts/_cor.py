import sys,numpy as np
S=sys.argv[1];np.set_printoptions(precision=4,suppress=True,linewidth=200)
D=np.load(S+'/out/slots25.npz');Z=np.load(S+'/out/rawslots.npz');p,n=D['bumperF|paint|0|p'],D['bumperF|paint|0|n'];q,F=Z['bumperF|paint|q'],Z['bumperF|paint|F'];T=q[F]
def near(T,cx,cy,r): c=T.mean(1);return np.hypot(np.abs(c[:,0])-cx,c[:,1]-cy)<r
for nm,X,N in(('source',T,None),('final',p,n)):
    for cx,cy,r in((.410,.246,.013),):
        i=np.nonzero(near(X,cx,cy,r)&(X.mean(1)[:,0]>0))[0];f=np.cross(X[i][:,1]-X[i][:,0],X[i][:,2]-X[i][:,0]);a=np.linalg.norm(f,axis=1);f/=a[:,None];print(nm,len(i))
        for k in np.argsort(-a)[:26]:
            print('area mm2 %.2f'%(a[k]*5e5),'c',X[i[k]].mean(0),'fn',f[k],'' if N is None else 'dev %s'%np.degrees(np.arccos(np.clip(np.abs(N[i[k]]@f[k]),0,1))).round(1), 'xy',(X[i[k]][:,:2]*1000).round(1).tolist())
