# Moto page intro reel

Final video: `output/moto_intro_reel.mp4` (1080x1920, 30 fps, -14 LUFS).

- `scripts/timeline.py`, `scripts/part2.py`: cut list, captions, b-roll plan, sfx cues. The page name is set at the top (`NAME, OLD, NEW`).
- `scripts/engine.py`: frame compositor (grade, face-tracked punch-ins, captions, cards, rename scene, end card).
- `scripts/mix.py`: voice clean-up, ducked music, sfx, master. `scripts/render.sh out.mp4` renders everything.
- `data/`: speech runs, face track and final timeline measured from the raw clip.

To re-render, set `MOTO_WORK` to a folder holding `src.mp4` (raw clip), `a48.wav`, `speech.json`, `face.json`, `fonts/` (Inter, Instrument Serif)
and `stock/<id>.mp4`, and `MOTO_ASSETS` to a folder holding `132.mp3` and `sfx/` (both are in `tara-reel/public` on branch `ccr-2c8daf7f-js5k2g`).

Stock motorcycle footage: Mixkit ids 39912 39917 39920 39930 31974 4136 41925 41928 41929 41931 41932 41935 41943 41944 41947.
Everything else is the creator's own footage.
