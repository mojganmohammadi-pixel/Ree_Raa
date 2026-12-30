"""YouTube covers in one look: one strong image, a few big words. Needs film frames fr_*.png and own photos."""
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps,ImageEnhance
import numpy as np,os
W,H=1280,720; CR=(244,236,220); AM=(224,168,90); INK=(38,31,26)
HQ='/mnt/project-files/instagram-antonioni/coffee-cigarettes/hq-photos/%s_HQ.jpg'
F=lambda s,n='italic':ImageFont.truetype(n+'.ttf',s)
def crop(im,cx=.5,cy=.5,fw=1,w=W,h=H):
    im=ImageOps.exif_transpose(im).convert('RGB'); iw,ih=im.size; cw=iw*fw; ch=cw*h/w
    if ch>ih: ch=ih; cw=ch*w/h
    x=min(max(0,cx*iw-cw/2),iw-cw); y=min(max(0,cy*ih-ch/2),ih-ch)
    return im.crop((int(x),int(y),int(x+cw),int(y+ch))).resize((w,h),Image.LANCZOS)
fr=lambda n:Image.open(f'fr_{n}.png')
ph=lambda n:Image.open(f'/mnt/project-files/IMG_{n}.jpeg')
def adj(im,b=1,c=1,bw=0,warm=0):
    im=ImageEnhance.Contrast(ImageEnhance.Brightness(im).enhance(b)).enhance(c)
    if bw:
        g=np.asarray(im.convert('L'))/255.; im=Image.fromarray((np.stack([g**.96*250,g*240,g**1.05*222],2)).clip(0,255).astype('uint8'))
    if warm:
        g=np.asarray(im.convert('L'))/255.; K=[0,.3,.6,.85,1]
        im=Image.fromarray(np.stack([np.interp(g,K,v) for v in((8,92,196,250,255),(6,54,132,206,244),(5,24,62,132,214))],2).astype('uint8'))
    return im
def shade(im,left=0,bottom=0):
    yy,xx=np.mgrid[0:H,0:W]; v=(1-left*np.clip(1-xx/(W*.62),0,1))*(1-bottom*np.clip((yy-H*.4)/(H*.6),0,1))
    return Image.fromarray((np.asarray(im)*v[...,None]).astype('uint8'))
def words(im,lines,x,y,s,part=None,col=CR,lead=.80):
    items=[(x,y+i*s*lead,t,F(s),col) for i,t in enumerate(lines)]
    if part: items.append((1090,20,part,F(190,'normal'),AM))
    if col==CR:
        m=Image.new('L',(W,H)); d=ImageDraw.Draw(m)
        for a,b,t,f,c in items: d.text((a,b),t,font=f,fill=200)
        im=Image.composite(Image.new('RGB',(W,H)),im,m.filter(ImageFilter.GaussianBlur(18)))
    d=ImageDraw.Draw(im)
    for a,b,t,f,c in items:
        d.text((a,b),t,font=f,fill=c)
        r=d.textbbox((a,b),t,font=f)[2]
        if r>W-30: print('WIDE',t,r)
    return im
C={}
C['deleuze-1']=words(adj(crop(fr('d1'),.42,.32,.8),1.35,1.1),['Can cinema','think?'],60,330,200)
C['deleuze-2']=words(adj(crop(fr('d2'),.40,.44,.62),1.35,1.1),['The image','that moves'],60,370,185)
C['deleuze-3']=words(adj(crop(fr('d3'),.32,.40,.62),1.15,1.1),['The','face'],60,190,250)
C['deleuze-4']=words(shade(adj(crop(fr('d4'),.5,.40,.84),1.25,1.12,bw=1),0,.6),['When action','breaks'],60,360,185)
x=np.asarray(adj(crop(fr('d5'),.5,.5,1),1.3,1.1)).copy(); x[:470]=x[60:530]; x[470:]=x[8,8]
C['deleuze-5']=words(Image.fromarray(x),['The crystal of time'],55,480,165)
C['deleuze-6']=words(shade(adj(crop(fr('d6'),.56,.38,.80),1.25,1.15,warm=1),.5,.3),['A reason','to believe'],60,350,190)
C['weight-of-absence']=words(shade(crop(fr('weight'),.5,.42,.95),0,.5),['The weight','of absence'],60,325,190)
C['two-lights']=words(adj(crop(fr('lights'),.53,.55,.42),1.4,1.15),['Two lights'],60,60,230)
C['loneliness']=words(shade(adj(crop(fr('lonely'),.60,.62,.76),.92,1.35,bw=1),0,.15),['Loneliness'],50,150,250,col=INK)
C['rain']=words(adj(crop(fr('rain'),.5,.30,.80),1.2,1.25,bw=1),['Rain'],60,360,330)
C['night-edition']=words(shade(crop(Image.open(HQ%'5761'),.5,.55,.95),.35,.45),['Ten reels,','in the dark'],60,355,185)
strip=Image.new('RGB',(W,H),(232,222,202)); d=ImageDraw.Draw(strip); d.rectangle((0,40,W,400),fill=(24,20,17))
for x in range(8,W,44): d.rounded_rectangle((x,52,x+22,70),4,fill=(232,222,202)); d.rounded_rectangle((x,370,x+22,388),4,fill=(232,222,202))
for i,(n,a) in enumerate((('0168',(.45,.28,.8)),('0121',(.62,.41,.7)),('0160',(.5,.35,1)))):
    strip.paste(adj(crop(ph(n),*a,w=412,h=276),2.0 if n=='0121' else 1.15,1.05,bw=(n!='0121'),warm=(n=='0121')),(10+i*424,82))
C['volume-1']=words(strip,['Ten small essays'],50,440,190,col=INK)
C['on-looking']=words(shade(adj(crop(Image.open(HQ%'5758'),.5,.62,1),.95,1.05,bw=1),.35,.45),['On','looking'],60,215,240)
p=adj(crop(ph('0160'),.5,.4,.9,560,560),1.2,1.1,bw=1); m=Image.new('L',(560,560)); ImageDraw.Draw(m).ellipse((4,4,556,556),fill=255)
e=Image.new('RGB',(W,H),(13,12,11)); e.paste(p,(690,80),m.filter(ImageFilter.GaussianBlur(1.2)))
C['eleven-questions']=words(e,['Eleven','questions'],50,200,185)
C['sautet']=words(shade(adj(crop(Image.open(HQ%'5757'),.5,.62,1),1.05,1.1,warm=1),0,.35),['Claude Sautet'],50,20,215)
if os.path.exists('th1.jpg'): C['school-1']=Image.open('th1.jpg').convert('RGB').resize((W,H))
os.makedirs('out',exist_ok=True)
for n,i in C.items(): i.save(f'out/{n}.jpg',quality=88)
def board(names,fn,cols=2,w=620):
    h=w*9//16; g=16; rows=-(-len(names)//cols); S=Image.new('RGB',(cols*(w+g)+g,rows*(h+g)+g),(13,12,11))
    for k,n in enumerate(names): S.paste(C[n].resize((w,h),Image.LANCZOS),(g+k%cols*(w+g),g+k//cols*(h+g)))
    S.save(fn,quality=88)
D=[f'deleuze-{i}' for i in range(1,7)]; O=[n for n in C if n not in D]
board(D,'out/board_deleuze.jpg'); board(O,'out/board_films.jpg'); board(D+O,'small.jpg',8,168); board(D+O,'out/board_all.jpg',4,400)
