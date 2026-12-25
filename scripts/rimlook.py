import bpy,sys,math,numpy as np
from mathutils import Vector
S=sys.argv[-1];bpy.ops.wm.open_mainfile(filepath=S+'/dl_rim/rim.blend',use_scripts=False,load_ui=False)
print('texts',[t.name for t in bpy.data.texts]);dg=bpy.context.evaluated_depsgraph_get();D={}
for o in bpy.data.objects:
    if o.type not in('MESH','CURVE','FONT','SURFACE'): print(o.name,o.type);continue
    e=o.evaluated_get(dg);me=e.to_mesh();me.calc_loop_triangles();v=np.array([(o.matrix_world@x.co)[:] for x in me.vertices])
    if not len(v): continue
    t=np.array([x.vertices[:] for x in me.loop_triangles]);D[o.name]=(v,t)
    print(o.name,o.type,'hide',o.hide_viewport,o.hide_render,'v',len(v),'tri',len(t),v.min(0).round(3),v.max(0).round(3),[m.name if m else None for m in o.data.materials],[(m.type,getattr(m,'levels',None),getattr(m,'render_levels',None),m.show_viewport) for m in o.modifiers])
sc=bpy.context.scene;c=max((k for k in D),key=lambda k:np.ptp(D[k][0],0).min());v=D[c][0];ce=(v.min(0)+v.max(0))/2;w=np.ptp(v,0);ax=int(w.argmin());print('main',c,ce,w,'axis',ax)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.clip_end=1e4;cam.data.clip_start=w.max()/500
sc.render.engine='BLENDER_WORKBENCH';s=sc.display.shading;s.light='MATCAP';s.color_type='SINGLE';s.single_color=(.7,.7,.7);sc.render.resolution_x=sc.render.resolution_y=750;sc.render.film_transparent=False;sc.render.use_compositing=False;sc.render.use_sequencer=False;sc.render.image_settings.file_format='PNG'
for i,sg in enumerate((1,-1)):
    d=np.zeros(3);d[ax]=sg;up=[0,0,0];o2=[a for a in range(3) if a!=ax];d[o2[0]]=.35;d[o2[1]]=.2;d=Vector(d).normalized();cam.location=Vector(ce)+d*float(w.max()*2.2);cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();sc.render.filepath=f'{S}/dl_rim/look{i}.png';bpy.ops.render.render(write_still=True)
