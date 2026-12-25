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
# base: broad sloping nose at the front, faceted sides, narrower blunt tail
def sec(z,w,h,tw):
    lo=h*.30 if h>0 else h-1.6
    return W(np.array([(-w,-7,z),(-w,lo,z),(-(w*.45+tw*.55),(h*.78 if h>0 else h-.7),z),(-tw*.86,h,z),(0,h*1.05,z),(tw*.86,h,z),(w*.45+tw*.55,(h*.78 if h>0 else h-.7),z),(w,lo,z),(w,-7,z)])*mm)
loft('chrome',[sec(*a) for a in((-53,8.2,2.2,6.0),(-50.5,10.2,8.8,7.0),(-30,13.4,11.0,8.6),(-6,16.6,12.8,10.6),(10,18.2,13.4,12.2),(15,18.5,12.9,12.6),(27,17.6,7.6,12.4),(36,14.8,3.2,11.0),(41,11.2,.2,8.6),(44.5,7.4,-2.6,5.6),(47,3.6,-5.0,2.6))])
# stem
H0,RC=.0125,.031;yc=H0+.0145+RC;circ=lambda y,a,b:np.array([(a*math.cos(t),y,b*math.sin(t)) for t in np.arange(14)*math.pi/7])*[mm,1,mm]
loft('chrome',[V(circ(y,a,b)) for y,a,b in((.009,10,11.5),(.0135,7.2,8.2),(.0175,4.6,5.4),(.0215,3.5,4.2),(.0285,3.3,3.8))])
# open tapered ring; the gap is at the top
A0,A1=math.radians(108),math.radians(72+360);rs=[]
for i in range(45):
    s=i/44;a=A0+(A1-A0)*s;g=math.sin(math.pi*s)**.55;wr=(.9+2.5*g)*mm;d=(1.1+2.6*g)*mm;e=np.array([-math.cos(a),math.sin(a),0]);c=np.array([0,yc,0])+e*(RC-wr*.4);rs.append(V(np.array([c-e*wr+[0,0,-d*.7],c+e*wr*.25+[0,0,-d],c+e*wr+[0,0,-d*.45],c+e*wr+[0,0,d*.45],c+e*wr*.25+[0,0,d],c-e*wr+[0,0,d*.7]])))
loft('chrome',rs)
# bowtie: upright middle block, wing ends slanting slightly, level and centred in the ring
KE=.25 # slant of the wing ends, seen from the front: top towards the viewer's right
def bow(w,c,ha,hc): return np.array([(-w+KE*ha,-ha),(-c,-ha),(-c,-hc),(c,-hc),(c,-ha),(w+KE*ha,-ha),(w-KE*ha,ha),(c,ha),(c,hc),(-c,hc),(-c,ha),(-w-KE*ha,ha)])*mm
def side(k,a,za,b,zb,s):
    n=len(a);p=np.vstack([V(np.column_stack([a[:,0],a[:,1]+yc,np.full(n,za)])),V(np.column_stack([b[:,0],b[:,1]+yc,np.full(n,zb)]))]);i=np.arange(n);j=(i+1)%n;t=np.vstack([np.column_stack([i,j,j+n]),np.column_stack([i,j+n,i+n])]);put(k,p,t if s>0 else t[:,::-1])
D=3.2*mm;bk=bow(26.6,11.6,11.2,15.6);fr=bow(24.6,9.8,9.2,13.8);b1=bow(23.8,9.1,8.5,13.1);b2=bow(23.0,8.4,7.8,12.4);b3=bow(22.6,8.0,7.4,12.0)
def ribs(s): # fine horizontal ribs across the gold face
    n=12;ys=np.linspace(-12.0,12.0,n+1);ys=np.unique(np.round(np.concatenate([ys,[-7.4,7.4]]),4));z0=D+2.2*mm
    for a,b in zip(ys[:-1],ys[1:]):
        if b-a<.05: continue
        m=(a+b)/2;w=(lambda y:(-22.6-KE*y,22.6-KE*y)) if abs(m)<7.4 else (lambda y:(-8.0,8.0));up=int(np.floor((m+12)/2.0))
        k=a+(b-a)*.80
        for u,v,za,zb in((a,k,.27*(b-a),0),(k,b,0,.27*(b-a))):
            p=V(np.array([(w(u)[0]*mm,yc+u*mm,s*(z0+za*mm)),(w(u)[1]*mm,yc+u*mm,s*(z0+za*mm)),(w(v)[1]*mm,yc+v*mm,s*(z0+zb*mm)),(w(v)[0]*mm,yc+v*mm,s*(z0+zb*mm))]));t=np.array([(0,1,2),(0,2,3)]);put('gold',p,t if s>0 else t[:,::-1])
side('chrome',bk,.9*mm,bk,-.9*mm,-1)
for s in(1,-1): # chrome body bevelled up to the raised gold rim, ribbed face set just inside it
    side('chrome',bk,s*.9*mm,fr,s*(D+1.0*mm),s);side('chrome',fr,s*(D+1.0*mm),b1,s*(D+1.0*mm),s);side('gold',b1,s*(D+1.0*mm),b2,s*(D+2.8*mm),s);side('gold',b2,s*(D+2.8*mm),b3,s*(D+2.2*mm),s);ribs(s)
for sx,y in((1,-9.6),(-1,9.6)): # short bridges from the wing corners to the ring
    x0=26.0-0*y;a=math.atan2(y,sx*30.);e=np.array([sx*30.0*math.cos(math.asin(9.6/30.)),y]);q=[]
    for x in(sx*(26.4+KE*9.6-2.0),e[0]): q.append(V(np.array([(x*mm,yc+(y+dy)*mm,dz*mm) for dy,dz in((-1.3,-1.4),(1.3,-1.4),(1.3,1.4),(-1.3,1.4))])))
    loft('chrome',q)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;res={};KC={'chrome':(.85,.85,.87,1),'gold':(.85,.55,.08,1)}
def add(nm,q,t,c,a=22):
    me=bpy.data.meshes.new(nm);me.from_pydata(np.column_stack([-q[:,0],-q[:,2],q[:,1]]).tolist(),[],t[:,::-1].tolist());me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));me.set_sharp_from_angle(angle=math.radians(a));o=bpy.data.objects.new(nm,me);sc.collection.objects.link(o);o.color=c
for k,v in sl_.items():
    n=0;q=[];t=[]
    for p,f_ in v: q.append(p);t.append(f_+n);n+=len(p)
    q,t=np.vstack(q),np.vstack(t);ar=np.linalg.norm(np.cross(q[t[:,1]]-q[t[:,0]],q[t[:,2]]-q[t[:,0]]),axis=1);t=t[ar>1e-10];res[k+'|q'],res[k+'|F']=q,t;add('ORN_'+k,q,t,KC[k]);print(k,'tris',len(t),'y',q[:,1].min().round(3),q[:,1].max().round(3))
np.savez(S+'/ss/orn_parts25.npz',**res);bpy.ops.wm.save_as_mainfile(filepath=S+'/ss/bonnet_ornament.blend')
for k in('hood|paint','body|chrome','body|gold','headglassL|glass','headglassR|glass'):
    q,F=R[k+'|q'],R[k+'|F'];F=F[q[F].mean(1)[:,2]>.9]
    w,i=np.unique(F,return_inverse=True);add(k,q[w],i.reshape(-1,3)[:,::1],(.60,.52,.36,1) if 'paint' in k else (.85,.85,.87,1) if 'chrome' in k else (.85,.55,.08,1) if 'gold' in k else (.12,.2,.26,1),35)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.clip_start=.01
sc.render.engine='BLENDER_WORKBENCH';s=sc.display.shading;s.light='MATCAP';s.studio_light='metal_shiny.exr';s.color_type='OBJECT';sc.world=bpy.data.worlds.new('w');sc.view_settings.view_transform='Standard'
for nm,d,r,h,rx in(('0',(0,.45,1),.42,.045,800),('4',(-.45,.05,1),.36,.05,800),('1',(.35,.25,1),.42,.045,800),('2',(.9,.3,-.5),.42,.045,800),('3',(.45,.35,1),2.3,-.1,1100)):
    d=Vector((-d[0],-d[2],d[1])).normalized();cam.data.lens=60;cam.location=Vector((0,-ZC,y0+h))+d*r;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();sc.render.resolution_x,sc.render.resolution_y=rx,700;sc.render.filepath=f'{S}/ss/orn25_{nm}.png';bpy.ops.render.render(write_still=True)
