import json,sys,math,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageOps
cv2.setNumThreads(1)
W,H,FPS=1920,1080,24
M=json.load(open('/tmp/dc3/meta.json')); MK={m['key']:m for m in M}
IN='/usr/share/fonts/opentype/inter/'; SE='/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf'
def F(n,s): return ImageFont.truetype(SE if n=='serif' else IN+f'Inter-{n}.otf',s)
WH=(236,232,224); GOLD=(214,170,86); TEAL=(84,140,140); DIM=(128,124,116); RED=(170,60,48); BG=(14,14,13)
def cl(x,a=0.,b=1.): return max(a,min(b,x))
def ez(x): x=cl(x); return x*x*(3-2*x)
def up(t,a,d=1.2): return ez((t-a)/d)
def base(): return np.full((H,W,3),BG,np.uint8)
def mul(im,a):
    return im if a>=.999 else cv2.convertScaleAbs(im,alpha=max(a,0))
def P(x,y): return (int(round(x*16)),int(round(y*16)))
def col(c,a=1.): return tuple(int(b+(x-b)*cl(a)) for x,b in zip(c,BG))
def line(im,pts,c,w=2,closed=False):
    a=np.array([[P(x,y)] for x,y in pts],np.int32); cv2.polylines(im,[a],closed,c,w,cv2.LINE_AA,4)
def poly(im,pts,c): cv2.fillPoly(im,[np.array([P(x,y) for x,y in pts],np.int32)],c,cv2.LINE_AA,4)
def circ(im,x,y,r,c,w=2):
    if r>0: cv2.circle(im,P(x,y),int(r*16),c,w,cv2.LINE_AA,4)
def rect(im,x0,y0,x1,y1,c,w=2): line(im,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],c,w,True)
def add(im,layer): return cv2.add(im,layer)
_c={}
def glow(x,y,r,c,a=1.,out=None,sy=1.):
    "additive glow, computed at quarter size"
    key=(round(r),c,sy)
    if key not in _c:
        R=int(r*3/4)+2; yy,xx=np.mgrid[-R:R+1,-R:R+1]; g=np.exp(-(xx**2+(yy/sy)**2)/(2*(r/4)**2)); g[g<.012]=0
        _c[key]=cv2.resize((g[...,None]*np.array(c)).astype(np.float32),None,fx=4,fy=4,interpolation=cv2.INTER_LINEAR).clip(0,255).astype(np.uint8)
    s=_c[key]; hh,ww=s.shape[:2]; x0,y0=int(x-ww/2),int(y-hh/2)
    X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(W,x0+ww),min(H,y0+hh)
    if X1<=X0 or Y1<=Y0 or a<=0: return
    out[Y0:Y1,X0:X1]=cv2.add(out[Y0:Y1,X0:X1],mul(s[Y0-y0:Y1-y0,X0-x0:X1-x0],a))
def layer_text(draws):
    im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im)
    for x,y,s,fo,an,tr in draws:
        if tr:
            w=sum(d.textlength(ch,font=fo)+tr for ch in s)-tr; xx=x-(w/2 if an[0]=='m' else 0)
            for ch in s: d.text((xx,y),ch,font=fo,fill=255,anchor='l'+an[1]); xx+=d.textlength(ch,font=fo)+tr
        else: d.text((x,y),s,font=fo,fill=255,anchor=an)
    a=np.array(im); ys=np.where(a.any(1))[0]; xs=np.where(a.any(0))[0]; b=(ys[0],ys[-1]+1,xs[0],xs[-1]+1)
    return b,a[b[0]:b[1],b[2]:b[3]]
def put(im,tl,c,a):
    if a<=0.004: return
    (y0,y1,x0,x1),m=tl; r=im[y0:y1,x0:x1]; al=cv2.merge([mul(m,a)]*3)
    inv=cv2.multiply(r,255-al,scale=1/255.); r[:]=cv2.add(inv,cv2.multiply(np.full_like(r,c),al,scale=1/255.))
_t={}
def T(im,s,x,y,c,a,font='Light',size=30,an='mm',tr=0):
    k=(s,x,y,font,size,an,tr)
    if k not in _t: _t[k]=layer_text([(x,y,s,F(font,size),an,tr)])
    put(im,_t[k],c,a)
def wrap(s,fo,mw):
    d=ImageDraw.Draw(Image.new('L',(8,8))); 
    if d.textlength(s,font=fo)<=mw: return [s]
    ws=s.split(); best=None
    for n in range(2,5):
        # balanced split
        tot=d.textlength(s,font=fo)/n; ls=[];cur=''
        for w in ws:
            t=(cur+' '+w).strip()
            if cur and len(ls)<n-1 and d.textlength(t,font=fo)>tot*1.08: ls.append(cur);cur=w
            else: cur=t
        ls.append(cur)
        if max(d.textlength(l,font=fo) for l in ls)<=mw: return ls
    return ls
SH=np.ones((H,1),np.float32)
for y in range(H): SH[y]=1-.62*ez((y-700)/260)
SH3=cv2.merge([np.repeat((SH*255).astype(np.uint8),W,1)]*3)
def caps(im,m,t,skip=()):
    for i,(a,b,s) in enumerate(m['caps']):
        if i in skip: continue
        nxt=m['caps'][i+1][0] if i+1<len(m['caps']) else 1e9
        e=min(b+.7,nxt-.05); al=min(up(t,a-.15,.35),1-up(t,e-.3,.3))
        if al<=0: continue
        k=('cap',s)
        if k not in _t:
            fo=F('Light',38); ls=wrap(s,fo,1360); y0=958-(len(ls)-1)*27
            _t[k]=layer_text([(W/2,y0+j*54,l,fo,'mm',0) for j,l in enumerate(ls)])
            (y0_,y1_,x0_,x1_),mm=_t[k]; p=44; big=cv2.copyMakeBorder(mm,p,p,p,p,cv2.BORDER_CONSTANT,value=0); y1c=min(H,y1_+p)
            big=cv2.convertScaleAbs(cv2.GaussianBlur(cv2.dilate(big,np.ones((9,9),np.uint8)),(0,0),13),alpha=.85)[:y1c-(y0_-p)]; _t[k+('s',)]=((y0_-p,y1c,x0_-p,x1_+p),big)
        put(im,_t[k+('s',)],(8,8,7),al); put(im,_t[k],WH,al)
def ph(name,bw=True,cy=.5,zoom=1.,cx=.5,gain=1.,flip=False,sat=.75):
    k=('ph',name,bw,cy,zoom,cx,gain,flip)
    if k in _c: return _c[k]
    f=name if name[0]=='/' else f'/mnt/project-files/IMG_{name}.jpeg'
    im=ImageOps.exif_transpose(Image.open(f)).convert('RGB'); w,h=im.size
    cw=min(w,h*16/9)/zoom; ch=cw*9/16; x=(w-cw)*cx; y=(h-ch)*cy
    im=im.crop((int(x),int(y),int(x+cw),int(y+ch))).resize((2112,1188),Image.LANCZOS)
    if bw: im=ImageOps.autocontrast(im.convert('L'),cutoff=.5).convert('RGB')
    else:
        g=im.convert('L').convert('RGB'); im=Image.blend(g,im,sat)
    a=np.array(im)
    if flip: a=a[:,::-1].copy()
    if bw: a=(a*np.array([1.,.985,.95])).astype(np.uint8)
    a=cv2.convertScaleAbs(a,alpha=gain); _c[k]=a; return a
yy,xx=np.mgrid[0:H,0:W]; VG=(255*(1-.5*np.clip(((xx-W/2)/(W/2))**2*.55+((yy-H/2)/(H/2))**2*.55,0,1)**1.3)).astype(np.uint8); VG=cv2.merge([VG]*3)
def kb(a,p,z0=1.0,z1=1.08,dx=0,dy=0,vig=True):
    "slow camera move, p in 0..1"
    z=(z0+(z1-z0)*p)*(W/2112); cx,cy=1056+dx*(p-.5),594+dy*(p-.5)
    A=np.float32([[z,0,W/2-z*cx],[0,z,H/2-z*cy]]); r=cv2.warpAffine(a,A,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return cv2.multiply(r,VG,scale=1/255.) if vig else r
def mix(a,b,x): return a if x<=0 else b if x>=1 else cv2.addWeighted(a,1-x,b,x,0)
def shade(im): return cv2.multiply(im,SH3,scale=1/255.)
RN=np.random.RandomState(4)
DU=RN.rand(170,5)
def beam_img(k=[None]):
    if k[0] is None:
        h,w=H//2,W//2; y,x=np.mgrid[0:h,0:w]; X=x-60; Y=y-120.; 
        ang=np.arctan2(Y-X*.17,np.maximum(X,1)); g=np.exp(-(ang/.17)**4)*np.clip(1-X/1150,0,1)**.8*(X>0)
        k[0]=(cv2.resize(g.astype(np.float32),(W,H))[...,None]*np.array([150,142,122])).clip(0,255).astype(np.uint8)
    return k[0]
def beam(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]
    fl=1+.05*math.sin(t*31)+.04*math.sin(t*47.3)
    a=up(t,0.1,1.2)*fl
    cut=c[2]+ (m['caps'][2][1]-c[2])*.66
    if cut<t<cut+.28: a=0
    if t>cut+.28: a*=1-.75*up(t,cut+.5,2.2)
    im=add(im,mul(beam_img(),a*.8)); glow(120,240,70,(255,244,214),a,im)
    for px,py,sp,sz,ph_ in DU:
        X=(px*1700+t*sp*26)%1700+140; ce=240+(X-120)*.17; sprd=(X-120)*.16; Y=ce+(2*((py+t*.012*(sp-.5))%1)-1)*sprd
        b=a*(.35+.65*math.sin(t*(1+sp)+ph_*6)**2)*(1-X/2300); circ(im,X,Y,.8+sz*1.8,tuple(int(v*min(1,.62+b*.4)) for v in (255,246,222)),-1) if b>.42 else 0
    big=min(up(t,c[0]-.1,.5),1-up(t,c[1]-.7,.6)); T(im,'Can a film think?',W/2,560,WH,big,'serif',112)
    caps(im,m,t,(0,)); return im
def title(m,t,d):
    im=base(); a=min(up(t,.3,1.4),1-up(t,d-1.1,1))
    s=1+.05*math.sin(t*1.1); glow(W/2,470,300,(74,62,38),a*s,im)
    w=560*up(t,.4,2.6); line(im,[(W/2-w,610),(W/2+w,610)],col(GOLD,a),1)
    T(im,'Deleuze and Cinema',W/2,500,WH,min(up(t,.6,1.6),a),'serif',136)
    T(im,'PART ONE',W/2,668,GOLD,min(up(t,1.8,1.2),a),'Light',26,tr=12)
    T(im,'Can cinema think?',W/2,736,WH,min(up(t,2.4,1.2),a),'Light',42); return im
def klass(m,t,d):
    c=[x[0] for x in m['caps']]
    a=kb(ph('0124',cy=.35,gain=.8),t/d,1.0,1.1,40,-30); b=kb(ph('0147',cy=.52,gain=.95),t/d,1.0,1.12,0,-60)
    im=mix(a,b,up(t,c[2]-1.2,2.)); im=shade(im)
    al=min(up(t,c[1]-.1,.9),1-up(t,c[2]-1.,.8)); 
    if al>0: im=mul(im,1-.55*al)
    T(im,'Gilles Deleuze',W/2,470,WH,al,'serif',110); T(im,'1925 – 1995',W/2,570,GOLD,al,'Light',28,tr=8)
    caps(im,m,t); return im
def strip(im,x0,x1,y,h,off,a,dot=True):
    line(im,[(x0,y),(x1,y)],col(DIM,a),2); line(im,[(x0,y+h),(x1,y+h)],col(DIM,a),2)
    for x in np.arange(x0-off%28,x1,28):
        if x>x0+2 and x<x1-14:
            for yy_ in (y+8,y+h-20): cv2.rectangle(im,P(x,yy_),P(x+12,yy_+12),col((92,90,84),a),-1,cv2.LINE_AA,4)
    fw=h*1.0
    for i,x in enumerate(np.arange(x0-off%fw,x1,fw)):
        l,r=max(x+8,x0),min(x+fw-8,x1)
        if r-l>10: rect(im,l,y+30,r,y+h-30,col((120,117,108),a),1)
        if dot:
            n=int(off//fw)+i; X=x+fw/2+math.sin(n*.55)*fw*.26; Y=y+h/2+math.cos(n*.55)*h*.12
            if x0+8<X<x1-8: circ(im,X,Y,6,col(GOLD,a),-1)
def books(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; s=m['caps'][0]; L=s[1]-s[0]
    end=1-up(t,d-.9,.9)
    for i,(cx,t1,t2,yr,st,cc) in enumerate([(620,'The','Movement-Image','1983',s[0]+L*.27,TEAL),(1300,'The','Time-Image','1985',s[0]+L*.66,GOLD)]):
        a=up(t,st,1.1)*end; dy=26*(1-up(t,st,1.4)); 
        if a<=0: continue
        rect(im,cx-190,170+dy,cx+190,730+dy,col((150,146,136),a),2); line(im,[(cx-172,170+dy),(cx-172,730+dy)],col((90,88,82),a),1)
        T(im,t1,cx,252,WH,a,'serif',34); T(im,t2,cx,302,WH,a,'serif',44); T(im,yr,cx,690,cc,a,'Light',22,tr=6)
        if i==0:
            for k in range(7):
                q=((t*.22+k/7)%1); circ(im,cx-140+280*q,500+46*math.sin(q*6.28),4+3*math.sin(q*3.14),col(TEAL,a*math.sin(q*3.14)*(1 if k else 1)),-1)
            line(im,[(cx-140+280*q,500+46*math.sin(q*6.28)) for q in np.linspace(0,1,50)],col(TEAL,a*.4),1)
        else:
            for k in range(4):
                q=((t*.14+k/4)%1); circ(im,cx,500,110*q,col(GOLD,a*(1-q)),1)
            glow(cx,500,34,(210,166,84),a*(.8+.2*math.sin(t*1.6)),im)
    q=up(t,c[2],1.8)*end; line(im,[(818,500),(818+284*q,500)],col(WH,.6*q),1)
    if q>0: glow(960,500,60,(120,116,104),q*(.6+.3*math.sin(t*2)),im)
    caps(im,m,t); return im
def train(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; a=up(t,.5,1.4)*(1-up(t,d-.9,.9)); fl=1+.06*math.sin(t*41)+.05*math.sin(t*23.7)
    x0,y0,x1,y1=500,130,1420,790; sc=im[y0:y1,x0:x1].copy(); sc[:]=(np.array((34,33,30))*a*fl).astype(np.uint8)
    hx,hy=590,210; g=ez((t-c[0])/(d-c[0]-1))**2
    L=lambda pts,k,w=2: line(sc,pts,tuple(int(v*k*a*fl) for v in (190,185,170)),w)
    for e in (-520,-130): L([(hx,hy),(hx+e*1.5,hy+690)],.75,2)
    for k in range(16):
        q=((k/16+0)%1)**2.2; y=hy+690*q; L([(hx-560*1.5*q,y),(hx-90*1.5*q,y)],.45*(.3+q),1+int(3*q))
    L([(0,hy),(920,hy)],.35,1)
    for k in range(9): # platform and lamps
        q=(k/8)**2; X=hx+30+330*q; L([(X,hy+10+120*q),(X,hy-10-190*q)],.5*(.3+q),1+int(2*q))
    L([(hx,hy),(hx+360,660)],.6,2)
    s=.05+1.15*g; bx,by=hx-300*g*1.1,hy+225*g; w_=170*s; h_=250*s
    poly(sc,[(bx-w_,by-h_),(bx+w_,by-h_),(bx+w_,by+h_*.75),(bx-w_,by+h_*.75)],tuple(int(v*a) for v in (16,16,15))); 
    line(sc,[(bx-w_,by-h_),(bx+w_,by-h_),(bx+w_,by+h_*.75),(bx-w_,by+h_*.75)],tuple(int(v*a*fl) for v in (150,146,134)),2,True)
    im[y0:y1,x0:x1]=sc
    gl=np.zeros_like(im); glow(x0+bx,y0+by-h_*.35,max(8,round(90*s/6)*6),(255,240,200),a*fl,gl); im[y0:y1,x0:x1]=cv2.add(im[y0:y1,x0:x1],gl[y0:y1,x0:x1])
    r=np.random.RandomState(int(t*12)); X=int(r.randint(x0,x1)); 
    if r.rand()<.6: cv2.line(im,(X,y0),(X,y1),tuple(int(v*a) for v in (70,68,62)),1)
    rect(im,x0,y0,x1,y1,col((140,136,126),a),2); caps(im,m,t); return im
HEADS=[]
for row,(y,s,n) in enumerate([(700,44,13),(770,60,10),(870,84,8)]):
    for i in range(n): HEADS.append((W/2+(i-(n-1)/2)*(s*2.9)+(row%2)*24,y+RN.randint(-8,9),s,row))
def heads(im,rows=(0,1,2),dark=(5,5,5),a=1.):
    for x,y,s,r in HEADS:
        if r in rows:
            c=tuple(int(v*(1+r*.0)) for v in dark); cv2.ellipse(im,P(x,y),(int(s*.62*16),int(s*.8*16)),0,0,360,c,-1,cv2.LINE_AA,4); cv2.ellipse(im,P(x,y+s*1.75),(int(s*1.25*16),int(s*1.05*16)),0,0,360,c,-1,cv2.LINE_AA,4)
def jar(x,y,s): return [(x+s*a,y+s*b) for a,b in [(-.18,-1),(.18,-1),(.15,-.72),(.42,-.4),(.5,0),(.4,.45),(.22,.8),(-.22,.8),(-.4,.45),(-.5,0),(-.42,-.4),(-.15,-.72)]]
def bird(x,y,s,f): return [(x-s,y-s*.5*f),(x-s*.35,y-s*.12),(x,y+s*.04),(x+s*.35,y-s*.12),(x+s,y-s*.5*f),(x+s*.3,y+s*.14),(x,y+s*.26),(x-s*.3,y+s*.14)]
def tree(x,y,s): 
    o=[(x-s*.05,y+s),(x-s*.04,y+s*.2)]
    for k in range(15):
        th=math.pi*(1.15-k/14*1.3); r=s*(.62+.1*math.sin(k*2.3)); o.append((x+r*math.cos(th),y-s*.15-r*.9*math.sin(th)))
    return o+[(x+s*.04,y+s*.2),(x+s*.05,y+s)]
def cave(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; fl=1+.07*math.sin(t*7.3)+.05*math.sin(t*12.1+1)+.03*math.sin(t*19)
    a=up(t,.1,1.6)*(1-up(t,d-.8,.8)); sun=up(t,c[2],4)
    g=np.zeros((H,W,3),np.uint8); glow(W/2,420,420,(196,104,40),a*fl*(1-.55*sun),g,sy=.72)
    sh=np.full((H//4,W//4),255,np.uint8); u=t*46
    for f_,x,y,s in [(jar,300+u,430,190),(tree,900+u*.9,440,230),(jar,1500+u,470,150),(tree,-250+u*1.1,430,210)]: cv2.fillPoly(sh,[np.array([P(p/4,q/4) for p,q in f_(x,y,s)],np.int32)],70,cv2.LINE_AA,4)
    cv2.fillPoly(sh,[np.array([P(p/4,q/4) for p,q in bird(700+u*2.2,250+20*math.sin(t),110,math.sin(t*5))],np.int32)],70,cv2.LINE_AA,4)
    sh=cv2.resize(cv2.GaussianBlur(sh,(0,0),2.2),(W,H)); g=cv2.multiply(g,cv2.merge([sh]*3),scale=1/255.); im=cv2.add(im,g)
    if sun>0: glow(1690,150,240,(255,238,196),sun*a*.95,im); glow(1690,150,60,(255,255,250),sun*a,im)
    heads(im,(2,),(6,5,4)); im=cv2.multiply(im,SH3,scale=1/255.); caps(im,m,t); return im
def cinema(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; a=up(t,.2,1.2); fl=1+.02*math.sin(t*29); off=up(t,c[3]-.7,.5)
    x0,y0,x1,y1=410,90,1510,709
    shots=['0178','0160','0177','0123']; n=(t/3.3); k=int(n)%4; A=kb(ph(shots[k],gain=.95),(n%1),1,1.05,vig=False)
    s=cv2.resize(A,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA); lv=a*(1-off)*fl
    glow(W/2,400,520,(70,69,64),lv*.9,im,sy=.7); im[y0:y1,x0:x1]=np.maximum(mul(s,lv),im[y0:y1,x0:x1]*0+8)
    heads(im,(0,1,2),(4,4,4))
    if off>0:
        r2=[h for h in HEADS]; q=up(t,c[3]+.2,2.4); fin=1-up(t,d-.9,.9)
        for i,(x,y,s_,r) in enumerate(r2):
            b=up(t,c[3]+.1+(i*7%31)*.07,.9)*fin; 
            if b>0: glow(x,y-s_*.1,14+6*r,(230,184,96),b*(.75+.25*math.sin(t*2+i)),im)
        for i,(x,y,s_,r) in enumerate(r2):
            j=(i*5+7)%len(r2); X,Y=r2[j][0],r2[j][1]; b=up(t,c[3]+1+(i%9)*.16,1.4)*fin
            if b>0: 
                pts=[((1-u)**2*x+2*u*(1-u)*(x+X)/2+u*u*X,(1-u)**2*y+2*u*(1-u)*(min(y,Y)-240)+u*u*Y) for u in np.linspace(0,b,24)]; line(im,pts,col(GOLD,.38*b),1)
    im=cv2.multiply(im,SH3,scale=1/255.) if off==0 else im
    caps(im,m,t); return im
def four(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; end=1-up(t,d-.8,.8); xs=[330,750,1170,1590]
    for i,lab in enumerate(['CONCEPTS','LINES AND COLOURS','SOUNDS','MOVEMENT AND TIME']):
        x=xs[i]; a=up(t,c[i+1],1.)*end*(1 if i==3 or t<c[4] else 1-.55*up(t,c[4],1)); 
        if a<=0: continue
        T(im,lab,x,730,GOLD if i==3 else DIM,a,'Light',20,tr=5)
        if i==0:
            N=[(0,-110),(105,-35),(70,95),(-70,95),(-105,-35)]
            for p in range(5):
                for q in range(p): line(im,[(x+N[p][0],430+N[p][1]),(x+N[q][0],430+N[q][1])],col((110,108,100),a*(.5+.4*math.sin(t+p+q))),1)
                circ(im,x+N[p][0],430+N[p][1],9,col(WH,a),-1)
        if i==1:
            for k,(cc,dx,dy,r) in enumerate([((60,110,112),-60,-40,60),((190,136,54),50,0,70),((140,48,38),-15,75,48)]): glow(x+dx+12*math.sin(t*.7+k),430+dy+10*math.cos(t*.6+k),r,cc,a*.85,im)
            line(im,[(x-130+260*u,520-210*u+50*math.sin(u*7+t*.5)) for u in np.linspace(0,up(t,c[2],2.2),60)],col(WH,a),2)
        if i==2:
            for k in range(5): line(im,[(x-140+280*u,430+(k-2)*42+(20*math.sin(u*9.4+t*(2+k*.3)+k))*math.sin(u*math.pi)) for u in np.linspace(0,1,70)],col(TEAL if k%2 else WH,a*.8),2)
        if i==3:
            strip(im,x-190,x+190,350,160,t*70,a)
            r=60+3*math.sin(t); cx,cy=x,610; 
            circ(im,cx,cy,46,col(GOLD,a),2); th=t*1.2; line(im,[(cx,cy),(cx+36*math.sin(th),cy-36*math.cos(th))],col(WH,a),2)
    caps(im,m,t); return im
def quote(m,t,d,idx,lines,src,gfx):
    im=base(); st=m['caps'][idx][0]; e=1-up(t,d-.8,.8); gfx(im,t,e)
    for j,l in enumerate(lines): T(im,l,W/2,480+j*96-(len(lines)-1)*48,WH,up(t,st-.2+j*1.1,1.)*e,'serif',74)
    T(im,src,W/2,480+(len(lines))*48+62,GOLD,up(t,st+1.6,1.2)*e,'Light',21,tr=4)
    caps(im,m,t,(idx,)); return im
def q1(m,t,d): return quote(m,t,d,1,['“A creator only does','what he or she absolutely needs to do.”'],'GILLES DELEUZE  ·  WHAT IS A CREATIVE ACT?  ·  1987',lambda im,t,e:glow(W/2,480,360,(58,49,32),up(t,.2,1.5)*e*(1+.06*math.sin(t*1.3)),im,sy=.6))
def q2(m,t,d):
    def g(im,t,e):
        for k in range(9): line(im,[(x,480+(k-4)*34+46*math.sin(x/240+t*(.7+k*.05)+k*.35)) for x in range(0,W+1,24)],col(TEAL,.42*up(t,.2,1.2)*e*(1-abs(k-4)/6)),1)
    return quote(m,t,d,0,['“Cinema not only puts movement in the image,','it also puts movement in the mind.”'],'GILLES DELEUZE  ·  THE BRAIN IS THE SCREEN  ·  1986',g)
def nottalk(m,t,d):
    c=[x[0] for x in m['caps']]; e=1-up(t,d-1.,1)
    if t<c[2]-.6:
        im=base(); a=up(t,.4,1.)*(1-up(t,c[2]-1.6,.9)); r=np.random.RandomState(7)
        for side in (0,1):
            for k in range(8):
                y=220+k*62; w=r.randint(180,520); on=up(t,1.+k*1.1+side*.5,.8)*a; x=300 if side==0 else 1620-w
                for q in range(0,int(w*on),14): cv2.rectangle(im,P(x+q,y),P(x+q+9,y+3),col((130,126,118),on*.8),-1,cv2.LINE_AA,4)
        caps(im,m,t); return im
    s,b,_=m['caps'][2]; L=b-s; A=kb(ph('0141',cy=.62,cx=.0,zoom=1.7,gain=.95),(t-c[2])/8,1,1.05); B=kb(ph('0175',cy=.72,cx=.78,zoom=3.4),(t-c[2])/8,1,1.04); C=kb(ph('0177',cy=0,gain=1.),(t-c[2])/(d-c[2]),1.0,1.1,0,-50)
    im=A if t<s+L*.52 else B if t<s+L*.72 else C
    im=mul(shade(im),up(t,c[2]-.6,.7)*e); caps(im,m,t); return im
def encounter(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; e=1-up(t,d-.8,.8); hit=c[1]+.2; a=up(t,.3,1.)*e; y=640
    line(im,[(160,y),(W-160,y)],col(DIM,.6*a),1); x=160+800*cl(t/hit)
    if t<hit: circ(im,x,y,8,col(WH,a),-1)
    else:
        for k in range(6):
            r=(t-hit)*85-k*95
            if 0<r<900: circ(im,960,y,r,col(GOLD,a*(1-r/900)*.8),2)
        glow(960,y,50,(230,186,100),a*(.75+.25*math.sin(t*2)),im); 
    big=min(up(t,c[1]-.2,.9),1-up(t,c[2]-.6,.6)); T(im,'“Something in the world forces us to think.”',W/2,330,WH,big,'serif',80)
    T(im,'GILLES DELEUZE  ·  DIFFERENCE AND REPETITION  ·  1968',W/2,430,GOLD,min(big,up(t,c[1]+1,1)),'Light',21,tr=4)
    caps(im,m,t,(1,)); return im
def cliche(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; hole=c[3]+.4; e=1-up(t,d-1.2,1.2); hw,hh=1920/9,1080/7
    dim=1-.72*up(t,c[2]+2.5,3)
    if t<hole+3.2:
        for i in range(9):
            for j in range(7):
                k=i*7+j; x,y=i*hw,j*hh; on=up(t,(k*37%63)*.055,.35)*dim
                if on<=0: continue
                n=int(t*2.6+k*.37)+k; r=n*7919%5; p=.5+.5*((n*31)%7)/7
                bgc=[(74,72,66),(48,72,72),(98,78,40),(84,38,32),(58,57,53)][r]
                cv2.rectangle(im,(int(x+5),int(y+5)),(int(x+hw-5),int(y+hh-5)),col(bgc,on*p),-1); X,Y=x+hw/2,y+hh/2; cc=col(WH,on*.6)
                if r==0: circ(im,X,Y,26,cc,2); poly(im,[(X-7,Y-12),(X+13,Y),(X-7,Y+12)],cc)
                elif r==1: [line(im,[(X-50,Y-18+q*18),(X+50-q*22,Y-18+q*18)],cc,2) for q in range(3)]
                elif r==2: line(im,[(X-24,Y),(X+24,Y)],cc,3); line(im,[(X,Y-24),(X,Y+24)],cc,3)
                elif r==3: poly(im,[(X-30,Y-16),(X+4,Y-16),(X+30,Y),(X+4,Y+16),(X-30,Y+16)],cc)
                else: line(im,[(X-40,Y+22),(X-12,Y-14),(X+10,Y+10),(X+22,Y-4),(X+42,Y+22)],cc,2)
    if t>hole:
        g=((t-hole)/3.4); R=40*ez(g*3)+1200*cl(g-.12)**2.2; A=kb(ph('0178',cy=.32,gain=1.02),cl((t-hole)/(d-hole)),1.0,1.1,0,-20)
        if R<1180:
            mk=np.zeros((H,W),np.uint8); circ(mk,960,500,R,255,-1); mk=cv2.merge([mk]*3) if R<3 else cv2.merge([cv2.resize(cv2.GaussianBlur(cv2.resize(mk,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),2),(W,H))]*3)
            im=cv2.add(cv2.multiply(im,255-mk,scale=1/255.),cv2.multiply(A,mk,scale=1/255.))
        else: im=A
        im=shade(im)
    else: im=shade(im)
    im=mul(im,e); caps(im,m,t); return im
def ecl1(m,t,d):
    c=[x[0] for x in m['caps']]; im=base(); lab=min(up(t,c[0],1),1-up(t,c[1]-.5,.6)); arrive=c[1]; a=up(t,arrive-.4,1.)
    T(im,"L’Eclisse",W/2,440,WH,lab,'serif',120); T(im,'MICHELANGELO ANTONIONI  ·  1962',W/2,550,GOLD,lab,'Light',24,tr=6)
    if t>arrive-.5:
        A=kb(ph('0141',cy=.45,gain=.95),(t-arrive)/(d-arrive),1.0,1.09,60,0); dk=1-.35*up(t,c[2]-.5,3); im=shade(mul(A,a*dk*(1-up(t,d-.5,.5)))) 
        # two paths that never meet
        q=up(t,arrive+.6,4.2); f=1-up(t,c[2]+1.,2.2); k=q*f*.0+min(q,1)*f
        if f>0:
            line(im,[(0,300),(820*q,300+130*q)],tuple(int(v*f) for v in GOLD),2) if q>.01 else 0; line(im,[(W,300),(W-820*q,300+130*q)],tuple(int(v*f) for v in GOLD),2) if q>.01 else 0
            circ(im,820*q,300+130*q,6,tuple(int(v*f) for v in WH),-1); circ(im,W-820*q,300+130*q,6,tuple(int(v*f) for v in WH),-1)
    caps(im,m,t); return im
def ecl2(m,t,d):
    c=[x[0]-.15 for x in m['caps']]; 
    S=[(0,ph('0123',cy=.7,gain=.95),1,1.05),(c[1],ph('0127',cy=.55,gain=.9),1,1.04),(c[2],ph('0178',cy=.42,zoom=2.4,cx=.65),1,1.05),(c[3],ph('0140',cy=.3,zoom=1.5,cx=.7,gain=.95),1,1.05),(c[4],ph('0141',cy=.665,cx=.2,zoom=3.1,gain=1.),1,1.05),(c[5]-.2,ph('0175',cy=.55,gain=.95),1,1.1)]
    i=max(k for k,s in enumerate(S) if t>=s[0]); s=S[i]; en=S[i+1][0] if i<5 else d
    im=shade(kb(s[1],(t-s[0])/(en-s[0]),s[2],s[3])); im=mul(im,up(t,0,.8)*(1-up(t,d-1.6,1.6))); caps(im,m,t); return im
def vase(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; lab=min(up(t,c[0],1),1-up(t,c[1]-.6,.6)); T(im,'Late Spring',W/2,440,WH,lab,'serif',120); T(im,'YASUJIRO OZU  ·  1949',W/2,550,GOLD,lab,'Light',24,tr=6)
    a=up(t,c[1]-.2,1.6)*(1-up(t,d-1.3,1.3))
    if a>0:
        va=up(t,c[2]+1.,2.); p=cl((t-c[1])/(d-c[1])); x0,y0,x1,y1=660,110,1260,770
        g=np.zeros((H,W,3),np.uint8); lum=.75+.25*math.sin(p*math.pi); glow(1000-120*p,380,330,(120,132,138),a*lum,g)
        q=np.zeros((H//4,W//4),np.uint8); sw=math.sin(t*.8)*7
        q[:]=255
        for k,(bx,ln) in enumerate([(740,1.),(860,.8),(1130,.9),(1210,.7)]):
            top=bx+sw*(1+.3*k)-60*p; cv2.line(q,P(bx/4-15*p,800/4),P(top/4,100/4),110,2+k%2,cv2.LINE_AA,4)
            for l in range(9):
                u=l/9; X=bx+(top-bx)*u; Y=780-660*u; s_=1 if l%2 else -1; tip=(X+s_*(74+10*math.sin(l))+sw*(1+u),Y+34+6*math.sin(t+l)); cv2.fillPoly(q,[np.array([P(z/4,w/4) for z,w in [(X,Y),((X+tip[0])/2,(Y+tip[1])/2-11),tip,((X+tip[0])/2,(Y+tip[1])/2+7)]],np.int32)],105,cv2.LINE_AA,4)
        q=cv2.resize(cv2.GaussianBlur(q,(0,0),1.3),(W,H)); g=cv2.multiply(g,cv2.merge([q]*3),scale=1/255.)
        im[y0:y1,x0:x1]=cv2.add(im[y0:y1,x0:x1],g[y0:y1,x0:x1])
        for k in range(4): X=x0+k*200; line(im,[(X,y0),(X,y1)],col((92,90,84),a),2 if k%3 else 4)
        for k in range(6): Y=y0+k*132; line(im,[(x0,Y),(x1,Y)],col((92,90,84),a),1 if k%5 else 4)
        if va>0:
            j=jar(960,640,170); fl=im.copy(); 
            pts=[]; n=len(j)
            for i in range(n):  # Catmull-Rom smoothing
                p0,p1,p2,p3=[np.array(j[(i+o)%n]) for o in (-1,0,1,2)]
                for u in np.linspace(0,1,8,endpoint=False): pts.append(tuple(.5*((2*p1)+(-p0+p2)*u+(2*p0-5*p1+4*p2-p3)*u*u+(-p0+3*p1-3*p2+p3)*u**3)))
            poly(fl,pts,(9,9,9)); im=mix(im,fl,va*a); line(im,pts,col((190,186,172),va*a*(.45+.3*lum)),2,True)
            line(im,[(560,778),(1360,778)],col((110,107,100),a),2)
    caps(im,m,t); return im
NN=[(W/2+RN.uniform(-1,1)*560,430+RN.uniform(-1,1)*265) for _ in range(46)]
ED=sorted({tuple(sorted((i,j))) for i in range(46) for j in sorted(range(46),key=lambda j:math.dist(NN[i],NN[j]))[1:4]},key=lambda e:NN[e[0]][0]+NN[e[1]][0])
def brain(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; e=1-up(t,d-.8,.8); a=up(t,.3,1.)*e
    s=m['caps'][1]; bt=s[0]+(s[1]-s[0])*.45
    big=min(up(t,bt,.8),1-up(t,c[2]-.7,.7)); k=a*(1-.72*big)
    rect(im,360,130,1560,740,col((140,136,126),k),2)
    for n,(i,j) in enumerate(ED):
        b=up(t,.8+n*.075,1.)*k
        if b<=0: continue
        A,B=NN[i],NN[j]; line(im,[A,(A[0]+(B[0]-A[0])*b/max(k,.01),A[1]+(B[1]-A[1])*b/max(k,.01))],col((104,110,106),b*.8),1)
        if n%3==0 and t>c[2]:
            u=(t*.45+n*.13)%1; circ(im,A[0]+(B[0]-A[0])*u,A[1]+(B[1]-A[1])*u,4,col(GOLD,k*math.sin(u*math.pi)),-1)
    for n,(x,y) in enumerate(NN):
        b=up(t,.5+n*.05,.6)*k; circ(im,x,y,3.5+1.5*math.sin(t*1.4+n),col(WH if n%4 else GOLD,b),-1)
        if n%9==0: glow(x,y,30,(150,118,60),b*(.5+.5*math.sin(t*1.2+n)),im)
    T(im,'“The brain is the screen.”',W/2,435,WH,big*e,'serif',100); caps(im,m,t); return im
def pent(x,y,r,o=0): return [(x+r*math.sin(o+6.2832*i/5),y-r*math.cos(o+6.2832*i/5)) for i in range(5)]
def mapp(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; e=1-up(t,d-.9,.9); xs=[240+288*i for i in range(6)]; y=560
    s=m['caps'][1]; mid=s[0]+(s[1]-s[0])*.62; at=[.5,c[1],mid,c[2],c[3],c[4]]
    line(im,[(xs[0],y),(xs[0]+(xs[5]-xs[0])*cl((t-.5)/(c[4]+1-.5)),y)],col((120,116,106),e*.8),1)
    for i,(l1,l2) in enumerate([('Can cinema','think?'),('The image','that moves'),('The','face'),('When action','breaks'),('The crystal','of time'),('A reason to believe','in this world')]):
        a=up(t,at[i],1.)*e
        if a<=0: continue
        x=xs[i]; cur=i==max(k for k in range(6) if t>=at[k]); cc=GOLD if cur else WH; circ(im,x,y,7,col(cc,a),-1); T(im,'I II III IV V VI'.split()[i],x,y+48,GOLD,a,'Light',20,tr=2); T(im,l1,x,y+100,WH,a,'serif',34); T(im,l2,x,y+140,WH,a,'serif',34)
        Y=370
        if i==0: circ(im,x,Y,58,col(cc,a),2); glow(x,Y,24,(220,176,92),a*(.7+.3*math.sin(t*2)),im)
        if i==1: strip(im,x-90,x+90,Y-55,110,t*60,a)
        if i==2: cv2.ellipse(im,P(x,Y),(46*16,64*16),0,0,360*up(t,at[2],1.6),col(cc,a),2,cv2.LINE_AA,4)
        if i==3: line(im,[(x-90,Y),(x-14,Y),(x-4,Y-22)],col(cc,a),2); line(im,[(x+16,Y+18),(x+26,Y),(x+90,Y)],col(cc,a*.6),2)
        if i==4:
            o=.1*math.sin(t); p=pent(x,Y,66,o); line(im,p,col(cc,a),2,True); [line(im,[(x,Y),q],col(TEAL,a),1) for q in p]
        if i==5: circ(im,x,Y,58,col(cc,a),2); [cv2.ellipse(im,P(x,Y),(int(58*16*abs(math.cos(t*.5+k*1.05))),58*16),0,0,360,col(TEAL,a),1,cv2.LINE_AA,4) for k in range(3)]; line(im,[(x-58,Y),(x+58,Y)],col(TEAL,a),1)
    caps(im,m,t); return im
def exercise(m,t,d):
    c=[x[0] for x in m['caps']]; A=kb(ph('0179',bw=False,cy=.3,gain=1.05),t/d,1.08,1.0,0,20); im=shade(mul(A,up(t,.1,1.4)*(1-up(t,d-1.6,1.6))))
    b=up(t,c[2]-.3,1.2)*(1-up(t,d-1.2,1.)); im=mul(im,1-.4*b)
    T(im,'Ask what it is thinking.',W/2,440,WH,min(up(t,c[3]-.1,.9),1-up(t,d-1.2,1.)),'serif',100); caps(im,m,t,(3,)); return im
def end(m,t,d):
    im=base(); a=1-up(t,d-2.4,2.2); glow(W/2,380,260,(120,98,56),up(t,.2,2.5)*a*(1+.06*math.sin(t*1.2)),im)
    T(im,'Next',W/2,350,GOLD,up(t,.8,1.2)*a,'Light',26,tr=8); T(im,'The image that moves',W/2,430,WH,up(t,1.2,1.4)*a,'serif',96)
    T(im,'A film and music by Reeraa',W/2,690,WH,up(t,3.2,1.4)*a,'Light',34); T(im,'DELEUZE AND CINEMA  ·  PART ONE OF SIX',W/2,750,DIM,up(t,3.8,1.4)*a,'Light',19,tr=4)
    T(im,'Music: Erosion of Silence',W/2,790,DIM,up(t,4.2,1.4)*a,'Light',22); return im
FN=dict(beam=beam,title=title,books=books,train=train,cave=cave,cinema=cinema,four=four,q1=q1,q2=q2,nottalk=nottalk,encounter=encounter,cliche=cliche,ecl1=ecl1,ecl2=ecl2,vase=vase,brain=brain,map=mapp,exercise=exercise,end=end); FN['class']=klass
_n=np.random.RandomState(1); GR=[np.clip(_n.normal(0,2.2,(H,W)),-6,6).astype(np.int8) for _ in range(6)]
GP=[cv2.merge([np.where(g>0,g,0).astype(np.uint8)]*3) for g in GR]; GM=[cv2.merge([np.where(g<0,-g,0).astype(np.uint8)]*3) for g in GR]
def frame(key,n):
    m=MK[key]; t=n/FPS; im=FN[key](m,t,m['frames']/FPS)
    if key not in('title','end'): T(im,'DELEUZE AND CINEMA  ·  III',60,1036,(112,109,102),1,'Light',15,an='lm',tr=3)
    k=(n//2)%6; return cv2.subtract(cv2.add(im,GP[k]),GM[k])
if __name__=='__main__':
    if sys.argv[1]=='sheet':
        js=[a.split(':') for a in sys.argv[3:]]; n=len(js); R=(n+2)//3; S=np.zeros((R*360,3*640,3),np.uint8)
        for i,(k,x) in enumerate(js): S[i//3*360:i//3*360+360,i%3*640:i%3*640+640]=cv2.resize(frame(k,int(float(x)*FPS)),(640,360),interpolation=cv2.INTER_AREA)
        cv2.imwrite(sys.argv[2],S[...,::-1])
    else:
        for key in sys.argv[2:]:
            e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-threads','2','-crf','20','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-vf','scale=out_color_matrix=bt709',f'/tmp/dc3/seg_{key}.mp4'],stdin=subprocess.PIPE)
            for n in range(MK[key]['frames']): e.stdin.write(frame(key,n).tobytes())
            e.stdin.close(); assert e.wait()==0; print(key,flush=True)
