cd /tmp/claude-0/s/533292227389/scratchpad; 
# 8 chunks, 4 at a time
printf '%s\n' ${PARTS:-0 1 2 3 4 5 6 7} | xargs -P4 -I{} sh -c 'a=$(( {}*161 )); b=$(( a+161 )); [ $b -gt 1286 ] && b=1286; venv/bin/python edit/comp.py $a $b out/c{}.mp4 && echo done {}'
for i in 0 1 2 3 4 5 6 7; do echo "file 'c$i.mp4'"; done > out/l.txt
ffmpeg -v error -y -f concat -safe 0 -i out/l.txt -i work/mix.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 15 -profile:v high -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -x264-params keyint=60 -c:a aac -b:a 256k -shortest -movflags +faststart out/final.mp4 && echo FINAL
