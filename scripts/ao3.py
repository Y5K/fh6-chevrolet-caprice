import sys,os,glob,re;sys.path.insert(0,sys.argv[1]);from fz import *;from bc4 import bc4
r,out=sys.argv[2:4];A={}
for p in sorted(glob.glob(r+'/Textures/AO/*.swatchbin')):
    d=open(p,'rb').read();n=os.path.basename(p)
    if 'race' in n or 'plate' in n or 'ground' in n: continue
    B=blobs(d);b=max(B,key=lambda b:b[5]);hd=[(x[0],x[5],{k:v.hex() for k,v in x[3].items()}) for x in B]
    if not A: print(n,hd,d[:140].hex(' ',4))
    A[n]=(d[b[4]:b[4]+b[5]],B)
    print(n[:18],len(d),'data',b[5],'meta',{k:v.hex(' ',4) for k,v in b[3].items()})
