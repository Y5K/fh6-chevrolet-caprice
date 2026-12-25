s=open('front27.py').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a);s=s.replace(a,b)
r("fc=.40*wb+.40*ws+.165*wt","fc=.36*wb+.29*ws+.165*wt")
r("+.0015*(1-wt)+.0004*wt","+.0010");r("-.0100*(1-wt)-.0085*wt","-.0088")
r("wt=sm(b-.10,b+.09,i_)","wt=sm(b-.05,b+.05,i_)")
i=s.index("RX,RY=.0135");j=s.index("for l_ in(0,):")
s=s[:i]+"""RX,RY=.0135,.0092
def sheet(x,y): # smooth sheet through the ribbed strip around (x,y), with the room under the lens
    X_=[]
    for a in np.linspace(-1,1,13):
        for b in np.linspace(-1,1,13):
            if a*a+b*b<=1.05:
                h=C_.ray_cast(Vector((-x-a*RX,y+b*RY,2.4)),Vector((0,0,-1)),1)
                if h[0] is None: return None
                X_.append(np.array(h[0]))
    X_=np.array(X_);c=np.array([-x,y]);d=X_[:,:2]-c;M=np.column_stack([np.ones(len(d)),d,d[:,0]**2,d[:,0]*d[:,1],d[:,1]**2]);k=np.linalg.lstsq(M,X_[:,2],rcond=None)[0];h=M@k;n=nz(np.array([-k[1],-k[2],1.]));g=[]
    for q,z in zip(d+c,h): p=np.array([*q,z]);v=G_.ray_cast(Vector(p-n*.006),Vector(n),.06)[3];g.append(.004 if v is None else v-.006)
    return np.min(g),x,y,k,n,np.abs(X_[:,2]-h).max()
best=max((q for q in(sheet(x,.6075+(x-.72)*.2+.0207) for x in np.arange(.694,.744,.004)) if q),key=lambda q:q[0]);room,x_,y_,k_,nn,rib=best;print('indicator at',round(x_,3),round(y_,3),'room under the lens mm',round(room*1e3,2),'ribs mm',round(rib*1e3,2))
c2=np.array([-x_,y_]);HOL=np.array([(np.cos(a)*RX*1.05,np.sin(a)*RY*1.05) for a in np.arange(16)*np.pi/8])+c2
def cut(P,N,inside=False): # removes the oval from the strip, exact cut
    o,on=[],[]
    def clip(q,a,b,keep):
        e=b-a;s_=lambda v:(e[0]*(v[1]-a[1])-e[1]*(v[0]-a[0]))*(1 if keep else -1);r_=[]
        for i in range(len(q)):
            u,v=q[i],q[(i+1)%len(q)];su,sv=s_(u),s_(v)
            if su>=0: r_.append(u)
            if (su>0 and sv<0) or (su<0 and sv>0): r_.append(u+(v-u)*(su/(su-sv)))
        return r_
    for T_,M_ in zip(P.astype(float),N.astype(float)):
        if T_[:,1].mean()<.5715 or np.hypot(*(T_.mean(0)[:2]-c2))>.09 or T_[:,0].max()<HOL[:,0].min() or T_[:,0].min()>HOL[:,0].max() or T_[:,1].max()<HOL[:,1].min() or T_[:,1].min()>HOL[:,1].max(): o.append(T_[None]);on.append(M_[None]);continue
        rest=[np.concatenate([a,b]) for a,b in zip(T_,M_)];pcs=[]
        for i in range(16):
            a,b=HOL[i],HOL[(i+1)%16];q=clip(rest,a,b,False)
            if len(q)>2: pcs.append(q)
            rest=clip(rest,a,b,True)
            if len(rest)<3: break
        else: pcs=pcs
        for q in pcs:
            q=np.array(q);t=np.stack([np.stack([q[0],q[i],q[i+1]]) for i in range(1,len(q)-1)]);ar=np.linalg.norm(np.cross(t[:,1,:3]-t[:,0,:3],t[:,2,:3]-t[:,0,:3]),axis=1);t=t[ar>2e-9]
            if len(t): o.append(t[:,:,:3]);on.append(nz(t[:,:,3:]))
    return np.concatenate(o),np.concatenate(on)
for l in(0,1):
    a,b=cut(D[f'headL|chrome|{l}|p'],D[f'headL|chrome|{l}|n'])
    for s in'LR':
        f=(lambda q:q) if s=='L' else (lambda q:(q*np.array([-1,1,1]))[:,::-1]);setk(f'head{s}|chrome',l,f(a),f(b))
zs=lambda a,b:np.array([1,a,b,a*a,a*b,b*b])@k_;hgt=max(.0004,min(.0012,room+.0004));print('bulb height mm',round(hgt*1e3,2))
for l in range(4): # slim amber bulb filling the opening
    m=(16,10,6,4)[l];rg=((0,),(.45,.99),(.78,.62),(1.,0.)) if l==0 else ((0,),(1.,0.));P_,N_=[],[];rows=[(0,1.)]+([(.5,.86),(.82,.52),(1.,0.)] if l==0 else [(.7,.7),(1.,0.)] if l==1 else [(1.,0.)])
    def pt(rr,hh,i):
        a,b=rr*RX*np.cos(2*np.pi*i/m),rr*RY*np.sin(2*np.pi*i/m);p=np.array([c2[0]+a,c2[1]+b,zs(a,b)])+nn*(hh*hgt-.0002);sl=.55*rr;t1=nz(np.cross([0,1.,0],nn));t2=np.cross(nn,t1);return p,nz(nn+t1*sl*np.cos(2*np.pi*i/m)+t2*sl*np.sin(2*np.pi*i/m))
    for (r0,h0),(r1,h1) in zip(rows[:-1],rows[1:]):
        for i in range(m):
            A,B,C,E=pt(r0,h0,i),pt(r1,h1,i),pt(r1,h1,i+1),pt(r0,h0,i+1)
            for t in([(A,B,C)] if r0==0 else [(A,B,C),(A,C,E)]): P_.append([q[0] for q in t]);N_.append([q[1] for q in t])
    o,no=np.array(P_),np.array(N_);w=(np.cross(o[:,1]-o[:,0],o[:,2]-o[:,0])*no.sum(1)).sum(1)<0;o[w],no[w]=o[w][:,::-1],no[w][:,::-1]
    for s in'LR':
        f=(lambda q:q) if s=='L' else (lambda q:(q*np.array([-1,1,1]))[:,::-1]);setk(f'ind{s}|amber',l,f(o),f(no))
"""+s[j:]
open('front27.py','w').write(s)
