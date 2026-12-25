# second half of quarter30: seamless side panels from the measured surface. args S in out points
import bpy,sys,time,numpy as np;from mathutils import Vector;from mathutils.bvhtree import BVHTree;from mathutils.geometry import delaunay_2d_cdt
S,inn,outn,BUD=sys.argv[-4:];BUD=int(BUD);Z={k:v for k,v in np.load(f'{S}/out/{inn}.npz').items()};nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12);T0=time.time()
s30=open(S+'/scripts/quarter30.py').read();exec(s30[s30.index('pcn=lambda'):s30.index('def field(')]);exec(s30[s30.index('def bil('):s30.index('for side in(1,-1):')])
s29=open(S+'/scripts/patch29.py').read();ex=dict(np.load(S+'/out/ringfit.npz')) if 0 else None
Fd={s:dict(np.load(f'{S}/out/q30_{s}.npz')) for s in 'RL'};YY,ZZ=np.meshgrid(ys,zs,indexing='ij');rr=np.hypot(YY-cy,ZZ-cz)
# under the fuel door the right side takes the shape of the left side, which has no door
HR,NR,HL,NL=Fd['R']['H'],Fd['R']['N'],Fd['L']['H'],Fd['L']['N'];o=(rr>.112)&(rr<.16);dh=(HR-HL)[o];an=np.degrees(np.arccos(np.clip((NR*NL).sum(2),-1,1)))[o];print('left against right just outside the door: mm',np.nanpercentile(dh*1e3,[5,50,95]).round(2),'deg',np.nanpercentile(an,[50,95]).round(2))
A_=np.column_stack([np.ones(int(o.sum())),YY[o]-cy,ZZ[o]-cz]);g=np.isfinite(dh);co=np.linalg.lstsq(A_[g],dh[g],rcond=None)[0];w=np.clip((.150-rr)/.036,0,1);w=w*w*(3-2*w);H2=HL+co[0]+co[1]*(YY-cy)+co[2]*(ZZ-cz);Fd['R']['H']=np.where(w>0,H2*w+np.where(np.isfinite(HR),HR,H2)*(1-w),HR);Fd['R']['N']=nz(np.where(w[:,:,None]>0,NL*w[:,:,None]+NR*(1-w[:,:,None]),NR));Fd['R']['cl']=Fd['L']['cl']
# ring line: circle-like fit of the gap taken from the full model
from importlib import util
A=np.linspace(0,2*np.pi,180,endpoint=False);dep=np.where(np.isfinite(HR),H2-HR,.02);rw=[]
for a in A: r=np.arange(.070,.095,.0004);d_=bil(dep,cy+r*np.sin(a),cz+r*np.cos(a));k=int(np.argmax(d_));s=slice(max(k-6,0),k+7);q=np.maximum(d_[s]-.4*d_[k],0);rw.append((r[s]*q).sum()/q.sum())
rw=np.array(rw);Bf=lambda a:np.column_stack([np.ones(len(np.atleast_1d(a)))]+[f(m*np.atleast_1d(a)) for m in(1,2,3) for f in(np.cos,np.sin)]);wk=np.ones(180,bool)
for _ in range(5): cf=np.linalg.lstsq(Bf(A)[wk],rw[wk],rcond=None)[0];rs=np.abs(rw-Bf(A)@cf);wk=rs<max(.0005,2.2*np.median(rs))
rf=lambda a:Bf(a)@cf;print('gap line fits',int(wk.sum()),'of 180 within mm',round(float(rs[wk].max()*1e3),2),'radius',rf(A).min().round(4),rf(A).max().round(4));HW,LP=.0011,.0012
def loops(m):
    E={}
    for i,j in zip(*np.nonzero(m)):
        for (a,b),(p,q) in(((-1,0),((i,j),(i,j+1))),((0,1),((i,j+1),(i+1,j+1))),((1,0),((i+1,j+1),(i+1,j))),((0,-1),((i+1,j),(i,j)))):
            if not(0<=i+a<m.shape[0] and 0<=j+b<m.shape[1] and m[i+a,j+b]): E.setdefault(p,[]).append(q)
    out=[]
    while E:
        s=next(iter(E));l=[s];c=s
        while True:
            n=E[c].pop();E.pop(c) if not E[c] else 0
            if n==s: break
            l.append(n);c=n
        out.append(np.array([(Y0+(i-.5)*RS,Z0+(j-.5)*RS) for i,j in l]))
    return sorted(out,key=len,reverse=True)
def simp(l,tol):
    l=(np.roll(l,2,0)+2*np.roll(l,1,0)+2*l+2*np.roll(l,-1,0)+np.roll(l,-2,0))/8;n=len(l);a=0;b=int(((l-l[0])**2).sum(1).argmax());keep={a,b};st=[(a,b),(b,n)]
    while st:
        a,b=st.pop();p,q=l[a],l[b%n];s=l[a:b+1] if b<n else np.vstack([l[a:],l[:1]]);d=q-p;L=np.linalg.norm(d);ds=np.abs((s[:,0]-p[0])*d[1]-(s[:,1]-p[1])*d[0])/max(L,1e-9) if L>1e-6 else np.linalg.norm(s-p,axis=1);k=int(ds.argmax())
        if (ds[k]>tol or L>.09) and b-a>1: k=k if 0<k<b-a and ds[k]>tol else (b-a)//2;keep.add(a+k);st+=[(a,a+k),(a+k,b)]
    return l[sorted(k for k in keep if k<n)]
OUT={}
for sd,sx in(('R',1),):  # version 31: only the side with the fuel cap
    F=Fd[sd];H,N,m,cl,zl=[F[k] for k in('H','N','m','cl','zl')]
    if sd=='R': m=m|(rr<.11)
    # values at pixels without skin are taken from the nearest skin so that edges stay stable
    for _ in range(4):
        b=~np.isfinite(H);cn=sum(np.where(shift(~b,a,c),1.,0) for a,c in((1,0),(-1,0),(0,1),(0,-1)));sh=sum(np.where(shift(~b,a,c),np.nan_to_num(np.roll(H,(a,c),(0,1))),0) for a,c in((1,0),(-1,0),(0,1),(0,-1)));sn=sum(np.where(shift(~b,a,c)[:,:,None],np.roll(N,(a,c),(0,1)),0) for a,c in((1,0),(-1,0),(0,1),(0,-1)));f=b&(cn>0);H=H.copy();N=N.copy();H[f]=sh[f]/cn[f];N[f]=nz(sn[f])
    H=np.nan_to_num(H,nan=.8);LY=lambda z:np.polyval(cl,np.asarray(z)-cz);ol=[simp(l,.0005) for l in loops(m) if len(l)>60];pts=[];con=[]
    def poly(l): b=len(pts);pts.extend(map(tuple,l));con.extend((b+i,b+(i+1)%len(l)) for i in range(len(l)))
    for l in ol: poly(l)
    nout=len(pts);VR=(-.0075,-.0025,.0025,.0075);ang=None;at=lambda r,a:np.column_stack([cy+r*np.sin(a),cz+r*np.cos(a)])
    if sd=='R':
        fa=np.linspace(-np.pi/2,1.5*np.pi,14400,endpoint=False);q=at(rf(fa),fa);v=q[:,0]-LY(q[:,1]);cr=sorted(fa[i] for x in VR for i in np.nonzero((v[:-1]-x)*(v[1:]-x)<=0)[0]);assert len(cr)==8,cr;base=[a for a in np.linspace(-np.pi/2,1.5*np.pi,48,endpoint=False) if min(abs(a-c) for c in cr)>.055];ang=np.array(sorted(base+cr));RO,RI=at(rf(ang)+HW+LP,ang),at(rf(ang)-HW-LP,ang);bo=len(pts);poly(RO);bi=len(pts);poly(RI);cri=[int(np.abs(ang-c).argmin()) for c in cr]
    inm=lambda q,mm:mm[np.clip(((q[:,0]-Y0)/RS+.5).astype(int),0,len(ys)-1),np.clip(((q[:,1]-Z0)/RS+.5).astype(int),0,len(zs)-1)]
    m3=erode(m,3)
    for v in VR:
        z=np.arange(zl[0],zl[1]+.01,.045);z=z-z[np.abs(z-cz).argmin()]+cz;q=np.column_stack([LY(z)+v,z]);segs=[]
        if sd=='R':
            r=np.hypot(q[:,0]-cy,q[:,1]-cz);k=[i for i in cri if abs(RO[i,0]-LY(RO[i,1])-v)<.0009];kl=min(k,key=lambda i:RO[i,1]);kr=max(k,key=lambda i:RO[i,1]);R0=rf(0)[0]
            for sel,first,last in((q[:,1]<RO[kl,1]-.012,None,bo+kl),((q[:,1]>RI[kl,1]+.012)&(q[:,1]<RI[kr,1]-.012),bi+kl,bi+kr),(q[:,1]>RO[kr,1]+.012,bo+kr,None)): segs.append((q[sel],first,last))
        else: segs=[(q,None,None)]
        for l,first,last in segs:
            l=l[inm(l,m3)];ids=list(range(len(pts),len(pts)+len(l)));pts.extend(map(tuple,l));ch=([first] if first is not None else [])+ids+([last] if last is not None else []);con+=list(zip(ch[:-1],ch[1:]))
    # shoulder line above and wheel arch line below get their own rows
    gy=np.linalg.norm(np.gradient(N,axis=0),axis=2);gz_=np.linalg.norm(np.gradient(N,axis=1),axis=2);gg=np.where(erode(m,2),np.maximum(gy,gz_),0)
    def follow(path,s0,s1,ds,p0,win,deg): # path(s,p) -> y,z ; finds p of the strongest turn along s
        got=[]
        for dr_ in(1,-1):
            p=p0;sv=(s0+s1)/2
            while s0<=sv<=s1:
                c=np.arange(p-win,p+win,.0005);q=path(sv,c);v=bil(gg,q[0],q[1]);k=int(v.argmax())
                if v[k]>.012: a=slice(max(k-5,0),k+6);p1=float((c[a]*v[a]).sum()/v[a].sum());got.append((sv,p1));p=.5*p+.5*p1
                sv+=dr_*ds
        got=np.array(sorted(got));mid_=(s0+s1)/2;c=np.polyfit(got[:,0]-mid_,got[:,1],deg)
        for _ in range(4): e=np.abs(np.polyval(c,got[:,0]-mid_)-got[:,1]);k=e<max(.0008,2.5*np.median(e));c=np.polyfit(got[k,0]-mid_,got[k,1],deg)
        return (lambda x:np.polyval(c,np.asarray(x)-mid_)),got[k,0].min(),got[k,0].max(),int(k.sum()),len(got),float(e[k].max()*1e3)
    AY,AZ=.33,-1.43
    for nm,path,s0,s1,ds,p0,win,deg,offs,pitch in(('shoulder',lambda s_,p:(p,np.full(np.shape(p),s_)),-2.33,-1.27,.006,.906,.011,5,(-.0075,-.0038,0,.0038,.0075),.034),('arch',lambda s_,p:(AY+p*np.cos(s_),AZ+p*np.sin(s_)),-.75,.95,.02,.277,.012,6,(-.0024,.0024),.11)):
        f_,a0,a1,k0,k1,er=follow(path,s0,s1,ds,p0,win,deg);print(sd,nm,'line traced',k0,'of',k1,'from',round(a0,2),'to',round(a1,2),'worst mm',round(er,2))
        for o_ in offs:
            x=np.arange(a0,a1+pitch*.5,pitch);y_,z_=path(x,f_(x)+o_);l=np.column_stack([y_,z_]);k=inm(l,m3)
            if sd=='R': k&=np.abs(np.hypot(l[:,0]-cy,l[:,1]-cz)-.082)>.012
            pv=None
            for p,u_ in zip(l,k):
                if not u_: pv=None;continue
                pts.append(tuple(p))
                if pv is not None: con.append((pv,len(pts)-1))
                pv=len(pts)-1
    # greedy: add points where the simplified shading is furthest from the full model
    i2,j2=np.nonzero(m[::2,::2]);sp=np.column_stack([ys[::2][i2],zs[::2][j2]]);tn=N[::2,::2][i2,j2];th=H[::2,::2][i2,j2];wt=np.where(inm(sp,erode(m,7)),1.,.35);wt=wt*np.where(np.hypot(sp[:,0]-cy,sp[:,1]-cz)<.17,1.4,1.)
    if sd=='R': r=np.hypot(sp[:,0]-cy,sp[:,1]-cz);k=np.abs(r-rf(np.arctan2(sp[:,0]-cy,sp[:,1]-cz)))>HW+LP+.0012;sp,tn,th,wt=sp[k],tn[k],th[k],wt[k]
    def tri():
        vo,_,fo,ov,_,_=delaunay_2d_cdt([Vector(p) for p in pts],con,[],0,1e-7,False);vo=np.array([tuple(x) for x in vo]);fo=np.array([t for t in fo if len(t)==3]);c=vo[fo].mean(1);r=np.zeros(len(c),bool)
        for l in ol:
            a,b=l,np.roll(l,-1,0)
            for p,q in zip(a,b):
                if p[1]!=q[1]: r^=((p[1]>c[:,1])!=(q[1]>c[:,1]))&(c[:,0]<(q[0]-p[0])*(c[:,1]-p[1])/(q[1]-p[1])+p[0])
        if sd=='R': d=np.hypot(c[:,0]-cy,c[:,1]-cz)-rf(np.arctan2(c[:,0]-cy,c[:,1]-cz));ro=[set(range(bo,bo+len(ang))),set(range(bi,bi+len(ang)))];r&=~(np.abs(d)<HW+LP*.6)
        return vo,fo[r]
    for it in range(40):
        vo,fo=tri()
        VH,VN=bil(H,vo[:,0],vo[:,1]),nz(bil(N,vo[:,0],vo[:,1]));q3=np.column_stack([vo,np.zeros(len(vo))]);T=BVHTree.FromPolygons(q3.tolist(),fo.tolist());ix=np.array([(lambda h:-1 if h[0] is None else h[2])(T.ray_cast(Vector((a,b,1)),Vector((0,0,-1)),2)) for a,b in sp]);g=ix>=0;t=vo[fo[ix]];a,b,c=t[:,0],t[:,1],t[:,2];dn=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0]);dn=np.where(np.abs(dn)<1e-14,1e-14,dn);w1=((sp[:,0]-a[:,0])*(c[:,1]-a[:,1])-(sp[:,1]-a[:,1])*(c[:,0]-a[:,0]))/dn;w2=((b[:,0]-a[:,0])*(sp[:,1]-a[:,1])-(b[:,1]-a[:,1])*(sp[:,0]-a[:,0]))/dn;W=np.column_stack([1-w1-w2,w1,w2]);nn=nz((W[:,:,None]*VN[fo[ix]]).sum(1));hh=(W*VH[fo[ix]]).sum(1);ea=np.degrees(np.arccos(np.clip((nn*tn).sum(1),-1,1)));eh=np.abs(hh-th)*1e3;e=np.where(g,(ea+1.5*eh)*wt,0)
        if it==0: print(sd,'start points',len(vo),'shading error deg median/95/99',np.percentile(ea[g],[50,95,99]).round(2),'mm 99%',np.percentile(eh[g],99).round(2))
        if len(vo)>=BUD: break
        n=min(max(20,(BUD-len(vo))//5+1),BUD-len(vo)+1);od=np.argsort(-e)[:9000];new=[];V2=np.vstack([vo])
        for k in od:
            p=sp[k]
            if len(new)>=n: break
            if (new and np.hypot(*(np.array(new)-p).T).min()<.014) or np.hypot(*(V2-p).T).min()<.0035: continue
            new.append(p)
        if not new: break
        pts.extend(map(tuple,new))
    print(sd,'points',len(vo),'faces',len(fo),'shading error deg median/95/99',np.percentile(ea[g],[50,95,99]).round(2),'height mm 99%',np.percentile(eh[g],99).round(2),'uncovered',int((~g).sum()),'of',len(g),'seconds',round(time.time()-T0))
    V=np.column_stack([VH,vo]);P=[V[fo]];Q=[VN[fo]];Gf=[np.zeros(len(fo),bool)]
    if sd=='R':
        n=len(ang);rg={}
        for sg in(1,-1):
            for nm,dr,de in(('L1',HW+LP,0),('L2',HW,.0009),('B',HW*.8,.0045)):
                q=at(rf(ang)+sg*dr,ang);h=bil(H,q[:,0],q[:,1]);nv=nz(bil(N,q[:,0],q[:,1]));p=np.column_stack([h,q]);rad=np.column_stack([0*ang,np.sin(ang),np.cos(ang)]);rad=nz(rad-nv*(rad*nv).sum(1)[:,None]);wv=-sg*rad;rg[sg,nm]=(p-nv*de,nv if nm=='L1' else nz(nv*.45+wv) if nm=='L2' else wv)
            for a,b,f in(('L1','L2',False),('L2','B',True)):
                (pa,na),(pb,nb)=rg[sg,a],rg[sg,b]
                for i in range(n): j=(i+1)%n;P.append(np.array([[pa[i],pa[j],pb[i]],[pa[j],pb[j],pb[i]]]));Q.append(np.array([[na[i],na[j],nb[i]],[na[j],nb[j],nb[i]]]));Gf.append(np.full(2,f))
        (pa,_),(pb,_)=rg[1,'B'],rg[-1,'B'];nv=nz(bil(N,pa[:,1],pa[:,2]))
        for i in range(n): j=(i+1)%n;P.append(np.array([[pa[i],pa[j],pb[i]],[pa[j],pb[j],pb[i]]]));Q.append(np.array([[nv[i],nv[j],nv[i]],[nv[j],nv[j],nv[i]]]));Gf.append(np.full(2,True))
    P,Q,Gf=np.concatenate(P),np.concatenate(Q),np.concatenate(Gf);g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);f=(g*Q.sum(1)).sum(1)<0;P[f]=P[f][:,::-1];Q[f]=Q[f][:,::-1]
    # old skin: out where the new skin covers it, a little lower where it only meets the edge
    mi=erode(m,8);tot=0
    for k in('qrt|paint|0','body|paint|0'):
        p,nn=Z[k+'|p'].astype(float),Z[k+'|n'].astype(float);q=p.copy();q[:,:,0]*=sx;c=q.mean(1);near=(q[:,:,0]>.45).all(1)&(q[:,:,1]>Y0).all(1)&(q[:,:,1]<ys[-1]).all(1)&(q[:,:,2]>Z0).all(1)&(q[:,:,2]<zs[-1]).all(1);dv=bil(H,q[:,:,1],q[:,:,2])-q[:,:,0];iv=np.stack([inm(q[:,j,1:],m) for j in range(3)],1);ii=np.stack([inm(q[:,j,1:],mi) for j in range(3)],1);dr=(np.hypot(c[:,1]-cy,c[:,2]-cz)<.106) if sd=='R' else np.zeros(len(c),bool)
        kill=near&(((np.abs(dv)<.010).all(1)&ii.all(1)&inm(c[:,1:],mi))|(dr&(np.abs(dv)<.030).all(1)));sk=near[:,None]&iv&(np.abs(dv)<.004)&~kill[:,None];q[sk]-=nz(nn*np.array([sx,1,1]))[sk]*.0010;q[:,:,0]*=sx;Z[k+'|p']=q[~kill].astype('f4');Z[k+'|n']=Z[k+'|n'][~kill];tot+=int(kill.sum());print('  ',k,'taken out',int(kill.sum()),'edge corners lowered',int(sk.sum()))
        if k+'|g' in Z: Z[k+'|g']=Z[k+'|g'][~kill]
    if sx<0: P[:,:,0]*=-1;Q[:,:,0]*=-1;P=P[:,::-1];Q=Q[:,::-1]
    NEW=len(P);k='body|paint|0';G0=Z.get(k+'|g',np.zeros(len(Z[k+'|p']),bool));Z[k+'|p']=np.concatenate([Z[k+'|p'],P.astype('f4')]);Z[k+'|n']=np.concatenate([Z[k+'|n'],Q.astype('f4')]);Z[k+'|g']=np.concatenate([G0,Gf]);print('  new faces',len(P),'points',pcn(P,Q))
print('points now body',pcn(Z['body|paint|0|p'],Z['body|paint|0|n']),'quarter',pcn(Z['qrt|paint|0|p'],Z['qrt|paint|0|n']),'faces',len(Z['body|paint|0|p']),len(Z['qrt|paint|0|p']),'seconds',round(time.time()-T0));Z['meta31']=np.array([NEW]);np.savez(f'{S}/out/{outn}.npz',**Z)
