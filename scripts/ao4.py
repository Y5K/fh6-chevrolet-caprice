import sys,os,re;sys.path.insert(0,sys.argv[1]);from fz import *;from bc4 import bc4
r,out=sys.argv[2:4];T={}
for dp,_,fs in os.walk(r):
    for n in fs:
        if '_AO_AO_' not in n or 'race' in n: continue
        d=open(dp+'/'+n,'rb').read()
        try: B=blobs(d)
        except Exception as e: print(n[:20],'parse',e,d[:32].hex());continue
        b=max(B,key=lambda b:b[5]);h=b[3]['TXCH'];v=np.frombuffer(h[:len(h)//4*4],'<u4');w,ht=int(v[6+0]),int(v[7]);k=n.split('_AO_AO')[0]
        print(k,os.path.relpath(dp,r)[-30:],b[5],[hex(x) for x in v[:16]])
        T[k]=(d[b[4]:b[4]+b[5]],v)
S={}
for k,(x,v) in T.items():
    n=len(x);c=[(w,h) for w in(64,128,256,512,1024,2048) for h in(64,256,512,1024,2048,128) if w==v[6] and h==v[7] or (w,h)==(int(v[6]),int(v[7]))]
    if not c: print('size?',k);continue
    w,h=c[0]
    bpp=n/(w*h*4/3)
    if abs(bpp-.5)<.06: S[k]=bc4(x,w,h)
    else: print(k,w,h,'bytes per pixel',round(bpp,2))
np.savez(out+'/ao.npz',**S);print({k:(v.shape,round(v.mean()),round((v>250).mean(),2)) for k,v in S.items()})
