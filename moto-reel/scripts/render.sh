#!/bin/bash
# parallel chunk render + mix + mux.  usage: render.sh out.mp4
cd "$(dirname "$0")"; W=${MOTO_WORK:-../work}
N=$(python3 -c "import json;print(round(json.load(open('$W/timeline.json'))['duration']*30))"); C=12; S=$(( (N+C-1)/C )); rm -f $W/part_*.mp4
python3 mix.py &
for i in $(seq 0 $((C-1))); do a=$((i*S)); b=$((a+S)); [ $b -gt $N ] && b=$N; echo "$a $b $W/part_$(printf %02d $i).mp4"; done | xargs -P 4 -L 1 python3 engine.py 2>&1 | grep -v -i fontconfig
wait; for f in $W/part_*.mp4; do echo "file '$(realpath $f)'"; done > $W/parts.txt
ffmpeg -v error -y -f concat -safe 0 -i $W/parts.txt -i $W/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart "$1" && echo DONE
