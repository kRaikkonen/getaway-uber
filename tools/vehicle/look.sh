#!/bin/bash
# look.sh <out> <js to show the car> [mode]  : front, rear, side, front lamp, wheel, rear lamp in one sheet
cd /d/rally/Getaway; O=shots/vehicle_$1; URL=http://127.0.0.1:5180/dev/car.html
node tools/shot.mjs $URL --size 1280x640 --do "mode('${3:-day}'); await $2" --do "orbit(35,1.25,8)" --sleep 500 --out ${O}_1.jpg --do "orbit(150,1.35,8)" --sleep 250 --out ${O}_2.jpg --do "orbit(90,0.95,6.6)" --sleep 250 --out ${O}_3.jpg --do "orbit(28,0.9,2.6,0.62,0.55,-1.9)" --sleep 250 --out ${O}_4.jpg --do "orbit(80,0.55,2.1,0.4,0.8,-1.35)" --sleep 250 --out ${O}_5.jpg --do "orbit(155,1.1,2.8,0.8,0.5,2.0)" --sleep 250 --out ${O}_6.jpg | grep -v favicon
D:/rally/geo/.venv/Scripts/python.exe tools/vehicle/sheet.py ${O}.jpg 2 ${4:-960} ${O}_{1,2,3,4,5,6}.jpg; rm ${O}_[1-6].jpg
