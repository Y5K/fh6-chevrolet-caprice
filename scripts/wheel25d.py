# Caprice rim -> four detail levels in the game's own stretchable wheel space. args: S
import bpy,sys,math,numpy as np
from mathutils.bvhtree import BVHTree;from mathutils import Vector
import os;S=sys.argv[-1];EW,HW,DA=[float(x) for x in os.environ['RW'].split(',')];TAG=os.environ['RT'];sys.path.insert(0,S+'/scripts')
D=np.load(S+'/dl_rim/src.npz');u,F,M_,c_=[D[k] for k in('u','F','M','c')];K=.2667/4.69
q=np.column_stack([u[:,1],u[:,2]-5.223,u[:,0]])*K;r_=np.hypot(q[:,1],q[:,2]);h_=np.clip((r_-.225)/.04,0,1);q[:,0]+=.0191-.006*h_*h_*(3-2*h_)
n_=np.bincount(c_);bigc=n_.argmax();m=np.where(c_==bigc,0,np.where(M_==2,0,1)) # 0 rim and cap, 1 lug nuts
T=q[F];fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);fn/=np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-12)
bv=BVHTree.FromPolygons(q.tolist(),F.tolist());DR=[Vector((-1,0,0))]+[Vector((-1,a*math.cos(t),a*math.sin(t))).normalized() for a,n in((.6,6),(1.4,10),(2.6,10)) for t in np.arange(n)*2*math.pi/n+.2]
vis=np.zeros(len(F),bool);side=np.zeros(len(F),int);W=((1/3,1/3,1/3),(.9,.05,.05),(.05,.9,.05),(.05,.05,.9))
for i in range(len(F)):
    for w in W:
        o=np.array(w)@T[i]
        for d in DR:
            s=1 if d.dot(Vector(fn[i]))>0 else -1
            if abs(d.dot(Vector(fn[i])))>.03 and bv.ray_cast(Vector(o+fn[i]*s*.0003),d,1)[0] is None: vis[i]=True;side[i]=s;break
        if vis[i]: break
c=T.mean(1);r=np.hypot(c[:,1],c[:,2]);cz=lambda x:np.where(x<.045,x,.045+(x-.045)*.45)
print('seen from their front %.3f'%(side[vis]>0).mean());use=vis&(side>0)&~((r>.2)&(cz(T[:,:,0]).min(1)>.072));print('faces',len(F),'seen from outside',int(vis.sum()),'used',int(use.sum()))
q[:,0]=cz(q[:,0])
# bowtie for the cap: chamfered, 1.6 mm proud
def bow(w,a,h,cw,s=.42): return np.array([(x+s*y,y) for x,y in((-w,-a),(-cw,-a),(-cw,-h),(cw,-h),(cw,-a),(w,-a),(w,a),(cw,a),(cw,h),(-cw,h),(-cw,a),(-w,a))])*1e-3
capx=np.percentile(q[F[M_==2]].reshape(-1,3)[:,0],5);print('cap face at',capx.round(4));o1,o2=bow(23.5,5.0,8.8,8.6),bow(22.6,4.2,8.0,7.8);n0=len(q);x0=capx+.003
q=np.vstack([q]+[np.column_stack([np.full(12,x),o[:,1],o[:,0]]) for o,x in((o1,x0),(o1,capx-.0010),(o2,capx-.0016))]);f=[]
for a in(0,12):
    for k in range(12): l=(k+1)%12;f+=[(a+k,a+l,a+12+l),(a+k,a+12+l,a+12+k)]
f+=[tuple(24+i for i in t) for t in((0,1,10),(0,10,11),(2,3,8),(2,8,9),(4,5,6),(4,6,7),(1,2,9),(1,9,10),(3,4,7),(3,7,8))]
f=np.array(f)+n0;pp=q[f];nn=np.cross(pp[:,1]-pp[:,0],pp[:,2]-pp[:,0]);d=pp.mean(1)-np.array([x0+.002,0,0]);side_=nn[:,0]*0;s_=np.where(np.abs(nn[:,0])>.95*np.linalg.norm(nn,axis=1),-nn[:,0],0)
# walls: outward is to the right of the outline's direction
for k in range(48):
    e=(k//2)%12;a_,b_=o1[e],o1[(e+1)%12];w_=np.array([0,-(b_-a_)[0],(b_-a_)[1]]);s_[k]=nn[k]@w_
f[s_<0]=f[s_<0][:,::-1];F=np.vstack([F,f]);use=np.concatenate([use,np.ones(len(f),bool)]);m=np.concatenate([m,np.full(len(f),2)])
# clean hexagon nuts in place of the source's: flat face, narrow chamfer
LT=[];LP=[];ln=0
for cc in np.unique(c_[M_!=2]):
    if cc==bigc: continue
    pl=q[np.unique(F[:len(c_)][c_==cc])];ce=(pl.min(0)+pl.max(0))/2;xf=np.percentile(pl[:,0],2);ro=np.percentile(np.hypot(pl[:,1]-ce[1],pl[:,2]-ce[2]),97);a0=math.atan2(ce[1],ce[2])
    an=a0+np.arange(6)*math.pi/3;rg=[np.column_stack([np.full(6,x),ce[1]+R_*np.sin(an),ce[2]+R_*np.cos(an)]) for R_,x in((ro,xf+.026),(ro,xf+.0022),(ro*.86,xf),(ro*.60,xf),(ro*.52,xf+.0016))];LP.append(np.vstack(rg));tt=[]
    for a in range(4):
        for k in range(6): l=(k+1)%6;tt+=[(a*6+k,a*6+l,a*6+6+l),(a*6+k,a*6+6+l,a*6+6+k)]
    tt+=[(24,24+k,25+k) for k in range(1,5)];tt=np.array(tt);pp=LP[-1][tt];nn=np.cross(pp[:,1]-pp[:,0],pp[:,2]-pp[:,0]);out_=pp.mean(1)-ce;out_[:,0]=0;want=np.where(np.arange(len(tt))[:,None]<12,out_,np.array([-1.,0,0]));fl=(nn*want).sum(1)<0;tt[fl]=tt[fl][:,::-1];LT.append(tt+ln);ln+=30
print('nut radius mm',round(ro*1000,1));lt=np.vstack(LT)+len(q);q=np.vstack([q]+LP);F=np.vstack([F,lt]);use=np.concatenate([use,np.ones(len(lt),bool)]);m[m==1]=9;m=np.concatenate([m,np.full(len(lt),1)])
G={'rim':use&(m==0),'lug':use&(m==1),'valve_cap':use&(m==2)}
INV='inv' in sys.argv
N={'rim':(5700,1300,500,180),'lug':(260,260,120,40),'valve_cap':(58,58,30,12)};out={}
def blend(t,n,p):
    a,b,c=t[1]-t[0],t[2]-t[0],p-t[0];d0,d1,d2,d3,d4=a@a,a@b,b@b,c@a,c@b;e=d0*d2-d1*d1
    if abs(e)<1e-22: return n[0]
    v=(d2*d3-d1*d4)/e;w=(d0*d4-d1*d3)/e;x=np.clip([1-v-w,v,w],0,1)@n;return x/max(np.linalg.norm(x),1e-9)
def cn(me,ang):
    me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));me.set_sharp_from_angle(angle=math.radians(ang));me.update();return cn0(me)
def cn0(me):
    me.calc_loop_triangles();n=len(me.loop_triangles);v=np.zeros(len(me.vertices)*3);me.vertices.foreach_get('co',v);tl=np.zeros(n*3,int);tv=tl.copy();me.loop_triangles.foreach_get('loops',tl);me.loop_triangles.foreach_get('vertices',tv);x=np.zeros(len(me.loops)*3);me.corner_normals.foreach_get('vector',x);return v.reshape(-1,3)[tv].reshape(-1,3,3),x.reshape(-1,3)[tl].reshape(-1,3,3),tv.reshape(-1,3)
for k,g in G.items():
    u,i=np.unique(F[g],return_inverse=True);me=bpy.data.meshes.new(k);me.from_pydata(q[u].tolist(),[],i.reshape(-1,3).tolist())
    if k=='rim': # barrel ends on a clean circle
        import bmesh;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6);fs=[f for f in bm.faces if math.hypot(f.calc_center_median().y,f.calc_center_median().z)>.2];ge=list({e for f in fs for e in f.edges})+list({v for f in fs for v in f.verts})+fs
        bmesh.ops.bisect_plane(bm,geom=ge,dist=1e-6,plane_co=(.072,0,0),plane_no=(1,0,0),clear_outer=True);bmesh.ops.triangulate(bm,faces=bm.faces[:]);bm.to_mesh(me);bm.free();print('rim after clean cut',len(me.polygons))
    ob=bpy.data.objects.new(k,me);bpy.context.scene.collection.objects.link(ob)
    if k=='rim': # flat faces stay flat, so the edges between them read as crisp lines
        me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));me.set_sharp_from_angle(angle=math.radians(38));wm=ob.modifiers.new('w','WEIGHTED_NORMAL');wm.mode='FACE_AREA_WITH_ANGLE';wm.weight=80;wm.thresh=.01;wm.keep_sharp=True
        m3=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()));ob.modifiers.clear();ST,SN,_=cn0(m3)
    else: ST,SN,_=cn(me,20)
    if k=='rim':
        vc=np.array([x.co[:] for x in me.vertices]);vr=np.hypot(vc[:,1],vc[:,2]);vg=ob.vertex_groups.new(name='w');vw=np.where(vr>.252,EW,np.where(vr<.08,HW,.0));[vg.add([int(i)],float(x),'REPLACE') for i,x in enumerate(vw)]
    sb=BVHTree.FromPolygons(ST.reshape(-1,3).tolist(),np.arange(len(ST)*3).reshape(-1,3).tolist());sf=np.cross(ST[:,1]-ST[:,0],ST[:,2]-ST[:,0]);sf/=np.maximum(np.linalg.norm(sf,axis=1,keepdims=True),1e-12)
    for l,n in enumerate(N[k]):
        if k=='rim' and DA>0:
            d0=ob.modifiers.new('p','DECIMATE');d0.decimate_type='DISSOLVE';d0.angle_limit=math.radians(DA);t0=ob.modifiers.new('t','TRIANGULATE');m9=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()));cnt=len(m9.polygons);print('flat faces merged',cnt) if l==0 else 0
        else: cnt=max(1,len(me.polygons))
        md=ob.modifiers.new('d','DECIMATE');md.ratio=min(1,n/cnt);md.use_symmetry=False
        if k=='rim': md.vertex_group='w';md.vertex_group_factor=1.0;md.invert_vertex_group=INV
        m2=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()));ob.modifiers.clear()
        P,C,tv=cn(m2,45 if k=='rim' else 20);f=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);f/=np.maximum(np.linalg.norm(f,axis=1,keepdims=True),1e-12);R=C.copy();by={}
        for t in range(len(P)):
            ce=P[t].mean(0)
            for j in range(3):
                x=P[t,j]+(ce-P[t,j])*.12;d0=sb.find_nearest(x);b=max(sb.find_nearest_range(x,d0[3]+.0012) or [d0],key=lambda h:float(sf[h[2]]@f[t])-80*(h[3]-d0[3]));y=blend(ST[b[2]],SN[b[2]],np.array(b[0]))
                if y@f[t]<.4: y=C[t,j]
                L=by.setdefault(tv[t,j],[]);z=max(L,key=lambda a:a@y) if L else None
                if z is not None and z@y>.965: y=z
                else: L.append(y)
                R[t,j]=y
        Q=P.copy();Q[:,:,1:]*=.1397/.2667;rr=np.hypot(Q[:,:,1],Q[:,:,2]);s=np.minimum(1,.13968/np.maximum(rr,1e-9));Q[:,:,1:]*=s[:,:,None];Q[:,:,0]=np.clip(Q[:,:,0],.0003,.999)
        if k=='rim': cr=np.hypot(P.mean(1)[:,1],P.mean(1)[:,2]);print(' level',l,'edge',int((cr>.25).sum()),'hub',int((cr<.08).sum()),'of',len(P))
        out[f'{k}|{l}|p']=Q;out[f'{k}|{l}|n']=R
    print(k,int(g.sum()),[len(out[f'{k}|{l}|p']) for l in range(4)])
# front profile: how deep the visible face sits at each radius (for the spinning-blur disc)
p=q[F[G['rim']|G['lug']]].reshape(-1,3);r=np.hypot(p[:,1],p[:,2])*.1397/.2667;e=np.linspace(0,.1397,15);out['prof']=np.array([np.percentile(p[(r>=a)&(r<=b+1e-4),0],15) for a,b in zip(e[:-1],e[1:])]);print('profile',out['prof'].round(3))
np.savez(S+'/out/wheel_slots'+'_'+TAG+'.npz',**out)

# quick look at the closest level
sc=bpy.context.scene;[bpy.data.objects.remove(o) for o in list(sc.objects)]
for k,cl in(('rim',(.30,.30,.31,1)),('lug',(.06,.06,.065,1)),('valve_cap',(.5,.5,.51,1))):
    p=out[k+'|0|p'].reshape(-1,3).copy();p[:,1:]*=.2667/.1397;n=out[k+'|0|n'].reshape(-1,3);me=bpy.data.meshes.new('m');me.from_pydata(np.column_stack([-p[:,0],-p[:,2],p[:,1]]).tolist(),[],np.arange(len(p)).reshape(-1,3)[:,::-1].tolist());o=bpy.data.objects.new('o',me);sc.collection.objects.link(o);o.color=cl;me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));vi=np.zeros(len(me.loops),int);me.loops.foreach_get('vertex_index',vi);me.normals_split_custom_set(np.column_stack([-n[:,0],-n[:,2],n[:,1]])[vi].tolist())
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.clip_start=.01;cam.data.lens=70
sc.render.engine='BLENDER_WORKBENCH';s=sc.display.shading;s.light='MATCAP';s.studio_light='metal_shiny.exr';s.color_type='OBJECT';sc.world=bpy.data.worlds.new('w');sc.view_settings.view_transform='Standard';sc.render.resolution_x=sc.render.resolution_y=900
from mathutils import Vector as V_
for nm,d,r in(('q',(1,.5,.12),1.2),('f',(1,0,.02),1.2)):
    d=V_(d).normalized();cam.location=d*r;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();sc.render.filepath=f'{S}/ss/rim_{TAG}_{nm}.png';bpy.ops.render.render(write_still=True)
