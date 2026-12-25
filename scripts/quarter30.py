# rear side panels rebuilt as one seamless skin measured from the full model; body line runs straight through the fuel door. args S in out points
import bpy,sys,math,time,numpy as np;from mathutils import Vector;from mathutils.bvhtree import BVHTree;from mathutils.geometry import delaunay_2d_cdt
S,inn,outn,BUD=sys.argv[-4:];BUD=int(BUD);Z={k:v for k,v in np.load(f'{S}/out/{inn}.npz').items()};R=np.load(S+'/out/rawslots27.npz');nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12);T0=time.time()
s29=open(S+'/scripts/patch29.py').read();exec(s29[s29.index('class Skin'):s29.index('def fill(')])
pcn=lambda P,N:len(np.unique(np.round(np.column_stack([P.reshape(-1,3)*2e4,N.reshape(-1,3)*60])).astype(int),axis=0));cy,cz=.768,-1.6955;RS=.0015;Y0,Y1,Z0,Z1=.40,1.06,-2.36,-1.06;ys=np.arange(Y0,Y1,RS);zs=np.arange(Z0,Z1,RS)
def field(sx):
    q=R['body|paint|q'].astype(float).copy();q[:,0]*=sx;RR={'body|paint|q':q,'body|paint|F':R['body|paint|F']};old=globals()['R'];globals()['R']=RR;k=Skin('body|paint',lambda c:(c[:,0]>.5)&(c[:,2]<Z1+.05)&(c[:,2]>Z0-.05)&(c[:,1]>Y0-.05)&(c[:,1]<Y1+.05),0,14.);globals()['R']=old
    rc=k.T.ray_cast;ix=np.full((len(ys),len(zs)),-1);H=np.full(ix.shape,np.nan)
    for i,y in enumerate(ys):
        for j,z in enumerate(zs):
            h=rc(Vector((2,y,z)),k.d,2)
            if h[0]: ix[i,j]=h[2];H[i,j]=h[0].x
    A,B,C=[k.p[ix][:,:,m] for m in range(3)];p=np.stack([H,np.repeat(ys[:,None],len(zs),1),np.repeat(zs[None],len(ys),0)],2);v0,v1,v2=B-A,C-A,p-A;dt=lambda a,b:(a*b).sum(2);d00,d01,d11,d20,d21=dt(v0,v0),dt(v0,v1),dt(v1,v1),dt(v2,v0),dt(v2,v1);dn=np.maximum(d00*d11-d01*d01,1e-22);w1,w2=(d11*d20-d01*d21)/dn,(d00*d21-d01*d20)/dn;w=np.clip(np.stack([1-w1-w2,w1,w2],2),0,1);N=nz((w[:,:,:,None]*k.n[ix]).sum(2));N[ix<0]=0
    return H,N
def bil(F,y,z):
    a=np.clip((np.asarray(y)-Y0)/RS,0,len(ys)-1.001);b=np.clip((np.asarray(z)-Z0)/RS,0,len(zs)-1.001);i,j=a.astype(int),b.astype(int);u,v=a-i,b-j
    if F.ndim==3: u,v=u[...,None],v[...,None]
    return F[i,j]*(1-u)*(1-v)+F[i+1,j]*u*(1-v)+F[i,j+1]*(1-u)*v+F[i+1,j+1]*u*v
def shift(m,a,b,f=False): r=np.full_like(m,f);r[max(a,0):m.shape[0]+min(a,0),max(b,0):m.shape[1]+min(b,0)]=m[max(-a,0):m.shape[0]+min(-a,0),max(-b,0):m.shape[1]+min(-b,0)];return r
def erode(m,n):
    for _ in range(n): m=m&shift(m,1,0)&shift(m,-1,0)&shift(m,0,1)&shift(m,0,-1)
    return m
dil=lambda m,n:~erode(~m|False,n) if n else m
for side in(1,-1):
    H,N=field(side);YY,ZZ=np.meshgrid(ys,zs,indexing='ij');rr=np.hypot(YY-cy,ZZ-cz)
    # panel area: outward skin without steps
    ok=np.isfinite(H)&(N[:,:,0]>.33);Hf=np.where(np.isfinite(H),H,-9)
    for a,b in((1,0),(-1,0),(0,1),(0,-1)): d=np.abs(Hf-np.where(shift(ok,a,b),np.roll(Hf,(a,b),(0,1)),-9));lim=.0011+RS*np.sqrt(np.maximum(1-N[:,:,0]**2,0))/np.maximum(N[:,:,0],.2)*1.6;ok&=d<lim
    if side>0: ok|=rr<.104
    m0=erode(ok,2);m=np.zeros_like(m0);m[int((cy+.13-Y0)/RS),int((cz-Z0)/RS)]=True;assert (m&m0).any()
    while True: # connected area
        n0=m.sum()
        for _ in range(25): m=(m|shift(m,1,0)|shift(m,-1,0)|shift(m,0,1)|shift(m,0,-1))&m0
        if m.sum()==n0: break
    m=~erode(~erode(m,2),2)&m0;print('side',side,'panel area m2',round(m.sum()*RS*RS,3),'y',ys[m.any(1)][[0,-1]].round(3),'z',zs[m.any(0)][[0,-1]].round(3),'seconds',round(time.time()-T0))
    # body line: strongest turn of the surface near its known height
    G=np.abs(np.gradient(N[:,:,1],axis=0));tr=[]
    y_=cy
    for j in list(range(int((cz-Z0)/RS),len(zs),4)):
        w=(np.abs(ys-y_)<.012)&m[:,j]&(np.abs(rr[:,j]-.082)>.010)
        if w.sum()>6: g=np.where(w,G[:,j],0);k=g.argmax();y1=(ys*g)[max(k-3,0):k+4].sum()/max(g[max(k-3,0):k+4].sum(),1e-9);tr.append((zs[j],y1,g[k]));y_=y_*.6+y1*.4
    y_=cy
    for j in list(range(int((cz-Z0)/RS),0,-4)):
        w=(np.abs(ys-y_)<.012)&m[:,j]&(np.abs(rr[:,j]-.082)>.010)
        if w.sum()>6: g=np.where(w,G[:,j],0);k=g.argmax();y1=(ys*g)[max(k-3,0):k+4].sum()/max(g[max(k-3,0):k+4].sum(),1e-9);tr.append((zs[j],y1,g[k]));y_=y_*.6+y1*.4
    tr=np.array(tr);str_=tr[:,2]>.35*np.median(tr[:,2][np.abs(tr[:,0]-cz)<.25]);t_=tr[str_];cl=np.polyfit(t_[:,0]-cz,t_[:,1],3)
    for _ in range(4): rs=np.abs(np.polyval(cl,t_[:,0]-cz)-t_[:,1]);g_=rs<max(.0008,2.5*np.median(rs));cl=np.polyfit(t_[g_,0]-cz,t_[g_,1],3)
    LY=lambda z:np.polyval(cl,np.asarray(z)-cz);zl=(t_[g_,0].min(),t_[g_,0].max());print('body line traced',int(g_.sum()),'of',len(tr),'z',np.round(zl,3),'worst mm',round(float(np.abs(LY(t_[g_,0])-t_[g_,1]).max()*1e3),2))
    for v in(-.02,-.012,-.008,-.005,-.003,-.0015,0,.0015,.003,.005,.008,.012,.02): print('  v mm %5.1f ny'%(v*1e3),[round(float(bil(N,LY(z)+v,z)[1]),3) for z in(-2.05,-1.9,-1.55,-1.40)]) if side>0 else 0
    np.savez(f'{S}/out/q30_{"R" if side>0 else "L"}.npz',H=H,N=N,m=m,cl=cl,zl=zl)
print('seconds',round(time.time()-T0))
