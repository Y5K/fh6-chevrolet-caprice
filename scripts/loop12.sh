S="C:/caprice-work"; B="/c/Program Files/Blender Foundation/Blender 4.5/blender.exe"; P="/c/Program Files/Blender Foundation/Blender 4.5/4.5/python/bin/python.exe"; O="D:/SteamLibrary/steamapps/common/ForzaHorizon6/media/Cars/HOL_HSVGTS_14.zip"; cd "$S/scripts"; rm -f "$S/build/caprice12.zip"
for i in 1 2 3 4 5 6 7 8 9 10; do bash split12.sh slots12.npz fit12.json
timeout 58 "$B" -b --factory-startup -P build10.py -- "$S/scripts" "$S/hsv" "$S/out" "$O" "$S/build/caprice12.zip" all slots12.npz > "$S/out/b12.txt" 2>&1; grep -E "Error|line [0-9]|DOES NOT|MISSING|zip test" "$S/out/b12.txt"
G=$([ $i -le 0 ] && echo grow); cp "$S/out/fit12.json" "$S/out/fit12_used.json"; R=$("$P" -I tune10.py "$S/out/fit12.json" "$S/out/b12.txt" $G); echo "$i $R"; [ $i -ge 1 ] && echo "$R" | grep -q "OVER 0" && [ -f "$S/build/caprice12.zip" ] && break; done
[ -f "$S/build/caprice12.zip" ] || { echo NO ZIP; exit 1; }
( timeout 58 "$B" -b --factory-startup -P quality.py -- "$S/scripts" "$S/out" slots12.npz 2>&1 | grep -E "tris|Error" > "$S/out/q12.txt" ) &
( timeout 58 "$B" -b --factory-startup -P holes.py -- "$S/out" slots12.npz 2>&1 | grep -E "rays|near|Error" > "$S/out/h12.txt" ) &
for t in c12 p10; do timeout 58 "$B" -b --factory-startup -P close.py -- "$S/scripts" zip "$S/build/caprice12.zip" "$S/out" $t 2>&1 | grep -E "Error|EXCEPTION|line [0-9]"; done & wait
timeout 30 "$B" -b --factory-startup -P pair.py -- "$S/out" craw c12 pair12_ 2>&1 | grep -E "Error|line [0-9]" & timeout 30 "$B" -b --factory-startup -P pairp.py -- "$S/out" p12 parts12_ 2>&1 | grep -E "Error|line [0-9]" & wait
cat "$S/out/q12.txt" "$S/out/h12.txt"; ls -la "$S/out" | grep -E "pair12|parts12"
