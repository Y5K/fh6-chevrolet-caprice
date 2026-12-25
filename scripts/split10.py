# visible Caprice surfaces -> per-file slots, 4 detail levels, shading taken from the full-detail model
import bpy,sys,json,math,numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:];sys.path.insert(0,a[0]);from cull import *
out,npz=a[1:3];FIT=json.load(open(a[3]))
Z=np.load(out+'/rawslots.npz');R=load(out);S={}
def where(k,lo,hi):
    x=min(abs(lo[0]),abs(hi[0])) if lo[0]*hi[0]>0 else 0
    if k=='body|paint':
        if x>.6 and lo[2]>.6: return 'fender|paint'
        if x>.7 and hi[1]<.35: return 'sill|paint'
        if x>.72 and lo[2]>-1.4 and hi[2]<-.2 and hi[1]<.95: return 'rdoor|paint'
    if k=='body|plastic':
        if lo[2]>1.6: return 'grille|plastic'
        if x>.5 and lo[2]>-1.6 and hi[2]<-.2: return ('rh' if x>.84 and lo[1]>.74 and hi[1]<.9 else 'pil')+('L' if lo[0]<0 else 'R')+'|plastic'
    if k in('doorL|plastic','doorR|plastic') and x>.8 and lo[2]>.4: return 'mir'+k[4]+'|plastic'
    if k in('doorL|plastic','doorR|plastic') and x>.86 and lo[1]>.66 and hi[1]<.8 and hi[2]<.1: return 'hdl'+k[4]+'|plastic'
    if k=='body|gold': return 'grille|gold' if lo[2]>1.6 else 'body|chrome'
    if k=='body|chrome':
        if lo[2]>1.6: return 'grille|chrome'
        if x>.5 and lo[2]>-1.65 and hi[2]<1.3: return 'chr'+('L' if lo[0]<0 else 'R')+'|chrome'
        if x>.35 and hi[1]<.3 and hi[2]<-1.7: return 'exh'+('L' if lo[0]<0 else 'R')+'|chrome'
    return k
for k,(q,F) in R.items():
    if len(F)==0: continue
    c=comps(q,F);u,iv=np.unique(c,return_inverse=True)
    for i in range(len(u)):
        f=F[iv==i];p=q[np.unique(f)];w=where(k,p.min(0),p.max(0))
        if w=='body|paint': # front fenders that touch the door pillar: take the outer skin by position
            c3=q[f].mean(1);ax=abs(c3[:,0]);fe=(ax>.66)&(c3[:,1]<.925)&((c3[:,2]>.80)|((c3[:,2]>.66)&(c3[:,1]>.80)&(ax>.70)))
            if fe.any(): S.setdefault('fender|paint',[]).append((k,f[fe]));f=f[~fe]
        if len(f): S.setdefault(w,[]).append((k,f))
T={'grille|gold':600,'trunk|gold':900,'body|paint':9500,'body|plastic':2540,'body|chrome':900,'fender|paint':6200,'sill|paint':1300,'rdoor|paint':4500,'rdoor|plastic':1300,'rdoor|chrome':1100,'grille|plastic':6000,'bumperF|chrome':800,'grille|chrome':3600,'bumperF|paint':11000,'bumperF|plastic':3500,'bumperR|paint':8200,'doorL|paint':2600,'doorR|paint':2600,'doorL|plastic':1000,'doorR|plastic':1000,'mirL|plastic':1000,'mirR|plastic':1000,'hood|paint':4300,'trunk|paint':5400,'trunk|chrome':4500,'headglassL|glass':600,'headglassR|glass':600,'headL|lamp':2400,'headR|lamp':2600}
import os
TH=math.cos(math.radians(float(os.environ.get('TH','30'))));TOL=float(os.environ.get('TOL','.94'));VG=float(os.environ.get('VG','0'));OL=os.environ.get('SLOTSET','').split(',') if os.environ.get('SLOTSET') else None
def blend(t,n,p):
    # shading direction interpolated across the original triangle
    a,b,c=t[1]-t[0],t[2]-t[0],p-t[0];d0,d1,d2,d3,d4=a@a,a@b,b@b,c@a,c@b;e=d0*d2-d1*d1
    if abs(e)<1e-20: return n[0]
    v=(d2*d3-d1*d4)/e;w=(d0*d4-d1*d3)/e;r=np.clip([1-v-w,v,w],0,1)@n;return r/max(np.linalg.norm(r),1e-9)
def mesh(q,F):
    me=bpy.data.meshes.new('m');me.from_pydata(q.tolist(),[],F[:,::-1].tolist());me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));return me
def corners(m2,ang):
    m2.set_sharp_from_angle(angle=math.radians(ang));m2.polygons.foreach_set('use_smooth',np.ones(len(m2.polygons),bool));m2.update();m2.calc_loop_triangles()
    v=np.zeros(len(m2.vertices)*3);m2.vertices.foreach_get('co',v);nt=len(m2.loop_triangles);tl=np.zeros(nt*3,int);tv=np.zeros(nt*3,int);m2.loop_triangles.foreach_get('loops',tl);m2.loop_triangles.foreach_get('vertices',tv);cn=np.zeros(len(m2.loops)*3);m2.corner_normals.foreach_get('vector',cn)
    return v.reshape(-1,3),tv,cn.reshape(-1,3)[tl]
T.update({'rhL|plastic':700,'rhR|plastic':700,'pilL|plastic':1100,'pilR|plastic':1100,'chrL|chrome':1500,'chrR|chrome':1500,'exhL|chrome':900,'exhR|chrome':900,'hdlL|plastic':520,'hdlR|plastic':520})
D={};tot=[0]*4;src={}
_o=Z['occ'];OCC=BVHTree.FromPolygons(_o.reshape(-1,3).tolist(),np.arange(len(_o)*3).reshape(-1,3).tolist())
_i=np.arange(24)+.5;_p=np.arccos(np.sqrt(1-_i/24));_t=np.pi*(1+5**.5)*_i;HD=np.column_stack([np.cos(_t)*np.sin(_p),np.sin(_t)*np.sin(_p),np.cos(_p)])
def gap(P,N):
    # faces that look into a narrow gap between panels: most directions blocked within 4 cm
    r=np.zeros(len(P),bool);c=P.mean(1);n=N.mean(1);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
    f=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);f/=np.maximum(np.linalg.norm(f,axis=1,keepdims=True),1e-12);f*=np.where((f*n).sum(1)<0,-1,1)[:,None]
    for i in range(len(P)):
        z=f[i];a=np.cross(z,[1,0,0] if abs(z[0])<.8 else [0,1,0]);a/=np.linalg.norm(a);W=HD@np.array([a,np.cross(z,a),z]);o=Vector(c[i]+z*.0007);r[i]=sum(OCC.ray_cast(o,Vector(w),.04)[0] is not None for w in W)>=13
    return r
SH=os.environ.get('SHARD')
if SH:
    i_,n_=map(int,SH.split('/'));ld=[0]*n_;own_={}
    for s in sorted(S,key=lambda s:(-min(T.get(s,1e9)*FIT.get(s,1),sum(len(f) for _,f in S[s])),s)): j=ld.index(min(ld));own_[s]=j;ld[j]+=300+min(T.get(s,1e9)*FIT.get(s,1),sum(len(f) for _,f in S[s]))
    npz=npz.replace('.npz',f'.part{i_}.npz')
for s,L in sorted(S.items()):
    if OL and s not in OL: continue
    if SH and own_[s]!=i_: continue
    qs=[R[k][0] for k,_ in L];of=np.cumsum([0]+[len(x) for x in qs]);q=np.concatenate(qs);F=np.concatenate([f+of[i] for i,(_,f) in enumerate(L)]);u,iv=np.unique(F,return_inverse=True);q2,F2=q[u],iv.reshape(-1,3)
    v,tv,cn=corners(mesh(q2,F2),40);sT=v[tv].reshape(-1,3,3);sN=cn.reshape(-1,3,3);sF=np.cross(sT[:,1]-sT[:,0],sT[:,2]-sT[:,0]);sF/=np.maximum(np.linalg.norm(sF,axis=1,keepdims=True),1e-12)
    bv=BVHTree.FromPolygons(sT.reshape(-1,3).tolist(),np.arange(len(sT)*3).reshape(-1,3).tolist());n0=len(F2);ob=bpy.data.objects.new(s,mesh(q2,F2));bpy.context.scene.collection.objects.link(ob);row=[]
    if VG and s.endswith('paint'): # corners belonging to small folded edge faces
        ar=np.linalg.norm(np.cross(q2[F2[:,1]]-q2[F2[:,0]],q2[F2[:,2]]-q2[F2[:,0]]),axis=1);nn=np.cross(q2[F2[:,1]]-q2[F2[:,0]],q2[F2[:,2]]-q2[F2[:,0]])/np.maximum(ar,1e-12)[:,None];ct=q2[F2].mean(1);ow=ct-np.column_stack([np.zeros(len(ct)),np.full(len(ct),.45),np.clip(ct[:,2],-1.6,1.5)]);ow/=np.linalg.norm(ow,axis=1)[:,None];fl=np.abs((nn*ow).sum(1))<.35;vg=ob.vertex_groups.new(name='flange');fa=np.ones(len(q2),bool);fa[F2[~fl].ravel()]=False;vg.add(np.where(fa)[0].tolist(),1,'REPLACE')
    for l,r in enumerate((1,.14,.05,.018)):
        r*=min(1,T.get(s,n0)*FIT.get(s,1)*(float(os.environ.get('MUL','1')) if s.endswith('paint') else 1)/n0)
        md=ob.modifiers.new('d','DECIMATE');md.ratio=r
        if VG and s.endswith('paint'): md.vertex_group='flange';md.vertex_group_factor=abs(VG);md.invert_vertex_group=VG<0
        m2=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()));ob.modifiers.clear()
        v,tv,cn=corners(m2,50);P=v[tv].reshape(-1,3,3);fn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);ar=np.linalg.norm(fn,axis=1);fn=np.repeat(fn/np.maximum(ar,1e-12)[:,None],3,0)
        N=cn.copy();by={};ce=np.repeat(P.mean(1),3,0)
        for i in range(len(tv)):
            x=x0=v[tv[i]];dv=ce[i]-x;dl=np.linalg.norm(dv);x=x+dv/max(dl,1e-9)*min(.5*dl,max(.0012,min(.006,.12*dl)));n0_=bv.find_nearest(x);c=bv.find_nearest_range(x,n0_[3]+.0025) or [n0_];b=max(c,key=lambda t:float(sF[t[2]]@fn[i])-60*(t[3]-n0_[3]));n=blend(sT[b[2]],sN[b[2]],np.array(b[0]))
            if TH<1: # on gentle curves use the exact corner, so neighbouring triangles agree
                n1_=bv.find_nearest(x0);c1=bv.find_nearest_range(x0,n1_[3]+.0008) or [n1_];b1=max(c1,key=lambda t:float(sF[t[2]]@fn[i])-60*(t[3]-n1_[3]));m1=blend(sT[b1[2]],sN[b1[2]],np.array(b1[0]))
                if m1@n>TH: n=m1
            if n@fn[i]<.35: n=cn[i]
            for w in by.setdefault(tv[i],[]):
                if w@n>((TOL if s.endswith(('paint','glass','red')) else .985 if s.endswith(('chrome','gold')) else .95),.965,.94,.9)[l]: n=w;break
            else: by[tv[i]].append(n)
            N[i]=n
        if s=='bumperF|chrome': P=P+N.reshape(-1,3,3)*.0012 # sit just proud of the black frame behind it
        if s.endswith('paint') and l<2: D[f'{s}|{l}|g']=gap(P,N.reshape(-1,3,3))
        D[f'{s}|{l}|p']=P;D[f'{s}|{l}|n']=N.reshape(-1,3,3);tot[l]+=len(P);row.append(len(P));NV=globals().get('NV',[])+[len(np.unique(np.column_stack([np.round(P.reshape(-1,3)*20000),np.round(N*60)]).astype(int),axis=0))]
    print('SLOT',s,n0,row,'points',NV,'gap faces',int(D[f'{s}|0|g'].sum()) if s.endswith('paint') else '');NV=[]
print('TOTAL',tot);np.savez(out+'/'+npz,**D)
