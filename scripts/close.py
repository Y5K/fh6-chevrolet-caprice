# close-up renders. args: scripts mode(raw|zip) source out tag
import bpy,sys,math,zipfile,os,numpy as np
a=sys.argv[sys.argv.index('--')+1:];sys.path.insert(0,a[0]);from mathutils import Vector
mode,srcf,out,tag=a[1:5];bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def add(p,t,n,c,name):
    me=bpy.data.meshes.new('m');me.from_pydata(np.column_stack([-p[:,0],-p[:,2],p[:,1]]).tolist(),[],t[:,::-1].tolist());o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);o.color=c;me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    if n is None: me.set_sharp_from_angle(angle=math.radians(40))
    else:
        vi=np.zeros(len(me.loops),int);me.loops.foreach_get('vertex_index',vi);N=np.column_stack([-n[:,0],-n[:,2],n[:,1]]);me.normals_split_custom_set((N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9))[vi].tolist())
K={'paint':(.62,.66,.75,1),'glass':(.1,.2,.28,1),'chrome':(.9,.8,.5,1),'gold':(.9,.6,.1,1),'plastic':(.06,.06,.06,1),'red':(.6,.02,.02,1),'lamp':(1,1,.7,1),'amber':(1,.45,0,1),'clear':(.55,.6,.65,1)}
if mode=='slots':
    Z=np.load(srcf)
    for k in [k[:-4] for k in Z.files if k.endswith('|0|p')]:
        p,n=Z[k+'|0|p'],Z[k+'|0|n'];g=Z[k+'|0|g'] if k+'|0|g' in Z.files else np.zeros(len(p),bool)
        for m_,c_ in((~g,K[k.split('|')[1]]),(g,(0,0,0,1))): # dark gap faces are drawn black
            if m_.any(): q=p[m_].reshape(-1,3);add(q,np.arange(len(q)).reshape(-1,3),n[m_].reshape(-1,3),c_,k)
elif mode=='raw':
    Z=np.load(srcf)
    for k in [k[:-2] for k in Z.files if k.endswith('|F')]: q,F=Z[k+'|q'],Z[k+'|F'];u,i=np.unique(F,return_inverse=True);add(q[u],i.reshape(-1,3)[:,::-1],None,K[k.split('|')[1]],k)
else:
    from fz import *
    z=zipfile.ZipFile(srcf);t=out+'/'+tag+'.modelbin'
    for r in z.namelist():
        if not r.endswith('.modelbin') or any(w in r for w in('_race','__SLOD','ProxyLOD','InteriorLOD','/Wheels/','/Brakes/')): continue
        open(t,'wb').write(z.read(r));M=Model(t)
        if not hasattr(M,'ib'): continue
        for m in M.meshes:
            if m.mat>=0 and m.lod&2 and m.count>3:
                g=M.geo(m);n=M.mats[m.mat][0].lower();c='paint' if 'carpaint' in n else 'gold' if 'metal_smooth' in n else 'chrome' if 'chrome' in n else 'red' if 'colored' in n else 'glass' if n.startswith('gl') else 'lamp' if 'light' in n else 'plastic';fb=r.split('/')[-1];c='gold' if n.startswith('frame|hoodbadge') else 'plastic' if fb in('fenderssidemarkers_a.modelbin','bumperRSideMarkers_a.modelbin') else ('amber' if 'custom' in n else 'clear' if 'clear' in n else c) if fb.startswith('glassfenderssidemarkers') else 'amber' if 'bulbs_a' in fb and 'colored' in n else c;add(g['pos'],g['tri'],g['n'],K[c],n)
    os.remove(t)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.lens=60;cam.data.clip_start=.02
sc.render.engine='BLENDER_WORKBENCH';s=sc.display.shading;s.light='MATCAP';s.studio_light='metal_shiny.exr';s.color_type='OBJECT';s.show_backface_culling=True;sc.render.resolution_x=800;sc.render.resolution_y=520;sc.world=bpy.data.worlds.new('w');sc.view_settings.view_transform='Standard'
PV=(('arch',(.85,.6,1.35),(1,.25,.55),2.6),('door',(.88,.55,.2),(1,.2,.35),3.2),('quarter',(.85,.7,-1.9),(1,.35,-.7),2.6),('nose',(.35,.55,2.2),(.45,.3,1),2.6),('tail',(0.1,.65,-2.6),(.25,.25,-1),2.8),('sill',(.88,.2,.1),(1,.12,.4),2.2))
QV=(('under',(0,.1,-.15),(0,-1,.02),7.6),('underf',(0,.15,1.2),(.45,-.55,.8),4.2),('underr',(0,.15,-1.6),(.45,-.55,-.8),4.2),('ventc',(.88,.65,1.02),(1,.25,.35),.75),('ventl',(-.88,.65,1.02),(-1,.25,.35),.75),('lampr',(.62,.69,2.25),(.5,.15,1),1.1),('lampl',(-.62,.69,2.25),(-.5,.15,1),1.1),('larch',(-.92,.72,-1.55),(-1,.2,0),1.2),('rarch',(.92,.72,-1.55),(1,.2,0),1.2),('ldoor',(-.9,.6,.2),(-1,.12,.4),2.2),('lquarter',(-.8,.75,-1.6),(-.8,.25,-.7),2.2),('headlight',(.72,.6,2.0),(.8,.3,1),1.5),('taillight',(.72,.7,-2.4),(.7,.2,-1),1.5),('grille',(0,.52,2.25),(.15,.15,1),1.7),('badge',(0,.75,-2.6),(.1,.15,-1),1.4),('mirror',(.93,.86,.55),(1,.2,.9),1.0),('handle',(.9,.75,-.1),(1,.2,.1),.8),('trim',(.75,1.0,-1.2),(1,.2,-.2),1.5),('exhaust',(.5,.22,-2.6),(.3,.15,-1),1.0),('vent',(.88,.65,1.03),(1,.15,.2),.8),('rhandle',(.9,.8,-1.1),(1,.2,-.1),.8),('lower',(0,.25,2.25),(.2,.1,1),1.5),('roof',(.6,1.2,-.3),(1,.6,0),1.7))
if tag[0] in 'pg': sc.render.resolution_x,sc.render.resolution_y=560,370;PV=QV
for nm,tg,d,r in PV:
    if len(a)>5 and nm not in a[5].split(','): continue
    d=Vector((-d[0],-d[2],d[1])).normalized();cam.location=Vector((-tg[0],-tg[2],tg[1]))+d*r;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();sc.render.filepath=f'{out}/{tag}_{nm}.png';bpy.ops.render.render(write_still=True)
