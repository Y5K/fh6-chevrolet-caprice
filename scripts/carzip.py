"""Rebuild a Forza car zip with some entries replaced, keeping order, names, method and data alignment."""
import struct,zlib,zipfile,collections
def rebuild(src,dst,repl):
    raw=open(src,'rb').read(); z=zipfile.ZipFile(src); infos=sorted(z.infolist(),key=lambda i:i.header_offset)
    al=collections.Counter()
    out=bytearray(); cen={}
    repl=dict(repl); starts=[]
    for i in infos:
        nl,el=struct.unpack_from('<HH',raw,i.header_offset+26); starts.append(i.header_offset+30+nl+el)
    align=next(a for a in (4096,2048,512,64,16,8,4,1) if all(s%a==0 for s in starts))
    for i,st in zip(infos,starts):
        h=bytearray(raw[i.header_offset:i.header_offset+30]); nl=struct.unpack_from('<H',h,26)[0]
        name=raw[i.header_offset+30:i.header_offset+30+nl]; comp=raw[st:st+i.compress_size]; crc,cs,us=i.CRC,i.compress_size,i.file_size
        if i.filename in repl:
            data=repl.pop(i.filename); us=len(data); crc=zlib.crc32(data)
            if i.compress_type==8:
                c=zlib.compressobj(9,8,-15); comp=c.compress(data)+c.flush()
            elif i.compress_type==0: comp=data
            else: raise SystemExit('method %d'%i.compress_type)
            cs=len(comp)
        pos=len(out); pad=-(pos+30+nl)%align; pad+=align if 0<pad<4 else 0; ext=struct.pack('<HH',0x1123,pad-4)+b'\0'*(pad-4) if pad else b''
        struct.pack_into('<3I',h,14,crc,cs,us); struct.pack_into('<H',h,28,pad)
        out+=h+name+ext+comp; cen[i.filename]=(pos,crc,cs,us)
    assert not repl,repl
    cd=len(out); p=z.start_dir; n=0
    while raw[p:p+4]==b'PK\1\2':
        nl,el,cl=struct.unpack_from('<3H',raw,p+28); rec=bytearray(raw[p:p+46+nl+el+cl]); nm=rec[46:46+nl].decode('cp437')
        pos,crc,cs,us=cen[nm]; struct.pack_into('<3I',rec,16,crc,cs,us); struct.pack_into('<I',rec,42,pos); out+=rec; p+=len(rec); n+=1
    end=bytearray(raw[p:]); assert end[:4]==b'PK\5\6',end[:4]
    size=len(out)-cd; struct.pack_into('<II',end,12,size,cd); out+=end
    open(dst,'wb').write(out); return align,n
