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
    r=r+0*(1-ss(-.0058,.0058,x-(.418+(y-.25)*.27)))*(1-ss(.375,.392,y))*ss(.085,.125,y)            # centre section stands forward of the shoulders
    r=r+.013*(1-ss(LED-.0005,LED+.0024,y))*ss(.44,.60,x)*(1-.35*ss(.0,.07,LED-y))                      # stepped lower lip
    p=np.maximum((t-.2097)*1.087,y-.368);r=r-.0034*(1-ss(-.0013,.0013,p))*(y>.2)                                # number plate panel
    return r
def P(t,y,h=0.):
    r=rad(t,y)+h;return np.column_stack([r*np.sin(t),np.broadcast_to(y,np.shape(r)),Z0+r*np.cos(t)])
def th(x,y):
    x=np.asarray(x,float);t=np.arcsin(np.clip(x/1.05,-1,1))
    for _ in range(25): t=np.arcsin(np.clip(x/rad(t,y),-1,1))
    return t
xs=[0,.1,.2,.3,.36,.40,.44,.48,.52,.56,.60,.64,.68,.72,.745,.77,.80,.82]
print('z of skin; rows y, cols x',xs)
for y in(.06,.09,.105,.12,.15,.19,.22,.25,.28,.31,.33,.345,.355,.365,.375,.385,.395,.405,.415,.425,.44):
    x=np.array(xs);yy=np.full(len(xs),y);t=th(x,yy);print(y,(Z0+rad(t,yy)*np.cos(t)).round(4).tolist())
