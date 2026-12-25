S="C:/caprice-work"; B="/c/Program Files/Blender Foundation/Blender 4.5/blender.exe"; P="/c/Program Files/Blender Foundation/Blender 4.5/4.5/python/bin/python.exe"; O="D:/SteamLibrary/steamapps/common/ForzaHorizon6/media/Cars/HOL_HSVGTS_14.zip"; cd "$S/scripts"; rm -f "$S/build/caprice10.zip"
for i in 1 2 3 4 5 6 7 8 9 10; do bash split.sh slots10.npz fit10.json
timeout 58 "$B" -b --factory-startup -P build10.py -- "$S/scripts" "$S/hsv" "$S/out" "$O" "$S/build/caprice10.zip" all slots10.npz > "$S/out/b10.txt" 2>&1; grep -E "Error|line [0-9]|DOES NOT|MISSING|zip test" "$S/out/b10.txt"
G=$([ $i -le 3 ] && echo grow); cp "$S/out/fit10.json" "$S/out/fit10_used.json"; R=$("$P" -I tune10.py "$S/out/fit10.json" "$S/out/b10.txt" $G); echo "$i $R"; [ $i -ge 3 ] && echo "$R" | grep -q "OVER 0" && [ -f "$S/build/caprice10.zip" ] && break; done
[ -f "$S/build/caprice10.zip" ] || { echo NO ZIP; exit 1; }
( timeout 58 "$B" -b --factory-startup -P quality.py -- "$S/scripts" "$S/out" slots10.npz 2>&1 | grep -E "tris|Error" > "$S/out/q10.txt" ) &
( timeout 58 "$B" -b --factory-startup -P holes.py -- "$S/out" slots10.npz 2>&1 | grep -E "rays|near|Error" > "$S/out/h10.txt" ) &
for t in c10 p10; do timeout 58 "$B" -b --factory-startup -P close.py -- "$S/scripts" zip "$S/build/caprice10.zip" "$S/out" $t 2>&1 | grep -E "Error|EXCEPTION|line [0-9]"; done & wait
timeout 30 "$B" -b --factory-startup -P pair.py -- "$S/out" craw c10 pair10_ 2>&1 | grep -E "Error|line [0-9]" & timeout 30 "$B" -b --factory-startup -P pairp.py -- "$S/out" p10 parts10_ 2>&1 | grep -E "Error|line [0-9]" & wait
cat "$S/out/q10.txt" "$S/out/h10.txt"; ls -la "$S/out" | grep -E "pair10|parts10"
