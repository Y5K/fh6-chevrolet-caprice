# Caprice rim -> four detail levels in the game's own stretchable wheel space. args: S
import bpy,sys,math,numpy as np
from mathutils.bvhtree import BVHTree;from mathutils import Vector
S=sys.argv[-1];sys.path.insert(0,S+'/scripts')
D=np.load(S+'/out/wheel_src.npz');q0,F,m,mats=D['Fq'],D['FF'],D['Fm'],[str(x) for x in D['mats']]
K=.2667/.241;q=q0*K;q[:,0]+=.112*K
tyre=mats.index('black__spec_');disc=mats.index('Material__7207');keep=(m!=tyre)&(m!=disc);F,m=F[keep][:,::-1],m[keep] # the source wheel is stored inside out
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
c=T.mean(1);r=np.hypot(c[:,1],c[:,2]);cz=lambda x:np.where(x<.03,x,.03+(x-.03)*.45)
print('seen from their front %.3f'%(side[vis]>0).mean());use=vis&(side>0)&~((r>.2)&(cz(c[:,0])>.072));print('faces',len(F),'seen from outside',int(vis.sum()),'used',int(use.sum()))
q[:,0]=cz(q[:,0])
G={'rim':use&(m==mats.index('24')),'lug':use&(m==mats.index('chrome')),'valve_cap':use&(m==mats.index('gold'))}
N={'rim':(4000,1080,450,170),'lug':(380,130,60,30),'valve_cap':(120,40,20,12)};out={}
def blend(t,n,p):
    a,b,c=t[1]-t[0],t[2]-t[0],p-t[0];d0,d1,d2,d3,d4=a@a,a@b,b@b,c@a,c@b;e=d0*d2-d1*d1
    if abs(e)<1e-22: return n[0]
    v=(d2*d3-d1*d4)/e;w=(d0*d4-d1*d3)/e;x=np.clip([1-v-w,v,w],0,1)@n;return x/max(np.linalg.norm(x),1e-9)
def cn(me,ang):
    me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));me.set_sharp_from_angle(angle=math.radians(ang));me.update();me.calc_loop_triangles();n=len(me.loop_triangles);v=np.zeros(len(me.vertices)*3);me.vertices.foreach_get('co',v);tl=np.zeros(n*3,int);tv=tl.copy();me.loop_triangles.foreach_get('loops',tl);me.loop_triangles.foreach_get('vertices',tv);x=np.zeros(len(me.loops)*3);me.corner_normals.foreach_get('vector',x);return v.reshape(-1,3)[tv].reshape(-1,3,3),x.reshape(-1,3)[tl].reshape(-1,3,3),tv.reshape(-1,3)
for k,g in G.items():
    u,i=np.unique(F[g],return_inverse=True);me=bpy.data.meshes.new(k);me.from_pydata(q[u].tolist(),[],i.reshape(-1,3).tolist());ob=bpy.data.objects.new(k,me);bpy.context.scene.collection.objects.link(ob)
    ST,SN,_=cn(me,40);sb=BVHTree.FromPolygons(ST.reshape(-1,3).tolist(),np.arange(len(ST)*3).reshape(-1,3).tolist());sf=np.cross(ST[:,1]-ST[:,0],ST[:,2]-ST[:,0]);sf/=np.maximum(np.linalg.norm(sf,axis=1,keepdims=True),1e-12)
    for l,n in enumerate(N[k]):
        md=ob.modifiers.new('d','DECIMATE');md.ratio=min(1,n/max(1,int(g.sum())));m2=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()));ob.modifiers.clear()
        P,C,tv=cn(m2,45);f=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);f/=np.maximum(np.linalg.norm(f,axis=1,keepdims=True),1e-12);R=C.copy();by={}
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
        out[f'{k}|{l}|p']=Q;out[f'{k}|{l}|n']=R
    print(k,int(g.sum()),[len(out[f'{k}|{l}|p']) for l in range(4)])
# front profile: how deep the visible face sits at each radius (for the spinning-blur disc)
p=q[F[G['rim']|G['lug']]].reshape(-1,3);r=np.hypot(p[:,1],p[:,2])*.1397/.2667;e=np.linspace(0,.1397,15);out['prof']=np.array([np.percentile(p[(r>=a)&(r<=b+1e-4),0],15) for a,b in zip(e[:-1],e[1:])]);print('profile',out['prof'].round(3))
np.savez(S+'/out/wheel_slots.npz',**out)
