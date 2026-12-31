import json,math,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
W,H,FPS=1920,1080,24
IN='/usr/share/fonts/opentype/inter/'
_f={}
def F(n,s):
    if (n,s) not in _f:
        if n in('cg','cgi'):
            f=ImageFont.truetype({'cg':'cg.ttf','cgi':'cgi.ttf'}[n],s); f.set_variation_by_axes([600])
        else: f=ImageFont.truetype(IN+f'Inter-{n}.otf',s)
        _f[(n,s)]=f
    return _f[(n,s)]
CR=(244,234,214); INK=(16,17,22); RED=(206,44,38); PINK=(240,140,160); GRN=(70,190,130); BLU=(70,118,190); OCH=(206,142,72); SKIN=(196,142,104); SUIT=(58,50,48); BLOND=(236,204,128); GOLD=(236,186,96)
def cl(x,a=0.,b=1.): return max(a,min(b,x))
def ez(x): x=cl(x); return x*x*(3-2*x)
def up(t,a,d=1.): return ez((t-a)/d)
def win(t,a,b,d=.5): return min(up(t,a,d),1-up(t,b-d,d))
def mixc(a,b,x): return tuple(int(p+(q-p)*cl(x)) for p,q in zip(a,b))
def sc(c,k): return tuple(int(cl(v*k,0,255)) for v in c)
def P(x,y): return (int(round(x*16)),int(round(y*16)))
def line(im,pts,c,w=2,closed=False): cv2.polylines(im,[np.array([[P(x,y)] for x,y in pts],np.int32)],closed,c,max(1,int(round(w))),cv2.LINE_AA,4)
def poly(im,pts,c): cv2.fillPoly(im,[np.array([P(x,y) for x,y in pts],np.int32)],c,cv2.LINE_AA,4)
def smooth(p,n=6,k=.5):
    p=np.array(p,float); o=[]
    for i in range(len(p)):
        a,b,c,d=p[i-1],p[i],p[(i+1)%len(p)],p[(i+2)%len(p)]
        for q in np.linspace(0,1,n,endpoint=False): o.append(tuple(.5*((2*b)+(-a+c)*q+(2*a-5*b+4*c-d)*q*q+(-a+3*b-3*c+d)*q**3)))
    return o
def spoly(im,p,c): poly(im,smooth(p),c)
def circ(im,x,y,r,c,w=-1):
    if r>0: cv2.circle(im,P(x,y),int(r*16),c,w,cv2.LINE_AA,4)
def ell(im,x,y,a,b,c,w=-1,rot=0,s=0,e=360):
    if a>0 and b>0: cv2.ellipse(im,P(x,y),(int(a*16),int(b*16)),rot,s,e,c,w,cv2.LINE_AA,4)
def box(im,x0,y0,x1,y1,c): poly(im,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],c)
def rect(im,x0,y0,x1,y1,c,w=2): line(im,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],c,w,True)
def limb(im,p,q,w1,w2,c):
    dx,dy=q[0]-p[0],q[1]-p[1]; L=math.hypot(dx,dy) or 1; nx,ny=-dy/L,dx/L
    poly(im,[(p[0]+nx*w1/2,p[1]+ny*w1/2),(q[0]+nx*w2/2,q[1]+ny*w2/2),(q[0]-nx*w2/2,q[1]-ny*w2/2),(p[0]-nx*w1/2,p[1]-ny*w1/2)],c); circ(im,*p,w1/2,c); circ(im,*q,w2/2,c)
def lay(im,a,fn):
    "draw fn at opacity a"
    if a<=.01: return
    if a>=.99: fn(im); return
    c=im.copy(); fn(c); cv2.addWeighted(c,a,im,1-a,0,im)
def mul(im,a): return im if a>=.999 else cv2.convertScaleAbs(im,alpha=max(a,0))
_g={}
def glow(im,x,y,r,c,a=1.,sy=1.):
    if a<=.01: return
    r=max(8,round(r/6)*6); k=(r,c,sy)
    if k not in _g:
        R=int(r*3/4)+2; yy,xx=np.mgrid[-int(R*max(1,sy)):int(R*max(1,sy))+1,-R:R+1]; g=np.exp(-(xx**2+(yy/sy)**2)/(2*(r/4)**2)); g=np.maximum(g-.012,0)
        _g[k]=cv2.resize((g[...,None]*np.array(c)).astype(np.float32),None,fx=4,fy=4).clip(0,255).astype(np.uint8)
    s=_g[k]; hh,ww=s.shape[:2]; x0,y0=int(x-ww/2),int(y-hh/2); X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(W,x0+ww),min(H,y0+hh)
    if X1>X0 and Y1>Y0: im[Y0:Y1,X0:X1]=cv2.add(im[Y0:Y1,X0:X1],mul(s[Y0-y0:Y1-y0,X0-x0:X1-x0],a))
def layer_text(dr):
    im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im)
    for x,y,s,fo,an,tr in dr:
        if tr:
            w=sum(d.textlength(ch,font=fo)+tr for ch in s)-tr; xx=x-(w/2 if an[0]=='m' else w if an[0]=='r' else 0)
            for ch in s: d.text((xx,y),ch,font=fo,fill=255,anchor='l'+an[1]); xx+=d.textlength(ch,font=fo)+tr
        else: d.text((x,y),s,font=fo,fill=255,anchor=an)
    a=np.array(im); ys=np.where(a.any(1))[0]; xs=np.where(a.any(0))[0]
    if len(ys)==0: return ((0,1,0,1),a[:1,:1])
    b=(ys[0],ys[-1]+1,xs[0],xs[-1]+1); return b,a[b[0]:b[1],b[2]:b[3]]
def put(im,tl,c,a):
    if a<=.004: return
    (y0,y1,x0,x1),m=tl; r=im[y0:y1,x0:x1]; al=cv2.merge([mul(m,a)]*3)
    r[:]=cv2.add(cv2.multiply(r,255-al,scale=1/255.),cv2.multiply(np.full_like(r,c),al,scale=1/255.))
_t={}
def T(im,s,x,y,c=CR,a=1.,font='Light',size=30,an='mm',tr=0):
    k=(s,round(x),round(y),font,size,an,tr)
    if k not in _t: _t[k]=layer_text([(round(x),round(y),s,F(font,size),an,tr)])
    put(im,_t[k],c,a)
def wrap(s,fo,mw):
    d=ImageDraw.Draw(Image.new('L',(8,8)))
    if d.textlength(s,font=fo)<=mw: return [s]
    ws=s.split()
    for n in range(2,6):
        tot=d.textlength(s,font=fo)/n; ls=[];cur=''
        for w in ws:
            t=(cur+' '+w).strip()
            if cur and len(ls)<n-1 and d.textlength(t,font=fo)>tot*1.07: ls.append(cur);cur=w
            else: cur=t
        ls.append(cur)
        if max(d.textlength(l,font=fo) for l in ls)<=mw: return ls
    return ls
SH=np.ones((H,1),np.float32)
for y in range(H): SH[y]=1-.62*ez((y-770)/230)
SH3=cv2.merge([np.repeat((SH*255).astype(np.uint8),W,1)]*3)
def caps(im,m,t,skip=()):
    for i,(a,b,s) in enumerate(m['caps']):
        if i in skip: continue
        nx=m['caps'][i+1][0] if i+1<len(m['caps']) else 1e9; e=min(b+.7,nx-.05); al=min(up(t,a-.15,.3),1-up(t,e-.25,.25))
        if al<=0: continue
        k=('cap',s)
        if k not in _t:
            fo=F('Regular',37); ls=wrap(s,fo,1400); y0=985-(len(ls)-1)*26
            _t[k]=layer_text([(W/2,y0+j*52,l,fo,'mm',0) for j,l in enumerate(ls)])
            (a0,a1,x0,x1),mm=_t[k]; p=40; big=cv2.copyMakeBorder(mm,p,p,p,p,cv2.BORDER_CONSTANT,value=0); a1c=min(H,a1+p)
            big=cv2.convertScaleAbs(cv2.GaussianBlur(cv2.dilate(big,np.ones((9,9),np.uint8)),(0,0),11),alpha=.8)[:a1c-(a0-p)]; _t[k+(1,)]=((a0-p,a1c,x0-p,x1+p),big)
        put(im,_t[k+(1,)],(8,8,10),al); put(im,_t[k],(250,246,236),al)
# ---------- skies, land
PAL=dict(dawn=[(44,52,92),(150,104,124),(238,158,120),(255,214,150)],noon=[(52,116,166),(112,166,188),(214,208,178),(246,214,160)],gold=[(66,96,130),(196,138,104),(244,170,92),(255,216,140)],dusk=[(26,26,62),(96,44,92),(214,78,60),(255,166,84)],blue=[(8,18,48),(24,54,108),(82,112,158),(224,158,134)],night=[(4,7,20),(9,20,42),(18,40,66),(34,62,84)],green=[(3,12,14),(6,30,30),(14,66,54),(40,122,88)],red=[(30,6,10),(90,14,18),(176,34,28),(236,96,52)],teal=[(10,26,32),(20,52,58),(48,96,96),(110,150,136)],ink=[(9,10,15),(13,14,20),(18,18,26),(24,23,30)],paper=[(238,226,200)]*2+[(230,216,188)]*2)
_s={}
RN=np.random.RandomState(3)
def grad(stops,h=H):
    q=np.linspace(0,1,h); x=np.linspace(0,1,len(stops)); a=np.stack([np.interp(q,x,[s[i] for s in stops]) for i in range(3)],1)
    im=np.repeat(a[:,None],W,1)+RN.rand(h,W,1)*1.6-.3; return im.clip(0,255).astype(np.uint8)
def sky(p,hor=H,p2=None,x=0):
    def g(p):
        k=(p,hor)
        if k not in _s: _s[k]=np.vstack([grad(PAL[p],hor),np.full((H-hor,W,3),PAL[p][-1],np.uint8)]) if hor<H else grad(PAL[p])
        return _s[k]
    a=g(p)
    return a.copy() if not p2 or x<=0 else cv2.addWeighted(a,1-x,g(p2),x,0)
def ridge(seed,n=1200,rough=1.,mesa=False):
    k=('r',seed,mesa)
    if k not in _s:
        r=np.random.RandomState(seed); x=np.arange(n)/n; y=np.zeros(n)
        for o in range(1,7): 
            for _ in range(2): f=r.randint(2**(o-1)+1,2**o+2); y+=np.sin(2*np.pi*(f*x+r.rand()))/(f**1.05)
        y=(y-y.min())/(y.max()-y.min())
        if mesa: y=np.where(y>.6,.78+.05*(y-.6),np.where(y>.5,.5+(y-.5)*2.8,y))
        _s[k]=y
    return _s[k]
def hills(im,seed,y,h,c,off=0,span=3400,mesa=False):
    r=ridge(seed,mesa=mesa); xs=np.arange(-20,W+41,10); v=np.interp((xs+off)/span*1200,np.arange(3600),np.tile(r,3)) if off>=0 else np.interp((xs+off)/span*1200+1200,np.arange(3600),np.tile(r,3))
    poly(im,[(-20,H+20)]+[(a,y-h*b) for a,b in zip(xs,v)]+[(W+40,H+20)],c)
def shrubs(im,seed,y,n,c,off,sp=2600,s=1.):
    r=np.random.RandomState(seed)
    for i in range(n):
        X=(r.rand()*sp-off)%sp-200; k=s*(.6+r.rand()); yy=y+r.rand()*30*s
        for j in range(5): a=(-1.2+j*.6); line(im,[(X,yy),(X+22*k*math.sin(a),yy-26*k*math.cos(a)*(.8+.3*r.rand()))],c,2+s)
def stars(im,a,t=0,n=150,ymax=620):
    r=np.random.RandomState(9)
    for i in range(n):
        x,y,b,p=r.rand()*W,r.rand()**1.3*ymax,r.rand(),r.rand()*6; circ(im,x,y,.8+1.3*b,sc((230,226,210),a*(.35+.5*b+.15*math.sin(t*1.3+p)))) if a*(b)>.12 else 0
def desert(pal,off=0,p2=None,x=0,y=720,dark=0.):
    im=sky(pal,H,p2,x); 
    base=PAL[pal]; b2=PAL[p2] if p2 else base; m=[mixc(q,w,x) for q,w in zip(base,b2)]
    g=[mixc(m[2],(120,78,64),.35),mixc(m[1],(110,62,50),.55),mixc(m[0],(92,48,38),.6)]
    if pal in('night','blue','green'): g=[mixc(m[2],INK,.35),mixc(m[1],INK,.45),mixc(m[0],INK,.5)]
    hills(im,5,y-6,170,sc(g[0],1-dark),off*.12,mesa=True); hills(im,8,y+20,90,sc(g[1],1-dark),off*.3)
    box(im,0,y+30,W,H,sc(mixc(g[1],m[3],.28),1-dark)); hills(im,12,y+90,40,sc(mixc(g[1],m[3],.18),1-dark),off*.6); shrubs(im,4,y+110,16,sc(g[2],1-dark),off*.6,s=.7)
    hills(im,17,y+250,50,sc(mixc(g[2],g[1],.4),1-dark),off*1.1); return im
# ---------- people
def person(im,x,y,h,ph=0.,walk=1.,face=1,coat=SUIT,pants=None,skin=SKIN,hat=None,hair=(60,44,36),kid=False,lift=0.,arms=None,shoe=(34,26,24),shade=1.,tie=None,run=0.,long=False):
    pants=pants or sc(coat,.82); coat,pants,skin,hair,shoe=[sc(c,shade) for c in(coat,pants,skin,hair,shoe)]; u=h/(6.3 if kid else 7.8); f=face
    amp=(.46+.25*run)*walk; legs=[]
    for s in(math.pi,0):
        a=amp*math.sin(ph+s); b=(.75+.7*run)*walk*max(0,math.sin(ph+s+1.9))**1.5
        if lift and s==0: a=mix_(a,1.15,lift); b=mix_(b,1.25,lift)
        lt=1.55*u if kid else 2.0*u; k=(lt*math.sin(a)*f,lt*math.cos(a)); q=(k[0]+lt*.95*math.sin(a-b)*f,k[1]+lt*.95*math.cos(a-b)); legs.append((k,q,a-b))
    low=max(q[1] for _,q,_ in legs)+.18*u; hx,hy=x,y-low; ln=(.05+.16*run)*walk*f+0; tl=2.45*u if kid else 2.75*u
    sx,sy=hx+tl*math.sin(ln),hy-tl*math.cos(ln)
    def arm(s,c):
        a=-amp*.85*math.sin(ph+s)-.05; b=.3+.25*walk+.9*run
        if arms is not None: a,b=arms[0 if s==0 else 1]
        e=(sx+1.3*u*math.sin(a)*f,sy+.25*u+1.3*u*math.cos(a)); w=(e[0]+1.2*u*math.sin(a+b)*f,e[1]+1.2*u*math.cos(a+b)); limb(im,(sx,sy+.25*u),e,.62*u,.48*u,c); limb(im,e,w,.48*u,.34*u,c); circ(im,*w,.2*u,skin)
    def leg(i,c):
        k,q,a=legs[i]; K=(hx+k[0],hy+k[1]); Q=(hx+q[0],hy+q[1]); limb(im,(hx,hy),K,.95*u,.66*u,c); limb(im,K,Q,.64*u,.42*u,c); limb(im,(Q[0]-.12*u*f,Q[1]+.05*u),(Q[0]+.5*u*f,Q[1]+.1*u),.32*u,.22*u,shoe)
    arm(math.pi,sc(coat,.7)); leg(0,sc(pants,.75)); leg(1,pants)
    w=.62*u; poly(im,[(sx-w*.95,sy+.12*u),(sx-w*.4,sy-.16*u),(sx+w*.5,sy-.16*u),(sx+w*1.0,sy+.2*u),(hx+w*.98,hy-.3*u),(hx+w*1.05,hy+.55*u),(hx-w*1.1,hy+.55*u),(hx-w*.98,hy-.4*u)],coat)
    if tie: line(im,[(sx+w*.75*f,sy+.1*u),(sx+w*.95*f,sy+1.3*u)],sc(tie,shade),max(2,.14*u))
    r=(.6 if kid else .5)*u; hd=(sx+.14*u*f+.1*u*math.sin(ln),sy-.16*u-r*1.05); limb(im,(sx,sy),(hd[0]-.02*u*f,hd[1]+.3*u),.4*u,.36*u,sc(skin,.86)); head(im,hd[0],hd[1],r,f,skin,hair,hat,shade,long)
    arm(0,sc(coat,1.12)); return hd,(sx,sy),(hx,hy)
def mix_(a,b,x): return a+(b-a)*x
def head(im,x,y,r,f,skin,hair,hat,shade=1.,long=False):
    ell(im,x,y,r*.86,r*1.08,skin); poly(im,[(x+f*r*.7,y-.2*r),(x+f*r*1.1,y+.22*r),(x+f*r*.74,y+.38*r)],skin)
    if long: # bob
        poly(im,[(x-f*r*1.12,y+.95*r),(x-f*r*1.15,y-.3*r),(x-f*r*.75,y-1.1*r),(x+f*r*.1,y-1.32*r),(x+f*r*.72,y-.95*r),(x+f*r*.78,y-.45*r),(x+f*r*.3,y-.35*r),(x+f*r*.16,y+.25*r),(x+f*r*.28,y+1.0*r),(x-f*r*.4,y+1.12*r)],hair)
    else: ell(im,x-f*r*.16,y-.34*r,r*.86,r*.8,hair); poly(im,[(x-f*r*.96,y-.3*r),(x-f*r*.9,y+.5*r),(x-f*r*.4,y+.5*r),(x-f*r*.1,y-.1*r)],hair); ell(im,x+f*r*.34,y+.14*r,r*.5,r*.62,skin)
    if hat=='cap':
        c=sc(RED,shade); poly(im,[(x-f*r*1.0,y-.3*r),(x-f*r*.92,y-.95*r),(x-f*r*.4,y-1.4*r),(x+f*r*.3,y-1.38*r),(x+f*r*.8,y-.9*r),(x+f*r*.88,y-.36*r)],c); poly(im,[(x+f*r*.3,y-.5*r),(x+f*r*1.75,y-.3*r),(x+f*r*1.7,y-.16*r),(x+f*r*.3,y-.24*r)],sc(c,.72))
    if hat=='fedora':
        c=sc((96,84,74),shade); poly(im,[(x-f*r*.9,y-.5*r),(x-f*r*.8,y-1.45*r),(x,y-1.6*r),(x+f*r*.75,y-1.4*r),(x+f*r*.9,y-.5*r)],c); ell(im,x+f*.1*r,y-.52*r,r*1.6,r*.24,c); line(im,[(x-f*r*.86,y-.68*r),(x+f*r*.86,y-.68*r)],sc(c,.5),r*.22)
def seated(im,x,y,h,f=1,coat=SUIT,pants=None,hat=None,hair=(60,44,36),long=False,phone=True,shade=1.,skin=SKIN,bow=0.,chair=(70,58,52),skirt=False):
    u=h/7.8; pants=pants or sc(coat,.8); coat,pants,sk,hr,ch=[sc(c,shade) for c in(coat,pants,skin,hair,chair)]
    hy=y-2.25*u; k=(x+2.0*u*f,hy-.05*u); a=(x+1.95*u*f,y-.2*u)
    line(im,[(x-.75*u*f,y),(x-.75*u*f,hy+.45*u),(x+1.1*u*f,hy+.45*u),(x+1.1*u*f,y)],ch,.16*u); line(im,[(x-.75*u*f,hy+.45*u),(x-.95*u*f,hy-2.2*u)],ch,.16*u)
    limb(im,(x,hy),k,1.0*u,.7*u,pants); limb(im,k,a,.62*u,.4*u,sc(sk,.72) if skirt else pants); limb(im,(a[0]-.1*u*f,a[1]+.06*u),(a[0]+.55*u*f,a[1]+.1*u),.3*u,.2*u,sc((34,26,24),shade))
    ln=(.06+bow)*f; tl=2.75*u; sx,sy=x+tl*math.sin(ln),hy-tl*math.cos(ln); w=.62*u
    poly(im,[(sx-w*f,sy+.15*u),(sx-w*.4*f,sy-.18*u),(sx+w*.5*f,sy-.18*u),(sx+w*f,sy+.25*u),(x+w*1.0*f,hy+.3*u),(x-w*1.1*f,hy+.45*u)],coat)
    r=.52*u; hd=(sx+(.16+bow*.8)*u*f,sy-.16*u-r*1.05+bow*.3*u); limb(im,(sx,sy),(hd[0]-.05*u*f,hd[1]+.3*u),.4*u,.36*u,sc(sk,.86)); head(im,hd[0],hd[1],r,f,sk,hr,hat,shade,long)
    if phone:
        e=(sx+.75*u*f,sy+1.15*u); hn=(hd[0]+.12*u*f,hd[1]+.25*u); limb(im,(sx,sy+.3*u),e,.6*u,.48*u,sc(coat,1.14)); limb(im,e,hn,.46*u,.32*u,sc(coat,1.14)); circ(im,*hn,.2*u,sk); limb(im,(hd[0]-.05*u*f,hd[1]-.32*u),(hd[0]+.22*u*f,hd[1]+.5*u),.2*u,.24*u,sc((22,20,22),max(shade,.5)))
    else:
        e=(sx+.35*u*f,sy+1.4*u); hn=(x+1.5*u*f,hy-.35*u); limb(im,(sx,sy+.3*u),e,.6*u,.48*u,sc(coat,1.14)); limb(im,e,hn,.46*u,.32*u,sc(coat,1.14)); circ(im,*hn,.2*u,sk)
    return hd
def backfig(im,x,y,h,coat=SUIT,hat=None,hair=(60,44,36),long=False,shade=1.,kid=False,skin=SKIN,legs=True,pants=None):
    "standing figure from behind (or in front, without a face)"
    u=h/(6.3 if kid else 7.8); pants=sc(pants or sc(coat,.8),shade); coat,hair,skin=[sc(c,shade) for c in(coat,hair,skin)]; hy=y-(3.2 if kid else 4.0)*u; sy=hy-(2.45 if kid else 2.7)*u
    if legs: limb(im,(x-.42*u,hy),(x-.5*u,y-.1*u),.9*u,.5*u,pants); limb(im,(x+.42*u,hy),(x+.5*u,y-.1*u),.9*u,.5*u,sc(pants,.9)); ell(im,x-.55*u,y-.05*u,.36*u,.16*u,sc((30,24,22),shade)); ell(im,x+.55*u,y-.05*u,.36*u,.16*u,sc((30,24,22),shade))
    for s in(-1,1): limb(im,(x+s*1.0*u,sy+.3*u),(x+s*1.3*u,sy+1.6*u),.62*u,.52*u,sc(coat,.88)); limb(im,(x+s*1.3*u,sy+1.6*u),(x+s*1.22*u,sy+2.85*u),.5*u,.38*u,sc(coat,.88)); circ(im,x+s*1.2*u,sy+3.0*u,.2*u,skin)
    poly(im,[(x-1.2*u,sy+.3*u),(x-.45*u,sy-.12*u),(x+.45*u,sy-.12*u),(x+1.2*u,sy+.3*u),(x+.98*u,hy+.6*u),(x-.98*u,hy+.6*u)],coat)
    r=(.62 if kid else .52)*u; hx,Y=x,sy-.2*u-r; limb(im,(x,sy),(x,Y+.4*u),.44*u,.42*u,sc(skin,.86)); ell(im,hx,Y,r*.86,r*1.06,hair)
    if long: poly(im,[(hx-r*1.05,Y+1.0*r),(hx-r*1.1,Y-.3*r),(hx-r*.7,Y-1.1*r),(hx,Y-1.3*r),(hx+r*.7,Y-1.1*r),(hx+r*1.1,Y-.3*r),(hx+r*1.05,Y+1.0*r),(hx,Y+1.15*r)],hair)
    if hat=='cap': poly(im,[(hx-r*.95,Y-.1*r),(hx-r*.9,Y-.9*r),(hx-r*.4,Y-1.35*r),(hx+r*.4,Y-1.35*r),(hx+r*.9,Y-.9*r),(hx+r*.95,Y-.1*r)],sc(RED,shade))
    if hat=='fedora': c=sc((96,84,74),shade); poly(im,[(hx-r*.9,Y-.3*r),(hx-r*.75,Y-1.4*r),(hx,Y-1.52*r),(hx+r*.75,Y-1.4*r),(hx+r*.9,Y-.3*r)],c); ell(im,hx,Y-.35*r,r*1.6,r*.26,c)
    return hx,Y,u
def profile(im,x,y,s,f,c,kind='m',w=0):
    "large head in profile; f = direction"
    M=[(-.1,1.35),(-.62,1.1),(-.62,.55),(-.82,.1),(-.84,-.35),(-.62,-.82),(-.2,-1.05),(.25,-1.02),(.58,-.8),(.68,-.45),(.64,-.24),(.72,-.05),(.92,.22),(.9,.3),(.72,.34),(.76,.46),(.7,.54),(.75,.62),(.66,.72),(.66,.88),(.5,.98),(.2,.92),(.12,1.35)]
    if kind=='w': M=[(-.02,1.35),(-.3,1.1),(-.78,1.0),(-.98,.5),(-1.0,-.3),(-.72,-.9),(-.2,-1.18),(.3,-1.12),(.62,-.82),(.64,-.3),(.7,-.04),(.86,.2),(.84,.28),(.7,.32),(.75,.43),(.68,.5),(.72,.58),(.62,.68),(.6,.8),(.44,.9),(.18,.84),(.12,1.35)]
    # smooth
    n=len(M); pts=[]
    for i in range(n):
        p0,p1,p2,p3=[np.array(M[(i+o)%n]) for o in(-1,0,1,2)]
        for q in np.linspace(0,1,5,endpoint=False): v=.5*((2*p1)+(-p0+p2)*q+(2*p0-5*p1+4*p2-p3)*q*q+(-p0+3*p1-3*p2+p3)*q**3); pts.append((x+f*v[0]*s,y+v[1]*s))
    if w: line(im,pts,c,w,True)
    else: poly(im,pts,c)
# ---------- things
def car(im,x,y,s,c,f=1,lights=1.,a=1.):
    g=lambda q:[(x+f*p*s,y+r*s) for p,r in q]; circ(im,x-f*.62*s,y,.17*s,(16,15,18)); circ(im,x+f*.62*s,y,.17*s,(16,15,18))
    poly(im,g([(-1.05,-.05),(-1.08,-.28),(-.95,-.36),(-.6,-.4),(-.36,-.66),(.2,-.67),(.5,-.4),(.98,-.33),(1.08,-.2),(1.06,-.03)]),c); poly(im,g([(-.48,-.42),(-.32,-.6),(-.08,-.61),(-.08,-.42)]),(30,40,52)); poly(im,g([(0,-.42),(0,-.61),(.18,-.61),(.38,-.42)]),(30,40,52))
    line(im,g([(-1.03,-.2),(1.04,-.18)]),sc(c,.7),.02*s); circ(im,x-f*.62*s,y,.08*s,(120,116,110)); circ(im,x+f*.62*s,y,.08*s,(120,116,110))
    if lights: glow(im,x+f*1.08*s,y-.22*s,.26*s,(200,180,130),lights); glow(im,x-f*1.06*s,y-.24*s,.15*s,(220,40,26),lights)
def road(im,t,hor=640,sp=1.,c=(44,42,48),lc=(230,190,90),vx=960,w=900,edge=(200,190,176)):
    poly(im,[(vx-5,hor),(vx+5,hor),(vx+w,H),(vx-w,H)],c); poly(im,[(vx-4.6,hor),(vx-4.2,hor),(vx-w*.9,H),(vx-w*.93,H)],edge); poly(im,[(vx+4.6,hor),(vx+4.2,hor),(vx+w*.9,H),(vx+w*.93,H)],edge)
    for k in range(22):
        z=(k-(t*sp)%1)*.55+.55
        if z>.4: 
            y0,y1=hor+(H-hor)*.55/z,hor+(H-hor)*.55/(z+.25); w0,w1=9*.55/z,9*.55/(z+.25); poly(im,[(vx-w0,y0),(vx+w0,y0),(vx+w1,y1),(vx-w1,y1)],lc)
def poles(im,t,hor,sp,c,vx=960,side=1):
    pr=None
    for k in range(9,-1,-1):
        z=(k-(t*sp)%1)+.55; 
        if z<.35: continue
        q=1/z; X=vx+side*(60+640*q); y=hor+230*q; h=520*q
        line(im,[(X,y),(X,y-h)],c,max(1,14*q)); line(im,[(X-70*q,y-h*.9),(X+70*q,y-h*.9)],c,max(1,9*q))
        if pr: 
            for d in(-1,1): 
                a,b=(pr[0]+d*62*pr[2],pr[1]),(X+d*62*q,y-h*.92); line(im,[(a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u+60*q*u*(1-u)) for u in np.linspace(0,1,10)],c,1)
        pr=(X,y-h*.92,q)
def comma(im,x,y,s,c):
    pts=[]; 
    for a in np.linspace(-200,75,40): r=math.radians(a); pts.append((x+.5*s*math.cos(r),y+.5*s*math.sin(r)))
    circ(im,x,y,.5*s,c); poly(im,[(x+.5*s,y+.0*s),(x+.5*s,y+.25*s),(x+.36*s,y+.72*s),(x+.02*s,y+1.12*s),(x-.3*s,y+1.32*s),(x-.36*s,y+1.22*s),(x-.08*s,y+.98*s),(x+.08*s,y+.7*s),(x+.1*s,y+.45*s)],c)
def city(im,seed,y,hmax,c,lit=(255,214,140),la=1.,n=34,sp=W+200,x0=-60,grn=0.):
    r=np.random.RandomState(seed); x=x0
    while x<x0+sp:
        w=r.randint(50,130); k=math.exp(-((x-960)/520)**2); h=hmax*(.18+.25*r.rand()+.6*k*r.rand()); box(im,x,y-h,x+w,y+4,sc(c,.8+.4*r.rand()))
        for yy in range(int(y-h+14),int(y-8),18):
            for xx in range(int(x+8),int(x+w-10),15):
                if r.rand()<.34: cv2.rectangle(im,(xx,yy),(xx+7,yy+9),sc(mixc(lit,(120,230,180),grn*r.rand()),la*(.45+.55*r.rand())),-1)
        x+=w+r.randint(-6,16)
def booth(im,L,R,t=0,turn=0.,he=True,she=True,sheback=0.,dy=0,hebow=0.,shebow=0.,gl=1.,lampface=0.,phoneoff=False,shestand=0.):
    "cross-section of two rooms; L,R light levels"
    y0,y1,xl,xm,xr=170,860,250,960,1670
    fl=1+.012*math.sin(t*9.1)
    box(im,xl,y0,xm-5,y1,mixc((10,11,16),(110,78,52),L*fl)); box(im,xm+5,y0,xr,y1,mixc((12,12,18),(190,126,108),R*fl))
    for k in range(9): # wall panels
        X=xl+k*79; line(im,[(X,y0),(X,y1)],mixc((14,15,20),(92,62,42),L),2); X=xm+5+k*79; line(im,[(X,y0),(X,y1)],mixc((16,15,22),(192,126,112),R),2)
    box(im,xl,y1-34,xm-5,y1,mixc((7,8,12),(66,44,34),L)); box(im,xm+5,y1-34,xr,y1,mixc((9,9,14),(150,84,78),R))
    # lamps
    line(im,[(1330,y0),(1330,y0+90)],mixc((30,28,34),(120,80,70),R),4); poly(im,[(1290,y0+130),(1310,y0+88),(1350,y0+88),(1370,y0+130)],mixc((34,30,36),(250,214,160),R)); glow(im,1330,y0+150,300,(120,80,60),R*.5)
    lx=640-60*lampface; line(im,[(420,y1-34),(420,y1-190)],mixc((34,30,34),(140,100,70),L),6); poly(im,[(378,y1-180),(398,y1-240),(442,y1-240),(462,y1-180)],mixc((38,33,36),(255,204,130),L)); glow(im,420,y1-190,330,(170,104,56),L*.9)
    sl=.3+.85*L; sr=.14+.95*R
    if he:
        f=1 if turn<.5 else -1; X=700-abs(turn-.5)*0; k=abs(turn-.5)*2 if 0<turn<1 else 1
        hd=seated(im,X-20*f,y1-34,520,f,coat=(74,64,66),hair=(70,52,42),shade=sl,phone=not phoneoff,bow=hebow)
        if lampface: glow(im,hd[0],hd[1],150,(255,190,120),lampface*.35)
        line(im,[(hd[0]+16*f,hd[1]+34)]+[(hd[0]+16*f+(xm-40-hd[0]-16*f)*u,hd[1]+34+230*math.sin(u*math.pi)*.8+(y1-300-hd[1])*u*.4) for u in np.linspace(.05,1,18)],mixc((24,22,26),(30,24,22),L),3)
    if she:
        f=-1 if sheback<.5 else 1; X=1235 if sheback<.5 else 1090
        hd2=seated(im,X,y1-34,490,f,coat=PINK,pants=(196,110,128),hair=BLOND,long=True,shade=sr,skin=(236,184,150),skirt=True,bow=shebow,chair=(120,80,84)); 
        line(im,[(hd2[0]+12*f,hd2[1]+30)]+[(hd2[0]+(xm+40-hd2[0])*u,hd2[1]+30+210*math.sin(u*math.pi)*.8+(y1-300-hd2[1])*u*.4) for u in np.linspace(.05,1,18)],mixc((22,20,26),(60,30,34),R),3)
    # the glass
    b=max(L,R); box(im,xm-5,y0,xm+5,y1,mixc((60,72,80),(210,232,236),.25+.6*b*gl)); glow(im,xm,(y0+y1)/2,90,(70,96,104),.6*gl*b,3.4)
    rect(im,xl,y0,xr,y1,(64,60,62),3)
    return
def dash(im,p,q,c,a,t,w=4,gap=26): lay(im,a,lambda z:(_dash(z,(p[0]+2,p[1]+3),(q[0]+2,q[1]+3),(40,24,24),1,t,w,gap),_dash(z,p,q,c,1,t,w,gap)))
def _dash(im,p,q,c,a,t,w=3,gap=26):
    L=math.hypot(q[0]-p[0],q[1]-p[1]); n=int(L/gap); o=(t*1.6)%1
    for i in range(n+1):
        u0=(i+o-.5)*gap/L; u1=u0+13/L
        if u1<=0 or u0>=1: continue
        u0,u1=cl(u0),cl(u1); line(im,[(p[0]+(q[0]-p[0])*u0,p[1]+(q[1]-p[1])*u0),(p[0]+(q[0]-p[0])*u1,p[1]+(q[1]-p[1])*u1)],sc(c,a),w)
def note(im,p,q,s,a,c=CR,an='lm',size=27):
    "lecture note: thin line and label"
    if a<=0: return
    def d(z): line(z,[p,(p[0]+(q[0]-p[0])*a,p[1]+(q[1]-p[1])*a)],c,2); circ(z,*p,5,c)
    lay(im,min(1,a*1.2),d); T(im,s,q[0]+(14 if an[0]=='l' else -14 if an[0]=='r' else 0),q[1]-(22 if an[0]=='m' else 0),c,ez(a*2-1),'Regular',size,an)
def zoom(im,z,cx=W/2,cy=H/2):
    if abs(z-1)<1e-4: return im
    return cv2.warpAffine(im,np.float32([[z,0,cx-z*cx],[0,z,cy-z*cy]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def q2(im,ls,t,t0,t1,src=None,y=430,size=78,c=CR):
    a=win(t,t0,t1,.6)
    for j,l in enumerate(ls): T(im,l,W/2,y+j*size*1.18-(len(ls)-1)*size*.59,c,min(a,up(t,t0+j*.5,.7)),'cgi',size)
    if src: T(im,src,W/2,y+len(ls)*size*.62+50,GOLD,min(a,up(t,t0+.8,.8)),'Regular',21,tr=4)
yy,xx=np.mgrid[0:H,0:W]; VG=(255*(1-.42*np.clip(((xx-W/2)/(W/2))**2*.55+((yy-H/2)/(H/2))**2*.55,0,1)**1.2)); r_=np.random.RandomState(1)
PAP=cv2.GaussianBlur(r_.randn(H,W).astype(np.float32),(0,0),1.1); PAP=PAP/PAP.std()*3.2+cv2.resize(cv2.GaussianBlur(r_.randn(135,240).astype(np.float32),(0,0),3),(W,H))*14
VG=cv2.merge([(VG+PAP).clip(0,255).astype(np.uint8)]*3)
GR=[cv2.resize(r_.normal(0,1,(H//2+40,W//2+40)).astype(np.float32),(W+80,H+80))*7 for _ in range(3)]; GRp=[g.clip(0,60).astype(np.uint8) for g in GR]; GRn=[(-g).clip(0,60).astype(np.uint8) for g in GR]
import os
CLEAN=os.environ.get('CLEAN'); _q=np.random.RandomState(5); GP0=np.repeat((_q.rand(H,W)<.3).astype(np.uint8)[...,None],3,2); GN0=np.repeat((_q.rand(H,W)<.3).astype(np.uint8)[...,None],3,2)
def finish(im,n):
    im=cv2.multiply(im,VG,scale=1/255.)
    if CLEAN: return cv2.subtract(cv2.add(im,GP0),GN0)
    r=np.random.RandomState(n//2); i=r.randint(3); x,y=r.randint(80),r.randint(80)
    return cv2.subtract(cv2.add(im,cv2.merge([GRp[i][y:y+H,x:x+W]]*3)),cv2.merge([GRn[i][y:y+H,x:x+W]]*3))
