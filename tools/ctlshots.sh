#!/bin/bash
# The controls page, the pause and the first seconds of a run: bash tools/ctlshots.sh <en|zh> <WxH> <out> [touch|keys]
Z=$2; T=--touch; Q='?lite&lang='; [ "$4" = keys ] && { T=; Q='?lang='; }
S='const G=__game;G.manual(true);G.game.barred=()=>null;localStorage.setItem("getaway.hint","1");const w=(t)=>new Promise(r=>setTimeout(r,t)),a=(s)=>document.querySelector("[data-act=\""+s+"\"]").click();document.querySelector("[data-act=\"close:hint\"]")?.click();'
g(){ node tools/shot.mjs "http://127.0.0.1:${PORT:-5180}/$Q$L" --size $Z --dpr ${D:-2} $T --timeout 90 --wait 'window.__ready' --do "$S$2" --out shots/${O_}$1.png 2>&1 | grep -iE "do\]|\[lang\]|error" | head -5; }
L=$1; O_=${3}_
g keys 'a("controls");document.querySelector("[data-act=\"controls:keys\"]").click();await w(1500);return 1'
g pad 'a("controls");document.querySelector("[data-act=\"controls:pad\"]").click();await w(1500);return 1'
g touch 'a("controls");document.querySelector("[data-act=\"controls:touch\"]").click();await w(1500);return 1'
g bar 'await w(1500);return 1'
g pause 'G.game.cmd({t:"start",tier:"day"});await G.run(200);G.game.cmd({t:"pause",on:true});await G.run(5);await w(900);return 1'
g tips 'const f={connected:true,mapping:"standard",axes:[0,0,0,0],buttons:Array.from({length:17},(_, i)=>({pressed:i===1,value:0}))};navigator.getGamepads=()=>[f];G.game.cmd({t:"start",tier:"day"});await G.run(200);await w(500);return JSON.stringify([G.game.view.player.nitro,document.querySelector(".tips").className])'
