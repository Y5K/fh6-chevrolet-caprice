import bpy,sys,numpy as np
o=sys.argv[-1];R=[]
for v in('arch','door','quarter'):
    r=[]
    for t in('craw','yA','yB','yC','c10','c7'):
        im=bpy.data.images.load(f'{o}/{t}_{v}.png');w,h=im.size;p=np.zeros(w*h*4,'f');im.pixels.foreach_get(p);r.append(p.reshape(h,w,4)[:,:800])
    R.append(np.concatenate([np.concatenate(r[3:],1),np.concatenate(r[:3],1)],0))
for i,M in enumerate(R):
    h,w=M.shape[:2];im=bpy.data.images.new('x',w,h);im.pixels.foreach_set(M.ravel());im.filepath_raw=f'{o}/grid{i}.png';im.file_format='PNG';im.save()
