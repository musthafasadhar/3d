import sys, os, glob
from PIL import Image, ImageDraw
src, out, prefix = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True)
fr = sorted(glob.glob(src+'/*.jpg'))
cols, rows, tw = 8, 3, 240
per = cols*rows
for s in range(0, len(fr), per):
    chunk = fr[s:s+per]
    im0 = Image.open(chunk[0]); th = int(im0.height*tw/im0.width)
    sh = Image.new('RGB', (cols*tw, rows*(th+18)), 'black'); d = ImageDraw.Draw(sh)
    for i, f in enumerate(chunk):
        idx = s+i
        im = Image.open(f).resize((tw, th))
        x, y = (i%cols)*tw, (i//cols)*(th+18)
        sh.paste(im, (x, y+18)); d.text((x+4, y+3), f"#{idx+1} t={idx/12:.2f}s", fill='yellow')
    sh.save(f"{out}/{prefix}_{s//per:02d}.jpg", quality=85)
print(len(fr))
