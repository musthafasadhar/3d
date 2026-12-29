from PIL import Image,ImageDraw
import random,math
r=random.Random(4);S=1024
a=Image.new('RGB',(S,S),'#ffffff');d=ImageDraw.Draw(a)
for y in range(0,9):
    for x in range(0,9):
        X=x*128+(64 if y%2 else 0);Y=y*128;q=30;d.ellipse([X-q,Y-q,X+q,Y+q],fill='#0050FF')
a.save('p_dots.png')
b=Image.new('RGB',(S,S),'#FFD21F');d=ImageDraw.Draw(b)   # little faces with a sheet mask
for y in range(-1,6):
    for x in range(-1,6):
        X=x*205+(100 if y%2 else 0)+40;Y=y*190+60;q=58;d.ellipse([X-q,Y-q,X+q,Y+q],fill='#ffffff')
        for s in(-1,1):d.ellipse([X+s*21-8,Y-20,X+s*21+8,Y+2],fill='#111')
        d.arc([X-27,Y-14,X+27,Y+32],20,160,fill='#111',width=7)
b.save('p_face.png')
