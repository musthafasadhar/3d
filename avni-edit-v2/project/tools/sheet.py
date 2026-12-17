import sys,glob
from PIL import Image,ImageDraw
d=sys.argv[1]; fs=sorted(glob.glob(d+'/t_*.jpg'),key=lambda f:float(f.split('t_')[-1][:-4]))
def sheet(fs,name):
    W,H=270,480; cols=8; rows=(len(fs)+cols-1)//cols; out=Image.new('RGB',(W*cols,H*rows),'black')
    for i,f in enumerate(fs):
        im=Image.open(f).resize((W,H)); dr=ImageDraw.Draw(im); dr.rectangle([0,0,60,18],fill='black'); dr.text((3,3),f.split('t_')[-1][:-4],fill='yellow'); out.paste(im,((i%cols)*W,(i//cols)*H))
    out.save(name,quality=88)
for k in range(0,len(fs),16): sheet(fs[k:k+16],f'{d}/sheet{k//16+1}.jpg')
