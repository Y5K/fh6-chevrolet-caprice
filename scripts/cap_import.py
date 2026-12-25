import bpy,sys
from mathutils import Vector
src,out=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath=src)
obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
def bb(o):
    p=[o.matrix_world@Vector(c) for c in o.bound_box]
    return [min(v[i] for v in p) for i in range(3)],[max(v[i] for v in p) for i in range(3)]
L=[9e9]*3;H=[-9e9]*3
print('OBJECTS',len(obs))
for o in sorted(obs,key=lambda o:-len(o.data.polygons)):
    a,b=bb(o)
    L=[min(x,y) for x,y in zip(L,a)];H=[max(x,y) for x,y in zip(H,b)]
    o.data.calc_loop_triangles()
    print('OBJ',o.name,len(o.data.loop_triangles),'uv' if o.data.uv_layers else 'nouv',[round(x,2) for x in a],[round(x,2) for x in b],[m.name for m in o.data.materials if m][:6])
print('BOUNDS',L,H,'SIZE',[h-l for l,h in zip(L,H)])
print('MATERIALS',[m.name for m in bpy.data.materials])
bpy.ops.wm.save_as_mainfile(filepath=out+'/caprice.blend')
sc=bpy.context.scene
c=Vector([(a+b)/2 for a,b in zip(L,H)]);r=max(h-l for l,h in zip(L,H))
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam
cam.data.clip_end=r*20;cam.data.clip_start=r/1000
sc.render.engine='BLENDER_WORKBENCH';sc.display.shading.color_type='MATERIAL';sc.display.shading.show_cavity=True
sc.render.resolution_x=1000;sc.render.resolution_y=600
for n,d in (('a',(1,-1.2,.55)),('b',(-1,1.2,.55))):
    v=Vector(d).normalized();cam.location=c+v*r*1.6;cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=f'{out}/caprice_{n}.png';bpy.ops.render.render(write_still=True)
