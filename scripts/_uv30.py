# glow mapping of the red LEDs as stored in the finished file, and the light sources against the LED cells. args S
import sys;S=sys.argv[-1];sys.path.insert(0,S+'/scripts');from fz import *;import zipfile,struct,numpy as np
z=zipfile.ZipFile(S+'/build/caprice30.zip')
for sd in 'LR':
    t=S+'/ss/uv30.modelbin';open(t,'wb').write(z.read(next(n for n in z.namelist() if n.endswith(f'/taillight{sd}_a.modelbin'))));M=Model(t)
    for m in M.meshes:
        if m.mat<0 or m.count<=3 or M.mats[m.mat][0]!='lights_smooth_CH1_custom_headbr': continue
        g=M.geo(m);i=np.unique(g['tri']);u=g['uv'][i];u=u if u.ndim==3 else u.reshape(len(i),-1,2);T_=np.frombuffer(m.tail[16:-32],'<f4').reshape(5,4);u=np.stack([u[:,j]*T_[j][[1,3]]+T_[j][[0,2]] for j in range(5)],1);a=u[:,0];apex=(np.abs(a-.5)<.004).all(1);edge=np.abs(a-.5).max(1).max();print(sd,'level mask',m.lod,'tris',m.count//3,'points',len(i),'at LED centre',int(apex.sum()),'bowl',int((np.abs(a-[.5,.075])<.004).all(1).sum()),'largest offset',round(float(edge),3),'same in set 3',bool(np.abs(u[:,3]-a).max()<.003))
d=z.read(next(n for n in z.namelist() if n.split('/')[-1]=='Lights.bin'));L=np.load(S+'/out/led30.npz');P=np.array([struct.unpack_from('<3f',d,1046+76*i+12) for i in range(125) if d[1046+76*i:1050+76*i].hex()=='e22fbf73' and struct.unpack_from('<I',d,1050+76*i)[0]==69]);print('red light sources',len(P),[('LR'[k],int((np.linalg.norm(P[:,None]-L['LR'[k]][None],axis=2).min(1)<.03).sum())) for k in(0,1)])
