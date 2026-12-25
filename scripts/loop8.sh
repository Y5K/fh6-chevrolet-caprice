S="C:/caprice-work"; B="/c/Program Files/Blender Foundation/Blender 4.5/blender.exe"; P="/c/Program Files/Blender Foundation/Blender 4.5/4.5/python/bin/python.exe"; O="D:/SteamLibrary/steamapps/common/ForzaHorizon6/media/Cars/HOL_HSVGTS_14.zip"; cd "$S/scripts"; rm -f "$S/build/caprice8.zip"
for i in 1 2 3 4 5 6 7 8; do
timeout 58 "$B" -b --factory-startup -P split8.py -- "$S/scripts" "$S/out" slots8.npz "$S/out/fit8.json" > "$S/out/s8.txt" 2>&1; grep -E "TOTAL|fender|body.paint|Error|line [0-9]" "$S/out/s8.txt"
timeout 58 "$B" -b --factory-startup -P build8.py -- "$S/scripts" "$S/hsv" "$S/out" "$O" "$S/build/caprice8.zip" all slots8.npz > "$S/out/b8.txt" 2>&1; grep -E "Error|line [0-9]|DOES NOT|zip test" "$S/out/b8.txt"
G=$([ $i -le 3 ] && echo grow); R=$("$P" -I tune8.py "$S/out/fit8.json" "$S/out/b8.txt" $G); echo "$R"; echo "$R" | grep -q "OVER 0" && [ -f "$S/build/caprice8.zip" ] && break; done
( timeout 58 "$B" -b --factory-startup -P quality.py -- "$S/scripts" "$S/out" slots8.npz 2>&1 | grep -E "tris|Error|line [0-9]" > "$S/out/q8.txt" ) &
( timeout 58 "$B" -b --factory-startup -P holes.py -- "$S/out" slots8.npz 2>&1 | grep -E "rays|near|Error|line [0-9]" > "$S/out/h8.txt" ) &
( timeout 58 "$B" -b --factory-startup -P holes.py -- "$S/out" slots6.npz 2>&1 | grep -E "rays|Error|line [0-9]" > "$S/out/h6.txt" ) &
( timeout 58 "$B" -b --factory-startup -P close.py -- "$S/scripts" zip "$S/build/caprice8.zip" "$S/out" c8 2>&1 | grep -E "Error|line [0-9]" ) & wait
timeout 30 "$B" -b --factory-startup -P pair.py -- "$S/out" craw c8 pair8_ 2>&1 | grep -E "Error|line [0-9]"
cat "$S/out/q8.txt"; echo "holes installed version:"; cat "$S/out/h6.txt"; echo "holes new:"; cat "$S/out/h8.txt"; ls "$S/out" | grep pair8
