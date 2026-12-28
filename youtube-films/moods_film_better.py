"""Moods and fleeting moments: 16:9 film. usage: moods.py stills | part K N | plan"""
import sys,os,subprocess,numpy as np,cv2
cv2.setNumThreads(1)
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
W,H,FPS=1920,1080,24
PW,PH,PITCH,HOLE=1216,684,1248,52
BT,MARG=52,50; PY=BT+MARG; BB=PY+PH+MARG; PX=(W-PW)//2
SER='/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf'
INT='/usr/share/fonts/opentype/inter/Inter-%s.otf'
INK=np.array((34,30,28)); FILM=(24,20,17); AMB=(214,150,62); RED=(178,40,34)
P='/mnt/project-files/IMG_%s.jpeg'; V='/tmp/w/v/%s.mp4'
# (seconds, source, start | (cx,cy,width), slow, gamma, lines)
S=[   # ... last item: seconds after the slide when the picture opens to the whole screen
(7.0,'0178',(.5,.50,.92),0,.80,["Some images are not pictures.","They are weather."],None),
(10.5,'122af79e',4,.8,1,["A mood arrives","before any story."],3.3),
(6.0,'0120',(.42,.36,.80),0,.80,["The first light","on a cold morning."],None),
(6.0,'7538ced9',3,.8,1,["A bridge going by,","as if it were the one travelling."],None),
(6.0,'0177',(.5,.58,.95),0,.62,["A sky that waits","when everything is over."],None),
(6.0,'0167',(.5,.42,1),0,.85,["Stones keep still,","so the clouds can move."],None),
(6.0,'bde6a7cc',0,.8,1,["Rain that begins","without asking."],None),
(9.0,'1d919900',8,.8,1,None,.7),
(6.0,'1d919900',35.5,.8,1,["A tree","you will not see again."],None),
(6.0,'1d919900',44,.8,1,["Behind the glass,","the world is already a memory."],None),
(6.0,'716dfd70',1,.8,1,["Light does not live on the water.","It only visits."],None),
(9.0,'716dfd70',13,.8,1,None,.7),
(6.0,'bb4d21ae',6,.8,1,["Under every tree,","another tree is trembling."],None),
(6.0,'0162',(.42,.355,.8),0,1,["A cup, still warm,","and no one in the room."],None),
(6.0,'0161',(.5,.62,.9),0,1,["A window that kept the tree","and forgot the street."],None),
(5.0,'0160',(.5,.45,1),0,1,None,None),
(10.5,'0121',(.55,.40,.95),0,.80,["The same sun,","leaving."],3.3),
(6.0,'0147',(.5,.45,1),0,.75,["A path lit for someone","who is late."],None),
(0,'NIGHT',128,1,1,["A long night,","lights on wet ground."],5.5),
(0,'0179',(.5,.50,.92),0,.9,["Moments that last","only as long as we look."],None),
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
ST=plan(); END_OF=ST[1:]+[LAST]
def opening(i):
    o=S[i][6]
    if o is None: return None
    return (OPEN,3.2,CLOSE,2.4) if S[i][1]=='NIGHT' else (ST[i]+SL+o,1.9,END_OF[i]-2.0,1.8)
def ease(x): x=min(1,max(0,x)); return x*x*x*(x*(6*x-15)+10)
def curve(a):
    lo,hi=np.percentile(a,(.6,99.4)); return np.clip((np.arange(256)-lo)/max(60,hi-lo),0,1)
_x=np.arange(256)/255.; _c=_x+.035*np.sin(2*np.pi*(_x-.5))
TINT=np.stack([np.clip(255*(b+_c*k+d*np.sin(np.pi*_x)),0,255) for b,k,d in ((.030,.935,.018),(.031,.905,.006),(.036,.835,-.012))],1).astype(np.uint8)
def film(g):                      # halation: bright light bleeds softly, edges fall away a little
    h,w=g.shape; q=cv2.resize(g,(w//4,h//4),interpolation=cv2.INTER_AREA)
    q=cv2.GaussianBlur(cv2.subtract(q,150),(0,0),9*w/1216)
    return cv2.addWeighted(g,1,cv2.resize(q,(w,h),interpolation=cv2.INTER_LINEAR),.55,0)
def clipfile(i): return f'/tmp/w/raw/{i}.gray'
def size(i): return (W,H) if S[i][6] is not None else (PW,PH)
def extract(i):
    src,a=S[i][1:3]; w,h=size(i); night=src=='NIGHT'; fn='/tmp/w/rain.mp4' if night else V%src
    n=int((END_OF[i]+SL+.1-ST[i])*FPS)+2
    vf=('' if night else f'fps=30,setpts=N/{FPS}/TB,')+f'hqdn3d=3:2:6:6,scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h},cas=.45,format=gray'
    subprocess.run(['ffmpeg','-v','error','-y','-threads','1','-ss',str(a),'-i',fn,'-vf',vf,'-r',str(FPS),'-frames:v',str(n),'-f','rawvideo',clipfile(i)],check=True)
    got=os.path.getsize(clipfile(i))//(w*h)
    print(i,src,got,n,'SHORT' if got<n-2 else '')
class Shot:
    def __init__(s,i):
        _,src,a,slow,g,_,_=S[i]; s.i=i; s.t=ST[i]; s.e=END_OF[i]+SL+.1; s.photo=not slow; s.w,s.h=size(i)
        if s.photo:
            im=ImageOps.exif_transpose(Image.open(P%src)).convert('L'); cx,cy,fw=a; iw,ih=im.size
            cw=iw*fw; ch=cw*9/16; x=min(max(0,cx*iw-cw/2),iw-cw); y=min(max(0,cy*ih-ch/2),ih-ch)
            s.bw,s.bh=(2560,1440) if s.w==W else (1700,956)
            im=im.crop((int(x),int(y),int(x+cw),int(y+ch))).resize((s.bw,s.bh),Image.LANCZOS)
            im=im.filter(ImageFilter.UnsharpMask(1.6,45,3))
            s.im=im.point(list(map(int,(curve(np.asarray(im))**g*235))))
        else:
            s.v=np.memmap(clipfile(i),np.uint8,'r').reshape(-1,s.h,s.w)
            s.lut=np.arange(256,dtype=np.uint8) if src=='NIGHT' else (curve(np.asarray(s.v[::12,::2,::2]))**g*235).astype(np.uint8)
    def raw(s,t):
        u=min(max(t,s.t),s.e)
        if s.photo:
            k=(u-s.t)/(s.e-s.t); z=1.0+.055*(k if s.i%2 else 1-k); cw,ch=s.bw/z,s.bh/z
            dx=(s.bw-cw)*(.5+(.35*(k-.5)*(1 if s.i%3 else -1)))
            return np.asarray(s.im.resize((s.w,s.h),Image.BICUBIC,box=(dx,(s.bh-ch)/2,dx+cw,(s.bh+ch)/2)))
        return s.lut[s.v[min(len(s.v)-1,int(round((u-s.t)*FPS)))]]
    def get(s,t):
        g=s.raw(t); return cv2.resize(g,(PW,PH),interpolation=cv2.INTER_AREA) if s.w!=PW else g
def tracked(d,cx,y,t,fo,fill,tr=.3):
    w=sum(d.textlength(c,font=fo) for c in t)+tr*fo.size*(len(t)-1); x=cx-w/2
    for c in t: d.text((x,y),c,font=fo,fill=fill); x+=d.textlength(c,font=fo)+tr*fo.size
def F(n,s): return ImageFont.truetype(n if '/' in n else INT%n,s)
def make_paper():
    r=np.random.default_rng(7); q=r.normal(0,1,(H//4,W//4)); q=Image.fromarray(((q-q.min())/np.ptp(q)*255).astype(np.uint8)).resize((W,H),Image.BICUBIC)
    q=np.asarray(q,np.float32)/255; fib=Image.new('L',(W,H)); d=ImageDraw.Draw(fib)
    for _ in range(900):
        x,y,a,l=r.uniform(0,W),r.uniform(0,H),r.uniform(0,np.pi),r.uniform(9,70)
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
d.ellipse([W/2-6,1038,W/2+6,1050],fill=RED); BASE=np.asarray(BASE)
BAND=Image.new('RGB',(PITCH,BB-BT),FILM); d=ImageDraw.Draw(BAND)
for x in range(12,PITCH,HOLE):
    for y in (9,BB-BT-37): d.rounded_rectangle([x,y,x+28,y+28],radius=5,fill=(236,229,214))
for x in range(60,PITCH,312):
    d.text((x,35),'SILENCE IN FRAMES',font=F('Medium',11),fill=AMB)
BAND=np.tile(np.asarray(BAND),(1,3,1))
TL=[s[5] and lines(s[5],50,62,BB+38) for s in S]
TT=lines(['Moods'],190,0,350)
TS=mask(lambda d:tracked(d,W/2,590,'AND  FLEETING  MOMENTS',F('ExtraLight',34),255,.34))
EL=lines(['We cannot keep them.','We can only look,','and let them stay a little longer.'],66,92,340)
ES=mask(lambda d:(tracked(d,W/2,690,'SILENCE  IN  FRAMES   ·   REERAA',F('ExtraLight',25),255,.3),
                  tracked(d,W/2,748,'FILM, PHOTOGRAPHS AND MUSIC BY REERAA   ·   LUMIÈRE DANS LA PÉNOMBRE',F('ExtraLight',21),255,.16)))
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
            g=shot(k).get(t); a,b=max(0,-x),min(PW,W-x); pic=TINT[film(g)[:,a:b]]
            q=max(.42,1-.58*abs(k-pos)); 
            if q<.999: pic=((pic.astype(np.uint16)*int(q*256))>>8).astype(np.uint8)
            fr[PY:PY+PH,x+a:x+b]=pic
        for k in range(N):
            if TL[k]:
                a=ST[k]+(2.2 if k==0 else SL*.75); b=END_OF[k]+.15
                
                if opening(k): b=opening(k)[0]+.5
                if a<t<b: ink(fr,TL[k],min(1,(t-a)/.6)*min(1,(b-t)/.45))
    for n in range(N):                          # some moments open to the whole screen, then close again
        op=opening(n)
        if not op or not op[0]<t<op[2]+op[3]: continue
        o=ease((t-op[0])/op[1])*(1-ease((t-op[2])/op[3]))
        if o>0:
            w,h=int(round((PW+(W-PW)*o)/2))*2,int(round((PH+(H-PH)*o)/2))*2
            x=(W-w)//2; y=min(H-h,int(round(PY*(1-o))))
            g=shot(n).raw(t); g=g if w==W else cv2.resize(g,(w,h),interpolation=cv2.INTER_AREA)
            fr[y:y+h,x:x+w]=TINT[film(g)]
    ink(fr,TT,min(1,(t+.4)/.8)*min(1,(T0+.1-t)/.9)); ink(fr,TS,min(1,(t-.5)/.9)*min(1,(T0+.1-t)/.9))
    a=LAST+1.9
    if t>a: ink(fr,EL,min(1,(t-a)/1)); ink(fr,ES,.75*min(1,max(0,(t-a-1)/1)))
    if grain:
        if GR is None:
            r=np.random.default_rng(3); GR=[np.rint(cv2.GaussianBlur(r.normal(0,1,(H,W)).astype(np.float32),(0,0),.75)*7.5).astype(np.int16)[...,None] for _ in range(6)]
        fr=np.clip(fr+GR[int(t*FPS)*5%6 if int(t*FPS)%7 else 2],0,255).astype(np.uint8)
    f=min(1,(TOTAL-t)/1.6)
    if f<1: fr=((fr.astype(np.uint16)*int(max(0,f)*256))>>8).astype(np.uint8)
    return fr
if __name__=='__main__':
    m=sys.argv[1]
    if m=='plan': print([round(x,2) for x in ST],LAST)
    if m=='list': print(*[i for i in range(N) if S[i][3]])
    if m=='extract': extract(int(sys.argv[2]))
    if m=='stills':
        ts=[1.8,ST[0]+1.2]+[(ST[i]+min(END_OF[i],(opening(i) or [1e9])[0]))/2+.6 for i in range(N)]+[(opening(i)[0]+.2+opening(i)[2])/2+.9 for i in range(N) if opening(i)]+[opening(1)[0]+.9,LAST+1,176.5]
        ts.sort(); im=Image.new('RGB',(5*480,-(-len(ts)//5)*270))
        for i,t in enumerate(ts): im.paste(Image.fromarray(frame(t)).resize((480,270)),(i%5*480,i//5*270))
        im.save('/tmp/w/stills2.jpg',quality=90); Image.fromarray(frame(ST[3]+3)).save('/tmp/w/one2.jpg',quality=92); Image.fromarray(frame(opening(7)[0]+3)).save('/tmp/w/full2.jpg',quality=92)
    if m=='part':
        k,n=int(sys.argv[2]),int(sys.argv[3]); T=int(TOTAL*FPS); a,b=T*k//n,T*(k+1)//n
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-threads','1','-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p',f'/tmp/w/out2/p{k}.mp4'],stdin=subprocess.PIPE)
        for j in range(a,b): p.stdin.write(frame(j/FPS))
        p.stdin.close(); p.wait(); print('part',k,'done')
