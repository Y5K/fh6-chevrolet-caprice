import sys,zipfile,os
S=sys.argv[-1];sys.path.insert(0,S+'/scripts');from fz import *
O=zipfile.ZipFile("D:/SteamLibrary/steamapps/common/ForzaHorizon6/media/Cars/HOL_HSVGTS_14.zip");N=zipfile.ZipFile(S+'/build/caprice27_ok.zip')
for w in('wing_a','grille_a','glassLTL_a','glassCTL_a','taillightCBulbs_a','taillightLBulbs_a','taillightRBulbs_a','headlightl_a','headlightr_a','doorhandlelf_a','doorhandlelr_a','hoodliner_a','enginebay_a','glassr_a','glassBumperRSideMarkers_a','bumperRSideMarkers_a','taillightCHMSL_a','body_a','taillightC_a','taillightL_a','bumperR_a','trunk_a'):
    n=next(x for x in N.namelist() if x.lower().endswith('/'+w.lower()+'.modelbin'));t=S+'/ss/_sp.modelbin'
    for lab,z in(('orig',O),('now',N)):
        open(t,'wb').write(z.read(n));M=Model(t);r={}
        for m in M.meshes:
            if m.mat>=0 and m.lod&2: k=(M.mats[m.mat][0],m.bone if hasattr(m,'bone') else '?');r[k]=r.get(k,0)+m.count//3
        print(w,lab,z.getinfo(n).file_size,n.split('/')[1] if lab=='orig' else '',r)
