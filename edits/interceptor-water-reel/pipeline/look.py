import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
f, out, a, b, step = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
cols = int(sys.argv[6]) if len(sys.argv) > 6 else 8
tw = int(sys.argv[7]) if len(sys.argv) > 7 else 200
ts = np.arange(a, b, step)
th = int(tw * 16 / 9)
rows = (len(ts) + cols - 1) // cols
sheet = Image.new('RGB', (cols * tw, rows * th)); d = ImageDraw.Draw(sheet); fnt = ImageFont.load_default(size=16)
for i, t in enumerate(ts):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', f, '-frames:v', '1', '-vf', f'scale={tw}:{th}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    if len(raw) < tw * th * 3: continue
    im = Image.fromarray(np.frombuffer(raw, np.uint8).reshape(th, tw, 3))
    x, y = (i % cols) * tw, (i // cols) * th; sheet.paste(im, (x, y))
    d.rectangle([x, y, x + 56, y + 18], fill='black'); d.text((x + 2, y + 1), f'{t:.2f}', fill='yellow', font=fnt)
sheet.save(out, quality=85)
