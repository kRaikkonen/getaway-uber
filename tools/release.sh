#!/bin/bash
# Builds, tries both tiers in a headless browser, and only then copies into dist (served at 5182). Run: bash tools/release.sh
set -e; cd "$(dirname "$0")/.."; npx tsc --noEmit -p .
rm -rf dist_next; VITE_GOOGLE_MAPS_KEY= npx vite build --outDir dist_next --emptyOutDir > /dev/null 2>&1
(cd dist_next && rm -rf tex props veg enginesim puddles rain city/ground.r16 city/roofs.r16 cars/index.json cars/*/*.json cars/*/*.binz vehicle/cars.json.* vehicle/suv.*)   # of the whole car models the game takes the textures only; the rest is in cabins/ (tools/vehicle/cabin_slim.mjs)
# only the landmarks the last bake made room for: in later ones the plain houses still stand
# KEEP=1: a release of code only, while models are being changed: the last release's models and dressing stay
# (a bake that is still running, or not copied to public yet: the list of the last release goes with the city of the last release)
if [ -z "$KEEP" ] && cmp -s public/city/city.bin ${BAKE:-tools/city/.cache_east/out}/city.bin; then cp ${INDEX:-tools/city/.cache_east/index_baked.json} dist_next/city/landmarks/index.json; 
  # what belongs to the bake: its outlines; models a modeller has touched since it was made stay as last released (HOLD, from newcity.sh)
  [ -f "$OUTLINES" ] && cp "$OUTLINES" dist_next/city/landmarks/outlines.json; for i in $HOLD; do cp dist/city/landmarks/$i.bin.gz dist_next/city/landmarks/; done; echo "as last released: ${HOLD:-none}"
else rm -rf dist_next/city/landmarks; cp -r dist/city/landmarks dist_next/city/; cp dist/city/dressing.json dist_next/city/; echo 'city and landmarks of the last release'; fi
node tools/serve.mjs dist_next 5186 & P=$!
trap 'kill $P 2>/dev/null' EXIT; sleep 1; curl -sf -o /dev/null http://127.0.0.1:5186/; ok=1
for q in "?manual&lite 852x393" "?manual 1600x900"; do set -- $q
  o=$(node tools/shot.mjs "http://127.0.0.1:5186/$1" --size $2 --timeout 90 --wait 'window.__game' --do 'const G=__game;G.game.cmd({t:"start",tier:"day"});await G.run(60);const t=performance.now();await G.run(60);return "OK "+G.game.view.phase+" "+((performance.now()-t)/60).toFixed(1)+" ms "+G.renderer.info.render.triangles+" tris"' 2>&1) || true
  echo "$1: $(echo "$o" | grep '\[do\]')"; echo "$o" | grep -q 'OK raid' || { ok=0; echo "$o" | grep -v favicon | head -5; }
done
[ $ok = 1 ] || { echo "NOT copied"; exit 1; }
python -X utf8 - <<'P'
import os,re,shutil,filecmp
k=re.search(r'VITE_GOOGLE_MAPS_KEY=(\S+)',open('.env.local',encoding='utf8').read()).group(1).encode()
L=[os.path.relpath(os.path.join(r,f),'dist_next') for r,_,fs in os.walk('dist_next') for f in fs]
assert not [f for f in L if k in open(os.path.join('dist_next',f),'rb').read()], 'the Google key is in the build'
n=0
for f in sorted(L,key=lambda f:f=='index.html'):
    a,b=os.path.join('dist_next',f),os.path.join('dist',f); os.makedirs(os.path.dirname(b),exist_ok=True)
    if not os.path.exists(b) or not filecmp.cmp(a,b,False): shutil.copyfile(a,b); n+=1
print('copied',n,'of',len(L),'- no key inside')
P
