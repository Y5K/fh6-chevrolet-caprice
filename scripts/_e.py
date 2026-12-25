import sys
f=sys.argv[1];s=open(f).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a);s=s.replace(a,b)
r("(t if sg>0 else t[:,::-1]).tolist()","(t[:,::-1] if sg>0 else t).tolist()")
r("LE=math.radians(9)","LE=math.radians(5)")
r("[(2.0,-.8),(1.9,.85),(.8,1.0),(0,.2),(0,-.8)] if l==1","[(2.0,-.8),(1.9,.9),(.6,1.0),(0,-.8)] if l==1")
r("n=(50,22,12,9)[l]","n=(50,22,13,9)[l]")
r("    strip('chrome',l,bk,zb,bk,-zb,1,10)\n","    if l==0: strip('chrome',l,bk,zb,bk,-zb,1,10)\n    else: zb=0\n    if l==3: rim=c1\n")
r("elif l<3: strip('gold',l,e_,zr-.1,c1,zg-.1,sd,10)","elif l==1: strip('gold',l,e_,zr-.1,c1,zg-.1,sd,10)")
r("w=c2+0 if l==0 else c1 if l<3 else rim;","w=c2+0 if l==0 else c1 if l==1 else rim;")
r("else zg-.1\n","else zg-.1 if l==1 else zr\n")
r("s=[0,2,4,6,9,11,13] if l==1 else [0,2,5,9,13]","s=[0,2,4,6,9,11,13] if l==1 else [0,2,5,9,13] if l==2 else [0,3,8,13]")
i=s.index("w=bpy.data.worlds.new('w')");j=s.index("cam=bpy.data.objects.new('c',bpy.data.cameras")
s=s[:i]+'''w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;nt=w.node_tree;bg=nt.nodes['Background'];ge=nt.nodes.new('ShaderNodeNewGeometry');sx_=nt.nodes.new('ShaderNodeSeparateXYZ');cr=nt.nodes.new('ShaderNodeValToRGB');mp=nt.nodes.new('ShaderNodeMapRange');mp.inputs[1].default_value=-1;mp.inputs[2].default_value=1
tc=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(tc.outputs['Generated'],sx_.inputs[0]);nt.links.new(sx_.outputs[2],mp.inputs[0]);nt.links.new(mp.outputs[0],cr.inputs[0]);nt.links.new(cr.outputs[0],bg.inputs[0]);e=cr.color_ramp.elements;e[0].position=.0;e[0].color=(.05,.05,.055,1);e[1].position=1;e[1].color=(.22,.42,.85,1)
for p_,c_ in((.47,(.10,.10,.10,1)),(.495,(.16,.15,.13,1)),(.505,(.75,.80,.85,1)),(.62,(.45,.62,.92,1))): q_=e.new(p_);q_.color=c_
sun=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));sc.collection.objects.link(sun);sun.data.energy=3;sun.data.angle=.05;sun.rotation_euler=Vector((-.45,.55,-.72)).to_track_quat('-Z','Y').to_euler()
'''+s[j:]
open(f,'w').write(s)
