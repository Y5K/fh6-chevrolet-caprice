import sys,numpy as np;S=sys.argv[-1];sys.path.insert(0,S+'/scripts');from cull import *;from mathutils.bvhtree import BVHTree;from mathutils import Vector
np.set_printoptions(suppress=True,precision=3,linewidth=200)
Z=np.load(S+'/out/rawslots.npz')
for k in [k[:-2] for k in Z.files if k.endswith('|F')]:
    q,F=Z[k+'|q'],Z[k+'|F'];ct=q[F].mean(1);near=(ct[:,0]>.83)&(ct[:,1]>.6)&(ct[:,1]<.72)&(ct[:,2]>.8)&(ct[:,2]<1.24)
    if near.any():
        c=comps(q,F)
        for u in np.unique(c[near]):
            p=q[np.unique(F[c==u])]
            if (p.max(0)-p.min(0)).max()<.6 or k.endswith('paint'): print('VENT',k,int((c==u).sum()),'near',int((near&(c==u)).sum()),p.min(0),p.max(0))
for k in('headglassR|glass','headR|lamp','headR|chrome','tailR|lamp','tailR|red'):
    q,F=Z[k+'|q'],Z[k+'|F'];c=comps(q,F);u,n=np.unique(c,return_counts=True);print('COMP',k,len(u),[(int(m),q[np.unique(F[c==v])].min(0).round(3).tolist(),q[np.unique(F[c==v])].max(0).round(3).tolist()) for v,m in sorted(zip(u,n),key=lambda t:-t[1])[:12]])
q,F=Z['body|plastic|q'],Z['body|plastic|F'];ct=q[F].mean(1);o=Z['occ'];bv=BVHTree.FromPolygons(o.reshape(-1,3).tolist(),np.arange(len(o)*3).reshape(-1,3).tolist())
fn=np.cross(q[F[:,1]]-q[F[:,0]],q[F[:,2]]-q[F[:,0]]);fn/=np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-12)
D=[Vector(d).normalized() for d in((0,-1,0),(.5,-1,0),(-.5,-1,0),(0,-1,.6),(0,-1,-.6),(1,-.6,.4),(-1,-.6,.4),(1,-.6,-.4),(-1,-.6,-.4),(1,-.3,0),(-1,-.3,0))]
cand=np.where(ct[:,1]<.72)[0];v=np.zeros(len(F),bool)
for i in cand:
    for s in(1,-1):
        for d in D:
            if d.dot(Vector(fn[i]*s))>.05 and bv.ray_cast(Vector(ct[i]+fn[i]*s*.001),d,6)[0] is None: v[i]=True;break
        if v[i]: break
np.savez(S+'/out/under_vis.npz',v=v);c=comps(q,F);print('UNDER visible',int(v.sum()),'of',len(cand))
for u in np.unique(c[v]):
    k=c==u;p=q[np.unique(F[k])]
    if (v&k).sum()>30: print('  comp',int(k.sum()),'vis',int((v&k).sum()),p.min(0),p.max(0))
fb=BVHTree.FromPolygons(q[F].reshape(-1,3).tolist(),np.arange(len(F)*3).reshape(-1,3).tolist())
from fz import *
M=Model(S+'/hsv/Scene/Exterior/Chassis/undercarriage_a.modelbin')
for m in M.meshes:
    if m.mat>=0 and m.lod&2:
        g=M.geo(m);p=g['pos'];h=[fb.ray_cast(Vector((x[0],-1,x[2])),Vector((0,1,0)),3)[0] for x in p];d=np.array([a.y-x[1] if a else 9 for a,x in zip(h,p)]);print('DRIVE',M.mats[m.mat][0],'floor minus part: min %.3f median %.3f, behind floor %.0f%%'%(d.min(),np.median(d),100*(d<0).mean()))
import re
for f,w in(('Scene/Exterior/Platform/body_a','under|frame'),('Scene/Exterior/BumperR/bumperR_a','under|frame'),('Scene/_library/scene/HOL_HSVGTS_Alt_001/Scene/exterior/fenders/fenders_a','under|back'),('Scene/_library/scene/HOL_HSVGTS_Alt_001/Scene/exterior/fenders/glassfenderssidemarkers_a','.'),('Scene/_library/scene/HOL_HSVGTS_Alt_001/Scene/exterior/fenders/fenderssidemarkers_a','.'),('Scene/_library/scene/HOL_HSVGTS_Alt_001/Scene/exterior/primarylights/headlightrbulbs_a','.'),('Scene/_library/scene/HOL_HSVGTS_Alt_001/Scene/exterior/primarylights/headlightr_a','ML|colored|clear'),('Scene/_library/scene/Wheels/HOL_HSVGTS_14_wheelLF','rim|lip|hub')):
    M=Model(S+'/hsv/'+f+'.modelbin')
    for i,(n,x) in M.mats.items():
        if not re.search(w,n): continue
        fl=[(j,[round(a,3) for a in struct.unpack_from('<4f',x,j)]) for j in range(0,len(x)-15) if all(0<=a<=1 and (a==0 or a>1e-3) for a in struct.unpack_from('<4f',x,j)) and struct.unpack_from('<f',x,j+12)[0]==1 and any(struct.unpack_from('<3f',x,j))]
        g=next((M.geo(m) for m in M.meshes if m.mat==i and m.lod&2),None);m_=next((m for m in M.meshes if m.mat==i and m.lod&2),None);T=np.frombuffer(m_.tail[16:-32],'<f4').reshape(5,4);w0=g['uv'][:,0]*T[0][[1,3]]+T[0][[0,2]]
        print('MAT',f.split('/')[-1],n,len(x),re.findall(rb'([\w]+)\.materialbin',x),'colours',fl[:4],'uv0',w0.min(0),w0.max(0),'lods',[ (q.lod) for q in M.meshes if q.mat==i])
