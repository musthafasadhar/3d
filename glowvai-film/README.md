# Glowvai founder film

Telugu founder story, 1080x1920, 30 fps. Final file: `glowvai-founder-story.mp4`.

| Folder | What it holds |
| --- | --- |
| `src/script.json` | The Telugu narration, line by line. Every visual is timed from it |
| `src/film.js`, `src/lib.js` | The film: scenes, type and camera, drawn as a function of time |
| `src/audio.py`, `src/mix.py` | Original score, sound effects and final mix |
| `assets/app/` | Recordings of the app screens in `glowvai/*.html`, and earlier designs (`v/`) |
| `blender/` | Python (bpy) scripts for the 3D sets and props |

## Rebuild
Run from `src/`, with Python 3 (numpy, scipy, soundfile, opencv), Node with Playwright, and ffmpeg.

    python3 timeline.py && node shoot.js info
    python3 audio.py && python3 mix.py
    mkdir -p /tmp/frames
    for i in 0 1 2 3; do node shoot.js part $i 4 /tmp/frames & done; wait
    cd .. && python3 src/encode.py /tmp/frames glowvai-founder-story.mp4

## Add or change the voice
Save recordings as `<line>_<sentence>_<take>.wav` (22.05 kHz mono; line ids are in `src/script.json`,
sentences count from 0), then run `python3 voice.py <folder>` and rebuild. Scenes, captions, sound effects and music
all move to fit the voice.

## Change a face
Add the new cut-out to `assets/raw/`, update that person's head outline and pivots in
`src/characters.py`, run it, then rebuild `src/meta.js` from `assets/cut/meta.json`.

## Credits
- India map outlines: @svg-maps/india, CC BY 4.0
- Fonts: SIL Open Font License, see `assets/fonts/OFL.txt`
- Founder photos: glowvai.in

Narration voice: Telugu male VITS model by SYSPIN (IISc Bengaluru), CC BY 4.0, pitch and speed adjusted.
