# room: far detail of the front chrome slimmed, a slice of the rear quarter moved to the body file. args S in out points
import bpy,sys,numpy as np
S,inn,outn,NP=sys.argv[-4:];NP=int(NP);Z={k:v for k,v in np.load(f'{S}/out/{inn}.npz').items()};nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
pc=lambda k:len(np.unique(np.round(np.column_stack([Z[k+'|p'].reshape(-1,3)*2e4,Z[k+'|n'].reshape(-1,3)*60])).astype(int),axis=0))
for l,src,n in((2,2,48),(3,2,26)):
    k=f'chrf|chrome|{src}';p=Z[k+'|p'].astype(float) if l==2 else P2;m0=Z[k+'|n'].astype(float).mean(1) if l==2 else M2
    if l==2: P2,M2=p.copy(),m0.copy()
    u,iv=np.unique(np.round(p.reshape(-1,3),4),axis=0,return_inverse=True);f=[t for t in iv.reshape(-1,3).tolist() if len(set(t))==3];me=bpy.data.meshes.new('c');me.from_pydata(u.tolist(),[],f);me.validate();ob=bpy.data.objects.new('c',me);bpy.context.scene.collection.objects.link(ob);md=ob.modifiers.new('d','DECIMATE');md.ratio=n/len(me.polygons);m=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()));m.calc_loop_triangles();v=np.array([c.co for c in m.vertices]);t=np.array([x.vertices for x in m.loop_triangles]);q=v[t];g=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);ok=np.linalg.norm(g,axis=1)>1e-9;q,t,g=q[ok],t[ok],g[ok]
    c0=p.mean(1);near=m0[np.array([((c0-c)**2).sum(1).argmin() for c in q.mean(1)])];fl=(g*near).sum(1)<0;g[fl]*=-1;vn=np.zeros_like(v);[np.add.at(vn,t[:,j],g) for j in range(3)];N=nz(vn)[t];q[fl]=q[fl][:,::-1];N[fl]=N[fl][:,::-1];b=pc(f'chrf|chrome|{l}');Z[f'chrf|chrome|{l}|p'],Z[f'chrf|chrome|{l}|n']=q.astype('f4'),N.astype('f4');print('front chrome level',l,'tris',len(q),'points',b,'->',pc(f'chrf|chrome|{l}'))
# an old seam beside the fuel door does not match on both sides: the old faces go back 0.4 mm under the new skin as backing
from mathutils import Vector;from mathutils.bvhtree import BVHTree
O=np.load(S+'/out/slots28.npz');cy,cz=.768,-1.6955;tr=lambda P:BVHTree.FromPolygons(P.reshape(-1,3).tolist(),np.arange(len(P)*3).reshape(-1,3).tolist());cut=lambda P:(P.mean(1)[:,0]>.5)&(np.hypot(P.mean(1)[:,1]-cy,P.mean(1)[:,2]-cz)<.4)
op,on=O['qrt|paint|0|p'].astype(float),O['qrt|paint|0|n'].astype(float);s=cut(op);op,on=op[s],on[s];nw=np.concatenate([Z[k+'|0|p'].astype(float) for k in('qrt|paint','body|paint','bumperR|paint')]);T1,T2=tr(op),tr(nw[cut(nw)]);hit=set();dd=Vector((-1,0,0))
for y in np.arange(cy-.17,cy+.17,.0008):
    for z in np.arange(cz-.17,cz+.17,.0016):
        if np.hypot(y-cy,z-cz)>.095:
            h=T1.ray_cast(Vector((1.2,y,z)),dd,.9)
            if h[0]:
                g=T2.ray_cast(Vector((1.2,y,z)),dd,.9)
                if not g[0] or h[0].x-g[0].x>.008: hit.add(h[2])
hit=sorted(hit);Z['qrt|paint|0|p']=np.concatenate([Z['qrt|paint|0|p'],(op[hit]-on[hit]*.0004).astype('f4')]);Z['qrt|paint|0|n']=np.concatenate([Z['qrt|paint|0|n'],on[hit].astype('f4')])
if 'qrt|paint|0|g' in Z: Z['qrt|paint|0|g']=np.concatenate([Z['qrt|paint|0|g'],np.zeros(len(hit),bool)])
print('moved back under the seam',len(hit),'faces')
a,b='qrt|paint|0','body|paint|0';c=Z[a+'|p'].mean(1)[:,2];o=np.argsort(-c)
for z in np.arange(-1.12,-1.5,-.02):
    s=c>z;P,N=Z[a+'|p'][s],Z[a+'|n'][s];n=len(np.unique(np.round(np.column_stack([P.reshape(-1,3)*2e4,N.reshape(-1,3)*60])).astype(int),axis=0)) if s.any() else 0
    if n>=NP: break
q0,b0=pc(a),pc(b);GF=Z[a+'|g'][s] if a+'|g' in Z else np.zeros(int(s.sum()),bool);print('moved gap faces',int(GF.sum()),'body already has gap faces',int(Z[b+'|g'].sum()) if b+'|g' in Z else None)
if b+'|g' in Z or a+'|g' in Z: Z[b+'|g']=np.concatenate([Z.get(b+'|g',np.zeros(len(Z[b+'|p']),bool)),GF])
for x in 'pn': Z[f'{b}|{x}']=np.concatenate([Z[f'{b}|{x}'],Z[f'{a}|{x}'][s]]);Z[f'{a}|{x}']=Z[f'{a}|{x}'][~s]
if a+'|g' in Z: Z[a+'|g']=Z[a+'|g'][~s]
print('moved in front of z',round(z,2),'tris',int(s.sum()),'points',n,'| quarter',q0,'->',pc(a),'body',b0,'->',pc(b));np.savez(f'{S}/out/{outn}.npz',**Z)
