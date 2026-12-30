from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps,ImageEnhance
from fontTools.ttLib import TTFont
import numpy as np
for s in('italic','normal'):
    f=TTFont(f'font/package/files/cormorant-garamond-latin-700-{s}.woff'); f.flavor=None; f.save(f'{s}.ttf')
W,H=1280,720; CR=(244,236,220)
F=lambda n,s:ImageFont.truetype(n+'.ttf',s)
def src(n,cx,cy,fw):
    im=ImageOps.exif_transpose(Image.open(f'/mnt/project-files/IMG_{n}.jpeg')).convert('RGB'); w,h=im.size
    cw=w*fw; ch=cw*9/16; x=min(max(0,cx*w-cw/2),w-cw); y=min(max(0,cy*h-ch/2),h-ch)
    return im.crop((int(x),int(y),int(x+cw),int(y+ch))).resize((W,H),Image.LANCZOS)
def text(im,items):
    sh=Image.new('L',(W,H)); d=ImageDraw.Draw(sh)
    for x,y,t,f,c in items: d.text((x,y),t,font=f,fill=190)
    im=Image.composite(Image.new('RGB',(W,H)),im,sh.filter(ImageFilter.GaussianBlur(16)))
    d=ImageDraw.Draw(im)
    for x,y,t,f,c in items: d.text((x,y),t,font=f,fill=c)
    return im
a=src('0121',.5,.40,1)
x=np.asarray(a.filter(ImageFilter.GaussianBlur(.7))).astype(float)/255
l=x@np.array([.5,.45,.05]); l=np.asarray(Image.fromarray((l*255).astype('float32')).filter(ImageFilter.GaussianBlur(1.6)))/255*(l<.12)+l*(l>=.12); l=np.clip(l/np.percentile(l,99.7),0,1)**.8
K=np.array([[0,8,5,4],[.25,92,30,14],[.5,196,84,28],[.75,240,146,58],[.92,255,206,128],[1,255,244,214]])
a=Image.fromarray(np.stack([np.interp(l,K[:,0],K[:,i]) for i in(1,2,3)],2).astype('uint8'))
yy,xx=np.mgrid[0:H,0:W]; v=1-.30*np.clip(1-yy/360,0,1)*np.clip(1.2-xx/W,0,1)-.55*np.clip((yy-430)/290,0,1)
a=Image.fromarray((np.asarray(a)*v[...,None]).astype('uint8'))
a=text(a,[(60,40,'Moods',F('italic',270),CR)])
b=Image.open('f_60big.png').convert('RGB').crop((70,30,1846,1029)).resize((W,H),Image.LANCZOS)
b=ImageEnhance.Contrast(b).enhance(1.25)
g=np.linspace(1,.55,H)[:,None,None]
b=Image.fromarray((np.asarray(b)*g).astype('uint8'))
b=text(b,[(60,300,'Rain,',F('italic',190),CR),(60,455,'without asking',F('italic',170),CR)])
c=Image.open('f_lake.png').convert('RGB').resize((W,H),Image.LANCZOS)
c=ImageEnhance.Contrast(ImageEnhance.Brightness(c).enhance(1.25)).enhance(1.2)
c=text(c,[(60,400,'A mood',F('italic',170),CR),(60,540,'arrives',F('italic',170),CR)])
for n,i in zip('abc',(a,b,c)): i.save(f'cover_{n}.jpg',quality=93)
S=Image.new('RGB',(1920,1260),(15,15,15))
for k,i in enumerate((a,b,c)): S.paste(i.resize((950,534)),(k%2*970,k//2*560)); S.paste(i.resize((168,94)),(980+k*190,700))
S.save('v.jpg')
