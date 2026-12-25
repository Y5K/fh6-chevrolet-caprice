import sys;from PIL import Image
S,out,tags,views=sys.argv[1:5];T=tags.split(',');V=views.split(',');im=[[Image.open(f'{S}/{t}_{v}.png').convert('RGB') for v in V] for t in T];w=max(i.width for r in im for i in r);h=max(i.height for r in im for i in r);I=Image.new('RGB',(len(V)*(w+10),len(T)*(h+10)))
for j,r in enumerate(im):
    for i,x in enumerate(r): I.paste(x,(i*(w+10),j*(h+10)))
I.save(f'{S}/{out}.png')
