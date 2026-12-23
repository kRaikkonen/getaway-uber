#!/bin/bash
# free-camera pictures of the city: tools/views.sh <out sheet> <size> <query> <x,z,lookx,lookz,height,dropDeg> ...   (env PORT, W=weather, TIER=day|midnight|redalert)
cd "$(dirname "$0")/.."; out=$1 size=$2 q=$3; shift 3
args=(--do "const G=window.__game;G.game.cmd({t:'setting',key:'camera',value:0});G.game.cmd({t:'setting',key:'weather',value:'${W:-clear}'});G.game.barred=()=>null;G.game.cmd({t:'start',tier:'${TIER:-day}'});G.manual(true);await G.run(30);window.__v=async(x,z,a,b,h,d,Y)=>{const P=G.player,hd=Math.atan2(a-x,-(b-z));P.place(x-Math.sin(hd)*9,z+Math.cos(hd)*9,hd,G.city.query);G.cam.snap&&G.cam.snap();const c=G.cam.cam,u=G.cam.__u??=G.cam.update;G.cam.update=function(...k){u.apply(this,k);const o={n:{x:0,y:1,z:0},normal:{x:0,y:1,z:0},y:P.pos.y};let gy=P.pos.y;try{const r=G.city.query.ground(x,z,P.pos.y,o);gy=typeof r==='number'?r:(r?.y??o.y)}catch(e){window.__e=String(e)}c.position.set(x,(Y??gy)+h,z);c.rotation.order='YXZ';c.rotation.set(-d*Math.PI/180,-hd,0);c.fov=60;c.updateProjectionMatrix();c.updateMatrixWorld(true)};await G.run(20);await new Promise(r=>setTimeout(r,1800));await G.run(40)};document.querySelectorAll('.hud,.ui,.tips').forEach(e=>e.style.visibility='hidden')")
i=0; for v in "$@"; do args+=(--do "await window.__v($v);return window.__game.renderer.info.render.triangles+' tris '+window.__game.renderer.info.render.drawCalls+' calls'" --out shots/_v_${out}_$i.jpg); i=$((i+1)); done
timeout 200 node tools/shot.mjs "http://127.0.0.1:${PORT:-5180}/?manual$q" --size $size --timeout 60 --wait 'window.__ready' "${args[@]}" 2>&1 | cut -c1-260
D:/rally/geo/.venv/Scripts/python.exe -c "
from PIL import Image
n=$i; o=Image.new('RGB',(1608,((n+1)//2)*458))
for i in range(n):
    m=Image.open(f'shots/_v_${out}_{i}.jpg').convert('RGB'); o.paste(m.resize((800,m.height*800//m.width)),((i%2)*808,(i//2)*458))
o.save('shots/$out.jpg',quality=88)"
rm -f shots/_v_${out}_*.jpg
