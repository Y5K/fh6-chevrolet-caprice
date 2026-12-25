import sys,numpy as np;sys.path.insert(0,sys.argv[1]);from fz import *
np.set_printoptions(suppress=True,linewidth=230,precision=4)
M=Model(sys.argv[2])
for t,a,b,m,o,c,u in M.B:
    if t in('MBuf','Mrph','Modl','VLay','Skel') : print(t,a,b,o,c,{k:(v[:60] if isinstance(v,bytes) else v) for k,v in m.items()},M.d[o:o+min(c,48)].hex())
print(sorted({x[0] for x in M.B}))
for k,v in M.mb.items(): print('mbuf',k,v.shape,'min',v.min(0),'max',v.max(0))
for k,v in M.lay.items(): print('layout',k,v)
for m in M.meshes[:11]:
    g=M.geo(m);D=m.vbs[0][3]//8;r=g['u'];mb=M.mb[m.mbuf][r].astype(float);p=g['pos'];rad=np.hypot(p[:,1],p[:,2])
    print('---',M.mats[m.mat][0],m.scale,m.trans,'unk',m.unk,'tail',m.tail[:16].hex(),'morph min',mb.min(0),'max',mb.max(0))
    i=np.argsort(rad)[np.linspace(0,len(p)-1,9).astype(int)]
    for j in i: print('   p',p[j],'r %.4f'%rad[j],'mb',mb[j],'col',None if g['col'] is None else g['col'][j])
    print('  uvT',np.frombuffer(m.tail[16:-32],'<f4').reshape(-1,4))
