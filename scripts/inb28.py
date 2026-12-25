# hidden painted metal -> matt black pieces in four detail levels. args S tris
import bpy,sys,math,numpy as np
S,nt=sys.argv[-2],int(sys.argv[-1]);O={}
def make(files,key,N):
    T=[];
    for f in files: z=np.load(f'{S}/out/hid28_{f}.npz');T.append(z['q'][z['F']])
    T=np.concatenate(T).astype(float);u,iv=np.unique(np.round(T.reshape(-1,3),5),axis=0,return_inverse=True);F=iv.reshape(-1,3);F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])];_,k=np.unique(np.sort(F,1),axis=0,return_index=True);F=F[k]
    me=bpy.data.meshes.new(key);me.from_pydata(u.tolist(),[],F.tolist());ob=bpy.data.objects.new(key,me);bpy.context.scene.collection.objects.link(ob)
    for l in range(4):
        md=ob.modifiers.new('d','DECIMATE');md.ratio=min(1,N[l]/len(F));m=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()));ob.modifiers.clear();m.calc_loop_triangles();v=np.zeros(len(m.vertices)*3);m.vertices.foreach_get('co',v);t=np.zeros(len(m.loop_triangles)*3,int);m.loop_triangles.foreach_get('vertices',t);P=v.reshape(-1,3)[t.reshape(-1,3)]
        n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);a=np.linalg.norm(n,axis=1);ok=a>1e-8;P,n,a=P[ok],n[ok],a[ok];w=np.argsort(-a)[:N[l]];P,n=P[w],(n/a[:,None])[w]
        out=((P.mean(1)-np.array([0,.75,0]))*n*np.array([1,1,.3])).sum(1)<0;P[out]=P[out][:,::-1];n[out]*=-1;O[f'{key}|{l}|p']=P;_,iw=np.unique(np.round(P.reshape(-1,3)*1e5).astype(int),axis=0,return_inverse=True);iw=iw.reshape(-1);V=np.zeros((iw.max()+1,3));np.add.at(V,iw,np.repeat(n*a[w][:,None],3,0));V/=np.maximum(np.linalg.norm(V,axis=1,keepdims=True),1e-12);N3=V[iw].reshape(-1,3,3);bd=(N3*n[:,None]).sum(2)<.05;N3[bd]=np.repeat(n[:,None],3,1)[bd];O[f'{key}|{l}|n']=N3;O[f'{key}|{l}|g']=np.ones(len(P),bool)
    print(key,'from',len(F),'to',[len(O[f'{key}|{l}|p']) for l in range(4)],'points',[len(np.unique(np.round(np.column_stack([O[f'{key}|{l}|p'].reshape(-1,3)*2e4,O[f'{key}|{l}|n'].reshape(-1,3)*60])).astype(int),axis=0)) for l in range(4)])
make(['body_paint','fender_paint','rdoor_paint','bumperR_paint','sill_paint'],'inb|plastic',(nt,nt//5,24,8))
for s in 'LR': make([f'door{s}_paint'],f'dh{s}|plastic',(75,18,6,3))
np.savez(S+'/out/inb28.npz',**O)
