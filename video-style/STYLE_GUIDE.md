# Reel style guide (saved references)

Both references were studied at 12 frames per second. Reuse this for future videos.

## References
https://pin.it/6nxIK47X1 is the 3D website fly-through, https://pin.it/6Cvd1utLc is the talking-head reel.

Talking-head reel (6Cvd1utLc)
- Type: Helvetica-style extra bold, tracking about -5%, sentence case, no stroke. One big word per phrase in a
  lime gradient (#F7FF9C > #DBFF45 > #A6EE1C) with a soft glow; the small white words tuck into it, offset left or right.
- Word timing: each word fades in on the spoken word (about 0.2 s, blur to sharp). Big words land about 16% oversized and settle.
- Hook: snap zoom-out in the first 0.6 s, then a slow drift.
- Depth: text sits behind the head for key lines, on the chest for the rest.
- Accents, one at a time: red strike-through, dark red glass pill, striped light flash, 2-3 frame blur-shake on cuts.
- Sound: voice first, only a few low whooshes.

Website video (6nxIK47X1)
- Off-white background, page tilted back in 3D, camera races down the page, page recedes and flattens.
- Ends with the page rushing back to the hero and the title above it.
- Strong ease-in-out, real motion blur on fast moves.

## Rules from the client
- Do not change the speaker's skin tone: only the wall is darkened, through a matte.
- Bold clean gradient fonts, no stroke or outline. Few sound effects. Do not over-effect.
- Captions: Telugu in English letters, English keywords as the big word.

## Brand (taaraerp.com)
- Greens #0b4a35, #138a4e, #2FBF71, text #14352a, background #fcfcfa, yellow #efd27a.
- Real screens used: homepage, login, Teacher desk, timetable, attendance and syllabus (the site's own sample data).

## Engine
`engine/` holds the scripts from the first edit (paths point at that session's working folder):
`matte.py` cutout, `sprites.js` + `groups.json` words and timings, `comp.py` camera, 3D pages and layering,
`audio.py` voice and sound effects, `render.sh` final render.

## Retention rule for the first 15 seconds
- Show a new visual roughly every 1 to 1.5 s in the first 8 s; never leave face + text alone longer than about 1 s.
- Match each B-roll to the word being spoken (Principal login -> Principal dashboard).
- Scenes in the engine: `scM` dashboard fan, `scT` logo + module burst, `scL` lens reveal with speaker bubble, tile click, attendance rows.
- After the hook, slow down. Re-render only the changed chunks with `PARTS="0 1 2" bash render.sh`.
