import sys,subprocess,math;sys.path.insert(0,'/tmp/god');from g import *
P='/mnt/project-files/'
W,H,FPS=1080,1920,24
np.random.seed(11)
def pan(f,x0,x1,cy=.5,z0=1.0,z1=1.08,keep=None,title=None):
    im=hardbw(ImageOps.exif_transpose(Image.open(P+f)),keep);w,h=im.size
    def fr(k):
        k=k*k*(3-2*k);z=z0+(z1-z0)*k;th=h/z;tw=th*W/H
        if tw>w:tw=w/z;th=tw*H/W
        x=(w-tw)*(x0+(x1-x0)*k);y=(h-th)*cy
        o=im.resize((W,H),Image.LANCZOS,box=(x,y,x+tw,y+th))
        if title:
            d=ImageDraw.Draw(o);yy=H-620
            for t,c,s in title:
                f=font(s);bb=d.textbbox((0,0),t,font=f);d.text(((W-bb[2]+bb[0])//2-bb[0],yy),t,font=f,fill=c);yy+=int(s*1.12)
        return o
    return fr
still=lambda im:(lambda k:im)
C=lambda lines,bg=BLACK,s=120:still(card(W,H,lines,bg,s))
def graph(kind,top=None,bottom=None,col=WHITE):
    """kind: flat (d=0), jump (sudden bend), bend (curve bends path)"""
    def fr(k):
        c=Image.new('RGB',(W,H),BLACK);d=ImageDraw.Draw(c)
        x0,x1,yb=140,940,H//2+120
        d.line((x0,yb+160,x1,yb+160),fill=(90,90,90),width=4);d.line((x0,yb+160,x0,yb-420),fill=(90,90,90),width=4)
        n=int(10+90*k);pts=[]
        for i in range(n+1):
            t=i/100;x=x0+(x1-x0)*t
            if kind=='flat':y=yb
            elif kind=='jump':y=yb-(0 if t<.6 else 380*(1-math.exp(-(t-.6)*14)))
            else:y=yb-260*math.sin(t*math.pi*0.9)*t
            pts.append((x,y))
        if len(pts)>1:d.line(pts,fill=col,width=10)
        if kind=='jump' and k>.6:d.ellipse((x0+(x1-x0)*.6-18,yb-18,x0+(x1-x0)*.6+18,yb+18),fill=RED)
        g=font(90)
        for txt,yy,cl in((top,300,YEL),(bottom,H-400,WHITE)):
            if txt:
                bb=d.textbbox((0,0),txt,font=g);d.text(((W-bb[2])//2,yy),txt,font=g,fill=cl)
        return c
    return fr
def strike(t,size=120,col=WHITE):
    c=card(W,H,[(t,col)],BLACK,size);d=ImageDraw.Draw(c);f=font(size)
    tw=d.textlength(t,font=f);d.rectangle((W/2-tw/2-20,H/2-6,W/2+tw/2+20,H/2+12),fill=RED);return c
seq=[
 (pan('IMG_0179.jpeg',.3,.6,.5,1.0,1.06,title=[('THE MATHEMATICS OF BEING',(210,210,210),46),('THE DERIVATIVE',WHITE,100),('OF SUFFERING',WHITE,100)]),3.4,0),
 (C([('SUFFERING',WHITE),('IS THE SPEED',WHITE),('AT WHICH',WHITE),('WE CHANGE.',YEL)],BLACK,110),2.6,1),
 (C([('NOT',WHITE),('THE WOUND.',WHITE)],BLACK,130),1.4,1),
 (C([('THE PACE',BLACK),('OF ITS',BLACK),('CHANGING.',BLACK)],YEL,130),2.0,1),
 (pan('IMG_0178.jpeg',.6,.4,.5,1.0,1.05),2.6,0),
 (C([('FOR YEARS',WHITE),('A SORROW',WHITE),('THAT DOES NOT',WHITE),('CHANGE.',BLUE)],BLACK,110),2.4,1),
 (graph('flat','dS/dt = 0',None),2.6,1),
 (pan('IMG_0175.jpeg',.3,.7,.5,1.0,1.05),2.4,0),
 (C([('THEN',WHITE),('ONE DAY,',WHITE)],BLACK,140),1.4,1),
 (C([('ONE GLANCE.',WHITE)],BLACK,120),1.0,1),
 (C([('ONE SCENT.',WHITE)],BLACK,120),1.0,1),
 (C([('A DOOR',WHITE),('CLOSING.',RED)],BLACK,140),1.4,1),
 (pan('IMG_0147.jpeg',.5,.5,.6,1.0,1.12),2.2,0),
 (graph('jump',None,'EVERYTHING MOVES.'),2.6,1),
 (C([('SUFFERING',WHITE),('IS NO LONGER',WHITE),('ONLY PAIN.',WHITE)],BLACK,115),2.0,1),
 (C([('IT BECOMES',WHITE),('A FORCE',WHITE)],BLUE,130),1.6,1),
 (graph('bend',None,'THAT BENDS THE PATH',col=YEL),2.0,1),
 (graph('bend',None,'OF BEING.',col=YEL),1.4,1),
 (pan('IMG_0160.jpeg',.5,.5,.5,1.0,1.1),2.4,0),
 (C([('KNOW A PERSON',WHITE),('NOT BY',WHITE),('THE AMOUNT',WHITE),('OF THEIR SORROW,',WHITE)],BLACK,95),2.4,1),
 (C([('BUT BY',WHITE),('ITS',WHITE),('DERIVATIVE.',YEL)],BLACK,125),2.0,1),
 (pan('IMG_0123.jpeg',.2,.6,.5,1.0,1.06),2.2,0),
 (C([('WHAT SHAPES',WHITE),('FATE',RED),('IS THE FORCE',WHITE),('OF CHANGE,',WHITE)],BLACK,110),2.4,1),
 (still(strike('THE SIZE',120)),1.0,1),
 (still(strike('OF THE WOUND.',110)),1.0,1),
 (pan('IMG_0120.jpeg',.5,.5,.5,1.0,1.1),2.6,0),
 (C([('SOME PAIN',WHITE),('IS NEVER',WHITE),('HEALED.',WHITE)],BLACK,125),2.2,1),
 (C([('SLOWLY,',WHITE),('SLOWLY,',WHITE)],BLACK,130),1.6,1),
 (C([('IT BECOMES',WHITE),('PART OF',WHITE),('THE GEOMETRY',YEL),('OF OUR BEING.',YEL)],BLACK,105),2.8,1),
 (pan('IMG_0182.jpeg',.3,.6,.5,1.0,1.06),2.4,0),
 (C([('THE DERIVATIVE',WHITE),('OF SUFFERING',WHITE),('',WHITE),('SILENCE',WHITE),('IN FRAMES',BLUE)],BLACK,100),3.0,1),
]
tmp='/tmp/lon/s.mp4'
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','21',tmp],stdin=subprocess.PIPE)
t=0
for fr,d,_ in seq:
    n=round(d*FPS)
    for i in range(n):p.stdin.write(fr(i/max(n-1,1)).tobytes())
    t+=n/FPS
p.stdin.close();p.wait();print('dur',t)
song='/mnt/project-files/instagram-antonioni/songs/Erosion of Silence.mp3'
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',tmp,'-ss','0','-i',song,'-filter_complex',f"[1:a]atrim=0:{t:.3f},asetpts=N/SR/TB,afade=t=in:d=0.5,afade=t=out:st={t-2.5:.3f}:d=2.5[a]",
 '-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',sys.argv[1]],check=True)
