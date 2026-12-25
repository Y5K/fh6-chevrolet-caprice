import sys,zipfile,os
O=zipfile.ZipFile(sys.argv[1]);o={i.filename:i for i in O.infolist()}
for p in sys.argv[2:]:
    z=zipfile.ZipFile(p);I=z.infolist();mv=[i for i in I if i.header_offset!=o[i.filename].header_offset];us=[i for i in I if i.file_size!=o[i.filename].file_size];cs=[i for i in I if i.compress_size!=o[i.filename].compress_size]
    print(os.path.basename(p),'bytes',os.path.getsize(p),'| entries moved',len(mv),'| real size changed',len(us),'| packed size changed',len(cs),[(i.filename.split('/')[-1],o[i.filename].compress_size,i.compress_size) for i in cs[:3]],'| directory at',z.start_dir)
