# wheel as the game will stretch it: args S zip tag
import bpy,sys,math,zipfile,numpy as np
S,Zp,tag=sys.argv[-3:];sys.path.insert(0,S+'/scripts');from fz import *;from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
C={'rim':(.72,.72,.74,1),'lug':(.95,.95,1,1),'valve_cap':(.9,.6,.1,1),'hub':(.55,.55,.57,1),'inner_rim':(.35,.35,.37,1)}
def add(p,t,n,c,off,up=0):
    me=bpy.data.meshes.new('m');me.from_pydata(np.column_stack([-p[:,0],-p[:,2]+off,p[:,1]+up]).tolist(),[],t[:,::-1].tolist());o=bpy.data.objects.new('o',me);sc.collection.objects.link(o);o.color=c;me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    if n is None: me.set_sharp_from_angle(angle=math.radians(35))
    else:
        vi=np.zeros(len(me.loops),int);me.loops.foreach_get('vertex_index',vi);N=np.column_stack([-n[:,0],-n[:,2],n[:,1]]);me.normals_split_custom_set((N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9))[vi].tolist())
D=np.load(S+'/out/wheel_src.npz');q=D['Fq']*(.2667/.241);q[:,0]+=.112*.2667/.241
for i,n in enumerate(D['mats']):
    if str(n) in('24','chrome','gold'): k=D['Fm']==i;u,j=np.unique(D['FF'][k],return_inverse=True);add(q[u],j.reshape(-1,3)[:,::-1],None,{'24':C['rim'],'chrome':C['lug'],'gold':C['valve_cap']}[str(n)],-.62)
z=zipfile.ZipFile(Zp);t=S+'/out/w_'+tag+'.modelbin';open(t,'wb').write(z.read(next(r for r in z.namelist() if r.endswith('_wheelLF.modelbin'))));M=Model(t);w1=(.2667/.1397-1)/1.3185;w0=(1-.24)/.9
for lod,off in((2,0),(4,.62)):
    for m in M.meshes:
        if m.mat<0 or not m.lod&lod: continue
        n=M.mats[m.mat][0]
        if n=='blur_lip' or m.count<=3: continue
        g=M.geo(m);loc=g['u']-m.vbs[0][3]//8 if g['u'].min()>=m.vbs[0][3]//8 and False else g['u'];mb=M.mb[m.mbuf][loc].astype(float);p=g['pos']+w0*mb[:,:3]+w1*mb[:,4:7];f=np.cross(p[g['tri'][:,1]]-p[g['tri'][:,0]],p[g['tri'][:,2]]-p[g['tri'][:,0]]);print('LOD',lod,n,'tri',len(g['tri']),'pts',len(p),'x %.3f..%.3f'%(p[:,0].min(),p[:,0].max()),'radius %.4f'%np.hypot(p[:,1],p[:,2]).max(),'stretch fits radius',bool(np.allclose(mb[:,5:7],g['pos'][:,1:]*1.3185,atol=.0015)),'normals ok %.3f'%((f*g['n'][g['tri']].mean(1)).sum(1)>=0).mean())
        add(p,g['tri'],g['n'],C[n],off)
def deep(M,names):
    o=np.zeros(9)
    for m in M.meshes:
        if m.mat>=0 and m.lod&2 and M.mats[m.mat][0] in names and m.count>3:
            g=M.geo(m);p=g['pos'][g['tri']].mean(1);r=np.hypot(p[:,1],p[:,2])*.2667/.1397
            for i in range(9):
                s=(r>=.03+i*.02)&(r<.05+i*.02)
                if s.any(): o[i]=max(o[i],p[s,0].max())
    return o.round(3)
print('LOD deepest point by radius .03-.21: original',deep(Model(S+'/wh/HOL_HSVGTS_14_wheelLF.modelbin'),('rim','rim2','lug','detail','detail2')),'new',deep(M,('rim','lug')))
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.lens=70;cam.data.clip_start=.01
sc.render.engine='BLENDER_WORKBENCH';s=sc.display.shading;s.light='MATCAP';s.studio_light='metal_shiny.exr';s.color_type='OBJECT';s.show_backface_culling=True;sc.render.resolution_x=1800;sc.render.resolution_y=600;sc.world=bpy.data.worlds.new('w');sc.view_settings.view_transform='Standard'
for nm,d in(('f',(1,0,.02)),('s',(1,-.55,.3))):
    d=Vector(d).normalized();cam.location=d*3.6;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();sc.render.filepath=f'{S}/out/{tag}_{nm}.png';bpy.ops.render.render(write_still=True)
