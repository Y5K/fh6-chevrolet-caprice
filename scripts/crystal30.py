# clear strip under the red lamp as cut crystal: silver frame, two blocks of upright facets, thin divider. args S in out
import bpy,sys,numpy as np;from mathutils import Vector;from mathutils.bvhtree import BVHTree;from mathutils.geometry import delaunay_2d_cdt
S,inn,outn=sys.argv[-3:];Z={k:v for k,v in np.load(f'{S}/out/{inn}.npz').items()};nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
s30=open(S+'/scripts/quarter30.py').read();s3b=open(S+'/scripts/quarter30b.py').read();l30=open(S+'/scripts/lamp30.py').read();RS=.001;Y0,Y1,Z0,Z1=.605,.735,-.900,-.540;ys=np.arange(Y0,Y1,RS);zs=np.arange(Z0,Z1,RS);exec(s30[s30.index('def bil('):s30.index('for side in(1,-1):')]);exec(s3b[s3b.index('def loops('):s3b.index('OUT={}')])
exec(l30[l30.index('D_=np.array'):l30.index('DC,DF,DS=')].replace('for l in range(4)};LT={}','for l in range(4)}'));exec(l30[l30.index('def measure('):l30.index('DC,DF,DS=')] if l30.index('def measure(')<l30.index('DC,DF,DS=') else l30[l30.index('def measure('):l30.index("for sd,sx in")])
pc=lambda p,n:len(np.unique(np.round(np.column_stack([p.reshape(-1,3)*2e4,n.reshape(-1,3)*60])).astype(int),axis=0));DP=.0125;FR=7
for sd,sx in(('R',1),('L',-1)):
    q=Z[f'rev{sd}|clear|0|p'].astype(float).copy();q[:,:,0]*=sx;q=q[np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)>1e-9];H,msk,Nw,ol,oa=measure(q);rng=np.random.default_rng(7)
    P3=lambda y,a,dp:W3(a,y)+bil(H,y,a)[...,None]*D_-nz(bil(Nw,y,a))*(np.asarray(dp)[...,None] if np.ndim(dp) else dp);NL=lambda y,a:nz(bil(Nw,y,a))
    er=erode(msk,FR);cols=np.nonzero(er.sum(0)>12)[0];ca=zs[cols];lo=np.array([ys[er[:,c]].min() for c in cols]);hi=np.array([ys[er[:,c]].max() for c in cols]);kl,kh=np.polyfit(ca-ca.mean(),lo,3),np.polyfit(ca-ca.mean(),hi,3);YL=lambda a:np.polyval(kl,np.asarray(a)-ca.mean());YH=lambda a:np.polyval(kh,np.asarray(a)-ca.mean());A0,A1=ca.min(),ca.max();print(sd,'clear strip window mm',round((A1-A0)*1e3),'x',round(float((YH(ca)-YL(ca)).mean()*1e3)))
    res=[]
    for lod in range(4):
        PL,NLs,PC,NC=[],[],[],[]
        def quad(p,n,ch):
            for t in((0,1,2),(0,2,3)): (PC if ch else PL).append([p[k] for k in t]);(NC if ch else NLs).append([n[k] for k in t])
        mid=A0+(A1-A0)*.50;gap=.0016 if lod==0 else 0
        for bk,(b0,b1) in enumerate(((A0-.0012,mid-gap),(mid+gap,A1+.0012))):
            nk,nl=((14,3),(7,2),(1,1),(1,1))[lod];gx,gy_=((.0006,.0006),(.0009,.0009),(0,0),(0,0))[lod]
            if lod<2: # silver ground between the facets
                e=np.linspace(b0,b1,6 if lod==0 else 3)
                for x0,x1 in zip(e[:-1],e[1:]): a=np.array([x0,x1,x1,x0]);y=np.array([YL(x0)-.001,YL(x1)-.001,YH(x1)+.001,YH(x0)+.001]);quad(P3(y,a,DP+.0008),nz(NL(y,a)-UP*.25),True)
            for v in range(nl):
                for k in range(nk):
                    a0,a1=b0+(b1-b0)*k/nk+gx,b0+(b1-b0)*(k+1)/nk-gx;t0,t1=v/nl,(v+1)/nl;yy=lambda x,t:YL(x)+(YH(x)-YL(x))*t;y=np.array([yy(a0,t0)+gy_,yy(a1,t0)+gy_,yy(a1,t1)-gy_,yy(a0,t1)-gy_]);a=np.array([a0,a1,a1,a0]);sg=1. if (k+v)%2==0 else -1.;j=rng.uniform(-.14,.14,2) if lod==0 else (0,0)
                    if lod<2: lx=np.array([.75,-.15,.15,-.75])*sg+j[0];up=np.array([-.55,-.10,.60,.15] if sg>0 else [-.10,-.55,.15,.60])+j[1];n=nz(NL(y,a)+E_*lx[:,None]+UP*up[:,None]);d=np.array([DP-.0006]*4)
                    else: n=NL(y,a);d=np.full(4,.0065)
                    quad(P3(y,a,d),n,False)
        if lod==0: # thin bright divider between the two blocks
            y=np.array([YL(mid),YL(mid),YH(mid),YH(mid)]);a=np.array([mid-gap*1.2,mid+gap*1.2,mid+gap*1.2,mid-gap*1.2]);quad(P3(y,a,DP-.005),[nz(NL(y.mean(),mid)+UP*.45)]*4,True)
        # silver frame from the lens edge back to the crystal
        l=simp(loops(erode(msk,1))[0],(.0005,.0015,.004,.008)[lod]);pts=[tuple(x) for x in l];n0=len(pts);con=[(i,(i+1)%n0) for i in range(n0)];na=(13,5,2,2)[lod];aa=np.linspace(A0,A1,na);w=[(YL(x),x) for x in aa]+[(YH(x),x) for x in aa[::-1]];pts+=w;con+=[(n0+i,n0+(i+1)%len(w)) for i in range(len(w))]
        vo,_,fo,_,_,_=delaunay_2d_cdt([Vector(p) for p in pts],con,[],0,1e-7,False);vo=np.array([tuple(x) for x in vo]);fo=np.array([list(t) for t in fo if len(t)==3]);c=vo[fo].mean(1);ins=lambda poly:np.logical_xor.reduce([((p[1]>c[:,1])!=(q_[1]>c[:,1]))&(c[:,0]<(q_[0]-p[0])*(c[:,1]-p[1])/((q_[1]-p[1]) or 1e-12)+p[0]) for p,q_ in zip(poly,np.roll(poly,-1,0))]);k=ins(np.array(l))&~ins(np.array(w));fo=fo[k];isw=np.array([np.hypot(*(np.array(w)-v).T).min()<1e-5 for v in vo]);p=P3(vo[:,0],vo[:,1],np.where(isw,DP-.001 if lod<2 else .006,.0007));cc=np.array([(YL(np.clip(v[1],A0,A1))+YH(np.clip(v[1],A0,A1)))/2 for v in vo]);iw=np.column_stack([np.zeros(len(vo)),cc-vo[:,0]]);n=nz(NL(vo[:,0],vo[:,1])+UP*(.38+.10*np.sign(iw[:,1:2])))
        for t in fo: PC.append(p[t]);NC.append(n[t])
        out=[]
        for P_,N_ in((PL,NLs),(PC,NC)):
            P_,N_=np.array(P_,float).reshape(-1,3,3),np.array(N_,float).reshape(-1,3,3);g=np.cross(P_[:,1]-P_[:,0],P_[:,2]-P_[:,0]);f=(g@D_)<0;P_[f]=P_[f][:,::-1];N_[f]=N_[f][:,::-1]
            if sx<0: P_[:,:,0]*=-1;N_[:,:,0]*=-1;P_,N_=P_[:,::-1],N_[:,::-1]
            out.append((P_.astype('f4'),N_.astype('f4')))
        Z[f'rev{sd}|lamp|{lod}|p'],Z[f'rev{sd}|lamp|{lod}|n']=out[0];Z.pop(f'rev{sd}|lamp|{lod}|g',0);rm=0
        # old pieces inside the strip make room
        for k_ in(f'ref{sd}|chrome',f'refa{sd}|chrome','body|chrome'):
            kk=f'{k_}|{lod}'
            if kk+'|p' not in Z: continue
            p_=Z[kk+'|p'].astype(float);q=p_.copy();q[:,:,0]*=sx;c=q.mean(1);y=q[:,:,1];a=q@E_;ii=np.stack([msk[np.clip(((y[:,j]-Y0)/RS+.5).astype(int),0,len(ys)-1),np.clip(((a[:,j]-Z0)/RS+.5).astype(int),0,len(zs)-1)] for j in range(3)],1)&(y>Y0)&(y<Y1)&(a>Z0)&(a<Z1);dv=np.stack([bil(H,y[:,j],a[:,j]) for j in range(3)],1)-q@D_;reg=(c[:,0]>.35)&(c[:,2]<-2.1);kill=reg&ii.all(1)&(dv.min(1)>-.002);ps=ii&reg[:,None]&~kill[:,None]&(dv<DP+.003)&(dv>-.004);q-=D_*np.where(ps,DP+.004-dv,0)[:,:,None];q[:,:,0]*=sx;Z[kk+'|p']=q.astype('f4')
            if kill.all(): kill[0]=False
            for x in 'png':
                if f'{kk}|{x}' in Z: Z[f'{kk}|{x}']=Z[f'{kk}|{x}'][~kill]
            rm+=int(kill.sum())
        kk=f'refa{sd}|chrome|{lod}';G=np.zeros(len(out[1][0]),bool)
        if sd=='R' and lod==0: # what is left of the old right mirror goes to the body file, which has room
            t_=f'ref{sd}|chrome|{lod}';ng=len(Z[kk+'|p'])
            if t_+'|g' in Z: Z[t_+'|g']=np.concatenate([Z[t_+'|g'],Z.get(kk+'|g',np.zeros(ng,bool))])
            for x in 'pn': Z[f'{t_}|{x}']=np.concatenate([Z[f'{t_}|{x}'],Z[f'{kk}|{x}']]);Z[f'{kk}|{x}']=Z[f'{kk}|{x}'][:0]
            if kk+'|g' in Z: Z[kk+'|g']=Z[kk+'|g'][:0]
        if kk+'|g' in Z: Z[kk+'|g']=np.concatenate([Z[kk+'|g'],G])
        Z[kk+'|p']=np.concatenate([Z[kk+'|p'],out[1][0]]);Z[kk+'|n']=np.concatenate([Z[kk+'|n'],out[1][1]]);res.append((len(out[0][0]),pc(*out[0]),len(out[1][0]),pc(*out[1]),rm))
    print(sd,'per distance: crystal faces, points, silver faces, points, old pieces out',res)
np.savez(f'{S}/out/{outn}.npz',**Z)
