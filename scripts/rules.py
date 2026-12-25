import sys,zipfile,collections,os;sys.path.insert(0,sys.argv[1]);from fz import *
t=sys.argv[4]
def scan(zp):
    z=zipfile.ZipFile(zp);C=collections.Counter();ex={}
    def n(k,v,e): C[k,v]+=1;ex.setdefault((k,v),e)
    for r in z.namelist():
        if not r.endswith('.modelbin'): continue
        d=z.read(r);open(t,'wb').write(d);M=Model(t);B=M.B
        n('total size field ok',struct.unpack_from('<I',d,12)[0]==len(d),r);n('blobs 4-aligned',all(b[4]%4==0 for b in B),r);n('blob gap<4',all(0<=B[i+1][4]-B[i][4]-B[i][5]<4 for i in range(len(B)-1)),r)
        if not hasattr(M,'ib'): continue
        N=len(M.vb[0]);n('VB0 = sum of others',N==sum(len(v) for k,v in M.vb.items() if k),r);n('VB0<65536',N<65536,r);n('IB fully used',len(M.ib)==sum(m.count for m in M.meshes),r)
        for m in M.meshes:
            e=(r.split('/')[-1],m.name,m.l1);I=M.ib[m.start:m.start+m.count];n('range ok',len(I)==m.count and I.max()<N and I.min()+m.base>=0 or m.vbs[0][3]==0,e)
            n('prims',m.prims*3==m.count,e);n('count0',m.count==0,e);n('zero scale',bool((m.scale[:3]==0).any()),e);n('finite',bool(np.isfinite(np.frombuffer(m.tail[16:],'<f4')).all()),e);n('base+off',m.base*8+m.vbs[0][3]==0,e)
            T=I.reshape(-1,3);n('collapsed triangles',bool(((T[:,0]==T[:,1])|(T[:,1]==T[:,2])|(T[:,0]==T[:,2])).any()),e)
            if m.refs: n('refs=unique',m.refs==len(np.unique(I)),e);n('list empty, has damage buffer',(len(m.list)==0,m.mbuf>=0),e)
            if len(m.list):
                fo=I[np.sort(np.unique(I,return_index=True)[1])]+m.base;n('list=2*refs',len(m.list)==2*m.refs,e);n('2nd half=drawn rows in order',np.array_equal(m.list[m.refs:],fo),e)
                n('list inside vertex buffer',int(m.list.max())<len(M.vb[m.vbs[1][0]]),e)
                if m.mbuf>=0: n('list inside damage data',int(m.list.max())<len(M.mb[m.mbuf]),e)
            if m.mbuf>=0 and len(m.vbs)>1: n('damage rows=VB rows',len(M.mb[m.mbuf])==len(M.vb[m.vbs[1][0]]),e)
            q=m.bb;lo,hi=m.trans[:3]-np.abs(m.scale[:3]),m.trans[:3]+np.abs(m.scale[:3]);n('bbox within quant box',bool((q[:3]>=lo-.01).all() and (q[3:]<=hi+.01).all()),e);n('bbox zero-size',bool((q[3:]-q[:3]==0).all()),e)
    return C,ex
a,_=scan(sys.argv[2]);b,ex=scan(sys.argv[3]);os.remove(t);bad=0
for k in sorted(set(a)|set(b),key=str):
    f='' 
    if k not in a: f='  <-- NEVER IN ORIGINAL '+str(ex[k]);bad+=1
    print(k,'orig',a[k],'new',b[k],f)
print('RULE BREAKS',bad)
