S="C:/caprice-work"; B="/c/Program Files/Blender Foundation/Blender 4.5/blender.exe"; P="/c/Program Files/Blender Foundation/Blender 4.5/4.5/python/bin/python.exe"; O="D:/SteamLibrary/steamapps/common/ForzaHorizon6/media/Cars/HOL_HSVGTS_14.zip"; cd "$S/scripts"; rm -f "$S/build/caprice11.zip"
for i in 1 2 3 4 5 6 7 8 9 10; do bash split11.sh slots11.npz fit11.json
timeout 58 "$B" -b --factory-startup -P build10.py -- "$S/scripts" "$S/hsv" "$S/out" "$O" "$S/build/caprice11.zip" all slots11.npz > "$S/out/b11.txt" 2>&1; grep -E "Error|line [0-9]|DOES NOT|MISSING|zip test" "$S/out/b11.txt"
G=$([ $i -le 4 ] && echo grow); cp "$S/out/fit11.json" "$S/out/fit11_used.json"; R=$("$P" -I tune10.py "$S/out/fit11.json" "$S/out/b11.txt" $G); echo "$i $R"; [ $i -ge 4 ] && echo "$R" | grep -q "OVER 0" && [ -f "$S/build/caprice11.zip" ] && break; done
[ -f "$S/build/caprice11.zip" ] || { echo NO ZIP; exit 1; }
( timeout 58 "$B" -b --factory-startup -P quality.py -- "$S/scripts" "$S/out" slots11.npz 2>&1 | grep -E "tris|Error" > "$S/out/q11.txt" ) &
( timeout 58 "$B" -b --factory-startup -P holes.py -- "$S/out" slots11.npz 2>&1 | grep -E "rays|near|Error" > "$S/out/h11.txt" ) &
for t in c11 p10; do timeout 58 "$B" -b --factory-startup -P close.py -- "$S/scripts" zip "$S/build/caprice11.zip" "$S/out" $t 2>&1 | grep -E "Error|EXCEPTION|line [0-9]"; done & wait
timeout 30 "$B" -b --factory-startup -P pair.py -- "$S/out" craw c11 pair11_ 2>&1 | grep -E "Error|line [0-9]" & timeout 30 "$B" -b --factory-startup -P pairp.py -- "$S/out" p11 parts11_ 2>&1 | grep -E "Error|line [0-9]" & wait
cat "$S/out/q11.txt" "$S/out/h11.txt"; ls -la "$S/out" | grep -E "pair11|parts11"
