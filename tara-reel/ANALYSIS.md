# Taara ERP fees reel: style analysis and edit notes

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
- Script, approximately: *Taara lo management ekkuva use chese oka screen… ade Fees. Fees collect cheyadam okkate work kaadu: ee month entha collect chesamu, inka entha pending undi, evariki due undi, ee class nunchi ekkuva pending undi… every single time accounts team ni adige situation rakoodadu. Anduke Taara lo fees ni oka receipt la kaakunda management ki oka clear picture laaga design chesamu… money ekkada stand avtundo instant ga teliyali. Next video lo exams tarvata vache actual headache… comment cheyandi, memu malli contact avtamu.*

## 3. taaraerp.com, crawled page by page (v2)
- **Public pages:** home, pricing and login. Every other public route (/students, /fees, /contact and others) returns the site's own 404 page. /app/* sends you to the login page.
- **What it is:** "Taara ERP | Complete School Management Software", built by Mila Innovations. Modules: students & admissions, attendance & timetables, fees & accounts, exams & report cards, faculty, library, transport & boarding, reports & administration.
- **Pricing:** School Essential ₹45,000/yr (up to 500 students), School Plus ₹75,000/yr (up to 1,000), Enterprise on request.
- **Brand:**
  - Cream `#FBFBF6`, forest green `#234A36` / `#0E4B38`, olive italic `#5E7F4C`, gold `#F2D27A`.
  - Fonts: Newsreader (serif headlines) and Plus Jakarta Sans.
  - Logo: a four-point star with the "Taara ERP" wordmark (`public/taara/logo.png`, made transparent from `/images/taara-erp-green.png`).
- **Demo campus:** the login page's public "Explore a demo campus" link opens read-only roles. I captured every screen of the Administration role (7) and the Principal role (13) at 2× resolution. Nothing was clicked that changes data.
- **Used in the reel:**
  - The admin desk.
  - Fee KPIs (₹1,27,345 collected; ₹2,30,000 outstanding).
  - The fee-settlement donut.
  - "Dues to follow up".
  - The fee ledger with its WhatsApp Reminder / Mark as Paid buttons.
  - The monthly collection-vs-outstanding trend.
  - The homepage hero.
  - Real pricing on the end card.

## 4. How the style was applied (v2)
- **Captions:** every gradient is now **horizontal**:
  - Orange → white on video and dark cards.
  - Deep orange → light orange on cream paper.
  - Gold for the "Fees" and "teliyali" hits.
  - All keep the reference's offset dark drop shadow.
- **B-roll looks, copied from the reference:**
  - Warm grid paper with sweeping arcs, with the text above and below a media card.
  - Peach with an orange disc as the "product" shot.
  - A black stage with a rounded media card and the text inside it (light serif plus a heavy white → orange word).
  - The tilted black-and-white speaker card ("okkate work kaadu!").
- **B-roll content:**
  - Real Taara product screens, moved with camera pans, orange focus rings and a cursor tap.
  - Mixkit stock footage (coins, a stressed office worker, an accountant, paper bills, a classroom) in the reference's rounded cards.
- **First 15 s:** speaker hook → real admin desk "No.1 screen" → **Fees** (real KPI cards on the orange disc) → B&W "kaadu!" → collect? (coins + real KPI) → pending? (real donut) → due undi? (real dues list, each amount ringed) → ekkuva pending undi? (real ledger).
- **Body:** every single time (stock) → accounts team ni adige (stock + WhatsApp bubbles) → real Taara logo → receipt la (bills in the disc) → clear picture / design chesamu (real desk) → money ekkada stand (real trend chart drawing on) → instant ga teliyali (cursor taps WhatsApp Reminder) → exams headache (classroom) → Taara gurinchi (real homepage) → comment CTA → end card (logo, taaraerp.com, plans from ₹45,000/yr).
- **Speaker treatment:**
  - Light contrast grade.
  - Alternating 1.0 / 1.12 punch-ins on every jump cut, plus emphasis punches on keywords.
  - A slow drift.
  - Defocus before each B-roll.
- **Audio:**
  - Voice chain: high-pass, light denoise, -2.5 dB at 260 Hz, +2.5 dB at 3.4 kHz, de-ess, 3.2:1 compression.
  - Music: Mixkit "New Bass 01", the closest match to the reference bed by tempo, sub-bass share and timbre distance. It is offset so the groove drops into the rapid-fire section. Side-chain ducked to about 10 dB under the voice.
  - Effects: Mixkit (free licence). Shutter and interface ticks on cuts, a cinematic riser into the first B-roll, a whoosh-impact on Fees, magic sweep and sparkle on the logo, soft pops on every floating card, chat pops, a click on every focus ring and on the cursor tap, an air-zoom on camera pushes.
  - Master: -14 LUFS, -1.5 dBTP.

## 5. Re-render
```bash
npm install
python3 scripts/timeline.py          # captions / b-roll / zooms / sfx timeline
bash scripts/render_chunks.sh        # chunked render -> out/video_silent.mp4
python3 scripts/mix.py               # audio mix -> out/mix.wav
ffmpeg -i out/video_silent.mp4 -i out/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -shortest out/tara-reel.mp4
```
`public/raw/` (the silence-cut speaker video and voice) is not committed; regenerate it from the original clip. `public/taara/` holds the taaraerp.com captures. `public/stock/` holds the trimmed Mixkit clips (free licence).
