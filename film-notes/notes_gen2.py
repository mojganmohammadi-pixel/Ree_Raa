import numpy as np, subprocess, json, sys
C=json.load(open(sys.argv[1]))
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
W,H,FPS=1080,1920,30
SER='/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf'
IN='/usr/share/fonts/opentype/inter/'
def f(n,s): return ImageFont.truetype(n,s)
INK=(34,30,28); RED=(178,40,34); AMB=(214,150,62)
rng=np.random.default_rng(7)
def tw(d,t,fo,tr): return sum(d.textlength(c,font=fo) for c in t)+tr*fo.size*(len(t)-1)
def tracked(d,y,t,fo,fill,tr=0.3):
    x=(W-tw(d,t,fo,tr))/2
    for c in t: d.text((x,y),c,font=fo,fill=fill); x+=d.textlength(c,font=fo)+tr*fo.size
# paper
p=rng.normal(0,1,(H//4,W//4)); p=np.asarray(Image.fromarray(((p-p.min())/(p.max()-p.min())*255).astype(np.uint8)).resize((W,H),Image.BICUBIC)).astype(np.float32)/255
fib=Image.new('L',(W,H),0); d=ImageDraw.Draw(fib)
for _ in range(900):
    x,y=rng.uniform(0,W),rng.uniform(0,H); a=rng.uniform(0,np.pi); l=rng.uniform(15,70)
    d.line([(x,y),(x+l*np.cos(a),y+l*np.sin(a))],fill=int(rng.uniform(20,60)),width=1)
fib=np.asarray(fib.filter(ImageFilter.GaussianBlur(0.8))).astype(np.float32)/255
paper=np.stack([238-10*p-25*fib,231-10*p-25*fib,217-12*p-28*fib],2)
yy,xx=np.ogrid[:H,:W]; dist=np.sqrt(((xx-W/2)/(W/2))**2+((yy-H/2)/(H/2))**2)
paper=(paper*(1-0.18*np.clip(dist-0.5,0,1)**1.4)[...,None]).astype(np.float32)
# images
def ld(fn,box=None):
    im=Image.open('/tmp/gd/'+fn).convert('RGB')
    if box: im=im.crop(box)
    return im
def L(n,box=None):
    im=Image.open(f'/tmp/cv/{n}.jpg').convert('RGB')
    return im.crop(box) if box else im
def S(n,box=None):
    im=Image.open(f'/tmp/nb/{n}.jpg').convert('RGB')
    return im.crop(box) if box else im
def SRC(spec):
    if spec[0]=='img':
        im=Image.open(spec[1]).convert('RGB')
        return im.crop(tuple(spec[2])) if len(spec)>2 and spec[2] else im
    _,fn,st,du=spec[:4]; cw=spec[4] if len(spec)>4 else None
    vf=(f'crop={cw},' if cw else '')+'scale=960:560:force_original_aspect_ratio=increase,crop=960:560,fps=30'
    raw=subprocess.run(['ffmpeg','-v','error','-ss',str(st),'-t',str(du),'-i',fn,'-vf',vf,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(-1,560,960,3)
IM={k:SRC(v) for k,v in C['IM'].items()}
VY=690; FH=560  # frame area height inside strip
BAND=84
def strip_base():
    im=Image.fromarray(paper.astype(np.uint8)); d=ImageDraw.Draw(im)
    tracked(d,300,C.get('label','NOTES ON CINEMA  ·  '+C['num']),f(IN+'Inter-ExtraLight.otf',27),INK,0.34)
    t=C['title']; fo=f(SER,124); d.text(((W-d.textlength(t,font=fo))/2,360),t,font=fo,fill=INK)
    tracked(d,520,C['sub'],f(IN+'Inter-ExtraLight.otf',28),INK,0.3)
    y0,y1=VY-BAND,VY+FH+BAND
    d.rectangle([0,y0,W,y1],fill=(24,20,17))
    for yy0 in (y0+18,y1-48):
        x=14
        while x<W: d.rounded_rectangle([x,yy0,x+30,yy0+30],radius=5,fill=(236,229,214)); x+=56
    ef=f(IN+'Inter-Medium.otf',15)
    for i,xx in enumerate(range(40,W,250)):
        d.text((xx,y0+56),C.get('striplabel','SILENCE IN FRAMES  '+C['num']),font=ef,fill=AMB)
        d.text((xx+60,VY+FH+10),C.get('stripnum',C['num'])+('A' if i%2 else ''),font=ef,fill=AMB)
    tracked(d,y1+34,C['credit'],f(IN+'Inter-ExtraLight.otf',17),(90,84,78),0.16)
    tracked(d,1730,'silence.in.frames',f(IN+'Inter-ExtraLight.otf',25),(120,112,104),0.25)
    d.ellipse([W/2-9,1680,W/2+9,1698],fill=RED)
    return np.asarray(im).astype(np.float32)
BASE=strip_base()
def fit(im,w,h,z,u):
    iw,ih=im.size; s=max(w/iw,h/ih)*z; cw,ch=w/s,h/s
    cx=iw/2+(u-0.5)*0.04*iw; cy=ih/2
    cx=min(max(cx,cw/2),iw-cw/2); cy=min(max(cy,ch/2),ih-ch/2)
    box=(max(0,cx-cw/2),max(0,cy-ch/2),min(iw,cx+cw/2),min(ih,cy+ch/2))
    return np.asarray(im.resize((w,h),Image.LANCZOS,box=box)).astype(np.float32)
def text_layer(lines,size=60,lh=78,y=1415):
    im=Image.new('L',(W,H),0); red=Image.new('L',(W,H),0)
    d=ImageDraw.Draw(im); dr=ImageDraw.Draw(red)
    fs=f(SER,size); fa=f(IN+'Inter-ExtraBold.otf',int(size*0.9))
    for line in lines:
        toks=line.split('|')  # segments alternate normal|AND|normal
        widths=[(d.textlength(t,font=fa if t=='AND' else fs)) for t in toks]
        x=(W-sum(widths))/2
        for t,wd in zip(toks,widths):
            if t=='AND': dr.text((x,y+size*0.12),t,font=fa,fill=255)
            else: d.text((x,y),t,font=fs,fill=255)
            x+=wd
        y+=lh
    return (np.asarray(im).astype(np.float32)/255)[...,None],(np.asarray(red).astype(np.float32)/255)[...,None]
CARDS=[tuple(c) for c in C['cards']]
TLS=[]
for c in CARDS:
    TLS.append(text_layer(c[3]))
INKA=np.array(INK,np.float32); REDA=np.array(RED,np.float32)
END=C.get('END',7.0); CLIP=sum(c[0] for c in CARDS); TOTAL=CLIP+END
def endlayer():
    return text_layer(C['end'],size=66,lh=90,y=720)
ENDL=endlayer()
def endsmall():
    im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im); tracked(d,1130,C['endname'],f(IN+'Inter-ExtraLight.otf',26),255,0.3); return (np.asarray(im).astype(np.float32)/255)[...,None]
ENDS=endsmall()
def G(k,w,h,z,u,dur):
    v=IM[k]
    if isinstance(v,np.ndarray):
        fr=v[min(len(v)-1,int(u*dur*30))].astype(np.float32)
        if w!=960: x0=(960-w)//2; fr=fr[:,x0:x0+w]
        return fr
    return fit(v,w,h,z,u)
def card_frame(i,u):
    dur,a,b,_=CARDS[i]; z=1.0+0.05*u
    reg=np.zeros((FH,960,3),np.float32)+np.array([24,20,17],np.float32)
    if b is None:
        reg[:]=G(a,960,FH,z,u,dur)
    else:
        w2=(960-24)//2
        reg[:,:w2]=G(a,w2,FH,z,u,dur); reg[:,960-w2:]=G(b,w2,FH,z,1-u,dur)
    return reg
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
  '-ss',str(C.get('ss',0)),'-i',C['song'],'-filter_complex',f'[1:a]atrim=0:{TOTAL},asetpts=PTS-STARTPTS,afade=t=in:d=0.3,afade=t=out:st={TOTAL-3}:d=3[a]',
  '-map','0:v','-map','[a]','-c:v','libx264','-crf','23','-preset','slow','-pix_fmt','yuv420p','-movflags','+faststart','-c:a','aac','-b:a','160k','-shortest',C['out']],stdin=subprocess.PIPE)
starts=np.cumsum([0]+[c[0] for c in CARDS])
N=int(TOTAL*FPS)
for k in range(N):
    t=k/FPS; fr=BASE.copy()
    if t<CLIP:
        i=int(np.searchsorted(starts,t,side='right')-1); dur=CARDS[i][0]; tt=t-starts[i]
        reg=card_frame(i,tt/dur)
        if tt<0.35 and i>0: m=tt/0.35; reg=reg*m+card_frame(i-1,1.0)*(1-m)
        if t>CLIP-0.8: reg=reg*max(0,(CLIP-t)/0.8)+np.array([24,20,17],np.float32)*(1-max(0,(CLIP-t)/0.8))
        fr[VY:VY+FH,60:1020]=reg
        L,R=TLS[i]; al=min(1,tt/0.45)*min(1,(dur-tt)/0.35)
        if i==0: al=min(1,(dur-tt)/0.35)
        fr=fr*(1-L*al*0.92)+INKA*L*al*0.92
        fr=fr*(1-R*al)+REDA*R*al
    else:
        u=t-CLIP; al=min(1,u/0.9)*min(1,(END-u)/1.2)
        fr=paper.copy(); L,R=ENDL
        fr=fr*(1-L*al*0.92)+INKA*L*al*0.92; fr=fr*(1-R*al)+REDA*R*al
        fr=fr*(1-ENDS*al*0.7)+INKA*ENDS*al*0.7
        if u>END-1.2: fr=fr*max(0.0,(END-u)/1.2)**0.6
    fr=fr+rng.normal(0,3.0,(H,W,1)).astype(np.float32)
    enc.stdin.write(np.clip(fr,0,255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait()
