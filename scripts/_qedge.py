# right rear quarter: edges where the shading breaks or the skin is open. args S set
import sys,numpy as np,collections
S,sl=sys.argv[-2:];Z=np.load(f'{S}/out/{sl}.npz');R=np.load(S+'/out/rawslots27.npz');ks=[k for k in('qrt|paint','body|paint','bumperR|paint','rdoor|paint') if k+'|0|p' in Z]
P=np.concatenate([Z[k+'|0|p'].astype(float) for k in ks]);N=np.concatenate([Z[k+'|0|n'].astype(float) for k in ks]);own=np.concatenate([[i]*len(Z[k+'|0|p']) for i,k in enumerate(ks)]);c=P.mean(1)
reg=lambda c:(c[:,0]>.70)&(c[:,2]<-1.15)&(c[:,2]>-2.25)&(c[:,1]>.45)&(c[:,1]<1.0);s=reg(c);P,N,own=P[s],N[s],own[s];print('faces',len(P),{k:int((own==i).sum()) for i,k in enumerate(ks)},'points',len(np.unique(np.round(np.column_stack([P.reshape(-1,3)*2e4,N.reshape(-1,3)*60])).astype(int),axis=0)))
u,iv=np.unique(np.round(P.reshape(-1,3),4),axis=0,return_inverse=True);f=iv.reshape(-1,3);E=collections.defaultdict(list)
for i,t in enumerate(f):
    for a in range(3): p,q=t[a],t[(a+1)%3];E[min(p,q),max(p,q)].append((i,a if p<q else (a+1)%3,(a+1)%3 if p<q else a))
op=[e for e,v in E.items() if len(v)==1];br=[]
for e,v in E.items():
    if len(v)==2:
        (i,a,b),(j,c_,d)=v;an=[np.degrees(np.arccos(np.clip(N[i][x]@N[j][y],-1,1))) for x,y in((a,c_),(b,d))];br.append((max(an),e))
an=np.array([b[0] for b in br]);print('edges',len(E),'open',len(op),'shading step over 1/3/8 deg',[int((an>t).sum()) for t in(1,3,8)])
L=lambda e:np.linalg.norm(u[e[0]]-u[e[1]]);print('open length mm',round(sum(map(L,op))*1e3),'step length mm (1-8 deg)',round(sum(L(e) for a,e in br if 1<a<8)*1e3))
r=R['body|paint|q'].astype(float)[R['body|paint|F']];s=reg(r.mean(1));r=r[s];print('full model faces there',len(r),'points',len(np.unique(np.round(r.reshape(-1,3),4),axis=0)))
