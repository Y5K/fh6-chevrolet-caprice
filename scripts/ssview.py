import bpy,sys,zipfile,math,numpy as np
S,mode=sys.argv[-2:];sys.path.insert(0,S+'/scripts');from fz import *;from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def add(p,t,c,nm):
    u,i=np.unique(t,return_inverse=True);p=p[u];me=bpy.data.meshes.new(nm);me.from_pydata(np.column_stack([-p[:,0],-p[:,2],p[:,1]]).tolist(),[],i.reshape(-1,3)[:,::-1].tolist());o=bpy.data.objects.new(nm,me);sc.collection.objects.link(o);o.color=c;me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));me.set_sharp_from_angle(angle=math.radians(35))
if mode=='cap':
    R=np.load(S+'/out/rawslots.npz')
    for k in R.files:
        if k.endswith('|F') and k!='occ|F' and not k.startswith('body|plastic'):
            q,F=R[k[:-1]+'q'],R[k];s=k.split('|')[0];kd=k.split('|')[1];F=F[q[F].mean(1)[:,2]>.9]
            if len(F): add(q,F,(.75,.3,.3,1) if k.startswith('bumperF|paint') else (.55,.6,.7,1) if kd=='paint' else (.9,.8,.5,1) if kd in('chrome','gold') else (.1,.25,.35,1) if kd=='glass' else (.05,.05,.05,1),k)
else:
    z=zipfile.ZipFile('D:/SteamLibrary/steamapps/common/ForzaHorizon6/media/Cars/HOL_HSVGTS_14.zip');t=S+'/ss/t.modelbin'
    for n in z.namelist():
        b=n.split('/')[-1][:-9]
        if b not in('bumperf_race','grille_a','hood_a','fenders_a','glasslhl_a','glassrhl_a','foglightl_a','foglightr_a'): continue
        open(t,'wb').write(z.read(n));M=Model(t)
        for m in M.meshes:
            if m.mat>=0 and m.lod&2: g=M.geo(m);add(g['pos'],g['tri'],(.75,.3,.3,1) if b=='bumperf_race' else (.1,.5,.2,1) if b=='grille_a' else (.55,.6,.7,1),b)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam
sc.render.engine='BLENDER_WORKBENCH';s=sc.display.shading;s.light='STUDIO';s.color_type='OBJECT';s.show_cavity=True;s.show_backface_culling=False;sc.world=bpy.data.worlds.new('w');sc.view_settings.view_transform='Standard'
for nm,tg,d,o,rx,ry in(('f',(0,.3,2.2),(0,0,1),2.0,1400,560),('q',(.3,.3,2.1),(.7,.15,1),1.7,1000,600),('s',(.9,.3,2.05),(1,0,0),.95,900,600)):
    d=Vector((-d[0],-d[2],d[1])).normalized();cam.data.type='ORTHO';cam.data.ortho_scale=o;cam.location=Vector((-tg[0],-tg[2],tg[1]))+d*4;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();sc.render.resolution_x,sc.render.resolution_y=rx,ry;sc.render.filepath=f'{S}/ss/{mode}_{nm}.png';bpy.ops.render.render(write_still=True)
