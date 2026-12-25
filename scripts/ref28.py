# tail-light reflectors rebuilt from the faces that are really visible through the lens. args S tris(level0) angle out
import bpy,sys,math,numpy as np;from mathutils import Vector;from mathutils.bvhtree import BVHTree
S,nt,ang,outn,SD=sys.argv[-5:];CAP=int(nt.split(':')[1]);nt=int(nt.split(':')[0]);ang=float(ang);Z=np.load(S+'/out/slots28.npz');R=np.load(S+'/out/rawslots27.npz');O={}
def T(P): return BVHTree.FromPolygons(P.reshape(-1,3).tolist(),np.arange(len(P)*3).reshape(-1,3).tolist())
kr=[k[:-2] for k in R.files if k.endswith('|F') and not k.startswith('new27') and k.split('|')[1] not in('glass','red')];Q=[R[k+'|q'][R[k+'|F']].astype(float) for k in kr];oq=np.repeat(np.arange(len(kr)),[len(q) for q in Q]);Q=np.concatenate(Q);s=Q.mean(1)[:,2]<-1.6;Q,oq=Q[s],oq[s];F=T(Q);ch=oq==kr.index('body|chrome');gn=np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]);gn/=np.maximum(np.linalg.norm(gn,axis=1,keepdims=True),1e-12)
import glob
def comps(ix):
    u,iv=np.unique(np.round(Q[ix].reshape(-1,3),5),axis=0,return_inverse=True);f=iv.reshape(-1,3);p=np.arange(len(u))
    def fd(i):
        while p[i]!=i: p[i]=p[p[i]];i=p[i]
        return i
    for t in f:
        r_=fd(t[0]);p[fd(t[1])]=r_;p[fd(t[2])]=r_
    return np.array([fd(t[0]) for t in f])
cen=Q.mean(1);shell=np.zeros(len(Q),bool);fin=np.zeros(len(Q),bool);x_=np.abs(cen[:,0]);ix=np.nonzero(ch&(x_>.45)&(cen[:,1]>.63)&(cen[:,1]<.78)&(cen[:,2]<-2.2))[0];gr=comps(ix)
for g in np.unique(gr):
    m=ix[gr==g];q=Q[m].reshape(-1,3);lo,hi=q.min(0),q.max(0)
    if len(m)==496 and hi[1]<.70 and lo[2]<-2.578: shell[m]=True
    elif len(m)==96 and hi[1]<.70: fin[m]=True
for k in ('tailL|chrome','tailR|chrome'): m=(oq==kr.index(k))&(cen[:,1]<.70);fin|=m
print('reverse lamp faces: outer lens',int(shell.sum()),'ribs and bulb',int(fin.sum()))
F=T(Q[~shell]);back_ix=np.nonzero(~shell)[0]
f0=next(f for f in sorted(glob.glob(S+'/out/p28b.g?.npz')) if 'body|chrome|0|p' in np.load(f).files);BC0=np.load(f0);RT=T(Q[shell|fin])
for l in range(4):
    p=BC0[f'body|chrome|{l}|p'].astype(float);c=p.mean(1);reg=(np.abs(c[:,0])>.44)&(c[:,1]>.62)&(c[:,1]<.72)&(c[:,2]<-2.3);tol=(.0012,.003,.008,.02)[l];rm=np.array([bool(g) and all((RT.find_nearest(Vector(w@t))[3] or 0)<tol for w in np.array([[1/3]*3,[.6,.2,.2],[.2,.6,.2],[.2,.2,.6]])) for g,t in zip(reg,p)]) if len(p) else np.zeros(0,bool)
    if rm.all() and len(rm): rm[np.argmin(np.abs(c[:,0]))]=False
    print('shared chrome level',l,'reverse lamp faces taken out',int(rm.sum()),'of',len(p))
    for x in 'png':
        k=f'body|chrome|{l}|{x}'
        if k in BC0.files: O[k]=BC0[k][~rm]
bc=O['body|chrome|0|p'].astype(float);BC=T(bc);rng=np.random.default_rng(3)
for sd in SD:
    L=Z[f'tail{sd}|red|0|p'].astype(float);a=np.linalg.norm(np.cross(L[:,1]-L[:,0],L[:,2]-L[:,0]),axis=1);x=-1 if sd=='L' else 1;M=60000
    i=rng.choice(len(L),M,p=a/a.sum());p=np.einsum('ni,nij->nj',rng.dirichlet([1,1,1],M),L[i]);d=np.column_stack([x*rng.uniform(0,1.8,M),rng.uniform(-.15,.55,M),-np.ones(M)]);d/=np.linalg.norm(d,axis=1,keepdims=True)
    # and through the clear lens of the reverse lamp
    sm=shell&(cen[:,0]*x>0);A_=np.nonzero(sm)[0];ct=Q[A_].reshape(-1,3).mean(0);out=[]
    Sh=T(Q[A_])
    for i_ in A_:
        ok=False
        for w_ in([1/3]*3,[.7,.15,.15],[.15,.7,.15],[.15,.15,.7]):
            for sg in(1,-1):
                for dd in((0,.05,-1),(x*.8,.1,-1),(x*.3,.5,-1),(x*2,.1,-.6)):
                    dv=np.array(dd,float);dv/=np.linalg.norm(dv)
                    if gn[i_]@dv*sg<.08: continue
                    if Sh.ray_cast(Vector(np.array(w_)@Q[i_]+dv*2e-4),Vector(dv),1)[0] is None: ok=sg
        out.append(ok)
    out=np.array(out,int);LQ=Q[A_][out!=0].copy();o_=out[out!=0];LQ[o_<0]=LQ[o_<0][:,::-1];print(sd,'outer lens faces',len(LQ))
    aL=np.linalg.norm(np.cross(LQ[:,1]-LQ[:,0],LQ[:,2]-LQ[:,0]),axis=1);M2=22000;i2=rng.choice(len(LQ),M2,p=aL/aL.sum());p2=np.einsum('ni,nij->nj',rng.dirichlet([1,1,1],M2),LQ[i2]);d2=np.column_stack([x*rng.uniform(-.2,1.4,M2),rng.uniform(-.1,.6,M2),-np.ones(M2)]);d2/=np.linalg.norm(d2,axis=1,keepdims=True)
    cnt=np.zeros((len(Q),2),int);see={}
    for q_,(PP,DD) in enumerate(((p,d),(p2,d2))):
        for o,v in zip(PP-DD*.0005,-DD):
            h=F.ray_cast(Vector(o),Vector(v),.45);k='nothing'
            if h[0] is not None: j_=back_ix[h[2]];cnt[j_,int(gn[j_]@v>0)]+=1;k='ribs/bulb' if fin[j_] else kr[oq[j_]]
            if q_: see[k]=see.get(k,0)+1
    print(sd,'seen through the reverse lens',{k:round(100*c/M2,1) for k,c in sorted(see.items(),key=lambda t:-t[1])[:6]})
    hit=cnt.sum(1);use=ch&(hit>0)&~fin&~shell;M=M+M2
    # leave out what the shared chrome part already shows
    c=Q[use].mean(1);have=np.array([(BC.find_nearest(Vector(z))[3] or 0)<.0006 for z in c]);ix=np.nonzero(use)[0][~have];w=hit[ix];P=Q[ix].copy();back=cnt[ix,1]>cnt[ix,0];P[back]=P[back][:,::-1];both=(np.minimum(cnt[ix,0],cnt[ix,1])>.25*w)&(w>8)
    print(sd,'faces',int(use.sum()),'kept',len(ix),'seen from both sides',int(both.sum()),'share of view',round(w.sum()/M,3))
    od=np.argsort(-w);cs=np.cumsum(w[od])/w.sum();kp=np.zeros(len(w),bool);kp[od[:np.searchsorted(cs,.988)+1]]=True;P,w,both=P[kp],w[kp],both[kp];print(sd,'after leaving out slivers',len(P))
    P=np.concatenate([P,P[both][:,::-1]]);w=np.concatenate([w,w[both]])
    u,iv=np.unique(np.round(P.reshape(-1,3),5),axis=0,return_inverse=True);Fq=iv.reshape(-1,3);ok=(Fq[:,0]!=Fq[:,1])&(Fq[:,1]!=Fq[:,2])&(Fq[:,0]!=Fq[:,2]);Fq,w=Fq[ok],w[ok]
    me=bpy.data.meshes.new('r'+sd);me.from_pydata(u.tolist(),[],Fq.tolist());me.validate();ob=bpy.data.objects.new('r'+sd,me);bpy.context.scene.collection.objects.link(ob)
    REVP=Q[fin&(hit>0)].copy();rb=cnt[fin&(hit>0)];fl_=rb[:,1]>rb[:,0];REVP[fl_]=REVP[fl_][:,::-1];ONE=[('rev'+sd+'|lamp',REVP,(260,70,24,10)),('rev'+sd+'|clear',LQ,(260,70,24,10))]
    # backing plate: a coarse copy of the lens, deep behind the lamp
    q=L[L.mean(1)[:,1]<1.];ul,il=np.unique(np.round(q.reshape(-1,3),5),axis=0,return_inverse=True);ml=bpy.data.meshes.new('l');ml.from_pydata(ul.tolist(),[],[t for t in il.reshape(-1,3).tolist() if len(set(t))==3]);ol=bpy.data.objects.new('l',ml);bpy.context.scene.collection.objects.link(ol);md=ol.modifiers.new('d','DECIMATE');md.ratio=60/len(q);m=bpy.data.meshes.new_from_object(ol.evaluated_get(bpy.context.evaluated_depsgraph_get()));m.calc_loop_triangles();v=np.array([c.co for c in m.vertices]);bk=v[np.array([t.vertices for t in m.loop_triangles])]+np.array([-x*.06,0,.115]);bn=np.cross(bk[:,1]-bk[:,0],bk[:,2]-bk[:,0]);bn/=np.maximum(np.linalg.norm(bn,axis=1,keepdims=True),1e-12);fl=bn@np.array([x*.5,0,-.85])<0;bk[fl]=bk[fl][:,::-1];bn[fl]*=-1;bN=np.repeat(bn[:,None],3,1)
    pts=lambda p,n:len(np.unique(np.round(np.column_stack([p.reshape(-1,3)*2e4,n.reshape(-1,3)*60])).astype(int),axis=0))
    def shade(p3,n3,src):
        # shading directions come from the full model: for each corner, the matching full face just inside that corner
        rp,rn,tr_,fn_=src;fc=np.cross(p3[:,1]-p3[:,0],p3[:,2]-p3[:,0]);fc/=np.maximum(np.linalg.norm(fc,axis=1,keepdims=True),1e-12);out=n3.copy();miss=0
        for i in range(len(p3)):
            c_=p3[i].mean(0)
            for j in range(3):
                q=p3[i,j]*.8+c_*.2;best=None
                for co,_,fi,ds in tr_.find_nearest_range(Vector(q),.004):
                    dt=fn_[fi]@fc[i]
                    if dt<.70: continue
                    sc=ds+.002*(1-dt)
                    if best is None or sc<best[0]: best=(sc,fi,co)
                if best is None: miss+=1;out[i,j]=fc[i];continue
                a_,b_,c2=rp[best[1]];v0,v1,v2=b_-a_,c2-a_,np.array(best[2])-a_;d00,d01,d11,d20,d21=v0@v0,v0@v1,v1@v1,v2@v0,v2@v1;dn=d00*d11-d01*d01;w1,w2=((d11*d20-d01*d21)/dn,(d00*d21-d01*d20)/dn) if abs(dn)>1e-20 else (1/3,1/3);m_=np.clip([1-w1-w2,w1,w2],0,1)@rn[best[1]];m_/=max(np.linalg.norm(m_),1e-9);out[i,j]=m_ if m_@fc[i]>.25 else fc[i]
        # corners that meet and nearly agree share one direction
        _,iw=np.unique(np.round(p3.reshape(-1,3),5),axis=0,return_inverse=True);iw=iw.reshape(-1);fl=out.reshape(-1,3);od_=np.argsort(iw,kind='stable');st=np.r_[0,np.nonzero(np.diff(iw[od_]))[0]+1,len(iw)]
        for a_,b_ in zip(st[:-1],st[1:]):
            left=list(od_[a_:b_])
            while left:
                k0=left[0];gp=[k for k in left if fl[k]@fl[k0]>.93];m_=fl[gp].sum(0);fl[gp]=m_/np.linalg.norm(m_);left=[k for k in left if k not in gp]
        return p3,fl.reshape(-1,3,3)
    me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));me.set_sharp_from_angle(angle=math.radians(35));me.calc_loop_triangles();v=np.zeros(len(me.vertices)*3);me.vertices.foreach_get('co',v);t=np.zeros(len(me.loop_triangles)*3,int);me.loop_triangles.foreach_get('vertices',t);lp=np.zeros(len(t),int);me.loop_triangles.foreach_get('loops',lp);cn=np.zeros(len(me.loops)*3);me.corner_normals.foreach_get('vector',cn);rp=v.reshape(-1,3)[t].reshape(-1,3,3);rn=cn.reshape(-1,3)[lp].reshape(-1,3,3);fn_=np.cross(rp[:,1]-rp[:,0],rp[:,2]-rp[:,0]);fn_/=np.maximum(np.linalg.norm(fn_,axis=1,keepdims=True),1e-12);SRC=(rp,rn,T(rp),fn_)
    def level(l,N):
        ob.modifiers.clear();m1=ob.modifiers.new('p','DECIMATE');m1.decimate_type='DISSOLVE';m1.angle_limit=math.radians(ang if l==0 else 14);m1.use_dissolve_boundaries=False;m1.delimit=set();ob.modifiers.new('t','TRIANGULATE');n0=len(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons)
        if n0>N: m2=ob.modifiers.new('d','DECIMATE');m2.ratio=N/n0
        m=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()));m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),bool));m.set_sharp_from_angle(angle=math.radians(32));m.calc_loop_triangles()
        v=np.zeros(len(m.vertices)*3);m.vertices.foreach_get('co',v);v=v.reshape(-1,3);t=np.zeros(len(m.loop_triangles)*3,int);m.loop_triangles.foreach_get('vertices',t);lp=np.zeros(len(t),int);m.loop_triangles.foreach_get('loops',lp);cn=np.zeros(len(m.loops)*3);m.corner_normals.foreach_get('vector',cn);p3=v[t].reshape(-1,3,3);n3=cn.reshape(-1,3)[lp].reshape(-1,3,3);A=np.linalg.norm(np.cross(p3[:,1]-p3[:,0],p3[:,2]-p3[:,0]),axis=1);k=A>(2e-9 if l==0 else 0);p3,n3,A=p3[k],n3[k],A[k]
        if len(p3)>N: w_=np.sort(np.argsort(-A)[:N]);p3,n3=p3[w_],n3[w_]
        if l<2 and ob.name.startswith('r'+sd): p3,n3=shade(p3,n3,SRC)
        if l<2: p3,n3=np.concatenate([p3,bk]),np.concatenate([n3,bN])
        return p3,n3
    N=nt
    for it in range(6):
        p3,n3=level(0,N);c_=pts(p3,n3)
        if c_<=CAP: break
        N=int(N*CAP/c_*.985)
    for l in range(4):
        if l: p3,n3=level(l,(0,130,50,20)[l])
        O[f'ref{sd}|chrome|{l}|p']=p3;O[f'ref{sd}|chrome|{l}|n']=n3;print(sd,l,'tris',len(p3),'points',pts(p3,n3))
    for nm,P_,NN in ONE:
        u,iv=np.unique(np.round(P_.reshape(-1,3),5),axis=0,return_inverse=True);me=bpy.data.meshes.new(nm);me.from_pydata(u.tolist(),[],[t for t in iv.reshape(-1,3).tolist() if len(set(t))==3]);me.validate();ob=bpy.data.objects.new(nm,me);bpy.context.scene.collection.objects.link(ob);ang=6
        for l in range(4): p3,n3=level(l,NN[l]);p3,n3=(p3[:-len(bk)],n3[:-len(bk)]) if l<2 else (p3,n3);O[f'{nm}|{l}|p']=p3;O[f'{nm}|{l}|n']=n3;print(nm,l,'tris',len(p3),'points',pts(p3,n3))
    # light sources: spread over the lamp, a little inside the lens
    lt=L[(L.mean(1)[:,1]>.725)&(L.mean(1)[:,1]<.925)];ln=np.cross(lt[:,1]-lt[:,0],lt[:,2]-lt[:,0]);la=np.linalg.norm(ln,axis=1);ln/=np.maximum(la,1e-12)[:,None];fz=ln@np.array([x*.4,0,-.9]);ln[fz<0]*=-1;kk=np.abs(ln[:,2])>.30;lt,ln,la=lt[kk],ln[kk],la[kk]
    i3=rng.choice(len(lt),4000,p=la/la.sum());pp=np.einsum('ni,nij->nj',rng.dirichlet([1,1,1],4000),lt[i3]);nn=ln[i3];LT=T(L);ot=np.array([LT.ray_cast(Vector(a_+b_*1e-3),Vector(b_),.5)[0] is None for a_,b_ in zip(pp,nn)]);pp,nn=pp[ot],nn[ot];sel=[int(np.argmin(np.linalg.norm(pp-np.array([x*.63,.81,-2.5]),axis=1)))];dm=np.linalg.norm(pp-pp[sel[0]],axis=1)
    while len(sel)<34: sel.append(int(dm.argmax()));dm=np.minimum(dm,np.linalg.norm(pp-pp[sel[-1]],axis=1))
    RP=[]
    for a_,b_ in zip(pp[sel],nn[sel]):
        h=F.ray_cast(Vector(a_-b_*.001),Vector(-b_),.3);dp=.025 if h[0] is None else min(.025,.55*h[3]);RP.append(a_-b_*max(dp,.004))
    O['LIGHTS'+sd+'red']=np.array(RP);rc=LQ.reshape(-1,3).mean(0);h=Sh.ray_cast(Vector((rc[0],rc[1],-3)),Vector((0,0,1)),1.5);O['LIGHTS'+sd+'rev']=np.array([rc[0],rc[1],h[0].z]);h=LT.ray_cast(Vector((x*.625,.80,-3)),Vector((0,0,1)),1.5);O['LIGHTS'+sd+'tail']=np.array([x*.625,.80,h[0].z]);print(sd,'lamp skin at reverse',O['LIGHTS'+sd+'rev'].round(3),'at tail',O['LIGHTS'+sd+'tail'].round(3),'red points spread',np.array(RP).min(0).round(3),np.array(RP).max(0).round(3))
np.savez(f'{S}/out/{outn}{SD}.npz',**O)
