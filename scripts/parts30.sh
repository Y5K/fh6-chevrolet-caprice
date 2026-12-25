# parts30.sh points : side panels, red lamps, clear strips -> slots30
S=/c/caprice-work; cd $S/scripts; B="/c/Program Files/Blender Foundation/Blender 4.5/blender.exe"; D="C:/caprice-work"
r(){ timeout 60 "$B" -b --factory-startup -P "$@" < /dev/null 2>&1 | grep -E "Error|line [0-9]|deg median|points now|LED|per dist" | cut -c1-260; }
r quarter30b.py -- "$D" slots29 slots30a $1; r lamp30.py -- "$D" slots30a slots30b; r crystal30.py -- "$D" slots30b slots30
