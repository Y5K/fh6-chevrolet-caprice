# inside of the red tail lamp as on the real car: smooth housing, recessed window with an even grid of LED cells, reflector strip, fine step lines. args S in out
import bpy,sys,numpy as np;from mathutils import Vector;from mathutils.bvhtree import BVHTree;from mathutils.geometry import delaunay_2d_cdt
S,inn,outn=sys.argv[-3:];Z={k:v for k,v in np.load(f'{S}/out/{inn}.npz').items()};R=np.load(S+'/out/rawslots27.npz');nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
s30=open(S+'/scripts/quarter30.py').read();s3b=open(S+'/scripts/quarter30b.py').read();RS=.001;Y0,Y1,Z0,Z1=.605,.935,-.900,-.465;ys=np.arange(Y0,Y1,RS);zs=np.arange(Z0,Z1,RS);exec(s30[s30.index('def bil('):s30.index('for side in(1,-1):')]);exec(s3b[s3b.index('def loops('):s3b.index('OUT={}')])
D_=np.array([.5,0,-.8660254]);E_=np.array([.8660254,0,.5]);UP=np.array([0,1.,0]);W3=lambda a,y:np.asarray(a)[...,None]*E_+np.asarray(y)[...,None]*UP;TB={f'{k}{l}':[] for k in 'pu' for l in range(4)};LT={}
def measure(q):
    fn=nz(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]));fn[(fn@D_)<0]*=-1
    u,iv=np.unique(np.round(q.reshape(-1,3),4),axis=0,return_inverse=True);iv=iv.reshape(-1,3);T=BVHTree.FromPolygons(u.tolist(),iv.tolist());H=np.full((len(ys),len(zs)),np.nan);ix=np.full(H.shape,-1)
    for i,y in enumerate(ys):
        for j,a in enumerate(zs):
            h=T.ray_cast(Vector(a*E_+y*UP+D_*3.2),Vector(-D_),2)
            if h[0]: H[i,j]=np.array(h[0])@D_;ix[i,j]=h[2]
    m=np.isfinite(H);Hs=np.where(m,H,0);wt=m.astype(float)
    for _ in range(18): # wide smoothing: the housing follows the lens gently
        a=sum(np.where(shift(m,x,y),np.roll(Hs,(x,y),(0,1)),0) for x,y in((1,0),(-1,0),(0,1),(0,-1)));c=sum(shift(m,x,y).astype(float) for x,y in((1,0),(-1,0),(0,1),(0,-1)));Hs=np.where(m,(Hs+a)/(1+c),np.where(c>0,a/np.maximum(c,1),0));m=m|(c>0)
    msk=np.isfinite(H);H=np.where(msk,H,Hs);gy,ga=np.gradient(np.where(m,Hs,np.nan),RS);nn=np.stack([-ga,-gy,np.ones_like(ga)],2);nn=np.nan_to_num(nn);Nw=nz(nn[:,:,:1]*E_+nn[:,:,1:2]*UP+nn[:,:,2:]*D_)
    ol=[simp(l,.0006) for l in loops(erode(msk,1)) if len(l)>80];oa=np.vstack(ol)
    return H,msk,Nw,ol,np.vstack(ol)
DC,DF,DS=.019,.0265,.0115 # depth behind the lens: cells, floor between them, housing
for sd,sx in(('R',1),('L',-1)):
    q=R[f'tail{sd}|red|q'].astype(float)[R[f'tail{sd}|red|F']].copy();q[:,:,0]*=sx;q=q[(q[:,:,1]<1.).all(1)&(q[:,:,2]<-2.1).all(1)];H,msk,Nw,ol,oa=measure(q)
    P3=lambda y,a,dp:W3(a,y)+bil(H,y,a)[...,None]*D_-nz(bil(Nw,y,a))*np.asarray(dp)[...,None] if np.ndim(dp) else W3(a,y)+bil(H,y,a)[...,None]*D_-nz(bil(Nw,y,a))*dp
    NL=lambda y,a:nz(bil(Nw,y,a));tilt=lambda n,t:nz(n+UP*t)
    # inner and outer edge of the lens for every height
    rows_=[(ys[i],zs[msk[i]].min(),zs[msk[i]].max()) for i in range(len(ys)) if msk[i].sum()>40];ye,ie,oe=np.array(rows_).T;IN=lambda y:np.interp(y,ye[ye>.7],ie[ye>.7]);OU=lambda y:np.interp(y,ye[ye>.7],oe[ye>.7]);YB,YT,NR=.7385,.8785,6
    ci,co=np.polyfit(np.linspace(YB,YT,9),IN(np.linspace(YB,YT,9))+.0215,2),np.polyfit(np.linspace(YB,YT,9),(lambda y:IN(y)+.0215+.60*(OU(y)-IN(y)))(np.linspace(YB,YT,9)),2);WI=lambda y:np.polyval(ci,y);WO=lambda y:np.polyval(co,y);yr=np.linspace(YB,YT,NR+1)
    LV=[]
    for lod in range(4):
        P,N,U=[],[],[]
        def add(p,n,u): P.append(np.asarray(p,float));N.append(np.asarray(n,float));U.append(np.asarray(u,float))
        def quad(p,n,u):
            for t in((0,1,2),(0,2,3)): add([p[k] for k in t],[n[k] for k in t],[u[k] for k in t])
        cells=[]
        for k in range(NR):
            ya,yb=yr[k],yr[k+1];ym=(ya+yb)/2;n=7;fr=lambda t,y:WI(y)+(WO(y)-WI(y))*t
            for i in range(n): cells.append((ya,yb,i/n,(i+1)/n,fr))
        G=.0010
        if lod<2:
            for ya,yb,t0,t1,fr in cells:
                c=[(ya+G,fr(t0,ya+G)+G),(ya+G,fr(t1,ya+G)-G),(yb-G,fr(t1,yb-G)-G),(yb-G,fr(t0,yb-G)+G)];y=np.array([x[0] for x in c]);a=np.array([x[1] for x in c]);p=P3(y,a,DC);n=NL(y,a);ue=np.array([[.15,.85],[.85,.85],[.85,.15],[.15,.15]]);ym,am=y.mean(),a.mean();pm=P3(np.array(ym),np.array(am),DC-.0035);nm=NL(np.array(ym),np.array(am))
                if lod==0:
                    tv=.30;side_=np.array([-1,1,1,-1])[:,None]*E_*.16;up_=np.array([-1,-1,1,1])[:,None]*UP*tv;nc=nz(n+side_+up_+UP*.05)
                    for j in range(4): j2=(j+1)%4;add([p[j],p[j2],pm],[nc[j],nc[j2],tilt(nm,.12)],[ue[j],ue[j2],[.5,.5]])
                    e_=.0030;yd=ym+np.array([-e_,0,e_,0]);ad=am+np.array([0,e_,0,-e_]);quad(P3(yd,ad,DC-.0044),[tilt(nm,.62)]*4,[[.5,.47],[.53,.5],[.5,.53],[.47,.5]])
                else: quad(p,tilt(n,.05),ue)
            nc_=5 if lod==0 else 3;hy=yr if lod==0 else yr[[0,3,6]];tt=np.linspace(0,1,nc_+1);g=lambda y:WI(y)+(WO(y)-WI(y))*tt;FY=np.repeat(hy[:,None],nc_+1,1);FA=np.stack([g(y) for y in hy]);fp=P3(FY,FA,DF);fn_=nz(NL(FY,FA)-UP*.75);du=[.5,.10]
            for i in range(len(hy)-1):
                for j in range(nc_): quad([fp[i,j],fp[i,j+1],fp[i+1,j+1],fp[i+1,j]],[fn_[i,j],fn_[i,j+1],fn_[i+1,j+1],fn_[i+1,j]],[du]*4)
        else:
            rr_=[(yr[k],yr[k+1]) for k in range(NR)] if lod==2 else [(YB,YT)]
            for ya,yb in rr_:
                y=np.array([ya+G,ya+G,yb-G,yb-G]);a=np.array([WI(ya),WO(ya),WO(yb),WI(yb)]);quad(P3(y,a,.007),tilt(NL(y,a),.05),[[.20,.80],[.80,.80],[.80,.20],[.20,.20]])
        # window edge
        nr,nc_=((6,5),(2,3),(1,1),(1,1))[lod];yy=np.linspace(YB,YT,nr+1);t_=np.linspace(0,1,nc_+1);wb=[(YB,WI(YB)+(WO(YB)-WI(YB))*t) for t in t_]+[(y,WO(y)) for y in yy[1:]]+[(YT,WI(YT)+(WO(YT)-WI(YT))*t) for t in t_[::-1][1:]]+[(y,WI(y)) for y in yy[::-1][1:-1]];wb=np.array(wb);nb=len(wb)
        if lod<2:
            top=P3(wb[:,0],wb[:,1],DS);bot=P3(wb[:,0],wb[:,1],DF);cc=wb.mean(0);inw=nz((cc-wb));wn=nz(inw[:,1:2]*E_+inw[:,:1]*UP+NL(wb[:,0],wb[:,1])*.5)
            for i in range(nb): j=(i+1)%nb;quad([top[i],top[j],bot[j],bot[i]],[wn[i],wn[j],wn[j],wn[i]],[[.5,.16]]*4)
        # housing around it
        sl=ol if lod==0 else [simp(l,(.0006,.003,.006,.009)[lod]) for l in loops(erode(msk,1)) if len(l)>80];pts=[];con=[]
        for l in sl: b=len(pts);pts+=[tuple(x) for x in l];con+=[(b+i,b+(i+1)%len(l)) for i in range(len(l))]
        no=len(pts)
        if lod<2: b=len(pts);pts+=[tuple(x) for x in wb];con+=[(b+i,b+(i+1)%nb) for i in range(nb)]
        if lod<2:
            er=erode(msk,13);cl=[simp(l,.0015 if lod==0 else .005) for l in loops(er) if len(l)>60]
            for l in cl: pts+=[tuple(x) for x in l if np.hypot(*(np.array(pts)-x).T).min()>.006]
            for y in np.arange(.65,.93,.026 if lod==0 else .06):
                for a in np.arange(Z0,Z1,.026 if lod==0 else .06):
                    i,j=int((y-Y0)/RS),int((a-Z0)/RS)
                    if er[min(i,len(ys)-1),min(j,len(zs)-1)] and not(YB-.008<y<YT+.008 and WI(y)-.008<a<WO(y)+.008) and np.hypot(*(np.array(pts)-(y,a)).T).min()>.010: pts.append((y,a))
        vo,_,fo,_,_,_=delaunay_2d_cdt([Vector(p) for p in pts],con,[],0,1e-7,False);vo=np.array([tuple(x) for x in vo]);fo=np.array([list(t) for t in fo if len(t)==3]);c=vo[fo].mean(1);r=np.zeros(len(c),bool)
        for l in sl:
            for p,q_ in zip(l,np.roll(l,-1,0)):
                if p[1]!=q_[1]: r^=((p[1]>c[:,1])!=(q_[1]>c[:,1]))&(c[:,0]<(q_[0]-p[0])*(c[:,1]-p[1])/(q_[1]-p[1])+p[0])
        if lod<2: r&=~((c[:,0]>YB)&(c[:,0]<YT)&(c[:,1]>WI(c[:,0]))&(c[:,1]<WO(c[:,0])))
        fo=fo[r];ds=np.array([np.hypot(*(oa-v).T).min() for v in vo]);dp=.0007+(DS-.0007)*np.clip(ds/.012,0,1) if lod<2 else np.where(ds<.004,.0010,.009);sp_=P3(vo[:,0],vo[:,1],dp);sn=tilt(NL(vo[:,0],vo[:,1]),-.42);su=np.tile([.5,.075],(len(vo),1))
        for t in fo: add(sp_[t],sn[t],su[t])
        if lod==0:
            # fine dark step lines, 0.8 mm in front of the housing
            def line(y,a,w=.0007,dk=1.):
                y,a=np.asarray(y,float),np.asarray(a,float);dy,da=np.gradient(y),np.gradient(a);L=np.hypot(dy,da);oy,o_=da/L*w,-dy/L*w;p0,p1=P3(y+oy,a+o_,DS-.0014),P3(y-oy,a-o_,DS-.0014);n=nz(NL(y,a)*(.75 if dk==1 else 1.)-UP)
                for i in range(len(y)-1): quad([p0[i],p0[i+1],p1[i+1],p1[i]],[n[i],n[i+1],n[i+1],n[i]],[[.5,.03]]*4)
            for y0_ in(.7335,): t=np.linspace(0,1,6);line(np.full(6,y0_),IN(y0_)+.0135+(WO(YB)+.004-IN(y0_)-.0135)*t)
            LT[sd]=[]
            for ya,yb,t0,t1,fr in cells: ym=(ya+yb)/2;am=fr((t0+t1)/2,ym);LT[sd].append(P3(np.array(ym),np.array(am),DC-.0125))
        P_,N_,U_=np.array(P),np.array(N),np.array(U);g=np.cross(P_[:,1]-P_[:,0],P_[:,2]-P_[:,0]);f=(g@D_)<0
        if lod<2: # window edge pieces face the window, the rest faces out
            pass
        f=np.where(np.abs(nz(g)@D_)<.15,(g*N_.sum(1)).sum(1)<0,f);P_[f]=P_[f][:,::-1];N_[f]=N_[f][:,::-1];U_[f]=U_[f][:,::-1]
        if sx<0: P_[:,:,0]*=-1;N_[:,:,0]*=-1;P_,N_,U_=P_[:,::-1],N_[:,::-1],U_[:,::-1]
        LV.append((P_,N_));Z[f'tail{sd}|lamp|{lod}|p'],Z[f'tail{sd}|lamp|{lod}|n']=P_.astype('f4'),N_.astype('f4');TB[f'p{lod}'].append(P_.astype('f4').astype(float).reshape(-1,3));TB[f'u{lod}'].append(U_.reshape(-1,2));Z.pop(f'tail{sd}|lamp|{lod}|g',0)
    lt=np.array(LT[sd]);o=np.argsort(((lt-lt.mean(0))**2).sum(1))[:34];lt=lt[o];lt[:,0]*=sx;LT[sd]=lt
    pc=lambda p,n:len(np.unique(np.round(np.column_stack([p.reshape(-1,3)*2e4,n.reshape(-1,3)*60])).astype(int),axis=0));print(sd,'LED cells',len(cells),'outline',sum(map(len,ol)),'faces',[len(p) for p,_ in LV],'points',[pc(p,n) for p,n in LV],'light sources',len(lt))
    # old mirror parts behind the red lens
    er2=erode(msk,2)
    for k in(f'ref{sd}|chrome',f'refa{sd}|chrome','body|chrome'):
        for l in range(4):
            kk=f'{k}|{l}'
            if kk+'|p' not in Z: continue
            p=Z[kk+'|p'].astype(float);q=p.copy();q[:,:,0]*=sx;c=q.mean(1);a,h=q@E_,q@D_;y=q[:,:,1];ins=np.stack([msk[np.clip(((y[:,j]-Y0)/RS+.5).astype(int),0,len(ys)-1),np.clip(((a[:,j]-Z0)/RS+.5).astype(int),0,len(zs)-1)] for j in range(3)],1);lh=np.stack([bil(H,y[:,j],a[:,j]) for j in range(3)],1);dv=lh-h;reg=(c[:,0]>.35)&(c[:,2]<-2.1)
            kill=reg&ins.any(1)&(((c[:,1]>.722)&(dv.max(1)>-.002))|(ins.all(1)&(dv.min(1)<DS+.004)&(dv.min(1)>-.002)));n0=len(p)
            WS=np.array([[i/6,j/6,(6-i-j)/6] for i in range(7) for j in range(7-i)]);sp=np.einsum('wk,nkj->nwj',WS,q);sa,sh_,sy=sp@E_,sp@D_,sp[:,:,1];er1=erode(msk,2);si=er1[np.clip(((sy-Y0)/RS+.5).astype(int),0,len(ys)-1),np.clip(((sa-Z0)/RS+.5).astype(int),0,len(zs)-1)]&(sy>Y0)&(sy<Y1);sd_=bil(H,sy,sa)-sh_;kill|=reg&(si&(sd_>-.003)&(sd_<DS+.002)).any(1)
            if kill.all(): kill[0]=False
            ps=ins&reg[:,None]&~kill[:,None]&(dv<DS+.005)&(dv>-.004);q-=D_*np.where(ps,DS+.006-dv,0)[:,:,None];q[:,:,0]*=sx;Z[kk+'|p']=q.astype('f4')
            for x in 'png':
                if f'{kk}|{x}' in Z: Z[f'{kk}|{x}']=Z[f'{kk}|{x}'][~kill]
            print('  ',kk,'taken out',int(kill.sum()),'of',n0) if l<2 else 0
    # reverse lamp ribs: softer light and dark
    for l in range(4):
        kk=f'rev{sd}|lamp|{l}|n'
        if kk in Z: Z[kk]=nz(Z[kk].astype(float)+np.array([0,.10,-.9])).astype('f4')
np.savez(S+'/out/led30.npz',**{k:np.concatenate(v) for k,v in TB.items()},**LT);np.savez(f'{S}/out/{outn}.npz',**Z)
