# Shiva intro
- `shiva-intro-realistic.mp4`: realistic version (AI-generated plates animated in 2.5D by `film.py`, score from `score.py`)
- `shiva-intro.mp4`: first, flat-illustration version (`scene.js`, `render.js`, `music.py`)

Rebuild the realistic version (needs numpy, opencv-python-headless, ffmpeg):

    python3 score.py score.wav && python3 film.py plates frames 0 240
    ffmpeg -framerate 24 -i frames/%04d.jpg -i score.wav -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac -t 10 out.mp4
