import sys,zipfile,numpy as np
S,Z,O=sys.argv[-3:];sys.path.insert(0,S+'/scripts');from fz import *
for nm,zp in(('new',Z),('orig',O)):
    z=zipfile.ZipFile(zp)
    for r in z.namelist():
        if '/plate/' not in r or not r.endswith('.modelbin'): continue
        open(S+'/out/pl.modelbin','wb').write(z.read(r));M=Model(S+'/out/pl.modelbin')
        for m in M.meshes:
            if m.count>3: p=M.geo(m)['pos'];print(nm,r.split('/')[-1],'bone',m.bone if hasattr(m,'bone') else '?', 'lod',m.lod,p.min(0).round(3),p.max(0).round(3))
