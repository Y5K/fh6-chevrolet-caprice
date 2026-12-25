import sys,os,re,numpy as np;S=sys.argv[1];sys.path.insert(0,S+'/scripts');from fz import *
np.set_printoptions(suppress=True,precision=3,linewidth=220)
for root in(S+'/hsv',S+'/x19'):
    print('#####',root)
    for dp,_,fs in os.walk(root):
        for f in fs:
            if f.endswith('.modelbin') and re.search(r'light|signal|marker|indic',f,re.I) and 'race' not in f and 'SLOD' not in f:
                M=Model(os.path.join(dp,f))
                for m in M.meshes:
                    if m.mat>=0 and m.lod&2:
                        g=M.geo(m);p=g['pos'];print(f[:-9],'|',M.mats[m.mat][0],'bone',m.bone,'tri',len(g['tri']),p.min(0),p.max(0))
t=open(S+'/hsv/Locators.xml',encoding='utf-8',errors='replace').read()
for b in re.findall(r'<Locator .*?</Locator>',t,re.S):
    n=re.search(r'<Name value="([^"]*)"',b).group(1)
    if re.search('light|signal|turn|indic|fog|lamp',n,re.I): print(n,re.findall(r'_4([123])="([-\d.]+)"',b))
