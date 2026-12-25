# stand-up Chevrolet bonnet emblem, proportions measured from the listing's head-on photo. args: S
# writes out/slots26.npz (= slots25 with only the emblem replaced), out/rawslots26.npz, renders ss/orn26_*.png
import bpy,sys,math,os,numpy as np
from mathutils import Vector;from mathutils.bvhtree import BVHTree
S=sys.argv[-1];R=np.load(S+'/out/rawslots_ppv.npz');bv=BVHTree.FromPolygons(R['hood|paint|q'].tolist(),R['hood|paint|F'].tolist())
top=lambda x,z:bv.ray_cast(Vector((x,2,z)),Vector((0,-1,0)),3)[0][1]
ZC=2.075;y0=top(.004,ZC);sl=(top(.004,ZC+.03)-top(.004,ZC-.03))/.06;K=1.28e-3
f=np.array([0,sl,1.]);f/=np.linalg.norm(f);u=np.array([0,f[2],-f[1]]);O=np.array([0,y0,ZC]);X=np.array([1.,0,0])
LE=math.radians(5);up=np.array([0,math.cos(LE),-math.sin(LE)]);fw=np.array([0,math.sin(LE),math.cos(LE)]) # ring leans back a little like the real one
W=lambda p:O+K*(np.outer(p[:,0],X)+np.outer(p[:,1],u)+np.outer(p[:,2],f)) # on the bonnet
V=lambda p:O+K*(np.outer(p[:,0],X)+np.outer(p[:,1],up)+np.outer(p[:,2],fw)) # ring, bowtie, stem
nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
A,B=37.,27.;HB=12.6;YC=HB+12.4+B;KE=.22
OUT={}
def emit(s,l,P,N): # P,N (n,3,3) ; outward = along N
    P,N=np.asarray(P,float),np.asarray(N,float);c=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);k=np.linalg.norm(c,axis=1)>1e-13;P,N,c=P[k],N[k],c[k];fl=(c*N.sum(1)).sum(1)<0;P[fl],N[fl]=P[fl][:,::-1],N[fl][:,::-1];OUT.setdefault((s,l),[]).append((P,N))
def patch(s,l,v,t,ang,ctr=None,flip=False): # smooth inside the patch below ang, always sharp towards other patches
    v,t=np.asarray(v,float),np.asarray(t,int);t=t[np.linalg.norm(np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]),axis=1)>1e-13]
    if flip: t=t[:,::-1]
    P=v[t];c=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);fn=nz(c);N=np.zeros_like(P);by={}
    for i,tr in enumerate(t):
        for j,x in enumerate(tr): by.setdefault(x,[]).append(i)
    a=np.zeros((len(t),3))
    for j in range(3): e,g=nz(P[:,(j+1)%3]-P[:,j]),nz(P[:,(j+2)%3]-P[:,j]);a[:,j]=np.arccos(np.clip((e*g).sum(1),-1,1))
    co=math.cos(math.radians(ang))
    for i,tr in enumerate(t):
        for j,x in enumerate(tr): N[i,j]=nz(sum(fn[q]*np.linalg.norm(c[q])**.5*a[q][list(t[q]).index(x)] for q in by[x] if fn[q]@fn[i]>co))
    emit(s,l,P,N);return P,N,fn
def grid(n,m,close): # n rows of m points
    t=[]
    for a in range(n-1):
        for i in range(m if close else m-1): j=(i+1)%m;t+=[(a*m+i,a*m+j,(a+1)*m+j),(a*m+i,(a+1)*m+j,(a+1)*m+i)]
    return np.array(t)
def outward(v,t,c): P=v[t];n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);return ((n*(P.mean(1)-c)).sum()<0)
# ---------- base: long smooth foot, one wide sloping front face, slim blunt tail
def base(l):
    bo=np.array([(0,32.6),(5.6,32.0),(10.4,30.0),(13.9,25.6),(16.1,18.8),(17.0,11),(16.9,1),(15.9,-14),(14.3,-31),(13.0,-43.5),(12.0,-47.3),(9.2,-49.6),(4.5,-50.2),(0,-50.3)])
    tp=np.array([(0,20.4),(5.0,19.9),(9.2,18.4),(11.7,15.0),(13.2,9.6),(13.8,4),(13.6,-3),(12.6,-16),(11.2,-31),(10.1,-41.6),(9.2,-45.0),(7.0,-46.8),(3.5,-47.3),(0,-47.4)])
    if l: s=[0,2,4,6,9,11,13] if l==1 else [0,2,5,9,13] if l==2 else [0,3,8,13];bo,tp=bo[s],tp[s]
    ht=lambda z:HB-.0+np.where(z>0,-.012*z,.092*z)-np.maximum(z-12,0)**2*.012
    m=len(bo);full=lambda q:np.vstack([q,(q*[-1,1])[-2:0:-1]]);bo,tp=full(bo),full(tp);M=len(bo);at=lambda q,h:W(np.column_stack([q[:,0],np.broadcast_to(h,len(q)),q[:,1]]))
    C=O+K*(4*u-8*f)
    if l<2: e=.93;mid=bo+(tp-bo)*e;R2=at(mid,ht(tp[:,1])*e);inn=tp*[.93,1]+np.column_stack([np.zeros(M),-np.sign(tp[:,1]+8)*.9*np.minimum(1,np.abs(tp[:,1]+8)/20)])
    else: R2=at(tp,ht(tp[:,1]));inn=tp
    v=np.vstack([at(bo*1.0,-7.),at(bo,.3),R2]) if l==0 else np.vstack([at(bo,-7.),R2]);t=grid(len(v)//M,M,True);fp=outward(v,t,C);P,N,_=patch('chrome',l,v,t,26 if l<2 else 40,flip=fp)
    # crowned top with a spine, normals shared with the rounded edge
    R3=at(inn,ht(inn[:,1])+(.12 if l<2 else 0));q=inn*[.5,1];q[:,1]=-8+(q[:,1]+8)*.86;R4=at(q,ht(q[:,1])+.75)
    if l==0: tv=np.vstack([R3,R4]);tt=grid(2,M,True);off=M
    else: tv=R3;tt=np.zeros((0,3),int);off=0
    cap=[]
    for i in range(1,m-1): # strips across, left to right at the same station
        a,b=i,(M-i)%M;c,d=i+1,(M-i-1)%M
        if i==1: cap+=[(0,a,b)]
        if i<m-2: cap+=[(a,c,d),(a,d,b)]
        else: cap+=[(a,m-1,b)]
    tt=np.vstack([tt,np.array(cap)+off]);n_=np.cross(tv[tt[:,1]]-tv[tt[:,0]],tv[tt[:,2]]-tv[tt[:,0]])@u;tt[n_<0]=tt[n_<0][:,::-1];Pt,Nt,_=patch('chrome',l,tv,tt,60)
    if l<2: # rounded edge between side and top
        key=lambda p:tuple(np.round(p*1e6).astype(int));TN={}
        for p,n in zip(Pt.reshape(-1,3),Nt.reshape(-1,3)): TN[key(p)]=n
        SN={}
        for p3,n3 in zip(P,N):
            ks=[key(p) for p in p3]
            for i in range(M):
                a,b=key(R2[i]),key(R2[(i+1)%M])
                if a in ks and b in ks: SN[i]=(n3[ks.index(a)],n3[ks.index(b)])
        p_,n_=[],[]
        for i in range(M): j=(i+1)%M;a,b=SN[i];c,d=TN[key(R3[j])],TN[key(R3[i])];p_+=[(R2[i],R2[j],R3[j]),(R2[i],R3[j],R3[i])];n_+=[(a,b,c),(a,c,d)]
        emit('chrome',l,p_,n_)
# ---------- stem: flared foot into a slim neck
def stem(l):
    n=(13,7,5,4)[l];rows=[(HB-2.6,7.6,9.6),(HB+.2,5.9,7.7),(HB+1.7,4.5,6.0),(HB+4.0,3.65,4.9),(HB+7.5,3.0,4.1),(HB+14.0,2.75,3.6)];rows=rows if l==0 else [rows[0],rows[2],rows[3],rows[5]] if l==1 else [rows[0],rows[5]]
    th=np.arange(n)*2*math.pi/n;v=np.vstack([V(np.column_stack([a*np.cos(th),np.full(n,y),b*np.sin(th)])) for y,a,b in rows]);t=grid(len(rows),n,True);patch('chrome',l,v,t,75,flip=outward(v,t,V(np.array([[0,HB+5,0.]]))[0]))
# ---------- ring: wide oval, open at the top, slim rounded tips
G=math.asin(.285) # half opening
def ring(l):
    n=(50,23,12,9)[l];g=np.linspace(G,2*math.pi-G,2001);px,py=A*np.sin(g),B*np.cos(g);ds=np.hypot(np.diff(px),np.diff(py));kp=A*B/((A*np.cos(g))**2+(B*np.sin(g))**2)**1.5;w=np.concatenate([[0],np.cumsum(ds*(kp[1:]**.5+.05))]);g=np.interp(np.linspace(0,w[-1],n),w,g)
    if l==0: g=np.concatenate([[g[0],g[0]+.022],g[1:-1],[g[-1]-.022,g[-1]]]);n+=2
    s=(g-G)/(2*math.pi-2*G);h=np.minimum(s,1-s);wr=np.interp(h,[0,.05,.10,.16,.224,.32,.5],[.80,1.05,1.40,1.95,2.45,2.72,2.85]);dp=np.interp(h,[0,.05,.10,.16,.224,.32,.5],[.95,1.25,1.6,2.05,2.5,2.8,2.95])
    if l==0: wr[[0,-1]]*=.55;dp[[0,-1]]*=.6;
    c=np.column_stack([A*np.sin(g),B*np.cos(g)]);nn=nz(np.column_stack([np.sin(g)/A,np.cos(g)/B]))
    # section seen from the front: narrow inner chamfer, flat face, outer bevel
    sec=[(2.0,-.80),(2.0,.55),(1.72,.93),(.80,1.0),(.0,.25),(.0,-.80)] if l==0 else [(2.0,-.8),(1.9,.9),(.6,1.0),(0,-.8)] if l==1 else [(2.0,-.6),(1.1,1.0),(0,-.6)]
    tip=np.where(np.arange(n)==0,1,0)+np.where(np.arange(n)==n-1,1,0);q=[]
    for r,z in sec: d=wr*(1+(r-1)) if True else 0;off=np.where(tip>0,(r-1)*wr+ (np.interp(h,[0,.5],[.80,2.85]) if l==0 else wr),r*wr);e=c-nn*off[:,None];q.append(np.column_stack([e[:,0],e[:,1]+YC,z*dp]))
    m=len(sec)
    for a in range(m): # every flank runs smoothly round the oval, crisp towards the next flank
        b=(a+1)%m;v=np.vstack([V(q[a]),V(q[b])]);t=grid(2,n,False);P=v[t];nn_=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);ce=np.repeat(V(np.column_stack([(c-nn*wr[:,None])[:,0],(c-nn*wr[:,None])[:,1]+YC,np.zeros(n)]))[:,None],3,1)[:,0];ix=t[:,0]%n;fp=((nn_*(P.mean(1)-ce[ix])).sum()<0);patch('chrome',l,v,t,50,flip=fp)
    for k,o in((0,1),(n-1,-1)):
        v=V(np.array([q[a][k] for a in range(m)]));t=np.array([(0,i,i+1) for i in range(1,m-1)]);d=nz((V(np.array([q[0][k]]))-V(np.array([q[0][k+o]]))));n_=np.cross(v[t[0,1]]-v[t[0,0]],v[t[0,2]]-v[t[0,0]]);patch('chrome',l,v,t,50,flip=bool((n_*d[0]).sum()<0))
# ---------- bowtie: long low wings with slanting ends, wide chrome bevel, raised gold with rounded corners
def bow(w,c,ha,hc): return np.array([(-w+KE*ha,-ha),(-c,-ha),(-c,-hc),(c,-hc),(c,-ha),(w+KE*ha,-ha),(w-KE*ha,ha),(c,ha),(c,hc),(-c,hc),(-c,ha),(-w-KE*ha,ha)],float)
CONV=[0,2,3,5,6,8,9,11]
def rnd(o,r):
    if r==0: return o
    q=[]
    for i,p in enumerate(o):
        if i in CONV: a,b=o[i-1],o[(i+1)%12];q+=[p+nz(a-p)*r,p+nz((a-p)/np.linalg.norm(a-p)+(b-p)/np.linalg.norm(b-p))*r*.42,p+nz(b-p)*r]
        else: q.append(p)
    return np.array(q)
def strip(s,l,a,za,b,zb,sd,ang):
    n=len(a);v=np.vstack([V(np.column_stack([a[:,0],a[:,1]+YC,np.full(n,za*sd)])),V(np.column_stack([b[:,0],b[:,1]+YC,np.full(n,zb*sd)]))]);t=grid(2,n,True);patch(s,l,v,t,ang,flip=sd<0)
def bowtie(l):
    bk,rim=bow(27.7,12.8,9.1,13.0),bow(25.2,10.3,6.65,10.45);ed,c1,c2=bow(24.75,9.85,6.2,10.0),bow(24.1,9.2,5.55,9.35),bow(23.65,8.75,5.1,8.9);zb,zr=.55,2.85
    if l==0: strip('chrome',l,bk,zb,bk,-zb,1,10)
    else: zb=0
    if l==3: rim=c1
    for sd in(1,-1):
        if l<3: strip('chrome',l,bk,zb,rim,zr,sd,10)
        if l==0: strip('chrome',l,rim,zr,ed,zr-.15,sd,10)
        r=1.0 if l==0 else 0;e_,c1_,c2_=rnd(ed if l==0 else rim,r),rnd(c1,r*.85),rnd(c2,r*.7);zg=zr+.75
        if l==0: # raised rounded gold border: one smooth bead
            n=len(e_);v=np.vstack([V(np.column_stack([o[:,0],o[:,1]+YC,np.full(n,z*sd)])) for o,z in((e_,zr-.2),(c1_,zg),(c2_,zg-.22))]);patch('gold',l,v,grid(3,n,True),62,flip=sd<0)
        elif l==1: strip('gold',l,e_,zr-.1,c1,zg-.1,sd,10)
        w=c2+0 if l==0 else c1 if l==1 else rim;ha,hc=w[6,1],w[7+1,1];cw=w[3,0];ww=w[6,0]+KE*ha;ex=.33 if l==0 else 0;z0=(zg-.26) if l==0 else zg-.1 if l==1 else zr
        L_=lambda y,wide:((-ww-KE*y,ww-KE*y) if wide else (-cw,cw))
        if l==0: # fine ribs
            for lo,hi,nr,wide in((-ha,ha,10,True),(ha,hc+ex,4,False),(-hc-ex,-ha,4,False)):
                nr=nr if sd>0 else nr//2;ys=np.linspace(lo,hi,2*nr+1);dz=min(.062,(ys[1]-ys[0])*math.tan(math.radians(6.5)))
                for i in range(2*nr):
                    ya,yb=ys[i],ys[i+1];za,zb_=(0,dz) if i%2==0 else (dz,0);a,b=L_(ya,wide),L_(yb,wide)
                    v=V(np.array([(a[0]-ex,ya+YC,sd*(z0+za)),(a[1]+ex,ya+YC,sd*(z0+za)),(b[1]+ex,yb+YC,sd*(z0+zb_)),(b[0]-ex,yb+YC,sd*(z0+zb_))]));patch('gold',l,v,[(0,1,2),(0,2,3)],10,flip=sd<0)
        else:
            a,b=L_(-ha,1),L_(ha,1);v=V(np.array([(a[0],-ha+YC,sd*z0),(-cw,-ha+YC,sd*z0),(cw,-ha+YC,sd*z0),(a[1],-ha+YC,sd*z0),(b[1],ha+YC,sd*z0),(cw,ha+YC,sd*z0),(-cw,ha+YC,sd*z0),(b[0],ha+YC,sd*z0),(-cw,-hc+YC,sd*z0),(cw,-hc+YC,sd*z0),(cw,hc+YC,sd*z0),(-cw,hc+YC,sd*z0)]))
            patch('gold',l,v,[(0,1,6),(0,6,7),(1,2,5),(1,5,6),(2,3,4),(2,4,5),(8,9,2),(8,2,1),(6,5,10),(6,10,11)],10,flip=sd<0)
    if l<2: # the two wing corners that reach the ring (seen from the front: lower left, upper right)
        for sx in(1,-1):
            y=-sx*7.6;x0=sx*(27.7-KE*0+KE*7.6-1.6);x1=sx*(A-2.6)*math.sqrt(1-(7.6/(B-2.6))**2)+0;q=np.array([(-1.35,-1.3),(1.35,-1.3),(1.35,1.3),(-1.35,1.3)]);v=np.vstack([V(np.column_stack([np.full(4,x),y+YC+q[:,0],q[:,1]])) for x in(x0,x1)]);t=grid(2,4,True);patch('chrome',l,v,t,10,flip=outward(v,t,v.mean(0)))
for l in range(4):
    base(l);stem(l);ring(l);bowtie(l)
Z=np.load(S+'/out/slots25.npz');D={k:Z[k] for k in Z.files};tot=[]
o_=D['orn|chrome|0|p'];n_=D['orn|chrome|0|n'];sg=np.sign((np.cross(o_[:,1]-o_[:,0],o_[:,2]-o_[:,0])*n_.sum(1)).sum(1).mean());print('winding in the car file',sg)
def pts(P,N): return len(np.unique(np.round(np.concatenate([P.reshape(-1,3)*1e6,N.reshape(-1,3)*500],1)).astype(int),axis=0))
RW=dict(np.load(S+'/out/rawslots.npz'))
for (s,l),v in OUT.items():
    P,N=np.concatenate([a for a,_ in v]),np.concatenate([b for _,b in v]);k=f'orn|{s}|{l}|';old=pts(D[k+'p'],D[k+'n']);
    if sg<0: P,N=P[:,::-1],N[:,::-1]
    D[k+'p'],D[k+'n']=P.astype(D[k+'p'].dtype),N.astype(D[k+'n'].dtype);tot.append((s,l,len(P),pts(P,N),'was',old))
    if l==0: q,i=np.unique(np.round(P.reshape(-1,3),7),axis=0,return_inverse=True);RW[f'orn|{s}|q'],RW[f'orn|{s}|F']=q,i.reshape(-1,3)
for t_ in sorted(tot): print(*t_)
P=D['orn|chrome|0|p'].reshape(-1,3);print('emblem width mm',round(np.ptp(P[P[:,1]>y0+.045][:,0])*1e3,1),'top above bonnet mm',round((P[:,1].max()-y0)*1e3,1),'slope',round(sl,3))
np.savez(S+'/out/slots26.npz',**D);np.savez(S+'/out/rawslots26.npz',**RW)
# ---------- pictures
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;KC={'chrome':(.85,.85,.87,1),'gold':(.92,.62,.10,1),'paint':(.60,.52,.36,1),'glass':(.12,.2,.26,1)}
def add(nm,P,N,c,m=None):
    q=P.reshape(-1,3);me=bpy.data.meshes.new(nm);t=np.arange(len(q)).reshape(-1,3);me.from_pydata(np.column_stack([-q[:,0],-q[:,2],q[:,1]]).tolist(),[],(t[:,::-1] if sg>0 else t).tolist());o=bpy.data.objects.new(nm,me);sc.collection.objects.link(o);o.color=c;me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));vi=np.zeros(len(me.loops),int);me.loops.foreach_get('vertex_index',vi);n=N.reshape(-1,3);me.normals_split_custom_set(nz(np.column_stack([-n[:,0],-n[:,2],n[:,1]]))[vi].tolist())
    if m: me.materials.append(m)
    return o
sc.render.engine=[e for e in('BLENDER_EEVEE_NEXT','BLENDER_EEVEE') if e in [x.identifier for x in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]][0] if 0 else 'CYCLES'
def mat(nm,c,met,ro,cc=0):
    m=bpy.data.materials.new(nm);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=c;b.inputs['Metallic'].default_value=met;b.inputs['Roughness'].default_value=ro;b.inputs['Coat Weight'].default_value=cc;return m
Mt={'chrome':mat('c',(.9,.9,.92,1),1,.04),'gold':mat('g',(.92,.58,.06,1),.75,.28,.4),'paint':mat('p',(.03,.05,.12,1),.3,.3,1)}
wv=os.environ.get('LV','0')
for k in('orn|chrome','orn|gold','hood|paint'):
    P,N=D[f'{k}|{wv if k[0]=="o" else 0}|p'],D[f'{k}|{wv if k[0]=="o" else 0}|n'];s=P.mean(1)[:,2]>1.2;add(k,P[s],N[s],KC[k.split('|')[1]],Mt[k.split('|')[1]])
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;nt=w.node_tree;bg=nt.nodes['Background'];ge=nt.nodes.new('ShaderNodeNewGeometry');sx_=nt.nodes.new('ShaderNodeSeparateXYZ');cr=nt.nodes.new('ShaderNodeValToRGB');mp=nt.nodes.new('ShaderNodeMapRange');mp.inputs[1].default_value=-1;mp.inputs[2].default_value=1
tc=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(tc.outputs['Generated'],sx_.inputs[0]);nt.links.new(sx_.outputs[2],mp.inputs[0]);nt.links.new(mp.outputs[0],cr.inputs[0]);nt.links.new(cr.outputs[0],bg.inputs[0]);e=cr.color_ramp.elements;e[0].position=.0;e[0].color=(.05,.05,.055,1);e[1].position=1;e[1].color=(.22,.42,.85,1)
for p_,c_ in((.47,(.10,.10,.10,1)),(.495,(.16,.15,.13,1)),(.505,(.75,.80,.85,1)),(.62,(.45,.62,.92,1))): q_=e.new(p_);q_.color=c_
sun=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));sc.collection.objects.link(sun);sun.data.energy=3;sun.data.angle=.05;sun.rotation_euler=Vector((-.45,.55,-.72)).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.clip_start=.01;sc.cycles.samples=24;sc.cycles.use_denoising=False;sc.view_settings.view_transform='Standard';sc.render.threads_mode='FIXED';sc.render.threads=10
for nm,d,r,h,rx,ry in(('car',(0,.32,1),.9,.047,800,640),('low',(0,.06,1),.8,.05,800,640),('left',(.42,.33,1),.9,.047,800,640),('three',(-.65,.75,1),.9,.045,800,640),('side',(1,.25,.45),.9,.045,800,640)):
    if os.environ.get('PIC') and nm not in os.environ['PIC'].split(','): continue
    d=Vector((-d[0],-d[2],d[1])).normalized();cam.data.lens=180;cam.location=Vector((0,-ZC,y0+h))+d*r;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();sc.render.resolution_x,sc.render.resolution_y=rx,ry;sc.render.filepath=f'{S}/ss/orn26_{os.environ.get("TG","")}{nm}.png';bpy.ops.render.render(write_still=True)
