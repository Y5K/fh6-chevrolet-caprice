import struct,os,numpy as np
from dump import blobs
def skel(b):
    n,=struct.unpack_from('<H',b,0);p=2;r=[]
    for _ in range(n):
        l,=struct.unpack_from('<I',b,p);p+=4;nm=b[p:p+l].decode('latin1');p+=l
        par,a,c=struct.unpack_from('<3h',b,p);p+=6
        r.append((nm,par,np.frombuffer(b,'<f4',16,p).reshape(4,4).astype(float)));p+=64
    W=[]
    for nm,par,m in r: W.append(m if par<0 else m@W[par])
    return r,W
class Mesh: pass
def parse_mesh(x):
    m=Mesh();m.raw=x
    m.mat,=struct.unpack_from('<h',x,2);m.bone,m.lod,m.l1,m.l2=struct.unpack_from('<hHBB',x,8)
    m.head=x[:34];m.start,m.base,m.count,m.prims,m.acmr,m.refs,n=struct.unpack_from('<IiIIfII',x,34)
    m.list=np.frombuffer(x,'<u4',n,62);p=62+4*n
    m.unk,k=struct.unpack_from('<II',x,p);p+=8
    m.vbs=[struct.unpack_from('<4I',x,p+20*i) for i in range(k)];p+=20*k;m.mbuf,=struct.unpack_from('<i',x,p)
    m.tail=x[p:];m.scale=np.frombuffer(x[-32:-16],'<f4').astype(float);m.trans=np.frombuffer(x[-16:],'<f4').astype(float)
    return m
def layout(x):
    c,=struct.unpack_from('<H',x);p=2;nm=[]
    for _ in range(c):
        l,=struct.unpack_from('<I',x,p);nm.append(x[p+4:p+4+l].decode('latin1'));p+=4+l
    n,=struct.unpack_from('<H',x,p);p+=2;r=[];o={}
    for _ in range(n):
        sem,ix,slot,fmt=struct.unpack_from('<HHII',x,p);p+=20
        if slot==1: r.append((nm[sem],ix,o.get(1,0),fmt));o[1]=o.get(1,0)+4
    return r,o.get(1,0)
class Model:
    def __init__(s,path):
        d=s.d=open(path,'rb').read();s.B=blobs(d);s.meshes=[];s.vb={};s.mats={};s.lay={}
        for t,a,b,m,o,c,u in s.B:
            x=d[o:o+c];i=struct.unpack('<i',m['Id  '])[0] if 'Id  ' in m else None
            if t=='Skel': s.bones,s.W=skel(x)
            elif t=='MatI': s.mats[i]=(m['Name'].rstrip(b'\0').decode(),x)
            elif t=='VLay': s.lay[i]=layout(x)
            elif t=='IndB': n,sz,st=struct.unpack_from('<IIH',x);s.ib=np.frombuffer(x[16:16+sz],'<u4' if st==4 else '<u2').astype(np.int64)
            elif t=='VerB': n,sz,st=struct.unpack_from('<IIH',x);s.vb[i]=np.frombuffer(x[16:16+sz],np.uint8).reshape(n,st)
            elif t=='MBuf': s.mb=getattr(s,'mb',{});n,sz,st=struct.unpack_from('<IIH',x);s.mb[i]=np.frombuffer(x[16:16+sz],'<f2').reshape(n,-1)
            elif t=='Mesh': q=parse_mesh(x);q.name=m['Name'].rstrip(b'\0').decode();q.bb=np.frombuffer(m['BBox'][:24],'<f4');s.meshes.append(q)
    def geo(s,m):
        I=s.ib[m.start:m.start+m.count]+m.base
        v0,slot,st,off=m.vbs[0];P=s.vb[v0].reshape(-1)[off:].reshape(-1,st)
        u,idx=np.unique(I,return_inverse=True)
        p=np.frombuffer(P[u].tobytes(),'<i2').reshape(-1,4)/32767.0
        pos=p[:,:3]*m.scale[:3]+m.trans[:3];W=s.W[m.bone] if m.bone>=0 else np.eye(4)
        w=pos@W[:3,:3]+W[3,:3];r=dict(pos=w,tri=idx.reshape(-1,3),u=u,w=p[:,3])
        if len(m.vbs)>1:
            v1,_,st,off=m.vbs[1];Q=s.vb[v1].reshape(-1)[off:].reshape(-1,st)[u];r['raw1']=Q
            n=np.frombuffer(Q[:,:4].tobytes(),'<i2').reshape(-1,2)/32767.0;r['n']=np.column_stack([p[:,3],n])@W[:3,:3]
            el,ls=s.lay[m.unk];assert ls==Q.shape[1],(m.name,ls,Q.shape);r['uv']=np.zeros((len(Q),5,2));r['col']=None
            for sem,ix,o,fm in el:
                if sem=='TEXCOORD': r['uv'][:,ix]=np.frombuffer(Q[:,o:o+4].tobytes(),'<u2').reshape(-1,2)/65535.0
                if sem=='COLOR': r['col']=Q[:,o:o+4]
        return r
def ext_files(root):
    for dp,_,fs in os.walk(root+'/Scene'):
        for f in sorted(fs):
            rel=os.path.relpath(os.path.join(dp,f),root).replace('\\','/')
            if f.endswith('.modelbin') and '/exterior/' in rel.lower() and '_race' not in f and '__SLOD' not in f: yield rel
