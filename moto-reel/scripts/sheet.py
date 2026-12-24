import sys,glob,os
from PIL import Image
W=os.environ['MOTO_WORK'];fs=[f'{W}/still_{float(t):07.2f}.jpg' for t in sys.argv[2:]]
S=Image.new("RGB",(360*7,640*((len(fs)+6)//7)))
for i,f in enumerate(fs):S.paste(Image.open(f).resize((360,640)),(i%7*360,i//7*640))
S.save(sys.argv[1],quality=88)
