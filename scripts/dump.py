import sys,struct,os
def blobs(d):
    n=struct.unpack_from('<I',d,16)[0]
    r=[]
    for i in range(n):
        o=20+i*24
        tag=d[o:o+4][::-1].decode('latin1');maj,mi,mc=d[o+4],d[o+5],struct.unpack_from('<H',d,o+6)[0]
        mo,do,cs,us=struct.unpack_from('<4I',d,o+8)
        meta={}
        for k in range(mc):
            p=mo+k*8;t=d[p:p+4][::-1].decode('latin1');vs,off=struct.unpack_from('<HH',d,p+4)
            meta[t]=d[p+off:p+off+(vs>>4)]
        r.append((tag,maj,mi,meta,do,cs,us))
    return r
if __name__=='__main__':
    for f in sys.argv[1:]:
        d=open(f,'rb').read();print('=====',os.path.basename(f),len(d),'hdr',struct.unpack_from('<4s4B3I',d,0))
        for i,(t,a,b,m,do,cs,us) in enumerate(blobs(d)):
            ms={k:(v.rstrip(b'\0').decode('latin1') if k=='Name' else v.hex()) for k,v in m.items()}
            x=d[do:do+cs]
            show=x[:240 if t in('Mesh','VLay','Modl') else 48].hex(' ',4)
            print(i,t,f'{a}.{b}',ms,do,cs,us,show if t not in('MatI','MATI') else '')
