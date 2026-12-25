import sys,struct,zipfile,os
sys.path.insert(0,sys.argv[1]); from carzip import rebuild; from dump import blobs
src,dst=sys.argv[2:4]; E='Scene/Exterior/Trunk/wing_a.modelbin'; K=8.0
z=zipfile.ZipFile(src); d=bytearray(z.read(E)); n=0
lo=min(struct.unpack('<6f',m['BBox'])[1] for t,_,_,m,*_ in blobs(d) if t=='Mesh')
cnt=struct.unpack_from('<I',d,16)[0]
for i,(t,a,b,m,do,cs,us) in enumerate(blobs(d)):
    if t!='Mesh': continue
    s=do+cs-32; sy,=struct.unpack_from('<f',d,s+4); ty,=struct.unpack_from('<f',d,s+20)
    x=struct.unpack('<6f',m['BBox']); assert abs((ty-sy)-lo)<.02 or ty-sy<=x[1]+1e-3,(ty,sy,x)
    struct.pack_into('<f',d,s+4,sy*K); struct.pack_into('<f',d,s+20,lo+(ty-lo)*K)
    o=20+i*24; mc,mo=struct.unpack_from('<H',d,o+6)[0],struct.unpack_from('<I',d,o+8)[0]
    for k in range(mc):
        p=mo+k*8
        if d[p:p+4][::-1]==b'BBox':
            q=p+struct.unpack_from('<H',d,p+6)[0]
            for j in (1,4):
                v,=struct.unpack_from('<f',d,q+4*j); struct.pack_into('<f',d,q+4*j,lo+(v-lo)*K)
    n+=1
print('meshes edited',n,'wing height m',[round(max(struct.unpack('<6f',m['BBox'])[4] for t,_,_,m,*_ in blobs(x) if t=='Mesh')-lo,3) for x in (z.read(E),d)])
print('align,entries',rebuild(src,dst,{E:bytes(d)}))
w=zipfile.ZipFile(dst); print('zip test',w.testzip()); assert w.namelist()==z.namelist()
print('changed entries',[x for x in z.namelist() if z.read(x)!=w.read(x)],'size',os.path.getsize(src),os.path.getsize(dst))
same=dst+'.same'; rebuild(src,same,{}); print('unmodified rebuild identical to original:',open(same,'rb').read()==open(src,'rb').read()); os.remove(same)
