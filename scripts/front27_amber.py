# version 27: grille redrawn from the user's picture (slim chrome frame, three thin chrome slats) + matching headlamps. args: S
import sys,math,numpy as np
S=sys.argv[-1];_a=sys.argv;sys.argv=['x',S];src=open(S+'/scripts/grillslats25.py').read();exec(src[:src.index('xl=np.linspace(0,.262,14)')]) # outer outline OUT, lowO, fil
nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
# picture, in parts of the frame: top band 24 % of the height, lower rail .0205 m, sides .031 m; slats at 20.5 / 47.5 / 75.5 % of the opening
side=lambda y:.3085+.400*(y-.50);TOP=.5880
xl=np.linspace(0,.262,14);LOW=np.column_stack([xl,lowO(xl)+.0205+.006*xl]);LOW[:,1]=np.polynomial.polynomial.polyval(np.sqrt(xl**2+.025**2),np.polynomial.polynomial.polyfit(xl,LOW[:,1],2))
yb_=float(LOW[-1,1]+(LOW[-1,1]-LOW[-2,1])/(xl[-1]-xl[-2])*(.297-xl[-1]));cb=(side(yb_),yb_);INN=np.vstack([LOW[:-1],fil([tuple(LOW[-1]),cb,(side(TOP-.0004),TOP-.0004),(0,TOP)],[.024,.008])])
def resample(c,idx,ns):
    o=[]
    for (i,j),n_ in zip(zip(idx[:-1],idx[1:]),ns):
        p=c[i:j+1];s_=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]);t=np.linspace(0,1,n_+1);t=(.45*t+.55*(1-np.cos(np.pi*t))/2)*s_[-1];o+=list(np.column_stack([np.interp(t,s_,p[:,k]) for k in(0,1)])[(0 if i==idx[0] else 1):])
    return np.array(o)
def corners_(c): m=np.arange(len(c));return [0,int(np.argmax(c[:,0]*.9-c[:,1]-9*(c[:,1]>.515))),int(np.argmax(c[:,0]*.8+c[:,1])),len(c)-1]
sax=lambda x:np.sqrt(np.asarray(x,float)**2+.010**2)-.010*np.exp(-np.abs(x)/.05) # soft centre crease
Zp=lambda x,y:2.2798-.348*(y-.4269)-(.0905*sax(x)+.17*np.asarray(x)**2)*(.82+.18*np.clip((y-.43)/.15,0,1))
sm=lambda a_,b_,v:(lambda t:t*t*(3-2*t))(np.clip((v-a_)/(b_-a_),0,1))
OUTL={}
def emit(k,l,P,N):
    c=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);g=np.linalg.norm(c,axis=1)>1e-11;P,N,c=P[g].copy(),N[g].copy(),c[g];fl=(c*N.sum(1)).sum(1)<0;P[fl],N[fl]=P[fl][:,::-1],N[fl][:,::-1];OUTL.setdefault((k,l),[]).append((P,N))
def band(k,l,A_,B_,out): # one strip, smooth along its length, crisp towards its neighbours; A_,B_ run over the whole width
    m=len(A_);v=np.vstack([A_,B_]);i=np.arange(m-1);t=np.vstack([np.column_stack([i,i+1,i+1+m]),np.column_stack([i,i+1+m,i+m])]);P=v[t];c=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);o=out(P.mean(1));s=(c*o).sum(1)<0;c[s]*=-1;t[s]=t[s][:,::-1];N=np.zeros_like(v)
    for j in range(3): np.add.at(N,t[:,j],c)
    N=nz(N);emit(k,l,v[t],N[t])
full=lambda p:np.vstack([(p*[-1]+[0]*0 if 0 else p*np.array([-1]+[1]*(p.shape[1]-1)))[:0:-1],p]) # right half (from the middle) -> whole width
cen=np.array([0,CY]);ct=lambda p,d:p+(cen-p)/np.linalg.norm(cen-p,axis=1)[:,None]*d;v3=lambda p,z:np.column_stack([p,z])
def chain(l): # whole closed outline as one run: bottom middle -> side -> top middle, mirrored
    NS=((24,14,24),(9,7,7),(4,4,4),(3,3,3))[l];Oc,Ic=resample(OUT,corners_(OUT),NS),resample(INN,corners_(INN),NS);Oc[:,0]-=.0004*(Oc[:,0]>.05);i_=np.arange(len(Oc))/len(Oc);a,b=NS[0]/len(Oc),(NS[0]+NS[1])/len(Oc)
    wt=sm(b-.05,b+.05,i_);ws=sm(a-.09,a+.06,i_)*(1-wt);wb=1-wt-ws
    fc=.36*wb+.29*ws+.165*wt;Cc=Ic+(Oc-Ic)*fc[:,None]
    zO=(Zp(Oc[:,0],Oc[:,1])-.0040)*(1-wt)+(2.1925-.105*Oc[:,0]-.10*Oc[:,0]**2)*wt;s3=lambda x:np.sqrt(np.asarray(x,float)**2+.030**2);zC=Zp(s3(Cc[:,0]),Cc[:,1])+.0010;zI=Zp(s3(Ic[:,0]),Ic[:,1])-.0088
    return Oc,Cc,Ic,zO,zC,zI,NS
loop=lambda A_:np.vstack([A_,(A_*[-1,1,1])[-2:0:-1],A_[:1]])
ow=lambda m:np.column_stack([m[:,0],m[:,1]-CY,0*m[:,0]]);fw=lambda m:np.tile([0,.05,1.],(len(m),1));iw=lambda m:-ow(m)+[0,0,.02]
def cband(k,l,A_,B_,out): # closed strip
    A_,B_=loop(A_)[:-1],loop(B_)[:-1];m=len(A_);v=np.vstack([A_,B_]);i=np.arange(m);j=(i+1)%m;t=np.vstack([np.column_stack([i,j,j+m]),np.column_stack([i,j+m,i+m])]);P=v[t];c=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);o=out(P.mean(1));s=(c*o).sum(1)<0;c[s]*=-1;t[s]=t[s][:,::-1];N=np.zeros_like(v)
    for q in range(3): np.add.at(N,t[:,q],c)
    emit(k,l,v[t],nz(N)[t])
FR=(.205,.475,.755)
for l in range(4):
    Oc,Cc,Ic,zO,zC,zI,NS=chain(l)
    if l<2: cband('orng|chrome',l,v3(ct(Oc,-.0002),zO-.020),v3(Oc,zO),ow)
    cband('orng|chrome',l,v3(Oc,zO),v3(Cc,zC),fw);cband('orng|chrome',l,v3(Cc,zC),v3(Ic,zI),fw)
    if l<2: cband('orng|chrome',l,v3(Ic,zI),v3(ct(Ic,.0008),zI-.012),iw)
    n0,n1=NS[0],NS[0]+NS[1];Ilo=lambda x:np.interp(np.abs(x),INN[:len(LOW)+3,0],INN[:len(LOW)+3,1]);sx=lambda y:side(y) # opening limits used for the slats
    low=lambda x:np.polynomial.polynomial.polyval(np.abs(x),np.polynomial.polynomial.polyfit(xl,LOW[:,1],2))
    # three chrome slats: front face tipped slightly to the sky, bright bevel along the top, thin body running back
    nc=(9,4,3,2)[l]
    for fr in FR:
        so=lambda x:np.sqrt(np.asarray(x,float)**2+.055**2);yc=lambda x:TOP+(low(so(x))-TOP)*fr;xe=.30
        for _ in range(30): xe=side(float(yc(xe)))
        xe+=.006;h=xe*np.linspace(0,1,nc)**1.0;X=np.concatenate([-h[:0:-1],h]);y=yc(X);z=Zp(so(X),y)-.0070;pr=[(-.0034,-.0270),(-.0054,.0008),(.0028,-.0016),(.0056,-.0052),(.0046,-.0280)];pr=pr if l<2 else pr[1:4] if l==2 else [pr[1],pr[3]]
        ou=[(0,-1.,0),(0,0,1.),(0,.7,.7),(0,1.,0)];ou=ou if l<2 else ou[1:3] if l==2 else ou[1:2]
        for (d1,e1),(d2,e2),o_ in zip(pr[:-1],pr[1:],ou): band('orngs|chrome',l,np.column_stack([X,y+d1,z+e1]),np.column_stack([X,y+d2,z+e2]),lambda m:np.tile(o_,(len(m),1)))
    # black inside: walls behind the chrome edge and a deep panel
    kk=np.arange(0,len(Ic),(2,2,1,1)[l]);kk=kk if kk[-1]==len(Ic)-1 else np.append(kk,len(Ic)-1);cband('grins|plastic',l,v3(ct(Ic,.0004),zI-(.0095 if l<2 else .0005))[kk],v3(ct(Ic,.0030),zI-.052)[kk],iw)
    h=np.linspace(0,.345,(9,5,3,3)[l]);X=np.concatenate([-h[:0:-1],h]);a,b=np.maximum(np.interp(np.abs(X),OUT[:180,0],OUT[:180,1]),.436)+.004,np.full(len(X),.598);band('grins|plastic',l,np.column_stack([X,a,Zp(X,a)-.056]),np.column_stack([X,b,Zp(X,b)-.056]),fw)
Z=np.load(S+'/out/slots26.npz');D={k:Z[k] for k in Z.files}
def pts(P,N): return len(np.unique(np.round(np.concatenate([P.reshape(-1,3)*1e6,N.reshape(-1,3)*500],1)).astype(int),axis=0))
RW=dict(np.load(S+'/out/rawslots26.npz'))
def setk(k,l,P,N):
    if f'{k}|{l}|p' not in D: D[f'{k}|{l}|p'],D[f'{k}|{l}|n']=(D[f'orng|chrome|{l}|{x}'][:1] for x in 'pn')
    old=(len(D[f'{k}|{l}|p']),pts(D[f'{k}|{l}|p'],D[f'{k}|{l}|n']));D[f'{k}|{l}|p'],D[f'{k}|{l}|n']=P.astype(D[f'{k}|{l}|p'].dtype),N.astype(D[f'{k}|{l}|n'].dtype);print(f'{k:14s} level {l} tris/points {len(P)} {pts(P,N)}  was {old[0]} {old[1]}')
for (k,l),v in sorted(OUTL.items()): setk(k,l,np.concatenate([a for a,_ in v]),np.concatenate([b for _,b in v]))
# --- headlamps: the glowing slab on top becomes the silver reflector it is on the real lamp; right lamp = exact mirror of the left
for l in range(4):
    P,N=Z[f'headL|lamp|{l}|p'],Z[f'headL|lamp|{l}|n'];c=P.mean(1);top=c[:,1]>.5715;CP,CN=Z[f'headL|chrome|{l}|p'],Z[f'headL|chrome|{l}|n'];w=np.cross(P[top][:,1]-P[top][:,0],P[top][:,2]-P[top][:,0]);print('level',l,'strip faces',int(top.sum()),'facing forward %.0f%%'%(100*np.linalg.norm(w[w[:,2]>0],axis=1).sum()/np.linalg.norm(w,axis=1).sum()),'ring',int((~top).sum()))
    if (~top).sum()==0: top[:]=True;top[c[:,1].argmin()]=False
    LP,LN=P[~top],N[~top];CP,CN=np.concatenate([CP,P[top]]),np.concatenate([CN,N[top]])
    for s in'LR':
        f=(lambda q:q) if s=='L' else (lambda q:(q*np.array([-1,1,1],q.dtype))[:,::-1]);setk(f'head{s}|lamp',l,f(LP),f(LN));setk(f'head{s}|chrome',l,f(CP),f(CN))
from mathutils.bvhtree import BVHTree;from mathutils import Vector
tree=lambda T:BVHTree.FromPolygons(T.reshape(-1,3).tolist(),np.arange(len(T)*3).reshape(-1,3).tolist())
C_,G_=tree(D['headL|chrome|0|p'].astype(float)),tree(Z['headglassL|glass|0|p'].astype(float));RX,RY=.0135,.0092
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
for l_ in(0,):
    for k in('indL|amber','indR|amber','orng|chrome','orngs|chrome','grins|plastic','headL|lamp','headR|lamp','headL|chrome','headR|chrome'): q,i=np.unique(np.round(D[f'{k}|0|p'].reshape(-1,3),7),axis=0,return_inverse=True);RW['new27|'+k.replace('|','_')+'|q'],RW['new27|'+k.replace('|','_')+'|F']=q,i.reshape(-1,3)
np.savez(S+'/out/slots27.npz',**D);np.savez(S+'/out/rawslots27.npz',**RW)
