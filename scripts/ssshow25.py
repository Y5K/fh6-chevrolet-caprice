import bpy,sys,math,numpy as np
from mathutils import Vector
S,tag=sys.argv[-2:];bpy.ops.wm.open_mainfile(filepath=S+'/ss/ss_bumper.blend');sc=bpy.context.scene;R=np.load(S+'/out/rawslots.npz')
def sgn(q,F):
    f=np.cross(q[F[:,1]]-q[F[:,0]],q[F[:,2]]-q[F[:,0]]);c=q[F].mean(1)-np.array([0,.4,1.]);return ((f*c).sum(1)>0).mean()
for k in R.files:
    if not k.endswith('|F') or k.startswith(('occ','body|plastic','bumperF')): continue
    q,F=R[k[:-1]+'q'],R[k];kd=k.split('|')[1];F=F[q[F].mean(1)[:,2]>.9]
    if not len(F): continue
    if kd=='glass': F=F[q[F].mean(1)[:,1]>.36]
    u,i=np.unique(F,return_inverse=True);p=q[u];me=bpy.data.meshes.new(k);me.from_pydata(np.column_stack([-p[:,0],-p[:,2],p[:,1]]).tolist(),[],i.reshape(-1,3)[:,::(1 if sgn(q,F)<.5 else -1)].tolist());me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));me.set_sharp_from_angle(angle=math.radians(35));o=bpy.data.objects.new(k,me);sc.collection.objects.link(o);o.color=(.60,.52,.36,1) if kd=='paint' else (.85,.85,.87,1) if kd=='chrome' else (.9,.6,.1,1) if kd=='gold' else (.12,.2,.26,1) if kd=='glass' else (.04,.04,.04,1)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam
sc.render.engine='BLENDER_WORKBENCH';s=sc.display.shading;s.light='MATCAP';s.studio_light='metal_shiny.exr';s.color_type='OBJECT';s.show_backface_culling=True;sc.world=bpy.data.worlds.new('w');sc.view_settings.view_transform='Standard'
for nm,tg,d,o,rx,ry in(('f',(0,.33,2.2),(0,.08,1),2.0,1400,520),('q',(.35,.3,2.1),(.75,.18,1),1.5,1200,640),('fog',(.66,.2,2.05),(.45,.1,1),.5,900,600),('c',(.33,.2,2.2),(.15,.1,1),.5,900,600),('n1',(.385,.215,2.2),(-.35,.15,1),.16,900,600),('n2',(.74,.135,2.0),(.35,.15,1),.12,900,600),('n4',(.655,.19,2.05),(.1,.05,1),.24,1000,640),('ph',(-.0,.27,2.2),(0,.045,1),1.77,1380,700),('n3',(.35,.13,2.2),(.1,.2,1),.16,900,600)):
    d=Vector((-d[0],-d[2],d[1])).normalized();cam.data.type='ORTHO';cam.data.ortho_scale=o;cam.location=Vector((-tg[0],-tg[2],tg[1]))+d*4;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();sc.render.resolution_x,sc.render.resolution_y=rx,ry;sc.render.filepath=f'{S}/ss/{tag}_{nm}.png';bpy.ops.render.render(write_still=True)
