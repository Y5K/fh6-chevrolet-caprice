import sys,zipfile,struct;sys.path.insert(0,sys.argv[1]);from fz import *
z=zipfile.ZipFile(sys.argv[2])
for f,names in(('trunk_a.modelbin',(b'painted_metal_smooth|trunkemblem_a',)),('Platform/body_a.modelbin',(b'Chrome',))):
    d=z.read(next(r for r in z.namelist() if r.endswith(f)))
    for b in blobs(d):
        if b[0]=='MatI' and b[3]['Name'] in names:
            m=d[b[4]:b[4]+b[5]];print(b[3]['Name'],len(m))
            for o in range(0,len(m)-3):
                if o%4==217%4:
                    v=struct.unpack_from('<f',m,o)[0]
                    if v==0 or 1e-4<abs(v)<1e4: print(o,round(v,4),end=' | ')
            print();print(bytes(c if 32<=c<127 else 46 for c in m).decode())
