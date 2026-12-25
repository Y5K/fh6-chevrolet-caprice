# reads the finished file back and compares it with the design; lists what differs from version 31. args: S
import sys,zipfile,struct,numpy as np
S=sys.argv[-1];sys.path.insert(0,S+'/scripts');from fz import *;from mathutils.kdtree import KDTree
D=np.load(S+'/out/slots32.npz');z=zipfile.ZipFile(S+'/build/caprice32.zip');o=zipfile.ZipFile(S+'/build/caprice31_ok.zip')
print('files that differ from version 31:',[n.split('/')[-1] for n in z.namelist() if z.getinfo(n).CRC!=o.getinfo(n).CRC])
J={'headlightl_a':['chrB|chrome','grille|chrome'],'bumperf_a':['bodyD|paint','bumperF|paint'],'taillightL_a':['refaL|chrome','chrL|chrome','tailL|red','tailL|lamp','revL|lamp'],'taillightR_a':['refaR|chrome','chrR|chrome','tailR|red','tailR|lamp','revR|lamp','pilR|plastic'],'glassLTL_a':['revL|clear','revR|clear'],'body_a':['body|paint','body|chrome','refL|chrome','refR|chrome','chrf|chrome','undM|under'],'bumperR_a':['bumperR|paint','qrt|paint'],'grille_a':['grille|plastic','grins|plastic','body|plastic','inb|plastic','pilL|plastic'],'fenders_a':['fender|paint','ventp|paint','cowl|paint'],'doorhandlelf_a':['doorL|paint','doorR|paint','dhL|plastic','dhR|plastic'],'doorhandlelr_a':['rdoor|paint','bodyA|paint'],'hood_a':['hood|paint'],'skirtl_a':['sill|paint','bodyB|paint']}
for f,ks in J.items():
    t=S+'/ss/bk32.modelbin';d=z.read(next(n for n in z.namelist() if n.endswith('/'+f+'.modelbin')));open(t,'wb').write(d);M=Model(t);Q=[];lod={}
    for m in M.meshes:
        if m.mat<0: continue
        lod[(M.mats[m.mat][0],m.lod)]=m.count//3
        if not m.lod&2 or m.count<=3: continue
        g=M.geo(m);Q.append(g['pos'][g['tri']].reshape(-1,3))
    Q=np.concatenate(Q);kd=KDTree(len(Q));[kd.insert(q,i) for i,q in enumerate(Q)];kd.balance();w=[]
    for k in ks: P=np.unique(D[k+'|0|p'].reshape(-1,3),axis=0);w.append((k,round(float(max(kd.find(q)[2] for q in P))*1e3,3)))
    print(f,'worst distance mm',w)
    if f.startswith('taillight'):
        b=[x for x in blobs(d) if x[0]=='MatI' and x[3]['Name']==b'lights_smooth_CH1_custom_headbr_a'][0];v=d[b[4]:b[4]+b[5]];i=v.index(bytes.fromhex('8599b810012df54b720428f6bfa0c2fb0a4bb77d5d0bb9deb8c2'));print('   reverse lamp switch number',struct.unpack_from('<I',v,i+26)[0],'white texture','flatwhite' in v.decode('latin1'),'triangles per distance',{k[1]:c for k,c in lod.items() if k[0]=='lights_smooth_CH1_custom_headbr_a'})
