import numpy as np
def load(o):
    Z=np.load(o+'/rawslots.npz');V=[np.load(f'{o}/vis{i}.npz') for i in range(10)];R={}
    for k in [k[:-2] for k in Z.files if k.endswith('|F')]:
        q,F=Z[k+'|q'],Z[k+'|F'];v=np.zeros(len(F),bool)
        if k.startswith('orn'): R[k]=(q,F);continue
        n=sum(len(V[i][k]) for i in range(10));w=np.zeros(n,bool)
        for i in range(10): w[i::10]=V[i][k]
        if k.startswith('bumperF'): v[:]=True # new bumper: every face is meant to be there
        else: v[:n]=w;v[n:]=True
        if k.startswith('tail') and not k.endswith('red'): v[:]=True
        pv=np.zeros(len(q),bool);pv[F[v]]=True;kp=v|pv[F].all(1)
        dn='drop_'+k.split('|')[1]
        if k.startswith('body|') and dn in Z.files: d=Z[dn];kp[:len(d)]&=~d
        R[k]=(q,F[kp])
    return R
def comps(q,F):
    p=np.arange(len(q))
    while True:
        r=p.copy();k=p[F].min(1)
        for j in range(3): np.minimum.at(r,F[:,j],k)
        r=r[r]
        if (r==p).all(): return p[F[:,0]]
        p=r
