import sys,struct,os,zipfile,numpy as np
a=sys.argv[sys.argv.index('--')+1:];sys.path.insert(0,a[0]);from fz import *;from carzip import rebuild
from mathutils.kdtree import KDTree
root,out,src,dst=a[1:5];E='Scene/Exterior/';X='Scene/_library/scene/HOL_HSVGTS_Alt_001/Scene/exterior/';I1='Scene/_library/scene/HOL_HSVGTS_Alt_001/Scene/interior/interiorwindows/'
Z=np.load(out+'/slots.npz')
# file -> ({(bone, material name): [slot|kind]}, materials left as they are)
H={E+'Platform/body_a':({(1,'carPaint'):['body|paint'],(1,'plastic_mgl'):['body|plastic'],(1,'Chrome'):['body|chrome']},['frame','undercarriage']),
 E+'BumperR/bumperR_a':({(1,'carPaint'):['bumperR|paint']},['frame','undercarriage']),
 E+'Trunk/trunk_a':({(46,'carPaint'):['trunk|paint'],(46,'chrome|trunkbadge_a'):['trunk|chrome'],(46,'frame|trunkbadge_a'):['trunk|plastic']},[]),
 X+'bumperf/bumperf_a':({(1,'carPaint'):['bumperF|paint'],(1,'plastic_mgl'):['bumperF|plastic','bumperF|chrome']},[]),
 X+'fenders/fenders_a':({},['backfacinggeo','undercarriage']),
 X+'hood/hood_a':({(27,'carPaint'):['hood|paint']},[]),
 X+'doors/doorhandlelf_a':({(b,m+'|doorlf_a'):[f'door{s}|{k}'] for b,s in((15,'L'),(17,'R')) for m,k in(('carpaint','paint'),('chrome','chrome'),('blkplastic_mgl','plastic'))},[]),
 X+'windows/glassf_a':({(1,'GLASS'):['glassF|glass']},[]),X+'windows/glasslf':({(15,'gls_window'):['glassDL|glass']},[]),X+'windows/glassrf':({(17,'gls_window'):['glassDR|glass']},[]),
 X+'windows/glasslm_a':({(1,'gls_window'):['glassQL|glass']},[]),X+'windows/glassrm_a':({(1,'gls_window'):['glassQR|glass']},[]),E+'Windows/glassr_a':({(1,'gls_window'):['glassR|glass']},[])}
for s in 'LR':
    l=s.lower();H[X+f'primarylights/headlight{l}_a']=({(1,'chrome'):[f'head{s}|chrome'],(1,'lights_smooth_CH1_custom_head'):[f'head{s}|lamp']},[])
    H[X+f'primarylights/glass{l}hl_a']=({(1,'gls_clear'):[f'headglass{s}|glass']},[])
    H[E+f'SecondaryLights/taillight{s}_a']=({(1,'chrome'):[f'tail{s}|chrome'],(1,'gls_colored'):[f'tail{s}|red'],(1,'lights_smooth_CH1_custom_headbr'):[f'tail{s}|lamp']},[])
    for f in(X+f'doors/wingmirror{l}_a',X+f'primarylights/foglight{l}_a',X+f'primarylights/foglight{l}bulbs_a',X+f'primarylights/headlight{l}bulbs_a',X+f'primarylights/glass{l}fl_a',E+f'SecondaryLights/glass{s}TL_a',E+f'SecondaryLights/taillight{s}Bulbs_a',I1+f'glass{l}fint',I1+f'glass{l}mint_a'): H[f]=({},[])
for f in(E+'Trunk/wing_a',E+'BumperR/bumperRSideMarkers_a',E+'BumperR/glassBumperRSideMarkers_a',E+'Chassis/exhaust_a',E+'SecondaryLights/glassCTL_a',E+'SecondaryLights/taillightC_a',E+'SecondaryLights/taillightCBulbs_a',E+'SecondaryLights/taillightCHMSL_a',E+'Windows/glassT_a',
 X+'bumperf/grille_a',X+'fenders/fenderssidemarkers_a',X+'fenders/glassfenderssidemarkers_a',X+'sideskirts/skirtl_a',X+'doors/doorhandlelr_a',I1+'glassfint_a',I1+'glassrint_a','Scene/Interior/interiorwindows/glassTInt_a'): H[f]=({},[])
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
    P=[];N=[]
    for s in names:
        P.append(Z[f'{s}|{lod}|p']);N.append(Z[f'{s}|{lod}|n'])
    P,N=np.concatenate(P),norm(np.concatenate(N));fn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);ok=np.linalg.norm(fn,axis=1)>1e-10;P,N,fn=P[ok],N[ok],norm(fn[ok])
    fl=(fn*N.mean(1)).sum(1)<0;P[fl]=P[fl][:,::-1];N[fl]=N[fl][:,::-1]
    paint=names[0].endswith('paint');ch=np.zeros(len(P),int)
    if paint: ch=RC[near(P.mean(1),norm(N.mean(1)))]
    key=np.column_stack([np.round(P.reshape(-1,3)*20000),np.round(N.reshape(-1,3)*60),np.repeat(ch,3)]).astype(int)
    _,i,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);p,n,c=P.reshape(-1,3)[i],N.reshape(-1,3)[i],np.repeat(ch,3)[i]
    ax=np.abs(n).argmax(1);bx=np.where((ax==0)[:,None],p[:,[2,1]],np.where((ax==1)[:,None],p[:,[0,2]],p[:,[0,1]]))
    l=np.einsum('ni,nij->nj',np.column_stack([p,np.ones(len(p))]),AF[c]) if paint else bx*.1
    t=norm(np.cross(np.where((ax==1)[:,None],[[0,0,1.]],[[0,1.,0]]),n))
    return dict(p=p,n=n,uv=np.stack([bx*2,bx*2,None if False else bx*0,l,bx*2],1),t=t,tri=inv.reshape(-1,3),d=RM[near(p,n,4)] if paint and lod==0 else np.zeros((len(p),8),'<f2'))
LV={'S':0,0:0,1:1,2:2,3:2,4:3,5:3}
def patch(f,spec,keep):
    M=Model(f'{root}/{f}.modelbin');d=M.d;name={i:n for i,(n,_) in M.mats.items()}
    data=[bytearray(d[b[4]:b[4]+b[5]]) for b in M.B];bbs={};mi=[i for i,b in enumerate(M.B) if b[0]=='Mesh'];buf={}
    for i,b in enumerate(M.B):
        if b[0] in('VerB','IndB','MBuf'): buf[b[0],struct.unpack('<i',b[3]['Id  '])[0]]=i
    app={k:[] for k in buf};cnt={k:struct.unpack_from('<I',data[i],0)[0] for k,i in buf.items()};box={};done={};stat=0
    for (bone,mn),sl in spec.items():
        o=M.W[bone][3,:3];p=np.concatenate([Z[f'{s}|0|p'].reshape(-1,3) for s in sl])-o;lo,hi=box.get(bone,(p.min(0),p.max(0)));box[bone]=(np.minimum(lo,p.min(0)),np.maximum(hi,p.max(0)))
    lodk=lambda m:'S' if m.lod&2 or m.lod&1 else min(m.l1,5)
    shadow={}
    def setmesh(i,m,**k):
        x=data[i];n=len(m.list);h=bytearray(m.head);ls=k.get('list',m.list)
        body=struct.pack('<IiIIfII',k['start'],k['base'],k['count'],k['count']//3,.7,len(ls)//2,len(ls))+np.asarray(ls,'<u4').tobytes()+struct.pack('<II',m.unk,len(m.vbs))
        for v,o in zip(m.vbs,k['off']): body+=struct.pack('<5I',v[0],v[1],v[2],o,0)
        tl=bytearray(m.tail)
        if 'uvT' in k: tl[16:-32]=k['uvT'].astype('<f4').tobytes()
        tl[-32:]=np.array([*k['sc'],0,*k['tr'],0],'<f4').tobytes();data[i]=h+body+tl;bbs[i]=np.concatenate([np.array(k['tr'])-k['sc'],np.array(k['tr'])+k['sc']])
    for i,m in zip(mi,M.meshes):
        L=lodk(m);nm=name.get(m.mat);sl=spec.get((m.bone,nm))
        if nm in keep: continue
        if m.mat>=0 and sl and (m.bone,nm,L) not in done:
            v=verts(sl,LV[L]);n=len(v['p']);lo,hi=box[m.bone];sc=(hi-lo)/2+1e-4;tr=(hi+lo)/2;o=M.W[m.bone][3,:3]
            vb=m.vbs[1][0];st=m.vbs[1][2];src=M.geo(m)
            R0=cnt['VerB',0]+sum(len(x) for x in app['VerB',0]);Rk=cnt['VerB',vb]+sum(len(x) for x in app['VerB',vb])
            q=np.round(np.column_stack([(v['p']-o-tr)/sc,v['n'][:,0]])*32767).clip(-32767,32767).astype('<i2');app['VerB',0].append(q)
            T=np.zeros((5,4));u=np.zeros((n,5,2),'<u2');s0=np.frombuffer(m.tail[16:-32],'<f4').reshape(5,4);w=src['pos'][:,1]+.5*src['n'][:,1];ao=src['uv'][w.argmax(),2]
            for j in range(5):
                if j==2: T[j]=s0[j];u[:,j]=np.round(ao*65535);continue
                a0,a1=v['uv'][:,j].min(0),v['uv'][:,j].max(0);r=np.maximum(a1-a0,1e-5);T[j]=[a0[0],r[0],a0[1],r[1]];u[:,j]=np.round((v['uv'][:,j]-a0)/r*65535)
            tg=q10(v['t'],3).astype('<u4').view(np.uint8).reshape(n,4);el,ls=M.lay[m.unk];assert ls==st;row=np.zeros((n,st),np.uint8)
            for sem,ix,oo,fm in el:
                row[:,oo:oo+4]={'NORMAL':lambda:np.round(v['n'][:,1:]*32767).astype('<i2').view(np.uint8).reshape(n,4),'TEXCOORD':lambda:np.ascontiguousarray(u[:,ix]).view(np.uint8).reshape(n,4),'TANGENT':lambda:tg,'COLOR':lambda:np.median(src['col'],axis=0).astype(np.uint8)}[sem]()
            app['VerB',vb].append(row)
            if m.mbuf>=0:
                have=cnt['MBuf',m.mbuf]+sum(len(x) for x in app['MBuf',m.mbuf]);assert have==Rk,(f,'mbuf',have,Rk);app['MBuf',m.mbuf].append(v['d'].astype('<f2'))
            s=cnt['IndB',0]+sum(len(x) for x in app['IndB',0]);app['IndB',0].append((v['tri'].reshape(-1)+R0).astype('<u4'));r=np.arange(R0,R0+n)
            setmesh(i,m,start=s,base=Rk-R0,count=v['tri'].size,off=[(R0-Rk)*8,0],sc=sc,tr=tr,uvT=T,list=np.concatenate([r,r]) if len(m.list) else m.list)
            done[m.bone,nm,L]=1;stat+=v['tri'].shape[0] if L=='S' else 0;shadow.setdefault((m.bone,L),[]).append((s,v['tri'].size,R0,Rk,m.mbuf,sc,tr))
        elif m.mat<0 and shadow.get((m.bone,L)):
            c=shadow[m.bone,L];z=[x for x in c if x[4]==m.mbuf]
            if z:
                x=z[0];c.remove(x);setmesh(i,m,start=x[0],base=x[3]-x[2],count=x[1],off=[(x[2]-x[3])*8],sc=x[5],tr=x[6]);continue
            setmesh(i,m,start=m.start,base=m.base,count=m.count,off=[v[3] for v in m.vbs],sc=np.zeros(3),tr=np.zeros(3))
        elif m.mat<0 and keep and not spec: pass
        else: setmesh(i,m,start=m.start,base=m.base,count=m.count,off=[v[3] for v in m.vbs],sc=np.zeros(3),tr=np.zeros(3))
    for k,i in buf.items():
        if app[k]:
            st=struct.unpack_from('<H',data[i],8)[0];n0,sz=struct.unpack_from('<II',data[i]);ad=b''.join(x.tobytes() for x in app[k]);n=n0+len(ad)//st;data[i]=bytearray(data[i][:16+sz]+ad+data[i][16+sz:]);struct.pack_into('<II',data[i],0,n,n*st)
    hs=struct.unpack_from('<I',d,8)[0];o=bytearray(d[:hs])
    for i,(b,x) in enumerate(zip(M.B,data)):
        while len(o)%4: o.append(0)
        struct.pack_into('<3I',o,20+i*24+12,len(o),len(x),len(x));o+=x
        if i in bbs:
            e=20+i*24;mc=struct.unpack_from('<H',o,e+6)[0];mo=struct.unpack_from('<I',o,e+8)[0]
            for k in range(mc):
                p=mo+k*8
                if o[p:p+4][::-1]==b'BBox': struct.pack_into('<6f',o,p+struct.unpack_from('<H',o,p+6)[0],*bbs[i])
        if b[0]=='Modl' and spec:
            y=[(M.W[k][3,:3]+v[0],M.W[k][3,:3]+v[1]) for k,v in box.items()];mc=b[2];e=20+i*24;mo=struct.unpack_from('<I',o,e+8)[0]
            q=mo+struct.unpack_from('<H',o,mo+6)[0]
            if o[mo:mo+4][::-1]==b'BBox': struct.pack_into('<6f',o,q,*np.min([z[0] for z in y],0),*np.max([z[1] for z in y],0))
    while len(o)%4: o.append(0)
    struct.pack_into('<I',o,12,len(o));miss=[k for k in spec if (*k,'S') not in done];print(f.split('/')[-1],'tris',stat,'LODs',sorted({str(k[2]) for k in done}),'MISSING' if miss else '',miss or '');return bytes(o)
R={f+'.modelbin':patch(f,*v) for f,v in H.items()}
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
        if (x-q).dot(n)>THR and bv.ray_cast(x+w*.004,w,3)[0] is None: r[i]=True
    return r
hit=bv.ray_cast(Vector((0,.44,-4)),Vector((0,0,1)))[0];dz=(hit.z-.002)-(-2.54);print('plate surface z',round(hit.z,3),'shift',round(dz,3))
def trim(b,plate):
    t=out+'/t.modelbin';open(t,'wb').write(b);M=Model(t);d=bytearray(b);k=0;n=0
    ibo=next((x[4]+16 for x in M.B if x[0]=='IndB'),None);st=4 if ibo and struct.unpack_from('<H',b,ibo-8)[0]==4 else 2;mi=[x for x in M.B if x[0]=='Mesh']
    for m,x in zip(M.meshes,mi):
        if plate:
            e=x[4]+x[5]-8;struct.pack_into('<f',d,e,struct.unpack_from('<f',d,e)[0]+dz);continue
        if m.count==0 or np.abs(m.scale[:3]).max()==0: continue
        nm=M.mats[m.mat][0].lower() if m.mat>=0 else ''
        if M.new and nm in M.new: continue
        g=M.geo(m);o=outside(g['pos'])[g['tri']].any(1);n+=len(o);k+=o.sum()
        for j in np.nonzero(o)[0]:
            a=ibo+(m.start+3*j)*st;d[a+st:a+3*st]=d[a:a+st]*2
    return bytes(d),k,n
zz=zipfile.ZipFile(src);tk=tn=0;Model.new=None
for rel in zz.namelist():
    f=rel[:-9]
    if not rel.endswith('.modelbin') or any(w in rel for w in('/Wheels/','/Brakes/','Undercarriage/','_race','ProxyLOD','skeleton','wipers')): continue
    if f in H and not H[f][1]: continue
    b=R.get(rel) or zz.read(rel);Model.new={k[1].lower() for k in H[f][0]}|{''} if f in H and H[f][0] else None
    THR=.004 if f.endswith('fenders_a') else -.002
    b,k,n=trim(b,'/plate/' in rel);tk+=k;tn+=n
    if k or '/plate/' in rel: R[rel]=b
    if k>50: print('  trimmed',f.split('/')[-1],k,'of',n)
os.remove(out+'/t.modelbin');print('trimmed total',tk,'of',tn)
os.makedirs(out+'/built',exist_ok=True)
for f,b in R.items(): p=f'{out}/built/{f}';os.makedirs(os.path.dirname(p),exist_ok=True);open(p,'wb').write(b)
print(rebuild(src,dst,R));z=zipfile.ZipFile(dst);print('zip test',z.testzip(),'MB',round(os.path.getsize(dst)/1e6,1),'files changed',len(R))
