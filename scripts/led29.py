# the red lamp as on the real car: stepped rows of LEDs, each in its own faceted cell. args S in out
import bpy,sys,math,numpy as np;from mathutils import Vector;from mathutils.bvhtree import BVHTree
S,inn,outn=sys.argv[-3:];R=np.load(S+'/out/rawslots27.npz');Z={k:v for k,v in np.load(f'{S}/out/{inn}.npz').items()};T=lambda P:BVHTree.FromPolygons(P.reshape(-1,3).tolist(),np.arange(len(P)*3).reshape(-1,3).tolist());g=lambda k:R[k+'|q'].astype(float)[R[k+'|F']];d=Vector((0,0,1));LT={};nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
ROWS=np.linspace(.7475,.8665,6);HY=(ROWS[1]-ROWS[0]);GAP=.0009
for sd,x in(('L',-1),('R',1)):
    L=T(g(f'tail{sd}|red'));bw=g(f'tail{sd}|lamp');BW=T(bw);lz=lambda a,y:(lambda h:None if h[0] is None else h[0].z)(L.ray_cast(Vector((x*a,y,-2.8)),d,1));bz=lambda a,y:(lambda h:None if h[0] is None else h[0].z)(BW.ray_cast(Vector((x*a,y,-2.8)),d,1))
    cells=[]
    for y in ROWS:
        ok=[a for a in np.arange(.50,.76,.002) if all(bz(a,y+t) is not None and bz(a,y+t)-lz(a,y+t)>.052 for t in(-.4*HY,0,.4*HY) if lz(a,y+t) is not None) and lz(a,y) is not None and bz(a,y) is not None]
        a0,a1=min(ok),max(ok);n=max(2,int(round((a1-a0)/.0315)));e=np.linspace(a0,a1,n+1);cells+=[(e[i],e[i+1],y) for i in range(n)]
    P,N,led=[],[],[]
    P1,N1=[],[]
    for a,b,y in cells:
        m=(a+b)/2;z0=lz(m,y)+.034;sx=(lz(b-.002,y)-lz(a+.002,y))/(b-a-.004)*.35;w,h=(b-a)/2-GAP,HY/2-GAP;fr=lambda u,v,dz:np.array([x*(m+u*w),y+v*h,z0+sx*u*w+dz])
        o=[fr(u,v,0) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))];i=fr(0,0,.011);cn=np.array([0,0,-1.])
        for j in range(4):
            q=(o[j],o[(j+1)%4],i);n=nz(np.cross(q[1]-q[0],q[2]-q[0]));n=n if n[2]<0 else -n;P.append(q);N.append([n]*3)
        for t in((0,1,2),(0,2,3)): P1.append([o[s_]+np.array([0,0,.004]) for s_ in t]);N1.append([cn]*3)
        led.append(fr(0,0,0)+np.array([0,0,-.012]))
    # smooth shell behind the cells: starts on the lamp's own opening edge
    u,iv=np.unique(np.round(bw.reshape(-1,3),4),axis=0,return_inverse=True);f=iv.reshape(-1,3);f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,2]!=f[:,0])];e,c=np.unique(np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1),axis=0,return_counts=True);ad={}
    for p_,q_ in e[c==1]: ad.setdefault(p_,[]).append(q_);ad.setdefault(q_,[]).append(p_)
    lp=[next(iter(ad))];pv=None
    while True:
        nx=[k for k in ad[lp[-1]] if k!=pv][0];pv=lp[-1]
        if nx==lp[0]: break
        lp.append(nx)
    E_=u[lp];s_=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(np.vstack([E_,E_[:1]]),axis=0),axis=1))])
    def bowl(n):
        t=np.linspace(0,s_[-1],n,endpoint=False);C_=np.vstack([E_,E_[:1]]);o=np.column_stack([np.interp(t,s_,C_[:,k]) for k in range(3)]);c=o.mean(0);i=c+(o-c)*np.array([.86,.86,1]);i[:,2]=[(lz(abs(q[0]),q[1]) or q[2]-.05)+.056 for q in i];m=i.mean(0);m[2]=max(m[2],(lz(abs(m[0]),m[1]) or -2.5)+.060);out=nz((c-o)*np.array([1,1,0]));no=nz(out*.75+np.array([0,0,-1.]));ni=nz(out*.35+np.array([0,0,-1.]));P=[];N=[]
        for k in range(n):
            l=(k+1)%n;P+=[(o[k],o[l],i[l]),(o[k],i[l],i[k]),(i[k],i[l],m)];N+=[(no[k],no[l],ni[l]),(no[k],ni[l],ni[k]),(ni[k],ni[l],np.array([0,0,-1.]))]
        return np.array(P),np.array(N)
    P,N,P1,N1=map(np.array,(P,N,P1,N1))
    def fix(p,n): g_=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);fl=(g_*n.sum(1)).sum(1)<0;p[fl]=p[fl][:,::-1];n[fl]=n[fl][:,::-1];return p,n
    P,N=fix(P,N);P1,N1=fix(P1,N1);b0,b1=[fix(*bowl(k)) for k in(34,10)];LV=[(np.concatenate([P,b0[0]]),np.concatenate([N,b0[1]])),(np.concatenate([P1,b1[0]]),np.concatenate([N1,b1[1]]))]
    P2,N2=[],[]
    for y in ROWS[::1]:
        c=[t for t in cells if t[2]==y];a,b=c[0][0],c[-1][1];q=[np.array([x*u,y+v,lz(min(max(u,a+.004),b-.004),y)+.036]) for u,v in((a,-HY/2+GAP),(b,-HY/2+GAP),(b,HY/2-GAP),(a,HY/2-GAP))]
        for t in((0,1,2),(0,2,3)): P2.append([q[s_] for s_ in t]);N2.append([[0,0,-1.]]*3)
    P2,N2=fix(np.array(P2),np.array(N2));LV.append((P2,N2));LV.append((P2[[2,3,8,9]],N2[[2,3,8,9]]))
    for l,(p,n) in enumerate(LV): Z[f'tail{sd}|lamp|{l}|p'],Z[f'tail{sd}|lamp|{l}|n']=p,n
    led=np.array(led)[:34];ex=[]
    for a,y in((.72,.80),(.71,.835),(.735,.77),(.69,.872),(.745,.745),(.60,.888),(.64,.890),(.665,.885),(.70,.855)):
        z=lz(a,y);ex.append(np.array([x*a,y,z+.012])) if z is not None else None
    LT[sd]=np.concatenate([led,np.array(ex)])[:34];pc=lambda l:len(np.unique(np.round(np.column_stack([Z[f'tail{sd}|lamp|{l}|p'].reshape(-1,3)*2e4,Z[f'tail{sd}|lamp|{l}|n'].reshape(-1,3)*60])).astype(int),axis=0))
    print(sd,'LEDs',len(cells),'per row, bottom to top',[sum(t[2]==y for t in cells) for y in ROWS],'cell mm',round((cells[0][1]-cells[0][0])*1e3,1),round(HY*1e3,1),'tris',[len(p) for p,_ in LV],'points',[pc(l) for l in range(4)],'light sources',len(LT[sd]))
assert all(len(v)==34 for v in LT.values());np.savez(S+'/out/led29.npz',**LT);np.savez(f'{S}/out/{outn}.npz',**Z)
