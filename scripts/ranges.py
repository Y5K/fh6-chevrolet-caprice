# How do shadow index ranges relate to the ranges of the visible parts?
import sys,os,collections;sys.path.insert(0,sys.argv[1]);from fz import *
C=collections.Counter();ex={}
def n(k,e): C[k]+=1;ex.setdefault(k,e)
for dp,_,fs in os.walk(sys.argv[2]+'/Scene'):
    for f in sorted(fs):
        if not f.endswith('.modelbin'): continue
        M=Model(dp+'/'+f)
        if not hasattr(M,'ib'): continue
        V=sorted({(m.start,m.start+m.count) for m in M.meshes if m.mat>=0});st={a for a,_ in V};en={b for _,b in V}
        n('visible ranges tile the whole index buffer '+str(V[0][0]==0 and all(V[i][1]==V[i+1][0] for i in range(len(V)-1)) and V[-1][1]==len(M.ib)),(f,V[:4],len(M.ib)))
        for m in M.meshes:
            if m.mat>=0: continue
            a,b=m.start,m.start+m.count;own=[q for q in M.meshes if q.mat>=0 and q.start>=a and q.start+q.count<=b]
            k='exact part' if (a,b) in V else 'joins several parts' if a in st and b in en else 'other';n('shadow: '+k,(f,m.l1,(a,b),V[:5]))
            if own: n('shadow scale same as its parts '+str(all(np.array_equal(q.scale,m.scale) and np.array_equal(q.trans,m.trans) for q in own)),(f,m.l1));n('shadow base same '+str(all(q.base==m.base for q in own)),(f,m.l1));n('shadow mesh lod same '+str(all(q.l1==m.l1 for q in own)),(f,m.l1))
for k,v in sorted(C.items()): print(k,v,ex[k])
