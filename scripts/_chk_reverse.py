import sys,zipfile,os
import xml.etree.ElementTree as ET
a,b=[zipfile.ZipFile(p) for p in sys.argv[1:3]];print('zip test',b.testzip(),'| size',os.path.getsize(sys.argv[1]),os.path.getsize(sys.argv[2]),'| list position',a.start_dir,b.start_dir,'| files',len(a.infolist()),len(b.infolist()))
A,B=a.infolist(),b.infolist();print('moved',sum(x.header_offset!=y.header_offset or x.filename!=y.filename for x,y in zip(A,B)),'| real size changed',sum(x.file_size!=y.file_size for x,y in zip(A,B)),'| content changed',[x.filename for x,y in zip(A,B) if a.read(x)!=b.read(y)])
f=lambda z:[(c.get('Context'),{v.get('Key'):(v.get('Button'),v.get('ButtonHigh')) for v in c}) for c in ET.fromstring(z.read('DefaultControllerMappingProfile0.xml')).iter('Context')]
p=lambda z:ET.fromstring(z.read('DefaultControllerMappingProfile0.xml'))[0].attrib
o,n=f(a),f(b);print('sections same',[x[0] for x in o]==[x[0] for x in n],'| profile id same',p(a)==p(b),'| old buttons kept',all(y[1].get(k)==v for x,y in zip(o,n) for k,v in x[1].items()),'| added',[(y[0],k,v) for x,y in zip(o,n) for k,v in y[1].items() if k not in x[1]])
