# Taara ERP reel: parent communication (IMG_4439)

Finals in `output/`: 1080x1920, 30 fps, -14 LUFS. One with a quiet music bed, one with voice and effects only.

## Script (Telugu + English, transcribed)
Common ga parents ki unde basic concerns enti? Kids class ki attend avutunnara, leda exam marks, next fees due eppudundi?
So ilanti basic information kosam parent every time school ki call cheyadam enduku? School management daggara ee information
mottam untundi. Ikkada information tho problem kaadu, parent varaku right time lo reach avvakapovadam. Anduke Taara lo parent
communication ni oka separate feature la kaakunda, student journey tho continue chesamu. So that attendance, fees, marks, any
notices, ilanti relevant information mottam parents ki clear ga visible ayyelaga. So deeni valla schools ki less calls untayi,
parents ki better clarity, better trust kooda vastundi. So meeku kooda Taara gurinchi telusukovali ani curious ga anipistundi
kada? Ayite fast ga comment cheyandi, meme malli reach avutamu. Thanks for watching.

## Rebuild
WORK holds `raw/raw.mp4` (the original clip) and `matte/0.mkv`, `matte/1.mkv` (RobustVideoMatting, frames 0-723 and 724-1447).
```
python3 src/timeline.py                                   # cuts and camera -> timeline.json
node src/render.js WORK/ov 0 1404                         # captions and motion graphics
python3 src/composite.py WORK WORK/ov out.mp4 0 1404      # her + matte + graphics
python3 src/mix.py WORK/raw/raw.mp4 WORK                  # voice, effects, music
```
Caption words and timings: `src/gfx.html`, in source-clip seconds. Sounds and music: Mixkit (free licence).
The "PTM, Saturday" notice card is an illustration; the other cards are real Taara demo screens.
