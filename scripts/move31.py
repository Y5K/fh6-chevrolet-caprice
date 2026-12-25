# whole pieces of the body go, unchanged, to files that have room. args S in out
import sys,numpy as np;from mathutils import Vector;from mathutils.bvhtree import BVHTree
S,inn,outn,QM=sys.argv[-4:];Z={k:v for k,v in np.load(f'{S}/out/{inn}.npz').items()};NEW=int(Z.pop('meta31')[0]);pc=lambda p,n:len(np.unique(np.round(np.column_stack([p.reshape(-1,3)*2e4,n.reshape(-1,3)*60])).astype(int),axis=0))
def comp(p):
    _,w=np.unique(np.round(p.reshape(-1,3),4),axis=0,return_inverse=True);w=w.reshape(-1,3);c=np.arange(w.max()+1)
    while True:
        a=c.copy();m=c[w].min(1)
        for j in range(3): np.minimum.at(c,w[:,j],m)
        c=c[c]
        if (c==a).all(): return np.unique(c[w[:,0]],return_inverse=True)[1]
def move(src,plan,cut):
    p,n=Z[src+'|0|p'],Z[src+'|0|n'];m=len(p)-cut;c=np.full(len(p),-1);c[:m]=comp(p[:m]);T=BVHTree.FromPolygons(p.reshape(-1,3).tolist(),np.arange(len(p)*3).reshape(-1,3).tolist());to=np.full(len(p),-1);info=[]
    for i in range(c.max()+1):
        s=c==i;v=p[s].reshape(-1,3);b=(v.min(0),v.max(0))
        for k,(nm,f) in enumerate(plan):
            if f(int(s.sum()),b[0],b[1]): to[s]=k;info.append((nm,int(s.sum()),pc(p[s],n[s])));break
    sel={0:to}
    for l in(1,2,3): q=Z[f'{src}|{l}|p'];sel[l]=np.array([to[T.find_nearest(Vector(x))[2]] for x in q.mean(1).astype(float)]) if len(q) else np.zeros(0,int)
    for k,(nm,_) in enumerate(plan):
        for l in range(4):
            s=sel[l]==k
            for x in 'png':
                kk=f'{src}|{l}|{x}'
                if kk in Z: Z[f'{nm}|{l}|{x}']=Z[kk][s]
    for l in range(4):
        for x in 'png':
            kk=f'{src}|{l}|{x}'
            if kk in Z: Z[kk]=Z[kk][sel[l]<0]
    print(src,'moved',info);print('  per level',{nm:[int((sel[l]==k).sum()) for l in range(4)] for k,(nm,_) in enumerate(plan)})
def give(a,b): # everything collected under a joins b
    for l in range(4):
        ga,gb=(Z.get(f'{k}|{l}|g') for k in(a,b));na,nb=len(Z[f'{a}|{l}|p']),len(Z[f'{b}|{l}|p'])
        if ga is not None or gb is not None: Z[f'{b}|{l}|g']=np.concatenate([gb if gb is not None else np.zeros(nb,bool),ga if ga is not None else np.zeros(na,bool)])
        for x in 'pn': Z[f'{b}|{l}|{x}']=np.concatenate([Z[f'{b}|{l}|{x}'],Z[f'{a}|{l}|{x}']])
        for x in 'png': Z.pop(f'{a}|{l}|{x}',None)
near=lambda a,b:abs(a-b)<.012
low=lambda lo,hi:lo[1]<.32 and hi[1]<.9 and hi[2]<-.95 and lo[2]>-1.4   # edge strips beside the rear doors
move('body|paint',[('bodyA|paint',lambda t,lo,hi:low(lo,hi) and (t==168 or t==51) or t==37 and lo[0]>0),('bodyD|paint',lambda t,lo,hi:low(lo,hi) and t==218),('bodyB|paint',lambda t,lo,hi:t==29 and hi[2]<-.9)],NEW)
move('chrf|chrome',[('chrB|chrome',lambda t,lo,hi:t==77)],0)
# the new panel joins the rear quarter in the bumper file; old right-hand pieces of the quarter go to the body file
k='body|paint|0';NP={x:Z[f'{k}|{x}'][-NEW:] for x in 'png'}
for x in 'png': Z[f'{k}|{x}']=Z[f'{k}|{x}'][:-NEW]
move('qrt|paint',[('tmpq|paint',lambda t,lo,hi:lo[0]>0 and t in[int(x) for x in QM.split(',')])],0);give('tmpq|paint','body|paint');k='qrt|paint|0'
if k+'|g' not in Z: Z[k+'|g']=np.zeros(len(Z[k+'|p']),bool)
for x in 'png': Z[f'{k}|{x}']=np.concatenate([Z[f'{k}|{x}'],NP[x]])
np.savez(f'{S}/out/{outn}.npz',**Z)
