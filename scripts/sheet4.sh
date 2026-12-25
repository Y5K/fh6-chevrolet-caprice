S="C:/caprice-work"; B="/c/Program Files/Blender Foundation/Blender 4.5/blender.exe"
"$B" -b --factory-startup --python-expr "
import bpy,numpy as np
S='$S/ss/sk_';R=[]
for t in '$1':
    r=[]
    for k in '${2:-ab}':
        i=bpy.data.images.load(S+t+'_'+k+'.png');w,h=i.size;r.append(np.array(i.pixels[:]).reshape(h,w,4)[::2,::2])
    R.append(np.hstack(r))
A=np.vstack(R[::-1]);o=bpy.data.images.new('o',A.shape[1],A.shape[0]);o.pixels=A.ravel().tolist();o.filepath_raw=S+'sheet.png';o.file_format='PNG';o.save()" 2>&1 | grep Error
