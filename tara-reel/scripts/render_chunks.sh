#!/usr/bin/env bash
# Renders the reel in chunks with retries (robust on small CPU boxes), then concatenates losslessly.
set -u
cd "$(dirname "$0")/.."
TOTAL=$(node -e "const t=require('./src/timeline.json');console.log(Math.round(t.duration*30))")
STEP=150
mkdir -p out/chunks
npx remotion bundle --out-dir out/bundle --log=error >/dev/null 2>&1 || { echo "bundle failed"; exit 1; }
: > out/chunks/list.txt
for ((s=0; s<TOTAL; s+=STEP)); do
  e=$((s+STEP-1)); [ $e -ge $TOTAL ] && e=$((TOTAL-1))
  f=out/chunks/c_$(printf %05d $s).mp4
  for try in 1 2 3 4; do
    [ -s "$f" ] && break
    npx remotion render out/bundle TaraReel "$f" --muted --codec=h264 --crf=16 --frames=$s-$e --concurrency=2 --timeout=90000 --log=error > out/chunks/log_$s.txt 2>&1 \
      && echo "chunk $s-$e ok (try $try)" || { echo "chunk $s-$e failed (try $try)"; rm -f "$f"; }
  done
  [ -s "$f" ] || { echo "GIVING UP at $s"; exit 1; }
  echo "file '$(basename $f)'" >> out/chunks/list.txt
done
ffmpeg -v error -y -f concat -safe 0 -i out/chunks/list.txt -c copy out/video_silent.mp4 && echo "CONCAT OK"
