import bpy,sys,numpy as np
a=sys.argv[sys.argv.index('--')+1:];o,name,views=a[0],a[1],a[2].split(',');R=[]
for v in views:
    r=[]
    for t in a[3:]:
        try: im=bpy.data.images.load(f'{o}/{t}_{v}.png');w,h=im.size;p=np.zeros(w*h*4,'f');im.pixels.foreach_get(p);r.append(p.reshape(h,w,4))
        except Exception: r.append(np.zeros((370,560,4),'f'))
    R.append(np.concatenate(r,1))
if len(R)%2: R.append(R[-1]*0)
M=np.concatenate([np.concatenate(R[i:i+2],1) for i in range(0,len(R),2)][::-1],0);h,w=M.shape[:2];im=bpy.data.images.new('x',w,h);im.pixels.foreach_set(M.ravel());im.filepath_raw=o+'/'+name;im.file_format='PNG';im.save()
