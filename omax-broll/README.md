# Omax Media: B-rolls for the "Show yourself" café reel

13 full-screen B-rolls, 1080×1920, 30 fps, H.264, no audio. Total runtime is 46 s, so you can trim freely.
Every clip animates in during its first ~1 s and then **holds**, so you can cut out at any point after that.

- `out/`: the 13 clips. Drop them on V2 above your talking-head track.
- `preview_all_brolls.mp4`: all 13 back to back, for a quick review.
- `contact_sheet.jpg`: the final frame of each clip.

## Where each one goes

The first 10 s get 3 B-rolls (B01–B03) to hold retention.

| # | File | Put it on this line | What's on screen |
|---|------|---------------------|------------------|
| B01 | `B01_hook_new_cafe.mp4` (3.0s) | మీరు కూడా న్యూగా ఏదైనా కెఫే ఆ రెస్టారెంట్ స్టార్ట్ చేస్తే | Real barista pour + "Opening a *new café?*" |
| B02 | `B02_watch_till_end.mp4` (2.6s) | ఒక్కసారి ఈ రీల్ ఎండ్ వరకు చూడండి | Progress bar scrubbing 00:00 → 01:00, "Watch till *the end.*" |
| B03 | `B03_lakhs_investment.mp4` (3.6s) | ప్లేస్ ని చూస్ చేసుకొని లాక్స్ ఆఫ్ ఇన్వెస్ట్మెంట్ పెట్టి | Receipt prints out and the total rolls to ₹25,00,000 |
| B04 | `B04_post_photos.mp4` (3.5s) | సోషల్ మీడియాలోకి వచ్చేసి కొన్ని ఫోటోస్ పెడతారు | Phone profile, grid fills with plain café photos |
| B05 | `B05_scrolled_past.mp4` (3.4s) | ఫోటోస్ లేదంటే బోరింగ్ రీల్స్ చేస్తే ఎవరు మీ రీల్స్ ని చూడరు | Real person scrolling; the post card flicks away: "Scrolled *past.*" |
| B06 | `B06_empty_tables.mp4` (3.2s) | మీ కస్టమర్స్ రావడం కూడా చాలా కష్టం | Quiet, desaturated restaurant + falling walk-ins chart |
| B07 | `B07_show_yourself.mp4` (3.2s) | షో యువర్ సెల్ఫ్. మీ గురించి చెప్పుకోండి | Camera viewfinder (REC, face-AF box) on a real person: "Show *yourself.*" |
| B08 | `B08_your_story.mp4` (4.2s) | ఎలా స్టార్ట్ చేశారు, ఎలా రన్ చేస్తున్నారు, ఎలా రన్ చేయబోతున్నారు | 3-step story timeline: started / run daily / taking it |
| B09 | `B09_sea_of_sameness.mp4` (3.6s) | మీలాగా చాలా మంది ఇలా ఫోటోస్ పెడుతూ ఉంటే ఎవరు చూస్తారు | Endless grey photo wall, one real face pops out: "Be the face, *not the feed.*" |
| B10 | `B10_time_and_team.mp4` (3.8s) | చాలా టైం కావాలి. సపరేట్ గా టీమ్ ని బిల్డ్ చేయాలి | Spinning clock + 4 hire cards, monthly total ₹1,00,000 |
| B11 | `B11_omax_script_to_post.mp4` (4.2s) | మేము ఒక ఏజెన్సీ స్టార్ట్ చేసాం … స్క్రిప్టింగ్ దగ్గర నుంచి పోస్టింగ్ వరకు | OMAX. *Media* reveal, then Script → Shoot → Edit → Post checks, "You just show up *on camera.*" |
| B12 | `B12_real_growth.mp4` (3.4s) | సోషల్ మీడియాలో మంచి గ్రోత్ … లక్షలు పెట్టాల్సిన అవసరం లేదు | Busy restaurant + rising reach chart: "Real growth. *No lakhs spent.*" |
| B13 | `B13_cta_comment_interested.mp4` (4.6s) | నంబర్ కి కాంటాక్ట్ అయిపోండి, లేదా కమెంట్ బాక్స్ లో ఇంటరెస్టెడ్ | "Interested" gets typed and sent, Omax replies, call/WhatsApp pill |

Tip: let B07 and B11 play shorter. Cut back to your face soon after "show yourself", because your face is the message there.
Add a short whoosh or hit on each cut-in.

## Before you post

- **Phone number:** B13 shows `+91 XXXXX XXXXX`. Re-render it with your real number (see below).
- **Logo:** B11 uses a typographic wordmark (OMAX. *Media*). If you have a logo file, it can be swapped in.
- Rupee amounts in B03 and B10 are example setup and salary figures. Edit `RECEIPT` and `TEAM` in `src/scenes.html` if you want other numbers.
- Captions: the main text sits in the top half of the frame, so your burned-in captions in the lower middle stay readable.

## Re-render

```bash
cd src
node render.mjs B13 --phone "+91 98765 43210"   # one clip
node render.mjs                                  # all clips
```
Needs Node, Playwright (Chromium) and ffmpeg. The stock clips are not committed because they are too large. Download them into `stock/`:
`https://assets.mixkit.co/videos/<id>/<id>-1080.mp4` for ids 41856, 43270, 4385, 41222, 4043, 810, 43941, 3574.

## Credits

Live-action footage: Mixkit (free licence, commercial use OK). Fonts: Instrument Serif, JetBrains Mono (OFL), Inter.
All motion graphics are hand-built in `src/scenes.html` and rendered frame by frame.
