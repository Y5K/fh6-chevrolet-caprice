import sys,os,re,glob;sys.path.insert(0,sys.argv[1]);from fz import *
for f in ('Platform/body_a','Trunk/trunk_a','bumperf/bumperf_a','doors/doorhandlelf_a','doors/doorhandlelr_a','fenders/fenders_a','BumperR/bumperR_a','SecondaryLights/taillightL_a','primarylights/headlightl_a'):
    p=[os.path.join(a,x) for a,_,c in os.walk(sys.argv[2]) for x in c if os.path.join(a,x).replace('\\','/').lower().endswith((f+'.modelbin').lower())][0];d=open(p,'rb').read();print('==',f)
    for b in blobs(d):
        if b[0]=='MatI':
            s=[m.group().decode('latin1') for m in re.finditer(rb'[\x20-\x7e]{9,}',d[b[4]:b[4]+b[5]])];print('  ',b[3]['Name'],b[5],[x.split('_FMNext\\')[-1].split('_FMNext/')[-1] for x in s if 'materialbin' in x.lower() or 'AO' in x][:3],b[1:3],{k:v.hex() for k,v in b[3].items() if k!='Name'})
