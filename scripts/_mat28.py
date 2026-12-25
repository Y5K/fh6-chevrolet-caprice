import sys,zipfile,re,struct
S=sys.argv[1];sys.path.insert(0,S+'/scripts');import fz;blobs=fz.blobs
z=zipfile.ZipFile('D:/SteamLibrary/steamapps/common/ForzaHorizon6/media/Cars/HOL_HSVGTS_14.zip')
def mats(n):
    d=z.read(next(r for r in z.namelist() if r.endswith(n)));return {b[3]['Name'].decode():d[b[4]:b[4]+b[5]] for b in blobs(d) if b[0]=='MatI'}
A=mats('SecondaryLights/taillightC_a.modelbin');B=mats('SecondaryLights/taillightL_a.modelbin');C=mats('taillightCBulbs_a.modelbin')
for nm,M in(('C',A),('L',B),('CBulbs',C)):
    for k,v in M.items(): print(nm,k,len(v),[s.decode()[-60:] for s in re.findall(rb'[A-Za-z0-9_:\\/\.\- ]{12,}',v)][:4])
def cmp(t,a,b):
    print(t,len(a),len(b))
    if len(a)!=len(b): return
    d=[i for i in range(len(a)) if a[i]!=b[i]];g=[]
    for i in d:
        if g and i-g[-1][1]<4: g[-1][1]=i
        else: g.append([i,i])
    for s,e in g: print('  ',s,e,a[max(0,s-8):e+9].hex(),'|',b[max(0,s-8):e+9].hex())
hb=B['lights_smooth_CH1_custom_headbr'];cmp('re vs headbr',A['lights_smooth_CH1_custom_re'],hb);cmp('headbr_a vs headbr',B['lights_smooth_CH1_custom_headbr_a'],hb)
v=A['lights_smooth_CH1_custom_re'];print('floats',[(i,round(x,3)) for i in range(150,len(v)-4) for x in [struct.unpack_from('<f',v,i)[0]] if (1e-3<abs(x)<500) and v[i:i+2] in(b'\0\0',) ][:60])
for f in('LightPresets.bin_debug','Lights.bin'):
    d=z.read(next(r for r in z.namelist() if r.endswith(f)));print(f,[s.decode() for s in re.findall(rb'[A-Za-z0-9_\-\. ]{5,}',d)][:80])
print('=====');H=mats('primarylights/headlightl_a.modelbin')
def parse(v):
    # parameters: 4 byte name hash, 1 byte type, 16 byte id, value ; found by scanning for known hashes shared by the materials
    return v
sets={'re':A['lights_smooth_CH1_custom_re'],'sat_re':A['metal_satin_re'],'bulb_re':C['gls_lightbulb_custom_re'],'headbr':hb,'headbr_a':B['lights_smooth_CH1_custom_headbr_a'],'Tailbrake':B['Tailbrake_chrome_left']}
for k,v in H.items():
    if b'emitter' in v or 'ch1' in k.lower(): sets['H:'+k]=v
for k,v in sets.items():
    i=v.find(b'materialbin')+11;print(k,len(v),v[i:].hex() if k in('re',) else '')
import collections
cnt=collections.defaultdict(dict)
for k,v in sets.items():
    i=v.find(b'materialbin')+11
    for o in range(i,len(v)-8):
        h=v[o:o+4]
        if sum(h in w for w in sets.values())>=4 and len(set(h))==4: cnt[h][k]=(o,v[o+4:o+30].hex())
n=0
for h,d in sorted(cnt.items(),key=lambda t:min(x[0] for x in t[1].values())):
    vals={x[1][:52] for x in d.values()}
    if len(d)>=4 and len(vals)>1 and n<26: n+=1;print(h[::-1].hex(),{k:x for k,x in d.items()})
