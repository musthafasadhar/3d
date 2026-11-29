# Kheyti reel — v3 (studio style)

Pipeline
1. Silence removal: `edl.json` (kept source ranges, ffmpeg silencedetect at -35 dB, 80 ms padding).
2. Matting: `tools/matte.py` (Robust Video Matting, ResNet50 weights) -> alpha + decontaminated foreground.
3. Desk masks: `tools/tablemask.py` (per camera segment, robust-fit desk edge).
4. Studio plates: `tools/plate.py` — warm-grey seamless backdrop, original face/body pixels untouched, soft cast shadow.
5. Graphics: `v3.html` (+ `edl.js`) rendered frame-by-frame with `tools/render.js` (Playwright).
6. Sound: `tools/sfx3.py` (UI pops, typing clicks, swishes) mixed with the cut voice, loudnorm -14 LUFS.
Photo-card stills come from Mixkit free-licence clips (20560, 38373, 17547, 828, 12996, 38427).
