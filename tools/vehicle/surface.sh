#!/bin/bash
# surface.sh <letter> [models] : close three-quarter views of the baked car, to hold against the source model (shots/mesh/<model>_o*.jpg)
cd /d/rally/Getaway; T=$1; shift
for m in "$@"; do node tools/shot.mjs http://127.0.0.1:5180/dev/car.html --size 900x500 --timeout 60 --do "mode('day'); await show('$m',0x7a1020)" --do "orbit(60,1.1,4.6,0.7,0,-0.2)" --sleep 500 --out shots/mesh/${m}_${T}1.jpg --do "orbit(140,1.2,4.6,0.7,0,0.4)" --sleep 300 --out shots/mesh/${m}_${T}2.jpg 2>&1 | grep -i "error"; D:/rally/geo/.venv/Scripts/python.exe -c "
from PIL import Image
im=Image.new('RGB',(2700,1000))
for v in (1,2):
    for j,t in enumerate(('a','$T','o')): im.paste(Image.open('shots/mesh/${m}_%s%d.jpg'%(t,v)),(900*j,500*(v-1)))
im.save('shots/mesh/cmp_${m}.jpg',quality=92)"; done
