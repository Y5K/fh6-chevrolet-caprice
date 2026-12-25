# which kept HSV pieces sit in the three spots where black bits show?
import sys,zipfile,os;sys.path.insert(0,sys.argv[1]);from fz import *
z=zipfile.ZipFile(sys.argv[2]);t=sys.argv[3]
BX={'under rear badge':((-.08,.74,-2.75),(.08,.80,-2.5)),'slot above strip':((-.5,.70,-2.75),(.5,.735,-2.5)),'under hood edge':((-.5,.56,2.15),(.5,.66,2.4))}
for r in z.namelist():
    if not r.endswith('.modelbin') or any(w in r for w in('_race','__SLOD','ProxyLOD','InteriorLOD','/Wheels/','/Brakes/')): continue
    open(t,'wb').write(z.read(r));M=Model(t)
    if not hasattr(M,'ib'): continue
    for m in M.meshes:
        if m.mat<0 or not m.lod&2 or m.count<=3: continue
        g=M.geo(m);T=g['pos'][g['tri']];lo,hi=T.min(1),T.max(1)
        for k,(a,b) in BX.items():
            i=((hi>np.array(a))&(lo<np.array(b))).all(1)
            if i.any(): print(k,'|',r.split('/')[-1],M.mats[m.mat][0],'tris',int(i.sum()),'z',lo[i][:,2].min().round(3),hi[i][:,2].max().round(3),'y',lo[i][:,1].min().round(3),hi[i][:,1].max().round(3))
os.remove(t)
