# MotoGP reel edit — source

Scripts used to build `output/motogp_reel_edit.mp4` (the MP4 itself is git-ignored: it exceeds GitHub's 100 MB limit).

- `analyze.py` — 12 fps frame analysis (cuts, brightness, saturation, dominant hue).
- `mg/` — three.js motion graphics (track hook, dotted globe, India zoom, stage cards, starting grid, finish line) and A-roll titles. Needs `npm i three world-atlas topojson-client @fontsource/anton @fontsource/archivo-black @fontsource/instrument-serif` inside `mg/`, served on port 8765.
- `render.js` — Playwright frame renderer: `node render.js g <dir> r:0-1900` (3D layer), `node render.js t <dir>` (title layer, transparent PNG).
- `comp.py` — compositor: grade, punch-ins, zoom-blur transitions, titles, grain → H.264.
- `audio.py` — voice cleanup + CC0 SFX cue mix (Freesound previews via Openverse, uisfx UI cues).

## Script-order cut
`output/motogp_reel_script_order.mp4` = blocks of the composite in this order (source seconds): 56.25–60.00 (F1-of-bikes hook), 0–5.50 (opener + Rossi), 21.05–56.08 (race format), 60.60–63.30 (bike line), 5.76–20.95 (countries + India, ends on Greater Noida).
