import cv2,numpy as np,subprocess,sys
from multiprocessing import Pool
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
W,H,FPS,T=1080,1920,30,14.4
SONG='a/Erosion of Silence.mp3';SS=210.12
CX,CY=327.,109.5; SX,SY=540.,800.; Z0=7.
TW,TH=828,424
def ss(a,b,x): x=np.clip((x-a)/(b-a),0,1); return x*x*(3-2*x)
# --- zoom curve: slow, then falling away from the wall, then slow again so the end speed equals the start speed
ts=np.arange(int(T*FPS)+1)/FPS
bump=ss(2.9,6.6,ts)*(1-ss(9.5,11.5,ts))
OCT=np.log2(370.); base_v=.13; A=(OCT-base_v*T)/(bump[:-1].sum()/FPS)
Z=Z0*2**-(np.concatenate([[0],np.cumsum((base_v+A*bump)[:-1])/FPS])); ZE=Z[-1]
# --- split the photo into unlit wall and light
def build():
    im=cv2.imread('sr.png')[...,::-1].astype(np.float32)/255
    im=cv2.resize(im,(TW*4,466*4)); h=TH*4; ov=40*4
    a=np.linspace(0,1,ov)[:,None,None]; out=im[:h].copy(); out[:ov]=im[h:h+ov]*(1-a)+out[:ov]*a
    yc=cv2.cvtColor(out,cv2.COLOR_RGB2YCrCb); 
    B=np.maximum(out[...,2],.8*cv2.GaussianBlur(out[...,2],(0,0),30)); ref=out[1300:1690,1500:2200].reshape(-1,3).mean(0); r=ref/ref[2]
    wall=np.minimum(out,(B[...,None]*r*1.12)); light=np.clip(out-wall,0,1).max(-1)
    X=np.arange(TW*4)/4; Y=np.arange(h)[:,None]/4
    ol=out.max(-1); tex=np.clip(ol/(cv2.GaussianBlur(ol,(0,0),14)+.01),.6,1.2)
    brick=(ss(341,346,X)[None]*ss(50,70,Y)*(1-ss(185,200,Y)))[...,None]
    wall=np.maximum(wall,ref*.6*tex[...,None]*brick)
    m=ss(285,312,X)*(1-ss(470,560,X))
    m=m[None]*(1-ss(306,322,Y)); wall=out*(1-m[...,None])+wall*m[...,None]
    light=light*m; up=1-ss(195,215,Y); g1=light*up; g2=light*(1-up)*(1-ss(330,345,Y))
    yc=cv2.cvtColor(wall.astype(np.float32),cv2.COLOR_RGB2YCrCb)
    for c in (1,2): yc[...,c]=cv2.GaussianBlur(cv2.medianBlur(yc[...,c].astype(np.float32),5),(0,0),9)*.6+.2
    wall=np.clip(cv2.cvtColor(yc,cv2.COLOR_YCrCb2RGB),0,1)*np.array([.96,.97,1.08],np.float32)
    g=[np.clip(g1*1.05,0,1),np.clip(g2*1.7,0,1)]
    P=[[(314,360,323,422),(326,362,336,423)],
       [(42,54,69,118),(74,54,94,117)],[(43,196,66,259),(71,196,92,258)],[(42,338,66,398),(73,338,92,397)],
       [(614,102,626,155),(629,105,640,157),(651,110,662,160),(666,113,674,163)],
       [(621,241,627,299),(630,242,640,301),(656,248,661,305),(665,250,676,309)],
       [(617,375,625,438),(631,377,641,441),(652,383,661,444),(667,386,676,446)]]
    rng=np.random.default_rng(3); lum=out.max(-1)
    for k,ps in enumerate(P):
        M=np.zeros((h+200,TW*4),np.float32)
        for x0,y0,x1,y1 in ps: M[int(y0*4):int(y1*4),int(x0*4):int(x1*4)]=1
        M=M[:h]; M=cv2.GaussianBlur(M,(0,0),2.2)
        y0,y1=ps[0][1],ps[0][3]; grad=1.0-.45*np.clip((Y-y0)/(y1-y0),0,1)
        fold=np.interp(X,np.arange(0,TW,3),rng.uniform(.72,1,TW//3))[None]
        tex=np.clip(lum/(cv2.GaussianBlur(lum,(0,0),40)+.02),.55,1.25)
        q=cv2.resize(M,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA)
        glow=cv2.GaussianBlur(q,(0,0),7)*.20+cv2.GaussianBlur(q,(0,0),24)*.16
        g.append(np.clip(M*grad*fold*tex+cv2.resize(glow,(TW*4,h))*(1-M)*(.4+1.6*lum),0,1))
    np.savez('tile.npz',wall=wall.astype(np.float32),g=np.stack(g).astype(np.float32))
def mips():
    d=np.load('tile.npz'); w,g=d['wall'],d['g']; out={}
    for m,(a,b) in {4:(3312,1696),2:(1656,848),1:(828,424),.5:(414,212),.25:(207,106),.125:(104,53),.0625:(52,26)}.items():
        out[m]=(cv2.resize(w,(a,b),interpolation=cv2.INTER_AREA),np.stack([cv2.resize(x,(a,b),interpolation=cv2.INTER_AREA) for x in g]))
    return out
WX=np.array([327,326,325,68,68,67,644,648,647.]); WY=np.array([110,263,391,86,227,367,133,275,410.])
SIN='/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf'; INT='/usr/share/fonts/opentype/inter/Inter-Light.otf'
def text(lines,small=None,sign=None):
    L=Image.new('L',(W,H),0);d=ImageDraw.Draw(L);f=ImageFont.truetype(SIN,84);y=1190
    if small:
        fs=ImageFont.truetype(INT,34);s=small;w=sum(d.textlength(c,font=fs)+7 for c in s)-7;x=(W-w)/2
        for c in s: d.text((x,y-68),c,font=fs,fill=215);x+=d.textlength(c,font=fs)+7
    for l in lines: d.text(((W-d.textlength(l,font=f))/2,y),l,font=f,fill=255);y+=100
    if sign:
        fs=ImageFont.truetype(INT,24);w=sum(d.textlength(c,font=fs)+8 for c in sign)-8;x=(W-w)/2
        for c in sign: d.text((x,y+34),c,font=fs,fill=165);x+=d.textlength(c,font=fs)+8
    a=np.asarray(L).astype(np.float32)/255
    q=cv2.resize(a,(270,480),interpolation=cv2.INTER_AREA)
    s=np.clip(cv2.GaussianBlur(q,(0,0),5)*2.0+cv2.GaussianBlur(q,(0,0),18)*1.8,0,1)
    return a[...,None],cv2.resize(s,(W,H))[...,None]
def init():
    global MP,TX,VIG,GR,TG
    MP=mips()
    TX=[(-1,3.1,text(["You think you're","the only one awake."],'3:07 AM')),
        (3.98,6.3,text(['Then another light','comes on.'])),
        (6.9,10.3,text(['Every window is someone',"who can't sleep either."])),
        (11.12,13.95,text(['You were never','the only light.'],sign='Reeraa'))]
    y,x=np.mgrid[0:H,0:W].astype(np.float32); VIG=np.clip(1.08-.42*(((x-540)/760)**2+((y-880)/1300)**2),.35,1)[...,None]
    r=np.random.default_rng(1); GR=[cv2.GaussianBlur(r.normal(0,1,(H+64,W+64)).astype(np.float32),(0,0),.8)*9 for _ in range(3)]
    t=MP[4][1][0]; TG=cv2.GaussianBlur(t,(0,0),2)
def scene(t,z,fi,first=False):
    m=[k for k in sorted(MP) if k>=z*.999]; m=m[0] if m else 4
    wall,g=MP[m]; h,w=wall.shape[:2]; mx,my=w/TW,h/TH
    hw=max(SX,W-SX)/z*1.06+60/z; hh=max(SY,H-SY)/z*1.04+40/z
    x0,x1=int(np.floor((CX-hw)*mx)),int(np.ceil((CX+hw)*mx)); y0,y1=int(np.floor((CY-hh)*my)),int(np.ceil((CY+hh)*my))
    tx0,tx1=x0//w,(x1-1)//w; ty0,ty1=y0//h,(y1-1)//h
    can=np.empty((y1-y0,x1-x0,3),np.float32)
    # window states
    I=np.arange(tx0,tx1+1);J=np.arange(ty0,ty1+1); mir=(I%2==1)
    wx=I[:,None]*TW+np.where(mir[:,None],TW-WX,WX); wy=J[:,None]*TH+WY
    k=np.arange(9)
    def rnd(s): 
        v=np.sin((I[None,:,None]*127.1+J[:,None,None]*311.7+k*74.7+s*53.3))*43758.5453; return v-np.floor(v)
    u=rnd(1);c=rnd(2);b=rnd(3)
    dens=.16*ss(4.3,7.0,t)+.34*ss(6.9,9.3,t)+.35*ss(8.8,10.8,t); M=ss(9.6,11.2,t)
    # target: the opening frame itself, seen at the scale of the whole wall
    px=CX+(wx-CX)*ZE/Z0; py=CY+(wy-CY)*ZE/Z0
    Tt=cv2.remap(TG,np.repeat((px[None]*4).astype(np.float32),len(J),0).reshape(len(J),-1),
        np.repeat((py[:,None]*4).astype(np.float32),len(I),1).reshape(len(J),-1),cv2.INTER_LINEAR,borderValue=0).reshape(len(J),len(I),9)
    pane=ss(.62,.86,Tt); p=dens*(1-M)+M*np.clip(pane*1.1+(1-pane)*Tt*.62+.012,0,1)
    st=np.clip((p-u)/.035,0,1)*(.55+.45*b)
    st=st*(1-M)+M*st*(.42+.9*pane+.25*Tt)
    tv=(c<.07); st=np.where(tv,st*(.7+.3*np.sin(t*9+u*60)*np.sin(t*5.3+b*40)),st)
    col=np.empty(st.shape+(3,),np.float32); col[:]=(1.0,.70,.24)
    col[c>.40]=(1.0,.60,.26); col[c>.66]=(1.0,.80,.52); col[c>.88]=(1.0,.48,.22); col[tv]=(.45,.68,1.0)
    col=col*(1-.55*M)+np.array([1.,.68,.16])*.55*M
    if ty0<=0<=ty1 and tx0<=0<=tx1:
        a=(-ty0,-tx0); st[a][0]=1; col[a][0]=(1.0,.69,.13)
        st[a][1]=max(st[a][1]*(t>5),ss(3.98,4.10,t)*.95); col[a][1]=(1.0,.60,.2)
        if M>0: pass
    lz=-np.log2(z); gain=1+1.3*ss(.5,3.2,lz)+5.2*ss(3.2,5.6,lz)
    if t>=11.0: gain*=1+.7*ss(11.0,11.14,t)*np.exp(-max(0,t-11.14)*1.6)
    amb=.92-.3*ss(1,4.5,lz)
    E=st[...,None]*col*gain
    for a,j in enumerate(J):
        for q,i in enumerate(I):
            X0,X1=max(x0,i*w),min(x1,(i+1)*w); Y0,Y1=max(y0,j*h),min(y1,(j+1)*h)
            if X0>=X1 or Y0>=Y1: continue
            lx0,lx1,ly0,ly1=X0-i*w,X1-i*w,Y0-j*h,Y1-j*h
            sl=slice(w-lx1,w-lx0) if mir[q] else slice(lx0,lx1)
            o=wall[ly0:ly1,sl]*amb
            on=np.nonzero(st[a,q]>.004)[0]
            if len(on): o=o+np.tensordot(g[on,ly0:ly1,sl],E[a,q,on].astype(np.float32),axes=(0,0))
            can[Y0-y0:Y1-y0,X0-x0:X1-x0]=o[:,::-1] if mir[q] else o
    # exact sub-pixel scale plus a slow roll
    ro=np.deg2rad(2.6)*np.sin(np.pi*ss(2.5,11.6,t)); C,S=np.cos(ro),np.sin(ro)
    # screen -> canvas
    Mx=np.array([[C/z*mx,S/z*mx,0],[-S/z*my,C/z*my,0]]); 
    Mx[0,2]=CX*mx-x0-(Mx[0,0]*SX+Mx[0,1]*SY); Mx[1,2]=CY*my-y0-(Mx[1,0]*SX+Mx[1,1]*SY)
    if m/z>1.35 : can=cv2.GaussianBlur(can,(0,0),.42*m/z)
    return cv2.warpAffine(can,Mx,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
def grade(f):
    q=cv2.resize(f,(270,480),interpolation=cv2.INTER_AREA); q=np.clip(q-.18,0,1.5)
    bl=cv2.GaussianBlur(q,(0,0),4)*.30+cv2.GaussianBlur(q,(0,0),16)*.28
    f=f+cv2.resize(bl,(W,H)); f=f*VIG
    return 1-np.exp(-1.45*f*(1+.35*f))
def frame(fi):
    t=fi/FPS
    if 6.5<t<11.1:   # shutter blur while the camera falls away
        f=sum(scene(t+o/FPS,float(np.interp(t+o/FPS,ts,Z)),fi) for o in (-.3,-.1,.1,.3))/4
    else: f=scene(t,Z[fi],fi)
    f=grade(f)
    x=ss(12.7,14.3,t)
    if x>0: f=f*(1-x)+x*grade(scene(0,Z0*Z[fi]/ZE,0))
    f=f*255
    for a,b,(m,s) in TX:
        o=ss(a,a+.35,t)*(1-ss(b-.4,b,t))
        if o>0: f=f*(1-.72*s*o); f=f*(1-m*o)+np.array([250,244,228],np.float32)*m*o
    r=np.random.default_rng(fi); n=GR[fi%3]; i,j=r.integers(0,64,2)
    return np.clip(f+n[i:i+H,j:j+W,None],0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='build': build()
    elif sys.argv[1]=='test':
        with Pool(4,init) as p:
            fs=[int(float(x)*FPS) for x in sys.argv[3:]]; R=p.map(frame,fs,1)
        cv2.imwrite(sys.argv[2],np.hstack([cv2.resize(x,(480,853),interpolation=cv2.INTER_AREA) for x in R])[...,::-1])
    else:
        N=int(T*FPS)
        ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-ss',str(SS),'-t',str(T),'-i',SONG,'-map','0:v','-map','1:a',
          '-af',f'volume=1.3,alimiter=limit=0.8:level=false,afade=t=in:d=0.04,afade=t=out:st={T-.9}:d=0.9','-c:v','libx264','-preset','medium','-crf','22','-maxrate','12M','-bufsize','24M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',sys.argv[2]],stdin=subprocess.PIPE)
        with Pool(4,init) as p:
            for x in p.imap(frame,range(N),2): ff.stdin.write(x.tobytes())
        ff.stdin.close(); print(ff.wait())
