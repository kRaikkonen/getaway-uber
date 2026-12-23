#!/bin/bash
# What a player sees: the chase camera behind the car at given places. tools/drive.sh <out> <size> <query> "x,z,heading(rad)" ...   (TIER, W=weather)
cd "$(dirname "$0")/.."; out=$1 size=$2 q=$3; shift 3
a=(--do "const G=window.__game;G.game.cmd({t:'setting',key:'camera',value:0});G.game.cmd({t:'setting',key:'weather',value:'${W:-clear}'});G.game.cmd({t:'start',tier:'${TIER:-day}'});G.manual(true);const s=document.createElement('style');s.textContent='.tips{display:none!important}';document.head.append(s);await G.run(400);return 1")
i=0; for v in "$@"; do a+=(--do "const G=window.__game;G.player.place($v,G.city.query);G.cam.snap&&G.cam.snap();await G.run(60);await new Promise(r=>setTimeout(r,1500));await G.run(60);return G.renderer.info.render.triangles" --out shots/_d_$i.png); i=$((i+1)); done
timeout 250 node tools/shot.mjs "http://127.0.0.1:${PORT:-5180}/?manual$q" --size $size ${DPR:+--dpr $DPR} --timeout 60 --wait 'window.__ready' "${a[@]}" 2>&1 | grep -E "rror|do\]" | cut -c1-200
for k in $(seq 0 $((i-1))); do mv shots/_d_$k.png shots/${out}_$k.png; done
