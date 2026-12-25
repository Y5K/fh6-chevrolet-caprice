import sys,numpy as np
S=sys.argv[1];src=open(S+'/scripts/grillslats25.py').read();exec(src[:src.index('v3=lambda')])
Z=np.load(S+'/out/slots26.npz')
pts=lambda k:len(np.unique(np.round(np.concatenate([Z[k+'p'].reshape(-1,3)*1e6,Z[k+'n'].reshape(-1,3)*500],1)).astype(int),axis=0))
for k in('orng|chrome','grins|plastic','grille|plastic','grille|chrome','headL|lamp','headR|lamp','headL|chrome','headR|chrome','bumperF|plastic'):
    print(k,[(len(Z[f'{k}|{l}|p']),pts(f'{k}|{l}|')) for l in range(4) if f'{k}|{l}|p' in Z.files],[x for x in Z.files if x.startswith(k) and x[-1] not in 'pn'])
print('outer x,y at angle'); 
for x in(0,.05,.1,.15,.2,.25,.27,.28,.29,.30,.31,.32,.33,.34,.35): 
    lo_=np.interp(x,OUT[:150,0],OUT[:150,1]);i=np.argmax(OUT[:,0]);up_=np.interp(x,OUT[i:][::-1,0],OUT[i:][::-1,1]);print(x,round(float(lo_),4),round(float(up_),4))
print('max x',OUT[:,0].max().round(4),'at y',OUT[OUT[:,0].argmax(),1].round(4));print('side',[(round(float(a),3),round(float(b),3)) for a,b in OUT[150:300:10]])
print('Ic',Ic[::6].round(3).tolist());print('grins z',Z['grins|plastic|0|p'][:,:,2].min(),Z['grins|plastic|0|p'][:,:,2].max())
P_=Z['grille|chrome|0|p'];print('grille|chrome box',P_.reshape(-1,3).min(0),P_.reshape(-1,3).max(0),'near centre',int((np.abs(P_.mean(1)[:,0])<.4).sum()))
P_=Z['grille|plastic|0|p'];print('grille|plastic box',P_.reshape(-1,3).min(0),P_.reshape(-1,3).max(0));m=(np.abs(P_.mean(1)[:,0])<.36)&(P_.mean(1)[:,1]>.40)&(P_.mean(1)[:,1]<.62);print('behind the grille',int(m.sum()),P_[m][:,:,2].max() if m.any() else '')
