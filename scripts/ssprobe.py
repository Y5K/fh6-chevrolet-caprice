# outer skin of the present bumper as radius R(angle, height) around a vertical axis at z=1.2
import bpy,sys,math,numpy as np
from mathutils.bvhtree import BVHTree;from mathutils import Vector
S=sys.argv[-1];R=np.load(S+'/out/rawslots.npz');q,F=R['bumperF|paint|q'],R['bumperF|paint|F'];bv=BVHTree.FromPolygons(q.tolist(),F.tolist())
Z0=1.2;TH=np.linspace(0,1.12,449);Y=np.linspace(.03,.50,236);D=np.full((len(TH),len(Y)),np.nan);N=np.zeros(D.shape+(3,))
for i,t in enumerate(TH):
    d=Vector((-math.sin(t),0,-math.cos(t)))
    for j,y in enumerate(Y):
        o=Vector((0,y,Z0))-d*2;h=bv.ray_cast(o,d,1.95)
        if h[0] is not None: D[i,j]=2-h[3];N[i,j]=h[1]*(1 if h[1].dot(d)<0 else -1)
def hit(t,y): d=Vector((-math.sin(t),0,-math.cos(t)));return bv.ray_cast(Vector((0,y,Z0))-d*2,d,1.95)[0] is not None
def bis(f,a,b): # a hits, b misses
    for _ in range(14):
        m=(a+b)/2
        if f(m): a=m
        else: b=m
    return a
yt=np.full(len(TH),np.nan);yb=yt.copy();te=np.full(len(Y),np.nan);dy=Y[1]-Y[0]
for i,t in enumerate(TH):
    k=np.where(~np.isnan(D[i]))[0]
    if len(k): yt[i]=bis(lambda y:hit(t,y),Y[k[-1]],Y[k[-1]]+dy);yb[i]=bis(lambda y:hit(t,y),Y[k[0]],Y[k[0]]-dy)
for j,y in enumerate(Y):
    k=np.where(~np.isnan(D[:,j]))[0]
    if len(k): te[j]=bis(lambda t:hit(t,y),TH[k[-1]],TH[k[-1]]+TH[1])
np.savez(S+'/ss/probe.npz',D=D,N=N,TH=TH,Y=Y,yt=yt,yb=yb,te=te)
for i in range(0,449,28):
    k=np.where(~np.isnan(D[i]))[0]
    if len(k): r=D[i];print('th %.3f'%TH[i],'y',Y[k[0]].round(3),Y[k[-1]].round(3),'| x,z at y .06 .1 .15 .2 .25 .3 .4:',[(round(float(r[j]*math.sin(TH[i])),3),round(float(Z0+r[j]*math.cos(TH[i])),3)) if r[j]==r[j] else None for j in [np.abs(Y-v).argmin() for v in(.06,.1,.15,.2,.25,.3,.4)]])
# picture: shade by normal
sh=np.clip(N@np.array([.35,.5,.8]),0,1);sh[np.isnan(D)]=0;im=np.ones((236,449,4));im[...,:3]=sh.T[:,:,None];im=np.repeat(np.repeat(im,2,0),2,1);I=bpy.data.images.new('i',898,472);I.pixels.foreach_set(im.astype('f4').ravel());I.filepath_raw=S+'/ss/probe.png';I.file_format='PNG';I.save()
# open edges of the skin that touch the neighbours
e=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1);w=np.unique(np.round(q*1e5).astype(int),axis=0,return_inverse=True)[1].reshape(-1);e=np.sort(w[e],1);u,c=np.unique(e,axis=0,return_counts=True);print('open edges',(c==1).sum(),'of',len(u))
