import json,sys,re
grow=len(sys.argv)>3 and sys.argv[3]=='grow';fit=json.load(open(sys.argv[1]));t=open(sys.argv[2]).read();own={'fenderssidemarkers_a':['und|under'],'bumperRSideMarkers_a':['und|under'],'glassfenderssidemarkers_a':['vent|clear','vent|amber','vent|bulb'],'headlightlbulbs_a':['indL|amber','hbL|bulb'],'headlightrbulbs_a':['indR|amber','hbR|bulb'],'body_a':['body|paint','body|chrome','und|under'],'bumperR_a':['bumperR|paint','body|plastic'],'doorhandlelf_a':['doorL|paint','doorR|paint','doorL|plastic','doorR|plastic'],'doorhandlelr_a':['rdoor|paint'],'skirtl_a':['sill|paint'],'trunk_a':['trunk|paint','trunk|gold'],'grille_a':['grille|plastic'],'glasslhl_a':['headglassL|glass'],'glassrhl_a':['headglassR|glass'],'glasslf':['glassDL|glass'],'glassrf':['glassDR|glass'],'fenders_a':['fender|paint'],'bumperf_a':['bumperF|paint','bumperF|chrome','grille|gold'],'hood_a':['hood|paint','orn|chrome','orn|gold'],'headlightl_a':['grille|chrome','headL|lamp'],'headlightr_a':['bumperF|plastic','headR|lamp'],'taillightR_a':['pilR|plastic','chrR|chrome'],'taillightL_a':['pilL|plastic','chrL|chrome'],'foglightl_a':['rhL|plastic'],'foglightr_a':['rhR|plastic'],'exhaust_a':['exhL|chrome','exhR|chrome'],'taillightC_a':['trunk|chrome'],'wingmirrorl_a':['mirL|plastic'],'wingmirrorr_a':['mirR|plastic']}
over=0
for f,n,o in re.findall(r'size (\S+)\.modelbin new (\d+) original (\d+)',t):
    r=int(n)/int(o)
    if f not in own: 
        if r>1: over+=1;print('over, no rule',f,round(r,3))
        continue
    if r>1: over+=1
    if r>1 or grow: print(f,round(r,3),end='; ')
    if r>1:
        for s in own[f]: fit[s]=fit.get(s,1)*(1/r)**1.2*.985
    elif grow and r<.94:
        for s in ([q for q in own[f] if q.endswith('paint')] or own[f]): fit[s]=fit.get(s,1)*min(1.6,(.97/r)**(1.5 if len(own[f])>1 else 1))
json.dump(fit,open(sys.argv[1],'w'));print('OVER',over)
