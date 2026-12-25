import sys,os,zipfile,collections;sys.path.insert(0,sys.argv[1]);from fz import *
root,npz=sys.argv[2:4]
Z=np.load(npz);print('--- Caprice triangles per slot, 4 detail levels')
for s in sorted({k.rsplit('|',2)[0] for k in Z.files}): print(' ',s,[len(Z[f'{s}|{l}|p']) for l in range(4)])
E='Scene/Exterior/';X='Scene/_library/scene/HOL_HSVGTS_Alt_001/Scene/exterior/'
print('--- original files: vertices, materials, bones, buffer strides')
for f in(E+'Platform/body_a',X+'doors/doorhandlelf_a',X+'doors/doorhandlelr_a',X+'fenders/fenders_a',X+'bumperf/grille_a',X+'bumperf/bumperf_a',E+'BumperR/bumperR_a',E+'Trunk/trunk_a',X+'hood/hood_a',X+'hood/hoodliner_a',X+'sideskirts/skirtl_a',E+'SecondaryLights/taillightC_a',X+'windows/glasslf',X+'primarylights/glasslhl_a'):
    M=Model(f'{root}/{f}.modelbin');print(f.split('/')[-1],os.path.getsize(f'{root}/{f}.modelbin'),'verts',len(M.vb[0]),'idx',len(M.ib),'MBuf',{k:v.shape for k,v in M.mb.items()})
    d=collections.OrderedDict()
    for m in M.meshes:
        if m.mat>=0: d.setdefault((M.mats[m.mat][0],m.bone,m.vbs[1][0],m.vbs[1][2]),[]).append((m.l1 if not m.lod&2 else 'S',m.count//3,len(m.list)))
    for k,v in d.items(): print('   ',k,v)
