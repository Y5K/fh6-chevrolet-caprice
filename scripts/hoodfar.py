# bonnet at medium distance made from the new clean bonnet, crease and outline kept. args S set tris
import bpy,sys,os,numpy as np
W,TH,TG=float(os.environ.get('W','.12')),float(os.environ.get('TH','7')),os.environ.get('TG','')
S,sl,NT=sys.argv[-3:];NT=int(NT);f0=f'{S}/out/{sl}.npz';Z={k:v for k,v in np.load(f0).items()};nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
P,N=Z['hood|paint|0|p'].astype(float),Z['hood|paint|0|n'].astype(float);pc=lambda p,n:len(np.unique(np.round(np.column_stack([p.reshape(-1,3)*2e4,n.reshape(-1,3)*60])).astype(int),axis=0))
# hidden faces under the bonnet are not needed at this distance
from mathutils import Vector;from mathutils.bvhtree import BVHTree;from mathutils.kdtree import KDTree
g_=nz(N.sum(1));T0=BVHTree.FromPolygons(P.reshape(-1,3).tolist(),np.arange(len(P)*3).reshape(-1,3).tolist());hid=np.array([n_[1]<.15 and T0.ray_cast(Vector(p_.mean(0))+Vector((0,.002,0)),Vector((0,1,0)),.5)[0] is not None for p_,n_ in zip(P,g_)]);print('bonnet hidden faces left out',int(hid.sum()),'of',len(P));P,N=P[~hid],N[~hid]
pt=P.reshape(-1,3);kd=KDTree(len(pt));[kd.insert(x,i) for i,x in enumerate(pt)];kd.balance();own=np.full(len(pt),-1)
for i,x in enumerate(pt):
    if own[i]<0:
        for _,j,_ in kd.find_range(x,1.5e-4):
            if own[j]<0: own[j]=i
P=pt[own].reshape(-1,3,3)
u,iv=np.unique(np.round(P.reshape(-1,3),5),axis=0,return_inverse=True);iv=iv.reshape(-1);fa=iv.reshape(-1,3);cn=N.reshape(-1,3);lo=np.ones(len(u))
mn=np.zeros_like(u);np.add.at(mn,iv,cn);mn=nz(mn);np.minimum.at(lo,iv,(mn[iv]*cn).sum(1));sharp=lo<np.cos(np.radians(3.5))
f=[t for t in fa.tolist() if len(set(t))==3];me=bpy.data.meshes.new('h');me.from_pydata(u.tolist(),[],f);me.validate();ob=bpy.data.objects.new('h',me);bpy.context.scene.collection.objects.link(ob);vg=ob.vertex_groups.new(name='k')
for i in range(len(u)): vg.add([i],float(W if sharp[i] else 1.),'REPLACE')
md=ob.modifiers.new('d','DECIMATE');md.ratio=NT/len(me.polygons);md.vertex_group='k';md.use_symmetry=True;md.symmetry_axis='X'
m=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()));m.calc_loop_triangles();v=np.array([c.co for c in m.vertices]);t=np.array([x.vertices for x in m.loop_triangles]);q=v[t];g=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);ok=np.linalg.norm(g,axis=1)>1e-9;q,t,g=q[ok],t[ok],nz(g[ok])
from mathutils import Vector;from mathutils.bvhtree import BVHTree
g0=nz(N.sum(1));up=g0[:,1]>.25;TT=[(np.nonzero(m_)[0],BVHTree.FromPolygons(P[m_].reshape(-1,3).tolist(),np.arange(int(m_.sum())*3).reshape(-1,3).tolist())) for m_ in(up,~up)];on=np.zeros_like(q);al=BVHTree.FromPolygons(P.reshape(-1,3).tolist(),np.arange(len(P)*3).reshape(-1,3).tolist())
for i,c in enumerate(q.mean(1)):
    k=al.find_nearest(Vector(c))[2]
    if abs(g0[k]@g[i])<.5: d_=((P.mean(1)-c)**2).sum(1);j_=np.argsort(d_)[:8];k=j_[np.abs(g0[j_]@g[i]).argmax()]
    if g0[k]@g[i]<0: q[i]=q[i][::-1];g[i]*=-1
    ix,T_=TT[0 if g[i][1]>.25 else 1]
    for a in range(3):
        d=c-q[i,a];w_=q[i,a]+d*min(.5,.012/np.linalg.norm(d));h=T_.find_nearest(Vector(w_));f_=ix[h[2]];A_,B_,C_=P[f_];v0,v1,v2=B_-A_,C_-A_,np.array(h[0])-A_;d00,d01,d11,d20,d21=v0@v0,v0@v1,v1@v1,v2@v0,v2@v1;dn=d00*d11-d01*d01;w1,w2=((d11*d20-d01*d21)/dn,(d00*d21-d01*d20)/dn) if abs(dn)>1e-20 else (1/3,1/3);m_=nz(np.clip([1-w1-w2,w1,w2],0,1)@N[f_]);on[i,a]=m_ if m_@g[i]>.6 else g[i]
# corners that meet with nearly the same direction share one
_,vi=np.unique(np.round(q.reshape(-1,3),5),axis=0,return_inverse=True);vi=vi.reshape(-1);O=on.reshape(-1,3)
for k in range(vi.max()+1):
    I=list(np.nonzero(vi==k)[0])
    while I:
        s_=[x for x in I if O[x]@O[I[0]]>np.cos(np.radians(TH))];O[s_]=nz(O[s_].sum(0));I=[x for x in I if x not in s_]
on=O.reshape(-1,3,3)
print('bonnet mid distance tris',len(Z['hood|paint|1|p']),'->',len(q),'points',pc(Z['hood|paint|1|p'],Z['hood|paint|1|n']),'->',pc(q,on));old={x:Z['hood|paint|1|'+x] for x in 'pn'}
for nm,(p,n) in {'midnew'+TG:(q,on)}.items(): Y=dict(Z);Y['hood|paint|0|p'],Y['hood|paint|0|n']=p,n;Y.pop('hood|paint|0|g',0);np.savez(f'{S}/out/{nm}.npz',**Y)
if TG: raise SystemExit
Z['hood|paint|1|p'],Z['hood|paint|1|n']=q.astype('f4'),on.astype('f4');Z.pop('hood|paint|1|g',0);np.savez(f'{S}/out/{sl}.npz',**Z)
