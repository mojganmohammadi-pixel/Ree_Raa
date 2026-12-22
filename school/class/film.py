"""film.py N still out.jpg t.. | film.py N part i n out.mp4   (lesson N; run voice.py N first)"""
import sys,json,subprocess,functools,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageFilter
N=sys.argv[1]; J=json.load(open(f'{N}/times.json')); DUR=J['dur']; SEG=J['segs']
W,H,FPS=1920,1080,24; X0,Y0,FW,FH=70,91,1150,898; RX,RW=1290,560
PAPER,INK,GREY,RED=(236,230,218),(28,26,24),(112,104,95),(178,40,34)
@functools.lru_cache(None)
def serif(s,w=600,it=False):
    f=ImageFont.truetype('/tmp/s/f/CormorantGaramond'+('-Italic' if it else '')+'.ttf',s); f.set_variation_by_axes([w]); return f
@functools.lru_cache(None)
def sans(s,n='Regular'): return ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{n}.otf',s)
def ease(u): u=min(1,max(0,u)); return u*u*(3-2*u)
def mix(a,b,k): return tuple(x+(y-x)*k for x,y in zip(a,b))
def load(n,g=1,m=1): return ImageOps.exif_transpose(Image.open(f'/mnt/project-files/IMG_{n}.jpeg')).convert('RGB').point([min(255,int(255*(i/255)**g*m)) for i in range(256)]*3)
r=np.random.default_rng(3); PG=Image.fromarray(np.clip(np.array(PAPER)+r.normal(0,2,(H,W,1)),0,255).astype(np.uint8))
TIGHT,WIDE,FULL=(1850,1390,2874,2190),(960,0,3686,2130),(0,0,3859,2170)
if N=='1': B=load('0177',.62,1.15); LAKE=load('0178',.72,1.1)
if N=='2':
    w=2929*FW/FH; src=np.asarray(load('0175').resize((FW,FH),Image.LANCZOS,box=((4032-w)/2,0,(4032+w)/2,2929))).astype(np.float32)/255; lum=(src@np.array([.299,.587,.114],np.float32))[...,None]
def crop(b,z=0,size=(FW,FH)):
    x0,y0,x1,y1=b; dx,dy=(x1-x0)*z/2,(y1-y0)*z/2; return B.resize(size,Image.BICUBIC,box=(x0+dx,y0+dy,x1-dx,y1-dy),reducing_gap=2)
@functools.lru_cache(12)
def grade(p):
    wa,sa,br=[v/100 for v in p]; x=lum+(src-lum)*(1+sa*1.25 if sa<0 else 1+sa); x=np.clip(x*np.array([1+.42*wa,1+.10*wa,1-.42*wa],np.float32),0,1)**(2**(-br*1.7)); return Image.fromarray((x*255).astype(np.uint8))
MOOD=dict(none=(0,0,0),lonely=(-60,-40,-30),memory=(40,-70,20),hope=(60,40,45))
RAIN={'hook','idea','now','edges','drop','pause','end'}
def rain(t):
    c=sum(min(t,s['end'])-s['start'] for s in SEG if s['name'] in RAIN and t>s['start']); return Image.open(f'rain/{min(1900,1+int(c*FPS)):05d}.jpg').convert('RGB')
def draw2(fn):
    """line drawing in the picture area, drawn at double size"""
    im=Image.new('RGB',(FW*2,FH*2),PAPER); fn(ImageDraw.Draw(im)); return im.resize((FW,FH),Image.LANCZOS)
def tint(a,k): return tuple(int(v) for v in mix(PAPER,a,k))
def pot(k1,k2):
    ys=np.linspace(0,1,90); top,bot=330,1500
    prof=np.interp(ys,[0,.07,.16,.32,.52,.74,.92,1],[330,300,280,420,560,500,330,300]); prof=np.convolve(np.pad(prof,6,'edge'),np.ones(13)/13,'valid')
    cx=FW; Y=top+ys*(bot-top); th=58
    def f(d):
        o=[(cx-p,y) for p,y in zip(prof,Y)]+[(cx+p,y) for p,y in zip(prof[::-1],Y[::-1])]
        d.polygon(o,fill=tint((120,84,62),k1)); d.line([(380,bot+4),(FW*2-380,bot+4)],fill=tint(INK,.5),width=5)
        q=[(cx-p+th,y) for p,y in zip(prof,Y) if y<bot-th]; q=[(q[0][0],top-6)]+q; d.polygon(q+[(2*cx-x,y) for x,y in q[::-1]],fill=tint((226,120,84),.75*k2))
        if k2>0: d.text((cx-150,870),'empty',font=serif(150,600,True),fill=tuple(int(v) for v in mix(PAPER,INK,k2)))
    return draw2(f)
def glass(u):
    x0,x1,a,b,wy=760,1540,300,1500,560
    def f(d):
        ins=(b-wy)/(b-a)*0
        d.polygon([(x0+28,wy),(x1-28,wy),(x1-88,b-10),(x0+88,b-10)],fill=(205,214,214))
        s=210*(1-u)**.6; cx=1150; base=b-26
        rr=np.random.default_rng(5)
        for i in range(140):
            life=rr.uniform(0,1); px=cx+rr.normal(0,60+200*u); py=base-rr.uniform(0,40+760*u*rr.uniform(.3,1))
            if life<u*1.1 and py>wy+20 and abs(px-cx)<270: d.ellipse([px-4,py-4,px+4,py+4],fill=(244,243,238))
        if s>14: d.rounded_rectangle([cx-s/2,base-s,cx+s/2,base],radius=int(8+40*u),fill=(252,251,246),outline=(170,170,164),width=4)
        d.line([(x0,a),(x0+70,b),(x1-70,b),(x1,a)],fill=INK,width=12,joint='curve'); d.line([(x0+18,wy),(x1-18,wy)],fill=(110,122,122),width=5); d.line([(480,b+8),(1820,b+8)],fill=GREY,width=5)
    return draw2(f)
def moodpic(k):
    def f(d):
        cy=898; f1=serif(110,600,True)
        if k<1:
            c=tuple(int(v) for v in mix(INK,PAPER,k))
            d.ellipse([300,cy-330,960,cy+330],outline=c,width=8); d.ellipse([1340,cy-330,2000,cy+330],outline=c,width=8)
            d.text((560,cy+350),'me',font=f1,fill=c); d.text((1490,cy+350),'the world',font=f1,fill=c); R=70
            d.ellipse([630-R,cy-R,630+R,cy+R],fill=tuple(int(v) for v in mix(RED,PAPER,k)))
        if k>0:
            R=780*k; d.ellipse([1150-R,cy-R,1150+R,cy+R],fill=tint((222,120,96),.8*k)); c=tuple(int(v) for v in mix((222,120,96),INK,k))
            if k>.6: d.text((620,cy-60),'me',font=f1,fill=c); d.text((1180,cy-60),'the world',font=f1,fill=c); d.text((1040,1420),'mood',font=serif(90,600),fill=c)
    return draw2(f)
def wrap(d,t,f,w):
    L=[];c=''
    for x in t.split():
        if d.textlength((c+' '+x).strip(),font=f)>w: L.append(c);c=x
        else: c=(c+' '+x).strip()
    return L+[c]
def side(im,s,t):
    d=ImageDraw.Draw(im); d.text((RX,Y0+4),f'A School of Looking, lesson {N}',font=sans(24),fill=RED)
    ls=s['key'].split('\n'); z=84
    while max(d.textlength(l,font=serif(z)) for l in ls)>RW: z-=3
    for i,l in enumerate(ls): d.text((RX,235+i*int(z*1.03)),l,font=serif(z),fill=INK)
    cur=[x for x in s['s'] if x[0]-.1<=t]
    if cur:
        for i,l in enumerate(wrap(d,cur[-1][2],sans(34),RW)): d.text((RX,520+i*50),l,font=sans(34),fill=(60,55,50))
    d.text((RX,Y0+FH-34),'silence.in.frames',font=sans(24),fill=GREY)
def sliders(im,p):
    d=ImageDraw.Draw(im)
    for k,(n,v) in enumerate(zip(('Warmth','Saturation','Brightness'),p)):
        y=800+k*50; d.text((RX,y-15),n,font=sans(25),fill=INK); a,b=RX+165,RX+465; c=(a+b)/2; x=c+v*1.5
        d.line([(a,y),(b,y)],fill=(190,182,168),width=3); d.line([(c,y-8),(c,y+8)],fill=GREY,width=2); d.line([(c,y),(x,y)],fill=RED,width=5); d.ellipse([x-10,y-10,x+10,y+10],fill=RED)
        q=f'{v:+.0f}'.replace('-','\u2212') if round(v) else '0'; d.text((RX+RW-d.textlength(q,font=sans(25)),y-15),q,font=sans(25),fill=INK)
def picture(s,t):
    n=s['name']; S=[x[0] for x in s['s']]; u=max(0,(t-s['start'])/(s['end']-s['start']))
    if N=='1':
        if n=='cup':
            if t>=S[2]-.1:
                im=Image.new('RGB',(FW,FH),(120,84,62)); im.paste(crop(WIDE,0,(FW-90,FH-70)),(45,35)); return im
            return pot(ease((t-S[0]-1)/2.5),ease((t-S[1]-1.2)/1.5))
        if n=='close':
            im=crop(TIGHT); d=ImageDraw.Draw(im); dt=(s['s'][1][1]-S[1])/4
            for i,(x,y,l) in enumerate([(.36,.40,'roof'),(.12,.77,'arches'),(.32,.565,'lamp'),(.70,.20,'tree')]):
                if t>S[1]+i*dt: px,py=x*FW,y*FH; d.ellipse([px-9,py-9,px+9,py+9],fill=(235,80,66)); d.text((px+22,py-34),l,font=serif(58,600,True),fill=(255,252,245))
            return im
        if n=='back': return crop(mix(TIGHT,WIDE,ease((t-S[0]-.8)/6)))
        if n=='idea':
            x0,y0,x1,y1=1225,567,2965,1926; q=.06*u/2; return LAKE.resize((FW,FH),Image.BICUBIC,box=(x0+(x1-x0)*q,y0+(y1-y0)*q,x1-(x1-x0)*q,y1-(y1-y0)*q),reducing_gap=2)
        im=crop(WIDE,.05*u if n in('hook','end') else 0); d=ImageDraw.Draw(im,'RGBA')
        if n=='rule' and t>S[1]:
            al=int(250*min(1,(t-S[1])/.5))
            if t<S[2]:
                h=FH*2//3; d.line([(0,h),(FW,h)],fill=(250,246,238,al),width=4)
                for y,x in((h//2-60,'2/3'),(h+100,'1/3')): d.text((60,y),x,font=sans(84,'Light'),fill=(250,246,238,al))
            else:
                g=int(215*min(1,max(0,(s['end']-1.2-t)/1.6)))  # the grid is forgotten again
                for i in(1,2): d.line([(0,FH*i//3),(FW,FH*i//3)],fill=(250,246,238,g),width=3); d.line([(FW*i//3,0),(FW*i//3,FH)],fill=(250,246,238,g),width=3)
        if n=='rest':
            px,py,R=(1885-WIDE[0])/2726*FW,1290/2130*FH,128; k=ease((t-S[0]-1.5)/.9)*min(1,max(0,(S[2]-t)/.6))
            if k>0: d.arc([px-R,py-R,px+R,py+R],-90,-90+360*k,fill=(225,66,54,255),width=6)
        return im
    if N=='2':
        if n=='idea':
            if t>=S[3]-.1:
                k=ease((t-(S[3]+s['s'][3][1])/2)/1.2); a,b=grade(MOOD['hope']),grade(MOOD['lonely']); return Image.blend(a,b,k)
            return moodpic(ease((t-S[2]-1.5)/2.5))
        if n in MOOD: return grade(mood(s,t))
        if n=='three':
            im=Image.new('RGB',(FW,FH),PAPER); d=ImageDraw.Draw(im); h=286
            for i,m in enumerate(('lonely','memory','hope')):
                if t>s['start']+i*.5: im.paste(grade(MOOD[m]).crop((0,190,FW,190+int(h*FW/820))).resize((820,h),Image.LANCZOS),(0,i*(h+20))); d.text((860,i*(h+20)+h/2-50),m.capitalize(),font=serif(80,600,True),fill=INK)
            return im
        return grade(MOOD['none'])
    if n=='sugar': return glass(min(1,u*1.02))
    im=rain(t).crop((269,0,1651,1080)).resize((FW,FH),Image.BICUBIC)
    if n=='edges':
        k=min(ease((t-S[0]-1.2)/.9),ease((s['end']-t)/.5))
        if k>0: ImageDraw.Draw(im,'RGBA').rectangle([230,180,FW-230,FH-180],fill=(16,15,14,int(225*k)))
    return im
def mood(s,t):
    ks=['none','lonely','memory','hope']; i=ks.index(s['name']); return tuple(round(v,1) for v in mix(MOOD[ks[i-1]],MOOD[ks[i]],ease((t-s['s'][min(1,len(s['s'])-1)][0]+(1.5 if i>1 else 0))/3.2)))
def frame(t):
    s=next((x for x in SEG if x['start']<=t<x['end']),SEG[0] if t<1 else SEG[-1]); n=s['name']; S=[x[0] for x in s['s']]; im=PG.copy(); d=ImageDraw.Draw(im)
    if n=='title':
        c=lambda y,x,f,col: d.text(((W-d.textlength(x,font=f))/2,y),x,font=f,fill=col); c(330,'A School of Looking',serif(150),INK)
        if t>S[1]: c(540,f'Lesson {N}',sans(34,'Medium'),RED); c(600,J['title'],serif(84,500,True),INK)
        if t>S[2]: c(790,s['s'][2][2],sans(34),GREY)
        return im
    if n=='exercise':
        d.text((200,130),"Today's exercise",font=serif(110),fill=INK)
        for i,(x,l) in enumerate(zip(S[1:],s['key'])):
            if t>=x-.1: d.text((200,350+i*150),str(i+1),font=serif(84),fill=RED); d.text((310,350+i*150),l,font=serif(76),fill=INK)
        return im
    im.paste(picture(s,t),(X0,Y0)); side(im,s,t)
    if n in MOOD: sliders(im,mood(s,t))
    if n=='pause':
        a,b=s['p'][0]; k=min(ease((t-a+.3)/1.2),ease((b+.3-t)/1.0))
        if k>0:  # the page disappears: only the image, and a thin line for the time
            f=crop(FULL,.03*(t-a)/(b-a) if t>a else 0,(W,H)) if N=='1' else rain(t)
            q=ImageDraw.Draw(f); q.line([(0,H-4),(W*min(1,max(0,(t-a)/(b-a))),H-4)],fill=(236,230,218),width=4); im=Image.blend(im,f,k)
    if t>DUR-1.1: im=Image.blend(im,PG,min(1,(t-DUR+1.1)/.9))
    return im
if sys.argv[2]=='still':
    ts=[float(x) for x in sys.argv[4:]] or [s['start']+(s['end']-s['start'])*k for s in SEG for k in((.9,) if s['name'] not in('cup','idea','sugar','pause','rule') else (.35,.62,.92))]
    im=Image.new('RGB',(4*490,-(-len(ts)//4)*280),'white')
    for i,t in enumerate(ts): im.paste(frame(t).resize((480,270),Image.LANCZOS),(i%4*490,i//4*280))
    im.save(sys.argv[3])
else:
    i,n=int(sys.argv[3]),int(sys.argv[4]); T=int(DUR*FPS)
    e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-threads','1','-c:v','libx264','-crf',str(23 if N=='3' else 20),'-preset','veryfast','-pix_fmt','yuv420p',sys.argv[5]],stdin=subprocess.PIPE)
    for k in range(T*i//n,T*(i+1)//n): e.stdin.write(frame(k/FPS).tobytes())
    e.stdin.close(); sys.exit(e.wait())
