#!/bin/bash
# dist to the website, then the site itself is opened twice. Run: bash tools/publish.sh  (the invitation code never appears in the output)
cd "$(dirname "$0")/.."; node tools/site.mjs | cut -c1-20; L=shots/deploy.log; : > $L
for i in 1 2 3 4; do MSYS_NO_PATHCONV=1 timeout 700 wsl.exe -d Ubuntu-22.04 -u leo -- bash /mnt/d/rally/Getaway/tools/deploy.sh 2>&1 | grep -v "@" | tr '\r' '\n' | cut -c1-200 >> $L; grep -q "Deployment complete" $L && break; sleep 5; done; tail -1 $L; sleep 15
K=$(cat .invite_code); U=https://getaway-cef.pages.dev; curl -s -o /dev/null -m 30 -w "no code %{http_code}\n" $U/
for i in $(seq 20); do curl -s -L -m 30 -b "gk=$K" "$U/index.html" | cmp -s - dist/index.html && break; sleep 5; done   # the new version needs a moment to be served
for f in index.html city/city.bin city/dressing.json city/landmarks/index.json; do curl -s -L -m 200 -b "gk=$K" $U/$f | cmp -s - dist/$f && echo "same $f" || echo "DIFFERS $f"; done
for i in 1 2; do timeout 130 node tools/shot.mjs "$U/?k=$K&manual&lite" --size 852x393 --dpr 2 --touch --timeout 110 --wait 'window.__ready' --do 'const G=__game;G.manual(true);G.game.cmd({t:"start",tier:"day"});await G.run(200);return "OK "+G.game.view.phase+" "+G.renderer.info.render.triangles' 2>&1 | sed "s/$K/CODE/g" | grep "shot\]\|\[do" | cut -c1-200; done
