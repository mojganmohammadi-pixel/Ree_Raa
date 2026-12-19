from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance, ImageFilter
import numpy as np, sys
F='/tmp/ra/fonts/'
def serif(sz,w=400,it=False):
    f=ImageFont.truetype(F+('CormorantGaramond-Italic%5Bwght%5D.ttf' if it else 'CormorantGaramond%5Bwght%5D.ttf'),sz)
    f.set_variation_by_axes([w]);return f
def sans(sz,w='ExtraLight'): return ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf',sz)
PAPER=(236,230,218); INK=(28,26,24); MUTE=(120,112,100)
rng=np.random.default_rng(7)
def grade(im,look):
    im=ImageOps.exif_transpose(im).convert("RGB")
    g0=np.asarray(im.convert("L"));r=np.where(g0.mean(1)>14)[0];c=np.where(g0.mean(0)>14)[0]
    if len(r) and len(c): im=im.crop((c[0],r[0],c[-1]+1,r[-1]+1))
    a=np.asarray(im).astype(np.float32)/255
    if look in('bw','sepia'):
        g=a@[0.3,0.59,0.11]; g=np.clip((g-0.5)*1.12+0.5,0,1); g=0.07+g**0.85*0.9
        if look=='bw': a=np.stack([g*1.0,g*0.995,g*0.985],-1)
        else: a=np.stack([g*1.04+0.02,g*0.97+0.01,g*0.84],-1)
    else:
        g=a@[0.3,0.59,0.11]; a=g[...,None]+(a-g[...,None])*0.72; a=0.05+a*0.9
    h,w=g.shape; n=rng.normal(0,0.035,(h,w))[...,None]
    n=np.asarray(Image.fromarray(((n+0.5)*255).clip(0,255).astype(np.uint8)[...,0]).filter(ImageFilter.GaussianBlur(0.6))).astype(np.float32)/255-0.5
    a=np.clip(a+n[...,None]*0.9,0,1)
    yy,xx=np.mgrid[0:h,0:w]; v=1-0.28*(((xx/w-0.5)**2+(yy/h-0.5)**2)*2)
    return Image.fromarray((np.clip(a*v[...,None],0,1)*255).astype(np.uint8))
def fit(im,W,H,fx=0.5,fy=0.5):
    r=max(W/im.width,H/im.height); im=im.resize((round(im.width*r),round(im.height*r)),Image.LANCZOS)
    x=int((im.width-W)*fx); y=int((im.height-H)*fy); return im.crop((x,y,x+W,y+H))
def tracked(d,xy,t,f,fill,tr=4,anchor='l'):
    x,y=xy; tw=sum(d.textlength(c,font=f)+tr for c in t)-tr
    if anchor=='r': x-=tw
    if anchor=='m': x-=tw/2
    for c in t: d.text((x,y),c,font=f,fill=fill); x+=d.textlength(c,font=f)+tr
def post(n,src,look,world,coord,title,lines,out,fx=.5,fy=.5,sound=False):
    W,H=1080,1350; c=Image.new('RGB',(W,H),PAPER); d=ImageDraw.Draw(c)
    M=84
    tracked(d,(M,70),f'FIELD NOTES {n:03d}',sans(20,'Light'),INK,5)
    tracked(d,(W-M,70),f'{world}',sans(20,'ExtraLight'),MUTE,5,'r')
    ph=grade(Image.open(src),look); ph=fit(ph,W-2*M,700,fx,fy); c.paste(ph,(M,122))
    d=ImageDraw.Draw(c)
    tracked(d,(M,840),f'COORDINATE · {coord}',sans(17,'ExtraLight'),MUTE,4)
    d.text((M,872),title,font=serif(60,500,True),fill=INK)
    y=968
    for ln in lines: d.text((M,y),ln,font=serif(36,400),fill=INK); y+=48
    d.line((M,H-112,W-M,H-112),fill=(190,182,170),width=1)
    tracked(d,(M,H-90),'IMAGE · TEXT'+(' · SOUND' if sound else ''),sans(17,'ExtraLight'),MUTE,5)
    tracked(d,(W-M,H-90),f'RIRAART / {n:03d}',sans(17,'Light'),INK,5,'r')
    c.save(out,quality=90)
if __name__=='__main__':
    import json; P=json.load(open(sys.argv[1]))
    for p in P: post(**p)
