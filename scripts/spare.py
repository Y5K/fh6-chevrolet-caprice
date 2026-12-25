import sys,os,collections;sys.path.insert(0,sys.argv[1]);from fz import *
r=sys.argv[2]
for dp,_,fs in os.walk(r+'/Scene'):
    for f in fs:
        k=f.lower()
        if not k.startswith(('headlight','taillight','foglight','exhaust','wingmirror','wing_a','glassltl','glassrtl','glassctl','glasst_','glasslfl','glassrfl','fenderssid','bumperrside','hoodliner_a.')) or '_race' in k: continue
        M=Model(dp+'/'+f);d=collections.OrderedDict()
        if not hasattr(M,'ib'): continue
        for m in M.meshes:
            if m.mat>=0: d.setdefault((M.mats[m.mat][0][:34],m.bone,m.vbs[1][2]),[]).append('S' if m.lod&2 else m.l1)
        print(f[:-9],os.path.getsize(dp+'/'+f)//1000,'KB',[(k[0],k[1],k[2],''.join(map(str,v))) for k,v in d.items()])
