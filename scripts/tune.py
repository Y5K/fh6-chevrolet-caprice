import json,sys,re
fit=json.load(open(sys.argv[1]));t=open(sys.argv[2]).read();own={'body_a':['body|paint','body|chrome'],'bumperR_a':['bumperR|paint','body|plastic'],'doorhandlelf_a':['doorL|paint','doorR|paint','doorL|plastic','doorR|plastic'],'doorhandlelr_a':['rdoor|paint','rdoor|plastic','rdoor|chrome'],'skirtl_a':['sill|paint'],'trunk_a':['trunk|paint','trunk|chrome','trunk|gold'],'grille_a':['grille|plastic'],'glasslhl_a':['headglassL|glass'],'glassrhl_a':['headglassR|glass'],'glasslf':['glassDL|glass'],'glassrf':['glassDR|glass'],'fenders_a':['fender|paint'],'bumperf_a':['bumperF|paint','bumperF|plastic','grille|chrome','grille|gold']}
over=0
for f,n,o in re.findall(r'size (\S+)\.modelbin new (\d+) original (\d+)',t):
    r=int(n)/int(o)
    if r>1:
        over+=1;print('over',f,round(r,3))
        for s in own[f]: fit[s]=fit.get(s,1)*(1/r)**1.15*.99
json.dump(fit,open(sys.argv[1],'w'));print('OVER',over)
