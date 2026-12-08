# Tara Fees reel: style analysis and edit notes

## 1. Reference reel (Dr. Ram, rosemary oil), analyzed at 12 fps (661 frames) plus audio

**Structure and pacing**
- 55 s with no dead air: every pause is cut.
- B-roll holds for 0.9–1.7 s each. The hook (0–16 s) is about 60% B-roll.
- After the hook, the speaker holds for longer stretches, broken by one-off B-roll beats.
- The opening frame is a zoom-blur punch-out (zoomed and blurred, then normal within 2 frames).

**Captions**
- Two tiers, centered on the chest (about 58% of frame height).
  - Line 1: small white bold sans, tight tracking, soft dark shadow.
  - Line 2: a heavy (900-weight) keyword, about 2× the size of line 1, with an orange gradient (sampled `#F3750A`) and a drop shadow. It overlaps line 1 slightly.
  - A gold variant (`#F6C21C`) is used for numbers and emphasis.
- Every word enters with a **rack focus**: blur goes to sharp in about 2–3 frames, with a fade and a slight scale settle.
- The keyword lands exactly on the spoken word. The whole group cuts away at the end of the phrase.
- A deep black gradient covers the bottom 35% of the frame so captions always read.

**B-roll looks (three of them)**
1. **Warm paper:**
   - Cream center, brown vignette, dashed grid, defocused dark shapes at the edges, sweeping orange arcs.
   - A rounded image card scales in from about 0.85 with blur.
   - Orange text above and below the card.
2. **Peach and disc:** peach grid background, a big orange gradient circle, the product popping in with blur, title in orange (rapid 1 s run).
3. **Black and card:**
   - Pure black background with a rounded card (about 46 px radius) and an inner vignette.
   - Text stacks over the card: serif light word, then a giant 900-weight word with a white→teal/yellow gradient, then a bold sans line.

**Other effects**
- **Emphasis beat:** the speaker shrinks into a tilted (−3°) black-and-white card on black.
- **Transitions:** the speaker defocuses over the 2 frames before every B-roll cut. Returns to the speaker are hard cuts.

**Sound**
- **Music:** a sub-heavy bed at about 117 BPM (spectral centroid about 400–500 Hz).
  - Sustained bass under the hook, switching to a rhythmic groove at 16 s.
  - It sits only about 4 dB under the voice, mastered very dense (-14 LUFS, LRA 1.2).
- **Effects** are minimal and premium:
  - 30–50 ms bright ticks/clicks on cuts (8.0, 10.1, 11.9, 17.5, 32.4, 37.1 s).
  - A shimmer riser peaking on the first B-roll cut (2.9 s).
  - A wide 0.3 s whoosh on the black-and-white emphasis (26.3 s).
  - A bright ping on the name reveal (17.5 s).

## 2. Our raw clip
- 42.3 s, 1080×1920, a locked-off selfie with flat light on a beige wall, Telugu.
- It had 12 pauses of 0.3–0.6 s. These were removed, giving **38.5 s of speech**.
- 50 ms of air is kept before each phrase and 70 ms after, with 8–12 ms micro-fades at every cut.
- Script, approximately: *Tara lo management ekkuva use chese oka screen… ade Fees. Fees collect cheyadam okkate work kaadu: ee month entha collect chesamu, inka entha pending undi, evariki due undi, ee class nunchi ekkuva pending undi… every single time accounts team ni adige situation rakoodadu. Anduke Tara lo fees ni oka receipt la kaakunda management ki oka clear picture laaga design chesamu… money ekkada stand avtundo instant ga teliyali. Next video lo exams tarvata vache actual headache… comment cheyandi, memu malli contact avtamu.*

## 3. How the style was applied
- **First 15 s:** about 75% B-roll in this order:
  - Speaker hook
  - Warm "No.1 screen" card
  - **Fees** reveal (impact)
  - Black-and-white tilted "okkate work kaadu!"
  - A 4-beat black-card run: collect? → pending? → due undi? → ekkuva pending undi?
- **Body:**
  - Accounts-team chat (the pain point)
  - Tara logo reveal
  - Speaker
  - Dashboard ("design chesamu")
  - "money ekkada stand avtundo"
  - Next-video teaser
  - Speaker with a comment CTA popup
  - Tara end card
- **Speaker treatment:**
  - Light contrast grade.
  - Alternating 1.0 / 1.12 punch-ins on every jump cut, plus emphasis punches on keywords.
  - A slow drift.
  - Defocus before each B-roll.
- **B-roll:** built as motion graphics in Tara's real brand colors (green `#76C04D`, blue `#0098DB`, sampled from the taraerp.com logo). It shows fee-dashboard UI: collected/pending counters in Indian ₹ format, a due list, class-wise pending bars, a chat, and a receipt card.
- **Audio:**
  - Voice chain: high-pass, light denoise, -2.5 dB at 260 Hz, +2.5 dB at 3.4 kHz, de-ess, 3.2:1 compression.
  - Music: Mixkit "New Bass 01", the closest match to the reference bed by tempo, sub-bass share and timbre distance. It is offset so the groove drops into the rapid-fire section. Side-chain ducked to about 10 dB under the voice.
  - Effects: Mixkit (free licence) shutter/interface ticks, cinematic riser, whoosh-impact, sparkle and pops, placed on cuts like the reference.
  - Master: -14 LUFS, -1.5 dBTP.

## 4. Re-render
```bash
npm install
python3 scripts/timeline.py          # captions / b-roll / zooms / sfx timeline
npx remotion render TaraReel out/video_silent.mp4 --muted
python3 scripts/mix.py               # audio mix -> out/mix.wav
ffmpeg -i out/video_silent.mp4 -i out/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -shortest out/tara-reel.mp4
```
`public/raw/` (the silence-cut speaker video and voice) is not committed; regenerate it from the original clip.
