import sys,glob
from PIL import Image
files=sys.argv[2:]; out=sys.argv[1]
ims=[Image.open(f).convert('RGB') for f in files]
w=390;h=844
ims=[i.crop((0,0,i.width,min(i.height,1688))).resize((w,h)) for i in ims]
cols=min(4,len(ims)); rows=(len(ims)+cols-1)//cols
c=Image.new('RGB',(cols*w+(cols-1)*12,rows*h+(rows-1)*12),'#ddd')
for k,im in enumerate(ims): c.paste(im,((k%cols)*(w+12),(k//cols)*(h+12)))
c.save(out)
