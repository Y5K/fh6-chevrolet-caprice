s=open('front27.py').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a);s=s.replace(a,b)
r("zC=Zp(Cc[:,0],Cc[:,1])+","s3=lambda x:np.sqrt(np.asarray(x,float)**2+.030**2);zC=Zp(s3(Cc[:,0]),Cc[:,1])+");r("zI=Zp(Ic[:,0],Ic[:,1])-","zI=Zp(s3(Ic[:,0]),Ic[:,1])-")
i=s.index("p0=C_.ray_cast(");j=s.index("for l_ in(0,):")
s=s[:i]+"""RX,RY=.0135,.0085
def spot(x,y): # smooth sheet resting on the rib tops around (x,y), with the room left under the lens
    X_=[];
    for a in np.linspace(-1,1,13):
        for b in np.linspace(-1,1,13):
            if a*a+b*b<=1.05:
                h=C_.ray_cast(Vector((-x-a*RX*1.15,y+b*RY*1.15,2.4)),Vector((0,0,-1)),1)
                if h[0] is None: return None
                X_.append(np.array(h[0]))
    X_=np.array(X_);c=X_.mean(0);n=np.linalg.svd(X_-c)[2][2];n*=np.sign(n[2]);t1=nz(np.cross([0,1.,0],n));t2=np.cross(n,t1);a,b,h=(X_-c)@t1,(X_-c)@t2,(X_-c)@n;M=np.column_stack([np.ones(len(a)),a,b,a*a,a*b,b*b]);k=np.linalg.lstsq(M,h,rcond=None)[0];up=(h-M@k).max();g=[]
    for q,m_ in zip(X_,M): p=c+t1*m_[1]+t2*m_[2]+n*(m_@k+up);v=G_.ray_cast(Vector(p-n*.004),Vector(n),.06)[3];g.append(.004 if v is None else v-.004)
    return np.min(g),c,n,t1,t2,k,up
best=max((q for q in(spot(x,y) for x in np.arange(.69,.752,.004) for y in np.arange(.618,.642,.003)) if q),key=lambda q:q[0]);room,c_,nn,t1,t2,k_,up_=best;print('indicator at',c_.round(3),'room under the lens mm',round(room*1e3,2),'ribs mm',round(up_*1e3,2))
for l in range(4):
    P=Z[f'indL|amber|{l}|p'].astype(float);q=P.reshape(-1,3);c0=(q.min(0)+q.max(0))/2 if l==0 else c0;U=nz(q-c0);o=[];no=[]
    for w_ in U:
        e=w_@nn;d_=np.array([w_@t1,w_@t2]);rr=np.linalg.norm(d_);d_=d_/max(rr,1e-9)*min(1,rr if e>0 else 1);a,b=d_[0]*RX,d_[1]*RY;hz=np.array([1,a,b,a*a,a*b,b*b])@k_+up_;o.append(c_+t1*a+t2*b+nn*(hz+(.0002+.0010*max(e,0) if e>-.05 else -.0015)));no.append(nz(t1*d_[0]*.35+t2*d_[1]*.35+nn*max(e,.25)))
    o=np.array(o).reshape(-1,3,3);no=np.array(no).reshape(-1,3,3)
    for s in'LR':
        f=(lambda q:q) if s=='L' else (lambda q:(q*np.array([-1,1,1]))[:,::-1]);setk(f'ind{s}|amber',l,f(o),f(no))
"""+s[j:]
open('front27.py','w').write(s)
g=open('look27.py').read();g=g.replace("b.inputs['Emission Color'].default_value=(.8,.92,1,1)","b.inputs['Emission Color'].default_value=(1,.4,.03,1) if nm=='am' else (.8,.92,1,1)").replace("'both':","'corn':((.30,.565,2.19),(.25,.25,1),.42,60,800,560),'both':");open('look27.py','w').write(g)
