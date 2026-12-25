pts=[];hs=[];sid=[]
for c in cols:
    t=np.full(60,c);
    y0=float(np.interp(min(c,LT),TH,yb));y1=float(np.interp(c,TH,yt));
    for _ in range(12):
        tt=lambda y:np.where(c<=.62,c+lean(c,y),.62+(c-.62)/.38*(np.interp(y,Y,te)-.62))
        y0=float(np.interp(np.minimum(tt(y0),LT),TH,yb));y1=float(np.interp(tt(y1),TH,yt))
    xl=float((bil(tt(.125),.125)*np.sin(tt(.125))));y=rows(y0,y1,float(LY(xl)));t=tt(y);pts.append(np.column_stack([t,y]))
n0=[len(p) for p in pts];G=np.vstack(pts);
edgeT=[];k=0
bot=[];top=[]
for n in n0: bot.append(G[k]);top.append(G[k+n-1]);k+=n
arch=pts[-1]
xy=lambda q:np.column_stack([rad(q[:,0],q[:,1])*np.sin(q[:,0]),q[:,1]])
gx=xy(G);keep=~inside(gx,off(GR,.0075))&~inside(gx,off(FG,.0075));G=G[keep]
A2=[G];H2=[np.zeros(len(G))];E=[];n=len(G);ring={}
for nm,o in(('g',GR),('f',FG)):
    for ri,d in enumerate(RG):
        q=off(o,d);
        if nm=='g':
            s=q[:,0]>=-1e-6;q=q[s];st=np.argmin(np.where(q[:,1]<.18,q[:,0],9));q=np.roll(q,-st,0);q[0,0]=0 if q[0,1]<.18 else q[0,0];q[-1,0]=0
        t=th(q[:,0],q[:,1]);A2.append(np.column_stack([t,q[:,1]]));H2.append(np.full(len(q),-drop(d)) if nm=='g' else -drop(d)*ff);id_=np.arange(n,n+len(q));E+=list(zip(id_[:-1],id_[1:]))+([(id_[-1],id_[0])] if nm=='f' else []);ring[nm,ri]=id_;n+=len(q)
Q,H=np.vstack(A2),np.concatenate(H2);cq=Q[:,0].copy()
fw=lambda c,y:np.where(c<=.62,c+lean(c,y),.62+(c-.62)/.38*(np.interp(y,Y,te)-.62))
for _ in range(60): cq=cq-.7*(fw(cq,Q[:,1])-Q[:,0])
print('unlean error',np.abs(fw(cq,Q[:,1])-Q[:,0]).max());out=delaunay_2d_cdt([Vector((a*r0,b)) for a,b in zip(cq,Q[:,1])],[(int(a),int(b)) for a,b in E],[],0,1e-7)
V=np.array([[v.x/r0,v.y] for v in out[0]]);V[:,0]=fw(V[:,0],V[:,1]);V=np.array([Q[o[0]] if o else v for o,v in zip(out[3],V)]);T=np.array([f for f in out[2] if len(f)==3]);src=[o[0] if o else -1 for o in out[3]];HV=np.array([H[s] if s>=0 else 0 for s in src])
ce=V[T].mean(1);cx=xy(ce);bt=np.array(bot);tp=np.array(top);loop=np.vstack([bt,arch[1:-1],tp[::-1]])
g=inside(ce,loop)&~inside(cx,off(GR,-1e-5))&~inside(cx,off(FG,-1e-5));T=T[g]
a=V[T];area=np.abs(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]));T=T[area>1e-9];p3=P(V[:,0],V[:,1],HV);p3[np.abs(V[:,0])<1e-7,0]=0
sl={k:[] for k in('paint','plastic','chrome','lens')}
def put(k,p,t): sl[k].append((np.asarray(p,float),np.asarray(t,int)))
def orient(p,t,v): # make faces look along v
    f=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]);s=(f*v).sum(1)<0;t=t.copy();t[s]=t[s][:,::-1];return t
def strip(a,b,close=False):
    n=len(a);m=n if close else n-1;i=np.arange(m);j=(i+1)%n;return np.vstack([a,b]),np.vstack([np.column_stack([i,j,j+n]),np.column_stack([i,j+n,i+n])])
rdir=lambda p:np.column_stack([p[:,0],np.zeros(len(p)),p[:,2]-Z0])
T=orient(p3,T,rdir(p3[T].mean(1)));put('paint',p3,T)
# 3. returned edges, so no gap shows behind the skin
for e,dy,dr,vd in((bt,.004,-.035,(0,-1,0)),(tp,-.004,-.014,(0,1,0)),(arch,0,-.022,None)):
    a=P(e[:,0],e[:,1]);b=P(e[:,0],e[:,1]+0,dr);b[:,1]+=dy;q,t=strip(a,b);put('paint',q,orient(q,t,np.array(vd) if vd else np.array([.5,0,-1.])))
