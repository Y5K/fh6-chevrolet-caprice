import sys,collections,zipfile;sys.path.insert(0,sys.argv[1]);from fz import *
z0=zipfile.ZipFile(sys.argv[2]);z1=zipfile.ZipFile(sys.argv[3]);import tempfile
C=collections.Counter();ex={};S=collections.Counter()
def note(k,e): C[k]+=1;ex.setdefault(k,e)
for r in z0.namelist():
    if not r.endswith('.modelbin'): continue
    d=z0.read(r);B=blobs(d);end=0
    # layout rules in the ORIGINAL files
    gaps=[B[i+1][4]-(B[i][4]+B[i][5]) for i in range(len(B)-1)];S['gap '+str(sorted(set(gaps)))]+=1;S['tail gap '+str(len(d)-(B[-1][4]+B[-1][5]))]+=1;S['blob offsets mod16 '+str(sorted({b[4]%16 for b in B if b[0] in('VerB','IndB','MBuf')}))]+=1
    for b in B:
        if b[0] in('VerB','IndB','MBuf'):
            n,sz,st=struct.unpack_from('<IIH',d,b[4]);S[f'{b[0]} blob-size minus data {b[5]-sz-16} count*stride==size {n*st==sz}']+=1
    e=z1.read(r)
    if d==e: continue
    open(sys.argv[4],'wb').write(d);M0=Model(sys.argv[4]);open(sys.argv[4],'wb').write(e);M1=Model(sys.argv[4])
    for b0,b1 in zip(M0.B,M1.B):
        if b0[0] in('VerB','IndB','MBuf'):
            h0=d[b0[4]:b0[4]+16];h1=e[b1[4]:b1[4]+16]
            if h0[8:]!=h1[8:]: note('buffer header changed',(r,h0.hex(),h1.hex()))
    for m0,m1 in zip(M0.meshes,M1.meshes):
        if m1.raw==m0.raw: continue
        z=np.abs(m1.scale[:3]).max()==0;note('degenerate' if z else 'replaced',(r,m0.name))
        if not z and len(m1.list)!=2*m1.refs: note('list len',(r,m0.name))
        if not z and m1.mbuf!=m0.mbuf: note('mbuf',(r,))
        if m1.head!=m0.head: note('head',(r,))
        if not np.isfinite(np.frombuffer(m1.tail[16:],'<f4')).all(): note('nan',(r,m0.name))
        if not z and m1.start+m1.count>len(M1.ib): note('ib',(r,))
# original mesh conventions
for r in z0.namelist():
    if not r.endswith('.modelbin'): continue
    open(sys.argv[4],'wb').write(z0.read(r));M=Model(sys.argv[4])
    if not hasattr(M,'ib'): continue
    n0=len(M.vb.get(0,[]))
    S['VB0 count == sum of others '+str(n0==sum(len(v) for k,v in M.vb.items() if k))]+=1
    for m in M.meshes:
        if m.refs: 
            I=M.ib[m.start:m.start+m.count];S['refs==unique idx '+str(m.refs==len(np.unique(I)))]+=1;S['2nd half same '+str(np.array_equal(m.list[:m.refs],m.list[m.refs:]))]+=1
            S['max refs bucket '+str(min(9,m.refs//4000))]+=1
        S['zero scale '+str(bool((m.scale[:3]==0).any()))]+=1;S['count0 '+str(m.count==0)]+=1
        if m.count: S['idx>65535 '+str(int(M.ib[m.start:m.start+m.count].max())>65535)]+=1
for r in ('Scene/Exterior/Platform/body_a.modelbin',):
    open(sys.argv[4],'wb').write(z1.read(r));M=Model(sys.argv[4]);print('NEW body',{k:len(v) for k,v in M.vb.items()},'ib',len(M.ib),'max refs',max(m.refs for m in M.meshes),'max count',max(m.count for m in M.meshes))
print('NEW conventions broken:');[print('  ',k,v,ex[k]) for k,v in C.items()]
print('ORIGINAL conventions:');[print('  ',k,v) for k,v in sorted(S.items())]
os.remove(sys.argv[4])
