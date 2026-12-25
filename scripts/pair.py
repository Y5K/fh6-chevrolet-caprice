import bpy,sys,numpy as np
o,A,B_,out=sys.argv[-4:];R=[]
for v in('arch','door','quarter','nose','tail','sill'):
    r=[]
    for t in(A,B_):
        im=bpy.data.images.load(f'{o}/{t}_{v}.png');w,h=im.size;p=np.zeros(w*h*4,'f');im.pixels.foreach_get(p);r.append(p.reshape(h,w,4))
    R.append(np.concatenate(r,1))
for k in(0,1):
    M=np.concatenate(R[k*3:k*3+3][::-1],0);h,w=M.shape[:2];im=bpy.data.images.new('x',w,h);im.pixels.foreach_set(M.ravel());im.filepath_raw=f'{o}/{out}{k+1}.png';im.file_format='PNG';im.save()
