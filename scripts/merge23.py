import sys,numpy as np
S=sys.argv[1];R=dict(np.load(S+'/out/rawslots.npz'));A=np.load(S+'/ss/ss_parts.npz');occ=R['occ'];m=sum(len(R[f'bumperF|{k}|F']) for k in('paint','plastic','chrome'));t=[]
for k in('paint','plastic','chrome'): q,F=A[k+'|q'],A[k+'|F'];R[f'bumperF|{k}|q'],R[f'bumperF|{k}|F']=q,F[:,::-1];t.append(q[F])
R['occ']=np.concatenate([occ[:-m],np.concatenate(t)]);np.savez(S+'/out/rawslots.npz',**R);print('merged',m,'->',sum(map(len,t)))
