import bpy,sys,zipfile,os,tempfile,math
a=sys.argv[sys.argv.index('--')+1:];sys.path.insert(0,a[0]);from fz import *
from mathutils import Vector
zp,out,tag=a[1:4];bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
z=zipfile.ZipFile(zp);tmp=out+'/tmp.modelbin';bad=[];cols={}
def col(n,rel):
    n=n.lower()
    if 'carpaint' in n: return (.55,.6,.66,1)
    if 'gls_colored' in n and 'tail' in rel.lower(): return (.7,.02,.02,1)
    if n.startswith(('gls','glass')): return (.1,.25,.35,1)
    if 'chrome' in n: return (.9,.8,.5,1)
    if 'light' in n: return (1,1,.6,1)
    if 'interior/' in rel.lower(): return (.5,.2,.6,1)
    if 'plastic' in n: return (.05,.05,.05,1)
    return (.1,.7,.2,1)
for rel in z.namelist():
    if not rel.endswith('.modelbin') or '_race' in rel or '__SLOD' in rel or 'ProxyLOD' in rel or 'InteriorLOD' in rel or '/Wheels/' in rel or '/Brakes/' in rel: continue
    open(tmp,'wb').write(z.read(rel));M=Model(tmp)
    if not hasattr(M,'ib'): continue
    for m in M.meshes:
        I=M.ib[m.start:m.start+m.count]
        if len(I)!=m.count: bad.append((rel,m.name,'index range'));continue
        for v,sl,st,off in m.vbs:
            t=M.vb[v];r=(I.max()+m.base)+off//st
            if I.min()+m.base+off//st<0 or r>=len(t): bad.append((rel,m.name,m.l1,'vertex range',sl,int(r),len(t)))
        if m.mbuf>=0 and I.max()+m.base>=len(M.mb[m.mbuf]): bad.append((rel,m.name,'damage range'))
        if m.mat>=0 and m.lod&2 and np.abs(m.scale[:3]).max()>0:
            g=M.geo(m);nl=np.linalg.norm(g['n'],axis=1);p=g['pos'];t=g['tri'];f=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]);w=np.mean((f*g['n'][t].mean(1)).sum(1)>=0)
            if np.ptp(p,axis=0).max()<.001 and m.count==3: continue
            if w<.9 or abs(np.median(nl)-1)>.01: bad.append((rel,m.name,m.mat,'normals',round(float(w),2)))
            me=bpy.data.meshes.new('m');me.from_pydata(np.column_stack([-p[:,0],-p[:,2],p[:,1]]).tolist(),[],t[:,::-1].tolist());o=bpy.data.objects.new(rel.split('/')[-1][:-9]+'|'+M.mats[m.mat][0],me);sc.collection.objects.link(o);o.color=col(M.mats[m.mat][0],rel)
            me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));vi=np.zeros(len(me.loops),int);me.loops.foreach_get('vertex_index',vi);N=np.column_stack([-g['n'][:,0],-g['n'][:,2],g['n'][:,1]]);me.normals_split_custom_set((N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9))[vi].tolist())
os.remove(tmp);print('PROBLEMS',len(bad));[print('  ',b) for b in bad[:25]]
for x in(-.95,.95):
    for y in(-1.4507,1.4562): bpy.ops.mesh.primitive_cylinder_add(radius=.335,depth=.24,location=(x*.9,y,.1975),rotation=(0,math.pi/2,0),vertices=48);bpy.context.object.color=(.15,.15,.15,1)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.lens=50
sc.render.engine='BLENDER_WORKBENCH';s=sc.display.shading;s.color_type='OBJECT';s.light='STUDIO';s.show_cavity=True;s.show_backface_culling=True;sc.render.resolution_x=1000;sc.render.resolution_y=520;sc.world=bpy.data.worlds.new('w');sc.view_settings.view_transform='Standard'
for n,d in(('front',(-1,-1.35,.45)),('rear',(1,1.35,.45)),('side',(-1,0,.08))):
    v=Vector(d).normalized();cam.location=Vector((0,.1,.6))+v*8;cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();sc.render.filepath=f'{out}/{tag}_{n}.png';bpy.ops.render.render(write_still=True)

s.light='MATCAP';s.studio_light='metal_carpaint.exr';s.color_type='SINGLE';s.single_color=(.8,.8,.8);s.show_cavity=False
v=Vector((-1,1.0,.3)).normalized();cam.location=Vector((-.3,1.2,.7))+v*4;cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();sc.render.filepath=f'{out}/{tag}_shine.png';bpy.ops.render.render(write_still=True)
