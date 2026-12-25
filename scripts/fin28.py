# puts version 28 together from slots27 and the rebuilt parts. args S part-prefix out
import sys,glob,numpy as np;from mathutils.bvhtree import BVHTree;from mathutils import Vector
S,pre,outn=sys.argv[-3:];Z=dict(np.load(S+'/out/slots27.npz'));new=set()
for f in sorted(glob.glob(f'{S}/out/{pre}.g?.npz'))+[S+'/out/inb28.npz']+[S+'/out/ref28L.npz',S+'/out/ref28R.npz']:
    d=np.load(f)
    for k in d.files:
        if k.startswith('LIGHTS') or (f.endswith('ref28R.npz') and k.startswith('body|')): continue
        s=k.rsplit('|',1)[0] if k.endswith('|seen') else k.rsplit('|',2)[0]
        if s not in new: [Z.pop(q) for q in [q for q in Z if q.startswith(s+'|')]];new.add(s)
        Z[k]=d[k]
Z={k:np.array(v) for k,v in Z.items()};print('replaced',sorted(new))
def pick(src,l,m,dst,keep=False):
    for x in 'png':
        k=f'{src}|{l}|{x}'
        if k in Z:
            Z[f'{dst}|{l}|{x}']=Z[k][m]
            if not keep: Z[k]=Z[k][~m]
def nonempty(s,l,like):
    if len(Z[f'{s}|{l}|p'])==0:
        i=np.argmin(np.linalg.norm(Z[f'{like}|{l}|p'].mean(1)-np.array([0,.6,0]),axis=1));
        for x in 'png':
            if f'{like}|{l}|{x}' in Z: Z[f'{s}|{l}|{x}']=Z[f'{like}|{l}|{x}'][i:i+1]
for l in range(4):
    c=Z[f'body|paint|{l}|p'].mean(1);pick('body|paint',l,(np.abs(c[:,0])>.50)&(c[:,2]<-1.10)&(c[:,1]<1.02),'qrt|paint');c=Z[f'body|paint|{l}|p'].mean(1);pick('body|paint',l,c[:,2]>float(__import__('os').environ.get('COWL','.8')),'cowl|paint');nonempty('cowl|paint',l,'fender|paint')
    c=Z[f'vent|chrome|{l}|p'].mean(1);[pick('vent|chrome',l,(c[:,0]<0)==(s=='L'),f'vent{s}|chrome',True) for s in 'LR']
    for s in 'LR':
        c=Z[f'chr{s}|chrome|{l}|p'].mean(1);pick(f'chr{s}|chrome',l,c[:,2]>-.10,'tmp'+s);nonempty(f'chr{s}|chrome',l,'body|chrome')
        k=f'tail{s}|chrome|{l}|p';c=Z[k].mean(1);m=(c[:,1]>.78)
        if l==0: bul=m
        if m.any():
            for x in 'pn': Z[f'tail{s}|lamp|{l}|{x}']=np.concatenate([Z[f'tail{s}|lamp|{l}|{x}'],Z[f'tail{s}|chrome|{l}|{x}'][m]]);Z[f'tail{s}|chrome|{l}|{x}']=Z[f'tail{s}|chrome|{l}|{x}'][~m]
    for x in 'pn': Z[f'chrf|chrome|{l}|{x}']=np.concatenate([Z.pop(f'tmp{s}|{l}|{x}') for s in 'LR'])
    if len(Z[f'chrf|chrome|{l}|p'])==0: nonempty('chrf|chrome',l,'body|chrome')
for k in [k for k in Z if k.startswith(('vent|chrome|','tailL|chrome|','tailR|chrome|'))]: Z.pop(k)
# part of the reflectors travels in the tail-light files, where there is room; cut along a line so few edges are doubled
for s,fr in zip('LR',map(float,__import__('os').environ.get('REFA','.45,.18').split(','))):
    for l in range(4):
        c=np.abs(Z[f'ref{s}|chrome|{l}|p'].mean(1)[:,0]);
        if l==0: t_=np.quantile(c,1-fr)
        pick(f'ref{s}|chrome',l,c>t_,f'refa{s}|chrome')
        for a_,b_ in((f'refa{s}|chrome',f'ref{s}|chrome'),(f'ref{s}|chrome',f'refa{s}|chrome')): nonempty(a_,l,b_)
# the floor behind the rear axle tucks up behind the bumper
for s in('undR','undM'):
    for l in range(4):
        P=Z[f'{s}|under|{l}|p'];w=np.clip((-1.62-P[...,2])/.25,0,1);w=w*w*(3-2*w);P[...,1]=np.where(P[...,1]<.20,P[...,1]+(.20-P[...,1])*w,P[...,1])
# far levels of the black front parts: small slivers go
for l,n in((2,230),(3,90)):
    P=Z[f'grille|plastic|{l}|p'];a=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1);i=np.sort(np.argsort(-a)[:n]);[Z.__setitem__(f'grille|plastic|{l}|{x}',Z[f'grille|plastic|{l}|{x}'][i]) for x in 'pn']
# black trim and glass edges stay just under the paint and chrome they touch
def tree(L,l):
    P=np.concatenate([Z[f'{k}|{l}|p'] for k in L]).astype(float);N=np.concatenate([Z[f'{k}|{l}|n'] for k in L]).mean(1);n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12);n[(n*N).sum(1)<0]*=-1;return BVHTree.FromPolygons(P.reshape(-1,3).tolist(),np.arange(len(P)*3).reshape(-1,3).tolist()),n
ks=sorted({k.rsplit('|',2)[0] for k in Z if k.endswith('|0|p')});pc=[k for k in ks if k.split('|')[1]=='paint' or k in('body|chrome','chrL|chrome','chrR|chrome','chrf|chrome','doorL|chrome','doorR|chrome')];cc=[k for k in pc if 'chrome' in k]
for l in(0,1):
    TA,TC=tree(pc,l),tree(cc,l)
    for s,(b,n),dep,rng in [(k,TA,.0020,.0045) for k in('pilL|plastic','pilR|plastic','doorL|plastic','doorR|plastic')]+[(k,TA,.0030,.0060) for k in('inb|plastic','dhL|plastic','dhR|plastic')]+[('body|plastic',TC,.0020,.0045)]+[(k,TC,.0025,.0050) for k in('glassDL|glass','glassDR|glass','glassQL|glass','glassQR|glass')]:
        P=Z[f'{s}|{l}|p'].astype(float);u,iv=np.unique(np.round(P.reshape(-1,3),6),axis=0,return_inverse=True);mv=0;big=0
        for it in range(2):
            for i in range(len(u)):
                h=b.find_nearest(Vector(u[i]),rng)
                if h[0] is None: continue
                m=n[h[2]];sd=(u[i]-np.array(h[0]))@m
                if sd>-dep: u[i]-=m*(dep+sd);mv+=1
        Z[f'{s}|{l}|p']=u[iv.reshape(-1)].reshape(-1,3,3);print('tucked in',s,l,mv,'of',len(u))
Z={k:(v.astype('f8') if v.dtype.kind=='f' else v) for k,v in Z.items()};np.savez(f'{S}/out/{outn}.npz',**Z)
pt=lambda k,l:len(np.unique(np.round(np.column_stack([Z[f'{k}|{l}|p'].reshape(-1,3)*2e4,Z[f'{k}|{l}|n'].reshape(-1,3)*60])).astype(int),axis=0))
for k in('body|paint','qrt|paint','cowl|paint','chrL|chrome','chrf|chrome','refL|chrome','refaL|chrome','refR|chrome','refaR|chrome','revL|lamp','revL|clear','inb|plastic','dhL|plastic','tailL|lamp'): print(k,[len(Z[f'{k}|{l}|p']) for l in range(4)],'points',[pt(k,l) for l in range(4)])
