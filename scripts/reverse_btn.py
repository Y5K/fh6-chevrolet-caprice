# adds "reverse gear on left stick click" to the default controller layout; every file keeps its place and real size. args original.zip out.zip
import sys,zipfile,zlib,struct,re
import xml.etree.ElementTree as ET
src,dst=sys.argv[1:3];b=bytearray(open(src,'rb').read());z=zipfile.ZipFile(src);N='DefaultControllerMappingProfile0.xml';i=z.getinfo(N);old=z.read(i);t=old.decode('ascii')
new='<Value Key="INPUTCMD_GEAR_REVERSE" Button="GamepadWheelInputLeftThumbstickButton" ButtonHigh="GamepadWheelInputNone" Modifier1="-1" Modifier2="-1" NegModifier1="-1" NegModifier2="-1"/>'
m=re.search(r'<Value Key="INPUTCMD_PAUSE_GAME"[^>]*/>',t);assert m;t=t[:m.end()]+'\r\n'+new+t[m.end():]
t=re.sub(r'\r\n[ \t]*','\n',t);MOD=' Modifier1="-1" Modifier2="-1" NegModifier1="-1" NegModifier2="-1"';assert t.count(MOD)==4;t=t.replace(MOD,'') # same short form as the game's DefaultWheelMappingProfile.xml
print('length without indents',len(t),'must be',len(old))
if len(t)>len(old): t=t.replace('\n','')
print('without line breaks too',len(t));assert len(t)<=len(old),'does not fit'
t=t[:t.rindex('</Profiles>')]+' '*(len(old)-len(t))+'</Profiles>'+t[t.rindex('</Profiles>')+11:];d=t.encode('ascii');assert len(d)==len(old);ET.fromstring(t)
best=min((c.compress(d)+c.flush() for c in(zlib.compressobj(9,8,-15,m_,s_) for m_ in range(1,10) for s_ in(0,1,2,3))),key=len);print('packed',len(best),'room',i.compress_size);assert len(best)<=i.compress_size
h=i.header_offset;nl,el=struct.unpack('<HH',b[h+26:h+30]);o=h+30+nl+el;assert zlib.decompress(bytes(b[o:o+i.compress_size]),-15)==old
b[o:o+i.compress_size]=best+b'\0'*(i.compress_size-len(best));crc=zlib.crc32(d);struct.pack_into('<I',b,h+14,crc);struct.pack_into('<I',b,h+18,len(best))
c=z.start_dir;hit=0
while b[c:c+4]==b'PK\x01\x02':
    n,e,k=struct.unpack('<HHH',b[c+28:c+34])
    if bytes(b[c+46:c+46+n]).decode()==N: struct.pack_into('<I',b,c+16,crc);struct.pack_into('<I',b,c+20,len(best));hit+=1
    c+=46+n+e+k
assert hit==1;open(dst,'wb').write(b);print(t)
