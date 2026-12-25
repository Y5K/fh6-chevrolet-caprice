# split28.sh outname HF T28json slotset : chosen parts only, six shares at once
S="C:/caprice-work"; B="/c/Program Files/Blender Foundation/Blender 4.5/blender.exe"; cd "$S/scripts"; b=$1; echo '{}' > "$S/out/fit_one.json"; rm -f "$S/out/$b".part?.npz
export HF=$2 T28="$3"; IFS='/' read -ra G <<< "$4"
for i in "${!G[@]}"; do SLOTSET="${G[$i]}" timeout 100 "$B" -b --factory-startup -P split28.py -- "$S/scripts" "$S/out" $b.g$i.npz "$S/out/fit_one.json" > "$S/out/s28_$b.$i.log" 2>&1 || echo "Error group $i exit $?" >> "$S/out/s28_$b.$i.log" & done; wait
grep -hE "Error|line [0-9]|^SLOT|HIDDEN|denser|seen through" "$S"/out/s28_$b.?.log
