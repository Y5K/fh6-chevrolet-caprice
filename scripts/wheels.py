import sys,re;sys.path.insert(0,sys.argv[1]);from fz import *
r=sys.argv[2]
t=open(r+'/Locators.xml',encoding='utf-8',errors='replace').read()
for b in re.findall(r'<Locator .*?</Locator>',t,re.S):
    n=re.search(r'<Name value="([^"]*)"',b).group(1)
    if re.search('wheel|tire|hub|spindle|axle',n+b,re.I): print(n,re.findall(r'_4([123])="([-\d.]+)"',b),re.search(r'BoneName="([^"]*)"',b).group(1))
# lowest edge height of painted bodywork along the car: arches show up as peaks
P=[]
for f in ('Scene/Exterior/Platform/body_a','Scene/_library/scene/HOL_HSVGTS_Alt_001/Scene/exterior/fenders/fenders_a','Scene/_library/scene/HOL_HSVGTS_Alt_001/Scene/exterior/bumperf/bumperf_a','Scene/Exterior/BumperR/bumperR_a'):
    M=Model(f'{r}/{f}.modelbin')
    for m in M.meshes:
        if m.mat>=0 and m.lod&2 and 'aint' in M.mats[m.mat][0]: P.append(M.geo(m)['pos'])
p=np.concatenate(P);p=p[np.abs(p[:,0])>.84]
for lo,hi in ((.75,1.7),(-2.15,-1.2)): print([(round(z,2),round(p[(np.abs(p[:,2]-z)<.02),1].min(),3)) for z in np.arange(lo,hi,.05) if (np.abs(p[:,2]-z)<.02).any()])
M=Model(r+'/Scene/_library/scene/Wheels/HOL_HSVGTS_14_wheelLF.modelbin')
q=np.concatenate([M.geo(m)['pos'] for m in M.meshes if m.mat>=0 and m.lod&2]);print('wheel bounds',q.min(0).round(3),q.max(0).round(3),'bones',{M.bones[m.bone][0] for m in M.meshes if m.bone>=0})
