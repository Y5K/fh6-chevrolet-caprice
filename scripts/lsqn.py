# shading that best matches the full model over every triangle's whole area, welded where the surface is smooth
import numpy as np,math
Bs=np.array([(a,b,1-a-b) for a,b in((1/3,1/3),(.8,.1),(.1,.8),(.1,.1),(.45,.45),(.45,.1),(.1,.45),(.6,.2),(.2,.6),(.2,.2))])
def fit(v,tv,bv,sT,sN,sF,blend,ang=16.,flip=1):
    T=tv.reshape(-1,3);P=v[T];n=len(P);fn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);ar=np.linalg.norm(fn,axis=1);fn/=np.maximum(ar,1e-14)[:,None];X=np.einsum('sj,njk->nsk',Bs,P);D=np.zeros((n,len(Bs),3));W=np.ones((n,len(Bs)))
    for t in range(n):
        for s in range(len(Bs)):
            x=X[t,s];h=bv.find_nearest(x)
            if float(sF[h[2]]@fn[t])<.35:
                c=[q for q in bv.find_nearest_range(x,h[3]+.0025) if float(sF[q[2]]@fn[t])>.35]
                if not c: D[t,s]=fn[t];W[t,s]=.05;continue
                h=min(c,key=lambda q:q[3])
            D[t,s]=blend(sT[h[2]],sN[h[2]],np.array(h[0]))
            if float(D[t,s]@fn[t])<.35: W[t,s]=.05
    # samples far from the triangle's own middle direction are border rounding, not its surface
    md=np.median(D,axis=1);md/=np.maximum(np.linalg.norm(md,axis=1,keepdims=True),1e-9);dv=np.degrees(np.arccos(np.clip((D*md[:,None]).sum(2),-1,1)));sp=np.median(dv,axis=1);W=W*np.where(dv>np.maximum(4*sp,9)[:,None],.03,1.)
    M=np.einsum('ns,si,sj->nij',W,Bs,Bs);R=np.einsum('ns,si,nsk->nik',W,Bs,D);lam=.06*W.sum(1);R0=R+lam[:,None,None]*md[:,None,:];M0=M+lam[:,None,None]*np.eye(3)
    C=np.linalg.solve(M0,R0);C/=np.maximum(np.linalg.norm(C,axis=2,keepdims=True),1e-9)
    cs=math.cos(math.radians(ang));rep={};cl=np.zeros(n*3,int);reps=[]
    for t in np.argsort(-ar):
        for j in range(3):
            L=rep.setdefault(int(T[t,j]),[]);b=max(L,key=lambda k:float(reps[k]@C[t,j])) if L else None
            if b is None or float(reps[b]@C[t,j])<cs: b=len(reps);reps.append(C[t,j]);L.append(b)
            cl[t*3+j]=b
    K=len(reps);cl=cl.reshape(-1,3);x=np.array(reps);w=ar+1e-3*ar.mean()
    Mg=M*w[:,None,None];rhs=np.zeros((K,3));mu=np.zeros(K)
    for j in range(3): np.add.at(rhs,cl[:,j],R[:,j]*w[:,None]);np.add.at(mu,cl[:,j],w*.02*W.sum(1))
    x0=np.zeros((K,3))
    for j in range(3): np.add.at(x0,cl[:,j],C[:,j]*(w*W.sum(1))[:,None])
    x0/=np.maximum(np.linalg.norm(x0,axis=1,keepdims=True),1e-12);rhs+=mu[:,None]*x0;dg=mu.copy()
    for j in range(3): np.add.at(dg,cl[:,j],Mg[:,j,j])
    def A(y):
        z=np.einsum('nij,njk->nik',Mg,y[cl]);o=mu[:,None]*y
        for j in range(3): np.add.at(o,cl[:,j],z[:,j])
        return o
    x=x0.copy();r=rhs-A(x);z=r/dg[:,None];p=z.copy();rz=(r*z).sum(0)
    for _ in range(120):
        q=A(p);al=rz/np.maximum((p*q).sum(0),1e-30);x+=al*p;r-=al*q;z=r/dg[:,None];r2=(r*z).sum(0);p=z+(r2/np.maximum(rz,1e-30))*p;rz=r2
    x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-9);N=x[cl];bad=(N*fn[:,None]).sum(2)<.2;N[bad]=np.repeat(fn[:,None],3,1)[bad]
    print('shading fit: triangles',n,'points',K,'bad',int(bad.sum()));return N.reshape(-1,3)
