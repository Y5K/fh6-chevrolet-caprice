# loop.sh N : build version N with splitN.py until every file fits, render, score, check
V=$1; S="C:/caprice-work"; B="/c/Program Files/Blender Foundation/Blender 4.5/blender.exe"; P="/c/Program Files/Blender Foundation/Blender 4.5/4.5/python/bin/python.exe"; O="D:/SteamLibrary/steamapps/common/ForzaHorizon6/media/Cars/HOL_HSVGTS_14.zip"; Z="$S/build/caprice$V.zip"; cd "$S/scripts"; rm -f "$Z"
for i in 1 2 3 4 5; do bash split$V.sh slots$V.npz fit$V.json
timeout 58 "$B" -b --factory-startup -P build22.py -- "$S/scripts" "$S/hsv" "$S/out" "$O" "$Z" all slots$V.npz > "$S/out/b$V.txt" 2>&1; grep -E "Error|line [0-9]|DOES NOT|zip test" "$S/out/b$V.txt"
grep -q "Traceback" "$S/out/b$V.txt" && ! grep -q "TOO BIG" "$S/out/b$V.txt" && { echo BUILD CRASHED; exit 1; }
cp "$S/out/fit$V.json" "$S/out/fit${V}_used.json"; R=$("$P" -I tune22.py "$S/out/fit$V.json" "$S/out/b$V.txt"); echo "$i $R"; echo "$R" | grep -q "OVER 0" && [ -f "$Z" ] && break; done
[ -f "$Z" ] || { echo NO ZIP; exit 1; }
