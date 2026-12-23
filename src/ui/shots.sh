#!/bin/bash
# src/ui/shots.sh <tag> <phone|desk|port> <bg> scene...  -> shots/ui_<tag>.png (contact sheet, two across)
cd "$(dirname "$0")/../.."; tag=$1; dev=$2; bg=$3; shift 3
case $dev in phone) o="--size 852x393 --dpr 3 --touch"; sa=59;; desk) o="--size 1440x900 --dpr 1"; sa=0;; port) o="--size 393x852 --dpr 2 --touch"; sa=0;; esac
a=(); for s in "$@"; do w=900; [ $s = count ] && w=300; case $s in result|lost|racewon) w=5500;; esac; a+=(--do "await scene('$s',$w)" --out "shots/tmp_${tag}_$s.png" --do "'$s ' + JSON.stringify(audit())"); done
u="http://127.0.0.1:5180/dev/ui.html?bg=$bg"; [ $sa != 0 ] && u="$u&sa=$sa"
node tools/shot.mjs "$u" $o --timeout 30 "${a[@]}" | grep -v '^\[out\]\|favicon'
D:/rally/geo/.venv/Scripts/python.exe - "$tag" "$dev" "$@" <<'P'
import sys, os
from PIL import Image
tag, dev, names = sys.argv[1], sys.argv[2], sys.argv[3:]
w = {'phone': 1000, 'desk': 1000, 'port': 460}[dev]; across = {'phone': 2, 'desk': 2, 'port': 4}[dev]
im = [Image.open(f'shots/tmp_{tag}_{n}.png').convert('RGB') for n in names]; im = [i.resize((w, round(i.height * w / i.width)), Image.LANCZOS) for i in im]
h = im[0].height; rows = -(-len(im) // across); s = Image.new('RGB', (w * across + 8 * (across - 1), rows * h + 8 * (rows - 1)), '#fff')
for k, i in enumerate(im): s.paste(i, ((k % across) * (w + 8), (k // across) * (h + 8)))
s.save(f'shots/ui_{tag}.png')
for n in names: os.remove(f'shots/tmp_{tag}_{n}.png')
P
