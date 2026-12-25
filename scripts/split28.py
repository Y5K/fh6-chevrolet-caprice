# visible Caprice surfaces -> per-file slots, 4 detail levels, shading taken from the full-detail model
import bpy,sys,json,math,os,numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:];sys.path.insert(0,a[0]);from cull import *
out,npz=a[1:3];FIT=json.load(open(a[3]))
Z=np.load(out+'/rawslots.npz');R=load(out);S={}
def where(k,lo,hi):
    x=min(abs(lo[0]),abs(hi[0])) if lo[0]*hi[0]>0 else 0
    if k=='body|paint':
        if x>.8 and lo[2]>.83 and hi[2]<1.22 and hi[1]<.71 and lo[1]>.6: return 'ventp|paint'
        if x>.6 and lo[2]>.6: return 'fender|paint'
        if x>.7 and hi[1]<.35: return 'sill|paint'
        if x>.72 and lo[2]>-1.4 and hi[2]<-.2 and hi[1]<.95: return 'rdoor|paint'
    if k=='body|plastic':
        if lo[2]>2.12 and lo[1]>.43 and hi[1]<.602 and x<.37 and hi[0]-lo[0]<.74: return 'grins|plastic'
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
# taillight reflectors show through the red lens, so take them whole, without the visibility test
q_=Z['body|chrome|q'];F_=Z['body|chrome|F'];c_=q_[F_].mean(1);REF=(np.abs(c_[:,0])>.5)&(np.abs(c_[:,0])<.86)&(c_[:,1]>.68)&(c_[:,1]<.94)&(c_[:,2]<-1.95)
_vf={tuple(sorted(map(tuple,np.round(t*1e5).astype(int)))) for t in R['body|chrome'][0][R['body|chrome'][1]]}
REF&=np.array([(not r) or tuple(sorted(map(tuple,np.round(t*1e5).astype(int)))) not in _vf for r,t in zip(REF,q_[F_])]) # only what the lens hides
R['body|chrome|ref']=(q_,F_[REF]);print('reflector faces',int(REF.sum()))
for s_,m_,x_ in(('L',c_[REF][:,0]<0,.05),('R',c_[REF][:,0]>0,-.05)):
    kr=f'tail{s_}|red';R[kr+'|ref']=(R[kr][0]+np.array([x_,0,.1]),R[kr][1]) # a backing plate deep behind the lamps closes the last openings
    fr_=F_[REF][m_]
    if 'ref'+s_+'|chrome' in os.environ.get('SLOTSET','ref'+s_+'|chrome'):
        ls_=R[kr][0][R[kr][1]];ls_=ls_[ls_.mean(1)[:,1]<1.];LB=BVHTree.FromPolygons(ls_.reshape(-1,3).tolist(),np.arange(len(ls_)*3).reshape(-1,3).tolist());al_=q_[F_[REF]];OB=BVHTree.FromPolygons(al_.reshape(-1,3).tolist(),np.arange(len(al_)*3).reshape(-1,3).tolist());sg_=-1 if s_=='L' else 1
        dd=[np.array(v)/np.linalg.norm(v) for v in [(sg_*a,b,-c) for a in(0,.35,.8,1.6) for b in(-.12,.12,.45) for c in(1.,.45)]];kp=[]
        for t in q_[fr_]:
            n_=np.cross(t[1]-t[0],t[2]-t[0]);n_/=max(np.linalg.norm(n_),1e-12);ok_=False
            for w_ in((1/3,1/3,1/3),(.8,.1,.1),(.1,.8,.1),(.1,.1,.8)):
                p_=np.array(w_)@t
                for d_ in dd:
                    if abs(n_@d_)<.04: continue
                    o_=Vector(p_+d_*4e-4);h_=LB.ray_cast(o_,Vector(d_),.5)
                    if h_[0] is None: continue
                    if OB.ray_cast(o_,Vector(d_),h_[3])[0] is None: ok_=True;break
                if ok_: break
            kp.append(ok_)
        fr_=fr_[np.array(kp)];print('reflector faces seen through the lens',s_,len(fr_),'of',int(m_.sum()))
    S['ref'+s_+'|chrome']=[('body|chrome|ref',fr_)]
def take(name,key,mask):
    # lift whole parts from the full model into their own slot and out of the shared one
    q,F=Z[key+'|q'],Z[key+'|F'];n=name+'~'+key+'|ref';R[n]=(q,F[mask]);S.setdefault(name,[]).append((n,F[mask]))
    gone={tuple(x) for x in np.sort(F[mask],1).tolist()};qr,Fr=R[key];assert len(qr)==len(q);R[key]=(qr,Fr[np.array([tuple(x) not in gone for x in np.sort(Fr,1).tolist()],bool)])
def parts_of(key):
    q,F=Z[key+'|q'],Z[key+'|F'];c=comps(q,F);u,iv=np.unique(c,return_inverse=True);lo=np.full((len(u),3),9.);hi=-lo
    for j in range(3): np.minimum.at(lo,iv,q[F[:,j]]);np.maximum.at(hi,iv,q[F[:,j]])
    return lo[iv],hi[iv],np.bincount(iv)[iv],q[F].mean(1)
lo,hi,n_,ct=parts_of('body|chrome');xm=np.minimum(abs(lo[:,0]),abs(hi[:,0]));v_=(xm>.82)&(lo[:,1]>.62)&(hi[:,1]<.69)&(lo[:,2]>.84)&(hi[:,2]<1.2)
take('vent|clear','body|chrome',v_&(n_==432));take('vent|chrome','body|chrome',v_&(n_!=432))
lo,hi,n_,ct=parts_of('body|plastic');xm=np.minimum(abs(lo[:,0]),abs(hi[:,0]));v_=(xm>.86)&(lo[:,1]>.62)&(hi[:,1]<.69)&(lo[:,2]>.84)&(hi[:,2]<1.2)
take('vent|amber','body|plastic',v_&(n_==224));take('vent|bulb','body|plastic',v_&(n_==56))
fl=((n_==2323)|(n_==166))&(lo[:,1]<.11)
take('und|under','body|plastic',fl)
for s_ in 'LR':
    lo,hi,n_,ct=parts_of(f'headglass{s_}|glass');xm=np.minimum(abs(lo[:,0]),abs(hi[:,0]))
    take(f'ind{s_}|amber',f'headglass{s_}|glass',(n_==224)&(xm>.6));take(f'hb{s_}|bulb',f'headglass{s_}|glass',(n_==224)&(xm<.6))
print('taken',{k:sum(len(f) for _,f in v) for k,v in S.items()})
for k,(q,F) in list(R.items()):
    if len(F)==0 or k.endswith('|ref'): continue
    c=comps(q,F);u,iv=np.unique(c,return_inverse=True)
    for i in range(len(u)):
        f=F[iv==i];p=q[np.unique(f)];w=where(k,p.min(0),p.max(0))
        if w=='body|paint': # front fenders that touch the door pillar: take the outer skin by position
            c3=q[f].mean(1);ax=abs(c3[:,0]);fe=(ax>.66)&(c3[:,1]<.925)&((c3[:,2]>.80)|((c3[:,2]>.66)&(c3[:,1]>.80)&(ax>.70)))
            if fe.any(): S.setdefault('fender|paint',[]).append((k,f[fe]));f=f[~fe]
        if len(f): S.setdefault(w,[]).append((k,f))
T={'grille|gold':600,'trunk|gold':900,'body|paint':9500,'body|plastic':2540,'body|chrome':900,'fender|paint':6200,'sill|paint':1300,'rdoor|paint':4500,'rdoor|plastic':1300,'rdoor|chrome':1100,'grille|plastic':6000,'bumperF|chrome':800,'grille|chrome':3600,'bumperF|paint':11000,'bumperF|plastic':3500,'bumperR|paint':8200,'doorL|paint':2600,'doorR|paint':2600,'doorL|plastic':1000,'doorR|plastic':1000,'mirL|plastic':1000,'mirR|plastic':1000,'hood|paint':4300,'trunk|paint':5400,'trunk|chrome':4500,'headglassL|glass':600,'headglassR|glass':600,'headL|lamp':2400,'headR|lamp':2600}
import os
TH=math.cos(math.radians(float(os.environ.get('TH','30'))));TOL=float(os.environ.get('TOL','.97'));VG=float(os.environ.get('VG','0'));OL=os.environ.get('SLOTSET','').split(',') if os.environ.get('SLOTSET') else None
def blend(t,n,p):
    # shading direction interpolated across the original triangle
    a,b,c=t[1]-t[0],t[2]-t[0],p-t[0];d0,d1,d2,d3,d4=a@a,a@b,b@b,c@a,c@b;e=d0*d2-d1*d1
    if abs(e)<1e-20: return n[0]
    v=(d2*d3-d1*d4)/e;w=(d0*d4-d1*d3)/e;r=np.clip([1-v-w,v,w],0,1)@n;return r/max(np.linalg.norm(r),1e-9)
def mesh(q,F):
    me=bpy.data.meshes.new('m');me.from_pydata(q.tolist(),[],F[:,::-1].tolist());me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));return me
LYf=lambda x:.121+.027*(np.clip(np.abs(x),.40,.86)-.445) # height of the lip line
def lipzone(p,F): # points of the lip step, without the folded edge at the wheel arch
    f=np.cross(p[F[:,1]]-p[F[:,0]],p[F[:,2]]-p[F[:,0]]);f/=np.maximum(np.linalg.norm(f,axis=1,keepdims=True),1e-12);z=(np.abs(p[:,0])>.755)&(np.abs(p[:,1]-LYf(p[:,0])-.001)<.0065);sg=np.sign(np.median(f[z[F].all(1),2]));z[F[f[:,2]*sg<-.45].ravel()]=False;return z
def corners(m2,ang,soft=None,wn=False):
    m2.set_sharp_from_angle(angle=math.radians(ang))
    if soft is not None: # the lip step fades out, so it is shaded as a rounded step along its whole length
        ed=np.zeros(len(m2.edges)*2,int);m2.edges.foreach_get('vertices',ed);sf=soft[ed.reshape(-1,2)].all(1);at=m2.attributes.get('sharp_edge')
        if at: h_=np.zeros(len(m2.edges),bool);at.data.foreach_get('value',h_);at.data.foreach_set('value',h_&~sf)
    m2.polygons.foreach_set('use_smooth',np.ones(len(m2.polygons),bool));m2.update()
    if wn: # large faces keep their own direction, the narrow folds beside them turn
        o_=bpy.data.objects.new('wn',m2);bpy.context.scene.collection.objects.link(o_);w_=o_.modifiers.new('w','WEIGHTED_NORMAL');w_.mode='FACE_AREA_WITH_ANGLE';w_.weight=75;w_.thresh=.01;w_.keep_sharp=True;m2=bpy.data.meshes.new_from_object(o_.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o_)
    m2.calc_loop_triangles()
    v=np.zeros(len(m2.vertices)*3);m2.vertices.foreach_get('co',v);nt=len(m2.loop_triangles);tl=np.zeros(nt*3,int);tv=np.zeros(nt*3,int);m2.loop_triangles.foreach_get('loops',tl);m2.loop_triangles.foreach_get('vertices',tv);cn=np.zeros(len(m2.loops)*3);m2.corner_normals.foreach_get('vector',cn)
    return v.reshape(-1,3),tv,cn.reshape(-1,3)[tl]
T.update(json.loads(os.environ.get('T28','{}')) or {});T.update({k_:v_ for k_,v_ in {'orng|chrome':1400,'orn|chrome':1500,'orn|gold':260,'bumperF|paint':12500,'bumperF|chrome':2200,'bumperF|plastic':3000,'vent|chrome':800,'vent|clear':180,'vent|amber':224,'vent|bulb':84,'ventp|paint':1700,'und|under':900,'indL|amber':90,'indR|amber':90,'hbL|bulb':90,'hbR|bulb':90,'refL|chrome':320,'refR|chrome':320,'rhL|plastic':700,'rhR|plastic':700,'pilL|plastic':1100,'pilR|plastic':1100,'chrL|chrome':1500,'chrR|chrome':1500,'exhL|chrome':900,'exhR|chrome':900,'hdlL|plastic':520,'hdlR|plastic':520}.items() if k_ not in json.loads(os.environ.get('T28','{}'))})
ANG=float(os.environ.get('ANG','6'));ES=float(os.environ.get('ES','.7'));IN=float(os.environ.get('IN','.4'))
D={};tot=[0]*4;src={}
_o=Z['occ'];OCC=BVHTree.FromPolygons(_o.reshape(-1,3).tolist(),np.arange(len(_o)*3).reshape(-1,3).tolist())
_i=np.arange(24)+.5;_p=np.arccos(np.sqrt(1-_i/24));_t=np.pi*(1+5**.5)*_i;HD=np.column_stack([np.cos(_t)*np.sin(_p),np.sin(_t)*np.sin(_p),np.cos(_p)])
_g=[_o]+[R[k][0][R[k][1]] for k in R if k.endswith('glass')];_g=np.concatenate(_g);FULL=BVHTree.FromPolygons(_g.reshape(-1,3).tolist(),np.arange(len(_g)*3).reshape(-1,3).tolist())
def openness(P):
    # share of directions from which a face can be seen from outside, windows counted as solid
    f=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);f/=np.maximum(np.linalg.norm(f,axis=1,keepdims=True),1e-12);c=P.mean(1);r=np.zeros(len(P))
    for i in range(len(P)):
        for z in(f[i],-f[i]):
            a=np.cross(z,[1,0,0] if abs(z[0])<.8 else [0,1,0]);a/=np.linalg.norm(a);W=HD[::2]@np.array([a,np.cross(z,a),z]);o=Vector(c[i]+z*.0007);r[i]=max(r[i],sum(w[1]>-.35 and FULL.ray_cast(o,Vector(w),7)[0] is None for w in W)/12)
    return r
def gap(P,N):
    # dark only when the whole face sits inside a narrow gap: every test point blocked straight ahead and nearly all around
    r=np.zeros(len(P),bool);n=N.mean(1);f=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);f/=np.maximum(np.linalg.norm(f,axis=1,keepdims=True),1e-12);f*=np.where((f*n).sum(1)<0,-1,1)[:,None]
    WT=np.array([(1/3,1/3,1/3),(.94,.03,.03),(.03,.94,.03),(.03,.03,.94),(.49,.49,.02),(.02,.49,.49),(.49,.02,.49)])
    for i in range(len(P)):
        z=f[i];a=np.cross(z,[1,0,0] if abs(z[0])<.8 else [0,1,0]);a/=np.linalg.norm(a);W=HD@np.array([a,np.cross(z,a),z]);ok=True
        for w in WT:
            o=Vector(w@P[i]+z*.0007)
            if OCC.ray_cast(o,Vector(z),.03)[0] is None or sum(OCC.ray_cast(o,Vector(q),.04)[0] is not None for q in W)<15: ok=False;break
        r[i]=ok
    return r
def widen(P,d):
    # push the open rim of a piece outwards a hair, so neighbouring pieces overlap instead of leaving cracks
    _,w=np.unique(np.round(P.reshape(-1,3)*1e5).astype(int),axis=0,return_inverse=True);w=w.reshape(-1,3);e=np.concatenate([w[:,[0,1]],w[:,[1,2]],w[:,[2,0]]]);t=np.tile(np.arange(len(P)),3);c=np.repeat([0,1,2],len(P));nx=np.array([1,2,0]);h=np.sort(e,1)
    _,iv,ct=np.unique(h,axis=0,return_inverse=True,return_counts=True);b=ct[iv.reshape(-1)]==1;t,c,e=t[b],c[b],e[b];A=P[t,c];Bq=P[t,nx[c]];C=P[t,nx[nx[c]]];u=Bq-A;u/=np.maximum(np.linalg.norm(u,axis=1,keepdims=True),1e-9);o=A-C;o-=(o*u).sum(1,keepdims=True)*u;l=np.linalg.norm(o,axis=1,keepdims=True);o=np.where(l>1e-7,o/np.maximum(l,1e-9),0)
    M=np.zeros((w.max()+1,3))
    for q in(0,1): np.add.at(M,e[:,q],o)
    l=np.linalg.norm(M,axis=1,keepdims=True);M=np.where(l>.3,M/np.maximum(l,1e-9),0);return P+(M*d)[w]
SH=os.environ.get('SHARD');WF=float(os.environ.get('WF','0'));WP=float(os.environ.get('WP','0'))
if SH:
    i_,n_=map(int,SH.split('/'));ld=[0]*n_;own_={}
    for s in sorted(S,key=lambda s:(-min(T.get(s,1e9)*FIT.get(s,1),sum(len(f) for _,f in S[s])),s)): j=ld.index(min(ld));own_[s]=j;ld[j]+=300+min(T.get(s,1e9)*FIT.get(s,1),sum(len(f) for _,f in S[s]))
    npz=npz.replace('.npz',f'.part{i_}.npz')
for s,L in sorted(S.items()):
    if OL and s not in OL: continue
    if SH and own_[s]!=i_: continue
    qs=[R[k][0] for k,_ in L];of=np.cumsum([0]+[len(x) for x in qs]);q=np.concatenate(qs);F=np.concatenate([f+of[i] for i,(_,f) in enumerate(L)]);u,iv=np.unique(F,return_inverse=True);q2,F2=q[u],iv.reshape(-1,3)
    n0=len(F2);paint=s.endswith('paint');row=[];NV=[];parts=[F2]
    part_=paint or s.split('|')[1]=='glass' or s in('doorL|plastic','doorR|plastic','pilL|plastic','pilR|plastic','body|chrome')
    if part_:
        # smooth skin and the small rounded/folded edges are handled apart, so neither shades the other
        _,wl=np.unique(np.round(q2*1e5).astype(int),axis=0,return_inverse=True);W=wl.reshape(-1)[F2];fn=np.cross(q2[F2[:,1]]-q2[F2[:,0]],q2[F2[:,2]]-q2[F2[:,0]]);ar=np.linalg.norm(fn,axis=1);fn/=np.maximum(ar,1e-12)[:,None]
        e=np.sort(np.concatenate([W[:,[0,1]],W[:,[1,2]],W[:,[2,0]]]),1);fi=np.tile(np.arange(n0),3);o=np.lexsort(e.T);e=e[o];fi=fi[o];same=(e[1:]==e[:-1]).all(1);A_,B_=fi[:-1][same],fi[1:][same];ok=(fn[A_]*fn[B_]).sum(1)>math.cos(math.radians(3 if s=='body|paint' else 38 if s=='bumperF|paint' else ANG));zl=(q2[F2].mean(1) if s=='bumperF|paint' else None);ok=ok if zl is None else ok|((np.abs(zl[A_,1]-LYf(zl[A_,0])-.001)<.008)&(np.abs(zl[B_,1]-LYf(zl[B_,0])-.001)<.008)&(np.abs(zl[A_,0])>.755));A_,B_=A_[ok],B_[ok]
        g=np.arange(n0)
        while True:
            h=g.copy();m=np.minimum(g[A_],g[B_]);np.minimum.at(h,A_,m);np.minimum.at(h,B_,m);h=h[h]
            if (h==g).all(): break
            g=h
        area=np.bincount(g,ar/2,minlength=n0);ct=q2[F2].mean(1);wd=np.zeros(n0) # skin = big regions; narrow strips are edges
        pe=np.linalg.norm(q2[F2]-np.roll(q2[F2],1,1),axis=2).sum(1);el=np.bincount(g,pe,minlength=n0)
        lo_=np.full((n0,3),9.);hi_=-lo_;np.minimum.at(lo_,g,ct);np.maximum.at(hi_,g,ct);dg=np.linalg.norm(hi_-lo_,axis=1)
        skin=(area>4e-4)&(area/np.maximum(dg,1e-6)>.012);sk_=skin[g];op=openness(q2[F2]) if not s.endswith('glass') else np.ones(n0);seen=(np.bincount(g,(ar/2)*(op>.2),minlength=n0)/np.maximum(area,1e-12)>.12)[g];seen|=~sk_&(op>.2)
        parts=[F2[sk_&seen],F2[~sk_&seen],F2[~seen]] if paint else [F2[sk_],F2[~sk_],F2[:0]]
        if s in('body|paint','fender|paint','doorL|paint','doorR|paint','rdoor|paint','bumperR|paint','sill|paint'):
            # share of directions from which each narrow or little-seen face can be seen from outside (windows count as solid)
            cf=out+'/hidm28_'+s.replace('|','_')+'.npy';ix=np.nonzero(~sk_|~seen)[0]
            if os.path.exists(cf) and len(np.load(cf))==n0: fr=np.load(cf)
            else:
                fr=np.ones(n0);i36=np.arange(20)+.5;ph=np.arccos(1-i36/20*.95);tt_=np.pi*(1+5**.5)*i36;H3=np.column_stack([np.cos(tt_)*np.sin(ph),np.sin(tt_)*np.sin(ph),np.cos(ph)])
                for i in ix:
                    b_=0
                    for z in(fn[i],-fn[i]):
                        a=np.cross(z,[1,0,0] if abs(z[0])<.8 else [0,1,0]);a/=max(np.linalg.norm(a),1e-9);W3=H3@np.array([a,np.cross(z,a),z]);ok_=W3[:,1]>-.45;h_=0
                        for w_ in((.6,.2,.2),(.2,.6,.2),(.2,.2,.6)):
                            o=Vector(np.array(w_)@q2[F2[i]]+z*.0007);h_+=sum(FULL.ray_cast(o,Vector(w),7)[0] is None for w in W3[ok_])
                        b_=max(b_,h_/60)
                    fr[i]=b_
                np.save(cf,fr)
            hid=fr<=(.09 if s!='sill|paint' else .02);np.savez(out+'/hid28_'+s.replace('|','_')+'.npz',q=q2,F=F2[hid]);parts=[F2[sk_&seen&~hid],F2[~sk_&seen&~hid],F2[~seen&~hid]];print('HIDDEN',s,int(hid.sum()),'of',n0,'left',[len(x) for x in parts])
        if s in('doorL|plastic','doorR|plastic'): # inner door trim nobody sees from outside is dropped
            mx=np.zeros(n0);np.maximum.at(mx,g,op);ks_=mx[g]>.08;print('door trim kept',int(ks_.sum()),'of',n0);parts=[F2[sk_&ks_],F2[~sk_&ks_],F2[:0]]
    LP=[[] for _ in range(4)];LN=[[] for _ in range(4)]
    pi_n=0;SE=[]
    for pi,Fp in enumerate(parts):
        if len(Fp)==0: continue
        u_,iv_=np.unique(Fp,return_inverse=True);qp,Fq=q2[u_],iv_.reshape(-1,3);np0=len(Fq)
        v,tv,cn=corners(mesh(qp,Fq),30 if s=='bumperF|paint' else 40,lipzone(qp,Fq) if s=='bumperF|paint' and pi==0 else None,s=='bumperF|paint');sT=v[tv].reshape(-1,3,3);sN=cn.reshape(-1,3,3);sF=np.cross(sT[:,1]-sT[:,0],sT[:,2]-sT[:,0]);sF/=np.maximum(np.linalg.norm(sF,axis=1,keepdims=True),1e-12)
        bv=BVHTree.FromPolygons(sT.reshape(-1,3).tolist(),np.arange(len(sT)*3).reshape(-1,3).tolist());ob=bpy.data.objects.new(s,mesh(qp,Fq));bpy.context.scene.collection.objects.link(ob)
        THs=TH if part_ or not (s.endswith(('glass','red')) or s in('tailL|chrome','tailR|chrome')) else 1.;TOLs=(TOL if part_ else .994 if s.endswith(('glass','red')) or s in('tailL|chrome','tailR|chrome') else .985 if s.endswith(('chrome','gold')) else .95)
        if pi==0: SK=(bv,sT,sN)
        for l,r in enumerate((1,.14,.05,.018)):
            r*=min(1,T.get(s,n0)*FIT.get(s,1)/n0)
            if len(parts)>1 and l<2: # little-seen structure stays coarse; the visible skin gets the saving
                n_=[len(x) for x in parts];re_=min(1,r*(ES if paint else 1));ri=min(1,r*(.12 if s=='hood|paint' else IN));r=(max(.01,min(1,(r*n0-re_*n_[1]-ri*n_[2])/max(1,n_[0]))),re_,ri)[pi]
                if pi==1 and (n_[0]==0 or (min(1,FIT.get(s,1)*T.get(s,n0)/n0)*n0-re_*n_[1]-ri*n_[2])>n_[0]): r=min(1,r*2)
            if s=='grille|gold': r=1.
            if s.startswith('grins'): r=max(r,(1,.32,.1,.04)[l])
            if s.startswith('orn'): r=(1,.36,.15,.08)[l] if s=='orn|gold' else (1,.22,.09,.05)[l] if s=='orng|chrome' else (1,.20,.08,.05)[l]
            if s=='grille|chrome' and l: r*=.6
            if s=='bumperF|paint' and l==0 and pi==0 and float(os.environ.get('BF','1e-7'))>0 and not ob.vertex_groups:
                # keep points beside every crease and step, spend fewer on the calm areas
                e_=np.concatenate([Fq[:,[0,1]],Fq[:,[1,2]],Fq[:,[2,0]]]);vn=np.zeros((len(qp),3))
                for j_ in range(3): np.add.at(vn,Fq[:,j_],sF)
                vn/=np.maximum(np.linalg.norm(vn,axis=1,keepdims=True),1e-9);cv=np.zeros(len(qp));k_=1-(vn[e_[:,0]]*vn[e_[:,1]]).sum(1);np.maximum.at(cv,e_[:,0],k_);np.maximum.at(cv,e_[:,1],k_)
                for _ in range(2): c2=cv.copy();np.maximum.at(c2,e_[:,0],cv[e_[:,1]]*.7);np.maximum.at(c2,e_[:,1],cv[e_[:,0]]*.7);cv=c2
                wt=1-np.clip(np.degrees(np.arccos(np.clip(1-cv,-1,1)))/float(os.environ.get('WQ','5')),0,1);X_=np.abs(qp[:,0]);Y_=qp[:,1];xr_=.399+(Y_-.245)*.28;lz=(X_>.73)&(np.abs(Y_-LYf(X_)-.001)<.012)|(np.abs(X_-xr_+.002)<.014)&(Y_>.235)&(Y_<.385);pz=(np.abs(X_-.2065)<.010)&(Y_>.24)&(Y_<.372)|(X_<.215)&(np.abs(Y_-.364)<.006);cz_=(np.hypot(X_-.406,Y_-.243)<.022)|(np.hypot(X_-.205,Y_-.248)<.011);wt=np.where(lz|pz|cz_,0.,1.) # only the lip step and the plate seam
                print('held',int((wt==0).sum()));vg=ob.vertex_groups.new(name='w')
                for i_w in range(1,11): vg.add(np.nonzero(np.ceil(wt*10).astype(int)==i_w)[0].tolist(),i_w/10,'REPLACE')
            HF=float(os.environ.get('HF','0'))
            if HF and l<1 and s in('body|paint','fender|paint','bumperR|paint','rdoor|paint') and pi<2 and not ob.vertex_groups:
                X=np.abs(qp[:,0]);Y=qp[:,1];Zz=qp[:,2];e_=np.concatenate([Fq[:,[0,1]],Fq[:,[1,2]],Fq[:,[2,0]]]);_,wq=np.unique(np.round(qp*1e5).astype(int),axis=0,return_inverse=True);wq=wq.reshape(-1);ek=np.sort(wq[e_],1);fk=np.tile(np.arange(len(Fq)),3);oo=np.lexsort(ek.T);ek,fk=ek[oo],fk[oo];sm=(ek[1:]==ek[:-1]).all(1);an=(sF[fk[:-1][sm]]*sF[fk[1:][sm]]).sum(1)<math.cos(math.radians(12));sh=np.zeros(wq.max()+1,bool);sh[ek[:-1][sm][an].ravel()]=True
                _,iv2,ct2=np.unique(ek,axis=0,return_inverse=True,return_counts=True);sh[ek[ct2[iv2.reshape(-1)]==1].ravel()]=True;sh=sh[wq]
                ar_=np.minimum(np.abs(np.hypot(Y-.363,Zz+1.495)-.412),np.abs(np.hypot(Y-.344,Zz-1.409)-.396));zn=(X>.70)&(ar_<.045)&(Y>.12)
                zn|=(X>.66)&(np.hypot(Y-.80,Zz+1.44)<.13)
                if s=='body|paint': zn|=(Y>.93)&(X>.42)&(Zz<.9)&(Zz>-1.75)
                if s=='hood|paint': zn=(X>.30)&(X<.62);sh[:]=True
                hd=zn&sh;vg=ob.vertex_groups.new(name='w');vg.add(np.nonzero(~hd)[0].tolist(),1.,'REPLACE');vg.add(np.nonzero(hd)[0].tolist(),float(os.environ.get('HW','.05')),'REPLACE');print('edge points kept denser',s,pi,l,int(hd.sum()))
            md=ob.modifiers.new('d','DECIMATE')
            if HF and l<1 and ob.vertex_groups and s!='bumperF|paint': md.vertex_group='w';md.vertex_group_factor=HF
            if s=='bumperF|paint' and l==0 and ob.vertex_groups: md.vertex_group='w';md.vertex_group_factor=float(os.environ.get('BF','1e-7'))
            md.ratio=max(r,1/np0)
            if WF and l<2 and s in('body|paint','fender|paint') and pi<2:
                # keep more points where the eye catches dents: wheel arches, lower rear corner, roof edge
                if not ob.vertex_groups:
                    vg=ob.vertex_groups.new(name='w');X=np.abs(qp[:,0]);Y=qp[:,1];Zz=qp[:,2]
                    pr=(X>.6)&(Y<.80)&(Zz<-1.0) if s=='body|paint' else (X>.6)&(Y<.78)
                    if s=='body|paint': pr|=(Y>1.25)&(X>.38)
                    for val,m in((WP,pr),(1-WP,~pr)): vg.add(np.nonzero(m)[0].tolist(),float(val),'REPLACE')
                md.vertex_group='w';md.vertex_group_factor=WF
            m2=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()));ob.modifiers.clear()
            if len(m2.polygons)==0: continue
            LZ=None
            if s=='bumperF|paint' and pi==0 and l==0:
                m2.calc_loop_triangles();v_=np.zeros(len(m2.vertices)*3);m2.vertices.foreach_get('co',v_);t_=np.zeros(len(m2.loop_triangles)*3,int);m2.loop_triangles.foreach_get('vertices',t_);LZ=lipzone(v_.reshape(-1,3),t_.reshape(-1,3));print('lip points',int(LZ.sum()))
            v,tv,cn=corners(m2,22 if s.startswith('orn') else 40 if LZ is not None else 50,LZ);P=v[tv].reshape(-1,3,3);fn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);ar=np.linalg.norm(fn,axis=1);fn=np.repeat(fn/np.maximum(ar,1e-12)[:,None],3,0)
            N=cn.copy();by={};ce=np.repeat(P.mean(1),3,0);tl=((.9985 if s=='body|chrome' and pi==0 else TOLs),.965 if not paint else min(TOLs,.94),.94,.9)[l]
            for i in range(len(tv)):
                x=x0=v[tv[i]];n=None
                if THs<1:
                    n1_=bv.find_nearest(x0);c1=bv.find_nearest_range(x0,n1_[3]+.0008) or [n1_];b1=max(c1,key=lambda t:float(sF[t[2]]@fn[i])-60*(t[3]-n1_[3]));m1=blend(sT[b1[2]],sN[b1[2]],np.array(b1[0]))
                    if m1@fn[i]>(.9 if part_ else 2): n=m1
                if n is None:
                    dv=ce[i]-x;dl=np.linalg.norm(dv);x=x+dv/max(dl,1e-9)*min(.5*dl,max(.0012,min(.006,.12*dl)));n0_=bv.find_nearest(x);c=bv.find_nearest_range(x,n0_[3]+.0025) or [n0_];b=max(c,key=lambda t:float(sF[t[2]]@fn[i])-60*(t[3]-n0_[3]));n=blend(sT[b[2]],sN[b[2]],np.array(b[0]))
                    if THs<1 and m1@n>THs: n=m1
                if s=='body|chrome' and pi==0: # big triangles: ignore rounding that starts right at the border
                    dv=ce[i]-x0;dl=np.linalg.norm(dv)
                    if dl>.012:
                        n0_=bv.find_nearest(x0+dv/dl*min(.3*dl,.012))
                        if n0_[0] is not None:
                            m2_=blend(sT[n0_[2]],sN[n0_[2]],np.array(n0_[0]))
                            if m2_@fn[i]>n@fn[i] and m2_@n<.9991: n=m2_
                elif part_ and pi==1 and len(parts[0]):
                    n0_=SK[0].find_nearest(x0,.0004)
                    if n0_[0] is not None:
                        m2_=blend(SK[1][n0_[2]],SK[2][n0_[2]],np.array(n0_[0]))
                        if m2_@fn[i]>.9: n=m2_
                if n@fn[i]<.35 or s.startswith('orn') or (LZ is not None and LZ[tv[i]]): n=cn[i] # the emblem keeps its own crisp facets
                bl=by.setdefault(tv[i],[]);w=max(bl,key=lambda q:q@n) if bl else None # share with the closest match only
                if w is not None and w@n>tl: n=w
                else: bl.append(n)
                N[i]=n
            if l==0 and s in os.environ.get('LQ','bumperF|paint,hood|paint,fender|paint,bumperR|paint,doorL|paint,doorR|paint,rdoor|paint,trunk|paint,body|paint,sill|paint,ventp|paint').split(',') and pi==0:
                import lsqn;N=lsqn.fit(v,tv,bv,sT,sN,sF,blend,float(os.environ.get('LA','16')))
            if s.endswith('under'): P=widen(P,(.003,.004,.006,.01)[l])
            if part_: P=widen(P,(.0003,.0008,.002,.004)[l])
            elif s in('chrL|chrome','chrR|chrome'): P=widen(P,(.0005,.001,.002,.004)[l])
            if s.startswith('ref'): # stay behind the lens
                c_=P.reshape(-1,3);w_=c_-np.column_stack([np.zeros(len(c_)),np.full(len(c_),.7),np.full(len(c_),-1.6)]);P=(c_-.005*w_/np.maximum(np.linalg.norm(w_,axis=1),1e-9)[:,None]).reshape(-1,3,3)
            if s=='body|plastic': # keep the black window frames just under the paint
                c_=P.reshape(-1,3);w_=c_-np.column_stack([np.zeros(len(c_)),np.full(len(c_),.55),np.clip(c_[:,2],-1.6,1.5)]);P=(c_-.0012*w_/np.maximum(np.linalg.norm(w_,axis=1),1e-9)[:,None]).reshape(-1,3,3)
            LP[l].append(P);LN[l].append(N.reshape(-1,3,3));SE=(SE if l or pi_n else [])+([np.full(len(P),pi!=2)] if l==0 else []);pi_n=1
    for l in range(4):
        P,N=np.concatenate(LP[l]),np.concatenate(LN[l])
        if s=='bumperF|chrome': P=P+N*.0012 # sit just proud of the black frame behind it
        if paint and l==0: D[f'{s}|seen']=np.concatenate(SE)
        if paint and l<2: g_=gap(P,N);ce_=P.mean(1);g_&=~((s in('bumperF|paint','hood|paint'))&(ce_[:,2]>1.8)&(np.abs(ce_[:,0])<.6));g_&=(s!='ventp|paint');g_&=~((s=='bumperF|paint')&(ce_[:,1]<.40));g_&=~((s=='fender|paint')&(ce_[:,2]>.8)&(ce_[:,2]<1.3)&(ce_[:,1]>.55)&(ce_[:,1]<.78));D[f'{s}|{l}|g']=g_
        D[f'{s}|{l}|p']=P;D[f'{s}|{l}|n']=N;tot[l]+=len(P);row.append(len(P));NV.append(len(np.unique(np.column_stack([np.round(P.reshape(-1,3)*20000),np.round(N.reshape(-1,3)*60)]).astype(int),axis=0)))
    print('SLOT',s,n0,[len(x) for x in parts],row,'points',NV)
print('TOTAL',tot);np.savez(out+'/'+npz,**D)
