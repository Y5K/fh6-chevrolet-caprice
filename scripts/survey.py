import sys,struct,os
import numpy as np
sys.path.insert(0,sys.argv[1]); from dump import blobs
root=sys.argv[2]
def skel(b):
    n,=struct.unpack_from('<H',b,0);p=2;r=[]
    for _ in range(n):
        l,=struct.unpack_from('<I',b,p);p+=4;nm=b[p:p+l].decode('latin1');p+=l
        par,a,c=struct.unpack_from('<3h',b,p);p+=6
        m=np.frombuffer(b,'<f4',16,p).reshape(4,4).copy();p+=64;r.append((nm,par,m))
    return r,p
first=True
for dp,_,fs in os.walk(root+'/Scene'):
    for f in sorted(fs):
        if not f.endswith('.modelbin'): continue
        path=os.path.join(dp,f);rel=os.path.relpath(path,root).replace('\\','/')
        if '/interior' in rel.lower() and 'windows' not in rel.lower(): continue
        d=open(path,'rb').read();B=blobs(d)
        sk=next((d[b[4]:b[4]+b[5]] for b in B if b[0]=='Skel'),None)
        try: bones,p=skel(sk)
        except Exception as e: print(rel,'SKEL FAIL',e);bones=None
        if first and bones:
            first=False;print('skeleton',len(bones),'parsed',p,'of',len(sk))
            for i,(n,par,m) in enumerate(bones): print(' ',i,n,par,np.round(m[3,:3],3).tolist(),'' if np.allclose(m[:3,:3],np.eye(3),atol=1e-4) else 'ROT')
        mats={struct.unpack('<I',b[3]['Id  '])[0]:b[3]['Name'].rstrip(b'\0').decode() for b in B if b[0]=='MatI'}
        print('##',rel.replace('Scene/_library/scene/HOL_HSVGTS_Alt_001/Scene','~'),'MODL',d[B[-1][4]:B[-1][4]+B[-1][5]].hex() if B[-1][0]=='Modl' else '')
        print('   mats',mats)
        L=[]
        for t,a,b,m,o,c,u in B:
            if t!='Mesh':continue
            x=d[o:o+c];mid,=struct.unpack_from('<h',x,2);bone,lod,l1,l2=struct.unpack_from('<hHBB',x,8)
            bb=np.frombuffer(m['BBox'][:24],'<f4')
            if l1==0 and mid>=0: L.append(f"{m['Name'].rstrip(chr(0).encode()).decode()}|m{mid}|b{bone}|{x[14:28].hex()}|{np.round(bb,2).tolist()}")
        for l in L: print('    ',l)
        print('   streams',[(t,m['Id  '].hex(),struct.unpack_from('<IIHBB',d,o)+((struct.unpack_from('<I',d,o+12)[0],))) for t,a,b,m,o,c,u in B if t in('VerB','IndB','MBuf','SBuf')],'nLODmesh',sum(b[0]=='Mesh' for b in B),'other',sorted({b[0] for b in B}))
