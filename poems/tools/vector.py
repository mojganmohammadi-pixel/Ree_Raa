import sys,subprocess,math;sys.path.insert(0,'/tmp/god');from g import *
U='/mnt/user-data/uploads/'
ROAD=U+'b932d218-IMG_5850.jpeg';CAFE=U+'36741222-IMG_5844.jpeg';STREET=U+'52873790-IMG_5843.jpeg'
W,H,FPS=1080,1920,24
np.random.seed(7)
def load(f):
    im=ImageOps.exif_transpose(Image.open(f)).convert('RGB')
    # gentle darken + slight desaturation to keep the quiet look, keep painted colour
    a=np.asarray(im).astype(np.float32)/255;l=a.mean(-1,keepdims=True)
    a=(a*0.8+l*0.2)*0.92
    return Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8))
def pan(f,x0,x1,cy=.5,z0=1.0,z1=1.06,title=None,sub=None):
    im=load(f);w,h=im.size
    def fr(k):
        k=k*k*(3-2*k)
        z=z0+(z1-z0)*k;th=h/z;tw=th*W/H
        if tw>w:tw=w;th=tw*H/W
        cx=x0+(x1-x0)*k;x=(w-tw)*cx;y=(h-th)*cy
        o=im.resize((W,H),Image.LANCZOS,box=(x,y,x+tw,y+th))
        if title or sub:
            d=ImageDraw.Draw(o);yy=H-620
            for t,c,s in (title or []):
                f=font(s);bb=d.textbbox((0,0),t,font=f);d.text(((W-bb[2]+bb[0])//2-bb[0],yy),t,font=f,fill=c);yy+=int(s*1.12)
            if sub:
                f=font(58,F);bb=d.textbbox((0,0),sub,font=f)
                d.rectangle((0,H-330,W,H-200),fill=(0,0,0))
                d.text(((W-bb[2])//2,H-300),sub,font=f,fill=WHITE)
        return o
    return fr
still=lambda im:(lambda k:im)
C=lambda lines,bg=BLACK,s=120:still(card(W,H,lines,bg,s))
def arrowhead(d,x0,y0,x1,y1,col,w,L):
    a=math.atan2(y1-y0,x1-x0)
    p=[(x1,y1),(x1-L*math.cos(a-.42),y1-L*math.sin(a-.42)),(x1-L*math.cos(a+.42),y1-L*math.sin(a+.42))]
    d.polygon(p,fill=col)
def vec(top=None,bottom=None,width=10,col=WHITE,center=True,dot='point',grow=None,bg=BLACK,head=60,length=380):
    """a vector pointing inward to a dashed, empty centre"""
    def fr(k):
        c=Image.new('RGB',(W,H),bg);d=ImageDraw.Draw(c)
        cx,cy=W//2,H//2
        if center:
            r=150
            for i in range(0,360,12):
                a=math.radians(i);b=math.radians(i+6)
                d.arc((cx-r,cy-r,cx+r,cy+r),i,i+6,fill=(110,110,110),width=4)
        ww=width if grow is None else int(grow[0]+(grow[1]-grow[0])*k)
        x0,y0=cx-length*0.9,cy+length*0.75
        x1,y1=cx-150*0.78,cy+150*0.62
        if dot=='point':
            d.ellipse((cx-16,cy-16,cx+16,cy+16),fill=RED)
        else:
            d.line((x0,y0,x1,y1),fill=col,width=ww)
            arrowhead(d,x0,y0,x1,y1,col,ww,head+ww*2)
            d.ellipse((x0-14,y0-14,x0+14,y0+14),fill=col)
        g=font(90)
        for txt,yy,cl in((top,330,YEL),(bottom,H-430,WHITE)):
            if txt:
                bb=d.textbbox((0,0),txt,font=g);d.text(((W-bb[2])//2,yy),txt,font=g,fill=cl)
        return c
    return fr
def strike(t,size=120,col=WHITE):
    c=card(W,H,[(t,col)],BLACK,size);d=ImageDraw.Draw(c);f=font(size)
    tw=d.textlength(t,font=f);d.rectangle((W/2-tw/2-20,H/2-6,W/2+tw/2+20,H/2+12),fill=RED);return c
def body():
    """a body (vertical bar) with arrows outward to the world"""
    c=Image.new('RGB',(W,H),BLACK);d=ImageDraw.Draw(c);cx,cy=W//2,H//2
    d.rectangle((cx-14,cy-170,cx+14,cy+170),fill=WHITE)
    for a in range(0,360,45):
        r=math.radians(a);x0,y0=cx+200*math.cos(r),cy+200*math.sin(r);x1,y1=cx+380*math.cos(r),cy+380*math.sin(r)
        d.line((x0,y0,x1,y1),fill=YEL,width=8);arrowhead(d,x0,y0,x1,y1,YEL,8,50)
    g=font(90)
    for txt,yy,cl in(('A BODY',330,WHITE),('TURNED TOWARD THE WORLD.',H-430,YEL)):
        f=g if len(txt)<12 else font(70);bb=d.textbbox((0,0),txt,font=f);d.text(((W-bb[2])//2,yy),txt,font=f,fill=cl)
    return still(c)

seq=[
 (pan(ROAD,.5,.5,.5,1.0,1.10,title=[('THE MATHEMATICS OF BEING',(210,210,210),46),('IV.',YEL,100),('THE VECTOR',WHITE,100),('OF LONELINESS',WHITE,100)]),3.4,0),
 (vec(None,'NOT A POINT.',dot='point'),2.0,1),
 (C([('LONELINESS',WHITE),('IS A',WHITE),('DIRECTION.',YEL)],BLUE,125),2.2,1),
 (vec('A VECTOR','POINTING INWARD.',dot='vec'),2.4,1),
 (C([('IT NEVER',WHITE),('REACHES',WHITE),('THE CENTRE.',YEL)],BLACK,120),2.0,1),
 (vec(None,'THERE IS NO CENTRE.',dot='vec',col=RED),2.0,1),
 (pan(ROAD,.5,.5,.55,1.12,1.28),2.6,0),
 (body(),2.4,1),
 (C([('I MOVE',WHITE),('IN LONELINESS,',WHITE)],BLACK,115),1.8,1),
 (C([('EVEN WHEN',WHITE),('I STAND',WHITE),('AMONG PEOPLE.',YEL)],BLACK,110),2.0,1),
 (pan(CAFE,.30,.70,.45,1.0,1.08),3.0,0),
 (C([('VOICES COME.',WHITE),('FACES PASS.',WHITE)],BLACK,105),1.8,1),
 (C([('HANDS',WHITE),('FIND',WHITE),('HANDS.',YEL)],RED,140),1.8,1),
 (pan(CAFE,.85,.55,.6,1.15,1.25),2.4,0),
 (C([('AND THERE,',WHITE),('SOMETHING IN ME',WHITE),('SLIPS AWAY',WHITE),('INWARD.',YEL)],BLACK,95),2.4,1),
 (C([('ITS SIZE',WHITE),('CHANGES.',WHITE)],BLACK,130),1.6,1),
 (pan(STREET,.15,.40,.5,1.0,1.06),2.6,0),
 (C([('SOMETIMES SMALL,',WHITE),('A SHADOW',WHITE),('AT THE END',WHITE),('OF THE ROOM.',BLUE)],BLACK,100),2.4,1),
 (pan(ROAD,.0,1.0,.45,1.0,1.0),3.0,0),
 (C([('SOMETIMES VAST,',WHITE),('A DESERT',WHITE),('NO HORIZON',WHITE),('CAN FINISH.',YEL)],BLACK,105),2.4,1),
 (C([('BUT NOT',BLACK),('ITS',BLACK),('DIRECTION.',BLACK)],YEL,130),2.2,1),
 (C([('THE MORE',WHITE),('I RUN FROM IT,',WHITE)],BLACK,110),1.6,1),
 (pan(STREET,.6,.5,.5,1.05,1.22),2.2,0),
 (C([('THE FARTHER',WHITE),('I GO',WHITE),('FROM MYSELF,',YEL)],BLACK,115),1.8,1),
 (vec('THE VECTOR GROWS',None,dot='vec',grow=(8,30)),2.4,1),
 (still(strike('LARGER.',130)),0.9,1),
 (C([('CLEARER.',WHITE)],BLACK,150),1.3,1),
 (vec(None,'STRONGER...',dot='vec',width=34,col=WHITE,head=60),1.3,1),
 (vec(None,'STRONGER...',dot='vec',width=52,col=YEL,head=60),1.3,1),
 (pan(CAFE,.5,.5,.5,1.0,1.10),2.6,0),
 (C([('LONELINESS:',WHITE),('A WAY OF',WHITE),('BEING PRESENT',WHITE),('IN SPACE.',BLUE)],BLACK,105),2.4,1),
 (C([('A SPACE',WHITE),('MEASURED',WHITE),('BY MY BODY.',YEL)],BLACK,120),2.2,1),
 (pan(STREET,.45,.55,.5,1.1,1.18),2.6,0),
 (C([("I AM NOT",WHITE),("ALONE",WHITE),("BECAUSE",WHITE),("YOU ARE NOT HERE.",RED)],BLACK,105),2.6,1),
 (C([("YOU ARE",WHITE),("NOT HERE...",WHITE)],BLACK,130),1.8,1),
 (C([("AND I",WHITE),("GO ON,",WHITE),("STILL HERE,",YEL)],BLACK,125),2.0,1),
 (pan(ROAD,.5,.5,.6,1.15,1.35),2.8,0),
 (C([("WITH YOU",WHITE),("IN THE STRUCTURE",WHITE),("OF MY GAZE.",YEL)],BLACK,100),3.0,1),
 (C([('THE VECTOR',WHITE),('OF LONELINESS',WHITE),('',WHITE),('SILENCE',WHITE),('IN FRAMES',BLUE)],BLACK,100),3.0,1),
]
tmp='/tmp/lon/v.mp4'
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
 '-c:v','libx264','-pix_fmt','yuv420p','-crf','21',tmp],stdin=subprocess.PIPE)
t=0
for fr,d,iscard in seq:
    n=round(d*FPS)
    for i in range(n):p.stdin.write(fr(i/max(n-1,1)).tobytes())
    t+=n/FPS
p.stdin.close();p.wait();print('dur',t)
song='/mnt/project-files/instagram-antonioni/songs/The Silent Verses.mp3'
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',tmp,'-ss','8','-i',song,
 '-filter_complex',f"[1:a]atrim=0:{t:.3f},asetpts=N/SR/TB,afade=t=in:d=0.6,afade=t=out:st={t-2.5:.3f}:d=2.5[a]",
 '-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',sys.argv[1]],check=True)
