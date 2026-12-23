#!/bin/bash
# GPU+CPU time of a frame at given places, camera behind the car: tools/ftime.sh <port> <size> <query> "x,z,heading" ...
cd "$(dirname "$0")/.."; port=$1 size=$2 q=$3; shift 3
a=(--do "const G=window.__game;G.game.cmd({t:'setting',key:'weather',value:'clear'});G.game.cmd({t:'start',tier:'day'});G.manual(true);await G.run(300);return 1")
for v in "$@"; do a+=(--do "const G=window.__game,Q=G.renderer.backend.device.queue;G.player.place($v,G.city.query);await G.run(90);await Q.onSubmittedWorkDone();const r=[];for(let k=0;k<5;k++){const t=performance.now();await G.run(40);await Q.onSubmittedWorkDone();r.push((performance.now()-t)/40);}r.sort((a,b)=>a-b);return 'ms '+r[0].toFixed(2)+' '+r[2].toFixed(2)"); done
node tools/shot.mjs "http://127.0.0.1:$port/?manual$q" --size $size --dpr ${DPR:-1} --timeout 60 --wait 'window.__ready' "${a[@]}" --out shots/_ft.png 2>&1 | grep "ms "
