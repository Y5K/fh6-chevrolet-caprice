import bpy,sys,math,numpy as np
S=sys.argv[-1];sys.path.insert(0,S+'/scripts');from fz import *;from mathutils import Vector
D=np.load(S+'/out/wheel_src.npz');q,F,m,mats=D['Fq'],D['Ff'] if 'Ff' in D.files else D['FF'],D['Fm'],D['mats']
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
C={'24':(.7,.7,.72,1),'chrome':(.9,.9,.95,1),'gold':(.9,.6,.1,1),'Material__7207':(.35,.1,.1,1),'black__spec_':(.04,.04,.04,1)}
def add(p,t,c,off):
    me=bpy.data.meshes.new('m');u,i=np.unique(t,return_inverse=True);x=p[u];me.from_pydata(np.column_stack([-x[:,0],-x[:,2]+off,x[:,1]]).tolist(),[],i.reshape(-1,3)[:,::-1].tolist());o=bpy.data.objects.new('o',me);sc.collection.objects.link(o);o.color=c;me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));me.set_sharp_from_angle(angle=math.radians(35))
for i,n in enumerate(mats):
    k=m==i
    if k.any(): add(q,F[k],C[str(n)],0)
M=Model(S+'/wh/HOL_HSVGTS_14_wheelLF.modelbin');w1=(.2667/.1397-1)/1.3185;w0=(1-.24)/.9;ST=[]
for g_ in M.meshes[:10]:
    g=M.geo(g_);mb=M.mb[1][g['u']-3415 if g['u'].max()>=9519 else g['u']].astype(float);n=M.mats[g_.mat][0];p=g['pos']+w0*mb[:,:3]+w1*mb[:,4:7];ST.append((n,p,g['tri']));add(p-[.11,0,0],g['tri'],{'rim':(.3,.3,.3,1),'rim2':(.2,.2,.2,1),'lip':(.7,.2,.2,1),'hub':(.2,.5,.2,1),'inner_rim':(.2,.2,.7,1)}.get(n,(.8,.7,.2,1)),.75)
np.set_printoptions(suppress=True,precision=3,linewidth=250)
def prof(p,t,nm,sc=1):
    c=p[t].mean(1);r=np.hypot(c[:,1],c[:,2])*sc;print(nm);
    for a in np.arange(0,.28,.02):
        k=(r>=a)&(r<a+.02)
        if k.any(): print('   r %.2f'%a,'x min %.3f p10 %.3f p50 %.3f p90 %.3f max %.3f'%tuple(np.percentile(c[k,0]*sc,[0,10,50,90,100])),int(k.sum()))
k=m==list(mats).index('24');prof(q,F[k],'CAPRICE rim scaled to 20in (x from outer lip)'if 0 else 'CAPRICE rim, scaled to 20in, x relative to wheel centre',.2667/.241)
for n,p,t in ST: 
    if n in('rim','rim2','hub','inner_rim'): prof(p,t,'HSV '+n)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.lens=70
sc.render.engine='BLENDER_WORKBENCH';s=sc.display.shading;s.light='STUDIO';s.color_type='OBJECT';s.show_cavity=True;sc.render.resolution_x=1300;sc.render.resolution_y=650
for t,d in(('f',(1,0,0)),('s',(.75,-.45,.35)),('b',(-1,0.2,.1))):
    d=Vector(d).normalized();cam.location=Vector((0,.37,0))+d*3;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();sc.render.filepath=f'{S}/out/wheel_{t}.png';bpy.ops.render.render(write_still=True)
