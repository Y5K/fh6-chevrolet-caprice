import sys,zipfile,os;sys.path.insert(0,sys.argv[1]);from fz import *
a,b=[zipfile.ZipFile(p) for p in sys.argv[2:4]];t=sys.argv[4];ident=ch=mesh=bad=0
def L(z,r): open(t,'wb').write(z.read(r));return Model(t)
for r in a.namelist():
    if a.read(r)==b.read(r): ident+=1;continue
    ch+=1;x,y=L(a,r),L(b,r)
    for p,q in zip(x.meshes,y.meshes):
        mesh+=1;g,h=x.geo(p),y.geo(q)
        ok=all(np.array_equal(g[k][g['tri']],h[k][h['tri']]) for k in('pos','raw1') if k in g) and (p.mat,p.bone,p.lod,p.tail)==(q.mat,q.bone,q.lod,q.tail)
        bad+=not ok
os.remove(t);print('files identical',ident,'rewritten',ch,'meshes compared',mesh,'different',bad)
