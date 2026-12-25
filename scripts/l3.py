import sys,os,re,glob,struct,hashlib,numpy as np;S=sys.argv[1];sys.path.insert(0,S+'/scripts');from fz import *
np.set_printoptions(suppress=True,precision=3,linewidth=240)
A=S+'/hsv/Scene/_library/scene/HOL_HSVGTS_Alt_001/Scene/exterior/primarylights/';mm={}
for s in 'lr':
    M=Model(A+f'headlight{s}_a.modelbin');mm[s]=M
    for i,(n,x) in sorted(M.mats.items()):
        if re.search('light|gls',n): print(s,i,n,len(x),hashlib.md5(x).hexdigest()[:8],re.findall(rb'[ -~]{9,}',x)[:5])
for n in('lights_smooth_CH1_custom_head',):
    a,b=[next(x for k,x in mm[s].mats.values() if k==n) for s in 'lr'];print('LR differ at',[(i,a[i],b[i]) for i in range(min(len(a),len(b))) if a[i]!=b[i]][:40]);print(a.hex())
for tag,root in(('ORIG',S+'/hsv'),('MINE',S+'/x19')):
    for s in 'lr':
        for f in(f'headlight{s}_a',f'headlight{s}bulbs_a',f'foglight{s}_a'):
            q=glob.glob(root+'/**/'+f+'.modelbin',recursive=True)
            if not q: continue
            M=Model(q[0])
            for m in M.meshes:
                if m.mat<0 or not m.lod&1 or not re.search('light|ML_|colored',M.mats[m.mat][0]): continue
                g=M.geo(m);T=np.frombuffer(m.tail[16:-32],'<f4').reshape(5,4);uv=g['uv'];w=[(uv[:,j]*T[j][[1,3]]+T[j][[0,2]]) for j in range(5)];print(tag,f,M.mats[m.mat][0],len(g['tri']),'col',None if g['col'] is None else (g['col'].min(0),g['col'].max(0)),'uv0',w[0].min(0),w[0].max(0),'uv1',w[1].min(0),w[1].max(0),'uv4',w[4].min(0),w[4].max(0))
