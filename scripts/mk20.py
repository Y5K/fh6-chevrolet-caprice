import json,sys
def ed(src,dst,L):
    b=open(src).read()
    for a,c in L: assert b.count(a)==1,(src,b.count(a),a[:90]);b=b.replace(a,c)
    compile(b,dst,'exec');open(dst,'w').write(b)
O=sys.argv[1]
ed('split19.py','split20.py',[
("pass\nfor k,(q,F) in list(R.items()):","""def take(name,key,mask):
    # lift whole parts from the full model into their own slot and out of the shared one
    q,F=Z[key+'|q'],Z[key+'|F'];n=name+'~'+key+'|ref';R[n]=(q,F[mask]);S.setdefault(name,[]).append((n,F[mask]))
    gone={tuple(x) for x in np.sort(F[mask],1).tolist()};qr,Fr=R[key];assert len(qr)==len(q);R[key]=(qr,Fr[np.array([tuple(x) not in gone for x in np.sort(Fr,1).tolist()],bool)])
def parts_of(key):
    q,F=Z[key+'|q'],Z[key+'|F'];c=comps(q,F);u,iv=np.unique(c,return_inverse=True);lo=np.full((len(u),3),9.);hi=-lo
    for j in range(3): np.minimum.at(lo,iv,q[F[:,j]]);np.maximum.at(hi,iv,q[F[:,j]])
    return lo[iv],hi[iv],np.bincount(iv)[iv],q[F].mean(1)
lo,hi,n_,ct=parts_of('body|chrome');xm=np.minimum(abs(lo[:,0]),abs(hi[:,0]));v_=(xm>.82)&(lo[:,1]>.62)&(hi[:,1]<.69)&(lo[:,2]>.84)&(hi[:,2]<1.2)
take('vent|clear','body|chrome',v_&(n_==432));take('vent|chrome','body|chrome',v_&(n_!=432))
lo,hi,n_,ct=parts_of('body|plastic');xm=np.minimum(abs(lo[:,0]),abs(hi[:,0]));v_=(xm>.86)&(lo[:,1]>.62)&(hi[:,1]<.69)&(lo[:,2]>.84)&(hi[:,2]<1.2)
take('vent|amber','body|plastic',v_&(n_==224));take('vent|bulb','body|plastic',v_&(n_==56))
fl=((n_==2323)|(n_==166))&(lo[:,1]<.11)
for nm,m in(('F',ct[:,2]>.72),('M',(ct[:,2]<=.72)&(ct[:,2]>-1.55)),('R',ct[:,2]<=-1.55)): take(f'und{nm}|under','body|plastic',fl&m)
for s_ in 'LR':
    lo,hi,n_,ct=parts_of(f'headglass{s_}|glass');xm=np.minimum(abs(lo[:,0]),abs(hi[:,0]))
    take(f'ind{s_}|amber',f'headglass{s_}|glass',(n_==224)&(xm>.6));take(f'hb{s_}|bulb',f'headglass{s_}|glass',(n_==224)&(xm<.6))
print('taken',{k:sum(len(f) for _,f in v) for k,v in S.items()})
for k,(q,F) in list(R.items()):"""),
("    if k=='body|paint':\n","    if k=='body|paint':\n        if x>.8 and lo[2]>.83 and hi[2]<1.22 and hi[1]<.71 and lo[1]>.6: return 'ventp|paint'\n"),
("T.update({'refL|chrome':320","T.update({'vent|chrome':1440,'vent|clear':340,'vent|amber':560,'vent|bulb':170,'ventp|paint':2600,'undF|under':620,'undM|under':420,'undR|under':460,'indL|amber':90,'indR|amber':90,'hbL|bulb':90,'hbR|bulb':90,'refL|chrome':320"),
("            if part_: P=widen(","            if s.endswith('under'): P=widen(P,(.003,.004,.006,.01)[l])\n            if part_: P=widen("),
("g_&=~((s=='fender|paint')","g_&=(s!='ventp|paint');g_&=~((s=='fender|paint')"),
])
b=open('build17.py').read()
i=b.index("AO=dict(np.load");
ed('build17.py','build20.py',[
(" E+'Platform/body_a':({(1,'carPaint'):['body|paint'],(1,'Chrome'):['body|chrome','refL|chrome','refR|chrome']},['frame','undercarriage'])," if " E+'Platform/body_a'" in b else "H={E+'Platform/body_a':({(1,'carPaint'):['body|paint'],(1,'Chrome'):['body|chrome','refL|chrome','refR|chrome']},['frame','undercarriage']),","H={E+'Platform/body_a':({(1,'carPaint'):['body|paint'],(1,'Chrome'):['body|chrome','refL|chrome','refR|chrome','vent|chrome'],(1,'undercarriage'):['undM|under']},[]),"),
("(1,'plastic_mgl'):['body|plastic']},['frame','undercarriage'])","(1,'plastic_mgl'):['body|plastic'],(1,'undercarriage'):['undR|under']},[])"),
("({(1,'carPaint'):['fender|paint']},['backfacinggeo','undercarriage'])","({(1,'carPaint'):['fender|paint','ventp|paint'],(1,'undercarriage'):['undF|under']},[])"),
("H[E+'Chassis/exhaust_a']=","H[X+'fenders/glassfenderssidemarkers_a']=({(1,'gls_clear'):['vent|clear'],(1,'gls_ML_CH1_Custom'):['vent|amber'],(1,'gls_lightbulb'):['vent|bulb']},[])\nfor s in 'LR': H[X+f'primarylights/headlight{s.lower()}bulbs_a']=({(1,'gls_colored'):[f'ind{s}|amber'],(1,'gls_lightbulb_custom_high'):[f'hb{s}|bulb']},[])\nH[E+'Chassis/exhaust_a']="),
("    return dict(p=p,n=n,uv=np.stack([bx*2,bx*2,None if False else bx*0,l,bx*2],1),","""    uv=np.stack([bx*2,bx*2,bx*0,l,bx*2],1);lit=names[0].split('|')[1] in('lamp','red','amber','clear','bulb')
    if lit: # lights glow by position on each lens: every separate lens spans 0..1, as in the original files
        _,w=np.unique(np.round(p*20000).astype(int),axis=0,return_inverse=True);w=w.reshape(-1);t=w[inv.reshape(-1,3)];c=np.arange(w.max()+1)
        while True:
            c0=c.copy();k=c[t].min(1)
            for j in range(3): np.minimum.at(c,t[:,j],k)
            c=c[c]
            if (c==c0).all(): break
        c=c[w];u0=np.zeros((len(p),2))
        for q in np.unique(c):
            s=c==q;lo,hi=p[s].min(0),p[s].max(0);e=np.maximum(hi-lo,1e-5);r=(p[s]-lo)/e;u0[s]=np.column_stack([r[:,2] if e[0]<min(e[1],e[2]) else r[:,0],1-r[:,1] if e[1]>=min(e[0],e[2]) else r[:,2]])
        uv[:,0]=u0;uv[:,1]=1.66+.185*u0;uv[:,3]=u0;uv[:,4]=0
    return dict(lit=lit,p=p,n=n,uv=uv,"""),
("    t=norm(np.cross(","    t=norm(np.cross("),
("'glass':214,'gap':38}","'glass':214,'gap':38,'under':130,'amber':235,'clear':235,'bulb':235}"),
("'COLOR':lambda:np.column_stack(","'COLOR':lambda:np.full((n,4),255,np.uint8) if v['lit'] else np.column_stack("),
("    k=0\n    if '/plate/' in rel:","    if inH and f.endswith('glassfenderssidemarkers_a'): M.sw['gls_ML_CH1_Custom']=AMB\n    k=0\n    if '/plate/' in rel:"),
("tk=0;same=0;big=(0,)","_d=zz.read(next(r for r in zz.namelist() if r.endswith('headlightrbulbs_a.modelbin')));AMB=next(_d[b[4]:b[4]+b[5]] for b in blobs(_d) if b[0]=='MatI' and b[3]['Name']==b'gls_colored')\ntk=0;same=0;big=(0,)"),
])
