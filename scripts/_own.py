# is any of the published design data taken from the game's car? compares corner positions. args S set
import sys,os,numpy as np;S,sl=sys.argv[-2:];sys.path.insert(0,S+'/scripts');from fz import *
V=set();n=0
for r,d,fs in os.walk(S+'/hsv'):
    for f in fs:
        if f.endswith('.modelbin'):
            try: M=Model(os.path.join(r,f))
            except Exception: continue
            for m in M.meshes:
                if m.mat<0 or not m.lod&2: continue
                try: g=M.geo(m);V.update(map(tuple,np.round(g['pos']*1e4).astype(int)));n+=1
                except Exception: pass
Z=np.load(f'{S}/out/{sl}.npz');print('game meshes',n,'corners',len(V));bad=[]
for k in Z.files:
    if k.endswith('|0|p') or k.endswith('|q'):
        p=np.unique(np.round(Z[k].reshape(-1,3)*1e4).astype(int),axis=0);h=sum(tuple(x) in V for x in p)
        if len(p) and h/len(p)>.05: bad.append((k,h,len(p)))
print(sl,'parts that match the game model:',bad or 'none')
