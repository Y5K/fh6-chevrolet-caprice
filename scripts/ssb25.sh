S="C:/caprice-work"; B="/c/Program Files/Blender Foundation/Blender 4.5/blender.exe"; cd "$S/scripts"; rm -f "$S"/ss/$1_*.png
timeout 80 "$B" -b --factory-startup -P ssbuild25.py -- "$S" < /dev/null 2>&1 | grep -vE "^Blender|quit|^$|Saved|Info:|Warning|ys,ds" | tail -25
for i in 1 2 3; do timeout 60 "$B" -b --factory-startup -P ssshow25.py -- "$S" $1 < /dev/null > "$S/ss/show.log" 2>&1; [ -f "$S/ss/$1_n3.png" ] && break; done; grep -E "Error|line [0-9]" "$S/ss/show.log"; ls "$S/ss" | grep "^$1_"
