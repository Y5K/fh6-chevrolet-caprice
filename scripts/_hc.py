import sys,numpy as np
S=sys.argv[-1];sys.path.insert(0,S+'/scripts');from cull import load,comps
from mathutils.bvhtree import BVHTree
R=load(S+'/out');Z=np.load(S+'/out/slots26.npz')
def ar(T): return np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2
for nm in('raw','file'):
    for k in('lamp','chrome'):
        for s in'LR':
            key=f'head{s}|{k}'
            if nm=='raw':
                if key not in R: print('no raw',key);continue
                q,F=R[key][:2];T=q[F]
            else: T=Z[key+'|0|p']
            n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);a=ar(T);print(nm,key,'tris',len(T),'area cm2',round(a.sum()*1e4,1),'x',T[:,:,0].min().round(3),T[:,:,0].max().round(3),'y',T[:,:,1].min().round(3),T[:,:,1].max().round(3),'z',T[:,:,2].min().round(3),T[:,:,2].max().round(3),'front-facing area',round(a[n[:,2]>0].sum()*1e4,1),'back',round(a[n[:,2]<=0].sum()*1e4,1))
            u,w=np.unique(np.round(T.reshape(-1,3)*1e4).astype(int),axis=0,return_inverse=True);c=comps(u/1e4,w.reshape(-1,3))
            if k=='lamp':
                for g in np.unique(c):
                    m=c==g
                    if a[m].sum()*1e4>1: print('    part tris',int(m.sum()),'cm2',round(a[m].sum()*1e4,1),'|x|',np.abs(T[m][:,:,0]).min().round(3),np.abs(T[m][:,:,0]).max().round(3),'y',T[m][:,:,1].min().round(3),T[m][:,:,1].max().round(3),'z',T[m][:,:,2].min().round(3),T[m][:,:,2].max().round(3),'front cm2',round(a[m&(n[:,2]>0)].sum()*1e4,1))
for s in'LR':
    for k in('hb%s|bulb','ind%s|amber','headglass%s|glass'):
        T=Z[(k%s)+'|0|p'];print(k%s,len(T),'x',T[:,:,0].min().round(3),T[:,:,0].max().round(3),'y',T[:,:,1].min().round(3),T[:,:,1].max().round(3),'z',T[:,:,2].min().round(3),T[:,:,2].max().round(3),'cm2',round(ar(T).sum()*1e4,1))
