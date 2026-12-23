#!/bin/bash
# every screen of the garage in one language: bash tools/langshots.sh <en|zh> <WxH> <out>
U="http://127.0.0.1:${PORT:-5180}/?lite&lang=$1"; O=${3:-lang}; Z=$2
go(){ node tools/shot.mjs "$U" --size $Z --dpr 2 --touch --timeout 90 --wait 'window.__ready' --do "const w=(t)=>new Promise(r=>setTimeout(r,t)),a=(s)=>document.querySelector('[data-act=\"'+s+'\"]')?.click();await w(1200);$2;await w(3200);return 1" --out shots/${O}_$1.png 2>&1 | grep -iE "do\]|error|\[lang\]" | head -4; }
go hint "0"; go car "a('close:hint')"; go tune "a('close:hint');a('sub:tune')"; go deal "a('close:hint');a('tab:dealer')"; go market "a('close:hint');a('tab:market')"; go turf "a('close:hint');a('tab:turf')"; go slip "a('close:hint');a('tab:slip')"; go set "a('close:hint');a('settings')"; go tier "a('close:hint');a('start')"
