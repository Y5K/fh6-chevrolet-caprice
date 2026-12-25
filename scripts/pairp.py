import bpy,sys,numpy as np
o,B_,out=sys.argv[-3:];V=['larch','rarch','ldoor','lquarter','headlight','taillight','grille','badge','mirror','handle','trim','exhaust','vent','rhandle','lower','roof']
def L(f):
    im=bpy.data.images.load(f);w,h=im.size;p=np.zeros(w*h*4,'f');im.pixels.foreach_get(p);return p.reshape(h,w,4)
for k in(0,1,2):
    R=[np.concatenate([L(f'{o}/{t}_{v}.png') for v in V[k*6+r*2:k*6+r*2+2] for t in('praw',B_)],1) for r in range(3 if k<2 else 2)];M=np.concatenate(R[::-1],0);h,w=M.shape[:2];im=bpy.data.images.new('x',w,h);im.pixels.foreach_set(M.ravel());im.filepath_raw=f'{o}/{out}{k+1}.png';im.file_format='PNG';im.save()
