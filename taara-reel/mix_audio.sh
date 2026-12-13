#!/usr/bin/env bash
# Audio mix: voice (normalised) + ducked music bed + transition SFX. Usage: mix_audio.sh <assets_dir> <out.wav>
set -e
A=$1; OUT=$2; D=45.2
sfx(){ echo "$1 $2 $3"; }   # file start_sec volume
LIST=(
 "sfx_1492.mp3 5.70 0.38"   # liquid-glass transition 6.75
 "sfx_1492.mp3 28.22 0.38"  # liquid-glass transition 29.27
 "sfx_1489.mp3 18.63 0.32"  # glow flash 19.35
 "sfx_1489.mp3 34.03 0.32"  # glow flash 34.75
 "sfx_166.mp3 20.14 0.30"   # product card in
 "sfx_166.mp3 24.89 0.30"   # product card in
 "sfx_2903.mp3 41.85 0.16"  # end card
 "sfx_3005.mp3 1.60 0.22" "sfx_3005.mp3 4.60 0.22" "sfx_3005.mp3 11.90 0.22"
 "sfx_3005.mp3 18.22 0.22" "sfx_3005.mp3 26.80 0.22" "sfx_3005.mp3 40.00 0.22"
)
IN=(-i "$A/raw.mov" -i "$A/audio/music_132.mp3"); F=""; MIX="[vo][md]"; n=2
for e in "${LIST[@]}"; do set -- $e; IN+=(-i "$A/audio/$1"); ms=$(python3 -c "print(int($2*1000))")
  F+="[$n:a]aresample=48000,volume=$3,adelay=${ms}|${ms}[s$n];"; MIX+="[s$n]"; n=$((n+1)); done
F="[0:a]aresample=48000,highpass=f=75,acompressor=threshold=-24dB:ratio=2.5:attack=8:release=120:makeup=2,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000,apad=whole_dur=$D,asplit=2[vo][vk];\
[1:a]aresample=48000,atrim=0:$D,volume=0.30,afade=t=in:d=0.4,afade=t=out:st=43.9:d=1.3[m];\
[m][vk]sidechaincompress=threshold=0.015:ratio=7:attack=25:release=450[md];$F\
${MIX}amix=inputs=$n:normalize=0:duration=first,alimiter=limit=0.93,atrim=0:$D[out]"
ffmpeg -v error -y "${IN[@]}" -filter_complex "$F" -map "[out]" -ac 2 -ar 48000 "$OUT"
