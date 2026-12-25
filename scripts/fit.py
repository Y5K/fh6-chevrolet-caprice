import bpy,sys,bmesh
a=sys.argv[sys.argv.index('--')+1:];sys.path.insert(0,a[0]);from fz import *
from mathutils import Vector
out=a[2];bpy.ops.wm.open_mainfile(filepath=out+'/overlay.blend');SC=2.563
def bpts(o,k=1.0):
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5)
    p=[(o.matrix_world@v.co)*k for e in bm.edges if e.is_boundary for v in e.verts];bm.free();return np.array([[-q.x,q.z,-q.y] for q in p]) if p else np.zeros((0,3))
def circ(p,z0,y0,tag):
    p=p[(np.abs(p[:,0])>.78)&(np.hypot(p[:,2]-z0,p[:,1]-y0)<.55)&(p[:,1]>y0)]
    if len(p)<10: print(tag,'few',len(p));return
    rng=np.random.default_rng(0);best=(0,)
    for _ in range(4000):
        q=p[rng.choice(len(p),3,False)];A=np.column_stack([2*q[:,2],2*q[:,1],np.ones(3)])
        if abs(np.linalg.det(A))<1e-6: continue
        cz,cy,c=np.linalg.solve(A,(q[:,1:]**2).sum(1));r=np.sqrt(max(c+cz*cz+cy*cy,0))
        if not .3<r<.5: continue
        n=(np.abs(np.hypot(p[:,2]-cz,p[:,1]-cy)-r)<.006).sum()
        if n>best[0]: best=(n,round(cz,3),round(cy,3),round(r,3))
    print(tag,len(p),'inliers,cz,cy,r',best)
H=np.concatenate([bpts(o) for o in bpy.data.objects if o.name.split('|')[0] in('fenders_a','body_a','bumperf_a','bumperR_a') and 'aint' in o.name])
cp=[o for o in bpy.data.objects if o.type=='MESH' and '|' not in o.name]
C=np.concatenate([bpts(o,SC) for o in cp if o.name in('Chassis.006','bumper_f','Rear_Bumper001')])
circ(H,1.2,.33,'HSV front');circ(H,-1.68,.33,'HSV rear');circ(C,.6682*SC,.1313*SC,'CAP front');circ(C,-.5072*SC,.1313*SC,'CAP rear')
for n in ('Chassis.006','bumper_f','Rear_Bumper001','Chassis.002','Chassis.005','Chassis.012','Chassis.016','Chassis.004'):
    o=bpy.data.objects[n];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bm.faces.ensure_lookup_table()
    seen=set();R=[]
    for f in bm.faces:
        if f.index in seen: continue
        st=[f];seen.add(f.index);fs=[]
        while st:
            g=st.pop();fs.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen: seen.add(h.index);st.append(h)
        v=np.array([[-q.co.x,q.co.z,-q.co.y] for g in fs for q in g.verts])*SC;R.append((len(fs),v.min(0).round(2).tolist(),v.max(0).round(2).tolist()))
    R.sort(key=lambda r:-r[0]);print('ISLANDS',n,len(R),'nonmanifold boundary',sum(e.is_boundary for e in bm.edges))
    for r in R[:22]: print('   ',r)
    bm.free()
# side view: Caprice grey, HSV red wire-ish
sc=bpy.context.scene;SCm=__import__('mathutils').Matrix.Scale(SC,4)
for o in cp: o.matrix_world=SCm@o.matrix_world;o.color=(.35,.55,.9,1)
for o in bpy.data.objects:
    if '|' in o.name: o.color=(.9,.25,.15,1)
for c in list(bpy.data.objects):
    if c.type=='CAMERA': bpy.data.objects.remove(c)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=5.6
sc.render.engine='BLENDER_WORKBENCH';sc.display.shading.color_type='OBJECT';sc.display.shading.light='STUDIO';sc.render.resolution_x=1100;sc.render.resolution_y=420
for nm,sel in (('hsv',lambda n:'|' in n),('cap',lambda n:'|' not in n),('both',lambda n:True)):
    for o in bpy.data.objects:
        if o.type=='MESH': o.hide_render=not sel(o.name)
    cam.location=(10,0.05,.75);cam.rotation_euler=(Vector((-1,0,0))).to_track_quat('-Z','Y').to_euler();sc.render.filepath=f'{out}/side_{nm}.png';bpy.ops.render.render(write_still=True)
