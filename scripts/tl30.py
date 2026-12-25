# tail light seen through a clear red lens. args S slots|raw tag side
import bpy,sys,math,numpy as np;from mathutils import Vector
S,sl,tag,sd=sys.argv[-4:];raw=sl=='raw';sys.path.insert(0,S+'/scripts');Z=np.load(S+'/out/'+('rawslots27' if raw else sl)+'.npz');bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES'
def mat(nm,c,met,ro,tr=0):
    m=bpy.data.materials.new(nm);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=met;b.inputs['Roughness'].default_value=ro;o=nt.nodes['Material Output'];src=b.outputs[0]
    if tr: t=nt.nodes.new('ShaderNodeBsdfTransparent');t.inputs[0].default_value=(*c,1);g=nt.nodes.new('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=.03;x=nt.nodes.new('ShaderNodeMixShader');x.inputs[0].default_value=.10;nt.links.new(t.outputs[0],x.inputs[1]);nt.links.new(g.outputs[0],x.inputs[2]);src=x.outputs[0]
    if not raw: ge=nt.nodes.new('ShaderNodeNewGeometry');t2=nt.nodes.new('ShaderNodeBsdfTransparent');mx=nt.nodes.new('ShaderNodeMixShader');nt.links.new(ge.outputs['Backfacing'],mx.inputs[0]);nt.links.new(src,mx.inputs[1]);nt.links.new(t2.outputs[0],mx.inputs[2]);src=mx.outputs[0]
    nt.links.new(src,o.inputs[0]);return m
M={'paint':mat('p',(.3,.34,.42),.3,.3),'chrome':mat('c',(.88,.88,.9),1,.08),'gold':mat('g',(.9,.6,.1),.7,.3),'plastic':mat('b',(.012,.012,.013),0,.4),'glass':mat('gl',(.5,.5,.5),0,0,1),'lamp':mat('l',(.8,.8,.8),.2,.3),'red':mat('r',(.85,.03,.03),0,0,1),'clear':mat('cl',(.97,.98,1),0,0,1),'revw':mat('rw',(.8,.8,.8),0,.35),'under':mat('u',(.02,.02,.02),0,.8)}
for k in [k[:-2] for k in Z.files if k.endswith('|F') and not k.startswith('new27')] if raw else [k[:-4] for k in Z.files if k.endswith('|0|p')]:
    kd=k.split('|')[1]
    if kd not in M: continue
    P=(Z[k+'|q'][Z[k+'|F']] if raw else Z[k+'|0|p']).astype(float);s=P.mean(1)[:,2]<-1.2;P=P[s]
    if not len(P): continue
    q=P.reshape(-1,3);v=np.column_stack([-q[:,0],-q[:,2],q[:,1]]);me=bpy.data.meshes.new(k)
    if raw: u,iv=np.unique(np.round(v,5),axis=0,return_inverse=True);me.from_pydata(u.tolist(),[],[t for t in iv.reshape(-1,3).tolist() if len(set(t))==3]);me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));me.set_sharp_from_angle(angle=math.radians(35))
    else:
        me.from_pydata(v.tolist(),[],np.arange(len(q)).reshape(-1,3)[:,::-1].tolist());me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));n=Z[k+'|0|n'][s].reshape(-1,3);n=np.column_stack([-n[:,0],-n[:,2],n[:,1]]);vi=np.zeros(len(me.loops),int);me.loops.foreach_get('vertex_index',vi);me.normals_split_custom_set((n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9))[vi].tolist())
    if not raw and kd=='lamp' and k.startswith('tail'):
        import json;sys.path.insert(0,S+'/scripts');from ledmap30 import ledmap;uv=ledmap(Z[k+'|0|p'][s].astype(float).reshape(-1,3),np.arange(len(q)).reshape(-1,3),0);ul=me.uv_layers.new(name='led');vi2=np.zeros(len(me.loops),int);me.loops.foreach_get('vertex_index',vi2);w_=uv[vi2].copy();w_[:,1]=1-w_[:,1];ul.data.foreach_set('uv',w_.ravel())
    o=bpy.data.objects.new(k,me);sc.collection.objects.link(o);me.materials.append(M['revw' if k.startswith('rev') and kd=='lamp' else kd])
if 'on' in tag:
    for nm,cc,st in(('rw',(1,1,1,1),3.),('l',(1,1,1,1),1.6)):
        b_=bpy.data.materials[nm].node_tree.nodes['Principled BSDF'];b_.inputs['Emission Color'].default_value=cc;b_.inputs['Emission Strength'].default_value=st
    m_=bpy.data.materials['l'].node_tree;im=bpy.data.images.new('g',256,256,float_buffer=True);im.colorspace_settings.name='Non-Color';sys.path.insert(0,S+'/scripts');from bc4 import bc4;rd=open(S+'/ss/mask_circular_01_mas.bin','rb').read()[236:];r2=open(S+'/ss/radial_gradation_002.bin','rb').read()[212:];A_=bc4(rd,256,256)/255;B_=np.kron(bc4(r2,64,64)/255,np.ones((4,4)));v_=(A_*7+B_*.8)[::-1];px=np.ones((256,256,4),'f');px[:,:,:3]=v_[:,:,None];im.pixels.foreach_set(px.ravel());im.update();tx=m_.nodes.new('ShaderNodeTexImage');tx.image=im;b_=m_.nodes['Principled BSDF'];m_.links.new(tx.outputs[0],b_.inputs['Emission Strength'])
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;nt=w.node_tree;sx=nt.nodes.new('ShaderNodeSeparateXYZ');cr=nt.nodes.new('ShaderNodeValToRGB');tc=nt.nodes.new('ShaderNodeTexCoord');mp=nt.nodes.new('ShaderNodeMapRange');mp.inputs[1].default_value=-1;nt.links.new(tc.outputs['Generated'],sx.inputs[0]);nt.links.new(sx.outputs[2],mp.inputs[0]);nt.links.new(mp.outputs[0],cr.inputs[0]);nt.links.new(cr.outputs[0],nt.nodes['Background'].inputs[0]);e=cr.color_ramp.elements;e[0].color=(.1,.1,.1,1);e[1].color=(.3,.5,.9,1)
for p_,c_ in((.49,(.16,.15,.13,1)),(.52,(.7,.72,.7,1)),(.62,(.9,.93,.97,1))): q_=e.new(p_);q_.color=c_
su=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));sc.collection.objects.link(su);su.data.energy=2.5;x=1 if sd=='R' else -1
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.lens=85;cam.data.clip_start=.02;c=np.array([x*.70,.78,-2.30]);d=np.array([x*1.,.12,-.55]) if 'b' not in tag[-1] else np.array([x*.45,.12,-1.]);d/=np.linalg.norm(d);p=c+d*1.15;cam.location=(-p[0],-p[2],p[1]);cam.rotation_euler=(-Vector((-d[0],-d[2],d[1]))).to_track_quat('-Z','Y').to_euler();su.rotation_euler=(Vector((d[0]*.6-.2,d[2]*.6,-.9))).to_track_quat('-Z','Y').to_euler()
if 'day' in tag:
    # daylight as in the game screenshot: sun high from behind the car, seen from behind and above
    p=np.array([x*.16,1.95,-6.6]);d=nz_=(p-c)/np.linalg.norm(p-c);cam.location=(-p[0],-p[2],p[1]);cam.rotation_euler=(-Vector((-d[0],-d[2],d[1]))).to_track_quat('-Z','Y').to_euler();cam.data.lens=360;l=np.array([-.25,.72,-.65]);su.data.energy=4.2;su.rotation_euler=(Vector((-l[0],-l[2],l[1]))).to_track_quat('Z','Y').to_euler();[setattr(n_.inputs['Strength'],'default_value',.55) for n_ in w.node_tree.nodes if n_.type=='BACKGROUND'];bpy.data.materials['l'].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=0;bpy.data.materials['c'].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.15
if 'on' in tag: su.data.energy=.12;[setattr(n_.inputs['Strength'],'default_value',.10) for n_ in w.node_tree.nodes if n_.type=='BACKGROUND']
sc.cycles.samples=32;sc.cycles.use_denoising=False;sc.cycles.max_bounces=8;sc.cycles.transparent_max_bounces=16;sc.view_settings.view_transform='Standard';sc.render.threads_mode='FIXED';sc.render.threads=5;sc.render.resolution_x,sc.render.resolution_y=700,700;sc.render.filepath=f'{S}/ss/{tag}.png';bpy.ops.render.render(write_still=True)
