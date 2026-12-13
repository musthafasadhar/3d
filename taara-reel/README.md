# Taara reel — exam management (IMG_4067)

Final: `output/taara_exam_reel.mp4` — 1080x1920, 30 fps, 45.2 s, -14 LUFS (v6: bold captions + Blender 3D motion graphics).

Edit style copied from the user's second reference reel (`STYLE_REFERENCE_2.md`; v1–v4 followed `STYLE_REFERENCE.md`). Product facts: `TAARA.md`.

## Rebuild
Assets live in `$REEL_ASSETS` (raw clip, RVM person mattes, head track, fonts incl. Montserrat + Plus Jakarta Sans in `fonts2/`, Mixkit music/SFX, taaraerp.com captures).

The raw iPhone clip is HDR (HLG / BT.2020, 10-bit). It is tone-mapped once to SDR so skin stays as shot,
and the grade/vignette is applied to the background only (via the person matte):
```
ffmpeg -i raw.mov -vf zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p \
       -c:v libx264 -crf 8 raw_sdr.mp4
```
3-D motion graphics (Blender as a Python module: `python3 -m venv bvenv && bvenv/bin/pip install bpy`):
```
bvenv/bin/python mg/mg1_marks.py  $REEL_ASSETS/mg/mg1     # 6.92-10.45 s  marks entry panel
bvenv/bin/python mg/mg2_grades.py $REEL_ASSETS/mg/mg2     # 10.45-13.44 s total + A+ badge (plate behind her)
bvenv/bin/python mg/mg3_report.py $REEL_ASSETS/mg/mg3     # 14.75-17.45 s report card to the parent app
# add 'preview' and 'f0 f1 step' for quick low-res checks
```
Then:
```
python3 render.py stills 4.3 18.9          # check frames
python3 render.py sfx sfx.json             # SFX cue sheet (sub impacts, bass hits, swell)
for k in 0 1 2 3; do python3 render.py chunk $((k*339)) $(((k+1)*339)) c$k.mp4 & done; wait
python3 mix.py $REEL_ASSETS sfx.json mix.wav  # music audio/mus/m_363.mp3 from its drop at 13.70 s
ffmpeg -f concat -i list.txt -i mix.wav -map 0:v -map 1:a -c:v libx264 -crf 19 -c:a aac out.mp4
```
All type timings live in `build()` in `render.py`, synced to Whisper word timestamps.

Credits: music (Mixkit track #363, dark trap ~143 BPM) and SFX from Mixkit (free licence). Fonts: Montserrat, Plus Jakarta Sans, Anton (OFL). Product shots captured from taaraerp.com.
