# Style reference 2: "creator story" reel (Video-13059, 720x1280, 30 fps, 99.7 s)

Analysed at 12 fps (1,196 frames on 30 contact sheets), plus spectrograms and band-energy onset
analysis of the audio. This reference replaces `STYLE_REFERENCE.md` for the Taara reel from v5 on.

## Pacing
- First 20 s: a visual event every 1-1.5 s (zoom-blur intro, behind-head headline, collage,
  punch-zoom, photo insert, b-roll with rapid background swaps, light leak).
- After that the talking head carries it, but **word-by-word captions never stop**, and there is
  a big moment roughly every 4-6 s (light leak + white flash, spotlight, red headline, pills).
- Talking-head framing jumps (wide / medium / close) at phrase boundaries: hard punch-in cuts.

## Type
| Role | Look | Our font |
|---|---|---|
| Running captions | small white lowercase sans, soft dark shadow, chest height, words appear one at a time | Liberation Sans Regular (Arial/Helvetica metrics) |
| Keyword in caption | bigger bold sans, **cyan #2CCDF2**, dark outer glow; sits between two small white lines | Liberation Sans Bold |
| Headline | ultra-condensed heavy **italic** caps, **lime-yellow #E9F01D**, hard drop shadow; often behind the head; enters sliding with motion blur | Anton + 12° shear |
| Negative headline | same condensed italic in **red #D7261E** with dark extrusion, behind subject on a desaturated scene | Anton + shear |
| Two-tone label | condensed bold, cyan word + white word, on a dark smoky strip beside the face after a punch-in | Anton |
| Band words | tiny white spaced lowercase words left/right of the head on a dark smoky horizontal band at eye level, behind the head | Liberation Sans |
| Brand tag | white dot + cyan word swinging in (3-D rotate) + tiny white sub-word | Liberation Sans Bold |
| Pills | yellow dot + white text on dark translucent rounded labels around the head | Liberation Sans |
| Hand-drawn swoosh | yellow tapered stroke drawing on around a headline | procedural |

## Effects
- Opening: radial zoom-blur punch-in (0-0.25 s).
- Behind-subject text (matte), both headlines and band words.
- Split-screen photo collage (2 or 3 stacked panels) sliding in.
- Tilted photo insert with white border sliding up over the lower half.
- Matted subject over **rapidly swapping backgrounds** (new background every 2-3 frames).
- **Light leak**: orange/pink film burn sweeping in, peaking in a pure **white flash** frame, then
  warm decay. Used about every 6-10 s as the main transition.
- **Spotlight**: frame desaturates, corner brackets lock onto the face (face stays in colour),
  cyan dot + name label slides in.
- Background replacement: subject on grey swirl/marble with pills, or on dark grey with a giant
  yellow number.
- Glitch/warp transition into the red-headline scenes.

## Sound
- Music: dark trap/hip-hop bed, about 129-143 BPM, sub-heavy, very little top end, sitting low
  under the voice (louder in the first 15 s).
- SFX are **almost all low end**: transition hits are 45-63% energy under 90 Hz with about 0.5 s
  decay; less than 2% of energy above 3 kHz. No bright airy whooshes or cartoon pops.
- Palette: deep sub boom on every major transition and light leak, short bass hit on headline
  pops, low swell/riser into the big moments.
- Our matches (Mixkit): 546 / 2909 / 774 sub impacts, 2299 / 2303 short bass hits, 786 swell,
  music #363 "UK".

## Our adaptations (user feedback after v5)

- **Captions:** the reference's small white subtitle-style captions read as "subtitles" to the user and were
  rejected. Ours: **Montserrat Black Italic, all caps**, words pop in one by one (scale-from-centre overshoot).
  Normal words **yellow #E9F01D with a dark outline**; keywords **white on a solid red #D7261E rounded tag**.
  The user likes the red and yellow type (Anton headlines, red extruded negative headline); avoid plain white text.
- **No stock b-roll** (the user called it "2015-type"). Explainer moments are **3-D motion graphics on a clean
  white studio floor**, rendered in Blender (`mg/`): glossy rounded UI cards in Taara's palette (emerald #0e4b38,
  green #10b981, mint #e2ece6), Plus Jakarta Sans UI type, soft shadows, slight depth of field, motion blur,
  spring/overshoot animation, slow camera orbit. Content is the real product story (marks entry, totals/grade,
  report card to the parent app), never abstract filler.
- MG sound: soft deep bass thumps on landings, never whooshes or pops.
