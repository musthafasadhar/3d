# Kheyti story reel — Taara ERP edit

Source for the motion-graphics edit (1080×1920, 30 fps).

- `reel.html` — deterministic frame renderer: captions, cards, rain/lightning, end card. `renderFrame(src, frameNo)` draws one frame.
- `tools/render.js` — Playwright driver: `node render.js reel.html <srcFramesDir> <outDir> <start> <end>`.
- `tools/sfx.py` — synthesises the SFX bed (`python3 sfx.py sfx.wav`).
- `tools/tx3.py` — Whisper word-timing pass used to sync captions.
- Fonts: Plus Jakarta Sans, Newsreader (SIL OFL). Logo: taaraerp.com.

Pipeline: extract frames (`ffmpeg -i main.mp4 -q:v 1 frames/%05d.jpg`) → render.js → mix audio (voice + sfx, loudnorm −14 LUFS) → `ffmpeg -framerate 30 -i out/%05d.png -i mix.wav -c:v libx264 -crf 14 -preset slow -pix_fmt yuv420p -c:a aac -b:a 320k`.
