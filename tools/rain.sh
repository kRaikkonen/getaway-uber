#!/bin/bash
# the driver's seat in the rain, standing and driving: tools/rain.sh <name> <size> <query> <weather> [camera]
cd "$(dirname "$0")/.."
timeout 110 node tools/shot.mjs "http://127.0.0.1:${PORT:-5180}/?manual$3" --size $2 --timeout 60 --wait 'window.__ready' \
 --do "const G=window.__game;G.game.cmd({t:'setting',key:'camera',value:${5:-2}});G.game.cmd({t:'setting',key:'weather',value:'$4'});G.game.cmd({t:'start',tier:'day'});G.manual(true);await G.run(60);await new Promise(r=>setTimeout(r,6000));await G.run(240);return 'standing '+G.player.speed.toFixed(1)" --out shots/$1_0.jpg \
 --do "const G=window.__game,P=G.player;const E=[[1700,-93,1100,-93]];dispatchEvent(new KeyboardEvent('keydown',{code:'KeyW',key:'w'}));await G.run(420);const t=performance.now();await G.run(60);return 'driving '+(P.speed*3.6).toFixed(0)+' km/h '+((performance.now()-t)/60).toFixed(1)+' ms'" --out shots/$1_1.jpg \
 --do "const G=window.__game;G.game.cmd({t:'setting',key:'weather',value:'$4'});dispatchEvent(new KeyboardEvent('keydown',{code:'KeyA',key:'a'}));await G.run(50);G.cabin.splash&&G.cabin.splash(0.9,true,0.95);await G.run(4);return 'splash'" --out shots/$1_2.jpg 2>&1 | grep -v favicon | cut -c1-300
