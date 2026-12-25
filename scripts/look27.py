# realistic test render of the front from a slots file. args: S slots view tag [night]
import bpy,sys,math,numpy as np
from mathutils import Vector
S,sl,view,tag=sys.argv[sys.argv.index('--')+1:][:4];night='night' in sys.argv
Z=np.load(f'{S}/out/{sl}.npz');bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES'
def mat(nm,c,met,ro,cc=0,em=0,tr=0):
    m=bpy.data.materials.new(nm);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=met;b.inputs['Roughness'].default_value=ro;b.inputs['Coat Weight'].default_value=cc
    if em: b.inputs['Emission Color'].default_value=(1,.4,.03,1) if nm=='am' else (.8,.92,1,1);b.inputs['Emission Strength'].default_value=em
    if tr:
        nt=m.node_tree;t=nt.nodes.new('ShaderNodeBsdfTransparent');g=nt.nodes.new('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=.02;x=nt.nodes.new('ShaderNodeMixShader');f=nt.nodes.new('ShaderNodeFresnel');f.inputs[0].default_value=1.4;nt.links.new(f.outputs[0],x.inputs[0]);nt.links.new(t.outputs[0],x.inputs[1]);nt.links.new(g.outputs[0],x.inputs[2]);nt.links.new(x.outputs[0],nt.nodes['Material Output'].inputs[0])
    return m
M={'paint':mat('p',(.02,.02,.025) if tag[0]=='k' else (.22,.27,.38),.35,.3,1),'chrome':mat('c',(.88,.88,.9),1,.05),'gold':mat('g',(.92,.58,.06),.7,.3),'plastic':mat('b',(.012,.012,.013),0,.45),'glass':mat('gl',(1,1,1),0,0,tr=1),'lamp':mat('l',(.9,.9,.9),0,.3,em=30 if night else 2),'bulb':mat('bu',(.9,.9,.9),0,.2,em=60 if night else 3),'amber':mat('am',(1,.35,.02),0,.2,em=1),'red':mat('r',(.5,0,0),0,.3),'clear':mat('cl',(.8,.8,.8),0,.1),'under':mat('u',(.02,.02,.02),0,.8)}
for k in [k[:-4] for k in Z.files if k.endswith('|0|p')]:
    P,N=Z[k+'|0|p'],Z[k+'|0|n'];s=P.mean(1)[:,2]>.9;P,N=P[s],N[s]
    if not len(P): continue
    q=P.reshape(-1,3);n=N.reshape(-1,3);me=bpy.data.meshes.new(k);t=np.arange(len(q)).reshape(-1,3)[:,::-1];me.from_pydata(np.column_stack([-q[:,0],-q[:,2],q[:,1]]).tolist(),[],t.tolist());o=bpy.data.objects.new(k,me);sc.collection.objects.link(o);me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));vi=np.zeros(len(me.loops),int);me.loops.foreach_get('vertex_index',vi);n=np.column_stack([-n[:,0],-n[:,2],n[:,1]]);me.normals_split_custom_set((n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9))[vi].tolist());kd=k.split('|')[1]
    # one-sided like the game: back faces are see-through
    if not getattr(M[kd],'_x',None) and 'bf' not in M[kd]:
        m=M[kd];m['bf']=1;nt=m.node_tree;out=nt.nodes['Material Output'];src=out.inputs[0].links[0].from_socket;ge=nt.nodes.new('ShaderNodeNewGeometry');tr=nt.nodes.new('ShaderNodeBsdfTransparent');mx=nt.nodes.new('ShaderNodeMixShader');nt.links.new(ge.outputs['Backfacing'],mx.inputs[0]);nt.links.new(src,mx.inputs[1]);nt.links.new(tr.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],out.inputs[0])
    me.materials.append(M[kd])
me=bpy.data.meshes.new('fl');me.from_pydata([(-30,-30,0),(30,-30,0),(30,30,0),(-30,30,0)],[],[(0,1,2,3)]);o=bpy.data.objects.new('fl',me);sc.collection.objects.link(o);me.materials.append(mat('f',(.25,.24,.23),0,.8))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;nt=w.node_tree;bg=nt.nodes['Background'];sx=nt.nodes.new('ShaderNodeSeparateXYZ');cr=nt.nodes.new('ShaderNodeValToRGB');mp=nt.nodes.new('ShaderNodeMapRange');mp.inputs[1].default_value=-1;mp.inputs[2].default_value=1;tc=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(tc.outputs['Generated'],sx.inputs[0]);nt.links.new(sx.outputs[2],mp.inputs[0]);nt.links.new(mp.outputs[0],cr.inputs[0]);nt.links.new(cr.outputs[0],bg.inputs[0]);e=cr.color_ramp.elements;e[0].color=(.08,.08,.08,1);e[1].color=(.25,.45,.85,1)
for p_,c_ in((.49,(.14,.13,.12,1)),(.51,(.35,.36,.36,1)),(.56,(.85,.88,.92,1)),(.7,(.50,.66,.92,1))): q_=e.new(p_);q_.color=c_
bg.inputs[1].default_value=.035 if night else 1
sun=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));sc.collection.objects.link(sun);sun.data.energy=.02 if night else 2.6;sun.data.angle=.03;sun.rotation_euler=Vector((-.45,.55,-.72)).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.clip_start=.02;sc.cycles.samples=28;sc.cycles.use_denoising=False;sc.cycles.max_bounces=6;sc.cycles.transparent_max_bounces=12;sc.view_settings.view_transform='Standard';sc.render.threads_mode='FIXED';sc.render.threads=5
V={'pic':((0,.52,2.2),(0,.14,1),4.2,62,1100,520),'grille':((0,.53,2.2),(0,.10,1),1.7,60,1200,520),'gq':((-.05,.53,2.2),(-.55,.30,1),1.6,60,1100,620),'user':((0,.60,2.1),(-.35,.62,1),2.6,60,1200,560),'lampL':((-.62,.56,2.0),(-.35,.22,1),1.3,75,900,560),'lampR':((.62,.56,2.0),(.35,.22,1),1.3,75,900,560),'corn':((.30,.565,2.19),(.25,.25,1),.42,60,800,560),'mid':((0,.455,2.26),(.12,.25,1),.42,60,800,480),'top':((0,.60,2.21),(.12,.25,1),.42,60,800,480),'both':((0,.52,2.1),(0,.22,1),3.0,58,1300,460)}
c,d,r,ln,rx,ry=V[view];d=Vector((-d[0],-d[2],d[1])).normalized();cam.data.lens=ln;cam.location=Vector((-c[0],-c[2],c[1]))+d*r;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();sc.render.resolution_x,sc.render.resolution_y=rx,ry;sc.render.filepath=f'{S}/ss/{tag}_{view}{"_n" if night else ""}.png';bpy.ops.render.render(write_still=True)
