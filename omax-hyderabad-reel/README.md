# Omax Media — Hyderabad launch reel

`OmaxMedia_Hyderabad_Reel_v2.mp4`: 26.6 s, 1080×1920, 30 fps, H.264 + AAC, −14 LUFS. Passes the Instagram Reels checks.

Style copied from the reference reel: bold red heavy titles, word-by-word serif captions, B-roll in stacked rounded cards, punch-in cuts and a warm grade.

## v2: premium style pass
- **Titles:** Anton (tall, condensed, ultra-heavy) with a cream→amber→orange→red gradient, a 3D extruded edge and a deep soft shadow. Letters rise one by one out of a baseline mask. A small Instrument Serif italic line sits above each title. Titles sit behind the speaker's head, with the head just touching the letters.
- **Captions:** Inter Display Black, popping in word by word. The spoken word is lit in the gradient (karaoke style).
- **Grade:** cinematic teal-and-orange night look with highlight bloom, vignette and grain. B-roll cards sit on a deep warm radial gradient with a light rim.
- **Retention:** a "HI!" slam on frame 1, a camera shake + flash + low hit on 8 key beats, a gradient progress bar along the top, and a slow constant push-in on every talking shot.
- **End card:** OMAX in the same tall gradient type with *Media* in serif italic, then "Now in Hyderabad", the checklist and "GROW YOUR BUSINESS / reach out to us today".

## Edit
| Time | What happens |
|---|---|
| 0–2.6 | Hook: push-out, then "we are STARTING" → "OMAX MEDIA" (with a hit) → "in HYDERABAD" + pin. The titles sit behind her head. |
| 2.6–6.6 | Whip pan. "your BUSINESS", then a B-roll card for "want to GROW?", then a punch-in on "HERE WE ARE." |
| 6.6–12.0 | Whip pan. Fast cards for REAL ESTATE, FOOD BUSINESS and EDUCATION, then "or any other businesses" and a punch-in on "EVERYTHING." |
| 12.0–17.1 | Whip pan. "from SCRIPTING", then cards for SHOOTING, EDITING and SOCIAL MEDIA HANDLING, then the SCRIPT→SHOOT→EDIT→POST checklist. |
| 17.1–20.4 | Whip pan. "these SERVICES", then "please REACH OUT". The 3.5 s of dead air is cut here. |
| 20.4–24.1 | Whip pan into the DOP selfie, with a camera viewfinder overlay and "oka DOP". |
| 24.1–26.6 | End card: OMAX. *Media*, "Now in Hyderabad", the checklist and "Grow your business with us. Reach out today". |

All 6 original camera whip pans are kept. Each gets extra directional blur, a zoom bump and a whoosh.

## Credits
- B-roll, music ("Hip Hop 02") and SFX: Mixkit (free licence, commercial use OK).
- Fonts: Archivo Black, Instrument Serif and JetBrains Mono (OFL); Liberation Serif; Inter.
- Person mattes: Robust Video Matting.

`src/` holds the render scripts: `prep.py`, then `render.py` patched by `patch2.py` into `render2.py` (which uses `titles.py`), then `afilter2.txt` for the audio.

## v3 (current: `OmaxMedia_Hyderabad_Reel_v3.mp4`)
- Titles: Unbounded Black (wide ultra-bold), **liquid-gold gradient**, no outline / no 3D extrusion — soft shadow only, plus a light shimmer sweep across each word.
- Long titles break onto two stacked lines (HERE / WE ARE., REAL / ESTATE, REACH / OUT); words still rise letter by letter and sit behind the speaker's head where possible.
- Palette moved fully to gold: pin, progress bar, card background, end card.
- More B-roll: fast 0.3 s montage on "any other businesses" (gym, barber, clothing store, bakery) and a 3-cut flash on "these services"; phone/WhatsApp card on "reach out".
- Gold light-leak sweeps + shake on every keyword slam; extra swishes and hits on the new cuts.
- Same timing, whip-pan transitions and audio chain as v2; -14 LUFS, passes Reels checks.

## v4 (current: `OmaxMedia_Hyderabad_Reel_v4.mp4`)
- The official Omax Media PNB logo (`assets/omax_logo.jpg`) is used exactly as supplied: no recolouring, grading, vignette or grain. Only the plain white outside the round badge is cut away.
- At 1.44 s, where "OMAX Media" is spoken, the logo badge pops in instead of the typed title.
- The end card is now the logo badge plus the "GROW YOUR BUSINESS / reach out to us today" CTA.
- Everything else is unchanged from v3.
