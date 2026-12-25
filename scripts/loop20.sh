# loop.sh N : build version N with splitN.py until every file fits, render, score, check
V=$1; S="C:/caprice-work"; B="/c/Program Files/Blender Foundation/Blender 4.5/blender.exe"; P="/c/Program Files/Blender Foundation/Blender 4.5/4.5/python/bin/python.exe"; O="D:/SteamLibrary/steamapps/common/ForzaHorizon6/media/Cars/HOL_HSVGTS_14.zip"; Z="$S/build/caprice$V.zip"; cd "$S/scripts"; rm -f "$Z"
for i in 1 2 3 4 5; do bash split$V.sh slots$V.npz fit$V.json
timeout 58 "$B" -b --factory-startup -P build20.py -- "$S/scripts" "$S/hsv" "$S/out" "$O" "$Z" all slots$V.npz > "$S/out/b$V.txt" 2>&1; grep -E "Error|line [0-9]|DOES NOT|zip test" "$S/out/b$V.txt"
grep -q "Traceback" "$S/out/b$V.txt" && ! grep -q "TOO BIG" "$S/out/b$V.txt" && { echo BUILD CRASHED; exit 1; }
cp "$S/out/fit$V.json" "$S/out/fit${V}_used.json"; R=$("$P" -I tune20.py "$S/out/fit$V.json" "$S/out/b$V.txt"); echo "$i $R"; echo "$R" | grep -q "OVER 0" && [ -f "$Z" ] && break; done
[ -f "$Z" ] || { echo NO ZIP; exit 1; }
( timeout 58 "$B" -b --factory-startup -P quality.py -- "$S/scripts" "$S/out" slots$V.npz 2>&1 | grep -E "tris|Error" > "$S/out/q$V.txt" ) & ( timeout 58 "$B" -b --factory-startup -P holes.py -- "$S/out" slots$V.npz 2>&1 | grep -E "rays|near|Error" | head -5 > "$S/out/h$V.txt" ) & wait
timeout 55 "$B" -b --factory-startup -P close.py -- "$S/scripts" raw "$S/out/rawslots.npz" "$S/out" praw > /dev/null 2>&1
timeout 55 "$B" -b --factory-startup -P close.py -- "$S/scripts" slots "$S/out/slots$V.npz" "$S/out" g$V > /dev/null 2>&1; timeout 30 "$B" -b --factory-startup -P pairp.py -- "$S/out" g$V gaps${V}_ 2>&1 | grep Error
for t in c$V p$V; do ( for n in 1 2 3; do timeout 45 "$B" -b --factory-startup -P close.py -- "$S/scripts" zip "$Z" "$S/out" $t > "$S/out/r$t.log" 2>&1 && break; echo "render $t try $n failed"; done ) & done; wait
timeout 30 "$B" -b --factory-startup -P pair.py -- "$S/out" craw c$V pair${V}_ 2>&1 | grep Error; timeout 30 "$B" -b --factory-startup -P pairp.py -- "$S/out" p$V parts${V}_ 2>&1 | grep Error
cat "$S/out/q$V.txt" "$S/out/h$V.txt"; ls "$S/out" | grep -E "(pair|parts)${V}_"; bash checks.sh "$Z" $V
