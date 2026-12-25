S="C:/caprice-work"; B="/c/Program Files/Blender Foundation/Blender 4.5/blender.exe"; rm -f "$S/ss/sk_$1"_*
SLOTSET='bumperF|paint' SA=$2 BF=$3 TOL=$4 timeout 60 "$B" -b --factory-startup -P split23.py -- "$S/scripts" "$S/out" t_$1.npz "$S/out/fit22_used.json" > "$S/out/t_$1.log" 2>&1; echo "$1 $(grep -E 'SLOT|Error' "$S/out/t_$1.log")"
for n in 1 2 3; do timeout 30 "$B" -b --factory-startup -P skinview.py -- "$S" t_$1.npz $1 > "$S/out/tv_$1.log" 2>&1; [ -f "$S/ss/sk_$1_d.png" ] && break; done
