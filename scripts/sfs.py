import sys,zipfile,struct
g=sys.argv[1];d=open(g+'/media/sfsdata','rb').read();l=d.lower();zp=g+'/media/Cars/HOL_HSVGTS_14.zip';z=zipfile.ZipFile(zp);raw=open(zp,'rb').read()
for k in(b'hol_hsvgts_14','hol_hsvgts_14'.encode('utf-16le'),struct.pack('<I',20199250),struct.pack('>I',20199250),struct.pack('<I',z.start_dir)): print('sfsdata has',k[:16],l.find(k) if k.isalpha() else d.find(k))
I=z.infolist();start=lambda i:i.header_offset+30+sum(struct.unpack_from('<HH',raw,i.header_offset+26))
def runs(data,nm):
    for lab,f in(('real size',lambda i:i.file_size),('packed size',lambda i:i.compress_size),('data position',start),('header position',lambda i:i.header_offset),('checksum',lambda i:i.CRC)):
        T=[i for i in I if f(i)>70000];h=[(i.filename.split('/')[-1],data.find(struct.pack('<I',f(i)))) for i in T];ok=[x for x in h if x[1]>=0];print(nm,lab,len(ok),'of',len(T),'found; first positions',sorted(x[1] for x in ok)[:6])
runs(d,'sfsdata')
t=open(g+'/media/zipmanifest.xml','rb').read();print('zipmanifest mentions cars:',t.lower().count(b'cars'),'checksum hits',sum(1 for i in I if (b'%08x'%i.CRC) in t.lower() or str(i.CRC).encode() in t))
