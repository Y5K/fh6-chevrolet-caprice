# split.sh slotsfile fitfile : six shares at once, then merge
S="C:/caprice-work"; B="/c/Program Files/Blender Foundation/Blender 4.5/blender.exe"; P="/c/Program Files/Blender Foundation/Blender 4.5/4.5/python/bin/python.exe"; cd "$S/scripts"; b=${1%.npz}; rm -f "$S/out/$b".part?.npz "$S/out/$1"
for i in 0 1 2 3 4 5; do SHARD=$i/6 timeout 100 "$B" -b --factory-startup -P split20.py -- "$S/scripts" "$S/out" $1 "$S/out/$2" > "$S/out/split$i.log" 2>&1 || echo "Error share $i exit $?" >> "$S/out/split$i.log" & done; wait
grep -hE "Error|line [0-9]|EXCEPTION" "$S"/out/split?.log
"$P" -I -c "
import numpy as np,sys
D={}
for i in range(6): z=np.load(sys.argv[1]+'.part%d.npz'%i);D.update({k:z[k] for k in z.files})

for l in range(4): # the floor is simplified as one piece, then shared between three files, so the joins match exactly
    p,n=D.pop('und|under|%d|p'%l),D.pop('und|under|%d|n'%l);z=p[:,:,2].mean(1);r=np.digitize(z,[-1.55,.72])
    for i,k in enumerate('RMF'):
        s=r==i
        if not s.any(): s[np.abs(z-(-2,-.4,1.4)[i]).argmin()]=True
        D['und%s|under|%d|p'%(k,l)]=p[s];D['und%s|under|%d|n'%(k,l)]=n[s]
np.savez(sys.argv[1]+'.npz',**D);print('merged',len({k[:-4] for k in D if k.endswith('|0|p')}),'slots, triangles',[sum(len(D[k]) for k in D if k.endswith('|%d|p'%l)) for l in range(4)])" "$S/out/$b"
