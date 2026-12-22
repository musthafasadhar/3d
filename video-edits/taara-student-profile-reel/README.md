# Taara ERP reel: "One search, full student profile"
Final: `output/taara_student_profile_reel.mp4` (1080x1920, 30 fps, 48.2 s, -14 LUFS, voice + light SFX, no music)

| Out (s) | On screen |
|---|---|
| 0.0-7.4 | "Imagine the Principal..." / "Everything" behind head / "Right now" / "How long?" |
| 7.4-9.8 | "In Taara, it takes Seconds" behind head |
| 9.8-15.8 | B-roll 1: name typed into search, profile rises in 3D (values from the Taara demo student) |
| 15.8-22.3 | "Profile", then six pills timed to her list |
| 22.3-27.5 | B-roll 2: taaraerp.com 3D flythrough to framed card (ref-01) |
| 27.5-32.6 | red pills struck out, "No need" |
| 32.6-46.3 | "Search" behind head / "Full record" / "Work?" / "Curious?" / "Comment" + reply |
| 46.3-48.2 | End card |

Rebuild: put the raw clip at `raw/raw.mp4`, extract frames to `raw/f`, run `matte.py 0|1|2`, `comp/render.js`, `comp.py`, `audio.py`. Captions and timing live in `src/comp/timeline.js`.
SFX: Mixkit (free licence). Matte: Robust Video Matting.

## v2 (retention pass)
`output/taara_student_profile_reel_v2.mp4`: 3 extra b-rolls in the first 10 s (student wall 0.95 s, record cards 3.4 s, clock 6.2 s), one effect behind her on each talking shot, shakes on key words, 40 SFX cues. The two original b-rolls are unchanged.
