import sys,os;sys.path.insert(0,sys.argv[1]);from fz import *
r=sys.argv[2]
def find(f): return [os.path.join(a,x) for a,_,c in os.walk(r) for x in c if os.path.join(a,x).replace('\\','/').lower().endswith((f+'.modelbin').lower())][0]
print('--- painted metal parameters')
for f,w in(('bumperf/bumperf_a','metal_smooth|bumperfemblem_a'),('Trunk/trunk_a','painted_metal_smooth|trunkemblem_a')):
    d=open(find(f),'rb').read()
    for b in blobs(d):
        if b[0]=='MatI' and w.encode()==b[3]['Name']:
            x=d[b[4]:b[4]+b[5]];print(f,len(x))
            for i in range(0,len(x),16): print('  ',i,x[i:i+16].hex(' ',4),''.join(chr(c) if 32<=c<127 else '.' for c in x[i:i+16]),np.frombuffer(x[i:i+16].ljust(16,b'\0'),'<f4').round(3).tolist())
print('--- vertex colour vs height, originals')
Y=[];C=[]
for f in('Platform/body_a','BumperR/bumperR_a','Trunk/trunk_a','bumperf/bumperf_a','fenders/fenders_a','hood/hood_a','doors/doorhandlelf_a','doors/doorhandlelr_a','sideskirts/skirtl_a'):
    M=Model(find(f))
    for m in M.meshes:
        if m.mat>=0 and m.lod&2: g=M.geo(m);Y.append(g['pos'][:,1]);C.append(g['col'][:,:2].astype(float))
Y=np.concatenate(Y);C=np.concatenate(C)
for a in np.arange(.1,1.5,.1): s=(Y>=a)&(Y<a+.1);print(round(a,1),s.sum(),'red',np.percentile(C[s,0],[5,50,95]).round() if s.any() else '','green',np.percentile(C[s,1],[50,95]).round() if s.any() else '')
