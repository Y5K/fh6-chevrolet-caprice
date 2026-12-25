# wheel from the finished zip, stretched as the game does it. args: S zip
import bpy,sys,math,zipfile,numpy as np
S,Zp=sys.argv[-2:];sys.path.insert(0,S+'/scripts');from fz import *;from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
C={'rim':(.30,.30,.31,1),'lug':(.06,.06,.065,1),'valve_cap':(.5,.5,.51,1),'hub':(.2,.2,.21,1),'inner_rim':(.1,.1,.11,1)}
t=S+'/out/w_25.modelbin';z=zipfile.ZipFile(Zp);open(t,'wb').write(z.read(next(r for r in z.namelist() if r.endswith('_wheelLF.modelbin'))));M=Model(t);w1=(.2667/.1397-1)/1.3185;w0=(1-.24)/.9
def add(p,t,n,c,off):
    me=bpy.data.meshes.new('m');me.from_pydata(np.column_stack([-p[:,0],-p[:,2]+off,p[:,1]]).tolist(),[],t[:,::-1].tolist());o=bpy.data.objects.new('o',me);sc.collection.objects.link(o);o.color=c;me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));vi=np.zeros(len(me.loops),int);me.loops.foreach_get('vertex_index',vi);N=np.column_stack([-n[:,0],-n[:,2],n[:,1]]);me.normals_split_custom_set((N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9))[vi].tolist())
for lod,off in((2,0),(4,3)):
    for m in M.meshes:
        if m.mat<0 or not m.lod&lod: continue
        n=M.mats[m.mat][0]
        if n=='blur_lip' or m.count<=3: continue
        g=M.geo(m);mb=M.mb[m.mbuf][g['u']].astype(float);p=g['pos']+w0*mb[:,:3]+w1*mb[:,4:7];f=np.cross(p[g['tri'][:,1]]-p[g['tri'][:,0]],p[g['tri'][:,2]]-p[g['tri'][:,0]]);print('LOD',lod,n,'tri',len(g['tri']),'pts',len(p),'x %.3f..%.3f'%(p[:,0].min(),p[:,0].max()),'radius %.4f'%np.hypot(p[:,1],p[:,2]).max(),'normals ok %.3f'%((f*g['n'][g['tri']].mean(1)).sum(1)>=0).mean());add(p,g['tri'],g['n'],C.get(n,(1,0,0,1)),off)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.clip_start=.01;cam.data.lens=70
sc.render.engine='BLENDER_WORKBENCH';s=sc.display.shading;s.light='MATCAP';s.studio_light='metal_shiny.exr';s.color_type='OBJECT';s.show_backface_culling=True;sc.world=bpy.data.worlds.new('w');sc.world.color=(.05,.05,.05);sc.display.render_aa='16';sc.render.resolution_x=sc.render.resolution_y=850
for nm,d,r,y in(('q',(1,.5,.12),1.25,0),('cap',(1,-.2,.1),.42,0),('far',(1,.2,.1),1.3,3)):
    d=Vector(d).normalized();cam.location=Vector((0,y,0))+d*r;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();sc.render.filepath=f'{S}/ss/rim_{nm}.png';bpy.ops.render.render(write_still=True)
