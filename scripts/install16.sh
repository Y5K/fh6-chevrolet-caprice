S="C:/caprice-work"; G="D:/SteamLibrary/steamapps/common/ForzaHorizon6"; N="$S/build/caprice16_ok.zip"; D="$G/mediapc/cars/HOL_HSVGTS_14.zip"
[ -f "$N" ] || { echo "no checked build"; exit 1; }
while tasklist 2>/dev/null | grep -qi forzahorizon6; do sleep 5; done; sleep 3
tasklist | grep -qi forzahorizon6 && { echo "game reopened, not installed"; exit 2; }
cp "$N" "$D" && cmp "$N" "$D" && echo "INSTALLED $(date +%H:%M)"; sha256sum "$G/media/Cars/HOL_HSVGTS_14.zip" | cut -c1-16
