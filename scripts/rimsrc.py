# free Camaro rim -> game wheel frame (x axle, 0 at the outside; y up). args: S
import bpy,sys,math,numpy as np
from mathutils import Vector
S=sys.argv[-1];bpy.ops.wm.open_mainfile(filepath=S+'/dl_rim/rim.blend',use_scripts=False,load_ui=False)
o=bpy.data.objects['rim and tyre'];me=o.data;me.calc_loop_triangles();v=np.array([(o.matrix_world@x.co)[:] for x in me.vertices]);t=np.array([x.vertices[:] for x in me.loop_triangles]);m=np.array([x.material_index for x in me.loop_triangles])
print('polys per material',np.bincount(m),[x.name for x in me.materials])
sys.path.insert(0,S+'/scripts');from cull import comps
_,w=np.unique(np.round(v,4),axis=0,return_inverse=True);w=w.reshape(-1);u=np.zeros((w.max()+1,3));u[w]=v
T=w[t];T=T;k=m!=0;F=T[k];M=m[k];g=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2]);F,M=F[g],M[g]
c=comps(u,F)
big=u[F[c==np.bincount(c).argmax()]].reshape(-1,3);print('biggest bounds',big.min(0).round(3),big.max(0).round(3))
for i in np.unique(c):
    p=u[F[c==i]].reshape(-1,3);r=np.hypot(p[:,0]-big[:,0].mean()*0-(big[:,0].min()+big[:,0].max())/2,p[:,2]-(big[:,2].min()+big[:,2].max())/2);print(i,(c==i).sum(),'mat',np.unique(M[c==i]),'mid',((p.min(0)+p.max(0))/2).round(2),'size',np.ptp(p,0).round(2),'r',r.min().round(2),r.max().round(2))
np.savez(S+'/dl_rim/src.npz',u=u,F=F,M=M,c=c)
for x in list(bpy.data.objects): bpy.data.objects.remove(x)
b=bpy.data.meshes.new('r');b.from_pydata(u.tolist(),[],F.tolist());b.polygons.foreach_set('use_smooth',np.ones(len(b.polygons),bool));b.set_sharp_from_angle(angle=math.radians(35));ob=bpy.data.objects.new('r',b);sc=bpy.context.scene;sc.collection.objects.link(ob)
ce=(big.min(0)+big.max(0))/2;R=np.ptp(big,0).max()/2
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.clip_end=1e4;cam.data.clip_start=.05
sc.render.engine='BLENDER_WORKBENCH';s=sc.display.shading;s.light='MATCAP';s.studio_light='metal_shiny.exr';s.color_type='SINGLE';s.single_color=(.35,.35,.36);s.show_backface_culling=False;sc.render.resolution_percentage=100;sc.render.resolution_x=sc.render.resolution_y=900;sc.render.use_compositing=False;sc.render.use_sequencer=False;sc.render.image_settings.file_format='PNG'
for i,d in enumerate(((.5,-1,.12),(0,-1,0))):
    d=Vector(d).normalized();cam.location=Vector(ce)+d*float(R*5.4);cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();sc.render.filepath=f'{S}/dl_rim/r{i}.png';bpy.ops.render.render(write_still=True)
