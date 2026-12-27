"""Moods and fleeting moments: 16:9 film. usage: moods.py stills | part K N | plan"""
import sys,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
W,H,FPS=1920,1080,24
PW,PH,PITCH,HOLE=1088,612,1120,56
BT,MARG=96,60; PY=BT+MARG; BB=PY+PH+MARG; PX=(W-PW)//2
SER='/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf'
INT='/usr/share/fonts/opentype/inter/Inter-%s.otf'
INK=np.array((34,30,28)); FILM=(24,20,17); AMB=(214,150,62); RED=(178,40,34)
P='/mnt/project-files/IMG_%s.jpeg'; V='/tmp/w/v/%s.mp4'
# (seconds, source, start | (cx,cy,width), slow, gamma, lines)
S=[
(6.5,'0178',(.5,.50,.92),0,.80,["Some images are not pictures.","They are weather."]),
(6.0,'122af79e',4,.8,1,["A mood arrives","before any story."]),
(6.0,'0120',(.42,.36,.80),0,.80,["The first light","on a cold morning."]),
(6.0,'7538ced9',3,.8,1,["A bridge going by,","as if it were the one travelling."]),
(5.5,'7538ced9',58,.8,1,None),
(6.0,'0177',(.5,.58,.95),0,.62,["A sky that waits","when everything is over."]),
(6.0,'0167',(.5,.42,1),0,.85,["Stones keep still,","so the clouds can move."]),
(6.0,'bde6a7cc',0,.8,1,["Rain that begins","without asking."]),
(5.5,'1d919900',8,.8,1,None),
(6.0,'1d919900',35.5,.8,1,["A tree","you will not see again."]),
(6.0,'1d919900',44,.8,1,["Behind the glass,","the world is already a memory."]),
(6.0,'716dfd70',1,.8,1,["Light does not live on the water.","It only visits."]),
(5.5,'716dfd70',13,.8,1,None),
(6.0,'bb4d21ae',6,.8,1,["Under every tree,","another tree is trembling."]),
(6.0,'0118',(.5,.55,1),0,1,["Even a shadow","was somebody's afternoon."]),
(6.0,'0162',(.42,.355,.8),0,1,["A cup, still warm,","and no one in the room."]),
(6.0,'0161',(.5,.62,.9),0,1,["A window that kept the tree","and forgot the street."]),
(5.5,'0160',(.5,.45,1),0,1,None),
(6.0,'0121',(.55,.40,.95),0,.80,["The same sun,","leaving."]),
(6.0,'0147',(.5,.45,1),0,.75,["A path lit for someone","who is late."]),
(0,'NIGHT',128,1,1,["A long night,","lights on wet ground."]),
(0,'0179',(.5,.50,.92),0,.9,["Moments that last","only as long as we look."]),
]
T0,OPEN,CLOSE,LAST,TOTAL=4.6,152.2,162.2,171.2,179.7
SL=1.3
def onsets():
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','/tmp/w/lum.mp3','-ac','1','-ar','11025','-f','f32le','-'],capture_output=True).stdout,np.float32)
    h=441; n=len(a)//h-3; w=np.hanning(1323)
    M=np.log1p(30*np.abs(np.fft.rfft(np.stack([a[i*h:i*h+1323] for i in range(n)])*w)))
    return np.r_[0,np.maximum(np.diff(M,axis=0),0).sum(1)],h/11025
def plan():
    o,dt=onsets(); raw=np.r_[T0,T0+np.cumsum([s[0] for s in S[:-2]])]
    raw=T0+(raw-T0)*((145.4-T0)/(raw[-1]-T0)); st=[]
    for t in raw:                       # the strip lands on a note
        i=int((t-.45)/dt);j=int((t+.45)/dt); st.append((i+int(np.argmax(o[i:j])))*dt)
    return st+[LAST-6.4]                # starts of the slide into each shot
ST=plan() if True else None
END_OF=ST[1:]+[LAST]
def ease(x): x=min(1,max(0,x)); return x*x*x*(x*(6*x-15)+10)
def curve(a):
    lo,hi=np.percentile(a,(.6,99.4)); return np.clip((np.arange(256)-lo)/max(60,hi-lo),0,1)
TINT=np.stack([np.clip(6+np.arange(256)*k,0,255) for k in (.955,.935,.90)],1).astype(np.uint8)
class Shot:
    def __init__(s,i):
        d,src,a,slow,g,_=S[i]; s.i=i; s.t=ST[i]; s.e=END_OF[i]+SL+.1; s.photo=not slow; s.full=src=='NIGHT'
        s.w,s.h=(W,H) if s.full else (PW,PH)
        if s.photo:
            im=ImageOps.exif_transpose(Image.open(P%src)).convert('L'); cx,cy,fw=a; iw,ih=im.size
            cw=iw*fw; ch=cw*9/16; x=min(max(0,cx*iw-cw/2),iw-cw); y=min(max(0,cy*ih-ch/2),ih-ch)
            im=im.crop((int(x),int(y),int(x+cw),int(y+ch))).resize((1700,956),Image.LANCZOS)
            lut=(curve(np.asarray(im))**g*235).astype(np.uint8); s.im=im.point(list(map(int,lut)))
        else:
            fn='/tmp/w/rain.mp4' if s.full else V%src; n=int((s.e-s.t)*FPS)+2
            vf=('' if s.full else f'fps=30,setpts=N/{FPS}/TB,')+f'scale={s.w}:{s.h}:force_original_aspect_ratio=increase:flags=lanczos,crop={s.w}:{s.h},format=gray'
            r=subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-i',fn,'-vf',vf,'-r',str(FPS),'-frames:v',str(n),'-f','rawvideo','-'],capture_output=True).stdout
            s.v=np.frombuffer(r,np.uint8).reshape(-1,s.h,s.w)
            if len(s.v)<n-2: print('short clip',i,src,len(s.v),n,file=sys.stderr)
            s.lut=np.arange(256,dtype=np.uint8) if s.full else (curve(s.v[::12])**g*235).astype(np.uint8)
    def raw(s,t):
        u=min(max(t,s.t),s.e)
        if s.photo:
            k=(u-s.t)/(s.e-s.t); z=1.0+.055*(k if s.i%2 else 1-k); cw,ch=1700/z,956/z
            dx=(1700-cw)*(.5+(.35*(k-.5)*(1 if s.i%3 else -1)))
            return np.asarray(s.im.resize((PW,PH),Image.BICUBIC,box=(dx,(956-ch)/2,dx+cw,(956+ch)/2)))
        return s.lut[s.v[min(len(s.v)-1,int(round((u-s.t)*FPS)))]]
    def get(s,t):
        g=s.raw(t); return np.asarray(Image.fromarray(g).resize((PW,PH),Image.BICUBIC)) if s.full else g
def tracked(d,cx,y,t,fo,fill,tr=.3):
    w=sum(d.textlength(c,font=fo) for c in t)+tr*fo.size*(len(t)-1); x=cx-w/2
    for c in t: d.text((x,y),c,font=fo,fill=fill); x+=d.textlength(c,font=fo)+tr*fo.size
def F(n,s): return ImageFont.truetype(n if '/' in n else INT%n,s)
def make_paper():
    r=np.random.default_rng(7); q=r.normal(0,1,(H//4,W//4)); q=Image.fromarray(((q-q.min())/np.ptp(q)*255).astype(np.uint8)).resize((W,H),Image.BICUBIC)
    q=np.asarray(q,np.float32)/255; fib=Image.new('L',(W,H)); d=ImageDraw.Draw(fib)
    for _ in range(900):
        x,y,a,l=r.uniform(0,W),r.uniform(0,H),r.uniform(0,np.pi),r.uniform(15,70)
        d.line([(x,y),(x+l*np.cos(a),y+l*np.sin(a))],fill=int(r.uniform(20,60)))
    fib=np.asarray(fib.filter(ImageFilter.GaussianBlur(.8)),np.float32)/255
    yy,xx=np.ogrid[:H,:W]; ds=np.sqrt(((xx-W/2)/(W/2))**2+((yy-H/2)/(H/2))**2)
    p=np.stack([238-10*q-25*fib,231-10*q-25*fib,217-12*q-28*fib],2)*(1-.18*np.clip(ds-.5,0,1)**1.4)[...,None]
    return p.astype(np.uint8)
def mask(draw):
    m=Image.new('L',(W,H)); draw(ImageDraw.Draw(m)); b=m.getbbox(); return b,np.asarray(m.crop(b),np.uint16)[...,None]
def ink(fr,m,al,col=INK):
    if al<=0: return
    (x0,y0,x1,y1),a=m; r=fr[y0:y1,x0:x1]; k=(a*int(al*236))>>8
    r[:]=((r*(255-k)+col.astype(np.uint16)*k)//255).astype(np.uint8)
def lines(L,size,lh,y):
    def dr(d):
        for i,l in enumerate(L): d.text((W/2,y+i*lh),l,font=F(SER,size),fill=255,anchor='ma')
    return mask(dr)
PAPER=make_paper()
BASE=Image.fromarray(PAPER); d=ImageDraw.Draw(BASE)
tracked(d,W/2,42,'MOODS  AND  FLEETING  MOMENTS',F('ExtraLight',21),tuple(INK),.34)
d.ellipse([W/2-6,1040,W/2+6,1052],fill=RED); BASE=np.asarray(BASE)
BAND=Image.new('RGB',(PITCH,BB-BT),FILM); d=ImageDraw.Draw(BAND)
for x in range(12,PITCH,HOLE):
    for y in (15,BB-BT-43): d.rounded_rectangle([x,y,x+28,y+28],radius=5,fill=(236,229,214))
for x in range(60,PITCH,280):
    d.text((x,45),'SILENCE IN FRAMES',font=F('Medium',11),fill=AMB)
BAND=np.tile(np.asarray(BAND),(1,3,1))
TL=[s[5] and lines(s[5],50,62,BB+30) for s in S]
TT=lines(['Moods'],190,0,350)
TS=mask(lambda d:tracked(d,W/2,590,'AND  FLEETING  MOMENTS',F('ExtraLight',34),255,.34))
EL=lines(['We cannot keep them.','We can only look,','and let them stay a little longer.'],66,92,340)
ES=mask(lambda d:(tracked(d,W/2,690,'SILENCE  IN  FRAMES   ·   REERAA',F('ExtraLight',25),255,.3),
                  tracked(d,W/2,748,'FILM, PHOTOGRAPHS AND MUSIC BY REERAA   ·   LUMIÈRE DANS LA PÉNOMBRE',F('ExtraLight',17),255,.2)))
GR=None
cache={}
def shot(i):
    if i not in cache:
        for k in [k for k in cache if abs(k-i)>2]: del cache[k]
        cache[i]=Shot(i)
    return cache[i]
N=len(S)
def frame(t,grain=True):
    global GR
    # strip position, measured in shots: -1.6 is off screen right, N+.7 off left
    if t<ST[0]+2.4: pos=-1.5+1.5*ease((t-ST[0])/2.4)
    else:
        i=max(k for k in range(N) if ST[k]<=t); pos=i-1+ease((t-ST[i])/SL) if i else 0
    if t>=LAST: pos=N-1+1.7*ease((t-LAST)/2.4)
    on=ST[0]<=t<LAST+2.4
    fr=(BASE if on else PAPER).copy()
    if on:
        e=min(1,(t-ST[0])/1.5,(LAST+2.4-t)/1.5)
        if e<1: fr=np.asarray(Image.blend(Image.fromarray(PAPER),Image.fromarray(BASE),max(0,e))).copy()
        X=lambda k:int(round(PX+(k-pos)*PITCH))
        off=int(round(pos*PITCH))
        L=max(0,X(0)-16); R=min(W,X(N-1)+PW+16)
        if R>L:
            s0=(L-X(0)+16)%PITCH; fr[BT:BB,L:R]=BAND[:,s0:s0+R-L]
        for k in range(N):
            x=X(k)
            if x>=W or x+PW<=0: continue
            g=shot(k).get(t); a,b=max(0,-x),min(PW,W-x); pic=TINT[g[:,a:b]]
            q=max(.42,1-.58*abs(k-pos)); 
            if q<.999: pic=((pic.astype(np.uint16)*int(q*256))>>8).astype(np.uint8)
            fr[PY:PY+PH,x+a:x+b]=pic
        for k in range(N):
            if TL[k]:
                a=ST[k]+(2.2 if k==0 else SL*.75); b=END_OF[k]+.15
                if S[k][1]=='NIGHT': b=OPEN+.6
                if a<t<b: ink(fr,TL[k],min(1,(t-a)/.6)*min(1,(b-t)/.45))
    n=N-2                                       # the night opens to the whole screen, then closes
    o=ease((t-OPEN)/3.2)*(1-ease((t-CLOSE)/2.4))
    if o>0:
        w=PW+(W-PW)*o; h=PH+(H-PH)*o; w,h=int(round(w/2))*2,int(round(h/2))*2
        x=(W-w)//2; y=int(round(PY*(1-o))); g=Image.fromarray(shot(n).raw(t))
        fr[y:y+h,x:x+w]=TINT[np.asarray(g.resize((w,h),Image.BICUBIC))]
    ink(fr,TT,min(1,(t+.4)/.8)*min(1,(T0+.1-t)/.9)); ink(fr,TS,min(1,(t-.5)/.9)*min(1,(T0+.1-t)/.9))
    a=LAST+1.9
    if t>a: ink(fr,EL,min(1,(t-a)/1)); ink(fr,ES,.75*min(1,max(0,(t-a-1)/1)))
    if grain:
        if GR is None:
            r=np.random.default_rng(3); GR=[np.clip(np.rint(r.normal(0,2.6,(H,W,1))),-9,9).astype(np.int16) for _ in range(6)]
        fr=np.clip(fr+GR[int(t*FPS)*5%6 if int(t*FPS)%7 else 2],0,255).astype(np.uint8)
    f=min(1,(TOTAL-t)/1.6)
    if f<1: fr=((fr.astype(np.uint16)*int(max(0,f)*256))>>8).astype(np.uint8)
    return fr
if __name__=='__main__':
    m=sys.argv[1]
    if m=='plan': print([round(x,2) for x in ST],LAST)
    if m=='stills':
        ts=[1.8,ST[0]+1.2]+[(ST[i]+END_OF[i])/2+.6 for i in range(N)]+[OPEN+1.6,OPEN+7,CLOSE+1.2,LAST+1.0,176.5]
        ts.sort(); im=Image.new('RGB',(5*480,-(-len(ts)//5)*270))
        for i,t in enumerate(ts): im.paste(Image.fromarray(frame(t)).resize((480,270)),(i%5*480,i//5*270))
        im.save('/tmp/w/stills.jpg',quality=90); Image.fromarray(frame(ST[3]+3)).save('/tmp/w/one.jpg',quality=92)
    if m=='part':
        k,n=int(sys.argv[2]),int(sys.argv[3]); T=int(TOTAL*FPS); a,b=T*k//n,T*(k+1)//n
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-threads','2','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-color_range','tv',f'/tmp/w/out/p{k}.mp4'],stdin=subprocess.PIPE)
        for j in range(a,b): p.stdin.write(frame(j/FPS))
        p.stdin.close(); p.wait(); print('part',k,'done')
