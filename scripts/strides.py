import sys;sys.path.insert(0,sys.argv[1]);from fz import *
import collections
c=collections.Counter()
for rel in ext_files(sys.argv[2]):
    M=Model(sys.argv[2]+'/'+rel)
    for m in M.meshes:
        for s in m.vbs[1:]:
            v=M.vb[s[0]]; k=(s[1],s[2],v.shape[1]); c[k]+=1
            if s[2]!=v.shape[1] and c[k]<3: print(rel,m.name,m.mat,s,v.shape,'lod',m.l1)
print(c)
