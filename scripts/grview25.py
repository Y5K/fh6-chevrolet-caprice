import bpy,sys,math,numpy as np
from mathutils import Vector
S=sys.argv[-1];sys.path.insert(0,S+'/scripts');from cull import load
R=load(S+'/out');bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
for k in R:
    if k.split('|')[0] not in('body','hood','bumperF','orn','orng') : continue
    q,F=R[k];F=F[q[F].mean(1)[:,2]>1.9];
    if not len(F): continue
    u,i=np.unique(F,return_inverse=True);p=q[u];kd=k.split('|')[1];me=bpy.data.meshes.new(k);me.from_pydata(np.column_stack([-p[:,0],-p[:,2],p[:,1]]).tolist(),[],i.reshape(-1,3).tolist());me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));me.set_sharp_from_angle(angle=math.radians(30));o=bpy.data.objects.new(k,me);sc.collection.objects.link(o);o.color={'paint':(.5,.55,.66,1),'chrome':(.85,.85,.87,1),'gold':(.85,.55,.08,1)}.get(kd,(.05,.05,.055,1))
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.clip_start=.01;cam.data.lens=60
sc.render.engine='BLENDER_WORKBENCH';s=sc.display.shading;s.light='MATCAP';s.studio_light='metal_shiny.exr';s.color_type='OBJECT';sc.world=bpy.data.worlds.new('w');sc.view_settings.view_transform='Standard';sc.render.resolution_x,sc.render.resolution_y=1300,700
for nm,c,d,r in(('g1',(0,.53,2.2),(0,.12,1),1.35),('g2',(-.12,.53,2.2),(-.5,.75,1),.95),('g3',(.25,.53,2.2),(.3,.25,1),.5)):
    d=Vector((-d[0],-d[2],d[1])).normalized();cam.location=Vector((-c[0],-c[2],c[1]))+d*r;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();sc.render.filepath=f'{S}/ss/{nm}.png';bpy.ops.render.render(write_still=True)
