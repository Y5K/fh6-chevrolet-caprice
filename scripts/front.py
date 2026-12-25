import bpy,sys,math,zipfile,numpy as np
from mathutils import Vector
S,tag,Zp,want=sys.argv[-4:];sys.path.insert(0,S+'/scripts');from fz import *
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;z=zipfile.ZipFile(Zp);t=f'{S}/ss/fr_{want}.modelbin'
for n in z.namelist():
    b=n.split('/')[-1][:-9]
    if not n.endswith('.modelbin') or b not in('bumperf_a','hood_a','fenders_a','grille_a','headlightl_a','headlightr_a','glasslhl_a','glassrhl_a'): continue
    open(t,'wb').write(z.read(n));M=Model(t)
    for m in M.meshes:
        if m.mat<0 or not m.lod&2 or m.count<=3: continue
        g=M.geo(m);k=M.mats[m.mat][0].lower();tr=g['tri'];tr=tr[g['pos'][tr].mean(1)[:,2]>.9]
        if not len(tr): continue
        u,i=np.unique(tr,return_inverse=True);p=g['pos'][u];N=g['n'][u];me=bpy.data.meshes.new(b);me.from_pydata(np.column_stack([-p[:,0],-p[:,2],p[:,1]]).tolist(),[],i.reshape(-1,3)[:,::-1].tolist());o=bpy.data.objects.new(b,me);sc.collection.objects.link(o)
        o.color=(.60,.52,.36,1) if 'carpaint' in k else (.85,.55,.08,1) if 'metal_smooth' in k or k.startswith('frame|hood') else (.85,.85,.87,1) if 'chrome' in k else (.12,.2,.26,1) if k.startswith('gl') else (.04,.04,.04,1)
        me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));vi=np.zeros(len(me.loops),int);me.loops.foreach_get('vertex_index',vi);N=np.column_stack([-N[:,0],-N[:,2],N[:,1]]);me.normals_split_custom_set((N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9))[vi].tolist())
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam
sc.render.engine='BLENDER_WORKBENCH';s=sc.display.shading;s.light='MATCAP';s.studio_light='metal_shiny.exr';s.color_type='OBJECT';s.show_backface_culling=True;sc.world=bpy.data.worlds.new('w');sc.view_settings.view_transform='Standard'
for nm,tg,d,o,rx,ry in(('orn',(0,.72,2.07),(.35,.2,1),.3,900,600),('all',(0,.42,2.1),(.4,.35,1),1.9,1400,800),('f',(0,.33,2.2),(0,.08,1),2.0,1400,520),('q',(.35,.3,2.1),(.75,.18,1),1.5,1200,640),('fog',(.66,.2,2.05),(.45,.1,1),.5,900,600),('c',(.33,.2,2.2),(.15,.1,1),.5,900,600)):
    if nm!=want: continue
    d=Vector((-d[0],-d[2],d[1])).normalized();cam.data.type='ORTHO';cam.data.ortho_scale=o;cam.location=Vector((-tg[0],-tg[2],tg[1]))+d*4;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();sc.render.resolution_x,sc.render.resolution_y=rx,ry;sc.render.filepath=f'{S}/ss/{tag}_{nm}.png';bpy.ops.render.render(write_still=True)
