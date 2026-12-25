# bonnet: points moved from flat areas to the curved front corners, measured against the full model. args S in out extra-points
import bpy,sys,math,time,numpy as np;from mathutils import Vector;from mathutils.bvhtree import BVHTree
S,inn,outn,EX=sys.argv[-4:];EX=int(EX);T0=time.time();R=np.load(S+'/out/rawslots27.npz');Z={k:v for k,v in np.load(f'{S}/out/{inn}.npz').items()};nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
src=open(S+'/scripts/patch29.py').read();exec(src[src.index('class Skin:'):src.index('def fill(')]);pc=lambda p,n:len(np.unique(np.round(np.column_stack([p.reshape(-1,3)*2e4,n.reshape(-1,3)*60])).astype(int),axis=0))
K='hood|paint|0';P,N=Z[K+'|p'].astype(float),Z[K+'|n'].astype(float);G=Z.get(K+'|g',np.zeros(len(P),bool));g=nz(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]));f=(g*N.sum(1)).sum(1)<0;P[f]=P[f][:,::-1];N[f]=N[f][:,::-1];g[f]*=-1;BT=BVHTree.FromPolygons(P.reshape(-1,3).tolist(),np.arange(len(P)*3).reshape(-1,3).tolist())
sk=Skin('hood|paint',lambda c:c[:,1]>.55,1,25);sat=sk.at;M_=np.array([-1.,1,1])
def even(a,b): # both halves get the same shading, so no step is left along the middle
    h=sat(a,b);k=sat(-a,b)
    if h is None or k is None or h[1]@(k[1]*M_)<.998: return h
    n=h[1]+k[1]*M_;n=nz(n);w=min(abs(a)/.05,1.);n[0]*=w;return h[0],nz(n)
for z in(1.1,1.4,1.7,2.0): p,q=sat(.0015,z),sat(-.0015,z);print('middle at z',z,'step in the model deg',round(float(np.degrees(np.arccos(min(1,p[1]@q[1])))),2),'left/right difference',round(float(np.degrees(np.arccos(min(1,p[1]@(q[1]*M_))))),2),'after',round(float(np.degrees(np.arccos(min(1,even(.0015,z)[1]@even(-.0015,z)[1])))),3)) if p and q else None
sk.at=even
top=(g[:,1]>.30)&~G&np.array([BT.ray_cast(Vector(c+n*3e-4),Vector((0,1,0)),1)[0] is None for c,n in zip(P.mean(1),g)]);print('bonnet faces',len(P),'top skin',int(top.sum()),'points all',pc(P,N))
u,iv=np.unique(np.round(P[top].reshape(-1,3),5),axis=0,return_inverse=True);V=[x for x in u];tri={i:list(t) for i,t in enumerate(iv.reshape(-1,3).tolist()) if len(set(t))==3};CN={i:N[top][i].copy() for i in tri};nid=[len(P)]
ot=np.unique(np.round(P[~top].reshape(-1,3),5),axis=0);other=set(map(tuple,ot))
E={}
def link(t):
    a=tri[t]
    for k in range(3): E.setdefault(frozenset((a[k],a[(k+1)%3])),set()).add(t)
def unlink(t):
    a=tri[t]
    for k in range(3): E[frozenset((a[k],a[(k+1)%3]))].discard(t)
for t in tri: link(t)
print('edges used by more than two faces',sum(len(s)>2 for s in E.values()),'by one',sum(len(s)==1 for s in E.values()))
# samples of the full model
X,Zs=np.meshgrid(np.arange(-.745,.745,.005),np.arange(.93,2.30,.005));sp=np.column_stack([X.ravel(),Zs.ravel()]);r=[sk.at(a,b) for a,b in sp];ok=np.array([x is not None for x in r]);sp=sp[ok];sy=np.array([x[0][1] for x in r if x is not None]);sn=np.array([x[1] for x in r if x is not None])
fr=np.clip((np.abs(sp[:,0])-.24)/.05,0,1)*np.clip((sp[:,1]-1.55)/.15,0,1);wt=1+2.2*fr
def bary(t,ids):
    a,b,c=(np.array(V[k])[[0,2]] for k in tri[t]);q=sp[ids];d=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    if abs(d)<1e-12: return np.full((len(ids),3),-1.)
    w1=((q[:,0]-a[0])*(c[1]-a[1])-(q[:,1]-a[1])*(c[0]-a[0]))/d;w2=((b[0]-a[0])*(q[:,1]-a[1])-(b[1]-a[1])*(q[:,0]-a[0]))/d;return np.column_stack([1-w1-w2,w1,w2])
SM,ER={},{}
def err(t,ids,W=None,full=False):
    if not len(ids): return np.zeros(0) if full else 0.
    W=bary(t,ids) if W is None else W;n=nz(W@CN[t]);h=W@np.array([V[k][1] for k in tri[t]]);e=(np.linalg.norm(n-sn[ids],axis=1)*57.3)**2+(np.clip(np.abs(h-sy[ids])*1e3,0,6)*1.3)**2;e=np.minimum(e,400.);return e*wt[ids] if full else float((e*wt[ids]).sum())
def give(ts,ids): # spread samples over faces
    left=np.array(sorted(ids),int);tot=0.
    for t in ts:
        W=bary(t,left);m=W.min(1)>-1e-7;SM[t]=left[m];ER[t]=err(t,left[m],W[m]);tot+=ER[t];left=left[~m]
    return tot
A=np.array([[V[k][0] for k in tri[t]]+[V[k][2] for k in tri[t]] for t in tri]);ks=list(tri);cell={}
for j,(x,z) in enumerate(sp): cell.setdefault((int(x//.02),int(z//.02)),[]).append(j)
free=np.ones(len(sp),bool)
for t,a in zip(ks,A):
    c=[j for i in range(int(a[:3].min()//.02),int(a[:3].max()//.02)+1) for k in range(int(a[3:].min()//.02),int(a[3:].max()//.02)+1) for j in cell.get((i,k),())];c=np.array([j for j in c if free[j]],int);W=bary(t,c) if len(c) else np.zeros((0,3));m=W.min(1)>-1e-7 if len(c) else np.zeros(0,bool);SM[t]=c[m];ER[t]=err(t,c[m],W[m] if len(c) else None);free[c[m]]=False
def stat(nm):
    e=[];c=[]
    for t in tri:
        ids=SM[t]
        if len(ids): e.append(np.degrees(np.arccos(np.clip((nz(bary(t,ids)@CN[t])*sn[ids]).sum(1),-1,1))));c.append(fr[ids]>.5)
    e,c=np.concatenate(e),np.concatenate(c);print(nm,'shading error deg median/95/99 all',np.percentile(e,[50,95,99]).round(2),'corners',np.percentile(e[c],[50,95,99]).round(2),'points',len({(k,tuple(np.round(CN[t][j]*60).astype(int))) for t in tri for j,k in enumerate(tri[t])}),'faces',len(tri),'s',round(time.time()-T0))
def cnr(t,v): return CN[t][tri[t].index(v)]
def crease(e):
    s=list(E.get(e,()))
    return len(s)!=2 or any(cnr(s[0],v)@cnr(s[1],v)<.9993 for v in e)
def add(a,n): t=nid[0];nid[0]+=1;tri[t]=a;CN[t]=np.array(n);link(t);return t
def drop(t): unlink(t);return tri.pop(t),CN.pop(t),SM.pop(t),ER.pop(t)
def area(a): p,q,r=(np.array(V[k]) for k in a);return (q[2]-p[2])*(r[0]-p[0])-(q[0]-p[0])*(r[2]-p[2])
def good(a,c,floor=.90): # a face must follow the direction of the surface it stands for
    p,q,w=(np.array(V[k]) for k in a);n=np.cross(q-p,w-p);l=np.linalg.norm(n)
    if l<1e-9: return False
    n/=l;return min(n@np.array(x) for x in c)>floor-.06 and n@nz(np.sum(c,0))>floor
def flip(e):
    s=list(E.get(e,()))
    if len(s)!=2 or crease(e): return ()
    a,b=s;i,j=tuple(e);ta=tri[a];k=ta.index(i)
    if ta[(k+1)%3]!=j: i,j=j,i;k=ta.index(i)
    p=ta[(k+2)%3];q=next(v for v in tri[b] if v not in e)
    if frozenset((p,q)) in E and E[frozenset((p,q))]: return ()
    n1,n2=[i,q,p],[q,j,p]
    if area(n1)<4e-7 or area(n2)<4e-7: return ()
    if not(good(n1,[cnr(a,i),cnr(b,q),cnr(a,p)]) and good(n2,[cnr(b,q),cnr(a,j),cnr(a,p)])): return ()
    old=ER[a]+ER[b];ids=np.concatenate([SM[a],SM[b]]);ca,cb=(cnr(a,i),cnr(a,j),cnr(a,p)),cnr(b,q);sa,sb=drop(a),drop(b);t1=add(n1,[ca[0],cb,ca[2]]);t2=add(n2,[cb,ca[1],ca[2]]);new=give([t1,t2],ids)
    if new<old*.985-1e-9 and len(SM[t1])+len(SM[t2])>=len(ids): return [frozenset(x) for x in((i,q),(q,j),(j,p),(p,i))]
    drop(t1);drop(t2);x=add(sa[0],sa[1]);SM[x],ER[x]=sa[2:];x=add(sb[0],sb[1]);SM[x],ER[x]=sb[2:];return ()
def relax(q):
    n=0;q=list(q)
    while q and n<400: q+=flip(q.pop());n+=1
def around(ts): return {frozenset((tri[t][k],tri[t][(k+1)%3])) for t in ts if t in tri for k in range(3)}
def rawn(x,z,like):
    h=sk.at(x,z);return None if h is None or h[1]@like<.97 else h
def insert(t):
    ids=SM[t]
    if len(ids)<3: return None
    e=err(t,ids,full=True);W=bary(t,ids);best=None;o=ER[t]
    # inside the face, at the error's centre and at its worst sample
    for x in((e[:,None]*sp[ids]).sum(0)/max(e.sum(),1e-9),sp[ids[e.argmax()]]):
        h=rawn(x[0],x[1],nz(CN[t].sum(0)))
        if h: best=best or [];best.append((x,h))
    cand=[]
    for x,h in best or []:
        V.append(np.array([x[0],h[0][1],x[1]]));v=len(V)-1;a,c=tri[t],CN[t];nt=[[a[0],a[1],v],[a[1],a[2],v],[a[2],a[0],v]]
        if min(area(q) for q in nt)>1.2e-6 and all(good(q,[c[k],c[(k+1)%3],h[1]]) for k,q in enumerate(nt)):
            s=drop(t);ns=[add(q,[c[k],c[(k+1)%3],h[1]]) for k,q in enumerate(nt)];g_=o-give(ns,ids);cand.append((g_,'in',V[v],h[1]));[drop(n) for n in ns];tri[t],CN[t],SM[t],ER[t]=s;link(t)
        V.pop()
    a=tri[t]
    for k in range(3): # on an edge
        i,j=a[k],a[(k+1)%3];ed=frozenset((i,j));s=list(E[ed]);L=np.linalg.norm(np.array(V[i])-V[j])
        if L<.016: continue
        m=(np.array(V[i])+V[j])/2;cr=crease(ed);ns=[];okk=True
        for q in s:
            like=nz(cnr(q,i)+cnr(q,j));w=next(v for v in tri[q] if v not in ed);d=np.array(V[w])-m;d=d/max(np.hypot(d[0],d[2]),1e-9);h=rawn(m[0]+d[0]*(.0012 if cr else 0),m[2]+d[2]*(.0012 if cr else 0),like)
            if h is None: okk=False;break
            ns.append(h[1]);y=h[0][1]
        if not okk: continue
        p=m.copy()
        if len(s)==2 and not(tuple(V[i]) in other and tuple(V[j]) in other) and abs(y-m[1])<.006: p[1]=y
        V.append(p);v=len(V)-1;fine=True
        for q,n in zip(s,ns):
            b,c=tri[q],CN[q];r=next(r for r in range(3) if frozenset((b[r],b[(r+1)%3]))==ed);fine&=good([b[r],v,b[(r+2)%3]],[c[r],n,c[(r+2)%3]]) and good([v,b[(r+1)%3],b[(r+2)%3]],[n,c[(r+1)%3],c[(r+2)%3]])
        if not fine: V.pop();continue
        o2=sum(ER[q] for q in s);sv=[(q,drop(q)) for q in s];nw=[];g_=o2
        for (q,x),n in zip(sv,ns):
            b,c=x[0],x[1];r=next(r for r in range(3) if frozenset((b[r],b[(r+1)%3]))==ed);z1=add([b[r],v,b[(r+2)%3]],[c[r],n,c[(r+2)%3]]);z2=add([v,b[(r+1)%3],b[(r+2)%3]],[n,c[(r+1)%3],c[(r+2)%3]]);g_-=give([z1,z2],x[2]);nw+=[z1,z2]
        cand.append((g_/(1.8 if cr and len(s)==2 else 1),'edge',ed,p,ns,[q for q in s]));[drop(n) for n in nw]
        for q,x in sv: tri[q],CN[q],SM[q],ER[q]=x;link(q)
        V.pop()
    if not cand: return None
    c=max(cand,key=lambda x:x[0])
    if c[0]<=o*.03: return None
    V.append(c[2] if c[1]=='in' else c[3]);v=len(V)-1
    if c[1]=='in': s=drop(t);a,k_=s[0],s[1];nw=[add([a[k],a[(k+1)%3],v],[k_[k],k_[(k+1)%3],c[3]]) for k in range(3)];give(nw,s[2]);cost=1
    else:
        nw=[]
        for q,n in zip(c[5],c[4]): x=drop(q);b,k_=x[0],x[1];r=next(r for r in range(3) if frozenset((b[r],b[(r+1)%3]))==c[2]);z1=add([b[r],v,b[(r+2)%3]],[k_[r],n,k_[(r+2)%3]]);z2=add([v,b[(r+1)%3],b[(r+2)%3]],[n,k_[(r+1)%3],k_[(r+2)%3]]);give([z1,z2],x[2]);nw+=[z1,z2]
        cost=len(c[5]) if c[1]=='edge' and len(c[4])==2 and c[4][0]@c[4][1]<.9999 else 1
    relax(around(nw));return cost
def star():
    s={}
    for t,a in tri.items():
        for v in a: s.setdefault(v,[]).append(t)
    return s
def collapse(v,ts,do=False,lim=1e18):
    es=[e for e in around(ts) if v in e]
    if any(crease(e) for e in es): return None
    nb=[next(x for x in e if x!=v) for e in es];o=sum(ER[t] for t in ts);ids=np.concatenate([SM[t] for t in ts]);best=None
    for u_ in nb if not do else [do]:
        kp=[t for t in ts if u_ not in tri[t]];gone=[t for t in ts if u_ in tri[t]];un=cnr(gone[0],u_)
        if any(cnr(t,u_)@un<.9999 for t in gone): continue
        nt=[[u_ if x==v else x for x in tri[t]] for t in kp]
        if min(area(q) for q in nt)<1.5e-6: continue
        nn=[[un if x==v else CN[t][j] for j,x in enumerate(tri[t])] for t in kp]
        if not all(good(q,n) for q,n in zip(nt,nn)): continue
        sv=[(t,drop(t)) for t in ts];nw=[add(q,n) for q,n in zip(nt,nn)];c=give(nw,ids)-o;miss=len(ids)-sum(len(SM[t]) for t in nw)
        if do: return nw
        [drop(t) for t in nw]
        for t,x in sv: tri[t],CN[t],SM[t],ER[t]=x;link(t)
        if miss==0 and (best is None or c<best[0]): best=(c,u_)
    return best
count=lambda:len({(k,tuple(np.round(CN[t][j]*60).astype(int))) for t in tri for j,k in enumerate(tri[t])})
stat('before');relax(set(E));stat('edges turned');base=count();goal=base+EX
for rd,(ins,) in enumerate([(n,) for n in (160,140,120,100,90,80,70,60,50,40)]):
    k=0;bad=set()
    while k<ins:
        t=max((t for t in tri if t not in bad),key=lambda t:ER[t]);c=insert(t)
        if c is None: bad.add(t);continue
        k+=c
    s=star();q=sorted((c[0],v,c[1]) for v,ts in s.items() for c in [collapse(v,ts)] if c);locked=set();n=count();need=n-(goal if rd==9 else goal+20)
    for c,v,u_ in q:
        if need<=0: break
        ts=[t for t,a in tri.items() if v in a] if False else [t for t in s[v] if t in tri and v in tri[t]]
        if v in locked or len(ts)!=len(s[v]): continue
        ring={x for t in ts for x in tri[t]};nw=collapse(v,ts,do=u_)
        if nw: locked|=ring;need-=1;relax(around(nw))
    stat(f'round {rd+1}')
    if time.time()-T0>60 and rd<9: print('time limit reached');break
np.savez(S+'/out/bonnet32.npz',P=np.array([[V[k] for k in a] for a in tri.values()]),N=np.array([CN[t] for t in tri]),top=top,sp=sp,sn=sn,sy=sy,wt=wt)
# points placed on the outline: the neighbouring strip gets the same points, so no hairline gap can open
OP,ON,OG=[x for x in P[~top]],[x for x in N[~top]],list(G[~top]);edge_v={v for e,q in E.items() if len(q)==1 for v in e if v>=len(u)};st=0
for v in sorted(edge_v):
    p=np.array(V[v]).astype('f4').astype(float);C_=np.array(OP);hit=[]
    for k in range(3):
        a_,b_=C_[:,k],C_[:,(k+1)%3];d_=b_-a_;L2=np.maximum((d_**2).sum(1),1e-14);w_=((p-a_)*d_).sum(1)/L2;ds=np.linalg.norm(a_+w_[:,None]*d_-p,axis=1);hit+=[(i,k,w_[i]) for i in np.nonzero((ds<4e-6)&(w_>1e-3)&(w_<1-1e-3))[0]]
    for i,k,w_ in sorted(hit,reverse=True):
        q,n=OP[i].copy(),ON[i].copy();m=nz(n[k]*(1-w_)+n[(k+1)%3]*w_);q1,q2,n1,n2=q.copy(),q.copy(),n.copy(),n.copy();q1[(k+1)%3]=p;n1[(k+1)%3]=m;q2[k]=p;n2[k]=m;OP[i],ON[i]=q1,n1;OP.append(q2);ON.append(n2);OG.append(OG[i]);st+=1
print('outline points added',len(edge_v),'matched on the neighbouring strip',st)
NP,NN=np.array([[V[k] for k in a] for a in tri.values()]),np.array([CN[t] for t in tri]);Z[K+'|p']=np.concatenate([np.array(OP),NP]).astype('f4');Z[K+'|n']=np.concatenate([np.array(ON),NN]).astype('f4')
if K+'|g' in Z: Z[K+'|g']=np.concatenate([np.array(OG,bool),np.zeros(len(NP),bool)])
print('bonnet now faces',len(Z[K+'|p']),'points',pc(Z[K+'|p'],Z[K+'|n']));np.savez(f'{S}/out/{outn}.npz',**Z)
