# stand-up Chevrolet bonnet ornament. args: S
import bpy,sys,math,numpy as np
from mathutils import Vector;from mathutils.bvhtree import BVHTree
S=sys.argv[-1];R=np.load(S+'/out/rawslots_ppv.npz');bv=BVHTree.FromPolygons(R['hood|paint|q'].tolist(),R['hood|paint|F'].tolist())
top=lambda x,z:(lambda h:h[0][1] if h[0] else None)(bv.ray_cast(Vector((x,2,z)),Vector((0,-1,0)),3))
line=[(z,top(.004,z)) for z in np.arange(1.9,2.3,.01)];print('bonnet height along the middle',[(round(float(z),2),None if y is None else round(y,3)) for z,y in line])
ZC=2.075;y0=top(.004,ZC);sl=(top(.004,ZC+.03)-top(.004,ZC-.03))/.06;print('base at z',ZC,'y',round(y0,3),'slope',round(sl,3))
f=np.array([0,sl,1.]);f/=np.linalg.norm(f);u=np.cross(f,[1.,0,0]);u=u if u[1]>0 else -u;O=np.array([0,y0,ZC]) # f forward along the bonnet, u away from it
K=1.28;W=lambda p:O+K*(np.outer(p[:,0],[1.,0,0])+np.outer(p[:,1],u)+np.outer(p[:,2],f))
V=lambda p:O+K*(np.outer(p[:,0],[1.,0,0])+np.outer(p[:,1],[0,1.,0])+np.outer(p[:,2],[0,0,1.])) # upright parts
sl_={'chrome':[],'gold':[]}
def put(k,p,t,c=None):
    p,t=np.asarray(p,float),np.asarray(t,int);sl_[k].append((p,t))
def loft(k,rings,cap=(1,1)):
    n=len(rings[0]);p=np.vstack(rings);t=[]
    for a in range(len(rings)-1):
        for i in range(n): j=(i+1)%n;t+=[(a*n+i,a*n+j,(a+1)*n+j),(a*n+i,(a+1)*n+j,(a+1)*n+i)]
    if cap[0]: t+=[(0,i+1,i) for i in range(1,n-1)]
    if cap[1]: b=(len(rings)-1)*n;t+=[(b,b+i,b+i+1) for i in range(1,n-1)]
    t=np.array(t);vol=np.einsum('ij,ij->i',p[t[:,0]]-p.mean(0),np.cross(p[t[:,1]]-p.mean(0),p[t[:,2]]-p.mean(0))).sum()
    if vol<0: t=t[:,::-1]
    put(k,p,t)
mm=.001
# base: long faceted wedge, widest near the front, tapering to the back
def sec(z,w,h,tw): return W(np.array([(-w,-3,z),(-w,h*.35,z),(-tw,h,z),(0,h*1.06,z),(tw,h,z),(w,h*.35,z),(w,-3,z)])*mm)
loft('chrome',[sec(*a) for a in((-52,7.2,1.5,4.6),(-49.5,9.2,6.2,5.6),(-30,12.4,9.8,7.6),(-6,15.6,12.6,10),(16,17.8,13.2,12.2),(20,17.9,12.6,12.4),(38,15.2,2.6,11.4),(40.5,13.6,-.6,10.2))])
# stem
H0,RC=.0125,.031;yc=H0+.013+RC;circ=lambda y,a,b:np.array([(a*math.cos(t),y,b*math.sin(t)) for t in np.arange(14)*math.pi/7])*[mm,1,mm]
loft('chrome',[V(circ(y,a,b)) for y,a,b in((.009,10,11.5),(.0135,7.2,8.2),(.0175,4.6,5.4),(.0215,3.5,4.2),(.0265,3.3,3.8))])
# open tapered ring; the gap is at the top
A0,A1=math.radians(125),math.radians(95+360);rs=[]
for i in range(45):
    s=i/44;a=A0+(A1-A0)*s;g=math.sin(math.pi*s)**.55;wr=(.9+3.1*g)*mm;d=(1.1+3.0*g)*mm;e=np.array([-math.cos(a),math.sin(a),0]);c=np.array([0,yc,0])+e*(RC-wr*.4);rs.append(V(np.array([c-e*wr+[0,0,-d*.7],c+e*wr*.25+[0,0,-d],c+e*wr+[0,0,-d*.45],c+e*wr+[0,0,d*.45],c+e*wr*.25+[0,0,d],c-e*wr+[0,0,d*.7]])))
loft('chrome',rs)
# bowtie: chrome body with a gold face on both sides, joined to the ring at its ends
def bow(w,c,ha,hc,k=.42): return np.array([(x-k*y,y) for x,y in((-w,-ha),(-c,-ha),(-c,-hc),(c,-hc),(c,-ha),(w,-ha),(w,ha),(c,ha),(c,hc),(-c,hc),(-c,ha),(-w,ha))])*mm
def plate(k,o,z,s):
    n=len(o);p=V(np.column_stack([o[:,0],o[:,1]+yc,np.full(n,z)]));t=np.array([(0,1,10),(0,10,11),(1,2,3),(1,3,4),(1,4,7),(1,7,10),(10,7,8),(10,8,9),(4,5,6),(4,6,7)]);put(k,p,t if s>0 else t[:,::-1])
def side(k,a,za,b,zb,s):
    n=len(a);p=np.vstack([V(np.column_stack([a[:,0],a[:,1]+yc,np.full(n,za)])),V(np.column_stack([b[:,0],b[:,1]+yc,np.full(n,zb)]))]);i=np.arange(n);j=(i+1)%n;t=np.vstack([np.column_stack([i,j,j+n]),np.column_stack([i,j+n,i+n])]);put(k,p,t if s>0 else t[:,::-1])
TL=math.radians(-8);rot=lambda o:np.column_stack([o[:,0]*math.cos(TL)-o[:,1]*math.sin(TL),o[:,0]*math.sin(TL)+o[:,1]*math.cos(TL)])
bo,bi,b1,b2,b3=[rot(bow(*a)) for a in((27.4,11.4,8.8,13.6),(25.6,9.9,7.2,12.0),(24.9,9.3,6.6,11.4),(23.4,8.0,5.2,10.0),(22.7,7.4,4.6,9.4))];D=4.6*mm
side('chrome',bo,D*.62,bo,-D*.62,-1)
for s in(1,-1): # chrome edge, raised gold rim, face set slightly lower inside it
    side('chrome',bo,s*D*.62,bi,s*D,s);side('gold',bi,s*D,b1,s*(D+1.3*mm),s);side('gold',b1,s*(D+1.3*mm),b2,s*(D+1.3*mm),s);side('gold',b2,s*(D+1.3*mm),b3,s*(D+.6*mm),s);plate('gold',b3,s*(D+.6*mm),s)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;res={};KC={'chrome':(.85,.85,.87,1),'gold':(.85,.55,.08,1)}
def add(nm,q,t,c,a=22):
    me=bpy.data.meshes.new(nm);me.from_pydata(np.column_stack([-q[:,0],-q[:,2],q[:,1]]).tolist(),[],t[:,::-1].tolist());me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));me.set_sharp_from_angle(angle=math.radians(a));o=bpy.data.objects.new(nm,me);sc.collection.objects.link(o);o.color=c
for k,v in sl_.items():
    n=0;q=[];t=[]
    for p,f_ in v: q.append(p);t.append(f_+n);n+=len(p)
    q,t=np.vstack(q),np.vstack(t);ar=np.linalg.norm(np.cross(q[t[:,1]]-q[t[:,0]],q[t[:,2]]-q[t[:,0]]),axis=1);t=t[ar>1e-10];res[k+'|q'],res[k+'|F']=q,t;add('ORN_'+k,q,t,KC[k]);print(k,'tris',len(t),'y',q[:,1].min().round(3),q[:,1].max().round(3))
np.savez(S+'/ss/orn_parts24.npz',**res);bpy.ops.wm.save_as_mainfile(filepath=S+'/ss/bonnet_ornament.blend')
for k in('hood|paint','body|chrome','body|gold','headglassL|glass','headglassR|glass'):
    q,F=R[k+'|q'],R[k+'|F'];F=F[q[F].mean(1)[:,2]>.9]
    w,i=np.unique(F,return_inverse=True);add(k,q[w],i.reshape(-1,3)[:,::1],(.60,.52,.36,1) if 'paint' in k else (.85,.85,.87,1) if 'chrome' in k else (.85,.55,.08,1) if 'gold' in k else (.12,.2,.26,1),35)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.clip_start=.01
sc.render.engine='BLENDER_WORKBENCH';s=sc.display.shading;s.light='MATCAP';s.studio_light='metal_shiny.exr';s.color_type='OBJECT';sc.world=bpy.data.worlds.new('w');sc.view_settings.view_transform='Standard'
for nm,d,r,h,rx in(('1',(.35,.25,1),.42,.045,800),('2',(.9,.3,-.5),.42,.045,800),('3',(.45,.35,1),2.3,-.1,1100)):
    d=Vector((-d[0],-d[2],d[1])).normalized();cam.data.lens=60;cam.location=Vector((0,-ZC,y0+h))+d*r;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();sc.render.resolution_x,sc.render.resolution_y=rx,700;sc.render.filepath=f'{S}/ss/orn_{nm}.png';bpy.ops.render.render(write_still=True)
