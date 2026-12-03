# Rayalaseema Founders Meetup reel – edit project

Scripted edit (Python + ffmpeg) of the talking-head video into a kinetic-caption reel.

- `edit.py` – the edit: cut list (pauses removed), framing, captions (timed to Telugu words), graphics cues, transitions, sound cues, mix. Change `NAME`, captions or the end-card CTA (in `gfx.py` → `end_card`) and re-render.
- `engine.py` – compositor (grade, wall matte for text-behind-subject, text sprites, reframing).
- `gfx.py` – motion graphics (problem pills, calendar, counters, service chips, browser, notification, seats, REC frame, end card).
- `audio.py` – dialogue cut + cleanup, music ducking, loudness.
- `sfx/make_sfx.py` – synthesizes the sound-effects kit.

Needs alongside it: `src.mp4` (original video), `fonts/` (Montserrat, Inter, Anton, Instrument Serif from Google Fonts), `music/Echoes_of_Time.mp3`.
Render: `python3 edit.py --out render/final.mp4`

Music credit (required): "Echoes of Time" – Kevin MacLeod (incompetech.com), licensed under CC BY 4.0.

## v3 (minimal-studio style)
- `studio.py` – AI person matte (MediaPipe selfie_multiclass) → warm-grey seamless wall, graphite desk.
- `style3.py` – Poppins hero-word "sandwich" captions, b-roll card walls, glass bubbles, pills, iOS notifications, perspective grid.
- `edit3.py` – cue sheet + renderer (`--stills`, `--chunk a b out.mp4`, `--audio`). Needs `models/selfie_multiclass.tflite`, Mixkit clips in `broll/hd/`, Poppins fonts in `fonts/`.
- Music: "Inspired" by Kevin MacLeod (incompetech.com), CC BY 4.0 — credit required.

## v4 (production pass)
- `studio4.py` – refined matte (guided filter + temporal smoothing + stray-blob removal), wall-colour boundary scan so the real desk and laptop stay untouched (red desk toned to charcoal), clean warm off-white wall.
- `type4.py` – Montserrat Black hero words with a brand-green gradient, texture, bevel and layered shadows; Montserrat SemiBold supporting words.
- `edit4.py` – caption cues, floating B-roll cards (Mixkit, `broll2/`), Mila / Omax logo moments (`logos/`), service pills, end card, per-word sound design.

## v5 (beige studio + 3D motion graphics)
- `studio5.py` – only the wall is replaced (warm beige seamless). The table edge is a near-horizontal line per camera take (`v5/takes.py` → `v5/takes.json`), re-measured every frame from the red desk so it follows slow camera drift; everything on/below it (desk, laptop, hands on the desk) is raw source pixels. Person matte is per-frame (motion-adaptive smoothing only where the image is static → no ghosting on moving hands); chair/props near the hands are removed by colour.
- `type5.py` – 3D extruded Montserrat Black hero words (animated pop-out depth, bevel light, warm cast shadow) + Playfair Display Italic lead-ins.
- `mg5.py` – motion-graphics kit: paper set with folded chevrons, glossy 3D star shards (real lit mesh + motion blur), 3D app tiles, seals, phone cards, perspective tilt.
- `scenes5.py` – full-screen scenes: idea, money/team/tech, meetup, Mila 33 projects, Omax Media, client pages (Dandapani Group, Arise Awuake + soft-focus channel wall), services, ₹0 until first revenue, end card.
- `edit5.py` – talking-head captions, hook (slam-in, shard fly-bys, punches, shake), defocus transitions, sound design. Needs `clients/arise.jpg`, `clients/dandapani.jpg`, Playfair Display Italic fonts in `fonts/`.

## v6 — reference-reel typography, lime palette, new end card

Feedback on v5: the 3D extruded green font and its depth/shadow didn't work; match the font and colour of the
earlier reference reel; correct the location; redesign the end-screen motion graphics.

- `type6.py`: Inter Tight ExtraBold hero words in the reference's electric lime (#DAF54A, light→deep vertical
  gradient) with a soft diffuse shadow only (no extrusion, no outline). Multi-word heroes blur in word by word.
  Lead-ins are Inter Tight SemiBold/Bold (dark ink on beige, white on dark). Includes a lime highlighter `marker()`.
- `mg6.py`: MG kit with the palette moved from green to lime (dark glyphs) and deep forest. Seals are lime/red/gold. Adds a phone glyph.
- `scenes6.py`: same scenes, new type. The end card is redesigned in the reference style:
  - deep forest set with a drifting grid
  - "10 founders" with a "first cohort" marker and 10 seats
  - white info cards for "This Sunday" and "Proddatur, Cini Hub"
  - a lime "call to register" pill with 94404 63292
  - "presented by" Mila + Omax
- `edit6.py`: the same pipeline as v5 (studio5 matte unchanged), using the v6 type, scenes and end card.
  Run: `python3 edit6.py --chunk a b out.mp4` ×4, then `--audio`, concat and mux.

## v7: original background, gold captions

The beige wall replacement and the lime colour were rejected.
- `edit7.py`: the talking head is the **original footage, untouched**. The studio matte is used only so hero words can sit behind the head.
- `type7.py`: hero words are warm gold (#FFCC34, light-to-deep gradient) with a soft shadow; lead-ins are white with a soft dark shadow.
- `mg7.py` / `scenes7.py`:
  - MG scenes sit on a deep teal-black set with a cyan key glow and a drifting grid, matching the cyan wall light. No beige paper.
  - Tiles, seals, stars and the CTA pill are gold.
  - The end card is unchanged otherwise (Proddatur, Cini Hub; 94404 63292).
