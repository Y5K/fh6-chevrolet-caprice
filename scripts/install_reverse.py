# puts the reverse button file into the mod folder once Forza is closed; never overwrites. args S G LIM
import sys,subprocess,shutil,hashlib,os,time
S,G=sys.argv[1:3];LIM=float(sys.argv[3]);new=S+'/build/reverse_btn.zip';dst=G+'/mediapc/inputmappingprofiles.zip';org=G+'/media/inputmappingprofiles.zip';h=lambda f:hashlib.sha256(open(f,'rb').read()).hexdigest()
def running():
    r=subprocess.run(['tasklist'],capture_output=True,text=True,errors='replace');assert r.returncode==0 and len(r.stdout)>500;return 'forzahorizon6' in r.stdout.lower()
assert h(new).startswith('a306f7e90ee3c308');assert h(org).startswith('8b2cfee7391d36ff'),'original controls file changed, stopped';t=time.time()
while running():
    if time.time()-t>LIM: sys.exit('Forza still open right now, NOT added')
    time.sleep(4)
assert not os.path.exists(dst),'a controls file is already in the mod folder, left alone'
shutil.copyfile(new,dst);time.sleep(1);print('Forza running right after:',running())
print('ADDED',h(dst)==h(new),os.path.getsize(dst),'original unchanged',h(org).startswith('8b2cfee7391d36ff'),'car',h(G+'/mediapc/cars/HOL_HSVGTS_14.zip')[:16],time.strftime('%H:%M:%S'))
