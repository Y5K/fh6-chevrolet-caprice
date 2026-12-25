# Holden WN Caprice (SS) front bumper, modelled over the car's own joining edges. args: S
import bpy,sys,math,numpy as np
from mathutils import Vector;from mathutils.geometry import delaunay_2d_cdt
S=sys.argv[-1];pr=np.load(S+'/ss/probe.npz');D,TH,Y=pr['D'].copy(),pr['TH'],pr['Y'];Z0=1.2;nt,ny=D.shape
ss=lambda e0,e1,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-e0)/(e1-e0),0,1))
ok=~np.isnan(D)
yt,yb,te=pr['yt'].copy(),pr['yb'].copy(),pr['te'].copy()
def sm1(a,n):
    g=~np.isnan(a);b=np.interp(np.arange(len(a)),np.where(g)[0],a[g]);p=np.pad(b,n,mode='reflect',reflect_type='odd');k=np.hanning(2*n+1);return np.convolve(p,k/k.sum(),'valid')
LT=.915;yb[TH>LT]=np.nan;yb=sm1(yb,3);yt=sm1(yt,3);te=sm1(te,3)
# 1. plain skin: remove the old openings, plate recess and side crease, bridging each column with a smooth curve
def col(i,ya,yc):
    d=D[i];g=ok[i];f=lambda y:np.interp(y,Y[g],d[g]);h=.012;a,c=f(ya),f(yc);ma=np.clip((f(ya)-f(ya-h))/h,-.35,.35);mc=np.clip((f(yc+h)-f(yc))/h,-.35,.35);L=yc-ya;t=np.clip((Y-ya)/L,0,1);r=(2*t**3-3*t**2+1)*a+(t**3-2*t**2+t)*L*ma+(3*t**2-2*t**3)*c+(t**3-t**2)*L*mc
    e=np.where((Y>ya)&(Y<yc),r,np.interp(Y,Y[g],d[g]));return e
W=np.zeros_like(D)
for i,t in enumerate(TH):
    if not ok[i].any(): W[i]=np.nan;continue
    ys,ds=Y[ok[i]],D[i][ok[i]];base=np.interp(Y,ys,ds);n_=min(5,len(ys)-1);s1=(ds[-1]-ds[-1-n_])/(ys[-1]-ys[-1-n_]);s0=(ds[n_]-ds[0])/(ys[n_]-ys[0]);base=np.where(Y>ys[-1],ds[-1]+s1*np.clip(Y-ys[-1],0,.02),np.where(Y<ys[0],ds[0]+s0*np.clip(Y-ys[0],-.02,0),base))
    if t<.93:
        lo=max(yb[i]+.012,.088);c1=col(i,lo,.264);w=float(ss(.27,.35,t));c0=col(i,lo,.386) if t<.36 else c1;f=c0*(1-w)+c1*w;v=float(ss(.875,.925,t));base=f*(1-v)+base*v
    W[i]=base
last=np.where(~np.isnan(W[:,0]))[0][-1];W[last+1:]=W[last]
def blur(A,s,ax):
    n=int(3*s);k=np.exp(-.5*(np.arange(-n,n+1)/s)**2);k/=k.sum();return np.apply_along_axis(lambda v:np.convolve(np.pad(v,n,mode='reflect',reflect_type='odd'),k,'valid'),ax,A)
M=np.vstack([W[1:21][::-1],W]);A=blur(blur(M,5,0),2,1)[20:];Bz=blur(blur(M,2,0),1.2,1)[20:]
mid=(ss(.09,.11,Y)*(1-ss(.36,.385,Y)))[None]*(1-ss(.84,.92,TH))[:,None];W=A*mid+Bz*(1-mid)
def bil(t,y):
    a=np.clip((np.asarray(t)-TH[0])/(TH[1]-TH[0]),0,nt-1.001);b=np.clip((np.asarray(y)-Y[0])/(Y[1]-Y[0]),0,ny-1.001);i,j=a.astype(int),b.astype(int);u,v=a-i,b-j
    return W[i,j]*(1-u)*(1-v)+W[i+1,j]*u*(1-v)+W[i,j+1]*(1-u)*v+W[i+1,j+1]*u*v
for A_ in(1,):
    ya_=np.maximum(np.where(np.isnan(yb),.05,yb)+.012,.062);r1_=np.array([np.interp(a,Y,w) for a,w in zip(ya_,W)]);r2_=np.array([np.interp(a+.022,Y,w) for a,w in zip(ya_,W)]);sl_=np.clip((r2_-r1_)/.022,-.6,.6);sl_=sm1(sl_,9);m_=TH<LT
    for i in np.where(m_)[0]: k_=1-ss(ya_[i]-.012,ya_[i]+.012,Y);W[i]=W[i]*(1-k_)+(r1_[i]+sl_[i]*(Y-ya_[i]))*k_
# lower edge: drops to the outer lip between x .455 and .575, like the real bar
xa=np.array([float(np.interp(.08,Y,W[i]))*math.sin(t) for i,t in enumerate(TH)]);yb=np.where(TH<=LT,np.minimum(yb,.0756-.0372*ss(.455,.580,xa)),yb)
GT,GB,XT,SL,RC=.245,.120,.399,.28,.034 # lower opening: top, bottom, top half width, side slope, corner radius
xr=lambda y:XT+(np.asarray(y,float)-GT)*SL
CN=math.sqrt(1+SL*SL);yc_=GB+RC;xc_=float(xr(yc_))-RC*CN # centre of the rounded lower corner
LY=lambda x:.121+.027*(np.clip(x,.40,.86)-.445) # lip line, rising towards the wheel
def fold(x,y): # distance outside the ridge that starts below the headlight and becomes the opening's edge
    s=(x-xr(y))/CN;yk=yc_-(x-xc_)*SL
    return np.where(y>=yk,s,np.where(x>xc_,np.hypot(x-xc_,y-yc_)-RC,GB-y))
FH=.0125;TPL=.1888
def rad(t,y,full=True):
    t,y=np.asarray(t,float),np.asarray(y,float);r=bil(t,y)
    if not full: return r
    x=r*np.sin(t);u=fold(x,y);h=FH*np.clip((.380-y)/.20,0,1)**1.1*np.where(y<yc_,ss(.235,.365,x),1.)
    sw=.0022+.0068*np.clip((.380-y)/.135,0,1);w=np.clip((u+sw)/sw,0,1);r=r+h*np.where(u>=0,np.clip(1-u/.080,0,1)**2,.5*w+.5*w*w*(3-2*w))        # raised shoulder, highest at the ridge
    l=LY(x);r=r+.013*(1-ss(l-.0005,l+.0024,y))*ss(.43,.58,x)*(1-.35*ss(.0,.07,l-y))                           # stepped lower lip
    a,b=(t-TPL)*1.087+.008,y-.352+.008;p=np.minimum(np.maximum(a,b),0)+np.hypot(np.maximum(a,0),np.maximum(b,0))-.008
    return r-(.0016+.0022*(1-ss(.27,.345,y)))*(1-ss(-.0013,.0013,p))*(y>.2)                                     # number plate panel
def P(t,y,h=0.):
    r=rad(t,y)+h;return np.column_stack([r*np.sin(t),np.broadcast_to(y,np.shape(r)),Z0+r*np.cos(t)])
def th(x,y,full=True):
    x=np.asarray(x,float);t=np.arcsin(np.clip(x/1.05,-1,1))
    for _ in range(45): t=.25*t+.75*np.arcsin(np.clip(x/rad(t,y,full),-1,1))
    return t
def zs(x,y): # z of the plain skin
    t=th(np.abs(x),y,False);return Z0+rad(t,y,False)*np.cos(t)
def rnd(pts,r,n=7):
    o=[];m=len(pts);n=n if hasattr(n,'__len__') else [n]*m
    for i in range(m):
        a,b,c=np.array(pts[i-1],float),np.array(pts[i],float),np.array(pts[(i+1)%m],float);ri=r[i];u=(a-b)/np.linalg.norm(a-b);v=(c-b)/np.linalg.norm(c-b)
        if ri==0: o.append(b);continue
        an=math.acos(np.clip(u@v,-1,1));L=ri/math.tan(an/2);ce=b+(u+v)/np.linalg.norm(u+v)*ri/math.sin(an/2);p,q=b+u*L-ce,b+v*L-ce;a0=math.atan2(p[1],p[0]);da=(math.atan2(q[1],q[0])-a0+math.pi)%(2*math.pi)-math.pi
        o+=[ce+ri*np.array([math.cos(a0+da*k/n[i]),math.sin(a0+da*k/n[i])]) for k in range(n[i]+1)]
    return np.array(o)
def dens(p,s):
    o=[]
    for a,b in zip(p,np.roll(p,-1,0)): n=max(1,int(np.ceil(np.linalg.norm(b-a)/s)));o+=[a+(b-a)*k/n for k in range(n)]
    return np.array(o)
def ins(p,qs): # add points lying on the outline
    p=[np.array(v) for v in p]
    for q in qs:
        q=np.array(q,float);b=(9,0)
        for i in range(len(p)):
            a,c=p[i],p[(i+1)%len(p)];d=c-a;L=d@d;t=(q-a)@d/max(L,1e-15)
            if .02<t<.98: b=min(b,(np.linalg.norm(a+d*t-q),i))
        if b[0]<5e-4: p.insert(b[1]+1,q)
    return np.array(p)
def off(p,d): # outward offset of a counter-clockwise loop
    a=p-np.roll(p,1,0);b=np.roll(p,-1,0)-p;f=lambda v:np.column_stack([v[:,1],-v[:,0]])/np.maximum(np.linalg.norm(v,axis=1),1e-9)[:,None];n=f(a)+f(b);n/=np.linalg.norm(n,axis=1)[:,None];c=np.maximum((n*f(a)).sum(1),.5);d=np.asarray(d,float);return p+n*((d/c)[:,None] if d.ndim else d/c[:,None])
xb=float(xr(GB));GR=dens(rnd([(-xb,GB),(xb,GB),(XT,GT),(-XT,GT)],[RC,RC,0,0],[9,9,0,0]),.013)
GR=ins(GR,[(s*(XT+CN*k),GT) for s in(1,-1) for k in (-.0125,-.0102,-.0088,-.0072,-.0056,-.0040,-.0026,-.0013)])
GR=ins(GR,[(s*1.105*math.sin(TPL+k),GT) for s in(1,-1) for k in(-.0042,-.0017,-.0006,.0006,.0017,.0042)])
LO=.0005;f_=lambda x:float(LY(x))-LO;FA,FB,FC,FD=(.452,f_(.452)),(.7425,f_(.7425)),(.746,.2535),(.482,.2435)
FG=dens(rnd([FA,FB,FC,FD],[0,.0012,.011,0],[0,2,6,0]),.011);FG=ins(FG,[(.7425,f_(.7425)+LO+k) for k in(.0004,.0014,.0024,.0055)])
xAD=lambda y:FA[0]+(np.asarray(y)-FA[1])*(FD[0]-FA[0])/(FD[1]-FA[1]);dep=lambda x,y:(lambda w:.46*w*w/(w+.022))(np.maximum(np.asarray(x)-xAD(y),0)) # painted ramp
RR=.0028;RG=[0,.0002,.0008,.0016,.0022,RR,.0062,.0110];drop=lambda d,R=RR:R-math.sqrt(max(0,R*R-(R-min(d,R))**2))
def inside(p,o):
    a,b=o,np.roll(o,-1,0);x,y=p[:,0:1],p[:,1:2];c=((a[:,1]>y)!=(b[:,1]>y))&(x<(b[:,0]-a[:,0])*(y-a[:,1])/np.where(b[:,1]==a[:,1],1e-12,b[:,1]-a[:,1])+a[:,0]);return c.sum(1)%2==1
ff=np.clip(dep(FG[:,0],FG[:,1])/.007,0,1)*np.clip((np.linalg.norm(FG-FB,axis=1)-.003)/.006,0,1) # how much of an edge the fog opening has: none where the ramp meets the skin
# 2. skin points (angle, height)
r0=1.08;YC=np.linspace(.03,.39,73);TC=th(xr(YC),YC,False);C0=float(np.interp(.25,YC,TC));lean=lambda c,y:(np.interp(y,YC,TC)-C0)*(1-ss(.02,.125,abs(c-C0))) # columns lean with the ridge, so it stays a clean line
kx=float((th(np.array([xr(.25)+.01]),np.array([.25]),False)-th(np.array([xr(.25)]),np.array([.25]),False))[0]/.01)*CN
def rows(b,t,l): return np.concatenate([np.linspace(b,l-.007,6),l+np.array([-.0025,-.0005,.0004,.0014,.0024,.0055]),np.linspace(l+.014,.3435,24),.352+np.array([-.0036,-.0022,-.0011,0,.0011,.0022,.0038]),np.linspace(.3605,.3925,10),np.linspace(.3965 if t>.40 else .3945,t,max(3,int((t-.3965)/.0085)+2))])
cols=np.concatenate([np.linspace(0,TPL-.0095,20),TPL+np.array([-.0042,-.0027,-.0017,-.0011,-.0006,0,.0006,.0011,.0017,.0027,.0042]),np.linspace(TPL+.011,C0-.017,22),C0+kx*np.array([-.0125,-.0102,-.0088,-.0072,-.0056,-.0040,-.0026,-.0013,0,.0012,.0030,.0060,.0105]),np.linspace(C0+.0185,.62,24),[.6295],np.linspace(.629,1,36)[1:]])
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
xy=lambda q:np.column_stack([rad(q[:,0],q[:,1],False)*np.sin(q[:,0]),q[:,1]])
gx=xy(G);keep=~inside(gx,off(GR,.0150))&~inside(gx,off(FG,.0092));G=G[keep]
gx=xy(G);G=G[~((gx[:,0]>.735)&(gx[:,0]<.7605)&(np.abs(gx[:,1]-LY(gx[:,0]))<.0085))]
lx=np.array([(x,float(LY(x))+k) for x in(.7522,.7572) for k in(-.0070,-.0025,-.0005,.0004,.0014,.0024,.0055)]);G=np.vstack([G,np.column_stack([th(lx[:,0],lx[:,1],False),lx[:,1]])])
A2=[G];H2=[np.zeros(len(G))];E=[];n=len(G);ring={}
for nm,o in(('g',GR),('f',FG)):
    for ri,d in enumerate(RG if nm=='g' else RG[:-1]):
        d=d if ri<6 or nm=='g' else .0055
        q=off(o,d)
        if nm=='g': m=np.abs(o[:,1]-GT)<1e-6;q[m]=o[m]+d*np.column_stack([np.sign(o[m,0])*SL*np.clip((np.abs(o[m,0])-.36)/.02,0,1),np.ones(m.sum())])
        else: m=(o[:,0]>.7424)&(o[:,1]<.1355)&(o[:,1]>FB[1]+1e-6);q[m,1]=o[m,1]+.027*d
        if nm=='g':
            s=q[:,0]>=-1e-6;q=q[s];st=np.argmin(np.where(q[:,1]<.18,q[:,0],9));q=np.roll(q,-st,0);q[0,0]=0 if q[0,1]<.18 else q[0,0];q[-1,0]=0
        hv=np.full(len(q),-drop(d)) if nm=='g' else -drop(d)*ff
        if nm=='f' and d>0: iB=int(np.argmin(np.linalg.norm(FG-FB,axis=1)));q=np.insert(q,iB+1,[FB[0]+d,FB[1]+.027*d],0);hv=np.insert(hv,iB+1,0.)
        t=th(q[:,0],q[:,1],False);A2.append(np.column_stack([t,q[:,1]]));H2.append(hv);id_=np.arange(n,n+len(q));E+=list(zip(id_[:-1],id_[1:]))+([(id_[-1],id_[0])] if nm=='f' else []);ring[nm,ri]=id_;n+=len(q)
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
# 4. lower opening: body-colour wall from the ridge down to the seat of the chrome strip
ih=np.where(GR[:,0]>=-1e-6)[0];st=int(np.argmin(np.where(GR[ih,1]<.18,GR[ih,0],9)));ih=np.roll(ih,-st)
def ring_(d): q=off(GR,d)[ih].copy();q[0,0]=0;q[-1,0]=0;return q
g0=ring_(0.);side=~((g0[:,1]>GT-.0009)&(g0[:,0]<XT-.0015)) # side and bottom, not the top edge
sf=np.where(side,ss(.12,.345,g0[:,0]),0.);IN=np.where(side,.0032+.0045*sf,0.);DP=np.where(side,.0075+.0075*sf,.010)
full=lambda v:np.interp(np.arange(len(GR)),np.arange(len(GR)),np.array([dict(zip(ih,v)).get(i,0.) for i in range(len(GR))]))
IF=full(IN)
def row(k,dz): # k: share of the wall's inset (plus metres), dz: depth behind the plain skin
    d=IF*k[0]+k[1];q=off(GR,-d)[ih].copy();q[0,0]=0;q[-1,0]=0;m=side&(g0[:,1]>yc_+.004);l=g0[m]+np.outer(d[ih][m],[-1/CN,SL/CN]);l+=np.outer(np.minimum(GT-l[:,1],0),[SL,1.]);q[m]=l;q[:,1]=np.minimum(q[:,1],GT);return np.column_stack([q[:,0],q[:,1],zs(q[:,0],q[:,1])-dz])
e0=P(th(g0[:,0],g0[:,1],False),g0[:,1],-drop(0));iw=(off(GR,-.004)-GR)[ih]/.004
def join(k,A,B):
    q,t=strip(A,B);v=np.vstack([iw,iw])[t].mean(1);put(k,q,orient(q,t,np.column_stack([v,np.full(len(v),.6)])))
ws=[e0]+[row(k,DP*d) for k,d in(((.14,0),.34),((.36,0),.66),((.66,0),.89),((1,.0004),1))]
for A,B in zip(ws[:-1],ws[1:]): join('paint',A,B)
CW=.0148;b0=row((1,.0004),DP);b1=row((1,CW-.001),np.full(len(g0),.062));b0c=np.where(side[:,None],row((1,CW-.001),DP+.004),b0);join('plastic',b0c,b1)
# 5. grille: two blades, uprights and a dark panel behind them
def lay(o,h): t=th(o[:,0],o[:,1],False);r=rad(t,o[:,1],False)+h;return np.column_stack([r*np.sin(t),o[:,1],Z0+r*np.cos(t)])
def bar(x0,x1,yc,hh,d0,d1,n):
    x=np.linspace(x0,x1,n);cs=[(-hh*.55,d0),(hh*.55,d0),(hh,d0-.003),(hh,d1),(-hh,d1),(-hh,d0-.003)];R=[lay(np.column_stack([x,np.full(n,yc+c)]),d) for c,d in cs]
    for i in range(6): q,t=strip(R[i],R[(i+1)%6]);m=q[t].mean(1);ct=lay(np.column_stack([x,np.full(n,yc)]),(d0+d1)/2).mean(0);v=m-np.column_stack([m[:,0],np.full(len(m),ct[1]),m[:,2]]);v=v+rdir(m)*(1 if i==0 else -1 if i==3 else 0)*.2;put('plastic',q,orient(q,t,v))
yi0,yi1=GB+.0032+CW,GT;half=lambda y:float(xr(y))-.0212
for y in(yi0+(yi1-yi0)/3,yi0+(yi1-yi0)*2/3): bar(0,half(y)+.004,y,.0030,-.022,-.046,22)
for x in(0,.122,.247):
    w=.0026;y=np.linspace(yi0-.004,GT,5);cs=[(-w,-.027),(w,-.027),(w,-.046),(-w,-.046)];R=[lay(np.column_stack([np.full(5,x)+c,y]),d) if x+c>=0 else lay(np.column_stack([np.zeros(5),y]),d) for c,d in cs]
    for i,vd in((0,(0,0,1)),(1,(1,0,0)),(3,(-1,0,0))):
        if x==0 and i==3: continue
        q,t=strip(R[i],R[(i+1)%4]);put('plastic',q,orient(q,t,np.array(vd,float)))
x=np.linspace(0,.425,14);q,t=strip(lay(np.column_stack([x,np.full(14,GB-.006)]),-.062),lay(np.column_stack([x,np.full(14,GT+.006)]),-.062));put('plastic',q,orient(q,t,np.array([0,0,1.])))
# 6. chrome strip seated inside that wall, on the sides and bottom
pro=[(.0004,.0045),(.0008,-.0034),(.0024,-.0058),(.0070,-.0072),(.0118,-.0058),(.0140,-.0030),(CW,.0100)];L=[]
for d,h in pro: L.append(row((1,d),DP+h)[side])
for a,b in zip(L[:-1],L[1:]): q,t=strip(a,b);put('chrome',q,orient(q,t,np.array([0,0,1.])+0*q[t].mean(1)))
e=np.array([l[-1] for l in L]);put('chrome',e,orient(e,np.array([(0,i,i+1) for i in range(1,len(e)-1)]),np.array([0,1.,0])))
# 7. fog opening: painted edge, walls and ramp first, then the separate black cover sitting further in
n_=len(FG);iA=int(np.argmin(np.linalg.norm(FG-FA,axis=1)));iD=int(np.argmin(np.linalg.norm(FG-FD,axis=1)));AD=np.zeros(n_,bool);AD[iD:]=True;AD[iA]=True
xi=lambda y:.556+.016*(np.asarray(y)-.127)/.125 # inner edge of the cover
fl=lambda x:2.0305+(.740-np.asarray(x))*.22       # flat face of the cover
XR=.603
def zc(x,y): # surface of the cover: flat face, then a plain ramp up towards the middle of the car
    x=np.asarray(x,float);x0=xi(y);z0=zs(x0,y)-dep(x0,y)-.0045;k=np.clip((XR-x)/(XR-x0),0,1.02);return np.where(x>XR,fl(x),fl(XR)+(z0-fl(XR))*k)
cov=FG[:,0]>xi(FG[:,1]);zk=zs(FG[:,0],FG[:,1])
wd=np.where(cov,np.minimum(.0150,np.maximum(.0085,(zk-fl(FG[:,0]))*.75)),dep(FG[:,0],FG[:,1]));wi=np.where(AD,0,.0022*np.clip(wd/.012,0,1))
a=P(th(FG[:,0],FG[:,1],False),FG[:,1],-RR*ff);q=off(FG,-wi);b=np.column_stack([q[:,0],q[:,1],zs(q[:,0],q[:,1])-wd]);b[AD]=a[AD]
FP=np.column_stack([FG,np.arange(n_)]);cf=np.array([.62,.188,0]);q,t=strip(a,b,True);c=q[t].mean(1);v=cf-c;v[:,2]=.02;put('paint',q,orient(q,t,v))
def fillz(o,z,step,k,zf,vd=(0,0,1.),extra=None,hole=None): # fill a flat outline, heights from zf inside and z on the outline
    x,y=np.meshgrid(np.arange(o[:,0].min(),o[:,0].max(),step),np.arange(o[:,1].min(),o[:,1].max(),step));g=np.column_stack([x.ravel(),y.ravel()])
    if extra is not None: g=np.vstack([g,extra])
    g=g[inside(g,off(o,-min(step*.4,.003)))];p=np.vstack([o,g]);r=delaunay_2d_cdt([Vector(v) for v in p],[(i,(i+1)%len(o)) for i in range(len(o))],[],1,1e-7);v=np.array([[a.x,a.y] for a in r[0]]);s=[i[0] if i else -1 for i in r[3]];h=np.array([z[i] if 0<=i<len(o) else 0 for i in s]);fr=np.array([not(0<=i<len(o)) for i in s]);h[fr]=zf(v[fr,0],v[fr,1]);pp=np.column_stack([v,h]);t=np.array([f for f in r[2] if len(f)==3]);t=t if hole is None else t[~hole(pp[t].mean(1))];put(k,pp,orient(pp,t,np.array(vd)))
# ramp outline: painted floor from where it leaves the skin to the edge of the cover
bot=[i for i in range(iA,n_) if FG[i,1]<.15 and not cov[i]];topi=[i for i in range(n_) if FG[i,1]>.22 and not cov[i] and not AD[i]];ad=[i for i in range(iD,n_)]
bot=[i for i in bot if not AD[i]];ybt,ytp=float(b[bot[-1],1]),float(b[topi[0],1]);ye=np.linspace(ybt,ytp,10);xe=xi(ye)+.0012;end=np.column_stack([xe,ye]);ze=zs(xe,ye)-dep(xe,ye)
o=np.vstack([b[[iA]+bot][:,:2],end,b[topi][:,:2],b[ad][:,:2]]);z=np.concatenate([b[[iA]+bot][:,2],ze,b[topi][:,2],b[ad][:,2]]);fillz(o,z,.0105,'paint',lambda x,y:zs(x,y)-dep(x,y))
r2=np.column_stack([xe+.0006,ye,ze-.010]);r1=np.column_stack([xe,ye,ze]);q,t=strip(r1,r2);put('paint',q,orient(q,t,np.array([1.,0,.2])))
# the cover: own outline a hair inside the painted wall, rounded frame, flat face and ramp
wm=lambda x,y:np.minimum(.0150,np.maximum(.0085,(zs(x,y)-fl(x))*.75))
yB,yT=float(LY(.62))+.0022,.2475;cv=dens(rnd([(float(xi(.1285))+.0012,float(LY(.556))+.0020),(.7400,float(LY(.74))+.0020),(.7434,.2506),(float(xi(.2465))+.0012,float(FC[1]+(xi(.2465)-FC[0])*(FD[1]-FC[1])/(FD[0]-FC[0])-.0027))],[.006,.006,.010,.007],[4,4,5,4]),.012)
sd_=np.clip((cv[:,0]-xi(cv[:,1])-.0005)/.004,0,1) # 0 along the inner edge, 1 elsewhere
def cr(i,d,snap=False):
    q=off(cv,-i);x,y=q[:,0],q[:,1];top=zs(cv[:,0],cv[:,1])-np.where(sd_<1,dep(np.minimum(cv[:,0],xi(cv[:,1])),cv[:,1])*(1-sd_)+wm(cv[:,0],cv[:,1])*sd_,wm(cv[:,0],cv[:,1]))-.0012;z=zc(x,y) if snap else np.maximum(top-d,zc(x,y));return np.column_stack([x,y,z])
C_=[cr(0,.006),cr(.0002,.0014),cr(.0011,.0002),cr(.0034,0),cr(.0046,.0010),cr(.0050,.0030),cr(.0066,0,True)]
for A,B in zip(C_[:-1],C_[1:]):
    q,t=strip(A,B,True);i_=[A is c for c in C_].index(True);n2=(off(cv,-.003)-cv)/.003;v=np.vstack([n2,n2])[t].mean(1)*[-1,-.4,0,0,1,.2][i_];v=np.column_stack([v,np.full(len(v),[.3,1,1,1,.5,1][i_])]);put('plastic',q,orient(q,t,v))
ax=np.array([.22,0,1.]);ax/=np.linalg.norm(ax);LC=(.655,.1895);c=np.array([LC[0],LC[1],float(fl(LC[0]))]);ux=np.cross([0,1.,0],ax);uy=np.array([0,1.,0]);an=np.linspace(0,2*math.pi,41)[:-1];circ=lambda r,z:c+ax*z+r*(np.cos(an)[:,None]*ux+np.sin(an)[:,None]*uy)
inn=C_[-1];cy=np.linspace(inn[:,1].min()+.002,inn[:,1].max()-.002,9);ex=np.vstack([np.column_stack([np.full(9,XR+k),cy]) for k in(0,.0004)]);rh=.0415;hc=np.column_stack([LC[0]+rh*ux[0]*np.cos(an),LC[1]+rh*np.sin(an)]);fillz(inn[:,:2],inn[:,2],.030,'plastic',zc,extra=np.vstack([ex,hc]),hole=lambda c:np.hypot((c[:,0]-LC[0])/ux[0],c[:,1]-LC[1])<rh*.996)
def rev(k,prof,sg=1):
    for (r1,z1),(r2,z2) in zip(prof[:-1],prof[1:]):
        q,t=strip(circ(r1,z1),circ(r2,z2),True);m=q[t].mean(1);rd=m-c;rd-=np.outer(rd@ax,ax);rd/=np.maximum(np.linalg.norm(rd,axis=1),1e-9)[:,None];put(k,q,orient(q,t,sg*(rd*(z2-z1)+ax*(r1-r2))))
rev('chrome',[(.0468,.0002),(.0468,.0062),(.0460,.0082),(.0442,.0092),(.0418,.0090),(.0400,.0074),(.0392,.0052),(.0384,.0050),(.0352,.0026),(.0322,-.0022)])
rev('plastic',[(.0322,-.0022),(.0314,-.0030),(.0310,-.0120)])
rev('chrome',[(.0308,-.0110)]+[(r,-.0110-.022*(1-(r/.0308)**2)) for r in(.025,.018,.011)]);rev('plastic',[(.0112,-.0300),(.0112,-.0200),(.0085,-.0180),(.00005,-.0170)])
rev('lens',[(.0310,-.0088),(.0262,-.0066),(.0190,-.0046),(.0100,-.0034),(.00005,-.0030)])
# diamond ribs on the flat face
io=off(cv,-.0072);sp=.0125
for sgn in(1,-1):
    d=np.array([math.cos(.72),sgn*math.sin(.72)]);nr=np.array([-d[1],d[0]])
    for k in range(-14,15):
        o0=np.array([.671,.1895])+nr*(k*sp+(.004 if sgn>0 else 0));s=np.linspace(-.12,.12,481);p=o0+np.outer(s,d);g=inside(p,io)&(p[:,0]>XR+.004)&(np.hypot((p[:,0]-LC[0])*1.02,p[:,1]-LC[1])>.0476);e=np.diff(np.concatenate([[0],g.astype(int),[0]]))
        for a_,b_ in zip(np.where(e==1)[0],np.where(e==-1)[0]-1):
            if s[b_]-s[a_]<.004: continue
            A,B=p[a_],p[b_];f3=lambda v,h:np.array([v[0],v[1],float(fl(v[0]))+h]);h=.0011
            Q_=np.array([f3(A+nr*h,-.0001),f3(B+nr*h,-.0001),f3(A,.0013),f3(B,.0013),f3(A-nr*h,-.0001),f3(B-nr*h,-.0001)]);put('plastic',Q_,orient(Q_,np.array([(0,1,3),(0,3,2),(2,3,5),(2,5,4)]),np.array([0,0,1.])))
# parking sensors: thin round seams in the skin
for sx,sy in((.249,.318),(.680,.322)):
    a_=np.linspace(0,2*math.pi,17)[:-1];R_=[(lambda x,y:P(th(x,y),y,.00045))(sx+r*np.cos(a_),sy+r*np.sin(a_)) for r in(.0096,.0110)];q,t=strip(R_[0],R_[1],True);put('plastic',q,orient(q,t,rdir(q[t].mean(1))))
# 8. mirror, weld, save
res={}
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;KC={'paint':(.60,.52,.36,1),'plastic':(.03,.03,.03,1),'chrome':(.85,.85,.87,1),'lens':(.7,.8,.85,1)}
for k,v in sl.items():
    q=[];t=[];n=0
    for p,f in v:
        for s in(1,-1): q.append(p*[s,1,1]);t.append((f if s>0 else f[:,::-1])+n);n+=len(p)
    q,t=np.vstack(q),np.vstack(t);_,i,inv=np.unique(np.round(q*2e5).astype(int),axis=0,return_index=True,return_inverse=True);q=q[i];t=inv.reshape(-1)[t];ar=np.linalg.norm(np.cross(q[t[:,1]]-q[t[:,0]],q[t[:,2]]-q[t[:,0]]),axis=1);t=t[(ar>1e-10)&(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])];_,u=np.unique(np.sort(t,1),axis=0,return_index=True);t=t[np.sort(u)]
    if k=='lens':
        for s,n_ in((1,'lensR'),(-1,'lensL')): f=t[q[t].mean(1)[:,0]*s>0];w,j=np.unique(f,return_inverse=True);res[n_+'|q'],res[n_+'|F']=q[w],j.reshape(-1,3)
    else: res[k+'|q'],res[k+'|F']=q,t
    me=bpy.data.meshes.new('SS_'+k);me.from_pydata(np.column_stack([-q[:,0],-q[:,2],q[:,1]]).tolist(),[],t[:,::-1].tolist());me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));me.set_sharp_from_angle(angle=math.radians(30));ob=bpy.data.objects.new('SS_'+k,me);sc.collection.objects.link(ob);ob.color=KC[k];ma=bpy.data.materials.new('SS_'+k);ma.diffuse_color=KC[k];me.materials.append(ma);print(k,'tris',len(t),'points',len(q),'x',q[:,0].max().round(3),'y',q[:,1].min().round(3),q[:,1].max().round(3),'z',q[:,2].min().round(3),q[:,2].max().round(3))
np.savez(S+'/ss/ss_parts.npz',**res)
from mathutils.bvhtree import BVHTree
r_=np.load(S+'/out/rawslots.npz');bv=BVHTree.FromPolygons(r_['bumperF|paint|q'].tolist(),r_['bumperF|paint|F'].tolist())
for n_,e in(('top edge',tp),('bottom edge',bt),('wheel arch edge',arch)):
    d=np.array([bv.find_nearest(Vector(x))[3] for x in P(e[:,0],e[:,1])])*1000;print(n_,'distance from present bumper mm: median %.2f max %.2f'%(np.median(d),d.max()))
bpy.ops.wm.save_as_mainfile(filepath=S+'/ss/ss_bumper.blend')
