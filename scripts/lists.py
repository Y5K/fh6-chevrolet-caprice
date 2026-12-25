import sys,os,collections;sys.path.insert(0,sys.argv[1]);from fz import *
C=collections.Counter();ex=[]
for dp,_,fs in os.walk(sys.argv[2]+'/Scene'):
    for f in fs:
        if not f.endswith('.modelbin'): continue
        M=Model(dp+'/'+f)
        if not hasattr(M,'ib'): continue
        for m in M.meshes:
            if not len(m.list) or m.mbuf<0: C['skipped no damage buffer',m.mbuf]+=1; continue
            I=M.ib[m.start:m.start+m.count];u=np.unique(I);a=m.list[:m.refs].astype(int);b=m.list[m.refs:].astype(int);nb=len(M.mb[m.mbuf])
            C['1st = unique+base (sorted)',np.array_equal(np.sort(a),u+m.base)]+=1;C['1st in unique order',np.array_equal(a,u+m.base)]+=1
            fo=I[np.sort(np.unique(I,return_index=True)[1])]+m.base;C['1st in first-use order',np.array_equal(a,fo)]+=1
            C['2nd<damage rows',bool(b.max()<nb)]+=1;C['2nd==1st',np.array_equal(a,b)]+=1;C['2nd<VB0',bool(b.max()<len(M.vb[0]))]+=1
            if not np.array_equal(a,b):
                # does the 2nd entry sit at the same place as the 1st?
                k=m.vbs[1][0];D=m.vbs[0][3]//8;P=np.frombuffer(M.vb[0].tobytes(),'<i2').reshape(-1,4)[:,:3]
                pa=P[D+a]*m.scale[:3]+m.trans[:3]*32767;pb=P[np.minimum(D+b,len(P)-1)]*m.scale[:3]+m.trans[:3]*32767;d=np.linalg.norm(pa-pb,axis=1)/32767
                same=a==b;C['differs: share of equal entries >half',bool(same.mean()>.5)]+=1;C['differs: 2nd at same position',bool(np.median(d[~same])<1e-3)]+=1;C['differs: morph equal',bool(np.allclose(M.mb[m.mbuf][a],M.mb[m.mbuf][np.minimum(b,nb-1)],atol=1e-3))]+=1
                if len(ex)<8: ex.append((f,m.name,m.l1,'refs',m.refs,'eq',round(float(same.mean()),2),'a',a[:6].tolist(),'b',b[:6].tolist(),'bmax',b.max(),'rows',nb,'uniq b',len(np.unique(b)),'dist med/max',np.round([np.median(d),d.max()],4).tolist(),'other lod?',[q.l1 for q in M.meshes if len(q.list) and q.vbs[1][0]==k and q.mat==m.mat and np.isin(b,np.unique(M.ib[q.start:q.start+q.count])+q.base).mean()>.9]))
for k,v in sorted(C.items(),key=str): print(k,v)
for e in ex: print(*e)
