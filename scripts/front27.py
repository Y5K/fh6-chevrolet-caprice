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
# --- headlamps: the top strip is a white LED strip on both sides (the right one used to face backwards); right lamp = exact mirror of the left; no yellow
for l in range(4):
    for s in'LR':
        f=(lambda q:q) if s=='L' else (lambda q:(q*np.array([-1,1,1],q.dtype))[:,::-1])
        for k in('lamp','chrome'): setk(f'head{s}|{k}',l,f(Z[f'headL|{k}|{l}|p']),f(Z[f'headL|{k}|{l}|n']))
        v=np.array([-.6967,.6242,1.8871])+np.array([[0,0,0],[.002,0,0],[0,.002,0],[0,0,.002]]);t=v[np.array([[0,2,1],[0,1,3],[1,2,3],[0,3,2]])];n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);setk(f'ind{s}|amber',l,f(t),f(np.repeat(nz(n)[:,None],3,1))) # 2 mm speck deep behind the strip keeps the file valid
for l_ in(0,):
    for k in('indL|amber','indR|amber','orng|chrome','orngs|chrome','grins|plastic','headL|lamp','headR|lamp','headL|chrome','headR|chrome'): q,i=np.unique(np.round(D[f'{k}|0|p'].reshape(-1,3),7),axis=0,return_inverse=True);RW['new27|'+k.replace('|','_')+'|q'],RW['new27|'+k.replace('|','_')+'|F']=q,i.reshape(-1,3)
np.savez(S+'/out/slots27.npz',**D);np.savez(S+'/out/rawslots27.npz',**RW)
