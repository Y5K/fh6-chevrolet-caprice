# bonnet skin and fuel door rebuilt with regular meshes measured from the full model. args S in out segments
import bpy,sys,math,numpy as np;from mathutils import Vector;from mathutils.bvhtree import BVHTree;from mathutils.geometry import delaunay_2d_cdt
S,inn,outn,NS=sys.argv[-4:];NS=int(NS);R=np.load(S+'/out/rawslots27.npz');Z={k:v for k,v in np.load(f'{S}/out/{inn}.npz').items()}
nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
class Skin:
    """outermost surface of the full model seen along one axis, with smooth directions split only at real creases"""
    def __init__(s,key,keep,ax,sharp):
        q=R[key+'|q'].astype(float)[R[key+'|F']];q=q[keep(q.mean(1))];T=BVHTree.FromPolygons(q.reshape(-1,3).tolist(),np.arange(len(q)*3).reshape(-1,3).tolist());n=nz(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]));fl=n[:,ax]<0;q[fl]=q[fl][:,::-1];n[fl]*=-1;e=np.zeros(3);e[ax]=1
        # outer faces only
        ok=np.array([n_[ax]>.12 and any(T.ray_cast(Vector(np.array(w)@t+n_*2e-4),Vector(e),1)[0] is None for w in([1/3]*3,[.8,.1,.1],[.1,.8,.1],[.1,.1,.8])) for t,n_ in zip(q,n)]);q=q[ok]
        u,iv=np.unique(np.round(q.reshape(-1,3),5),axis=0,return_inverse=True);f=[t for t in iv.reshape(-1,3).tolist() if len(set(t))==3];me=bpy.data.meshes.new('s');me.from_pydata(u.tolist(),[],f);me.validate();me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));me.set_sharp_from_angle(angle=math.radians(sharp));me.calc_loop_triangles()
        t=np.zeros(len(me.loop_triangles)*3,int);me.loop_triangles.foreach_get('vertices',t);lp=np.zeros(len(t),int);me.loop_triangles.foreach_get('loops',lp);cn=np.zeros(len(me.loops)*3);me.corner_normals.foreach_get('vector',cn);v=np.zeros(len(me.vertices)*3);me.vertices.foreach_get('co',v)
        s.p=v.reshape(-1,3)[t].reshape(-1,3,3);s.n=cn.reshape(-1,3)[lp].reshape(-1,3,3);s.ax=ax;s.T=BVHTree.FromPolygons(s.p.reshape(-1,3).tolist(),np.arange(len(s.p)*3).reshape(-1,3).tolist());s.d=Vector(-e);s.uv=[i for i in range(3) if i!=ax]
    def at(s,a,b):
        o=np.zeros(3);o[s.uv[0]],o[s.uv[1]]=a,b;o[s.ax]=2.;h=s.T.ray_cast(Vector(o),s.d,3)
        if h[0] is None: return None
        A,Bq,C=s.p[h[2]];v0,v1,v2=Bq-A,C-A,np.array(h[0])-A;d00,d01,d11,d20,d21=v0@v0,v0@v1,v1@v1,v2@v0,v2@v1;dn=d00*d11-d01*d01;w1,w2=((d11*d20-d01*d21)/dn,(d00*d21-d01*d20)/dn) if abs(dn)>1e-22 else (1/3,1/3);m=np.clip([1-w1-w2,w1,w2],0,1)@s.n[h[2]];return np.array(h[0]),nz(m)
def fill(key,sel,pts2,cons,sk,norm,uvi,extra=None,side=None,outer=None):
    """replace the faces in sel by a triangulation of their outline plus the given points"""
    P,N=Z[key+'|0|p'].astype(float),Z[key+'|0|n'].astype(float);G=Z.get(key+'|0|g');rp=P[sel];u,iv=np.unique(np.round(rp.reshape(-1,3),5),axis=0,return_inverse=True);f=iv.reshape(-1,3);e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);es=np.sort(e,1);_,i,c=np.unique(es,axis=0,return_index=True,return_counts=True);b=es[i[c==1]]
    if outer is not None:
        b=b[outer(u[b[:,0]])&outer(u[b[:,1]])];v_,dg=np.unique(b,return_counts=True)
        # a stray end of an old seam is dropped, two ends facing each other are joined
        while True:
            v_,dg=np.unique(b,return_counts=True);op=v_[dg==1]
            if len(op)<2: break
            dd=np.linalg.norm(u[op][:,None]-u[op][None],axis=2)+9*np.eye(len(op));i_,j_=np.unravel_index(dd.argmin(),dd.shape);pr=tuple(sorted((op[i_],op[j_])));ex=(np.sort(b,1)==pr).all(1)
            if ex.any(): b=b[~ex];continue
            assert dd[i_,j_]<.02,('outline open by',dd[i_,j_]);b=np.concatenate([b,[pr]]);print('outline joined over mm',round(dd[i_,j_]*1e3,2))
        v_,dg=np.unique(b,return_counts=True);print('outline closed',bool((dg==2).all()),len(b))
    bv=np.unique(b);mp={v:k for k,v in enumerate(bv)};B3=u[bv];be=[(mp[x],mp[y]) for x,y in b]
    old=rp[:,:,uvi]
    def inside(q):
        r=np.zeros(len(q),bool)
        for t in old:
            d=[(t[(k+1)%3,0]-t[k,0])*(q[:,1]-t[k,1])-(t[(k+1)%3,1]-t[k,1])*(q[:,0]-t[k,0]) for k in range(3)];r|=((d[0]>=-1e-10)&(d[1]>=-1e-10)&(d[2]>=-1e-10))|((d[0]<=1e-10)&(d[1]<=1e-10)&(d[2]<=1e-10))
        return r
    bs=B3[:,uvi];E_=np.array(be);a,b_=bs[E_[:,0]],bs[E_[:,1]]
    if outer is not None:
        def inside(q):
            r=np.zeros(len(q),bool)
            for p_,q_ in zip(a,b_):
                m=(p_[1]>q[:,1])!=(q_[1]>q[:,1])
                if p_[1]!=q_[1]: r^=m&(q[:,0]<(q_[0]-p_[0])*(q[:,1]-p_[1])/(q_[1]-p_[1])+p_[0])
            return r
    def bd(q): ab=b_-a;t=np.clip(((q-a)*ab).sum(1)/np.maximum((ab*ab).sum(1),1e-14),0,1);return np.linalg.norm(a+ab*t[:,None]-q,axis=1).min()
    pts2=np.array(pts2);okp=inside(pts2)&np.array([bd(q)>.0035 for q in pts2]);new={o:len(bv)+k for k,o in enumerate(np.nonzero(okp)[0])};V=[Vector(x) for x in np.concatenate([bs,pts2[okp]])];ed=be+[(new[x],new[y]) for x,y in cons if x in new and y in new]
    vo,_,fo,ov,_,_=delaunay_2d_cdt(V,ed,[],0,1e-7,True);vo=np.array([tuple(x) for x in vo]);fo=np.array([list(t) for t in fo if len(t)==3]);cc=vo[fo].mean(1);k=inside(cc)
    if extra is not None: k&=extra(cc)
    fo=fo[k];pos=np.zeros((len(vo),3))
    for i,o in enumerate(ov):
        o=[x for x in o if x<len(bv)]
        if o: pos[i]=B3[o[0]]
        else: h=sk(*vo[i]);pos[i]=h
    ob={}
    for i,o in enumerate(ov):
        o=[x for x in o if x<len(bv)]
        if o: ob[i]=np.round(B3[o[0]],5)
    K=np.round(P[~sel].reshape(-1,3),5);KN=N[~sel].reshape(-1,3);lo=K.min(0);code=lambda q:(np.round((q+5)*1e5).astype(np.int64)*np.array([1,2000003,4000000007])).sum(-1);kc=code(K);so=np.argsort(kc);kc=kc[so]
    VN={}
    def vnorm(i,cen,gi):
        sd_=side(vo[i],cen) if side else 0
        if (i,sd_) in VN: return VN[i,sd_]
        m=norm(vo[i][0],vo[i][1],sd_) if side else norm(vo[i][0],vo[i][1])
        if m is None: m=gi
        if i in ob:
            cd=code(ob[i]);a_,b2=np.searchsorted(kc,cd),np.searchsorted(kc,cd,side='right');nb_=KN[so[a_:b2]]
            if len(nb_): nb_=nb_[nb_@m>.985]
            if len(nb_): m=nz(nb_.sum(0))
        VN[i,sd_]=m;return m
    NP=pos[fo];g=np.cross(NP[:,1]-NP[:,0],NP[:,2]-NP[:,0]);ax=[i for i in range(3) if i not in uvi][0];fl=g[:,ax]<0;NP[fl]=NP[fl][:,::-1];fo=fo.copy();fo[fl]=fo[fl][:,::-1];g=nz(np.where(fl[:,None],-g,g));NN=np.zeros_like(NP)
    for i in range(len(NP)):
        cen=vo[fo[i]].mean(0)
        for j in range(3): m=vnorm(int(fo[i,j]),cen,g[i]);NN[i,j]=m if m@g[i]>.4 else g[i]
    return NP,NN,old,int(okp.sum()),len(bv)
def join(NP,NN,lim):
    _,iw=np.unique(np.round(NP.reshape(-1,3),5),axis=0,return_inverse=True);iw=iw.reshape(-1);fl=NN.reshape(-1,3).copy();od=np.argsort(iw,kind='stable');st=np.r_[0,np.nonzero(np.diff(iw[od]))[0]+1,len(iw)]
    for a_,b_ in zip(st[:-1],st[1:]):
        left=list(od[a_:b_])
        while left: k0=left[0];gp=[k for k in left if fl[k]@fl[k0]>lim];m=nz(fl[gp].sum(0));fl[gp]=m;left=[k for k in left if k not in gp]
    return fl.reshape(-1,3,3)
def put(key,sel,NP,NN,ng=None):
    P0=Z[key+'|0|p'];Z[key+'|0|p']=np.concatenate([P0[~sel],NP]);Z[key+'|0|n']=np.concatenate([Z[key+'|0|n'][~sel],NN])
    if key+'|0|g' in Z: Z[key+'|0|g']=np.concatenate([Z[key+'|0|g'][~sel],np.zeros(len(NP),bool) if ng is None else ng])
    if key+'|seen' in Z and len(Z[key+'|seen'])==len(P0): Z[key+'|seen']=np.concatenate([Z[key+'|seen'][~sel],np.ones(len(NP),bool)])
pc=lambda k:len(np.unique(np.round(np.column_stack([Z[f'{k}|0|p'].reshape(-1,3)*2e4,Z[f'{k}|0|n'].reshape(-1,3)*60])).astype(int),axis=0))
# ---------------- bonnet
sk=Skin('hood|paint',lambda c:c[:,1]>.3,1,9.);print('bonnet before',len(Z['hood|paint|0|p']),pc('hood|paint'))
def hn(x,z): # left and right halves averaged, so no break down the middle
    a,b=sk.at(x,z),sk.at(-x,z);m=[] if a is None else [a[1]]
    if b is not None and (a is None or abs(a[0][1]-b[0][1])<.004): c=b[1].copy();c[0]*=-1;m.append(c)
    return nz(np.sum(m,0)) if m else None
def hy(x,z):
    a=sk.at(x,z)
    if a is None: a=sk.at(-x,z);a=(a[0]*np.array([-1,1,1]),0)
    return a[0]
zs=np.arange(1.0,2.17,.01);cx=[]
for z in zs: # the crease: largest step in side slope, inner side flatter
    xs=np.arange(.30,.70,.001);sl=[]
    for x in xs: h=sk.at(x,z);sl.append(np.degrees(np.arctan2(h[1][0],h[1][1])) if h is not None else np.nan)
    sl=np.array(sl);j=sl[6:]-sl[:-6];pred=np.interp(z,[1.1,1.5,1.8,2.0,2.1],[.63,.552,.485,.442,.422]);w=np.where(np.abs(xs[3:-3]-pred)<.02,j,np.nan);cx.append(xs[3:-3][np.nanargmax(w)] if np.isfinite(w).any() and np.nanmax(w)>4 else np.nan)
cx=np.array(cx);ok=np.isfinite(cx);co=np.polynomial.Chebyshev.fit(zs[ok],cx[ok],6);rs=cx[ok]-co(zs[ok]);k=np.abs(rs)<.004;co=np.polynomial.Chebyshev.fit(zs[ok][k],cx[ok][k],9);print('crease distance to smooth line mm, middle and 90 percent',np.round(np.percentile(np.abs(cx[ok]-co(zs[ok])),[50,90])*1e3,2));print('crease traced',int(ok.sum()),'of',len(zs),'from z',zs[ok].min().round(2),'to',zs[ok].max().round(2),'worst distance to smooth line mm',round(float(np.abs(cx[ok][k]-co(zs[ok][k])).max()*1e3),2));z0,z1=zs[ok].min(),zs[ok].max()
gx,gz=np.arange(-.76,.761,.004),np.arange(.92,2.32,.004);M=np.zeros((len(gx),len(gz)),bool)
for i,x in enumerate(gx):
    for j,z in enumerate(gz): h=sk.at(x,z);M[i,j]=h is not None and h[1][1]>.62
E_=M.copy()
for _ in range(3): E_[1:-1,1:-1]=E_[1:-1,1:-1]&E_[:-2,1:-1]&E_[2:,1:-1]&E_[1:-1,:-2]&E_[1:-1,2:]
look=lambda A,q:A[np.clip(((q[...,0]+.76)/.004).round().astype(int),0,len(gx)-1),np.clip(((q[...,1]-.92)/.004).round().astype(int),0,len(gz)-1)]
P=Z['hood|paint|0|p'].astype(float);N=Z['hood|paint|0|n'].mean(1);sd=np.array([(lambda h:h is not None and abs(h[0][1]-c[1])<.004)(sk.at(c[0],c[2])) for c in P.mean(1)]);sel=sd&(N[:,1]>.5)&look(E_,P.mean(1)[:,[0,2]])&look(M,P[:,:,[0,2]]).all(1)
pts,cons=[],[]
OFF=(0,.013,.034,.068);ST=np.linspace(z0+.004,z1-.004,27);RN={}
def raw_n(x,z):
    ms=[hn(x+a_,z+b_) for a_,b_ in((0,0),(.002,.007),(.002,-.007),(-.002,.007),(-.002,-.007))];ms=[m for m in ms if m is not None];return nz(np.sum(ms,0)) if ms else None
for k_,off in [(1,0.),(-1,0.),(0,.013),(0,.034),(0,.068)]:
    A_=[]
    for z in ST: d1=co.deriv()(z);t=1/np.hypot(1,d1);o_=off+(.0045*k_ if off==0 else 0);A_.append(raw_n(co(z)+o_*t,np.clip(z-o_*t*d1,1.0,2.19)))
    ok_=[a_ is not None for a_ in A_];A_=np.array([a_ if a_ is not None else A_[int(np.argmin([abs(i_-i2)+99*(not ok_[i2]) for i2 in range(len(A_))]))] for i_,a_ in enumerate(A_)])
    for _ in range(3): B_=A_.copy();B_[1:-1]=(A_[:-2]+2*A_[1:-1]+A_[2:])/4;A_=nz(B_)
    for z,m in zip(ST,A_): d1=co.deriv()(z);t=1/np.hypot(1,d1);RN[k_,round(float(co(z)+off*t),4),round(float(z-off*t*d1),4)]=m
RK=np.array([k[1:] for k in RN]);RS=[k[0] for k in RN];RV=list(RN.values())
for s in(1,-1):
    for off in OFF:
        b0=len(pts)
        for z in ST: d1=co.deriv()(z);t=1/np.hypot(1,d1);pts.append((s*(co(z)+off*t),z-off*t*d1))
        cons+=[(b0+i,b0+i+1) for i in range(len(ST)-1)]
    b0=len(pts);zz=np.linspace(z0,z1,16);pts+=[(s*(co(z)-.030),z) for z in zz]
for z in np.linspace(.98,2.2,14):
    m=float(co(np.clip(z,z0,z1)))-.075;nx=max(1,int(round(m/.115)))
    for i in range(-nx,nx+1): pts.append((m*i/nx,z))
    for s in(1,-1):
        for x in np.arange(float(co(np.clip(z,z0,z1)))+.115,.73,.05): pts.append((s*x,z))
def hside(v,cen):
    d=abs(v[0])-float(co(np.clip(v[1],z0,z1)));return 0 if abs(d)>.004 or not z0-.03<v[1]<z1+.02 else (1 if abs(cen[0])>float(co(np.clip(cen[1],z0,z1))) else -1)
def hns(x,z,sd_):
    d_=np.abs(RK-[abs(x),z]).max(1);hit=[i_ for i_ in np.nonzero(d_<3e-4)[0] if RS[i_] in(0,sd_)]
    if hit: m=RV[hit[0]].copy();m[0]*=1 if x>=0 else -1;return m
    c0=float(co(np.clip(z,z0,z1)));d=abs(x)-c0;s_=1 if x>=0 else -1
    if sd_: d=.0055*sd_
    elif abs(d)<.0055 and z0<z<z1: d=.0055*np.sign(d)
    zz_=np.clip(z,1.0,2.19);ms=[hn(s_*(c0+d+a_),zz_+b_) for a_,b_ in((0,0),(.002,.006),(.002,-.006),(-.001,.004),(-.001,-.004))];ms=[m for m in ms if m is not None];return nz(np.sum(ms,0)) if ms else None
NP,NN,old,nin,nb=fill('hood|paint',sel,pts,cons,hy,hns,[0,2],None,hside);put('hood|paint',sel,NP,NN);print('bonnet: replaced',int(sel.sum()),'faces by',len(NP),'inner points',nin,'outline',nb,'| now',len(Z['hood|paint|0|p']),'points',pc('hood|paint'))
# ---------------- fuel door
fk=Skin('body|paint',lambda c:(c[:,0]>.6)&(c[:,2]<-1.45)&(c[:,2]>-1.95)&(c[:,1]>.6)&(c[:,1]<.95),0,14.);key='qrt|paint';cy,cz=.768,-1.6955
xat=lambda y,z:(lambda h:np.nan if h is None else h[0][0])(fk.at(y,z));A=np.linspace(0,2*np.pi,180,endpoint=False);ro,ri,rw=[],[],[]
for a in A:
    r=np.arange(.062,.100,.00025);x=np.array([xat(cy+t*np.sin(a),cz+t*np.cos(a)) for t in r]);bad=~np.isfinite(x);xi=np.where(bad,-9,x);best=None
    for w in range(28,len(r)-28): # deepest cell against the skin 7 mm either side
        ba=(xi[w-28]+xi[w+28])/2;dp=ba-xi[w]
        if xi[w-28]>0 and xi[w+28]>0 and (best is None or dp>best[0]): best=(dp,w)
    dp,w=best;rw.append(r[w]);ln=lambda i:xi[w-28]+(xi[w+28]-xi[w-28])*(i-w+28)/56;o=w
    while o<w+26 and ln(o)-xi[o]>.0009: o+=1
    i=w
    while i>w-26 and ln(i)-xi[i]>.0009: i-=1
    ro.append(r[o]);ri.append(r[i])
def four(v,k=3):
    v=np.array(v);B_=np.column_stack([np.ones(180)]+[f_(m*A) for m in range(1,k+1) for f_ in(np.cos,np.sin)]);w=np.ones(180,bool)
    for _ in range(4): c=np.linalg.lstsq(B_[w],v[w],rcond=None)[0];rs=v-B_@c;w=np.abs(rs)<max(.0004,2*np.median(np.abs(rs)))
    return (lambda a:np.concatenate([[1.]]+[[np.cos(m*a),np.sin(m*a)] for m in range(1,k+1)])@c),float(np.abs(rs[w]).max()*1e3),int(w.sum())
fo_,e1,k1=four(ro);fi_,e2,k2=four(ri);fm_,e3,k3=four(rw);print('middle of the gap fits',k3,'within mm',round(e3,2));wd=np.array([fo_(a)-fi_(a) for a in A]);print('fuel door: gap width mm',wd.min().round(4)*1e3,wd.max().round(4)*1e3,'outline fits',k1,k2,'of 180 within mm',round(e1,2),round(e2,2),'radius',round(min(fi_(a) for a in A),4),round(max(fo_(a) for a in A),4))
at=lambda r,a:(cy+r*np.sin(a),cz+r*np.cos(a));ang=np.linspace(0,2*np.pi,NS,endpoint=False);mid=[fm_(a) for a in ang];HW=.0011;LP=.0012
def skin_at(r,a,sg): # skin height carried on over the rounded lip
    r2=max(r,fm_(a)+.0036) if sg>0 else min(r,fm_(a)-.0036);h=next(h_ for h_ in (fk.at(*at(r2+sg*t_,a)) for t_ in np.arange(0,.012,.0005)) if h_ is not None and h_[1][0]>.6);y,z=at(r,a);n=h[1];p=h[0].copy();p[1],p[2]=y,z;p[0]=h[0][0]-(n[1]*(y-h[0][1])+n[2]*(z-h[0][2]))/n[0];return p,n
ring={}
for sg in(1,-1):
    for nm,dr,dep in(('L1',HW+LP,0),('L2',HW,.0009),('B',HW*.8,.0045)):
        pp,nn=[],[]
        for a,m in zip(ang,mid):
            p,n=skin_at(m+sg*dr,a,sg);rad=np.array([0,np.sin(a),np.cos(a)]);rad=nz(rad-n*(rad@n));w=-sg*rad;pp.append(p-n*dep);nn.append(n if nm=='L1' else nz(n*.45+w) if nm=='L2' else w)
        ring[sg,nm]=(np.array(pp),np.array(nn))
def band(a,b): # a, b rings ; faces turned to the side of their normals
    p,n=[],[]
    for i in range(NS):
        j=(i+1)%NS
        for t in(((a,i),(a,j),(b,i)),((a,j),(b,j),(b,i))): p.append([x[0][k] for x,k in t]);n.append([x[1][k] for x,k in t])
    p,n=np.array(p),np.array(n);g=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);f=(g*n.sum(1)).sum(1)<0;p[f]=p[f][:,::-1];n[f]=n[f][:,::-1];return p,n
bot=[(ring[s,'B'][0],np.array([fk.at(*at(fo_(a)+.004,a))[1] for a in ang])) for s in(1,-1)]
BD=[band(ring[1,'L1'],ring[1,'L2'])+(False,),band(ring[1,'L2'],ring[1,'B'])+(True,),band(ring[-1,'L1'],ring[-1,'L2'])+(False,),band(ring[-1,'L2'],ring[-1,'B'])+(True,),band(*bot)+(True,)]
P=Z[key+'|0|p'].astype(float);N=Z[key+'|0|n'].mean(1);c=P.mean(1);far=np.hypot(P[:,:,1]-cy,P[:,:,2]-cz);near=(c[:,0]>.6)&(np.hypot(c[:,1]-cy,c[:,2]-cz)<.30)
# faces that touch the disc of the door, by sampling
W=np.array([[i/6,j/6,(6-i-j)/6] for i in range(7) for j in range(7-i)]);sp=np.einsum('wk,nkj->nwj',W,P);touch=(np.hypot(sp[:,:,1]-cy,sp[:,:,2]-cz)<.099).any(1);sx=np.median([h[0][0]-0 for h in (fk.at(*at(.095,a)) for a in np.linspace(0,6.28,24)) if h is not None]);pl=np.linalg.lstsq(np.array([[1,y-cy,z-cz] for y,z in (at(.095,a) for a in np.linspace(0,6.28,48)) if fk.at(y,z) is not None]),np.array([fk.at(*at(.095,a))[0][0] for a in np.linspace(0,6.28,48) if fk.at(*at(.095,a)) is not None]),rcond=None)[0];deep=pl[0]+pl[1]*(c[:,1]-cy)+pl[2]*(c[:,2]-cz)-c[:,0]>.030;touch=(np.hypot(sp[:,:,1]-cy,sp[:,:,2]-cz)<.108).any(1);sel=near&touch&~deep;print('left in place behind the door',int((near&touch&deep).sum()))
lr=lambda a:float(np.interp(a%(2*np.pi),np.r_[ang,2*np.pi],np.r_[mid,mid[0]]))
pts,cons=[],[]
for s,o in((1,0),(-1,NS)): q=ring[s,'L1'][0];pts+=[(y,z) for y,z in q[:,1:]];cons+=[(o+i,o+(i+1)%NS) for i in range(NS)]
# character line across the panel
def line(z):
    m_=np.interp(z,[-1.86,-1.80,-1.60,-1.50],[.781,.778,.769,.764]);ys=np.arange(m_-.022,m_+.022,.001);sl=[]
    for y in ys: h=fk.at(y,z);sl.append(np.degrees(np.arctan2(h[1][1],h[1][0])) if h is not None else np.nan)
    j=np.array(sl)[5:]-np.array(sl)[:-5];return ys[2:-3][np.nanargmax(np.abs(j))],np.nanmax(np.abs(j))
Lz=[(z,)+line(z) for z in np.r_[np.arange(-1.86,-1.79,.02),np.arange(-1.76,-1.63,.02),np.arange(-1.60,-1.50,.02)]];print('character line (z, height, bend)',[(round(a,2),round(b,3),round(float(c_),1)) for a,b,c_ in Lz])
good=[x for x in Lz if x[2]>3];
if len(good)>5:
    cl=np.polyfit([x[0] for x in good],[x[1] for x in good],2);inn_=[z for z in np.linspace(cz-.070,cz+.070,6)]
    for w_ in(.004,-.004): o0=len(pts);pts+=[(np.polyval(cl,z)+w_,z) for z in inn_];cons+=[(o0+i,o0+i+1) for i in range(5)]
    for s in(1,-1):
        for w_ in(.004,-.004): o0=len(pts);zz=[cz+s*t for t in(.097,.13,.17)];pts+=[(np.polyval(cl,z)+w_,z) for z in zz];cons+=[(o0,o0+1),(o0+1,o0+2)]
for w_ in(.019,.036,.052,-.019,-.036,-.052):
    for z in np.linspace(cz-.063,cz+.063,8):
        y=np.polyval(cl,z)+w_
        if np.hypot(y-cy,z-cz)<lr(np.arctan2(y-cy,z-cz))-.014: pts.append((y,z))
for d_,nn in((-.0085,30),(.009,30)): pts+=[at(lr(2*np.pi*(i+.5)/nn)+d_,2*np.pi*(i+.5)/nn) for i in range(nn)]
pts=[p for i,p in enumerate(pts)]
def fx(y,z):
    r=np.hypot(y-cy,z-cz);a=np.arctan2(y-cy,z-cz)
    for s in(1,-1):
        q=ring[s,'L1'][0];d=np.hypot(q[:,1]-y,q[:,2]-z);i=int(d.argmin())
        if d[i]<1e-4: return q[i]
    for t in(0,.001,.002,.004,.007,.010):
        for b_ in np.linspace(0,2*np.pi,8,endpoint=False):
            h=fk.at(y+t*np.sin(b_),z+t*np.cos(b_))
            if h is not None and (t==0 or h[1][0]>.5): p=h[0].copy();p[0]-=(h[1][1]*(y-p[1])+h[1][2]*(z-p[2]))/h[1][0];p[1],p[2]=y,z;return p
    raise SystemExit(f'no skin at {y} {z}')
def fn(y,z):
    r=np.hypot(y-cy,z-cz);a=np.arctan2(y-cy,z-cz)%(2*np.pi)
    if abs(r-lr(a))<.008: r2=lr(a)+.0055*(1 if r>lr(a) else -1);y,z=at(r2,a)
    ly=np.polyval(cl,z);kk=[(0,0),(0,.005),(0,-.005)]+([(.004,0),(-.004,0)] if abs(y-ly)>.010 else []);ms=[fk.at(y+a_,z+b_) for a_,b_ in kk];ms=[m for m in ms if m is not None];ms=[m[1] for m in ms if m[1]@ms[0][1]>.96]
    return nz(np.sum(ms,0)) if ms else None
notgap=lambda q:np.array([abs(np.hypot(y-cy,z-cz)-lr(np.arctan2(y-cy,z-cz)))>HW+LP*.5 for y,z in q])
b4=pc(key);NP,NN,old,nin,nb=fill(key,sel,pts,cons,fx,fn,[1,2],notgap,None,lambda q:np.hypot(q[:,1]-cy,q[:,2]-cz)>.1015);ng=[np.zeros(len(NP),bool)];AP,AN=[NP],[NN]
for p,n,g in BD: AP.append(p);AN.append(n);ng.append(np.full(len(p),g))
put(key,sel,np.concatenate(AP),np.concatenate(AN),np.concatenate(ng));print('fuel door: replaced',int(sel.sum()),'faces by',sum(map(len,AP)),'inner points',nin,'outline',nb,'| quarter points',b4,'->',pc(key))
# hidden black pieces directly behind the fuel door would poke through its gap
for k in('inb|plastic','body|plastic'):
    q=Z[k+'|0|p'];c=q.mean(1);m=(np.hypot(q[:,:,1]-cy,q[:,:,2]-cz).min(1)<.105)&(pl[0]+pl[1]*(c[:,1]-cy)+pl[2]*(c[:,2]-cz)-c[:,0]<.02)&(c[:,0]>.6);print('taken out behind the door',k,int(m.sum()))
    for x in 'png':
        if f'{k}|0|{x}' in Z: Z[f'{k}|0|{x}']=Z[f'{k}|0|{x}'][~m]
np.savez(f'{S}/out/{outn}.npz',**Z)
