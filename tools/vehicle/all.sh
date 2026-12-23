#!/bin/bash
# all.sh [models] : bakes in parallel and photographs each car
cd /d/rally/Getaway; declare -A C=([altima]=0x7d8891 [bmw]=0x0c1a3a [s4]=0x8a8d90 [mazda3]=0x7a1020 [s3]=0xe8e8e6 [wrx]=0x0a2f8c [a3rally]=0xffffff [suv]=0x23282e)
L=${@:-altima bmw s4 mazda3 s3 wrx a3rally}
if [ -z "$NOBAKE" ]; then for m in $L; do node tools/vehicle/build.mjs $m > /tmp/b_$m.txt 2>&1 & done; wait; for m in $L; do grep -h "==\|lod[01] error\|rror" /tmp/b_$m.txt | cut -c1-220; done; fi
n=0; for m in $L; do bash tools/vehicle/look.sh $m "show('$m',${C[$m]})" ${MODE:-day} 720 > /tmp/l_$m.txt & n=$((n+1)); [ $((n%4)) = 0 ] && wait; done; wait; cat /tmp/l_*.txt | grep -v "out\|ready"
