import bpy,sys
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:];sys.path.insert(0,a[0]);from fz import *
root,out=a[1:3];bpy.ops.wm.open_mainfile(filepath=out+'/caprice.blend')
cap=[o for o in bpy.data.objects if o.type=='MESH']
def mk(n,p,t):
    me=bpy.data.meshes.new(n);me.from_pydata(np.column_stack([-p[:,0],-p[:,2],p[:,1]]).tolist(),[],t.tolist());o=bpy.data.objects.new(n,me);bpy.context.scene.collection.objects.link(o);return o
hs=[];ar={}
for rel in ext_files(root):
    M=Model(root+'/'+rel)
    for m in M.meshes:
        if m.l1==0 and m.mat>=0 and m.lod&2:
            g=M.geo(m);hs.append(mk(rel.split('/')[-1][:-9]+'|'+M.mats[m.mat][0],g['pos'],g['tri']));ar.setdefault(rel,[]).append(g['pos'])
P=np.concatenate([p for v in ar.values() for p in v]);print('HSV bounds',P.min(0).round(3),P.max(0).round(3))
def wheel(o):
    v=np.array([o.matrix_world@x.co for x in o.data.vertices]);r=[]
    for s in (v[:,1]<0,v[:,1]>0): q=v[s];r.append(((q.min(0)+q.max(0))/2,(q.max(0)-q.min(0))))
    return r
for n in ('Object013.001','Object013.005'): print('cap wheel',n,[(c.round(4).tolist(),d.round(4).tolist()) for c,d in wheel(bpy.data.objects[n])])
f=[p for k,v in ar.items() if 'fenders_a' in k or 'body_a' in k for p in v];q=np.concatenate(f)
for nm,z0 in (('front',1.17),('rear',-1.626)):
    s=q[(np.abs(q[:,0])>.85)&(np.abs(q[:,2]-z0)<.6)&(q[:,1]<.8)];d=np.hypot(s[:,1]-.33,s[:,2]-z0);k=s[d<np.percentile(d,8)];print('arch',nm,k.min(0).round(3),k.max(0).round(3))
np.savez(out+'/hsvpts.npz',P=P);bpy.ops.wm.save_as_mainfile(filepath=out+'/overlay.blend')
