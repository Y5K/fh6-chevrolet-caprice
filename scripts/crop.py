# args: in out x0 y0 x1 y1 scale (top-left origin) ...repeat
import bpy,sys,numpy as np
a=sys.argv[sys.argv.index('--')+1:];im=bpy.data.images.load(a[0]);w,h=im.size;p=np.array(im.pixels[:],'f4').reshape(h,w,4)[::-1];print('size',w,h)
for i in range(1,len(a),6):
    o,x0,y0,x1,y1,s=a[i],*map(int,a[i+1:i+6]);c=np.repeat(np.repeat(p[y0:y1,x0:x1],s,0),s,1)[::-1];n=bpy.data.images.new('o',c.shape[1],c.shape[0]);n.pixels.foreach_set(c.ravel());n.filepath_raw=o;n.file_format='PNG';n.save()
