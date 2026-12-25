"""Replace zip entries without moving anything: same real sizes, same positions, same total size."""
import struct,zlib,zipfile
def inplace(src,dst,repl):
    raw=bytearray(open(src,'rb').read());z=zipfile.ZipFile(src);I=sorted(z.infolist(),key=lambda i:i.header_offset);ends=[i.header_offset for i in I[1:]]+[z.start_dir];cen={};p=z.start_dir
    while raw[p:p+4]==b'PK\1\2': nl,el,cl=struct.unpack_from('<3H',raw,p+28);cen[raw[p+46:p+46+nl].decode('cp437')]=p;p+=46+nl+el+cl
    rep=[]
    for i,e in zip(I,ends):
        if i.filename not in repl: continue
        d=repl[i.filename];assert len(d)==i.file_size,(i.filename,len(d),i.file_size);h=i.header_offset;st=h+30+sum(struct.unpack_from('<HH',raw,h+26));c=min(((lambda o:o.compress(d)+o.flush())(zlib.compressobj(l,8,-15,m,s)) for l,m,s in((9,9,0),(9,8,0),(9,7,0),(9,9,1),(9,8,1),(8,8,0),(6,8,0),(7,9,0))),key=len)
        rep.append((i.filename.split('/')[-1],'packed',len(c),'room',e-st))
        if len(c)>e-st: raise SystemExit(f'DOES NOT FIT {rep[-1]}')
        raw[st:e]=c+b'\0'*(e-st-len(c));struct.pack_into('<2I',raw,h+14,zlib.crc32(d),len(c));struct.pack_into('<2I',raw,cen[i.filename]+16,zlib.crc32(d),len(c))
    open(dst,'wb').write(raw);return rep
