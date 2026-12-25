# split.sh slotsfile fitfile : six shares at once, then merge
S="C:/caprice-work"; B="/c/Program Files/Blender Foundation/Blender 4.5/blender.exe"; P="/c/Program Files/Blender Foundation/Blender 4.5/4.5/python/bin/python.exe"; cd "$S/scripts"; b=${1%.npz}; rm -f "$S/out/$b".part?.npz "$S/out/$1"
for i in 0 1 2 3 4 5; do SHARD=$i/6 timeout 100 "$B" -b --factory-startup -P split12.py -- "$S/scripts" "$S/out" $1 "$S/out/$2" > "$S/out/split$i.log" 2>&1 || echo "Error share $i exit $?" >> "$S/out/split$i.log" & done; wait
grep -hE "Error|line [0-9]|EXCEPTION" "$S"/out/split?.log
"$P" -I -c "
import numpy as np,sys
D={}
for i in range(6): z=np.load(sys.argv[1]+'.part%d.npz'%i);D.update({k:z[k] for k in z.files})
np.savez(sys.argv[1]+'.npz',**D);print('merged',len({k[:-4] for k in D if k.endswith('|0|p')}),'slots, triangles',[sum(len(D[k]) for k in D if k.endswith('|%d|p'%l)) for l in range(4)])" "$S/out/$b"
