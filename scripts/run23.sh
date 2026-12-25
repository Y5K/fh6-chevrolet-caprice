S="C:/caprice-work"; B="/c/Program Files/Blender Foundation/Blender 4.5/blender.exe"; cd "$S/scripts"; Z="$S/build/caprice23.zip"
bash fit23.sh 23; [ -f "$Z" ] || { echo NO ZIP; exit 1; }
bash checks.sh "$Z" 23 | grep -vE ", False\)" | cut -c1-120
q(){ timeout 58 "$B" -b --factory-startup -P quality.py -- "$S/scripts" "$S/out" slots23.npz 2>&1 | grep -E "bumperF|hood|orn|Error"; }
h(){ timeout 58 "$B" -b --factory-startup -P holes.py -- "$S/out" slots23.npz 2>&1 | grep -E "rays|Error"; }
r(){ for n in 1 2 3 4; do timeout 40 "$B" -b --factory-startup -P front.py -- "$S" b "$Z" $1 > "$S/ss/fr_$1.log" 2>&1; [ -f "$S/ss/b_$1.png" ] && return; done; echo "$1 failed"; grep -E "Error|line [0-9]" "$S/ss/fr_$1.log"; }
q & h & r f & r q & wait; r orn & r all & r c & r fog & wait; ls "$S/ss" | grep ^b_
