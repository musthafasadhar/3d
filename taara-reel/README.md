# Taara reel — exam management (IMG_4067)

Final: `output/taara_exam_reel.mp4` — 1080x1920, 30 fps, 45.2 s, -14 LUFS.

Edit style copied from the reference Pinterest reel (`STYLE_REFERENCE.md`). Product facts: `TAARA.md`.

## Rebuild
Assets live in `$REEL_ASSETS` (raw clip, RVM person mattes, head track, fonts, Mixkit b-roll/music/SFX, taaraerp.com captures).
```
python3 render.py stills 4.3 18.9          # check frames
for k in 0 1 2 3; do python3 render.py chunk $((k*339)) $(((k+1)*339)) c$k.mp4 & done; wait
./mix_audio.sh $REEL_ASSETS mix.wav
ffmpeg -f concat -i list.txt -i mix.wav -map 0:v -map 1:a -c:v libx264 -crf 19 -c:a aac out.mp4
```
All type timings live in `build_timeline()` in `render.py`, synced to Whisper word timestamps.

Credits: b-roll, music ("Hazy After Hours") and SFX from Mixkit (free licence). Product shots captured from taaraerp.com.
