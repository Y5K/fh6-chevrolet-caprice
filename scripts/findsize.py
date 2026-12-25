import sys,os,struct,time
g=sys.argv[1];t0=time.time();size=20199250;cd=int.from_bytes(bytes.fromhex('2fe03301'),'little')
pats={'zip size u32':struct.pack('<I',size),'directory offset u32':struct.pack('<I',cd),'zip size text':str(size).encode(),'name':b'hol_hsvgts_14','name utf16':'hol_hsvgts_14'.encode('utf-16le')}
n=b=0;big=[]
for dp,ds,fs in os.walk(g):
    if os.path.basename(dp).lower()=='mediapc': ds[:]=[];continue
    for f in fs:
        p=os.path.join(dp,f);s=os.path.getsize(p)
        if f.lower().startswith('hol_hsvgts_14'): continue
        if s>40e6 or f.lower().endswith(('.zip','.minizip','.bank','.bk2','.pck')): 
            if s>40e6 and not f.lower().endswith(('.zip','.minizip','.bank','.bk2','.pck')): big.append((f,round(s/1e6)))
            continue
        if time.time()-t0>50: print('time limit reached');break
        d=open(p,'rb').read();l=d.lower();n+=1;b+=s
        h=[k for k,v in pats.items() if (l if k.startswith('name') else d).find(v)>=0]
        if h: print(os.path.relpath(p,g),s,h)
    else: continue
    break
print('searched',n,'files',round(b/1e6),'MB in',round(time.time()-t0),'s; not searched, large:',big[:15])
