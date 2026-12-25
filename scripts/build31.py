import sys,struct,os,zipfile,numpy as np
a=sys.argv[sys.argv.index('--')+1:];sys.path.insert(0,a[0]);from fz import *;from inplace import inplace
from mathutils.kdtree import KDTree
root,out,src,dst=a[1:5];E='Scene/Exterior/';X='Scene/_library/scene/HOL_HSVGTS_Alt_001/Scene/exterior/';I1='Scene/_library/scene/HOL_HSVGTS_Alt_001/Scene/interior/interiorwindows/'
Z=np.load(out+'/'+(a[6] if len(a)>6 else 'slots.npz'));ONLY=a[5].split(',') if len(a)>5 and a[5]!='all' else None
# file -> ({(bone, material name): [slot|kind]}, materials left as they are)
H={E+'Platform/body_a':({(1,'carPaint'):['body|paint'],(1,'Chrome'):['body|chrome','refL|chrome','refR|chrome','chrf|chrome'],(1,'undercarriage'):['undM|under']},[]),
 E+'BumperR/bumperR_a':({(1,'carPaint'):['bumperR|paint','qrt|paint']},[]),
 E+'Trunk/trunk_a':({(46,'carPaint'):['trunk|paint'],(46,'painted_metal_smooth|trunkemblem_a'):['trunk|gold'],**({(46,'frame|trunkbadge_a'):['trunk|plastic']} if 'trunk|plastic|0|p' in Z.files else {})},[]),
 X+'bumperf/bumperf_a':({(1,'carPaint'):['bumperF|paint','bodyD|paint'],(1,'chrome|bumperfemblem_a'):['bumperF|chrome'],(1,'metal_smooth|bumperfemblem_a'):['grille|gold']},[]),
 X+'fenders/fenders_a':({(1,'carPaint'):['fender|paint','ventp|paint','cowl|paint']},[]),
 X+'hood/hood_a':({(27,'carPaint'):['hood|paint'],(27,'chrome|hoodbadge_a'):['orn|chrome'],(27,'frame|hoodbadge_a'):['orn|gold']},[]),
 X+'doors/doorhandlelf_a':({(b,m+'|doorlf_a'):[f'door{s}|{k}']+([f'hdl{s}|plastic',f'dh{s}|plastic'] if k=='plastic' else []) for b,s in((15,'L'),(17,'R')) for m,k in(('carpaint','paint'),('chrome','chrome'),('blkplastic_mgl','plastic'))},[]),
 X+'bumperf/grille_a':({(1,'plastic_mgl'):['grille|plastic','grins|plastic','body|plastic','inb|plastic','pilL|plastic'],(1,'grille'):['grille|plastic','grins|plastic']},[]),X+'sideskirts/skirtl_a':({(1,'carpaint'):['sill|paint','bodyB|paint']},[]),
 X+'doors/doorhandlelr_a':({(1,'carpaint'):['rdoor|paint','bodyA|paint'],},[]),
 X+'windows/glassf_a':({(1,'GLASS'):['glassF|glass']},[]),X+'windows/glasslf':({(15,'gls_window'):['glassDL|glass']},[]),X+'windows/glassrf':({(17,'gls_window'):['glassDR|glass']},[]),
 X+'windows/glasslm_a':({(1,'gls_window'):['glassQL|glass']},[]),X+'windows/glassrm_a':({(1,'gls_window'):['glassQR|glass']},[]),E+'Windows/glassr_a':({(1,'gls_window'):['glassR|glass']},[])}
for s in 'LR':
    l=s.lower();H[X+f'primarylights/headlight{l}_a']=({(1,'chrome'):[f'head{s}|chrome',f'vent{s}|chrome']+(['orng|chrome','grille|chrome','chrB|chrome'] if s=='L' else ['orngs|chrome']),**({(1,'plastic_smooth'):['bumperF|plastic']} if s=='R' else {}),(1,'lights_smooth_CH1_custom_head'):[f'head{s}|lamp']},[])
    H[X+f'primarylights/glass{l}hl_a']=({(1,'gls_clear'):[f'headglass{s}|glass']},[])
    H[E+f'SecondaryLights/taillight{s}_a']=({(1,'chrome'):[f'refa{s}|chrome',f'chr{s}|chrome'],**({(1,'plastic_smooth'):[f'pil{s}|plastic']} if s=='R' else {}),(1,'lights_smooth_CH1_custom_headbr_a'):[f'rev{s}|lamp'],(1,'gls_colored'):[f'tail{s}|red'],(1,'lights_smooth_CH1_custom_headbr'):[f'tail{s}|lamp']},[])
    H[X+f'doors/wingmirror{l}_a']=({(16 if s=='L' else 18,'blkplastic_mgl'):[f'mir{s}|plastic']},[])
    H[X+f'primarylights/foglight{l}_a']=({(1,'plastic_smooth'):[f'rh{s}|plastic']},[])
    for f in(X+f'primarylights/foglight{l}bulbs_a',X+f'primarylights/headlight{l}bulbs_a',X+f'primarylights/glass{l}fl_a',E+f'SecondaryLights/glass{s}TL_a',E+f'SecondaryLights/taillight{s}Bulbs_a',I1+f'glass{l}fint',I1+f'glass{l}mint_a'): H[f]=({},[])
for f in(E+'Trunk/wing_a',E+'BumperR/bumperRSideMarkers_a',E+'BumperR/glassBumperRSideMarkers_a',E+'SecondaryLights/glassCTL_a',E+'SecondaryLights/taillightCBulbs_a',E+'SecondaryLights/taillightCHMSL_a',E+'Windows/glassT_a',
 X+'fenders/fenderssidemarkers_a',X+'fenders/glassfenderssidemarkers_a',I1+'glassfint_a',I1+'glassrint_a','Scene/Interior/interiorwindows/glassTInt_a'): H[f]=({},[])
H[X+'fenders/fenderssidemarkers_a']=({(1,'chrome'):['undF|under']},[]);H[E+'BumperR/bumperRSideMarkers_a']=({(1,'chrome'):['undR|under']},[])
H[X+'fenders/glassfenderssidemarkers_a']=({(1,'gls_clear'):['vent|clear'],(1,'gls_ML_CH1_Custom'):['vent|amber'],(1,'gls_lightbulb'):['vent|bulb']},[])
for s in 'LR': H[X+f'primarylights/headlight{s.lower()}bulbs_a']=({(1,'gls_colored'):[f'ind{s}|amber'],(1,'gls_lightbulb_custom_high'):[f'hb{s}|bulb']},[])
H[E+'Chassis/exhaust_a']=({(19,'chrome'):['exhL|chrome'],(20,'chrome'):['exhR|chrome']},[])
H[E+'SecondaryLights/glassLTL_a']=({(1,'gls_clear'):['revL|clear','revR|clear']},[])
H[E+'SecondaryLights/taillightC_a']=({(46,'chrome'):['trunk|chrome']},[])
norm=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
# reference data from the HSV paint: livery projection per chart, and damage offsets
RP,RN,RC,RM,AF=[],[],[],[],[]
for f in H:
    M=Model(f'{root}/{f}.modelbin')
    for m in M.meshes:
        if m.mat<0 or not m.lod&2 or 'paint' not in M.mats[m.mat][0].lower(): continue
        g=M.geo(m);T=np.frombuffer(m.tail[16:-32],'<f4').reshape(5,4);uv=g['uv'][:,3]*T[3][[1,3]]+T[3][[0,2]];n=len(uv)
        p=np.arange(n);t=g['tri']
        while True:
            q=p.copy();k=p[t].min(1)
            for j in range(3): np.minimum.at(q,t[:,j],k)
            q=q[q]
            if (q==p).all(): break
            p=q
        mb=M.mb[m.mbuf][g['u']-g['u'].min()+0] if False else None
        row=g['u']+(m.vbs[0][3]//8)-(m.vbs[0][3]//8);mb=M.mb[m.mbuf][row] if m.mbuf>=0 else np.zeros((n,8),'<f2')
        for c in np.unique(p):
            s=p==c
            if s.sum()<40: continue
            A=np.column_stack([g['pos'][s],np.ones(s.sum())]);co,_,rk,_=np.linalg.lstsq(A,uv[s],rcond=None);er=np.abs(A@co-uv[s]).max()
            if er<.004: RP.append(g['pos'][s]);RN.append(g['n'][s]);RM.append(mb[s]);RC.append(np.full(s.sum(),len(AF)));AF.append(co)
RP,RN,RC,RM=map(np.concatenate,(RP,RN,RC,RM));AF=np.array(AF);print('livery charts',len(AF),'ref verts',len(RP))
kd=KDTree(len(RP))
for i,p in enumerate(RP): kd.insert(p,i)
kd.balance()
def near(p,n,k=12):
    r=np.zeros(len(p),int)
    for i in range(len(p)):
        c=[(d+(0 if RN[j]@n[i]>.6 else .5),j) for _,j,d in kd.find_n(p[i],k)];r[i]=min(c)[1]
    return r
q10=lambda t,w:(np.clip(np.round((t*.5+.5)*1023),0,1023).astype(np.uint32)*np.array([1,1<<10,1<<20],np.uint32)).sum(1).astype(np.uint32)|np.uint32(w<<30)
def verts(names,lod):
    P=[];N=[];GP=[]
    for s in names:
        GP.append(Z[f'{s}|{lod}|g'] if f'{s}|{lod}|g' in Z.files else np.zeros(len(Z[f'{s}|{lod}|p']),bool))
        P.append(Z[f'{s}|{lod}|p']);N.append(Z[f'{s}|{lod}|n'])
    P,N=np.concatenate(P),norm(np.concatenate(N));fn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);ok=np.linalg.norm(fn,axis=1)>1e-10;P,N,fn=P[ok],N[ok],norm(fn[ok]);GP=np.concatenate(GP)[ok]
    fl=(fn*N.mean(1)).sum(1)<0;P[fl]=P[fl][:,::-1];N[fl]=N[fl][:,::-1]
    paint=names[0].endswith('paint');ch=np.zeros(len(P),int)
    if paint:
        ch=RC[near(P.mean(1),norm(N.mean(1)))];_,w=np.unique(np.round(P.reshape(-1,3)*20000).astype(int),axis=0,return_inverse=True);w=w.reshape(-1,3)
        for _ in range(12):
            cu,ci=np.unique(ch,return_inverse=True);V=np.zeros((w.max()+1,len(cu)))
            for j in range(3): np.add.at(V,(w[:,j],ci),1)
            ch=cu[V[w].sum(1).argmax(1)]
    key=np.column_stack([np.round(P.reshape(-1,3)*20000),np.round(N.reshape(-1,3)*60),np.repeat(ch,3),np.repeat(GP,3)]).astype(int)
    _,i,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);p,n,c=P.reshape(-1,3)[i],N.reshape(-1,3)[i],np.repeat(ch,3)[i]
    ax=np.abs(n).argmax(1);bx=np.where((ax==0)[:,None],p[:,[2,1]],np.where((ax==1)[:,None],p[:,[0,2]],p[:,[0,1]]))
    l=np.einsum('ni,nij->nj',np.column_stack([p,np.ones(len(p))]),AF[c]) if paint else bx*.1
    t=norm(np.cross(np.where((ax==1)[:,None],[[0,0,1.]],[[0,1.,0]]),n))
    uv=np.stack([bx*2,bx*2,bx*0,l,bx*2],1);lit=names[0].split('|')[1] in('lamp','red','amber','clear','bulb')
    if lit: # lights glow by position on each lens: every separate lens spans 0..1, as in the original files
        _,w=np.unique(np.round(p*20000).astype(int),axis=0,return_inverse=True);w=w.reshape(-1);tw=w[inv.reshape(-1,3)];c=np.arange(w.max()+1)
        while True:
            c0=c.copy();k=c[tw].min(1)
            for j in range(3): np.minimum.at(c,tw[:,j],k)
            c=c[c]
            if (c==c0).all(): break
        c=c[w];u0=np.zeros((len(p),2))
        for q in np.unique(c):
            s=c==q;lo,hi=p[s].min(0),p[s].max(0);e=np.maximum(hi-lo,1e-5);r=(p[s]-lo)/e;u0[s]=np.column_stack([r[:,2] if e[0]<min(e[1],e[2]) else r[:,0],1-r[:,1] if e[1]>=min(e[0],e[2]) else r[:,2]])
        uv[:,0]=u0;uv[:,1]=1.66+.185*u0;uv[:,3]=u0;uv[:,4]=0
    if names[0] in('tailL|lamp','tailR|lamp'):
        from ledmap import ledmap;u0=ledmap(p,inv.reshape(-1,3),lod);uv[:,0]=u0;uv[:,1]=1.66+.185*u0;uv[:,3]=u0
    return dict(lit=lit,p=p,n=n,uv=uv,t=t,tri=inv.reshape(-1,3),gap=np.repeat(GP,3)[i],d=RM[near(p,n,4)] if paint and lod==0 else np.zeros((len(p),8),'<f2'))

AO=dict(np.load(out+'/ao.npz'));SOLID={'skirtL_a':194,'bumperR_a':194,'exhaust_a':235,'taillightC_a':235}
for k,v_ in SOLID.items(): AO[k]=np.where(np.arange(AO[k].shape[0])[:,None]<AO[k].shape[0]//2,float(v_),38.)*np.ones(AO[k].shape)
AOF={'exhaust_a':'exhaust_a','body_a':'rear_a','trunk_a':'rear_a','bumperR_a':'bumperR_a','bumperf_a':'bumperF_a','grille_a':'bumperF_a','fenders_a':'fenders_a','doorhandlelf_a':'fenders_a','doorhandlelr_a':'rear_a','hood_a':'hood_a','skirtl_a':'skirtL_a','headlightl_a':'headlightL_a','headlightr_a':'headlightL_a','taillightL_a':'taillightL_a','taillightR_a':'taillightL_a','taillightC_a':'taillightC_a'}
AT={'paint':193,'chrome':235,'gold':235,'plastic':150,'lamp':235,'red':235,'glass':214,'gap':38,'under':130,'amber':235,'clear':235,'bulb':235};aoc={}
def aospot(f,kind):
    # centre of an even patch of the part's shadow texture whose brightness is closest to the target
    k=(f,kind)
    if f not in AOF: return None
    if k not in aoc:
        a=AO[AOF[f]];h,w=a.shape;r=2;V=np.lib.stride_tricks.sliding_window_view(a,(2*r+1,2*r+1));lo,hi=V.min((2,3)),V.max((2,3));e=np.maximum(np.abs(lo-AT[kind]),np.abs(hi-AT[kind]));y,x=np.unravel_index(e.argmin(),e.shape);aoc[k]=((x+r+.5)/w,(y+r+.5)/h);print('shade',f,kind,'picked',int(a[y+r,x+r]),'patch',int(lo[y,x]),int(hi[y,x]))
    return aoc[k]
LV={'S':0,0:0,1:1,2:2,3:2,4:3,5:3}
SH=1<<32
class G: pass
def load(path):
    M=Model(path);M.g=[]
    M.own=np.full(len(M.vb[0]),-1) if 0 in M.vb else None
    for m in M.meshes:
        D=m.vbs[0][3]//8;assert m.base+D==0 and all(v[3]==0 for v in m.vbs[1:]),(path,m.name,m.base,D)
        g=G();g.m=m;g.I=M.ib[m.start:m.start+m.count].copy();g.L=m.list.astype(np.int64).copy();g.refs=m.refs;g.sc=m.scale[:3].copy();g.tr=m.trans[:3].copy();g.uvT=None;g.D=D;g.mod=False;M.g.append(g)
        if len(m.vbs)>1: M.own[g.I]=m.vbs[1][0]
    # VB0 is the other vertex buffers laid end to end
    M.D={};M.mbof={}
    for g in M.g:
        if len(g.m.vbs)>1:
            k=g.m.vbs[1][0];assert M.D.setdefault(k,g.D)==g.D
            if g.m.mbuf>=0: assert M.mbof.setdefault(k,g.m.mbuf)==g.m.mbuf
    o=0
    for k in sorted(M.D,key=lambda k:M.D[k]): assert M.D[k]==o,(path,M.D);M.own[o:o+len(M.vb[k])]=k;o+=len(M.vb[k])
    assert o==len(M.vb[0]);M.P={k:[M.vb[0][M.D[k]:M.D[k]+len(M.vb[k])]] for k in M.D};M.Q={k:[M.vb[k]] for k in M.D};M.R={k:[M.mb[M.mbof[k]]] for k in M.mbof}
    M.n={k:len(M.vb[k]) for k in M.D}
    for g in M.g: # switch to (group, local row)
        enc=lambda x:M.own[x].astype(np.int64)*SH+x-np.array([M.D.get(int(q),0) for q in M.own[x]],np.int64).reshape(-1)
        g.k=next(k for k in M.D if M.D[k]==g.D);assert len(g.m.vbs)==1 or (M.own[g.I]==g.k).all();g.I=enc(g.I);g.L=g.L+g.k*SH
    for g in M.g: g.s0,g.e0=g.m.start,g.m.start+g.m.count
    M.P={k:[np.array(x) for x in v] for k,v in M.P.items()};return M
def first(I): return I[np.sort(np.unique(I,return_index=True)[1])]
def setlist(g):
    if g.refs:
        r=first(g.I);g.refs=len(r)
        if g.L.size: g.L=np.concatenate([r,r])
def hide(M,g):
    # a speck-sized triangle in the part's own coordinate box, so scales stay normal
    k=g.k;st=M.vb[k].shape[1];r0=int(g.I[0]%SH);q=np.zeros((3,4),'<i2');q[1,0]=2;q[2,2]=2;q[:,3]=np.frombuffer(M.P[k][0][r0].tobytes(),'<i2')[3]
    M.P[k].append(q.view(np.uint8).reshape(3,8));M.Q[k].append(np.repeat(M.Q[k][0][r0][None],3,0))
    if k in M.R: M.R[k].append(np.zeros((3,M.R[k][0].shape[1]),'<f2'))
    g.I=np.arange(3,dtype=np.int64)+M.n[k]+k*SH;M.n[k]+=3;setlist(g);g.mod=True
def patch(M,f,spec,keep):
    name={i:n for i,(n,_) in M.mats.items()};box={};done={};shadow={};stat=0;cache={}
    for (bone,mn),sl in spec.items():
        o=M.W[bone][3,:3];p=np.concatenate([Z[f'{s}|0|p'].reshape(-1,3) for s in sl])-o;lo,hi=box.get(bone,(p.min(0),p.max(0)));box[bone]=(np.minimum(lo,p.min(0)),np.maximum(hi,p.max(0)))
    # one coordinate box per bone, shared by new and kept parts as in the original files
    fit={}
    for bone in box:
        same=[g for g in M.g if g.m.bone==bone];s0,t0=same[0].sc.copy(),same[0].tr.copy();assert all(np.array_equal(g.sc,s0) and np.array_equal(g.tr,t0) for g in same),(f,bone)
        rows={}
        for g in same:
            if g.m.mat>=0 and name[g.m.mat] in keep:
                for k in np.unique(g.I//SH): rows.setdefault(int(k),set()).update((g.I[g.I//SH==k]%SH).tolist())
        P={k:(np.array(sorted(v)),) for k,v in rows.items()};lo,hi=box[bone]
        for k,(w,) in P.items():
            p=np.frombuffer(M.P[k][0][w].tobytes(),'<i2').reshape(-1,4)[:,:3]/32767*s0+t0;P[k]=(w,p);lo,hi=np.minimum(lo,p.min(0)),np.maximum(hi,p.max(0))
        sc,tr=(hi-lo)/2+1e-4,(hi+lo)/2;fit[bone]=(sc,tr);box[bone]=(lo,hi)
        for k,(w,p) in P.items():
            q=np.frombuffer(M.P[k][0][w].tobytes(),'<i2').reshape(-1,4).copy();q[:,:3]=np.round((p-tr)/sc*32767);M.P[k][0][w]=q.view(np.uint8).reshape(-1,8)
        for g in same: g.sc,g.tr=sc,tr;g.mod=True
    for g in M.g:
        m=g.m;L='S' if m.lod&3 else min(m.l1,5);nm=name.get(m.mat);sl=spec.get((m.bone,nm))
        if nm in keep or m.mat<0: continue
        if sl and (m.bone,nm,L) not in done:
            ck=(m.bone,nm,LV[L],g.k)
            if ck in cache: # same detail level already written: share its vertices
                c=cache[ck];g.I=c.I.copy();g.L=c.L.copy() if g.L.size else g.L;g.refs=c.refs if g.refs else 0;g.uvT=c.uvT;g.mod=g.new=True;done[m.bone,nm,L]=1;shadow.setdefault((m.bone,L),[]).append(g);continue
            cache[ck]=g
            v=verts(sl,LV[L]);n=len(v['p']);o=M.W[m.bone][3,:3];k=g.k;src=M.geo(m);st=M.vb[k].shape[1];Rk=M.n[k]
            M.P[k].append(np.round(np.column_stack([(v['p']-o-g.tr)/g.sc,v['n'][:,0]])*32767).clip(-32767,32767).astype('<i2').view(np.uint8).reshape(n,8))
            T=np.zeros((5,4));u=np.zeros((n,5,2),'<u2');s0=np.frombuffer(m.tail[16:-32],'<f4').reshape(5,4);w=src['pos'][:,1]+.5*src['n'][:,1];ao=src['uv'][w.argmax(),2]
            for j in range(5):
                if j==2:
                    q=aospot(f.split('/')[-1],sl[0].split('|')[1])
                    if q and v['gap'].any():
                        e=aospot(f.split('/')[-1],'gap');T[j]=[q[0],e[0]-q[0] or 1e-6,q[1],e[1]-q[1] or 1e-6];u[:,j]=np.where(v['gap'][:,None],65535,0)
                    elif q: T[j]=[q[0]-.0005,.001,q[1]-.0005,.001];u[:,j]=32768
                    else: T[j]=s0[j];u[:,j]=np.round(ao*65535)
                    continue
                a0,a1=v['uv'][:,j].min(0),v['uv'][:,j].max(0);r=np.maximum(a1-a0,1e-5);T[j]=[a0[0],r[0],a0[1],r[1]];u[:,j]=np.round((v['uv'][:,j]-a0)/r*65535)
            tg=q10(v['t'],3).astype('<u4').view(np.uint8).reshape(n,4);el,ls=M.lay[m.unk];assert ls==st;row=np.zeros((n,st),np.uint8)
            for sem,ix,oo,fm in el:
                row[:,oo:oo+4]={'NORMAL':lambda:np.round(v['n'][:,1:]*32767).astype('<i2').view(np.uint8).reshape(n,4),'TEXCOORD':lambda:np.ascontiguousarray(u[:,ix]).view(np.uint8).reshape(n,4),'TANGENT':lambda:tg,'COLOR':lambda:np.full((n,4),255,np.uint8) if v['lit'] else np.column_stack([np.clip(v['p'][:,1]*130,0,255),np.zeros((n,2)),np.full(n,255)]).round().astype(np.uint8)}[sem]()
            M.Q[k].append(row)
            if k in M.R: M.R[k].append(v['d'].astype('<f2'))
            M.n[k]+=n;g.I=v['tri'].reshape(-1).astype(np.int64)+Rk+k*SH;setlist(g);g.uvT=T;g.mod=True;g.new=True;done[m.bone,nm,L]=1;stat+=len(v['tri'])*(L=='S');shadow.setdefault((m.bone,L),[]).append(g)
        else: hide(M,g)
    miss=[k for k in spec if (*k,'S') not in done]
    if stat or miss: print(f.split('/')[-1],'tris',stat,'MISSING' if miss else '',miss or '')
    M.box=box if spec else None
def emit(M):
    keep={k:np.zeros(M.n[k],bool) for k in M.D}
    for g in M.g:
        for a in((g.I,g.L) if g.m.mat>=0 else (g.L,)): # shadows reuse the visible parts' triangles
            for k in np.unique(a//SH): keep[int(k)][a[a//SH==k]%SH]=True
    ks=sorted(M.D,key=lambda k:M.D[k]);mp={};D={};o=0
    for k in ks: mp[k]=np.cumsum(keep[k])-1;D[k]=o;o+=int(keep[k].sum())
    assert o<65000,o
    buf={('VerB',0):np.concatenate([np.concatenate(M.P[k])[keep[k]] for k in ks])}
    for k in ks:
        buf['VerB',k]=np.concatenate(M.Q[k])[keep[k]]
        if k in M.R: buf['MBuf',M.mbof[k]]=np.concatenate([np.ascontiguousarray(x) for x in M.R[k]])[keep[k]]
    vis=sorted([g for g in M.g if g.m.mat>=0],key=lambda g:g.s0);ib=[];s=0;done=set()
    for g in vis:
        if (g.s0,g.e0) in done: raise SystemExit('two visible parts share triangles')
        done.add((g.s0,g.e0));I=np.zeros(len(g.I),np.int64)
        for k in np.unique(g.I//SH): w=g.I//SH==k;I[w]=mp[int(k)][g.I[w]%SH]+D[int(k)]
        g.ns=s;g.nc=len(I);ib.append(I.astype('<u4'));s+=len(I)
    for g in M.g:
        if g.m.mat<0:
            own=[q for q in vis if q.s0>=g.s0 and q.e0<=g.e0];assert own[0].s0==g.s0 and own[-1].e0==g.e0;g.ns=own[0].ns;g.nc=sum(q.nc for q in own);g.sc,g.tr=own[0].sc,own[0].tr
            assert all(np.array_equal(q.sc,g.sc) and np.array_equal(q.tr,g.tr) for q in own);g.mod=any(q.mod for q in own)
    allib=np.concatenate(ib);VP=np.frombuffer(buf['VerB',0].tobytes(),'<i2').reshape(-1,4)[:,:3];mb=[]
    for g in M.g:
        m=g.m;L=np.zeros(len(g.L),np.int64)
        for k in np.unique(g.L//SH): w=g.L//SH==k;L[w]=mp[int(k)][g.L[w]%SH]
        d0=0 if g.D==0 else D[g.k]
        x=m.head+struct.pack('<IiIIfII',g.ns,-d0,g.nc,g.nc//3,m.acmr,g.refs,len(L))+L.astype('<u4').tobytes()+struct.pack('<II',m.unk,len(m.vbs))
        for j,v in enumerate(m.vbs): x+=struct.pack('<5I',v[0],v[1],v[2],d0*8 if j==0 else 0,0)
        t=bytearray(m.tail)
        if g.uvT is not None: t[16:-32]=g.uvT.astype('<f4').tobytes()
        t[-32:-20]=g.sc.astype('<f4').tobytes();t[-16:-4]=g.tr.astype('<f4').tobytes();mb.append(x+bytes(t))
        p=VP[np.unique(allib[g.ns:g.ns+g.nc])]/32767*g.sc+g.tr;g.bb=np.concatenate([p.min(0),p.max(0)])
        if getattr(M,'coarse',0): g.bb=np.concatenate([np.floor(p.min(0)*256)/256,np.ceil(p.max(0)*256)/256])
    ib=np.concatenate(ib);buf['IndB',0]=ib.reshape(-1,1);d=M.d;hs=struct.unpack_from('<I',d,8)[0];o=bytearray(d[:hs]);mi=0
    for i,b in enumerate(M.B):
        x=d[b[4]:b[4]+b[5]];e=20+i*24
        if b[0]=='MatI' and b[3]['Name'].decode() in getattr(M,'sw',{}): x=M.sw[b[3]['Name'].decode()]
        mc=b_mc=struct.unpack_from('<H',o,e+6)[0];mo=struct.unpack_from('<I',o,e+8)[0];bb=None
        if b[0]=='Mesh':
            g=M.g[mi];x=mb[mi];mi+=1
            if g.mod: bb=g.bb
        elif b[0] in('VerB','IndB','MBuf'):
            a=buf[b[0],struct.unpack('<i',b[3]['Id  '])[0]];x=struct.pack('<II',len(a),a.nbytes)+x[8:16]+a.tobytes()
        elif b[0]=='Modl' and getattr(M,'box',None): bb=np.concatenate([np.min([M.W[k][3,:3]+v[0] for k,v in M.box.items()],0),np.max([M.W[k][3,:3]+v[1] for k,v in M.box.items()],0)])
        while len(o)%4: o.append(0)
        struct.pack_into('<3I',o,e+12,len(o),len(x),len(x));o+=x
        if bb is not None:
            for k in range(mc):
                p=mo+k*8
                if o[p:p+4][::-1]==b'BBox': struct.pack_into('<6f',o,p+struct.unpack_from('<H',o,p+6)[0],*bb)
    while len(o)%4: o.append(0)
    struct.pack_into('<I',o,12,len(o));return bytes(o)
# --- trim HSV leftovers that stick out through the Caprice skin ---
from mathutils.bvhtree import BVHTree
from mathutils import Vector
sk=np.concatenate([Z[k].reshape(-1,3) for k in Z.files if k.endswith('|0|p') and k.split('|')[1] in('paint','glass')]);sn=np.concatenate([Z[k[:-1]+'n'].mean(1) for k in Z.files if k.endswith('|0|p') and k.split('|')[1] in('paint','glass')])
bv=BVHTree.FromPolygons(sk.tolist(),np.arange(len(sk)).reshape(-1,3).tolist())
def outw(x): return (x-Vector((0,.55,max(-1.6,min(1.5,x.z))))).normalized()
_c=sk.reshape(-1,3,3).mean(1);_k=[]
for i,x in enumerate(_c):
    x=Vector(x);w=outw(x)
    if w.dot(Vector(sn[i]))>.05 and bv.ray_cast(x+w*.004,w,3)[0] is None: _k.append(i)
sk2=sk.reshape(-1,3,3)[_k];sn2=sn[_k];bo=BVHTree.FromPolygons(sk2.reshape(-1,3).tolist(),np.arange(len(sk2)*3).reshape(-1,3).tolist());print('trim skin',len(_k),'of',len(_c))
def outside(p):
    r=np.zeros(len(p),bool)
    for i,x in enumerate(p):
        if x[1]<.1 and abs(x[0])<.8: continue
        x=Vector(x);q,_,j,dist=bo.find_nearest(x,.15)
        if q is None: continue
        n=Vector(sn2[j]).normalized()
        w=(x-Vector((0,.55,max(-1.6,min(1.5,x.z))))).normalized()
        if (x-q).dot(n)>THR and bv.ray_cast(x+w*max(.004,.002-THR),w,3)[0] is None: r[i]=True
    return r
def triout(p,t):
    # corners, plus points inside big triangles
    o=outside(p)[t].any(1);T=p[t];L=np.linalg.norm(T-np.roll(T,1,1),axis=2).max(1);i=np.where((L>.025)&~o)[0]
    for W in((1/3,1/3,1/3),(.5,.5,0),(0,.5,.5),(.5,0,.5)):
        if len(i): o[i]|=outside(np.einsum('j,njk->nk',np.array(W),T[i]))
    return o
hit=bv.ray_cast(Vector((0,.44,-4)),Vector((0,0,1)))[0];dz=(hit.z-.002)-(-2.54);print('plate surface z',round(hit.z,3),'shift',round(dz,3))
R={};zz=zipfile.ZipFile(src);_d=zz.read(next(r for r in zz.namelist() if r.endswith('Platform/body_a.modelbin')));UND=next(_d[b[4]:b[4]+b[5]] for b in blobs(_d) if b[0]=='MatI' and b[3]['Name']==b'undercarriage');REV=(lambda e:next(e[b[4]:b[4]+b[5]] for b in blobs(e) if b[0]=='MatI' and b[3]['Name']==b'lights_smooth_CH1_custom_re'))(zz.read(next(r for r in zz.namelist() if r.endswith('SecondaryLights/taillightC_a.modelbin'))));ALU=next(_d[b[4]:b[4]+b[5]] for b in blobs(_d) if b[0]=='MatI' and b[3]['Name']==b'Chrome')
for r in zz.namelist():
    for k,v_ in SOLID.items():
        if r.split('/')[-1].startswith(k+'_AO_AO'):
            _d=bytearray(zz.read(r));b=max(blobs(bytes(_d)),key=lambda b:b[5]);assert struct.unpack_from('<I',_d,12)[0]==len(_d) and b[5]%8==0;h_,w_=AO[k].shape;n_=b[5]//8;m_=[];
            while sum(m_)<n_: m_.append(min(max(1,w_//4)*max(1,h_//4),n_-sum(m_)));w_//=2;h_//=2
            _d[b[4]:b[4]+b[5]]=b''.join(bytes([v_,v_,0,0,0,0,0,0])*(x-x//2)+bytes([38,38,0,0,0,0,0,0])*(x//2) for x in m_);R[r]=bytes(_d);print('shadow texture evened',k)
_d=zz.read(next(r for r in zz.namelist() if r.endswith('doorhandlelf_a.modelbin')));BLK=next(_d[b[4]:b[4]+b[5]] for b in blobs(_d) if b[0]=='MatI' and b[3]['Name']==b'blkplastic_mgl|doorlf_a')
_d=zz.read(next(r for r in zz.namelist() if r.endswith('headlightrbulbs_a.modelbin')));AMB=next(_d[b[4]:b[4]+b[5]] for b in blobs(_d) if b[0]=='MatI' and b[3]['Name']==b'gls_colored')
def wheel(raw):
    # the HSV rim is replaced; its plain barrel stays because the game stretches that to the tyre width
    w=np.load(out+'/wheel_slots.npz');open(dst+'.wtmp','wb').write(raw);M=load(dst+'.wtmp');assert emit(M)==raw;nm={i:n for i,(n,_) in M.mats.items()}
    G=next(g for g in M.g if nm.get(g.m.mat)=='rim' and g.m.lod&2);s=M.geo(G.m);T0=np.frombuffer(G.m.tail[16:-32],'<f4').reshape(5,4);f=(s['n'][:,0]<-.8)&(s['pos'][:,0]<.004);ao=np.median(s['uv'][f,2],0);j=np.where(f)[0][np.abs(s['uv'][f,2]-ao).sum(1).argmin()];ao=s['uv'][j,2]*T0[2][[1,3]]+T0[2][[0,2]]
    C=np.zeros(M.R[G.k][0].shape[1],'<f2');C[[3,11]]=1;done=set()
    for g in M.g:
        m=g.m
        if m.mat<0 or nm[m.mat] in('hub','inner_rim'): continue
        n_=nm[m.mat]
        if n_=='blur_lip': continue
        L=0 if m.lod&3 else m.l1;k=g.k
        if n_ not in('rim','lug','valve_cap') or L>3:
            q0=M.n[k];hide(M,g);M.R[k][-1]=np.repeat(C[None],3,0);continue
        P,N=w[f'{n_}|{L}|p'],norm(w[f'{n_}|{L}|n']);fn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);ok=np.linalg.norm(fn,axis=1)>1e-11;P,N,fn=P[ok],N[ok],fn[ok];fl=(fn*N.mean(1)).sum(1)<0;P[fl]=P[fl][:,::-1];N[fl]=N[fl][:,::-1]
        q=np.round((P.reshape(-1,3)-g.tr)/g.sc*32767).clip(-32767,32767);key=np.column_stack([q,np.round(N.reshape(-1,3)*80)]).astype(int);_,i,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);t=inv.reshape(-1,3);t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])];p,n,q=P.reshape(-1,3)[i],N.reshape(-1,3)[i],q[i];c=len(p)
        st=M.vb[k].shape[1];R0=M.n[k];M.P[k].append(np.column_stack([q,np.round(n[:,0]*32767)]).astype('<i2').view(np.uint8).reshape(c,8))
        T=np.zeros((5,4));u=np.zeros((c,5,2),'<u2');pl=p[:,[2,1]]/.2794+.5
        for a in range(5):
            if a==2: T[a]=[ao[0]-.0005,.001,ao[1]-.0005,.001];u[:,a]=32768;continue
            if a==4: T[a]=[0,1,0,1];continue
            T[a]=[-.01,1.02,-.01,1.02];u[:,a]=np.round((pl+.01)/1.02*65535).clip(0,65535)
        ax=np.abs(n[:,1])>.9;tg=q10(norm(np.cross(np.where(ax[:,None],[[0,0,1.]],[[0,1.,0]]),n)),3).astype('<u4').view(np.uint8).reshape(c,4);el,ls=M.lay[m.unk];assert ls==st;row=np.zeros((c,st),np.uint8)
        for sem,ix,oo,fm in el: row[:,oo:oo+4]={'NORMAL':lambda:np.round(n[:,1:]*32767).astype('<i2').view(np.uint8).reshape(c,4),'TEXCOORD':lambda:np.ascontiguousarray(u[:,ix]).view(np.uint8).reshape(c,4),'TANGENT':lambda:tg,'COLOR':lambda:np.full((c,4),255,np.uint8)}[sem]()
        mo=np.repeat(C[None],c,0);mo[:,5:7]=p[:,1:]*(.1842/.1397);M.Q[k].append(row);M.R[k].append(mo);M.n[k]+=c;g.I=t.reshape(-1).astype(np.int64)+R0+k*SH;setlist(g);g.uvT=T;g.mod=True
    # spinning-blur disc follows the Caprice face instead of the deeper HSV one
    k=next(g.k for g in M.g if nm.get(g.m.mat)=='blur_lip');x=np.frombuffer(M.P[k][0].tobytes(),'<i2').reshape(-1,4).copy();sc,tr=next((g.sc,g.tr) for g in M.g if g.k==k);p=x[:,:3]/32767*sc+tr;r=np.hypot(p[:,1],p[:,2]);e=np.linspace(0,.1397,15);old=np.array([p[(r>=a)&(r<=b+1e-4),0].min() if ((r>=a)&(r<=b+1e-4)).any() else np.nan for a,b in zip(e[:-1],e[1:])]);mid=(e[1:]+e[:-1])/2;ok=~np.isnan(old);d=np.interp(r,mid[ok],(w['prof']-old)[ok]);d[r>.134]=0;p[:,0]=np.clip(p[:,0]+d,.0005,.95);x[:,:3]=np.round((p-tr)/sc*32767);M.P[k][0]=x.view(np.uint8).reshape(-1,8)
    for g in M.g:
        if g.k==k: g.mod=True
    M.sw={}
    for i,(n,b) in M.mats.items():
        if n in('rim','rim2','lip','hub','inner_rim'):
            b=bytearray(b);assert all(abs(struct.unpack_from('<f',b,o+12)[0]-1)<1e-6 for o in(217,261));c=(.075,.075,.079) if n!='inner_rim' else (.03,.03,.032);struct.pack_into('<3f',b,217,*c);struct.pack_into('<3f',b,261,.62,.625,.63);M.sw[n]=bytes(b)
    dk=lambda *v:(lambda x:(struct.pack_into('<3f',x,217,*v),bytes(x))[1])(bytearray(GLD));M.sw['valve_cap']=dk(.20,.20,.205);M.sw['lug']=dk(.02,.02,.021);r=emit(M);os.remove(dst+'.wtmp');print('wheel done, points',{k:int(v) for k,v in M.n.items()});return r
_d=zz.read(next(r for r in zz.namelist() if r.endswith('trunk_a.modelbin')));GLD=next(_d[b[4]:b[4]+b[5]] for b in blobs(_d) if b[0]=='MatI' and b[3]['Name']==b'painted_metal_smooth|trunkemblem_a')
tk=0;same=0;big=(0,)
t=dst+'.tmp'
for rel in zz.namelist():
    f=rel[:-9];inH=f in H
    if rel.endswith('_wheelLF.modelbin') and os.path.exists(out+'/wheel_slots.npz'): R[rel]=wheel(zz.read(rel));continue
    if not rel.endswith('.modelbin') or (not inH and any(w in rel for w in('/Wheels/','/Brakes/','Undercarriage/','_race','ProxyLOD','skeleton','wipers'))): continue
    raw=zz.read(rel);open(t,'wb').write(raw);M=load(t)
    if not M.g: continue
    e0=emit(M);same+=1
    if e0!=raw: print('NOT IDENTICAL',rel);NI=globals().get('NI',0)+1
    if ONLY and f.split('/')[-1] not in ONLY: continue
    N=Model.__new__(Model);open(t,'wb').write(e0);N.__init__(t)
    for x,y in zip(M.meshes,N.meshes): # an unedited rewrite must decode to the same geometry
        p,q=M.geo(x),N.geo(y);assert np.array_equal(p['pos'][p['tri']],q['pos'][q['tri']]),(rel,x.name)
    if f.endswith('bumperf_a'): # same gold for the front badge as the rear one
        b=[x for x in blobs(M.d) if x[0]=='MatI' and x[3]['Name']==b'metal_smooth|bumperfemblem_a'][0];x=M.d[b[4]:b[4]+b[5]];i=x.index(bytes.fromhex('8456949bf7'))+5;assert 0<struct.unpack_from('<f',x,i)[0]<=1;M.d=M.d[:b[4]+i]+struct.pack('<4f',.7157,.402,.0382,1)+M.d[b[4]+i+16:]
    if inH: patch(M,f,*H[f])
    # bright polished metal (the HSV's own exhaust-trim material) where the Caprice has chrome
    if inH: M.sw={q:ALU for q in('chrome','chrome|doorlf_a','chrome|bumperfemblem_a') if q=='chrome|bumperfemblem_a' or (f.split('/')[-1] in('headlightl_a','headlightr_a','taillightC_a','taillightR_a','taillightL_a','exhaust_a') and q=='chrome') or q=='chrome|doorlf_a'}
    if inH and f.split('/')[-1] in('taillightL_a','taillightR_a'): M.sw['lights_smooth_CH1_custom_headbr_a']=REV
    if inH and f.split('/')[-1] in('wingmirrorl_a','wingmirrorr_a'): M.sw['blkplastic_mgl']=BLK
    if inH and f.split('/')[-1] in('foglightl_a','foglightr_a'): M.sw['plastic_smooth']=BLK
    if inH and f.split('/')[-1] in('fenderssidemarkers_a','bumperRSideMarkers_a'): M.sw['chrome']=UND
    if inH and f.endswith('glassfenderssidemarkers_a'): M.sw['gls_ML_CH1_Custom']=AMB
    if inH and f.endswith('hood/hood_a'): M.sw['chrome|hoodbadge_a']=ALU;M.sw['frame|hoodbadge_a']=(lambda x:(struct.pack_into('<3f',x,217,.92,.58,.06),bytes(x))[1])(bytearray(GLD))
    k=0
    if '/plate/' in rel:
        M.coarse=True
        for g in M.g: g.tr=np.array([g.m.trans[0],np.round((g.m.trans[1]-.035)*256)/256,np.round((g.m.trans[2]+dz)*256)/256],g.tr.dtype);g.mod=True
    elif not inH or H[f][1]:
        THR=.004 if f.endswith('fenders_a') else -.006 if any(w in rel for w in('/hood/','engine','/Trunk/','trunk','SecondaryLights','primarylights')) else -.002
        for g in M.g:
            if g.m.mat<0 or M.mats[g.m.mat][0] not in (H[f][1] if inH else [M.mats[g.m.mat][0]]): continue
            q=M.geo(g.m);o=triout(q['pos'],q['tri'])
            if not o.any(): continue
            k+=int(o.sum());g.mod_t=True;I=g.I.reshape(-1,3)[~o].reshape(-1)
            if len(I)==0: hide(M,g);continue
            g.I=I
            if g.refs:
                a,c=g.L[:g.refs],g.L[g.refs:]
                if len(c)==len(a) and len(a): at=dict(zip(c.tolist(),a.tolist()));n=first(I);g.L=np.concatenate([np.array([at[q] for q in n.tolist()],np.int64),n]);g.refs=len(n)
                else: setlist(g)
    tk+=k
    if inH or k or '/plate/' in rel: R[rel]=emit(M);big=max(big,(sum(len(x) for x in [np.zeros(1)])and struct.unpack_from('<I',R[rel],next(b[4] for b in blobs(R[rel]) if b[0]=='VerB'))[0],f.split('/')[-1]))
os.remove(t);print('not identical:',globals().get('NI',0),'unedited rewrite ok for',same,'files; trimmed',tk,'; largest vertex buffer',big)
for rel in R:
    n=zz.getinfo(rel).file_size;d=bytearray(R[rel]);print('size',rel.split('/')[-1],'new',len(d),'original',n)
    if len(d)>n: TB=1;continue
    d+=b'\0'*(n-len(d));struct.pack_into('<I',d,12,n);R[rel]=bytes(d)
if 'TB' in globals(): raise SystemExit('TOO BIG')
# light sources: the HSV's red and reverse sources move into the Caprice's own lamps (same count, colours and switches)
LN=next(r for r in zz.namelist() if r.split('/')[-1]=='Lights.bin');ld=bytearray(zz.read(LN));RED,GLOW,PREV,PTAIL=(bytes.fromhex(h) for h in('e22fbf73','944691fb','d338a334','db9f5ce9'));qz=lambda v:[round(float(x)*256)/256 for x in v];LG={s:np.load(out+f'/ref28{s}.npz') for s in 'LR'};nx={'L':0,'R':0};mv=0;LED={s:np.load(out+'/led29.npz')[s] for s in 'LR'}
for i in range(125):
    o=1046+76*i;h=bytes(ld[o:o+4]);sc=struct.unpack_from('<I',ld,o+4)[0];p=struct.unpack_from('<3f',ld,o+12)
    if p[2]>-2: continue
    s='R' if p[0]>0 else 'L';t=None;dz=0
    if h==RED and sc==69: t=LED[s][nx[s]];nx[s]+=1;dz=1/64
    elif h==GLOW and sc==1: t=LG[s][f'LIGHTS{s}rev']+[0,0,.02];dz=1/64
    elif h==PREV and sc==1: t=LG[s][f'LIGHTS{s}rev']-[0,0,.02]
    elif h==PTAIL and sc==69: t=LG[s][f'LIGHTS{s}tail']-[0,0,.02]
    if t is None: continue
    t=qz(t);struct.pack_into('<3f',ld,o+12,*t);struct.pack_into('<3f',ld,o+44,t[0],t[1],t[2]+dz);mv+=1
assert nx=={'L':34,'R':34} and mv==74,(nx,mv);R[LN]=bytes(ld);print('light sources moved',mv)
print(inplace(src,dst,R));z=zipfile.ZipFile(dst);print('zip test',z.testzip(),'bytes',os.path.getsize(dst),'files changed',len(R))
