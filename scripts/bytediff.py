import sys,zipfile,os,collections;sys.path.insert(0,sys.argv[1]);from fz import *
p0,p1,t=sys.argv[2:5];a,b=zipfile.ZipFile(p0),zipfile.ZipFile(p1);C=collections.Counter();ex={}
def note(k,e): C[k]+=1;ex.setdefault(k,e)
def L(d): open(t,'wb').write(d);return Model(t)
for r in a.namelist():
    x,y=a.read(r),b.read(r);f=r.split('/')[-1]
    if x==y: continue
    X,Y=L(x),L(y);h=struct.unpack_from('<I',x,8)[0]
    note('file size '+('same' if len(x)==len(y) else 'differs'),(f,len(x),len(y)))
    # header + metadata area, ignoring the table's offset/size fields and total size
    u,v=bytearray(x[:h]),bytearray(y[:h])
    for q in(u,v):
        q[12:16]=b'\0'*4
        for i in range(len(X.B)): q[20+i*24+12:20+i*24+24]=b'\0'*12
    if u!=v: note('metadata area differs',(f,[i for i in range(h) if u[i]!=v[i]][:8]))
    if x[len(x)-(len(x)-X.B[-1][4]-X.B[-1][5]):]!=y[Y.B[-1][4]+Y.B[-1][5]:]: note('file end padding',(f,))
    for p,q in zip(X.B,Y.B):
        c,d=x[p[4]:p[4]+p[5]],y[q[4]:q[4]+q[5]]
        if c!=d and p[0]!='Mesh': note(f'{p[0]} content, '+('same size' if len(c)==len(d) else 'size differs'),(f,p[3].get('Id  ',b'').hex(),len(c),len(d),c[:16].hex(' ',4),d[:16].hex(' ',4)))
        if p[5]!=p[6]: note('orig stored!=real size',(f,p[0]))
    for m,n in zip(X.meshes,Y.meshes):
        for k in('head','start','base','count','prims','acmr','refs','unk','vbs','tail'):
            if getattr(m,k)!=getattr(n,k): note('mesh.'+k+(' (shadow)' if m.mat<0 else ''),(f,m.name,m.l1,getattr(m,k) if k not in('head','tail') else '',getattr(n,k) if k not in('head','tail') else ''))
        if not np.array_equal(m.list,n.list): note('mesh.list',(f,m.name,m.l1,m.list[:4].tolist(),n.list[:4].tolist(),len(m.list),len(n.list)))
        if m.raw[-0:]!=n.raw and len(m.raw)!=len(n.raw): note('mesh blob size',(f,m.name,len(m.raw),len(n.raw)))
    # vertices in the original that no mesh draws
    U=np.zeros(len(X.vb[0]),bool)
    for m in X.meshes: U[X.ib[m.start:m.start+m.count]+m.base+m.vbs[0][3]//8]=True
    if not U.all(): note('orig has undrawn vertices',(f,int((~U).sum()),len(U)))
    ends=sorted((m.start,m.start+m.count,m.l1,m.mat) for m in X.meshes);ov=sum(ends[i+1][0]<ends[i][1] for i in range(len(ends)-1));note('orig index ranges overlap '+str(ov>0),(f,ends[:5]))
os.remove(t)
for k,v in sorted(C.items()): print(k,v,ex[k])
# zip container
for p,z in((p0,a),(p1,b)):
    raw=open(p,'rb').read();I=z.infolist();O=sorted(I,key=lambda i:i.header_offset);q=collections.Counter()
    for i,n in zip(O,O[1:]+[None]):
        l=struct.unpack_from('<4s5H3I2H',raw,i.header_offset);st=i.header_offset+30+l[9]+l[10];q['start%4096',st%4096]+=1;q['local flags,method',l[2],l[3]]+=1;q['local size==central',(l[7],l[8])==(i.compress_size,i.file_size)]+=1
        if n: g=n.header_offset-st-i.compress_size;q['gap to next header',g if g<8 else 'big']+=1
    print(os.path.basename(p),dict(q),'order same as directory',[i.filename for i in O]==[i.filename for i in I])
