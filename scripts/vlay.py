import sys;sys.path.insert(0,sys.argv[1]);from fz import *
import collections
seen=collections.defaultdict(set)
def vl(x):
    n,=struct.unpack_from('<H',x);p=2;x0=x;nm=[]
    c,=struct.unpack_from('<H',x,0);p=4
    for _ in range(c): l,=struct.unpack_from('<I',x,p) if False else (struct.unpack_from('<I',x,p)[0],);nm.append(x[p+4:p+4+l].decode('latin1'));p+=4+l
    return nm,p
for dp,_,fs in os.walk(sys.argv[2]+'/Scene'):
    for f in fs:
        if not f.endswith('.modelbin'): continue
        M=Model(dp+'/'+f)
        V={struct.unpack('<I',b[3]['Id  '])[0]:M.d[b[4]:b[4]+b[5]] for b in M.B if b[0]=='VLay'}
        for m in M.meshes:
            if len(m.vbs)>1 and m.unk in V: seen[(m.vbs[1][2],V[m.unk].hex())].add(f+'|'+M.mats[m.mat][0]+f'|{m.l1}' if m.mat>=0 else f)
for (st,h),w in seen.items():
    x=bytes.fromhex(h);print('STRIDE',st,'users',len(w),sorted(w)[:7]);
    n=struct.unpack_from('<H',x)[0];p=2+0;print('   head',x[:4].hex())
    names=[];p=4
    print('   ',x[4:].hex(' ',4)[:760])
