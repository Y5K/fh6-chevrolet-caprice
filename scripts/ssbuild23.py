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
LED,GT,GB=.108,.238,.104 # lip step, grille top and bottom
def rad(t,y):
    t,y=np.asarray(t,float),np.asarray(y,float);r=bil(t,y);x=r*np.sin(t)
    r=r+.0095*(1-ss(-.0058,.0058,x-(.418+(y-.25)*.27)))*(1-ss(.375,.392,y))*ss(.085,.125,y)            # centre section stands forward of the shoulders
    r=r+.013*(1-ss(LED-.0005,LED+.0024,y))*ss(.44,.60,x)*(1-.35*ss(.0,.07,LED-y))                      # stepped lower lip
    p=np.maximum((t-.2097)*1.087,y-.368);r=r-.0034*(1-ss(-.0013,.0013,p))*(y>.2)                                # number plate panel
    return r
def P(t,y,h=0.):
    r=rad(t,y)+h;return np.column_stack([r*np.sin(t),np.broadcast_to(y,np.shape(r)),Z0+r*np.cos(t)])
def th(x,y):
    x=np.asarray(x,float);t=np.arcsin(np.clip(x/1.05,-1,1))
    for _ in range(25): t=np.arcsin(np.clip(x/rad(t,y),-1,1))
    return t
def rnd(pts,r,n=7):
    o=[];m=len(pts)
    for i in range(m):
        a,b,c=np.array(pts[i-1],float),np.array(pts[i],float),np.array(pts[(i+1)%m],float);ri=r[i];u=(a-b)/np.linalg.norm(a-b);v=(c-b)/np.linalg.norm(c-b);an=math.acos(np.clip(u@v,-1,1));L=ri/math.tan(an/2);ce=b+(u+v)/np.linalg.norm(u+v)*ri/math.sin(an/2);p,q=b+u*L-ce,b+v*L-ce;a0=math.atan2(p[1],p[0]);da=(math.atan2(q[1],q[0])-a0+math.pi)%(2*math.pi)-math.pi
        o+=[ce+ri*np.array([math.cos(a0+da*k/n),math.sin(a0+da*k/n)]) for k in range(n+1)]
    return np.array(o)
def dens(p,s):
    o=[]
    for a,b in zip(p,np.roll(p,-1,0)): n=max(1,int(np.ceil(np.linalg.norm(b-a)/s)));o+=[a+(b-a)*k/n for k in range(n)]
    return np.array(o)
def off(p,d): # outward offset of a counter-clockwise loop
    a=p-np.roll(p,1,0);b=np.roll(p,-1,0)-p;f=lambda v:np.column_stack([v[:,1],-v[:,0]])/np.maximum(np.linalg.norm(v,axis=1),1e-9)[:,None];n=f(a)+f(b);n/=np.linalg.norm(n,axis=1)[:,None];c=np.maximum((n*f(a)).sum(1),.5);return p+n*(d/c)[:,None]
GR=dens(rnd([(-.372,GB),(.372,GB),(.412,GT),(-.412,GT)],[.022,.022,.006,.006]),.012)
FG=dens(rnd([(.545,.126),(.752,.126),(.752,.250),(.572,.250)],[.016,.014,.014,.014]),.010)
FL=FG[::-1]*[-1,1]
RR=.0028;RG=[0,.0002,.0008,.0016,RR];drop=lambda d:RR-math.sqrt(max(0,RR*RR-(RR-d)**2))
def inside(p,o):
    a,b=o,np.roll(o,-1,0);x,y=p[:,0:1],p[:,1:2];c=((a[:,1]>y)!=(b[:,1]>y))&(x<(b[:,0]-a[:,0])*(y-a[:,1])/np.where(b[:,1]==a[:,1],1e-12,b[:,1]-a[:,1])+a[:,0]);return c.sum(1)%2==1
# 2. skin points (angle, height): regular grid, finer at the step and plate edges, plus rounded rims round each opening
YC=np.linspace(.03,.39,73);TC=th(.418+(YC-.25)*.27,YC);C0=float(np.interp(.25,YC,TC));lean=lambda c,y:(np.interp(y,YC,TC)-C0)*(1-ss(.02,.125,abs(c-C0))) # columns lean with the shoulder crease, so it stays a clean line
r0=1.08;rows=lambda b,t:np.concatenate([np.linspace(b,LED-.006,7),[LED-.0025,LED-.0005,LED+.0004,LED+.0014,LED+.0024,LED+.0055],np.linspace(LED+.013,.3625,27),[.3655,.3669,.3680,.3691,.3705,.3735,.3755,.3780,.3805,.3830,.3855,.3880,.3900,.3920] if t>.40 else [],np.linspace(.3965 if t>.40 else .3755,t,max(3,int((t-.3965)/.0085)+2))])
cols=np.concatenate([np.linspace(0,.2,21),[.2055,.2070,.2080,.2086,.2091,.2097,.2103,.2108,.2114,.2124,.2139],np.linspace(.220,C0-.0225,22),C0+np.array([-.017,-.0125,-.009,-.007,-.0055,-.0044,-.0033,-.0022,-.0011,0,.0011,.0022,.0033,.0044,.0055,.007,.009,.0125,.017]),np.linspace(C0+.0225,.62,25),[.6295],np.linspace(.629,1,36)[1:]])
pts=[];hs=[];sid=[]
for c in cols:
    t=np.full(60,c);
    y0=float(np.interp(min(c,LT),TH,yb));y1=float(np.interp(c,TH,yt));
    for _ in range(12):
        tt=lambda y:np.where(c<=.62,c+lean(c,y),.62+(c-.62)/.38*(np.interp(y,Y,te)-.62))
        y0=float(np.interp(np.minimum(tt(y0),LT),TH,yb));y1=float(np.interp(tt(y1),TH,yt))
    y=rows(y0,y1);t=tt(y);pts.append(np.column_stack([t,y]))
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
        t=th(q[:,0],q[:,1]);A2.append(np.column_stack([t,q[:,1]]));H2.append(np.full(len(q),-drop(d)));id_=np.arange(n,n+len(q));E+=list(zip(id_[:-1],id_[1:]))+([(id_[-1],id_[0])] if nm=='f' else []);ring[nm,ri]=id_;n+=len(q)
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
# 4. opening walls
gr=GR[GR[:,0]>=-1e-6];gr=np.roll(gr,-np.argmin(np.where(gr[:,1]<.18,gr[:,0],9)),0);gr[-1,0]=0;gr[0,0]=0
def lay(o,h): return P(th(o[:,0],o[:,1]),o[:,1],h)
cen=lambda o:np.array([0,.177,0]) if o is gr else np.array([.65,.187,0])
def wall(k,o,h0,h1,close,n=2):
    hs=[lay(o,h0+(h1-h0)*i/n) for i in range(n+1)]
    for a,b in zip(hs[:-1],hs[1:]):
        q,t=strip(a,b,close);c=q[t].mean(1);v=cen(o)-c;v[:,2]=0;put(k,q,orient(q,t,v))
wall('paint',gr,-RR,-.010,False,1);wall('plastic',gr,-.010,-.062,False)
dep=lambda x:.030+.062*(1-ss(.555,.745,x));fd=-dep(FG[:,0])
a=lay(FG,-RR);b=lay(FG,fd*.98-.002);q,t=strip(a,b,True);c=q[t].mean(1);v=cen(FG)-c;v[:,2]=0;put('plastic',q,orient(q,t,v))
def fill(o,hf,k,step):
    x,y=np.meshgrid(np.arange(o[:,0].min(),o[:,0].max(),step),np.arange(o[:,1].min(),o[:,1].max(),step));g=np.column_stack([x.ravel(),y.ravel()]);g=g[inside(g,off(o,-step*.4))];q=np.vstack([o,g]);r=delaunay_2d_cdt([Vector(v) for v in q],[(i,(i+1)%len(o)) for i in range(len(o))],[],1,1e-7);v=np.array([[a.x,a.y] for a in r[0]]);p=P(th(v[:,0],v[:,1]),v[:,1],hf(v[:,0]));t=np.array(r[2]);put(k,p,orient(p,t,rdir(p[t].mean(1))))
fill(FG,lambda x:-dep(x)*.98-.002,'plastic',.018)
# 5. grille: three blades, five uprights and a dark panel behind them
def bar(x0,x1,yc,hh,d0,d1,n):
    x=np.linspace(x0,x1,n);cs=[(-hh*.55,d0),(hh*.55,d0),(hh,d0-.003),(hh,d1),(-hh,d1),(-hh,d0-.003)];R=[lay(np.column_stack([x,np.full(n,yc+c)]),d) for c,d in cs]
    for i in range(6): q,t=strip(R[i],R[(i+1)%6]);m=q[t].mean(1);ct=lay(np.column_stack([x,np.full(n,yc)]),(d0+d1)/2).mean(0);v=m-np.column_stack([m[:,0],np.full(len(m),ct[1]),m[:,2]]);v=v+rdir(m)*(1 if i==0 else -1 if i==3 else 0)*.2;put('plastic',q,orient(q,t,v))
half=lambda y:.372+(y-GB)/(GT-GB)*.040
for y in(.142,.179,.216): bar(0,half(y)+.001,y,.0036,-.020,-.044,22)
for x in(0,.138,.276):
    w=.0032;y=np.linspace(GB,GT,5);cs=[(-w,-.026),(w,-.026),(w,-.044),(-w,-.044)];R=[lay(np.column_stack([np.full(5,x)+c,y]),d) if x+c>=0 else lay(np.column_stack([np.zeros(5),y]),d) for c,d in cs]
    for i,vd in((0,(0,0,1)),(1,(1,0,0)),(3,(-1,0,0))):
        if x==0 and i==3: continue
        q,t=strip(R[i],R[(i+1)%4]);put('plastic',q,orient(q,t,np.array(vd,float)))
x=np.linspace(0,.425,14);q,t=strip(lay(np.column_stack([x,np.full(14,GB-.006)]),-.062),lay(np.column_stack([x,np.full(14,GT+.006)]),-.062));put('plastic',q,orient(q,t,np.array([0,0,1.])))
# 6. chrome strip round the sides and bottom of the grille
i0=[i for i in range(len(gr)) if gr[i,1]<GT-.004 or gr[i,0]>.409];o=gr[[i for i in range(len(gr)) if not(gr[i,1]>GT-.002 and gr[i,0]<.404)]]
full=GR;sel=[int(np.argmin(np.linalg.norm(full-v,axis=1))) for v in o]
pro=[(.0006,-.006),(-.0002,.0006),(-.0022,.0024),(-.0055,.0032),(-.0088,.0024),(-.0112,.0002),(-.0122,-.010)]
L=[]
for d,h in pro:
    z=off(full,d)[sel];z[0,0]=0;u_=(z[-1]-z[-3])/np.linalg.norm(z[-1]-z[-3]);z=np.vstack([z,z[-1]+u_*.007]);l_=lay(z,h);l_[-1]=lay(z[-1:],min(h,-.006))[0];L.append(l_)
for a,b in zip(L[:-1],L[1:]):
    q,t=strip(a,b);put('chrome',q,orient(q,t,rdir(q[t].mean(1))))
e=np.array([l[-1] for l in L]);put('chrome',e,orient(e,np.array([(0,i,i+1) for i in range(1,len(e)-1)]),np.array([0,1.,0])))
# 7. fog lamps: housing, chrome ring, reflector and lens
c=lay(np.array([[.672,.187]]),-.047)[0];ax=np.array([.42,0,1.]);ax/=np.linalg.norm(ax);ux=np.cross([0,1.,0],ax);uy=np.array([0,1.,0]);an=np.linspace(0,2*math.pi,37)[:-1];circ=lambda r,z:c+ax*z+r*(np.cos(an)[:,None]*ux+np.sin(an)[:,None]*uy)
def rev(k,prof,sg=1):
    for (r1,z1),(r2,z2) in zip(prof[:-1],prof[1:]):
        q,t=strip(circ(r1,z1),circ(r2,z2),True);m=q[t].mean(1);rd=m-c;rd-=np.outer(rd@ax,ax);rd/=np.maximum(np.linalg.norm(rd,axis=1),1e-9)[:,None];nz=(r1-r2);nr=(z2-z1);v=np.where(True,sg,1)*(rd*nr+ax*nz);f=np.cross(q[t[:,1]]-q[t[:,0]],q[t[:,2]]-q[t[:,0]]);put(k,q,orient(q,t,v))
rev('plastic',[(.0505,-.055),(.0505,-.001),(.0490,.0005),(.0465,.0005)])
R1=[(.0425+.0045*math.cos(a),.0015+.0045*math.sin(a)) for a in np.linspace(-.35,math.pi+.35,9)];rev('chrome',R1)
rev('chrome',[(.0385,0)]+[(r,-.022*(1-(r/.0385)**2)) for r in(.031,.023,.015,.009)]);rev('plastic',[(.0095,-.022),(.0095,-.010),(.007,-.008),(.00005,-.0075)])
rev('lens',[(.0388,.0012),(.033,.0035),(.024,.0056),(.013,.0070),(.00005,.0076)])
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
