import bpy,sys,numpy as np
a=sys.argv[sys.argv.index('--')+1:];S=a[0];sys.path.insert(0,S+'/scripts');from cull import comps;from mathutils import Vector
SC=2.563;D={}
o=bpy.data.objects['Object013.005'];me=o.data;me.calc_loop_triangles();n=len(me.vertices);v=np.zeros(n*3);me.vertices.foreach_get('co',v);W=np.array(o.matrix_world);v=v.reshape(-1,3)@W[:3,:3].T+W[:3,3]
v=np.column_stack([-v[:,0],v[:,2],-v[:,1]])*SC
t=np.zeros(len(me.loop_triangles)*3,int);me.loop_triangles.foreach_get('vertices',t);t=t.reshape(-1,3);mi=np.zeros(len(t),int);me.loop_triangles.foreach_get('material_index',mi)
_,w=np.unique(np.round(v/2e-5).astype(int),axis=0,return_inverse=True);w=w.reshape(-1);f0=np.zeros(w.max()+1,int);f0[w]=np.arange(n);T=w[t];Q=v[f0]
ok=(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2]);T=T[ok];mi=mi[ok];mats=[m.name for m in me.materials]
print('side x',Q[:,0].min(),Q[:,0].max())
for nm,s in(('F',Q[T].mean(1)[:,2]>0),('R',Q[T].mean(1)[:,2]<=0)):
    F=T[s];M=mi[s];c=comps(Q,F);p=Q[np.unique(F)];lo,hi=p.min(0),p.max(0);ctr=(lo+hi)/2;print('WHEEL',nm,'lo',lo.round(3),'hi',hi.round(3),'centre',ctr.round(4),'tris',len(F))
    R=[]
    for u in np.unique(c):
        k=c==u;q=Q[np.unique(F[k])]-ctr;r=np.hypot(q[:,1],q[:,2]);R.append((int(k.sum()),[mats[i] for i in np.unique(M[k])],'x %.3f %.3f r %.3f %.3f'%(q[:,0].min(),q[:,0].max(),r.min(),r.max())))
    for r in sorted(R,key=lambda r:-r[0])[:28]: print('  ',r)
    print('  parts',len(R));D[nm+'q']=Q-ctr;D[nm+'F']=F;D[nm+'m']=M;D[nm+'c']=ctr
np.savez(S+'/out/wheel_src.npz',mats=np.array(mats),**D)
