"""A School of Looking: lesson Reel generator.  python3 school.py 1|2|3 out.mp4 [still seconds ...]"""
import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps
P='/mnt/project-files/'; A=P+'instagram-antonioni/'
W,H,FPS=1080,1920,30
X0,Y0,FW,FH=60,480,960,750
PAPER,INK,GREY,RED=(236,230,218),(28,26,24),(122,114,104),(178,40,34)
def serif(s,w=500,it=False):
    f=ImageFont.truetype('/tmp/s/f/CormorantGaramond'+('-Italic' if it else '')+'.ttf',s); f.set_variation_by_axes([w]); return f
def sans(s,n='Medium'): return ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{n}.otf',s)
def tracked(d,y,t,fo,fill,tr=.2,x=None):
    w=sum(d.textlength(c,font=fo) for c in t)+tr*fo.size*(len(t)-1)
    x=(W-w)/2 if x is None else x
    for c in t: d.text((x,y),c,font=fo,fill=fill); x+=d.textlength(c,font=fo)+tr*fo.size
def center(d,y,t,fo,fill): d.text(((W-d.textlength(t,font=fo))/2,y),t,font=fo,fill=fill)
def ease(u): u=min(1,max(0,u)); return u*u*(3-2*u)
def load(n): return ImageOps.exif_transpose(Image.open(f'{P}IMG_{n}.jpeg')).convert('RGB')
def paper():
    r=np.random.default_rng(3); n=r.normal(0,2.2,(H,W,1)); return Image.fromarray(np.clip(np.array(PAPER)+n,0,255).astype(np.uint8))
PG=paper()
def page(num,title):
    im=PG.copy(); d=ImageDraw.Draw(im)
    tracked(d,250,f'A SCHOOL OF LOOKING  ·  LESSON {num:02d}',sans(24),RED)
    center(d,310,title,serif(88,600),INK)
    tracked(d,1545,'silence.in.frames',sans(22,'Regular'),GREY,.15)
    return im
def words(im,lines,al,y=1285,size=66):
    """text lines faded over the page; al 0..1"""
    if al<=0: return
    m=Image.new('L',(W,260),0); d=ImageDraw.Draw(m)
    for i,l in enumerate(lines): center(d,i*82,l,serif(size,600),255)
    if al<1: m=m.point(lambda v:int(v*al))
    im.paste(Image.new('RGB',m.size,INK),(0,y),m)
def beat(t,cues):
    """cues: (start,end,lines) -> lines, alpha; the first cue is visible at frame 0"""
    for i,(a,b,l) in enumerate(cues):
        if a<=t<b: return l,min(1 if i==0 else (t-a)/.35,(b-t)/.3,1)
    return [],0
def exercise(lines,t,after='Save this lesson. Try it today.'):
    im=PG.copy(); d=ImageDraw.Draw(im)
    tracked(d,430,"TODAY'S EXERCISE",sans(28),RED)
    for i,l in enumerate(lines):
        if t>.3+i*.8:
            y=560+i*215; d.ellipse([110,y+8,166,y+64],outline=INK,width=3)
            n=sans(28); s=str(i+1); d.text((138-d.textlength(s,font=n)/2,y+18),s,font=n,fill=INK)
            for j,p in enumerate(l.split('\n')): d.text((205,y-10+j*68),p,font=serif(68,600),fill=INK)
    if t>.6+len(lines)*.8:
        center(d,1290,after,serif(56,500,True),RED)
        tracked(d,1545,'silence.in.frames',sans(22,'Regular'),GREY,.15)
    return im

def lesson1():
    ph=load('0177'); ph=ph.point([min(255,int(255*(i/255)**.62*1.15)) for i in range(256)]*3)
    tight=(1850,1390,2874,2190); wide=(960,0,3686,2130)
    base=page(1,'How to photograph silence'); END=20.0
    cues=[(0,3.4,['Why do some photos','feel silent?']),(3.4,6.8,['Too close.','Everything is talking.']),
          (6.8,11,['Step back.','Give the frame to the sky.']),(11,15.2,['Two parts empty.','One part world.']),(15.2,20,['Then keep one small thing','for the eye to rest on.'])]
    def fr(t):
        if t>=END: return exercise(['Find sky, a wall or water.','Fill two thirds of the\nframe with it.','Keep one small thing.\nTake the photo.'],t-END)
        im=base.copy()
        u=1 if t<3.4 else (0 if t<6.8 else ease((t-6.8)/3.2))
        b=[a+(c-a)*u for a,c in zip(tight,wide)]
        im.paste(ph.resize((FW,FH),Image.BILINEAR if 0<u<1 else Image.LANCZOS,box=b,reducing_gap=2),(X0,Y0))
        if 11<=t<15.2:
            al=min(1,(t-11)/.5,(15.2-t)/.3); ov=Image.new('L',(FW,FH),0); d=ImageDraw.Draw(ov); h=FH*2//3
            d.line([(0,h),(FW,h)],fill=255,width=4)
            for y,s in((h//2-60,'2/3'),(h+50,'1/3')): d.text((56,y),s,font=sans(76,'Light'),fill=255)
            ov=ov.point(lambda v:int(v*al)); im.paste(Image.new('RGB',ov.size,(250,246,238)),(X0,Y0),ov)
        if t>=15.2:
            k=ease((t-15.4)/.9); px,py=X0+(1885-wide[0])/2726*FW,Y0+1290/2130*FH; r=112
            if k>0: ImageDraw.Draw(im).arc([px-r,py-r,px+r,py+r],-90,-90+360*k,fill=(214,62,52),width=5)
        words(im,*beat(t,cues)); return im
    return fr,26.0,'The Silent Verses.mp3',30

def lesson2():
    ph=load('0175'); w=2929*FW/FH; src=np.asarray(ph.resize((FW,FH),Image.LANCZOS,box=((4032-w)/2,0,(4032+w)/2,2929))).astype(np.float32)/255
    lum=(src@np.array([.299,.587,.114],np.float32))[...,None]
    def grade(p):
        wa,sa,br=[v/100 for v in p]; x=lum+(src-lum)*(1+sa*1.25 if sa<0 else 1+sa)
        x=np.clip(x*np.array([1+.42*wa,1+.10*wa,1-.42*wa],np.float32),0,1)**(2**(-br*1.7)); return Image.fromarray((x*255).astype(np.uint8))
    M=[((0,0,0),''),((-60,-40,-30),'Lonely'),((40,-70,20),'Memory'),((60,40,45),'Hope')]
    T=[0,3.6,9,14.4]; END=22.6; still=[grade(m[0]) for m in M]
    base=page(2,'One photo, three moods')
    def fr(t):
        if t>=END: return exercise(['Choose one quiet photo.','Edit it three times:\ncold, faded, warm.','Give each one\na one-word title.'],t-END)
        im=base.copy()
        if t>=19.6:
            for i in(1,2,3):
                if t>19.6+(i-1)*.45:
                    h=236; c=still[i].crop((0,130,FW,130+int(FW*h/690))).resize((690,h),Image.LANCZOS); y=480+(i-1)*(h+22); im.paste(c,(60,y))
                    dd=ImageDraw.Draw(im)
                    for j,wd in enumerate(M[i][1].split()): dd.text((780,y+(h/2-40)+(j-(len(M[i][1].split())-1)/2)*60),wd,font=serif(62,600,True),fill=INK)
            words(im,['Same place. Same minute.','Colour changed the story.'],min(1,(t-19.6)/.4,(END-t)/.3)); return im
        i=max(k for k in range(4) if t>=T[k]); u=ease((t-T[i])/1.6) if i else 1
        p=[a+(b-a)*u for a,b in zip(M[max(0,i-1)][0],M[i][0])]
        im.paste(still[i] if u==1 else grade(p),(X0,Y0))
        if i==0: words(im,['Can one photo','tell three stories?'],min(1,(3.6-t)/.3)); return im
        d=ImageDraw.Draw(im); a=u
        fo=serif(84,600,True); d.text((60,1265),M[i][1],font=fo,fill=INK if u>.35 else PAPER)
        for k,(n,v) in enumerate(zip(('Warmth','Saturation','Brightness'),p)):
            y=1392+k*50; d.text((60,y-17),n,font=sans(29),fill=INK); d.line([(290,y),(890,y)],fill=(190,182,168),width=3)
            cx=590; x=cx+v*3; d.line([(cx,y-9),(cx,y+9)],fill=GREY,width=2); d.line([(cx,y),(x,y)],fill=RED,width=5); d.ellipse([x-12,y-12,x+12,y+12],fill=RED)
            s=f'{v:+.0f}'.replace('-','\u2212') if round(v) else '0'; d.text((1020-d.textlength(s,font=sans(29)),y-17),s,font=sans(29),fill=INK)
        return im
    return fr,28.6,'Lumiere dans la penombre.mp3',20

def lesson3():
    END=24.0; ss=58
    raw=subprocess.run(['ffmpeg','-v','error','-ss',str(ss),'-t',str(END),'-i',A+'rain-road/Rain_film_Rain-Until-Morning.mp4','-an','-vf',f'crop=1382:1080,scale={FW}:{FH},fps={FPS}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    v=np.frombuffer(raw,np.uint8).reshape(-1,FH,FW,3); base=page(3,'How to watch a slow film')
    cues=[(0,3.6,['Nothing is happening.','Or is it?']),(3.6,8.4,['1.  Stop waiting','for the story.']),(8.4,13.2,['2.  Look at the edges,','not the centre.']),
          (13.2,18.6,['3.  Choose one drop.','Stay with it.']),(18.6,24,['4.  Ask what changed:','the image, or you?'])]
    def fr(t):
        if t>=END: return exercise(['Sit at a window\nfor three minutes.','No phone. No music.','Write down one thing\nyou did not see at first.'],t-END)
        im=base.copy(); f=Image.fromarray(v[min(len(v)-1,int(t*FPS))])
        if 8.4<=t<13.2:
            k=min(ease((t-8.4)/.8),ease((13.2-t)/.5)); m=Image.new('L',(FW,FH),0); ImageDraw.Draw(m).rectangle([190,150,FW-190,FH-150],fill=int(215*k)); f=f.copy(); f.paste(Image.new('RGB',(FW,FH),(16,15,14)),(0,0),m)
        im.paste(f,(X0,Y0))
        # the shot's own clock: one uncut take
        d=ImageDraw.Draw(im); d.line([(X0,Y0+FH+14),(X0+FW,Y0+FH+14)],fill=(200,192,178),width=3); d.line([(X0,Y0+FH+14),(X0+FW*t/END,Y0+FH+14)],fill=RED,width=4)
        words(im,*beat(t,cues),y=1290); return im
    return fr,30.0,'Rain Until Morning.mp3',30

fr,DUR,song,ss=(lesson1,lesson2,lesson3)[int(sys.argv[1])-1]()
if len(sys.argv)>3:
    ims=[fr(float(t)).resize((432,768),Image.LANCZOS) for t in sys.argv[3:]]
    S=Image.new('RGB',(442*len(ims),768),'white'); [S.paste(i,(442*k,0)) for k,i in enumerate(ims)]; S.save(sys.argv[2]); sys.exit()
e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-ss',str(ss),'-t',str(DUR),'-i',A+'songs/'+song,
 '-af',f'afade=t=in:d=0.4,afade=t=out:st={DUR-2.5}:d=2.5,loudnorm=I=-16:TP=-1.5','-ar','48000','-c:v','libx264','-crf','20','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart','-c:a','aac','-b:a','160k','-t',str(DUR),sys.argv[2]],stdin=subprocess.PIPE)
for k in range(int(DUR*FPS)): e.stdin.write(fr(k/FPS).tobytes())
e.stdin.close(); sys.exit(e.wait())
