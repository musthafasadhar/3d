# Avni Health ERP: reel v2, edit notes

Deliverables:
- `Avni_reel_v2.mp4`: 1080x1920, 30 fps, 57.8 s, H.264 with AAC 48 kHz at −14 LUFS / −1.5 dBFS peak.
- `Avni_reel_v2_no_music.mp4`: the same picture with voice and SFX only.
- `audio/`:
  - `mix_master.wav` (24-bit)
  - stems: `stem_voice.wav`, `stem_music.wav`, `stem_sfx.wav`
  - `sfx_cues.json`: 89 cues with time, Mixkit id and purpose
  - `splices.json`: the jump-cut repairs

## 1. What was analysed (all at 12 fps)

### Raw footage (`analysis/raw_12fps/`)
- 1080x1920, 56.1 s, three setups:
  - desk: 0–44.2 s
  - chair (wide): 44.2–50.5 s
  - desk with open shirt: 50.5–56.1 s
- The footage was already jump-cut. There are 16 joins with 20–45 ms of digital silence, and some words are chopped mid-vowel.
- Transcript (Telugu/English): `analysis/transcript_segments.json`.

### Pin A: "Omi" breakdown (`analysis/pinA/`, `spec_pinA.png`)
- **Captions in two tiers:**
  - a small italic serif line;
  - a huge condensed glowing word at chest height.
- **Big words:** build letter by letter out of blur in 3–4 frames.
- **Depth:** objects sit behind the subject.
- **Colour:** a B&W section with coloured words.
- **Transitions:** light leak, then a white flash.
- **Sound:** voice-led and sparse, with tonal accents and one sub hit.

### Pin B: Brandstailer (`analysis/pinB/`, `spec_pinB.png`)
- **Look:** white plus one brand colour.
- **Type:** giant tight sans that blurs in from scale.
- **Motion:**
  - circle wipes;
  - a 3D wall of real UI cards;
  - cut-outs with soft shadow;
  - whip pans with motion blur;
  - an end card that types itself, with buttons.
- **Pace and sound:** a new visual every 1.5–2.5 s over a constant bass bed with whooshes.

### Website
The site (avni-health-erp.vercel.app) was crawled again: landing, login, the patient app and four staff dashboards. Real screenshots are used on screen: the card wall and the admin view. On-screen spelling follows the site: **Avni**. The CTA keyword stays "AVANI", as spoken.

## 2. How the styles were combined

| Time (s) | Section | What happens |
|---|---|---|
| 0–15 | Hook (densest) | A visual change every 0.6–1.5 s: punch-in, b-roll cards (waiting room, phone, fever, thermometer), white type scenes (5-day calendar with ticking dots, "day 10"), whip pans, glitch on the coral words, words behind the head. |
| 15–20 | Map | Route from home to hospital is 18 km, home to clinic is 400 m. Circle wipe back to camera. |
| 20–28.8 | "They never came back" | B&W, heartbeat, ECG backdrop, Pin A's coral glow words. |
| 28.8 | The turn | Flash, colour returns and the music drops on the same frame. |
| 31.4–33.8 | Follow-up keeps them | Presenter as a cut-out on mint with a soft shadow (Pin B). |
| 35.4–40.7 | Product | 3D wall of real Avni screens. The follow-up board fills (DUE), then MISSED rows shake red, then the admin view. |
| 42.5 | Logo | The logo mark draws itself. |
| 44–56 | CTA | OUR → YOUR swap, a comment bar that types "AVANI", NEXT LEVEL. |
| 53.3 | End card | The frame shrinks into an end card with the logo, a "Comment AVANI below" button and the URL. |

The texture comes from a film grain pass (8 plates), a vignette and real light leaks.

Two notes on the board and admin screens:
- The board is a recreation in the site's own UI style, marked "ILLUSTRATIVE · SAMPLE DATA", because the follow-up board is not in the site yet.
- The admin screen is a real screenshot.

## 3. Sound

### Voice
- Splice repair: the dead holes are filled with the room's own tone, and chopped vowels get a natural release built from their own last pitch periods.
- Chain: highpass, light denoise, EQ (−2.5 dB at 250 Hz, +2.5 dB at 3.8 kHz) and a 3:1 compressor.

### Music (Mixkit, free licence)
- **0–28.8 s, "Moon Walk":** dark and sparse.
  - Cut to silence on "But why?" (5.4–6.4 s) and before the turn (27.9–28.8 s).
  - Low-passed during the B&W section.
- **From 28.8 s, "Uplifting Bass":** its drop is placed exactly on the colour return.
- Ducked under the voice.

### SFX (Mixkit, real recordings, no comedy sounds)
- whooshes on every whip
- sub and cinematic impacts on WHY?, DAY 10, the turn and the logo
- risers into the turn and the logo
- single clock ticks on the 5 day dots
- short glitches on the coral words
- heartbeats in B&W
- soft UI clicks on the board rows
- laptop keys for "AVANI", plus a send pop

The full list is in `audio/sfx_cues.json`.

### Master
−14 LUFS integrated, peak −1.5 dBFS, with a faint room-tone bed so no gap goes digitally silent.

## 4. Rebuilding
`project/compose.html` is the whole edit as one HTML timeline (`window.renderFrame(t)`).

1. Serve its folder.
2. Render frames: `node tools/render.js OUT 0 57.8 - k/4` (4 shards).
3. Run `tools/repair.py`, then `tools/mix2.py` (add `--no-music` for the second version).

The heavy inputs are not committed:
- raw frames
- MODNet mattes
- b-roll frames
- Mixkit audio

They are rebuilt by `tools/matte_all.py` and the Mixkit ids listed in the cue list.

## 5. Listen-check (I cannot hear; these were checked by measurement and by eye)
Check these moments on headphones and once on a phone speaker:
1. 0.0 s: the opening impact against the first word.
2. 5.4–6.4 s: the music cut plus the WHY? sub. Does it feel intentional?
3. 8.6–9.3 s: the five clock ticks on the day dots.
4. 28.6–28.8 s: the riser, flash and bass drop. Is the drop on the frame?
5. 48.8–49.8 s: the AVANI keystrokes and the send.

## 6. Fix: last word (audio only)
The raw clip stops halfway through the last word, at "…download chesukon". The "-ndi" was
taken from the speaker's own "review ki randi" (9.62–9.92 s), level-matched and joined at
55.99 s (`tools/fixend.py`). The voice now ends at 56.36 s. The video stream was copied
without re-encoding, and nothing before 55.9 s changed. Whisper now reads the line as
"E-ARP ని డాఉన్లోడేస్కండి".
