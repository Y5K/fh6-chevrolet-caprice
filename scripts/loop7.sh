S="C:/caprice-work"; B="/c/Program Files/Blender Foundation/Blender 4.5/blender.exe"; P="/c/Program Files/Blender Foundation/Blender 4.5/4.5/python/bin/python.exe"; O="D:/SteamLibrary/steamapps/common/ForzaHorizon6/media/Cars/HOL_HSVGTS_14.zip"; cd "$S/scripts"; rm -f "$S/build/caprice7.zip"
for i in 1 2 3 4 5 6 7 8; do
timeout 58 "$B" -b --factory-startup -P split7.py -- "$S/scripts" "$S/out" slots7.npz "$S/out/fit7.json" > "$S/out/s7.txt" 2>&1; grep -E "TOTAL|fender|body.paint|Error|line [0-9]" "$S/out/s7.txt"
timeout 58 "$B" -b --factory-startup -P build7.py -- "$S/scripts" "$S/hsv" "$S/out" "$O" "$S/build/caprice7.zip" all slots7.npz > "$S/out/b7.txt" 2>&1; grep -E "Error|line [0-9]|DOES NOT|zip test" "$S/out/b7.txt"
G=$([ $i -le 3 ] && echo grow); R=$("$P" -I tune7.py "$S/out/fit7.json" "$S/out/b7.txt" $G); echo "$R"; echo "$R" | grep -q "OVER 0" && [ -f "$S/build/caprice7.zip" ] && break; done
( timeout 58 "$B" -b --factory-startup -P quality.py -- "$S/scripts" "$S/out" slots7.npz 2>&1 | grep -E "tris|Error|line [0-9]" > "$S/out/q7.txt" ) &
( timeout 58 "$B" -b --factory-startup -P holes.py -- "$S/out" slots7.npz 2>&1 | grep -E "rays|near|Error|line [0-9]" > "$S/out/h7.txt" ) &
( timeout 58 "$B" -b --factory-startup -P holes.py -- "$S/out" slots6.npz 2>&1 | grep -E "rays|Error|line [0-9]" > "$S/out/h6.txt" ) &
( timeout 58 "$B" -b --factory-startup -P close.py -- "$S/scripts" zip "$S/build/caprice7.zip" "$S/out" c7 2>&1 | grep -E "Error|line [0-9]" ) & wait
timeout 30 "$B" -b --factory-startup -P pair.py -- "$S/out" craw c7 pair7_ 2>&1 | grep -E "Error|line [0-9]"
cat "$S/out/q7.txt"; echo "holes installed version:"; cat "$S/out/h6.txt"; echo "holes new:"; cat "$S/out/h7.txt"; ls "$S/out" | grep pair7
