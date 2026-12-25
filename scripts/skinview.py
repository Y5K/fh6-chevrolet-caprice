# render one slot file's bumper skin close up. args: S npz tag
import bpy,sys,math,numpy as np
from mathutils import Vector
S,f,tag=sys.argv[-3:];Z=np.load(S+'/out/'+f);P,N=Z['bumperF|paint|0|p'],Z['bumperF|paint|0|n'];print('tris',len(P))
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;p=P.reshape(-1,3);n=N.reshape(-1,3);g=lambda a:np.column_stack([-a[:,0],-a[:,2],a[:,1]])
fn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);fl=(fn*N.mean(1)).sum(1).mean()<0
t=np.arange(len(p)).reshape(-1,3);G=g(p);A=np.cross(G[t[:,1]]-G[t[:,0]],G[t[:,2]]-G[t[:,0]]);t=t[:,::-1] if (A*g(n)[t].mean(1)).sum()<0 else t
me=bpy.data.meshes.new('b');me.from_pydata(G.tolist(),[],t.tolist());me.polygons.foreach_set('use_smooth',np.ones(len(t),bool));vi=np.zeros(len(me.loops),int);me.loops.foreach_get('vertex_index',vi);me.normals_split_custom_set(g(n)[vi].tolist());o=bpy.data.objects.new('b',me);sc.collection.objects.link(o);o.color=(.60,.52,.36,1)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.clip_start=.01;cam.data.lens=60
sc.render.engine='BLENDER_WORKBENCH';s=sc.display.shading;s.light='MATCAP';s.studio_light='metal_shiny.exr';s.color_type='OBJECT';sc.world=bpy.data.worlds.new('w');sc.view_settings.view_transform='Standard'
sc.render.resolution_x,sc.render.resolution_y=1400,800
for nm,c,d,r in(('a',(.42,.27,2.1),(.35,.3,1),1.0),('b',(.45,.13,2.1),(.3,.1,1),.45),('c',(.68,.15,1.95),(.45,.2,1),.6),('d',(.88,.28,1.7),(.9,.25,1),.9)):
    d=Vector((-d[0],-d[2],d[1])).normalized();cam.location=Vector((-c[0],-c[2],c[1]))+d*r;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();sc.render.filepath=f'{S}/ss/sk_{tag}_{nm}.png';bpy.ops.render.render(write_still=True)
