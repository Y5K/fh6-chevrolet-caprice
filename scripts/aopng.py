import bpy,sys,numpy as np
o=sys.argv[-1];Z=np.load(o+'/ao.npz');K=list(Z.files)[:24];n=256;R=(len(K)+5)//6;M=np.zeros((R*n,6*n))
for i,k in enumerate(K):
    a=Z[k];a=a[::max(1,a.shape[0]//n),::max(1,a.shape[1]//n)][:n,:n];y=i//6;x=i%6;M[y*n:y*n+a.shape[0],x*n:x*n+a.shape[1]]=a
im=bpy.data.images.new('a',6*n,R*n);p=np.ones((R*n,6*n,4));p[...,:3]=M[::-1,:,None]/255;im.pixels.foreach_set(p.ravel().astype('f'));im.filepath_raw=o+'/ao.png';im.file_format='PNG';im.save();print(K)
