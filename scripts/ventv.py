import bpy,sys,zipfile,math,numpy as np
S,Zp,side,lens=sys.argv[-4:];sys.path.insert(0,S+'/scripts');from fz import *;from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;z=zipfile.ZipFile(Zp);t=f'{S}/out/vv{side}{lens}.modelbin';sg=1 if side=='c' else -1
for r in z.namelist():
    b=r.split('/')[-1][:-9]
    if b not in('fenders_a','body_a','glassfenderssidemarkers_a','fenderssidemarkers_a','doorhandlelf_a') or '_race' in r: continue
    open(t,'wb').write(z.read(r));M=Model(t)
    for m in M.meshes:
        if m.mat<0 or not m.lod&2 or m.count<=3: continue
        g=M.geo(m);n=M.mats[m.mat][0];p=g['pos'];tr=g['tri'];c=p[tr].mean(1);k=(c[:,0]*sg>.7)&(c[:,1]>.45)&(c[:,1]<.9)&(c[:,2]>.6)&(c[:,2]<1.45)
        if 'side' in b and n!='chrome': print(b,n,'tris',len(tr),'near vents',int((np.abs(c[:,0])>.8).sum()),'finite',bool(np.isfinite(p).all() and np.isfinite(g['n']).all()),'collapsed',int((np.linalg.norm(np.cross(p[tr[:,1]]-p[tr[:,0]],p[tr[:,2]]-p[tr[:,0]]),axis=1)<1e-10).sum()))
        if 'clear' in n and lens=='0' or not k.any(): continue
        u,i=np.unique(tr[k],return_inverse=True);q=p[u];N=g['n'][u];f=i.reshape(-1,3)[:,::-1]
        me=bpy.data.meshes.new(n);me.from_pydata(np.column_stack([-q[:,0],-q[:,2],q[:,1]]).tolist(),[],f.tolist());o=bpy.data.objects.new(n,me);sc.collection.objects.link(o)
        o.color=(.62,.66,.75,1) if 'carPaint' in n else (.9,.8,.5,1) if 'hrome' in n else (.55,.6,.65,1) if 'clear' in n else (1,.45,0,1) if 'Custom' in n else (1,1,.7,1) if 'light' in n else (.06,.06,.06,1)
        me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));vi=np.zeros(len(me.loops),int);me.loops.foreach_get('vertex_index',vi);N=np.column_stack([-N[:,0],-N[:,2],N[:,1]]);me.normals_split_custom_set((N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9))[vi].tolist())
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.lens=60;cam.data.clip_start=.02
sc.render.engine='BLENDER_WORKBENCH';s=sc.display.shading;s.light='MATCAP';s.studio_light='metal_shiny.exr';s.color_type='OBJECT';s.show_backface_culling=True;sc.render.resolution_x=560;sc.render.resolution_y=370;sc.world=bpy.data.worlds.new('w');sc.view_settings.view_transform='Standard'
d=Vector((-sg,-.35,.25)).normalized();cam.location=Vector((-.88*sg,-1.02,.65))+d*.75;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();sc.render.filepath=f'{S}/out/{"p20" if lens=="1" else "n20"}_vent{side}.png';bpy.ops.render.render(write_still=True)
