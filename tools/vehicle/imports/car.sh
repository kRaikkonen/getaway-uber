#!/bin/bash
# car.sh import <id..> : GLB -> out/<id> with its config, and the sheet shots/imports/<id>.jpg
# car.sh bake <id..>   : out/<id> -> public/cars/<id>, public/vehicle/<id>.*, public/cabins/<id>, the catalogue (two at a time)
# car.sh shots <id..>  : as the game draws it: shots/imports/<id>_game.jpg (six views by day, front and rear lamps lit), shots/imports/<id>_cabin.jpg
cd /d/rally/Getaway; PY="D:/rally/geo/.venv/Scripts/python.exe -X utf8"; what=$1; shift; I=tools/vehicle/imports; S=shots/imports
imp() { $PY $I/glb.py $1 > $S/$1.log 2>&1 || tail -3 $S/$1.log; $PY $I/look.py $1 > /dev/null 2>&1; grep -h "WARNING" $S/$1.log | cut -c1-200 | sed "s/^/$1 /"; }
bake() { [ -f $I/out/$1/car.json ] || { echo "$1 not imported"; return; }; mkdir -p public/cars/$1; rm -rf public/cars/$1/tex; cp -r $I/out/$1/* public/cars/$1/
  node tools/vehicle/build.mjs $1 > $S/$1.bake.log 2>&1 & local p=$!; node --no-warnings --experimental-transform-types tools/vehicle/cabin_slim.mjs $1 > $S/$1.slim.log 2>&1 || tail -3 $S/$1.slim.log; wait $p || tail -4 $S/$1.bake.log
  echo "$1 $(grep -h 'whole\|lod0 [0-9]' $S/$1.bake.log | cut -c1-90 | tr '\n' ' ') $(tail -1 $S/$1.slim.log | cut -c1-120)"; }
shot() { local try o P; P=$(node -e "import('./tools/vehicle/imports/specs.mjs').then(m=>console.log(m.SPECS['$1'][17]))"); for try in 1 2 3; do o=$(node tools/shot.mjs http://127.0.0.1:5180/dev/car.html --size 1280x640 --do "mode('day'); await show('$1',$P,'')" --do "orbit(35,1.25,6.6)" --sleep 500 --out $S/$1_1.jpg --do "orbit(150,1.35,6.6)" --sleep 250 --out $S/$1_2.jpg --do "orbit(90,0.95,6.2)" --sleep 250 --out $S/$1_3.jpg --do "orbit(28,0.9,2.6,0.62,0.55,-1.9)" --sleep 250 --out $S/$1_4.jpg --do "orbit(80,0.55,2.1,0.4,0.8,-1.35)" --sleep 250 --out $S/$1_5.jpg --do "orbit(155,1.1,2.8,0.8,0.5,2.0)" --sleep 250 --out $S/$1_6.jpg --do "mode('night'); lamps(1,0.8,1,0,0.7,1,1); orbit(14,0.95,3.6,0,0.72,-1.7,26)" --sleep 700 --out $S/$1_7.jpg --do "orbit(166,1.05,3.6,0,0.8,1.8,26)" --sleep 300 --out $S/$1_8.jpg 2>&1); [ -s $S/$1_8.jpg ] && break; done; echo "$o" | grep -i "rror" | grep -v favicon | head -2
  $PY tools/vehicle/sheet.py $S/$1_game.jpg 2 720 $S/$1_{1,2,3,4,5,6,7,8}.jpg > /dev/null; rm -f $S/$1_[1-8].jpg
  for try in 1 2; do o=$(timeout 110 node shots/tmp/cabins.mjs im 5180 "" $1); echo "$o" | grep -q "inside true" && break; done; echo "$o" | cut -c1-160; $PY tools/vehicle/sheet.py $S/$1_cabin.jpg 2 720 shots/lots/im_$1_{0,1,2,3}.jpg > /dev/null; rm -f shots/lots/im_$1_*; }
case $what in
 import) for i in "$@"; do imp $i & done; wait;;
 bake) n=0; for i in "$@"; do bake $i & n=$((n+1)); [ $((n%2)) = 0 ] && wait; done; wait; node $I/catalog.mjs | cut -c1-60;;
 shots) node $I/catalog.mjs > /dev/null; for i in "$@"; do shot $i; done;;
esac
