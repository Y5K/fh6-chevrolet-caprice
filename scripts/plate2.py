import sys,os,zipfile;sys.path.insert(0,sys.argv[1]);from fz import *
for p in sys.argv[2:4]:
    z=zipfile.ZipFile(p);print('==',os.path.basename(p))
    for r in z.namelist():
        if ('/plate/' in r) and r.endswith('.modelbin'):
            open(sys.argv[4],'wb').write(z.read(r));M=Model(sys.argv[4]);print(r)
            for m in M.meshes:
                g=M.geo(m);q=g['pos'];print('  ',m.mat,M.mats[m.mat][0] if m.mat>=0 else 'shadow','lod',m.lod,'bone',m.bone,'boneW',M.W[m.bone][3,:3].round(3),'tr',m.trans[:3].round(3),'sc',m.scale[:3].round(3),'z',q[:,2].min().round(3),q[:,2].max().round(3))
        elif 'plate' in r.lower(): print('other',r)
os.remove(sys.argv[4])
