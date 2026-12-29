# Glowvai founder film

69 s, 1080x1920, 30 fps. Final file: `glowvai-founder-story.mp4`.

| Folder | What it holds |
| --- | --- |
| `blender/` | Python (bpy) scripts for the 3D sets and props |
| `assets/` | Rendered sets, founder cut-outs, textures, fonts, product images |
| `src/film.*` | The film: scenes, type and camera, drawn as a function of time |
| `src/audio.py`, `src/mix.py` | Original score, sound effects and final mix |
| `audio/vo_lines.json` | 16 narration lines with start and end times |

## Rebuild
Run from this folder, with Python 3 (numpy, scipy, soundfile, opencv), Node with Playwright, and ffmpeg.

    (cd src && python3 audio.py && python3 mix.py)
    mkdir -p /tmp/frames
    for i in 0 1 2 3; do node src/shoot.js part $i 4 /tmp/frames & done; wait
    python3 src/encode.py /tmp/frames glowvai-founder-story.mp4

## Add a voice
Save recordings as `audio/vo/01.wav` … `16.wav`, matching `vo_lines.json` (or one
69 s file as `audio/vo.wav`), then run `mix.py` and `encode.py`. Music ducks under the voice.

## Change a face
Add the new cut-out to `assets/raw/`, update that person's head outline and pivots in
`src/characters.py`, run it, then rebuild `src/meta.js` from `assets/cut/meta.json`.

## Credits
- India map outlines: @svg-maps/india, CC BY 4.0
- Fonts: SIL Open Font License, see `assets/fonts/OFL.txt`
- Founder and product photos: glowvai.in
