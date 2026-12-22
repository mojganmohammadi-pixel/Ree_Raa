"""Wide spoken class.  film.py still out.jpg t1 t2 ... | film.py part i n out.mp4"""
import sys,json,subprocess,textwrap,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageOps
W,H,FPS=1920,1080,24; X0,Y0,FW,FH=70,91,1150,898; RX=1290; RW=560
PAPER,INK,GREY,RED=(236,230,218),(28,26,24),(112,104,95),(178,40,34)
J=json.load(open('times.json')); SEG={s['name']:s for s in J['segs']}; DUR=J['dur']
def serif(s,w=600,it=False):
    f=ImageFont.truetype('/tmp/s/f/CormorantGaramond'+('-Italic' if it else '')+'.ttf',s); f.set_variation_by_axes([w]); return f
def sans(s,n='Regular'): return ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{n}.otf',s)
def ease(u): u=min(1,max(0,u)); return u*u*(3-2*u)
def load(n,g=1,m=1): return ImageOps.exif_transpose(Image.open(f'/mnt/project-files/IMG_{n}.jpeg')).convert('RGB').point([min(255,int(255*(i/255)**g*m)) for i in range(256)]*3)
P={'b':load('0177',.62,1.15),'l':load('0178',.72,1.1),'w':load('0167',.85,1.05)}
TIGHT=(1850,1390,2874,2190); WIDE=(960,0,3686,2130); LAKE=(1225,567,2965,1926); WALL=(0,712,2683,2807)
r=np.random.default_rng(3); PG=Image.fromarray(np.clip(np.array(PAPER)+r.normal(0,2,(H,W,1)),0,255).astype(np.uint8))
def shot(im,k,b,z=0):
    x0,y0,x1,y1=b; dx,dy=(x1-x0)*z/2,(y1-y0)*z/2
    im.paste(P[k].resize((FW,FH),Image.BICUBIC,box=(x0+dx,y0+dy,x1-dx,y1-dy),reducing_gap=2),(X0,Y0))
def wrap(d,t,f,w):
    L=[];c=''
    for x in t.split():
        if d.textlength((c+' '+x).strip(),font=f)>w: L.append(c);c=x
        else: c=(c+' '+x).strip()
    return L+[c]
KEY={'hook':'Why is it\nso quiet?','close':'Too close','back':'Step back','rule':'Two parts empty.\nOne part world.','rest':'One small thing','water':'Water','wall':'A wall','mistake':'Do not fill it','end':'What did I\nleave out?'}
def side(im,name,t,small='LESSON 1'):
    d=ImageDraw.Draw(im); s=SEG[name]; d.text((RX,Y0+4),'A School of Looking, lesson 1',font=sans(24),fill=RED)
    y=250
    if not(name=='end' and t<s['s'][1][0]):
        for l in KEY[name].split('\n'): d.text((RX,y),l,font=serif(84),fill=INK); y+=86
    cur=[x for x in s['s'] if x[0]-.1<=t]; 
    if cur:
        a,b,txt=cur[-1]; f=sans(34); y=560
        for l in wrap(d,txt,f,RW): d.text((RX,y),l,font=f,fill=(60,55,50)); y+=50
    d.text((RX,Y0+FH-34),'silence.in.frames',font=sans(24),fill=GREY)
def over(im,al,fn):
    m=Image.new('L',(FW,FH),0); fn(ImageDraw.Draw(m)); m=m.point(lambda v:int(v*al)); return m
def frame(t):
    s=next((x for x in J['segs'] if x['start']<=t<x['end']),J['segs'][0] if t<1 else J['segs'][-1]); n=s['name']; S=[x[0] for x in s['s']]; u=max(0,(t-s['start'])/(s['end']-s['start']))
    im=PG.copy(); d=ImageDraw.Draw(im)
    if n=='title':
        c=lambda y,x,f,col: d.text(((W-d.textlength(x,font=f))/2,y),x,font=f,fill=col)
        c(330,'A School of Looking',serif(150),INK)
        if t>S[1]: c(540,'Lesson 1',sans(34,'Medium'),RED); c(600,'How to photograph silence',serif(84,500,True),INK)
        if t>S[2]: c(790,'Your phone is enough.',sans(34),GREY)
        return im
    if n=='exercise':
        d.text((200,130),"Today's exercise",font=serif(110),fill=INK)
        for i,(x,l) in enumerate(zip(S[1:],['Find a sky, a wall, or water.','Fill two thirds of your frame with it.','Keep one small thing.','Breathe once. Take only one photo.'])):
            if t>=x-.1:
                y=350+i*150; d.text((200,y),str(i+1),font=serif(84),fill=RED); d.text((310,y),l,font=serif(76),fill=INK)
        return im
    if n in('hook','rule','rest','mistake'): shot(im,'b',WIDE,.05*u if n in('hook','mistake') else 0)
    elif n=='close':
        shot(im,'b',TIGHT)
        dt=(s['s'][2][1]-S[2])/4
        for i,(x,y,l) in enumerate([(.36,.40,'roof'),(.12,.77,'arches'),(.32,.565,'lamp'),(.70,.20,'tree')]):
            if t>S[2]+i*dt:
                px,py=X0+x*FW,Y0+y*FH; d.ellipse([px-9,py-9,px+9,py+9],fill=(235,80,66)); d.text((px+22,py-34),l,font=serif(58,600,True),fill=(255,252,245))
    elif n=='back':
        k=ease((t-S[0]-.4)/5.2); shot(im,'b',tuple(a+(b-a)*k for a,b in zip(TIGHT,WIDE)))
    elif n=='water': shot(im,'l',LAKE,.05*u) if t>=S[1]-.2 else shot(im,'b',WIDE)
    elif n=='wall': shot(im,'w',WALL,.05*u)
    elif n=='end': shot(im,'b',WIDE,.06*min(1,u))
    if n=='rule' and t>S[1]-.1:
        h=FH*2//3; al=min(1,(t-S[1]+.1)/.5)
        def g(q):
            if t<S[3]:
                q.line([(0,h),(FW,h)],fill=255,width=4)
                for y,x in((h//2-60,'2/3'),(h+100,'1/3')): q.text((60,y),x,font=sans(84,'Light'),fill=255)
            else:
                for i in(1,2): q.line([(0,FH*i//3),(FW,FH*i//3)],fill=220,width=3); q.line([(FW*i//3,0),(FW*i//3,FH)],fill=220,width=3)
        im.paste(Image.new('RGB',(FW,FH),(250,246,238)),(X0,Y0),over(im,al,g))
    if n=='rest' and t>S[2]:
        px,py,R=X0+(1885-WIDE[0])/2726*FW,Y0+1290/2130*FH,128; k=ease((t-S[2])/.9)
        if t>S[3]+.3: d.ellipse([px-R,py-R,px+R,py+R],fill=(196,160,138))
        else: d.arc([px-R,py-R,px+R,py+R],-90,-90+360*k,fill=(225,66,54),width=6)
    side(im,n,t)
    if t>DUR-1: im=Image.blend(im,PG,min(1,max(0,(t-DUR+1)/.8)))
    return im
if __name__=='__main__':
    if sys.argv[1]=='still':
        ts=sys.argv[3:]; S=Image.new('RGB',(3*650,-(-len(ts)//3)*370),'white')
        for i,t in enumerate(ts): S.paste(frame(float(t)).resize((640,360),Image.LANCZOS),(i%3*650,i//3*370))
        S.save(sys.argv[2])
    else:
        i,n=int(sys.argv[2]),int(sys.argv[3]); N=int(DUR*FPS)
        e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-threads','1','-c:v','libx264','-crf','20','-preset','fast','-pix_fmt','yuv420p',sys.argv[4]],stdin=subprocess.PIPE)
        for k in range(N*i//n,N*(i+1)//n): e.stdin.write(frame(k/FPS).tobytes())
        e.stdin.close(); sys.exit(e.wait())
