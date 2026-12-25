import sys,os,collections;sys.path.insert(0,sys.argv[1]);from fz import *
C=collections.Counter();ex=[]
def T(k,v): C[k,bool(v)]+=1
for dp,_,fs in os.walk(sys.argv[2]+'/Scene'):
    for f in fs:
        if not f.endswith('.modelbin'): continue
        M=Model(dp+'/'+f)
        if not hasattr(M,'ib') or not hasattr(M,'mb'): continue
        cum={}  # running total of damage rows per group
        for m in M.meshes:
            if not len(m.list) or m.mbuf<0: continue
            I=M.ib[m.start:m.start+m.count];u=np.unique(I);D=-m.base;a=m.list[:m.refs].astype(int);b=m.list[m.refs:].astype(int)
            fo=I[np.sort(np.unique(I,return_index=True)[1])];s0=np.sort
            T('a set==drawn VB0 rows',np.array_equal(s0(a),u));T('a set==drawn local rows',np.array_equal(s0(a),u-D));T('b set==drawn VB0 rows',np.array_equal(s0(b),u));T('b set==drawn local rows',np.array_equal(s0(b),u-D))
            T('b contiguous run',np.array_equal(b,np.arange(b[0],b[0]+len(b))));T('b sorted',(np.diff(b)>0).all());T('a==first use VB0',np.array_equal(a,fo));T('a==first use local',np.array_equal(a,fo-D));T('b==first use local',np.array_equal(b,fo-D));T('b==first use VB0',np.array_equal(b,fo));T('D==0',D==0)
            T('b overlaps earlier meshes b',bool(np.isin(b,np.concatenate(cum.get(m.mbuf,[np.array([-1])]))).any()));cum.setdefault(m.mbuf,[]).append(b)
            # is morph data at row b the damage of the vertex a names?
            if len(ex)<10 and D and m.l1<2: ex.append((f,m.mat,m.l1,'D',D,'refs',m.refs,'drawnVB0',u[:4].tolist(),u[-1],'first',fo[:4].tolist(),'a',a[:4].tolist(),a.max(),'b',b[:4].tolist(),b.max(),'rows',len(M.mb[m.mbuf])))
        for k,v in cum.items(): v=np.unique(np.concatenate(v));T('union of b covers all damage rows',len(v)==len(M.mb[k]) and v[0]==0)
for k,v in sorted(C.items(),key=str): print(k,v)
for e in ex: print(*e)
