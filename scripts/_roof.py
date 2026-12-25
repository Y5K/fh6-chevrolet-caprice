# faces of the full model seen where the game model is open, along the roof channel. args S slots
import sys,numpy as np;from mathutils import Vector;from mathutils.bvhtree import BVHTree
S,sl=sys.argv[-2:];R=np.load(S+'/out/rawslots27.npz');D=np.load(f'{S}/out/{sl}.npz');T=lambda P:BVHTree.FromPolygons(P.reshape(-1,3).tolist(),np.arange(len(P)*3).reshape(-1,3).tolist())
kr=[k[:-2] for k in R.files if k.endswith('|F') and not k.startswith('new27')];Q=[R[k+'|q'][R[k+'|F']].astype(float) for k in kr];oq=np.repeat(np.arange(len(kr)),[len(q) for q in Q]);Q=np.concatenate(Q);F=T(Q)
P=np.concatenate([D[k].astype(float) for k in D.files if k.endswith('|0|p')]);N=np.concatenate([D[k[:-1]+'n'] for k in D.files if k.endswith('|0|p')]).mean(1);n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);n[(n*N).sum(1)<0]*=-1;G=T(P)
h=np.load(S+'/out/hid28_body_paint.npz');H=T(h['q'][h['F']].astype(float));rng=np.random.default_rng(5);c={};tot=0
for _ in range(60000):
    x=rng.choice([-1,1])*rng.uniform(.36,.62);z=rng.uniform(-1.3,.5);p=np.array([x,1.33,z]);d=np.array([rng.uniform(-1,1),rng.uniform(.25,1),rng.uniform(-.7,.7)]);d/=np.linalg.norm(d);o=p+d*1.2;f=F.ray_cast(Vector(o),Vector(-d),1.6)
    if f[0] is None: continue
    tot+=1;q=Vector(o);seen=False;far=0
    for _k in range(8):
        g=G.ray_cast(q,Vector(-d),1.6)
        if g[0] is None: break
        if n[g[2]]@d>0: seen=True;far=(g[0]-Vector(o)).length-f[3];break
        q=g[0]-Vector(d)*2e-5
    if seen and far<.02: continue
    k=(kr[oq[f[2]]],'hidden face' if (H.find_nearest(f[0])[3] or 0)<2e-4 else 'kept face','L' if x<0 else 'R','open' if not seen else 'deep');c[k]=c.get(k,0)+1
print(sl,'rays',tot,{' '.join(k):v for k,v in sorted(c.items(),key=lambda t:-t[1])[:8]})
