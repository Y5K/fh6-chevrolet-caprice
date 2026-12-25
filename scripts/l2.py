import bpy,sys,numpy as np
S=sys.argv[-1];sys.path.insert(0,S+'/scripts');from cull import comps
np.set_printoptions(suppress=True,precision=3)
SC=2.563
for o in bpy.data.objects:
    if o.type!='MESH' or o.name.startswith('Object013'): continue
    me=o.data;me.calc_loop_triangles();n=len(me.vertices);v=np.zeros(n*3);me.vertices.foreach_get('co',v);W=np.array(o.matrix_world);v=v.reshape(-1,3)@W[:3,:3].T+W[:3,3];v=np.column_stack([-v[:,0],v[:,2],-v[:,1]])*SC
    t=np.zeros(len(me.loop_triangles)*3,int);me.loop_triangles.foreach_get('vertices',t);t=t.reshape(-1,3);_,w=np.unique(np.round(v/2e-5).astype(int),axis=0,return_inverse=True);w=w.reshape(-1);f0=np.zeros(w.max()+1,int);f0[w]=np.arange(n);T=w[t];Q=v[f0]
    f=np.cross(Q[T[:,1]]-Q[T[:,0]],Q[T[:,2]]-Q[T[:,0]]);c=Q[T].mean(1);k=(c[:,1]<.32)&(np.abs(c[:,0])<.75)
    if k.sum()>50: print('LOW',o.name,[m.name for m in me.materials],'faces',int(k.sum()),'lo',c[k].min(0),'hi',c[k].max(0),'flat area m2 %.2f'%(np.abs(f[k,1]).sum()/2))
    if o.name in('Chassis.001','Chassis.019','Chassis.020','Chassis.018'):
        cc=comps(Q,T)
        for u in np.unique(cc):
            p=Q[np.unique(T[cc==u])]
            if p[:,2].mean()>1 : print('LAMP',o.name,[m.name for m in me.materials],int((cc==u).sum()),p.min(0),p.max(0))
