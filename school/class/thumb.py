import sys
from PIL import Image,ImageDraw,ImageFont,ImageOps
def F(s,it=False):
    f=ImageFont.truetype('/tmp/s/f/CormorantGaramond'+('-Italic' if it else '')+'.ttf',s); f.set_variation_by_axes([600]); return f
P='/mnt/project-files/IMG_%s.jpeg'
for n,(im,lines) in enumerate([(Image.open(P%'0177').convert('RGB').point([min(255,int(255*(i/255)**.62*1.15)) for i in range(256)]*3),['How to','photograph','silence']),(Image.open(P%'0175').convert('RGB'),['One photo,','three moods']),(Image.open('rain/01000.jpg').convert('RGB'),['How to watch','a slow film'])],1):
    im=ImageOps.fit(im,(1280,720),Image.LANCZOS,centering=(.5,.25 if n==1 else .5)); g=Image.new('L',(1280,1)); g.putdata([int(max(0,190-x*.22)) for x in range(1280)]); im.paste(Image.new('RGB',im.size,(12,12,14)),(0,0),g.resize(im.size)); d=ImageDraw.Draw(im)
    y=90; d.text((70,y),f'A School of Looking, lesson {n}',font=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Medium.otf',34),fill=(250,246,238)); y=170
    for l in lines: d.text((64,y),l,font=F(150),fill=(250,246,238)); y+=140
    im.save(f'thumb{n}.jpg',quality=90)
S=Image.new('RGB',(1290,240)); [S.paste(Image.open(f'thumb{i+1}.jpg').resize((427,240)),(i*431,0)) for i in range(3)]; S.save('th.jpg')
