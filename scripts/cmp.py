import sys,zipfile,struct,collections
sys.path.insert(0,sys.argv[1]); from carzip import rebuild
src,dst=sys.argv[2:4]; rebuild(src,dst,{}); a=open(src,'rb').read(); b=open(dst,'rb').read()
print(len(a),len(b),'diff bytes',sum(x!=y for x,y in zip(a,b)))
z=zipfile.ZipFile(src); R=[]
for i in z.infolist():
    o=i.header_offset; nl,el=struct.unpack_from('<HH',a,o+26); R+=[(o,o+30,'local header'),(o+30,o+30+nl,'name'),(o+30+nl,o+30+nl+el,'extra padding'),(o+30+nl+el,o+30+nl+el+i.compress_size,'DATA')]
R.append((z.start_dir,len(a),'central dir')); c=collections.Counter(); seen=0
for s,e,k in R:
    n=sum(x!=y for x,y in zip(a[s:e],b[s:e])); c[k]+=n; seen+=n
print(dict(c)); i=z.infolist()[0]; s=30+len(i.filename); print('orig extra',a[s:s+48].hex(' ',4)); print('orig end',a[-22:].hex(' '),'\nnew  end',b[-22:].hex(' '))
