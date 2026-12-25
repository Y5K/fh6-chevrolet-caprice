import sys,os,re;sys.path.insert(0,sys.argv[1]);from fz import *
r=sys.argv[2];f=r+'/Scene/Exterior/Platform/body_a.modelbin';d=open(f,'rb').read()
n=0
for b in blobs(d):
    if b[0]=='MatI':
        x=d[b[4]:b[4]+b[5]];s=[m.group().decode('latin1') for m in re.finditer(rb'[\x20-\x7e]{7,}',x)];print(b[3].get('Name'),len(x),s[:14]);n+=1
        if n>3: break
import glob
t=[p for p in glob.glob(r+'/Textures/AO/*') if 'body' in p.lower()][:1]
for p in t:
    d=open(p,'rb').read();print(p,len(d),d[:160].hex(' ',4))
    for b in blobs(d): print(b[0],b[4],b[5],{k:v[:40] for k,v in b[3].items()},d[b[4]:b[4]+64].hex(' ',4))
