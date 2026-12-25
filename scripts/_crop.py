# enlarge parts of a picture. args in out x0 y0 x1 y1 scale
import bpy,sys,numpy as np
i,o,*r=sys.argv[sys.argv.index('--')+1:];x0,y0,x1,y1,k=map(int,r);im=bpy.data.images.load(i);w,h=im.size;a=np.empty(w*h*4,'f');im.pixels.foreach_get(a);a=a.reshape(h,w,4)[::-1][y0:y1,x0:x1];a=np.repeat(np.repeat(a,k,0),k,1);n=bpy.data.images.new('o',a.shape[1],a.shape[0]);n.pixels.foreach_set(a[::-1].ravel());n.filepath_raw=o;n.file_format='PNG';n.save();print(w,h)
