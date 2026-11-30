# Kheyti reel — v5 (seated in a premium armchair)

Same edit as v4 (retention layer, B-roll over cuts, SFX + music: see ../project_v4), with a new set:
- `chair/chair.html` — procedural 3D lounge armchair (walnut frame, cream bouclé cushions) rendered with three.js r169
  via `chair/shot.js` (headless Chromium, transparent PNG).
- `tools/plate5.py` — composites the matted presenter (original pixels, uniformly scaled so his size is constant across
  camera segments, using `chair/person_metrics.json`) in front of the chair on the grey studio backdrop, with contact
  shadows on the cushion and wall.
- `v5.html` / `broll5.js` — v4 graphics re-laid-out for the wider framing (captions at y≈740, B-roll card lower).
