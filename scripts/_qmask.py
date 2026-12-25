import bpy,sys,numpy as np
S=sys.argv[-1];ims=[]
for s in 'RL':
    Z=np.load(f'{S}/out/q30_{s}.npz');H,N,m=Z['H'],Z['N'],Z['m'];b=((N[:,:,1]*40).astype(int)%2)*.35+.5;c=np.stack([b,b,b],2);c[~np.isfinite(H)]=0;c[m]=c[m]*np.array([.6,.8,1.]);c[~m&np.isfinite(H)]*=np.array([1,.45,.4]);ims.append(c[::-1])
a=np.concatenate(ims,0);h,w=a.shape[:2];px=np.ones((h,w,4),'f');px[:,:,:3]=a[::-1];n=bpy.data.images.new('o',w,h);n.pixels.foreach_set(px.ravel());n.filepath_raw=S+'/ss/q30mask.png';n.file_format='PNG';n.save()
