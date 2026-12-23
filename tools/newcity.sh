#!/bin/bash
# A checked bake into the game and into dist: copy, stations on the new ground, tests, release. Run: [BAKE=folder INDEX=its index.json] bash tools/newcity.sh
cd "$(dirname "$0")/.."; O=${BAKE:-tools/city/.cache_east/out}; cp -r $O/. public/city/
(cd $O; find . -type f) | while read f; do cmp -s "$O/$f" "public/city/$f" || echo "differs $f"; done
M=tools/city/.cache_east/marks; export OUTLINES=$M/outlines.json   # taken with the bake
export HOLD=$(for f in $(find public/city/landmarks -name '*.bin.gz' -newer $M/index.json); do n=$(basename $f .bin.gz); [ -f dist/city/landmarks/$n.bin.gz ] && ! cmp -s $f dist/city/landmarks/$n.bin.gz && case $n in trax_*|rice_eccles) ;; *) echo $n;; esac; done | tr '\n' ' ')
(cd tools/landmarks; D:/rally/geo/.venv/Scripts/python.exe -X utf8 build.py trax_library trax_trolley trax_900_east trax_temple_square trax_city_center trax_gallivan trax_courthouse trax_stadium trax_south_campus trax_fort_douglas trax_medical_center rice_eccles 2>&1 | tail -1)
node --no-warnings --test --experimental-transform-types src/**/*.test.ts src/*/*/*.test.ts 2>&1 | grep -E "tests |pass |fail |✖"
bash tools/release.sh 2>&1 | tail -4
node -e "const f=require('fs'),i=JSON.parse(f.readFileSync('dist/city/landmarks/index.json'));console.log(i.length,'listed, missing:',i.filter(x=>!f.existsSync('dist/city/landmarks/'+x+'.bin.gz')).join()||'none')"
cmp dist/city/city.bin $O/city.bin && cmp dist/city/dressing.json $O/dressing.json && echo "city and dressing are the new ones"
