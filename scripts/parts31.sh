# parts31.sh points smallest-piece : version 29 + new right side panel -> slots31, then the car file
S=/c/caprice-work; cd $S/scripts; B="/c/Program Files/Blender Foundation/Blender 4.5/blender.exe"; D="C:/caprice-work"
r(){ timeout 60 "$B" -b --factory-startup -P "$@" < /dev/null 2>&1 | grep -E "Error|line [0-9]|R points|moved|per level" | cut -c1-420; }
r quarter31.py -- "$D" slots29 slots31a $1; r move31.py -- "$D" slots31a slots31 ${2:-45}; bash mk31.sh
