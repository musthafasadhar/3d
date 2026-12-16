# Avni Health ERP reel: research and edit notes

Everything gathered for the reel edit, saved so a new session can pick up from here.

## Folders
- `site/`: crawl of https://avni-health-erp.vercel.app/ (`/`, `/login`, `/patient`). `report.json` holds every title, heading, colour and font found, plus page screenshots.
- `ui/`: real app screens, captured by logging in with the demo buttons. Patient app: home, reports and the full scroll. Admin dashboard: desktop.
- `brand/`: logo (`avni-logo.svg`) and site photos.
- `pins/`: the two Pinterest reference videos (pinA = Pixallow Omi edit, pinB = Brandstailer real estate ad).
- `sheets/`: 12 fps timecoded contact sheets of the raw footage and both references.
- `transcript/`:
  - `segs_v3.json`: Telugu/English transcript chunks (Whisper large-v3).
  - `words_small.json`: word timings.
  - `splices.json`: where the raw audio was already jump-cut.
- `composition/`: `compose.html` is the motion-graphics stage. Rendered frame by frame with `tools/render.js` through Playwright, from a local http server on port 8765 serving that folder. It also needs the session-only media folders: frames, mattes, br, grain.
- `tools/`: crawler, UI capture, render, MODNet matting, splice repair, ASR and mix scripts.

## Brand (from the site)
- **Name:** spelled "Avni Health ERP" (the VO says "Avani"). Tagline: "Little care goes a long way." Developed by MILLA.
- **Hero H1:** "Your health deserves a more connected kind of care."
- **Fonts:** Georgia italic accent, Arial 600 body. The reel uses Anton, Gelasio italic, Inter Tight and JetBrains Mono.
- **Colours:** deep green #133C31 / #123E35, emerald #168567, #33A86E, #075D48, mint #F5FFFB, #E3EDE7, gold #B5A54E, leaf #32D58B.

## Reference style (analysed at 12 fps)
- **Pin A (Pixallow / Omi breakdown)**
  - Captions: a small italic serif above a huge condensed glowing word that builds letter by letter out of blur.
  - Moves: number counter, light leak → white-flash transitions, motion-blur whips, a prop behind the speaker (depth), a black-and-white section, a clean white logo outro.
  - Sound: sparse ding/whoosh/pop SFX, 57% within one frame of a cut, voice-led, about -14.6 LUFS.
- **Pin B (Brandstailer)**
  - Look: white plus one brand colour, giant tight lowercase words blurring in from scale, zoom-through-letter transitions, circle/arc wipes, rotated type, a 3D card wall, rotation whips with motion blur, cutouts with soft shadows, a self-drawing end card.
  - Pace: a new visual every 1.5–2.5 s. Corporate bass bed under the VO at about -15.7 LUFS.

## Raw footage
- 1080x1920, 30 fps, 45.95 s. A Telugu talking head against a cyan/peach wall, lav mic.
- Already jump-cut: 18 joins of dead silence, 11 of them chopping a word (repaired in the edit).
- The "-chu" of "manage cheyochu" at 40.7 s is missing from the source.
- Script, in English:
  - 0–7.5 s: as a doctor, maintain 3 things → 10+ operational problems solved.
  - 7.5–16.6 s: 01 Patient information (history, previous consultation, prescriptions, lab reports, in one place).
  - 16.6–28 s: 02 Department connectivity (reception → lab → consultation → pharmacy → billing, information flow connected).
  - 28–34 s: 03 Real-time visibility (appointments, patient flow, pending reports, daily collections).
  - 34–40.7 s: know what's happening; manage all 3 at once; that's what we're building.
  - 40.7–46 s: Avni Health ERP, one platform, smarter hospital management.

## Edit delivered (deliverable/)
- `Avni_Health_ERP_edit.mp4`: with music.
- `Avni_Health_ERP_edit_NO_MUSIC.mp4`: voice + SFX only.
- `Avni_voice_sfx_only.wav`: the same audio as a separate WAV.
- `sfx_cues.json`: the cue list.
- `EDIT_NOTES.md`: scene-by-scene notes.
- B-roll, music and SFX are from Mixkit (free licence). Dashboard numbers are illustrative.

## Session 2026-12-16: "2-star review" reel
New raw footage with a new script, edited to `deliverable/review-reel/`. See `deliverable/review-reel/EDIT_NOTES.md`.
- Composition: `composition/compose2.html`.
- Audio: `tools/base_audio.py`.
- Render: `tools/render2.js`.

The upload had two zero-filled byte runs, at source 16.42–17.52 s and 33.14–33.36 s. Both were cut out and the joins covered with full-screen graphics.
