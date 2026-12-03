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
