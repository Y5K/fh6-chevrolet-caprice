import sys
from PIL import Image
o=sys.argv[1];ims=[]
for a in sys.argv[2:]:
    im=Image.open(a).convert('RGB');im.thumbnail((520,420));ims.append((a,im));print(a,Image.open(a).size)
c=4;W=Image.new('RGB',(520*c,420*((len(ims)+c-1)//c)))
for i,(a,im) in enumerate(ims): W.paste(im,(520*(i%c),420*(i//c)))
W.save(o)
