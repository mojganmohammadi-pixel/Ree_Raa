import sys,cv2,numpy as np,subprocess
from PIL import Image,ImageOps,ImageDraw,ImageFont
import ny
from ny import W,H,s,F,font,WORDS,TY,NF,FPS
WALL=np.array([225,220,210],np.float32);PAPER=np.array([238,226,203],np.float32);INK=np.array([38,32,28],np.float32);RED=np.array([170,72,34],np.float32)
SX0,SY0,SW,SH=104,322,872,1086
rng=np.random.default_rng(11)
def noise(h,w,cells,r=rng):
    o=np.zeros((h,w),np.float32);a=1
    for c in cells:
        g=r.normal(0,1,(int(h/c)+3,int(w/c)+3)).astype(np.float32);o+=a*cv2.resize(g,(w,h),interpolation=cv2.INTER_CUBIC);a*=.6
    return o
def paper(h,w,col,amt=1.,r=rng):
    n=noise(h,w,(160,60,18),r)*2.6+noise(h,w,(3,1.6),r)*2.2
    n+=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype(np.float32),(0,0),sigmaX=5,sigmaY=.7)*5
    return np.clip(col+(n*amt)[...,None]*np.array([1,1,1.08],np.float32),0,255)
def edge(h,w,m,kinds,amp,r):
    """signed distance to a hand torn / cut outline inside an h x w card; m = margin"""
    y,x=np.mgrid[0:h,0:w].astype(np.float32);d=np.full((h,w),1e6,np.float32)
    for k,b in enumerate((x-m,w-1-m-x,y-m,h-1-m-y)):
        L=h if k<2 else w;u=y if k<2 else x
        if kinds[k]:
            t=np.linspace(0,1,L);n=sum(np.interp(t*L/c,np.arange(int(L/c)+3),r.normal(0,1,int(L/c)+3))*a for c,a in((90,.8),(26,.45),(8,.25),(3,.16)))
        else:n=np.linspace(r.normal(0,.5),r.normal(0,.5),L)
        n=(n*amp).astype(np.float32);d=np.minimum(d,b+(n[:,None] if k<2 else n[None]))
    return d
def card(img,tear,amp=4.,m=16,r=rng,fib=5.):
    """img h x w x3 → rgba card with paper-fibre rim"""
    h,w=img.shape[:2];st=r.bit_generator.state
    d=edge(h,w,m,tear,amp,r);a=np.clip(d+.5,0,1)
    rim=np.where(np.array(tear).any(),fib,0)+noise(h,w,(14,4),r)*1.8*np.array(tear).any()
    k=np.clip((d-np.maximum(rim,0))/1.5+.5,0,1)
    if not all(tear): # cut sides have no white rim
        y,x=np.mgrid[0:h,0:w];b=[x-m,w-1-m-x,y-m,h-1-m-y];near=np.argmin(np.stack(b),0);cut=~np.array(tear)[near];k=np.where(cut,1,k)
    p=paper(h,w,np.array([244,239,228],np.float32),1,r)
    c=img*k[...,None]+p*(1-k[...,None]);c+=(noise(h,w,(2,),r)*2.5)[...,None]
    return np.dstack([np.clip(c,0,255),a*255]).astype(np.float32)
SRC={}
def src(i):
    if i not in SRC:SRC[i]=ny.load(i,1500)
    return SRC[i]
def photo(i,h,w,mode,r):
    a=src(i);H0,W0=a.shape[:2];ra=w/h;cw=min(W0,H0*ra)*r.uniform(.72,1.);ch=cw/ra
    x=r.uniform(0,W0-cw);y=r.uniform(.15,.85)*(H0-ch);c=cv2.resize(a[int(y):int(y+ch),int(x):int(x+cw)],(w,h),interpolation=cv2.INTER_AREA if cw>w else cv2.INTER_CUBIC)
    g=c@np.array([.299,.587,.114],np.float32);lo,hi=np.percentile(g,2),np.percentile(g,98.5);q=np.clip((g-lo)/max(hi-lo,30),0,1)
    if mode=='bw':o=30+q[...,None]*np.array([205,201,192],np.float32)
    elif mode=='sep':o=np.array([48,32,22],np.float32)+q[...,None]*np.array([190,172,138],np.float32)
    else:
        l=c.mean(2,keepdims=True);o=l+(c-l)*.78;o=24+o*.86;o=o*np.array([1.02,.98,.92],np.float32)
    return o
def scrap(txt,h,w,col,r,sz=27):
    o=paper(h,w,np.array(col,np.float32),1.2,r);im=Image.new('L',(w,h));d=ImageDraw.Draw(im);f=font(False,sz,560);L=txt.split('\n')
    for j,l in enumerate(L):d.text((w/2,h/2+(j-(len(L)-1)/2)*sz*1.12),l,font=f,fill=235,anchor='mm')
    m=np.asarray(im,np.float32)[...,None]/255;return o*(1-m)+INK*m
M=16
OWN=ny.OWN
class P:pass
def build(seed=5):
    r=np.random.default_rng(seed);out=[];pool=list(r.permutation([i for i in OWN if i not in(161,185,186,165,220,170)]))
    rows=[(176,[('p','bw',.46),('p','bw',.54)]),
          (92,[('p','sep',.40),('p','col',.2),('t','moments\nthat widened me',.4)]),
          (150,[('p','bw',.17),('p','sep',.25),('p','col',.2),('p','bw',.38)]),
          (74,[('c',(196,148,60),.16),('p','bw',.5),('p','sep',.34)]),
          (128,[('p','col',.3),('t','losses that changed\nthe way I see',.42),('p','bw',.28)]),
          (106,[('p','bw',.24),('c',(52,50,50),.2),('p','sep',.22),('p','col',.34)]),
          (134,[('p','sep',.34),('p','bw',.2),('t','silences deeper than\na thousand words',.46)]),
          (112,[('p','bw',.36),('p','col',.32),('c',(214,200,172),.14)]),
          (112,[('p','col',.2),('p','sep',.3),('p','bw',.32)])]
    y=SY0+8;ri=0
    for hh,ps in rows:
        x=SX0+r.uniform(-4,12);full=SW-10 if ri<7 else SW-10
        for kind,val,fr in ps:
            w=int(full*fr)+2*M+int(r.uniform(4,16));h=hh+2*M+int(r.uniform(4,16));t=[bool(v) for v in r.random(4)<.62]
            if kind=='p':img=photo(int(pool.pop()),h,w,val,r)
            elif kind=='t':img=scrap(val,h,w,(239,229,208) if r.random()<.6 else (230,214,184),r)
            else:img=paper(h,w,np.array(val,np.float32),1.3,r)
            p=P();st=r.bit_generator.state;p.c=card(img,t,r.uniform(2.5,4.5),M,r);p.blank=None
            if kind=='t':
                q=np.random.default_rng(1);q.bit_generator.state=st;p.blank=card(paper(h,w,np.array((236,224,200),np.float32),1.2,np.random.default_rng(6)),t,q.uniform(2.5,4.5),M,q)
            p.x=x+full*fr/2;p.y=y+hh/2+r.uniform(-4,4);p.a=r.normal(0,1.1);p.w=w;p.h=h;out.append(p);x+=full*fr
        y+=hh;ri+=1
    # sun cut from ochre paper, laid over the page
    for cx,cy,R in((SX0+600,SY0+352,58),(SX0+222,SY0+800,44)):
        n=2*R+24;yy,xx=np.mgrid[0:n,0:n];d=R-np.hypot(xx-n/2,yy-n/2);c=paper(n,n,np.array([222,160,42],np.float32),1.2,r)
        p=P();p.c=np.dstack([c,np.clip(d+.5,0,1)*255]).astype(np.float32);p.x,p.y,p.a,p.w,p.h=cx,cy,0,n,n;out.append(p)
    rr=np.random.default_rng(2)
    key=np.array([(p.y-SY0)/SH*1.0+(p.x-SX0)/SW*.35+rr.normal(0,.09) for p in out]);
    for o,j in enumerate(np.argsort(key)):out[j].o=o;out[j].v=rr.normal(0,1,3)
    return out
PC=build()
n_=len(PC)
for p in PC:
    q=(p.o+.5)/n_;p.t0=1.6+7.5*(q**.92);p.r0=26.55+.75*q   # leaves / returns
# sheet and wall
ws=noise(H,W,(400,150))*3+noise(H,W,(3,))*1.2
wall=np.clip(WALL+ws[...,None],0,255);yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
wall*=(1.03-.16*np.clip(np.hypot((xx-430)/900,(yy-760)/1250),0,1)**2)[...,None]
SM=40;sr=np.random.default_rng(8);sheet=card(paper(SH+2*SM,SW+2*SM,PAPER,1.5,sr),[True]*4,5.5,SM-14,sr,3)
yS,xS=np.mgrid[0:sheet.shape[0],0:sheet.shape[1]].astype(np.float32)
for cx,cy,R,k in((130,1000,190,7),(760,240,240,6),(420,620,330,4)):   # old stains
    d=np.hypot(xS-cx,yS-cy)+cv2.resize(noise(*[z//8 for z in sheet.shape[:2]],(6,3)),(sheet.shape[1],sheet.shape[0]))*16;sheet[...,:3]-=(np.exp(-((d-R)/9)**2)*k+(d<R)*k*.35)[...,None]*np.array([.5,.9,1.5],np.float32)
def shadow(o,al,x,y,blur,k,dx,dy):
    h,w=al.shape;x+=dx;y+=dy;pad=int(blur*2.6);X0,Y0,X1,Y1=max(0,x-pad),max(0,y-pad),min(W,x+w+pad),min(H,y+h+pad)
    if X1<=X0 or Y1<=Y0:return
    b=np.zeros((h+2*pad,w+2*pad),np.float32);b[pad:pad+h,pad:pad+w]=al;b=cv2.GaussianBlur(b,(0,0),blur);o[Y0:Y1,X0:X1]*=(1-k*b[Y0-y+pad:Y1-y+pad,X0-x+pad:X1-x+pad])[...,None]
def put(o,card,cx,cy,sc=1.,ang=0.,lift=0.,op=1.):
    h,w=card.shape[:2];c,sn=np.cos(np.radians(ang))*sc,np.sin(np.radians(ang))*sc
    bw,bh=int(abs(c)*w+abs(sn)*h)+4,int(abs(sn)*w+abs(c)*h)+4;x,y=cx-bw/2,cy-bh/2;ix,iy=int(np.floor(x)),int(np.floor(y))
    if ix>=W or iy>=H or ix+bw<=0 or iy+bh<=0:return
    Mx=np.float32([[c,-sn,cx-ix-c*w/2+sn*h/2],[sn,c,cy-iy-sn*w/2-c*h/2]])
    pm=card.copy();pm[...,:3]*=pm[...,3:]/255;im=cv2.warpAffine(pm,Mx,(bw,bh),flags=cv2.INTER_LINEAR);al=im[...,3]/255*op
    shadow(o,al,ix,iy,3+16*lift,.34-.12*lift,int(2+16*lift),int(3+26*lift))
    a,b,c_,d=max(0,ix),max(0,iy),min(W,ix+bw),min(H,iy+bh);q=im[b-iy:d-iy,a-ix:c_-ix]*op
    o[b:d,a:c_]=o[b:d,a:c_]*(1-q[...,3:]/255)+q[...,:3]
def ghost(o,p):   # paler place where a piece was, with a pencil corner
    h,w=p.h-2*M,p.w-2*M;x,y=int(p.x-w/2),int(p.y-h/2);o[y:y+h,x:x+w]+=np.array([5,7,11],np.float32)
    for (x0,y0,x1,y1) in((x,y,x+w,y),(x,y+h,x+w,y+h),(x,y,x,y+h),(x+w,y,x+w,y+h)):cv2.line(G_,(x0,y0),(x1,y1),1.,1,cv2.LINE_AA)
base=wall.copy();put(base,sheet,SX0+SW/2,SY0+SH/2,lift=.12)
G_=np.zeros((H,W),np.float32)
for p in PC:
    if p.w>120 or p.h>120:
        if p.w!=p.h:ghost(base,p)
G_*=np.clip(.55+noise(H,W,(40,5))*.35,0,1);base=base*(1-G_[...,None]*.27)+np.array([90,80,72],np.float32)*G_[...,None]*.27
# the sun photo, a torn print
B=ny.B;Sh,Sw=1130,900;k=1050/Sw/1.0
sm=cv2.warpAffine(B,np.float32([[1/k,0,Sw*.5-ny.SX/k],[0,1/k,Sh*.55-ny.SY/k]]),(Sw,Sh),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
sm=255*np.clip(sm/np.percentile(sm.max(2),99.6),0,1)**.92
SUN=card(sm,[True]*4,8,18,np.random.default_rng(4),9)
PYR=[SUN,cv2.resize(SUN,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),cv2.resize(SUN,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA)]
A0=(SX0+SW-92,SY0+SH-118,.232,2.2);A1=(SX0+SW/2,SY0+SH/2,1.0,-.6);A2=(SX0+118,SY0+142,.232,-2.4)
TR=lambda w,h,seed:np.dstack([paper(h,w,np.array([214,184,122],np.float32),1.4,np.random.default_rng(seed)),np.full((h,w),165,np.float32)]).astype(np.float32)
TAPE=TR(92,30,1)
def sunat(t):
    if t<18:g=s(t,11.1,14.2);a,b=A0,A1
    else:g=1-s(t,20.6,23.0);a,b=A2,A1
    q=[a[i]+(b[i]-a[i])*g for i in range(4)];q[2]=a[2]*(b[2]/a[2])**g;return q,g
def frame(k):
    t=k/FPS;o=base.copy()
    loop=s(t,27.75,28.4) # sun of day one slides back to its place at the end of the year
    order=[]
    def sun():
        (x,y,sc,an),g=sunat(t)
        if t>27.4:
            l=s(t,27.45,28.35);x,y,an=x+(A0[0]-x)*l,y+(A0[1]-y)*l,an+(A0[3]-an)*l;g=max(g,.5*np.sin(np.pi*l))
        lv=0 if sc>.5 else(1 if sc>.25 else 2);put(o,PYR[lv],x,y,sc*2**lv,an,lift=min(1,g*1.0+.05))
        tp=s(t,23.0,23.4)*(1-s(t,27.3,27.5))
        if tp>0:put(o,TAPE,x-4,y-122,1.,-6,0,tp)
    late=[]
    for p in PC:
        if t<p.t0-.35 or t>p.r0+.9:put(o,p.c,p.x,p.y,1,p.a);continue
        if t<p.t0+1.5:                       # lifted, then taken by the wind
            u=s(t,p.t0-.35,p.t0+.15);w=max(0,(t-p.t0)/1.5);w=w*w*(1.6-.6*w)
            late.append((p,p.x+w*(1250+120*p.v[0])+u*6,p.y-u*10-w*(330+110*p.v[1]),1+.05*u+.16*w,p.a+u*2*p.v[2]+w*(26+18*p.v[2]),min(1,u*.55+w)))
        elif t>p.r0-.0:
            w=1-min(1,(t-p.r0)/.9);w=w**2.6
            late.append((p,p.x-w*1150,p.y+w*190,1+.1*w,p.a-w*24,min(1,w*1.4)))
    if not 10.9<t<24:sun()
    for p,x,y,sc,an,l in late:put(o,p.c,x,y,sc,an,l)
    if 10.9<t<24:sun()
    yr=s(t,16.4,17.5)*(1-s(t,27.5,28.4))
    o+=(INK-o)*(ny.PAGE*.72)[...,None]
    o+=(RED-o)*(ny.Y26*(1-yr)**1.5+ny.Y27*yr**1.5).clip(0,1)[...,None]
    for L,a0,a1,b0,b1 in WORDS:
        al=s(t,a0,a1)*(1-s(t,b0,b1))
        if t>27.7 and(L is WORDS[0][0] or L is WORDS[1][0]):al=s(t,27.75,28.45)
        if al>0:o+=(INK-o)*(L*al*.95)[...,None]
    o+=ny.GR[k%8][...,None]*.8
    return np.clip(o,0,255).astype(np.uint8)
def cover():
    o=base.copy()
    for p in PC:
        b=getattr(p,'blank',None);put(o,p.c if b is None else b,p.x,p.y,1,p.a)
    put(o,PYR[0],*A0[:2],.232,A0[3]) if 0 else None
    put(o,PYR[0],SX0+SW/2+6,SY0+SH/2+10,.60,-1.6,.35)
    o+=(INK-o)*(ny.PAGE*.72)[...,None];o+=(RED-o)*ny.Y26[...,None]
    for q,y in(('Between what I was',TY),('and what I have not yet become',TY+72)):o+=(INK-o)*(ny.layer(q,66,y)*.95)[...,None]
    Image.fromarray(np.clip(o,0,255).astype(np.uint8)).save('cover.jpg',quality=93)
if __name__=='__main__':
    a=sys.argv[1]
    if a=='t':print(*[f'{p.t0:.3f},{p.r0:.3f},{(p.x-540)/440:.2f}' for p in PC]);sys.exit()
    if a=='s':
        ts=[0,3.4,7.2,10.4,12.8,14.9,19,21.8,25,27.2];S=Image.new('RGB',(5*432,2*768))
        for j,t in enumerate(ts):S.paste(Image.fromarray(frame(int(t*FPS))).resize((432,768),Image.LANCZOS),(j%5*432,j//5*768))
        S.save('st.jpg',quality=90);Image.fromarray(frame(0)).save('f0.png');cover()
    else:
        w=int(a);cv2.setNumThreads(1)
        p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-threads','1','-preset','medium','-crf','21','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv',f'p{w}.mp4'],stdin=subprocess.PIPE)
        for k in range(NF*w//4,NF*(w+1)//4):p.stdin.write(frame(k).tobytes())
        p.stdin.close();sys.exit(p.wait())
