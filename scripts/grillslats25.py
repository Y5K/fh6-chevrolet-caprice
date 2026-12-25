import sys,numpy as np
S=sys.argv[1];R=dict(np.load(S+'/out/rawslots_v23.npz'));A=np.load(S+'/ss/gr_op.npy');A=A[A[:,0]<.318]
Zf=lambda x,y:2.2515-.165*np.abs(x)-.42*(y-.52)
xs=A[:,0]
def edge(col,xe):
    c=np.polynomial.polynomial.polyfit(xs[xs>.05],A[xs>.05,col],2);return lambda x:np.polynomial.polynomial.polyval(np.abs(x),c)
lo=(edge(1,0),edge(2,0),.335);up=(edge(5,0),edge(6,0),.360)
# --- chrome surround measured from photos of the LTZ grille: two flat facets with a crisp crease, chamfer into the opening
sys.path.insert(0,S+'/scripts');from cull import comps
qc,Fc=R['body|chrome|q'],R['body|chrome|F'];_,w=np.unique(np.round(qc*1e5).astype(int),axis=0,return_inverse=True);Wc=w.reshape(-1)[Fc];u=np.zeros((w.max()+1,3));u[w.reshape(-1)]=qc;cc=comps(u,Wc)
def box(k): p=qc[Fc[cc==k]].reshape(-1,3);return p.min(0),p.max(0)
front=[k for k in np.unique(cc[(qc[Fc].mean(1)[:,2]>2.05)&(qc[Fc].mean(1)[:,1]>.40)&(np.abs(qc[Fc].mean(1)[:,0])<.39)])];sur=[k for k in front if box(k)[1][0]>.37 and box(k)[1][1]<.66];assert len(front)==3 and len(sur)==1
T=qc[Fc[cc==sur[0]]][:,:,:2];CY=.525
def outer(phi): # outline of the old surround, seen from the front
    d=np.array([np.cos(phi),np.sin(phi)]);best=0
    for i in range(3):
        a_=T[:,i]-[0,CY];e=T[:,(i+1)%3]-T[:,i];de=d[0]*e[:,1]-d[1]*e[:,0]
        with np.errstate(all='ignore'): t=(a_[:,0]*e[:,1]-a_[:,1]*e[:,0])/de;v=(a_[:,0]*d[1]-a_[:,1]*d[0])/de
        g=np.isfinite(t)&(v>=-1e-9)&(v<=1+1e-9)&(t>0);best=max(best,t[g].max() if g.any() else 0)
    return d*best+[0,CY]
OUT=np.array([outer(f) for f in np.linspace(-np.pi/2,np.pi/2,361)]);OUT[0,0]=OUT[-1,0]=0
lowO=lambda x:np.interp(x,OUT[:150,0],OUT[:150,1])
def fil(p,r,n=8):
    o=[p[0]]
    for i in range(1,len(p)-1):
        a_,b_,c_=map(np.array,(p[i-1],p[i],p[i+1]));u_=(a_-b_)/np.linalg.norm(a_-b_);v_=(c_-b_)/np.linalg.norm(c_-b_);an=np.arccos(u_@v_);L=r[i-1]/np.tan(an/2);A_,C_=b_+u_*L,b_+v_*L;m=np.linspace(0,1,n+1)[:,None];ce=b_+(u_+v_)/np.linalg.norm(u_+v_)*r[i-1]/np.sin(an/2);q_=A_*(1-m)+C_*m-ce;o+=list(ce+q_/np.linalg.norm(q_,axis=1)[:,None]*r[i-1])
    return np.array(o+[p[-1]])
xl=np.linspace(0,.262,14);LOW=np.column_stack([xl,lowO(xl)+.029]);LOW[:,1]=np.polynomial.polynomial.polyval(xl,np.polynomial.polynomial.polyfit(xl,LOW[:,1],2))
cb=(.2895,float(LOW[-1,1]+.0055));INN=np.vstack([LOW[:-1],fil([tuple(LOW[-1]),cb,(.3370,.5800),(0,.5822)],[.016,.0075])])
def resample(c,idx,ns):
    o=[]
    for (i,j),n_ in zip(zip(idx[:-1],idx[1:]),ns):
        p=c[i:j+1];s_=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]);t=np.linspace(0,1,n_+1);t=t if i==idx[0] else t;f=(1-np.cos(np.pi*t))/2;t=.45*t+.55*f;t=t*s_[-1];o+=list(np.column_stack([np.interp(t,s_,p[:,k]) for k in(0,1)])[(0 if i==idx[0] else 1):])
    return np.array(o)
def corners_(c): m=np.arange(len(c));b_=int(np.argmax(c[:,0]*.9-c[:,1]-9*(c[:,1]>.515)));t_=int(np.argmax(c[:,0]*.8+c[:,1]));return [0,b_,t_,len(c)-1]
NS=(26,16,26);Oc,Ic=resample(OUT,corners_(OUT),NS),resample(INN,corners_(INN),NS);Oc[:,0]-=.0004*(Oc[:,0]>.05);print('corners outer',OUT[corners_(OUT)].round(4).tolist(),'inner',INN[corners_(INN)].round(4).tolist())
Zp=lambda x,y:2.2798-.348*(y-.4269)-(.0905*np.abs(x)+.17*x*x)*(.82+.18*np.clip((y-.43)/.15,0,1))
sm=lambda a_,b_,v:(lambda t:t*t*(3-2*t))(np.clip((v-a_)/(b_-a_),0,1));i_=np.arange(len(Oc));wt=sm(NS[0]+NS[1]-7,NS[0]+NS[1]+6,i_);ws=sm(NS[0]-6,NS[0]+4,i_)*(1-wt)
fc=.41*(1-ws-wt)+.36*ws+.54*wt;Cc=Ic+(Oc-Ic)*fc[:,None]
zO=(Zp(Oc[:,0],Oc[:,1])-.0040)*(1-wt)+(2.1925-.105*Oc[:,0]-.10*Oc[:,0]**2)*wt;zC=Zp(Cc[:,0],Cc[:,1])+.0015*(1-wt)-.0002*wt;zI=Zp(Ic[:,0],Ic[:,1])-.0112*(1-wt)-.0004*wt
v3=lambda p,z:np.column_stack([p,z]);cen=np.array([0,CY]);ct=lambda p,d:p+(cen-p)/np.linalg.norm(cen-p,axis=1)[:,None]*d
Gq,Gt=[],[];gn=0
def gput(p,t,out):
    global gn
    f=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]);s_=(f*out).sum(1)<0;t=t.copy();t[s_]=t[s_][:,::-1]
    for sx in(1,-1): Gq.append(p*[sx,1,1]);Gt.append((t if sx>0 else t[:,::-1])+gn);gn+=len(p)
def band(A_,B_,out): m=len(A_);i=np.arange(m-1);t=np.vstack([np.column_stack([i,i+1,i+1+m]),np.column_stack([i,i+1+m,i+m])]);p=np.vstack([A_,B_]);gput(p,t,out(p[t].mean(1)))
ow=lambda m:np.column_stack([m[:,0],m[:,1]-CY,0*m[:,0]]);fw=lambda m:np.tile([0,.05,1.],(len(m),1));iw=lambda m:-ow(m)+[0,0,.02]
band(v3(ct(Oc,-.0002),zO-.020),v3(Oc,zO),ow);band(v3(Oc,zO),v3(Cc,zC),fw);band(v3(Cc,zC),v3(Ic,zI),fw);band(v3(Ic,zI),v3(ct(Ic,.0005),zI-.006),iw)
# centre bar: flat face that slims towards its ends, thin bright top edge, runs straight into the surround
yb=lambda x:.4945+.030*np.abs(x);yt=lambda x:.5330+.010*np.abs(x);cx=lambda y:float(np.interp(y,Cc[NS[0]:NS[0]+NS[1]+1,1],Cc[NS[0]:NS[0]+NS[1]+1,0]))
us=np.linspace(0,1,13);xb_=cx(yb(.30))-.0010;xt_=cx(yt(.31))-.0010;XB,XT_=us*xb_,us*xt_;XU=us*(xt_+.0010)
sec=[(XB,yb(XB)+.0006,Zp(XB,yb(XB))-.006),(XB,yb(XB),Zp(XB,yb(XB))+.0004),(XT_,yt(XT_),Zp(XT_,yt(XT_))+.0004),(XU,yt(XU)+.0040,Zp(XU,yt(XU))-.0085),(XU,yt(XU)+.0036,Zp(XU,yt(XU))-.0125)]
for A_,B_,o_ in zip(sec[:-1],sec[1:],((0,-1.,0),(0,0,1.),(0,.7,.7),(0,1.,0))): band(np.column_stack(A_),np.column_stack(B_),lambda m:np.tile(o_,(len(m),1)))
gq,gt=np.vstack(Gq),np.vstack(Gt);ar=np.linalg.norm(np.cross(gq[gt[:,1]]-gq[gt[:,0]],gq[gt[:,2]]-gq[gt[:,0]]),axis=1);gt=gt[ar>1e-10];R['orng|chrome|q'],R['orng|chrome|F']=gq,gt[:,::-1];print('chrome surround and bar',len(gt),'tris, points',len(gq))
d=np.isin(cc,front);R['drop_chrome']=d;print('old chrome off',int(d.sum()))
# --- black insert: one slat in each opening, five uprights, dark panel behind
P_,F_=[],[];n=0
def put(p,t,out):
    global n
    p,t=np.asarray(p,float),np.asarray(t,int);f=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]);s=(f*out).sum(1)<0;t[s]=t[s][:,::-1];P_.append(p);F_.append(t+n);n+=len(p)
def tube(ring): # list of cross-sections (k points each), open ends
    k=len(ring[0]);p=np.vstack(ring);t=[]
    for a in range(len(ring)-1):
        for i in range(k): j=(i+1)%k;t+=[(a*k+i,a*k+j,(a+1)*k+j),(a*k+i,(a+1)*k+j,(a+1)*k+i)]
    t=np.array(t);c=np.vstack([np.repeat(r.mean(0)[None],k,0) for r in ring]);put(p,t,p[t].mean(1)-c[t].mean(1))
prof=[(-.0020,-.0016),(-.0012,0),(.0012,0),(.0020,-.0016),(.0040,-.030),(-.0010,-.030)]
Ilo=lambda x:np.interp(np.abs(x),Ic[:NS[0]+1,0],Ic[:NS[0]+1,1]);Iup=lambda x:.5822-.0065*np.abs(x);ix=lambda y:float(np.interp(y,Ic[NS[0]:NS[0]+NS[1]+1,1],Ic[NS[0]:NS[0]+NS[1]+1,0]))
for yf,ye in((lambda x:(yt(x)+.0035+Iup(x))/2,.559),(lambda x:(np.minimum(Ilo(x),.4790)+yb(x))/2,.487)):
    xe=ix(ye)+.012;h=np.concatenate([[0],np.linspace(.02,xe,13)]);X=np.concatenate([-h[::-1],h[1:]]);y=yf(X);tube([np.array([[x,yy+dy,Zp(x,yy)-.0105+dz] for dy,dz in prof]) for x,yy in zip(X,y)])
for x in(-.224,-.112,0.,.112,.224):
    a,b=float(Ilo(x))-.004,float(Iup(x))+.004;tube([np.array([[x+dx,yy,Zp(x,yy)-.0135+dz] for dx,dz in((-.0011,0),(.0011,0),(.0011,-.026),(-.0011,-.026))]) for yy in(a,(a+b)/2,b)])
def dark(A_,B_,out): # black walls that carry on behind the chrome edges
    for sx in(1,-1):
        m=len(A_);i=np.arange(m-1);t=np.vstack([np.column_stack([i,i+1,i+1+m]),np.column_stack([i,i+1+m,i+m])]);p=np.vstack([A_,B_]);o_=out(p[t].mean(1));put(p*[sx,1,1],t,o_*[sx,1,1])
k_=np.arange(0,len(Ic),2);k_=k_ if k_[-1]==len(Ic)-1 else np.append(k_,len(Ic)-1);dark(v3(ct(Ic,.0004),zI-.0055)[k_],v3(ct(Ic,.0015),zI-.036)[k_],iw)
dark(np.column_stack([XB,yb(XB)+.0004,Zp(XB,yb(XB))-.0055])[::2],np.column_stack([XB,yb(XB)+.002,Zp(XB,yb(XB))-.043])[::2],lambda m:np.tile([0,-1.,0],(len(m),1)));dark(np.column_stack([XU,yt(XU)+.0037,Zp(XU,yt(XU))-.0120])[::2],np.column_stack([XU,yt(XU)+.002,Zp(XU,yt(XU))-.043])[::2],lambda m:np.tile([0,1.,0],(len(m),1)))
h=np.linspace(0,.345,14);X=np.concatenate([-h[::-1],h[1:]]);a,b=np.maximum(np.interp(np.abs(X),OUT[:180,0],OUT[:180,1]),.44)+.006,np.full(len(X),.592);p=np.vstack([np.column_stack([X,a,Zp(X,a)-.043]),np.column_stack([X,b,Zp(X,b)-.043])]);m=len(X);i=np.arange(m-1);t=np.vstack([np.column_stack([i,i+1,i+1+m]),np.column_stack([i,i+1+m,i+m])]);put(p,t,np.tile([0,0,1.],(len(t),1)))
p,t=np.vstack(P_),np.vstack(F_);g=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]);t=t[g[:,2]>-.8*np.linalg.norm(g,axis=1)];print('insert faces',len(t),'y',p[:,1].min().round(3),p[:,1].max().round(3),'z',p[:,2].min().round(3),p[:,2].max().round(3))
q,F=R['body|plastic|q'],R['body|plastic|F'];c=q[F].mean(1);x=np.abs(c[:,0]);y=c[:,1]
inside=lambda o,g:(x<o[2]+.022)&(y>o[0](x)-g)&(y<o[1](x)+g)
drop=(c[:,2]>Zf(x,y)-.075)&(c[:,2]<2.4)&(inside(lo,.004)|inside(up,.004));print('old blurred mesh faces dropped',int(drop.sum()))
R['drop_plastic']=drop;R['body|plastic|q']=np.vstack([q,p]);R['body|plastic|F']=np.vstack([F,t[:,::-1]+len(q)])
q,F=R['body|gold|q'],R['body|gold|F'];d=q[F].mean(1)[:,2]>1.6;print('logo gold faces off',int(d.sum()));R['drop_gold']=d
t=np.array([[0,.5,2.09],[.002,.5,2.09],[0,.502,2.09],[0,.5,2.092]]);R['body|gold|q']=np.vstack([q,t]);R['body|gold|F']=np.vstack([F,np.array([[0,2,1],[0,1,3],[1,2,3],[0,3,2]])[:,::-1]+len(q)]) # speck out of sight keeps the file's gold part valid
B=np.load(S+'/ss/ss_parts.npz');occ=R['occ'];m=sum(len(R[f'bumperF|{k}|F']) for k in('paint','plastic','chrome'));tl=[]
for k in('paint','plastic','chrome'): a,b=B[k+'|q'],B[k+'|F'];R[f'bumperF|{k}|q'],R[f'bumperF|{k}|F']=a,b[:,::-1];tl.append(a[b])
R['occ']=np.concatenate([occ[:-m],np.concatenate(tl)])
N=np.load(S+'/ss/orn_parts25.npz')
for k in('chrome','gold'): R[f'orn|{k}|q']=N[k+'|q'];R[f'orn|{k}|F']=N[k+'|F'][:,::-1]
# fog lamp lenses follow the bumper surface
O=np.load(S+'/out/rawslots_ppv.npz')
for s in'LR':
    k=f'headglass{s}|glass';q0,F0=O[k+'|q'],O[k+'|F'];R[k+'|q'],R[k+'|F']=np.vstack([q0,B[f'lens{s}|q']]),np.vstack([F0,B[f'lens{s}|F'][:,::-1]+len(q0)])
np.savez(S+'/out/rawslots.npz',**R)
