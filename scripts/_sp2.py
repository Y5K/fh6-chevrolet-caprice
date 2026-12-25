import sys,zipfile
S=sys.argv[-1];sys.path.insert(0,S+'/scripts');from fz import *
for lab,zp in(('orig',"D:/SteamLibrary/steamapps/common/ForzaHorizon6/media/Cars/HOL_HSVGTS_14.zip"),('v27',S+'/build/caprice27_ok.zip')):
    z=zipfile.ZipFile(zp)
    for w in('glassLTL_a','glassRTL_a','taillightLBulbs_a','taillightRBulbs_a','taillightCBulbs_a','taillightL_a'):
        n=next(x for x in z.namelist() if x.lower().endswith('/'+w.lower()+'.modelbin'));t=S+'/ss/_sp.modelbin';open(t,'wb').write(z.read(n));M=Model(t);print(lab,w,z.getinfo(n).file_size,[(M.mats[m.mat][0] if m.mat>=0 else None,'bone',getattr(m,'bone','?'),'lod',m.lod,'tris',m.count//3) for m in M.meshes])
