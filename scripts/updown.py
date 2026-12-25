import sys;sys.path.insert(0,sys.argv[1]);from fz import *
for r in sys.argv[2:]:
    for f,ax,sg in(('Scene/_library/scene/HOL_HSVGTS_Alt_001/Scene/exterior/hood/hood_a',1,1),('Scene/Exterior/BumperR/bumperR_a',2,-1),('Scene/Exterior/Platform/body_a',1,1),('Scene/_library/scene/HOL_HSVGTS_Alt_001/Scene/exterior/windows/glassf_a',1,1)):
        M=Model(f'{r}/{f}.modelbin');m=next(m for m in M.meshes if m.mat>=0 and m.lod&2 and ('aint' in M.mats[m.mat][0] or 'GLASS' in M.mats[m.mat][0]) and abs(m.scale).max()>0);g=M.geo(m);p=g['pos'];t=g['tri'];c=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]])
        print(r[-6:],f.split('/')[-1],'outward normal share',round(float((g['n'][:,ax]*sg>0).mean()),2),'outward winding share (area)',round(float(np.clip(c[:,ax]*sg,0,None).sum()/np.abs(c[:,ax]).sum()),2))
