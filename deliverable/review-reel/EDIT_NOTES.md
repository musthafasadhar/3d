# Avni Health ERP: "2-star review" reel. Edit notes

**Main deliverable:** `avni_review_reel.mp4`

| Spec | Value |
|---|---|
| Resolution | 1080×1920 |
| Frame rate | 30 fps |
| Length | 50.87 s |
| Video | H.264 High, CRF 19 |
| Audio | AAC 256 kb/s, 48 kHz |
| Loudness | −14.0 LUFS integrated, true peak −1.7 dBTP, LRA 1.3 LU |

**Other files in this folder**

| File | What it is |
|---|---|
| `avni_review_reel_fullmix.wav` | Final mix as a 24-bit WAV, decoded from the MP4 |
| `avni_review_reel_sfx_only.wav` | SFX layer alone, at the level it plays in the mix |
| `stem_voice_repaired.wav` | Voice stem: both damaged holes removed, cleanup chain applied |
| `stem_music_ducked.wav` | Music stem, ducked under the voice |
| `listen_moments.wav` | The 4 moments to check by ear (list below) |
| `sfx_events.json`, `sfx_sound_map.json` | Every SFX event, and which sound goes on which kind of event |
| `sfx_cue_report.md` | Every placed sound, with its file, level and offset |
| `sfx_critique_rounds.md` | The 7 self-critique rounds |
| `contact_sheet.jpg` | The final cut at 2 fps |

The composition source is `avni-research/composition/compose2.html`, a function of time rendered frame by frame. Tools:
- `avni-research/tools/render2.js`: frame render
- `avni-research/tools/base_audio.py`: voice repair, voice chain and music ducking

## Damaged upload: read this first
The uploaded `VID_20261216_035317_777…mp4` has two runs of zero bytes inside it, probably from an interrupted upload:

| Source time | Lost | What it broke |
|---|---|---|
| 16.42–17.52 s | 1.10 s | Audio silent, video frozen |
| 33.14–33.36 s | 0.22 s | Audio silent; broken, blocky frames until 33.97 s |

Both holes are cut out of the timeline. Each join is covered by a full-screen graphic:
- "did you notice?" at 16.2–16.7 s
- the rating breaking 4.8 → 2.1 / "BREAKS IT." at 31.95–32.75 s

**The words in those two gaps are gone.** They are roughly the end of "…what they charged in the bill" and the start of "…breaks it". Re-upload the original phone file and the two splices can be redone with the full words.

## Style (from the two Pinterest references)
- Bold condensed caps (Anton) mixed with a soft italic serif (Gelasio) and a heavy grotesk for numbers (Inter Tight 900).
- Big words sit behind the speaker's head using a per-frame subject matte (MODNet): DOCTOR, 100%, WHY?, GOOD., COMPLAINTS, 0, SYSTEM., stars, ONE PLATFORM, AVNI.
- Letters build in from blur and scale. Words leave with blur and lift.
- Whip pans with horizontal motion blur on every speaker ↔ graphic cut.
- Punch-in camera on each beat, a slow push in between.
- 3D tilted cards: phone, invoice, tiles, dashboard.
- Light leaks and short flashes, 8-frame film grain, vignette.
- B&W drop on "weak system quietly…".
- Greens and mint from the Avni site; orange and coral only for the problem beats (waiting, billing, breaks).

## Retention map (output time)
| Time | Beat |
|---|---|
| 0–2.9 | Hook. "As a DOCTOR" behind the head, then a 100% counter, then "you give TREATMENT" |
| 2.9–4.6 | White review card. Stars fill to 5, then drop to 2 ★, with a shake |
| 4.6–6.0 | "do you know WHY?" |
| 6.0–9.0 | 3D phone with a sample reviews list (2.1 ★) over B-roll. "READ THEM." highlights a review |
| 9.0–10.3 | "the doctor was GOOD." plus 5 stars |
| 10.3–11.9 | Clock B-roll with a 0:00 → 2:00 counter, then "hours of waiting" over waiting-feet B-roll |
| 11.9–13.1 | Lab B-roll, "REPORT READY", "0 calls" card |
| 13.1–14.3 | Speaker with three ✕ problem chips |
| 14.3–16.2 | Illustrative invoice with ₹ ???? lines over card-terminal B-roll, "BILLING?" |
| 16.2–20.9 | "did you notice?", then "so many COMPLAINTS", "about your treatment?", big 0, "not a single word." |
| 20.9–23.5 | 3D tiles: 01 WAITING / 02 REPORTS / 03 BILLING, each with B-roll |
| 23.5–28.4 | "the patient is judging your SYSTEM." "not your medicine" is struck through |
| 28.4–32.0 | Gold stars and "good doctors build REPUTATION", then B&W "but a WEAK SYSTEM quietly…" |
| 32.0–32.8 | Rating breaks 4.8 → 2.1, stars fall, "BREAKS IT." |
| 32.8–38.3 | "the interesting part?" Chips Waiting / Reports / Billing / Patient experience connect into an Avni hub. "ALL OF IT." |
| 38.3–42.5 | "ONE PLATFORM" behind the head, then the real Avni admin dashboard and patient app in 3D |
| 42.5–44.3 | Logo reveal with "that's what we're building" and "Little care goes a long way." |
| 44.3–49.2 | CTA. "AVNI" behind the head, a comment box types AVNI, send |
| 49.2–50.9 | End card: logo, tagline, Comment "AVNI" button, URL, "Developed by MILLA" |

The first 15 s have a new visual event about every 0.4–0.6 s and 8 cuts or scene changes.

## Honest notes
- **Spelling.** The speaker says "Avani"; the website and logo say **Avni**. All on-screen text uses AVNI, including the comment keyword. If the comment trigger is set up as "AVANI", change the CTA (one string in `compose2.html`).
- **Illustrative content.** The review card, the phone reviews list (2.1 ★), the "0 calls" card and the invoice are **illustrative** and labelled ILLUSTRATIVE or "sample". The dashboard and patient-app screens are real screenshots from avni-health-erp.vercel.app (demo workspace).
- **Pinterest.** The two pins could not be downloaded again from this session (Pinterest refused). The saved copies analysed in the earlier session were used: `avni-research/pins/`.
- **Licences.** B-roll, music ("Close Up", Mixkit 1167) and all SFX are from Mixkit under its free licence (commercial use allowed, no attribution required). Check the Mixkit licence terms before a paid ad.

## Sound
- **Voice.** Spliced at the two holes with 12 ms equal-power crossfades. Chain: high-pass 75 Hz, light denoise, −2.5 dB at 250 Hz, +2.5 dB at 3.8 kHz, air shelf, 3:1 compressor, limiter.
- **Music.** Mixkit "Close Up", ducked up to 9 dB under the voice. Low-passed dip on "breaks it", lift on the end card.
- **SFX.** 88 real Mixkit recordings, placed with the real-sfx workflow; nothing synthesized.
  - Densest in the first 15 s.
  - Whooshes on every whip; soft pops on chips and stars; clock ticks under the counters; clicks for the typed "AVNI".
  - Tight, high-passed impacts on the key words, a riser into the cover scenes and the logo, and a chime on the logo and end card.
  - No cartoon, comedy, or meme sounds.

### Self-critique (round 7 of 7)
| Axis | Score |
|---|---|
| hook | 10 |
| sync | 10 (40/40 on frame) |
| speech masking | 10 |
| headroom | 10 |
| hierarchy | 10 |
| loudness | 9.8 |
| pacing | 9.5 |
| audibility | 9.0 |
| mono | 10 |
| low end | 7.0 |
| balance | 7.0 |
| variety | 1.0 |

Three axes stay under 8:
- **Variety 1.0.** The SFX library is 37 Mixkit files. All whooshes share one filename family, so the 13 different whoosh recordings count as one "family". It is a real limit: a bigger whoosh pack would fix it.
- **Balance 7.0.** SFX sit 15 dB under the voice and music on purpose, so the voice leads.
- **Low end 7.0.** Two big impacts at the cover scenes; both are already high-passed at 240 Hz.

### Listen on headphones, then once on a phone speaker (`listen_moments.wav`)
1. **0.00 s**, opening impact. Does it land with the first frame, and is it clearly there?
2. **4.62 s**, whip into "WHY?" (the 2 ★ hit at 3.68 s is the loudest SFX). Big without hurting?
3. **10.1 s**, the busiest 2 s (clock counter ticks plus whips). Is each sound distinct, or is it mud?
4. **15.6 s**, riser into "did you notice?". Does it read as early or late?

## Revision 2
- All big words are auto-fitted to stay inside the frame, even at the peak camera zoom.
- Phones and the dashboard are smaller and sit fully inside the frame.
- Light scenes are gone. Positive scenes (logo, end card) are deep green with a soft white glow at the bottom. The big-number gradient is now green on top, fading to white.
- Negative moments are graded dark red / black: 2★ review, "did you notice?", waiting/reports/billing tiles, complaints, "judging your system", "weak system".
- Zoom cuts (scale punch, motion blur, short whoosh) in the first 5 s, at 0.62, 1.28, 1.64, 2.20, 2.55, 4.80 and 5.30 s.
- The two damaged stretches (about 16.4 s and 33.2 s) are still cut. The audio there is zero bytes in the upload, so the lost words can only come back from a fresh copy of the original file.

## Revision 3
The zoom cuts in the first 5 s are removed. The opening is now:
- a fade up from black;
- a slow, steady push-in on the speaker;
- text that slides up and fades in;
- crossfades between scenes instead of whip pans.

The opening impact and the zoom-cut whooshes are removed from the sound as well. Everything after 6 s is unchanged.

## Revision 4: missing words at 16 s restored
The recovered clip (`avni-research/footage/recovered_16s_clip.mp4`) is the original recording of the damaged part. It lines up with the first upload to within a sample, with a correlation of 0.9998 and the same level.

- The lost 1.098 s of speech ("…anedi kooda ardham kaavatledu…") is put back into the voice with 10 ms crossfades. The sentence now runs straight through.
- The billing scene (invoice and "BILLING?") holds for the extra 1.1 s with a slow drift, then continues into "did you notice?".
- Everything after 16.4 s is the same video, moved 1.1 s later. Sound cues after 15.5 s moved by the same amount. The music keeps playing without a gap, and its dip and outro lift moved with the scenes.
- Total length is now 51.97 s, loudness is still −14 LUFS, and true peak is −1.7 dBTP.
- The second damaged spot (about 33.2 s, 0.2 s) is still cut and is covered by the "BREAKS IT." card.
