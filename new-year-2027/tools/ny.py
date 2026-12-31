import sys,cv2,numpy as np,subprocess
from PIL import Image,ImageOps,ImageDraw,ImageFont
W,H,FPS,D=1080,1920,30,28.5;NF=int(D*FPS)
BG=np.array([13,12,11],np.float32);CREAM=np.array([233,226,211],np.float32);AMB=np.array([224,168,90],np.float32)
PX,PY,CW,CH=71,35,63,28;X0,Y0=(W-(12*PX-8))//2,330
GW,GH=12*PX-8,31*PY-7
F={int(l.split()[0]):l.split()[1] for l in open('idx.txt')}
OWN=[108,109,110,111,113,114,115,116,117,119,120,121,122,123,124,125,126,127,129,137,147,148,149,157,159,160,161,162,163,164,165,166,167,168,169,170,171,177,178,180,182,185,186,220,222,223,224,225,226,227,230,231,236,237,238,239,240]
DAYS=[31,28,31,30,31,30,31,31,30,31,30,31]
cells=[(X0+m*PX,Y0+d*PY) for m in range(12) for d in range(DAYS[m])];N=len(cells);assert N==365
def s(t,a,b):
    x=min(1,max(0,(t-a)/(b-a)));return x*x*x*(x*(6*x-15)+10)
def duo(g):
    g=g[...,None];a=np.array([26,17,12],np.float32);b=np.array([196,128,62],np.float32);c=np.array([250,230,192],np.float32)
    return np.where(g<.55,a+(b-a)*g/.55,b+(c-b)*(g-.55)/.45)
def load(i,n=900):
    im=Image.open(F[i]);im.draft('RGB',(n,n));im=ImageOps.exif_transpose(im).convert('RGB');im.thumbnail((n,n));return np.asarray(im,np.float32)
def tiles():
    rng=np.random.default_rng(27);P=[load(i) for i in OWN];out=[]
    order=[]
    while len(order)<N:
        p=rng.permutation(len(P))
        while order and len(set(p[:12])&set(order[-12:])):p=rng.permutation(len(P))
        order+=list(p)
    # no same photo beside itself in the next month
    for d in range(N):
        for tr in range(50):
            if any(e>=0 and abs(e-d)<=33 and order[e]==order[d] for e in range(max(0,d-33),d)):order[d]=int(rng.integers(len(P)))
            else:break
        a=P[order[d]];h,w=a.shape[:2];r=CW/CH
        cw=min(w,h*r)*rng.uniform(.6,.98);ch=cw/r;x=rng.uniform(0,w-cw);y=rng.uniform(.1,.9)*(h-ch)
        c=cv2.resize(a[int(y):int(y+ch),int(x):int(x+cw)],(CW,CH),interpolation=cv2.INTER_AREA)
        g=c@np.array([.299,.587,.114],np.float32);lo,hi=np.percentile(g,3),np.percentile(g,98);g=np.clip((g-lo)/max(hi-lo,25),0,1)
        k=rng.choice([.5,.72,.95],p=[.3,.4,.3]);out.append(np.clip(duo(g)*.78+c*.22,0,255)*k)
    return out
T=tiles()
B=np.asarray(ImageOps.exif_transpose(Image.open('th/IMG_0121.jpeg')).convert('RGB'),np.float32)
B=cv2.resize(B,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA) # 1512x2016
B=np.clip((B/255)**.86*1.08,0,1)*255
B[...,1]*=1-.13*np.clip((B[...,0]-B[...,2])/200,0,1)
SX,SY=985,815 # sun
def sun(x,y,w,h,z=1.0):
    """window rect showing the sun photo, sun kept in it"""
    k=min(1050/w,1330/h)/z if h/w>1330/1050 else 1050/w/z   # source px per screen px
    fx,fy=.5,.56
    M=np.float32([[1/k,0,x+w*fx-SX/k],[0,1/k,y+h*fy-SY/k]])
    m=cv2.warpAffine(np.ones(B.shape[:2],np.float32),M,(W,H))
    big=cv2.warpAffine(B,M,(W,H),flags=cv2.INTER_AREA if k>1 else cv2.INTER_CUBIC)
    yy=np.clip(np.minimum(np.arange(H)-y+.5,y+h-np.arange(H)-.5),0,1);xx=np.clip(np.minimum(np.arange(W)-x+.5,x+w-np.arange(W)-.5),0,1)
    return big,(yy[:,None]*xx[None]).astype(np.float32)*m
def font(it,sz,w):
    f=ImageFont.truetype('CormorantGaramond-Italic%5Bwght%5D.ttf' if it else 'CormorantGaramond%5Bwght%5D.ttf',sz);f.set_variation_by_axes([w]);return f
def layer(txt,sz,y,w=500,it=True,x=W/2,anchor='mm',sp=0):
    im=Image.new('L',(W,H));d=ImageDraw.Draw(im);f=font(it,sz,w)
    if sp:
        tw=sum(f.getlength(c)+sp for c in txt)-sp;cx=x-tw/2 if anchor=='mm' else (x-tw if anchor=='rm' else x)
        for c in txt:d.text((cx,y),c,font=f,fill=255,anchor='lm');cx+=f.getlength(c)+sp
    else:d.text((x,y),txt,font=f,fill=255,anchor=anchor)
    return np.asarray(im,np.float32)/255
TY=1492
PAGE=layer('SILENCE IN FRAMES',25,276,600,False,X0,'lm',4)
Y26=layer('2026',46,272,600,False,X0+GW,'rm',3);Y27=layer('2027',46,272,600,False,X0+GW,'rm',3)
LH=70
def two(a,b,a0,a1,b0,b1):return [(layer(a,62,TY),a0,a1,b0,b1),(layer(b,62,TY+LH),a0+.35,a1+.35,b0,b1)]
WORDS=(two('Years do not end only','because the days pass.',-2,-1,4.4,5.2)+two('Sometimes something in us ends','without having a date.',5.4,6.2,10.0,10.7)
 +two('Perhaps the real beginning','is not in the calendar,',11.6,12.4,15.6,16.3)+two('but when we no longer have to stay','who we became to survive.',16.5,17.3,21.4,22.1)
 +two('For all that I have','not yet become.',22.6,23.4,27.3,27.9))
DIM=np.array([24,21,18],np.float32);EDGE=np.array([58,49,40],np.float32)
def cl(d):  # closing time of day d
    p=(d+.5)/364;lo,hi=0.,1.
    for _ in range(24):
        m=(lo+hi)/2
        if .35*m+.65*m*m*(3-2*m)<p:lo=m
        else:hi=m
    return 1.7+lo*7.6
C=[cl(d) for d in range(364)]
rg=np.random.default_rng(3);GR=[cv2.resize(rg.normal(0,1,(H//2,W//2)).astype(np.float32),(W,H))*2.6 for _ in range(8)]
gl=np.mgrid[0:H,0:W].astype(np.float32)
def base(t):
    o=np.tile(BG,(H,W,1));f=o.copy()
    first=t>22.9
    for d,(x,y) in enumerate(cells):
        if d<364:
            on=1-s(t,C[d],C[d]+.45)
            on=max(on,s(t,26.7+1.1*(d%31+d//31*1.5)/50,27.05+1.1*(d%31+d//31*1.5)/50)) if not(first and d==0) else 1.
        else:
            on=1. if t<11.1 else s(t,27.9,28.2)
        r=o[y:y+CH,x:x+CW];r[:]=EDGE;r[1:-1,1:-1]=DIM
        if on>0:
            tl=T[d]
            r[:]=r*(1-on)+tl*on
    return o
def mini():  # the sun photo as small tiles for day 365 and day 1
    x,y=cells[364];b,m=sun(x,y,CW,CH);T[364]=b[y:y+CH,x:x+CW].copy()
mini()
FIRST0=T[0].copy()
def frame(k):
    t=k/FPS
    # day 1 shows the sun after the shrink, then melts back to its own photo in the loop
    T[0]=FIRST0*s(t,27.6,28.3)+T[364]*(1-s(t,27.6,28.3)) if t>22.9 else FIRST0
    o=base(t)
    if 11.0<=t<23.0:
        g=s(t,11.1,14.2) if t<18 else 1-s(t,20.6,23.0)
        x,y=cells[364] if t<18 else cells[0]
        a=(1-g)*np.array([x,y,CW,CH],float)+g*np.array([X0,Y0,GW,GH],float)
        o=o*(1-.0*g);b,m=sun(*a,z=1+.05*(t-11)/12);o=o*(1-m[...,None])+b*m[...,None]
    elif t<11.0 or t>=23.0:
        x,y=cells[364] if t<11.0 else cells[0]
        # soft lamp glow around the only light left
        gA=(s(t,8.2,10.0)*(1-s(t,10.7,11.0)) if t<11.0 else s(t,23.0,23.6)*(1-s(t,26.6,27.4)))*(.85+.15*np.sin(t*2.2))
        if gA>.01:
            r=np.hypot((gl[1]-x-CW/2)/1.5,gl[0]-y-CH/2);h=np.exp(-(r/62)**2)*.20*gA;h[y:y+CH,x:x+CW]=0
            o=o+h[...,None]*AMB
    yr=s(t,16.4,17.5)*(1-s(t,27.5,28.4))
    o+=(CREAM-o)*(PAGE*.62)[...,None]
    o+=(AMB-o)*(Y26*(1-yr)**1.5+Y27*yr**1.5).clip(0,1)[...,None]
    for L,a0,a1,b0,b1 in WORDS:
        al=s(t,a0,a1)*(1-s(t,b0,b1))
        if t>27.7 and (L is WORDS[0][0] or L is WORDS[1][0]):al=s(t,27.75,28.45)
        if al>0:o+=(CREAM-o)*(L*al*.97)[...,None]
    o+=GR[k%8][...,None]
    return np.clip(o,0,255).astype(np.uint8)
if __name__=='__main__':
    a=sys.argv[1]
    if a=='s':
        ts=[0,4,7.5,10.5,12.6,14.8,19,21.7,25,27.3];S=Image.new('RGB',(5*432,2*768))
        for j,t in enumerate(ts):S.paste(Image.fromarray(frame(int(t*FPS))).resize((432,768),Image.LANCZOS),(j%5*432,j//5*768))
        S.save('st.jpg',quality=90);Image.fromarray(frame(0)).save('f0.png')
    else:
        w=int(a);cv2.setNumThreads(1)
        p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-threads','1','-preset','medium','-crf','20','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv',f'p{w}.mp4'],stdin=subprocess.PIPE)
        for k in range(NF*w//4,NF*(w+1)//4):p.stdin.write(frame(k).tobytes())
        p.stdin.close();sys.exit(p.wait())
