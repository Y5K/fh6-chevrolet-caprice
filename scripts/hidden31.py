# faces that no outside or inside view can reach; doors, bonnet, boot and all glass count as open. args S set slot
import sys,time,numpy as np;from mathutils import Vector;from mathutils.bvhtree import BVHTree
S,sl,slot=sys.argv[-3:];Z=np.load(f'{S}/out/{sl}.npz');T0=time.time();P,own=[],[]
OPEN=('door','rdoor','hdl','dh','glass','trunk','hood','orn','tail','rev','headglass','ind','hb','mir','vent')
for k in Z.files:
    if not k.endswith('|0|p'): continue
    s,kd=k.split('|')[:2]
    if s.startswith(OPEN) or kd in('glass','red','clear','amber','bulb','lamp'): continue
    P.append(Z[k].astype(float));own+=[(s+'|'+kd,i) for i in range(len(Z[k]))]
P=np.concatenate(P);g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);L=np.linalg.norm(g,axis=1);nk=np.array([o[0] for o in own]);N=np.concatenate([Z[k].astype(float).mean(1) for k in [k[:-1]+'n' for k in Z.files if k.endswith('|0|p') and not k.split('|')[0].startswith(OPEN) and k.split('|')[1] not in('glass','red','clear','amber','bulb','lamp')]])
f=(g*N).sum(1)<0;g[f]*=-1;fn=g/np.maximum(L,1e-12)[:,None];T=BVHTree.FromPolygons(P.reshape(-1,3).tolist(),np.arange(len(P)*3).reshape(-1,3).tolist())
i=np.arange(500)+.5;ph=np.arccos(1-2*i/500);th=np.pi*(1+5**.5)*i;DR=np.column_stack([np.cos(th)*np.sin(ph),np.cos(ph),np.sin(th)*np.sin(ph)]);rng=np.random.default_rng(1);DR=DR[rng.permutation(500)]
W=np.array([[1/3,1/3,1/3],[.92,.04,.04],[.04,.92,.04],[.04,.04,.92],[.48,.48,.04],[.04,.48,.48],[.48,.04,.48]]);hid=[];idx=np.nonzero(nk==slot)[0]
def free(o,d): # a view line is blocked only by faces that show their front to the viewer
    o=Vector(o);d=Vector(d);r=6.
    for _ in range(12):
        h=T.ray_cast(o,d,r)
        if h[0] is None: return True
        if fn[h[2]]@np.array(d)>0: return False
        o=h[0]+d*2e-5
    return False
for t in idx:
    if L[t]<1e-10: hid.append(True);continue
    ds=DR[DR@fn[t]>.02];ps=W@P[t]+fn[t]*3e-5;hid.append(not any(free(p,d) for d in ds for p in ps))
    if time.time()-T0>85: print(slot,'stopped early at',len(hid),'of',len(idx));break
hid=np.array(hid+[False]*(len(idx)-len(hid)));k=slot+'|0';p,n=Z[k+'|p'],Z[k+'|n'];pc=lambda p,n:len(np.unique(np.round(np.column_stack([p.reshape(-1,3)*2e4,n.reshape(-1,3)*60])).astype(int),axis=0));print(slot,'never seen',int(hid.sum()),'of',len(hid),'points',pc(p,n),'->',pc(p[~hid],n[~hid]),'area cm2',round(float(L[idx][hid].sum()/2*1e4)),'seconds',round(time.time()-T0));np.save(f"{S}/out/hid31_{slot.replace('|','_')}.npy",hid)
