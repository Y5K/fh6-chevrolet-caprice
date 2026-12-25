# same camera on the game model (one-sided) and the full source model: reflection-style shading + map of wrong surfaces. args: S slots tag view
import bpy,sys,math,numpy as np
from mathutils.bvhtree import BVHTree;from mathutils import Vector
S,sl,tag,view=sys.argv[-4:];sys.path.insert(0,S+'/scripts')
V={'gcl':((-.47,.76,1.98),(.12,.80,.62),1.2,.50,900,760),'gcr':((.47,.76,1.98),(-.12,.80,.62),1.2,.50,900,760),'gc':((0,.76,1.95),(0,.80,.62),2.2,1.45,1300,620),'fcl':((-.60,.78,1.72),(-.10,.95,1.0),1.5,.62,1000,760),'fcr':((.60,.78,1.72),(.10,.95,1.0),1.5,.62,1000,760),'cap':((.86,.77,-1.70),(1,.12,0),1.0,.34,1000,640),'capw':((.86,.77,-1.70),(1,.25,-.15),1.6,.75,1000,560),'crl':((-.50,.72,1.65),(-.45,1.,.75),1.8,.85,900,700),'crr':((.50,.72,1.65),(.35,1.,.75),1.8,.85,900,700),'hd2':((0,.70,1.65),(0,.75,1),3.0,1.75,1200,720),'qw':((.60,1.02,-1.28),(1,.20,-.05),1.2,.62,1100,520),'art':((.86,.74,-1.50),(1,.10,-.05),1.3,.42,1000,520),'aft':((.86,.70,1.30),(1,.10,.05),1.3,.42,1000,520),'tip':((.66,1.0,-1.18),(1,.15,-.05),1.2,.40,1000,520),'low':((.72,.97,-.62),(1,.25,-.1),1.2,.40,1000,520),'tipl':((-.66,1.0,-1.18),(-1,.15,-.05),1.2,.40,1000,520),'rb':((.25,.62,-2.35),(.50,.02,-1),3.4,2.2,1100,620),'ex':((.55,.22,-2.45),(.35,-.03,-1),1.6,.8,900,560),'ar':((.88,.42,-1.50),(1,.05,-.1),1.5,.95,900,620),'af':((.88,.42,1.45),(1,.05,.1),1.5,.95,900,620),'rr':((.75,.72,-1.35),(1,.12,-.10),3.6,2.35,1000,560),'rl':((-.75,.60,-1.45),(-1,.12,-.05),3.2,1.9,1000,560),'win':((.70,1.10,-.62),(1,.18,-.25),2.2,1.25,1100,460),'winl':((-.70,1.10,-.62),(-1,.18,-.25),2.2,1.25,1100,460),'fw':((.80,.42,1.45),(1,.12,.12),2.4,1.05,900,700),'rw':((.80,.42,-1.50),(1,.12,.05),2.4,1.05,900,700),'fuel':((.80,.82,-1.42),(1,.1,-.1),1.2,.42,800,560),'tl':((-.72,.78,-2.15),(-1,.12,-.45),1.6,.55,800,640),'tr':((.72,.78,-2.15),(1,.12,-.45),1.6,.55,800,640),'hood':((0,.80,1.45),(.05,.75,1),3.2,1.9,1100,640),'roof':((.55,1.36,-.3),(1,.5,-.2),2.5,1.5,1100,460),'bpr':((.68,1.0,-.25),(1,.12,-.35),1.6,.55,900,560)}
c,d,r,w,rx,ry=V[view];c=np.array(c);d=np.array(d,float);d/=np.linalg.norm(d);o=c+d*r;R_=np.cross(d,[0,1,0]);R_/=np.linalg.norm(R_);U=np.cross(R_,d)
X,Y=np.meshgrid((np.arange(rx)+.5)/rx-.5,.5-(np.arange(ry)+.5)/ry);T=c+(X[...,None]*R_)*w+(Y[...,None]*U)*w*ry/rx;Dr=(T-o).reshape(-1,3);Dr/=np.linalg.norm(Dr,axis=1,keepdims=True)
KC={'paint':(.62,.68,.78),'chrome':(.9,.92,.95),'gold':(.9,.6,.1),'plastic':(.05,.05,.055),'glass':(.10,.13,.17),'lamp':(1,1,1),'red':(.75,.04,.05),'amber':(1,.5,0),'clear':(.8,.8,.8),'bulb':(1,1,.9),'under':(.05,.05,.05)};KN=list(KC);CC=np.array([KC[k] for k in KN])
def scene(raw):
    P,N,K,Q=[],[],[],[]
    if raw:
        Z=np.load(S+'/out/rawslots27.npz')
        for k in [k[:-2] for k in Z.files if k.endswith('|F') and not k.startswith('new27')]:
            t=Z[k+'|q'][Z[k+'|F']].astype(float);f=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);P.append(t);n=f/np.maximum(np.linalg.norm(f,axis=1,keepdims=True),1e-12)
            u,iv=np.unique(np.round(t.reshape(-1,3)*2e4).astype(int),axis=0,return_inverse=True);iv=iv.reshape(-1,3);vn=np.zeros((len(u),3))
            for j in range(3): np.add.at(vn,iv[:,j],f)
            vn/=np.maximum(np.linalg.norm(vn,axis=1,keepdims=True),1e-12);m=vn[iv];bad=(m*n[:,None]).sum(2)<.8;m[bad]=np.repeat(n[:,None],3,1)[bad];N.append(m);K+= [KN.index(k.split('|')[1])]*len(t);Q+=[k]*len(t)
    else:
        Z=np.load(f'{S}/out/{sl}.npz')
        for k in [k[:-4] for k in Z.files if k.endswith('|0|p')]:
            if k.split('|')[1] not in KN: continue
            t=Z[k+'|0|p'].astype(float);P.append(t);N.append(Z[k+'|0|n'].astype(float));kk=np.full(len(t),KN.index(k.split('|')[1]));gk=k+'|0|g'
            if gk in Z.files and kk[0]==0: kk[Z[gk]]=KN.index('under')
            K+=kk.tolist();Q+=[k]*len(t)
    P,N,K=np.concatenate(P),np.concatenate(N),np.array(K);Q=np.array(Q);ce=P.mean(1);rd=np.linalg.norm(P-ce[:,None],axis=2).max(1);dc=ce-o;al=dc@-d;per=np.abs(dc@R_)/np.maximum(al,.1);pv=np.abs(dc@U)/np.maximum(al,.1);s=(al>.1)&(per<w/r*.5+rd/np.maximum(al,.1)+.02)&(pv<w/r*ry/rx*.5+rd/np.maximum(al,.1)+.02);return P[s],N[s],K[s],Q[s]
def shoot(raw):
    P,N,K,Q=scene(raw);G=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);G/=np.maximum(np.linalg.norm(G,axis=1,keepdims=True),1e-12)
    if not raw: fl=(G*N.mean(1)).sum(1)<0;G[fl]*=-1
    b=BVHTree.FromPolygons(P.reshape(-1,3).tolist(),np.arange(len(P)*3).reshape(-1,3).tolist());n=len(Dr);id1=np.full(n,-1);id2=np.full(n,-1);dp=np.full(n,99.);nr=np.zeros((n,3));ov=Vector(o);gi=KN.index('glass')
    for i in range(n):
        dv=Vector(Dr[i]);t=0.
        for _ in range(14):
            h=b.ray_cast(ov+dv*t,dv,8)
            if h[0] is None: break
            t+=h[3]+2e-6;j=h[2]
            if not raw and G[j]@Dr[i]>0: continue
            if K[j]==gi:
                if id1[i]<0: id1[i]=j
                continue
            if id1[i]<0: id1[i]=j
            id2[i]=j;dp[i]=t;a,b_,e=P[j,1]-P[j,0],P[j,2]-P[j,0],np.array(h[0])-P[j,0];d0,d1,d2,d3,d4=a@a,a@b_,b_@b_,e@a,e@b_;q=max(d0*d2-d1*d1,1e-20);v=(d2*d3-d1*d4)/q;u=(d0*d4-d1*d3)/q;m=(1-v-u)*N[j,0]+v*N[j,1]+u*N[j,2];nr[i]=m/max(np.linalg.norm(m),1e-9)
            break
    nr[(nr*Dr).sum(1)>0]*=-1
    k1=np.where(id1>=0,K[id1],-1);k2=np.where(id2>=0,K[id2],-1);rf=Dr-2*(Dr*nr).sum(1,keepdims=True)*nr;y=rf[:,1];sky=np.where(y>0,.55+.45*np.clip(y,0,1)-.25*np.exp(-(y/.12)**2)*0,.16+.12*np.clip(-y,0,1));sky=np.where(np.abs(y)<.015,.35,sky);stripe=.10*np.sign(np.sin(y*40))*(y>.05)
    col=np.where((k2>=0)[:,None],CC[k2],(.35,.42,.35));sh=(.35+.65*sky+stripe)[:,None];col=np.where((k2>=0)[:,None],np.where(np.isin(k2,[KN.index('plastic'),KN.index('under')])[:,None],col+.10*sky[:,None],col*sh*1.25),col);gl=k1==gi;col[gl]=col[gl]*.45+np.array([.05,.07,.10]);return np.clip(col,0,1),k1,k2,dp,nr,id2,Q
def save(a,nm):
    a=np.dstack([a.reshape(-1,rx,3),np.ones((a.size//3//rx,rx))])[::-1].astype('f4');im=bpy.data.images.new('x',rx,a.shape[0]);im.pixels.foreach_set(a.ravel());im.filepath_raw=f'{S}/ss/{nm}.png';im.file_format='PNG';im.save()
A=shoot(0);save(A[0],f'{tag}_{view}');import os;rf=f'{S}/ss/raw28_{view}.npz'
if not os.path.exists(rf): B=shoot(1);np.savez(rf,c=B[0],k1=B[1],k2=B[2],dp=B[3],nr=B[4]);save(B[0],f'raw28_{view}');B=B[:5]
else: z=np.load(rf);B=(z['c'],z['k1'],z['k2'],z['dp'],z['nr'])
bad=(A[1]!=B[1])|((A[2]!=B[2])&(B[1]!=KN.index('glass')));ang=np.degrees(np.arccos(np.clip((A[4]*B[4]).sum(1),-1,1)));sm=~bad&(A[2]>=0)&(A[1]!=KN.index('glass'));thru=(A[1]==KN.index('glass'))&(A[2]==KN.index('paint'))
m=A[0]*.35;m[bad]=(1,.1,.1);m[sm&(ang>12)]=(1,.85,0);m[thru]=(0,1,1);save(m,f'{tag}_{view}_err')
print(view,'wrong surface %.2f%%'%(100*bad.mean()),'direction off >12deg %.2f%%'%(100*(sm&(ang>12)).mean()),'paint behind glass %.2f%%'%(100*thru.mean()),'mean angle %.2f'%ang[sm].mean())
import collections;print('   ',collections.Counter((KN[a] if a>=0 else '-')+' should be '+(KN[b] if b>=0 else '-') for a,b in zip(A[2][bad],B[2][bad])).most_common(6),'glass slots',collections.Counter(A[6][A[5][thru]]).most_common(4))
