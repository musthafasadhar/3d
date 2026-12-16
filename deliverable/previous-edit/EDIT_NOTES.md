# Avni Health ERP – reel edit notes

**File:** Avni_Health_ERP_edit.mp4. 1080x1920, 30 fps, 48.6 s, H.264 + AAC 48 kHz, -14.0 LUFS integrated, -1.5 dBTP peak.

## What the analysis found (12 fps)
- **Pin A (Pixallow / Omi breakdown)**
  - Captions in two tiers: a small italic serif sits above a huge condensed word that glows, and the word builds letter by letter out of blur.
  - Also used: a counting number, light leak → white flash between sections, whips with motion blur, a prop behind the speaker, a black-and-white section, and a clean logo outro.
  - Audio: about 57% of SFX land within one frame of a cut. The voice leads.
- **Pin B (Brandstailer)**
  - Look: white plus one brand colour, giant tight lowercase words blurring in from scale, circle/arc wipes, a 3D tilted card wall, rotation whips, and an end card that draws itself.
  - Pace: a new visual every 1.5–2.5 s, over a corporate bass bed with soft whooshes.
- **Raw footage:** one Telugu take, talking head, cyan/peach wall, almost no pauses.
- **Website:** the site says "Avni Health ERP", with "Little care goes a long way". Accent type is Georgia italic. Colours are deep green #133C31, emerald #168567 and mint #F5FFFB. I used real screens from the patient app and the admin dashboard.

## Structure
| Time | Section | Main moves |
|---|---|---|
| 0–7.2 | Hook | DOCTOR and "3" behind the subject (depth matte), hallway B-roll whip, 10+ counter, PROBLEMS glitch → green strike, SOLVED |
| 7.2–16.5 | 01 Patient information | Mint title card, 3D B-roll card deck (history / consultation / prescriptions / lab), real app screen on a phone, cards fly into it, ONE PLACE |
| 16.5–27.8 | 02 Department connectivity | Circle wipe over ECG, chips joined by an arc, tilted flow board Reception→Lab→Consultation→Pharmacy→Billing with a running pulse, CONNECTED |
| 27.8–34 | 03 Real-time visibility | REAL-TIME behind the subject, real admin dashboard in 3D, live widgets |
| 34–40.7 | Payoff | Black-and-white push-in with monitor/hallway flashes, the 3 points stack into a frame, AT ONCE |
| 40.7–48.6 | Brand | Logo draws itself on the music drop, PLATFORM behind the subject, outro card with the demo link |

## Sound
- **Voice splice repair (v2):**
  - The uploaded clip was already jump-cut: 18 joins, each a 40-130 ms hole of dead silence. At 11 of them a word is chopped mid-vowel, including 30.1 s ("visibility") and 40.7 s ("manage cheyochu").
  - Every hole is now filled with the recording's own room tone.
  - Each chopped vowel gets a smooth release built from the speaker's own last pitch periods, so the voice no longer drops out.
  - The "-chu" syllable at 40.7 s was never in the uploaded file, so it cannot be restored from it.
- **Voice chain:** high-pass, denoise, presence EQ and compression.
- **Music:** Mixkit "Close Up" (103 BPM), ducked under the voice, held under the voice into the drop at 41.12 s with a closing low-pass sweep (it no longer stops at 40.35 s).
- **SFX:** 78 real recorded Mixkit cues (whooshes peak-aligned to cuts, pops, clicks, glitch, shutter, riser, impact, chime), densest in the first 15 s. The cue list is in sfx_cues.json.

## Numbers (v2)
- "3" and "02": green-to-white gradient with a shine sweep.
- "01": deep green with a white sheen.
- "10+ problems": cream-gold-orange gradient. It greys out at SOLVED. PROBLEMS glows in the same orange.
- Dashboard values: deep-green gradient.

## Things to know
- On-screen spelling follows the site and logo: **Avni**.
- The dashboard numbers (48 appointments, ₹1,23,310 and so on) are illustrative and labelled "ILLUSTRATIVE DASHBOARD" on screen. Swap in real numbers if you have them.
- B-roll, music and SFX come from Mixkit under its free licence.
