# Interceptor 650: "Don't cool a hot engine with water" reel

`interceptor_water_reel.mp4`: 1080x1920, 30 fps, H.264 High, AAC 48 kHz stereo, 89.95 s
(cut down from the 203 s raw), about -14.8 LUFS integrated, -2 dBTP. No music: voice, real engine sound, SFX, plus the comedy sounds supplied by the creator (dialogue clip, "fahhh", drum hit).

## The edit
- Style taken from the reference reel. Small light line plus a huge Poppins Black word in the top third,
  sometimes behind the speaker's head (person segmentation). Gold/cream and red gradient punch words with
  blur-scale-in. Single-line captions at chest height with the key word in gold. Frosted UI pills,
  rounded badges, a picture-in-picture card with a venetian-stripe reveal, whip/zoom motion-blur
  transitions, warm light leaks, and a blurred-backdrop end card.
- Opening 10 s: hot-engine close-up and a punch-in on the bike, with a red heat fade that builds into a red
  flash on "STOP!".
- B-roll is the footage shot for this reel (the Interceptor badge, engine fins, chrome engine case,
  tank/fort pan, front view, dials and key, seat with the fort, riding POV, starter press with the real engine crank). Handheld detail shots from the
  talking takes are also used.
- Captions are English translations of the Telugu speech. Check the wording before posting.

## Audio credits
- Whooshes: "Deep Whoosh #1" by Kinoton (Freesound #351256, CC0); swipe/swosh by qubodup
  (Freesound #60007, #60026, CC0).
- UI ticks: uisfx "studio" pack (CC0).

## Pipeline (`pipeline/`)
Python + PIL + numpy compositor piped into ffmpeg. MediaPipe selfie segmentation is used for the
text-behind-subject shots. Fonts: Poppins (Google Fonts, OFL).
`python3 render.py edit1 out.mp4 [start end] [--preview]` renders picture; `python3 mix.py mix.wav` builds the sound.
Paths inside point at the original working folders, so adjust them before re-running.
