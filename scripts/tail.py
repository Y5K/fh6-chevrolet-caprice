# behind the red lens: what does the full model have, and what does the built car have? args scripts out folder
import sys,os,collections,numpy as np;a=sys.argv[sys.argv.index('--')+1:];sys.path.insert(0,a[0]);from fz import *
from mathutils import Vector;from mathutils.bvhtree import BVHTree
Z=np.load(a[1]+'/rawslots.npz');ks=[k[:-2] for k in Z.files if k.endswith('|F')];print('tail kinds',{k:len(Z[k+'|F']) for k in ks if k.startswith('tail')})
def tree(T): return BVHTree.FromPolygons(T.reshape(-1,3).tolist(),np.arange(len(T)*3).reshape(-1,3).tolist())
RT=[];RL=[]
for k in ks: t=Z[k+'|q'][Z[k+'|F']];RT.append(t);RL+=[k]*len(t)
RT=np.concatenate(RT);raw=tree(RT);T=[];L=[]
for r,_,c in os.walk(a[2]+'/Scene'):
    for x in c:
        if not x.endswith('.modelbin') or any(w in r+x for w in('Wheels','_race','ProxyLOD','InteriorLOD','__SLOD','skeleton')): continue
        M=Model(r+'/'+x)
        for m in M.meshes:
            if m.mat>=0 and m.lod&2: g=M.geo(m);t=g['pos'][g['tri']];T.append(t);L+=[x[:-9]+'|'+M.mats[m.mat][0]]*len(t)
T=np.concatenate(T);new=tree(T);rng=np.random.default_rng(0)
for s in 'LR':
    t=Z[f'tail{s}|red|q'][Z[f'tail{s}|red|F']];c=t.mean(1);ar=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1);i=rng.choice(len(c),3000,p=ar/ar.sum());A=collections.Counter();Bc=collections.Counter()
    for d in(((-.7 if s=='L' else .7),.2,-1),((-1 if s=='L' else 1),.15,-.35)):
        d=Vector(d).normalized()
        for p in c[i]:
            for bv,lab,C in((raw,RL,A),(new,L,Bc)):
                o=Vector(p)+d*1.;red=0
                for _ in range(6):
                    h=bv.ray_cast(o,-d,1.6)
                    if h[0] is None: C['through red: nothing' if red else 'none']+=1;break
                    n=lab[h[2]]
                    if n.endswith('red') or n.endswith('gls_colored'): red=1;o=h[0]-d*.0003;continue
                    if red: C[n+(' front' if h[1].dot(d)>0 else ' BACK SIDE')+f' depth{min(9,int((Vector(p)-h[0]).length/.02))*2}cm']+=1
                    break
    print(s,'ORIGINAL',A.most_common(9));print(s,'BUILT',Bc.most_common(12))
