# Services reel: edited cut

- `reel_services_final.mp4`: 1080x1920, 30 fps, H.264 22 Mbps, AAC 320k, 24.7 s, -14 LUFS / -1 dBTP (passes the Instagram Reels checks)
- `contact_sheet.jpg`: one frame every 0.5 s
- `project/`: the editable source. `mg/index.html` holds the captions, cards and UI motion graphics; `mg/render.js` renders them in Chromium; `tools/comp.py` composites them over the 4K raw footage (cuts, punch-ins, morphs, light leaks, grain); `tools/mix.py` mixes voice, music and SFX.

To show the phone number on the end card, set `"phone"` in `project/mg/cfg.json` and re-render.

Music, SFX and the light-leak plate are from Mixkit (free license). Fonts: Anton, Inter Tight, Yellowtail (OFL/Apache).
