import sys,subprocess,shutil,hashlib,os,time
S,G,W=sys.argv[1:4];LIM=float(sys.argv[4]);new=S+'/build/caprice29_ok.zip';old=S+'/build/caprice30_ok.zip';dst=G+'/mediapc/cars/HOL_HSVGTS_14.zip';h=lambda f:hashlib.sha256(open(f,'rb').read()).hexdigest()
def running():
    r=subprocess.run(['tasklist'],capture_output=True,text=True,errors='replace');assert r.returncode==0 and len(r.stdout)>500;return 'forzahorizon6' in r.stdout.lower()
t=time.time();assert h(dst)==h(old),'installed file is not version 30, left alone'
shutil.copyfile(new,dst+'.tmp');assert h(dst+'.tmp')==h(new) # copied and checked beforehand, so the swap itself is instant
while True:
    if time.time()-t>LIM: os.remove(dst+'.tmp');sys.exit('Forza still open right now, NOT installed')
    if not running():
        try: os.replace(dst+'.tmp',dst);break
        except PermissionError: pass
    time.sleep(4)
time.sleep(1);print('Forza running again right after the swap:',running())
shutil.copyfile(new,W+'/caprice-mod/HOL_HSVGTS_14.zip')
print('VERSION 29 BACK',h(dst)==h(new),os.path.getsize(dst),'original',h(G+'/media/Cars/HOL_HSVGTS_14.zip')[:16],time.strftime('%H:%M:%S'))
