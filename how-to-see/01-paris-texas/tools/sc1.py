from lib import *
C=lambda m:[x[0] for x in m['caps']]; E=lambda m:[x[1] for x in m['caps']]
def fr(t,d,a=.45,b=.4): return min(up(t,0,a),1-up(t,d-b,b))
def eyes(im,t,a,L=True,Rr=True):
    if L: dash(im,(722,432),(1175,450),(255,226,150),a,t)
    if Rr: dash(im,(1185,452),(974,412),(190,40,60),a,t); dash(im,(974,412),(1200,376),(190,40,60),a*.8,t)
def open_(m,t,d):
    c=C(m); im=np.full((H,W,3),(6,6,9),np.uint8); R=up(t,.2,1.6); booth(im,.12*R+.06*up(t,c[1],1),R,t)
    e=min(up(t,c[1],.8),1-up(t,c[2]-.5,.6)); half=(m['caps'][1][1]-c[1])*.45
    eyes(im,t,e,True,False); eyes(im,t,min(e,up(t,c[1]+half,.6)),False,True)
    im=zoom(im,1.42-.34*ez(t/6)-.08*cl(t/d),960,430-10); return im,()
def title(m,t,d):
    im=desert('dusk',t*14,y=800); glow(im,960,760,420,(120,60,30),.7); a=1-up(t,d-1.2,1)
    T(im,'HOW TO SEE',W/2,190,CR,min(up(t,.4,1),a),'Regular',30,tr=16)
    b=min(up(t,1.0,1.2),a); T(im,'Paris',800,400,CR,b,'cg',250,'rm'); T(im,'Texas',930,400,CR,min(up(t,2.4,1.2),a),'cg',250,'lm')
    k=up(t,1.8,.6)*a; lay(im,k,lambda z:comma(z,846,470,46*(1+.06*math.sin(t*3)),RED))
    T(im,'A FILM COURSE IN TEN LESSONS',W/2,590,CR,min(up(t,3.4,1),a),'Regular',24,tr=10)
    person(im,330+t*52,905,190,t*5.2,1,1,hat='cap',shade=.42,tie=(180,160,90)); return im,()
def intro(m,t,d):
    c=C(m); im=desert('dawn',t*30,y=640); hills(im,5,640,150,(120,86,96),t*3,mesa=True); box(im,0,640,W,H,(150,104,88)); road(im,t*1.3,640,1.6,(66,56,62)); poles(im,t,640,.8,(56,44,52)); poles(im,t,640,.8,(56,44,52),side=-1)
    e=E(m); s=c[1]+ (e[1]-c[1])*.36; L=e[1]-s
    for i,w in enumerate(['A word.','A body.','A colour.','A sound.']): 
        a=win(t,s+L*(.0+i*.25)-.1,s+L*(.25+i*.25)+(.6 if i==3 else .1),.25); T(im,w,W/2,360,(RED if i==2 else CR),a,'cgi',150)
    r=up(t,c[0]+1.5,1); r9=up(t,c[4],.8)
    for i in range(10):
        x=330+i*140; a=up(t,c[0]+1.4+i*.12,.5)*(1 if t<d else 0); col=mixc(CR,RED,r9 if i==8 else 0)
        lay(im,a*.95,lambda z:(circ(z,x,130,34+6*(r9 if i==8 else 0),mixc((60,46,60),col,.0 if not(i==8 and r9>0) else r9)),circ(z,x,130,34+6*(r9 if i==8 else 0),col,2))); T(im,str(i+1),x,129,CR,a,'Regular',26)
    if c[2]-.2<t<c[3]: page(im,t-c[2]+.2,c[3]-c[2]+.1,'YOUR TASK',['look','again'],.9)
    return im,()
def page(im,t,d,h,ls,s=1.,y=400,size=62):
    a=min(ez(t/.6),1-ez((t-d+.4)/.4)); 
    if a<=0: return
    dy=(1-ez(t/.6))*260; w,hh=560*s,270*s+20*max(0,len(ls)-3); Y=y+dy
    def f(z):
        r=math.radians(-1.6); R=lambda px,py:(W/2+px*math.cos(r)-py*math.sin(r),Y+px*math.sin(r)+py*math.cos(r))
        poly(z,[R(-w+14,-hh+20),R(w+16,-hh+20),R(w+16,hh+22),R(-w+14,hh+22)],(18,14,16)); poly(z,[R(-w,-hh),R(w,-hh),R(w,hh),R(-w,hh)],(240,230,206))
        for k in range(1,9): line(z,[R(-w+20,-hh+k*62*s+20),R(w-20,-hh+k*62*s+20)],(206,204,196),1)
        line(z,[R(-w+90*s,-hh),R(-w+90*s,hh)],(222,130,120),2); poly(z,[R(-70,-hh-24),R(70,-hh-20),R(68,-hh+26),R(-72,-hh+22)],(214,190,132))
    lay(im,a,f); T(im,h,W/2+20,Y-hh+72*s,RED,a*up(t,.4,.4),'SemiBold',24,tr=8)
    for j,l in enumerate(ls): T(im,l,W/2+30,Y+20+(j-(len(ls)-1)/2)*size*1.2,(44,40,52),a*up(t,.7+j*.45,.6),'cgi',size)
TASK={'T1':('dawn',['Stay ten seconds','with the title.']),'T2':('noon',['Ten minutes without sound.','Five things you know.']),'T3':('noon',['Begin something small,','without its ending.']),'T4':('gold',['What stands between','two people?']),'T5':('gold',['One film.','One colour.']),'T6':('dusk',['When does','the music stop?']),'T7':('dusk',['Look at the one','who is not speaking.']),'T8':('blue',['Who is in the light?','Who is in the dark?']),'T9':('night',['Three strong sentences','against a film you love.'])}
def task(m,t,d):
    p,ls=TASK[m['key']]; im=desert(p,t*8,dark=.35); im=mul(im,.72); page(im,t-.15,d-.1,'TASK '+m['key'][1:],ls); return im,()
LES={'L1':('dawn','noon',.15,'The Comma'),'L2':('noon','dawn',.2,'A Man Walks'),'L3':('noon','gold',.2,'No Ending'),'L4':('noon','gold',.7,'The Distance'),'L5':('gold','red',.3,'Red, Green, Blue'),'L6':('gold','dusk',.6,'One String'),'L7':('dusk','blue',.1,'The Body'),'L8':('blue','dusk',.1,'The Mirror'),'L9':('night','blue',.2,'Against the Film'),'L10':('green','night',.4,'The Open Space')}
def lesson(m,t,d):
    p,p2,x,nm=LES[m['key']]; n=m['key'][1:]; dk=p in('night','green','blue'); im=sky(p,H,p2,x)
    if dk: stars(im,.8 if p!='blue' else .4,t)
    b=desert(p,60+t*40,p2,x,y=760); im[560:]=b[560:]; 
    X=960-14*t; y0=230; gr=(22,92,66) if n!='9' else (150,34,30); k=1+.02*t
    for s in(-1,1): box(im,X+s*330*k-9,y0+280*k,X+s*330*k+9,930,(70,64,62))
    w,h=560*k,150*k
    def rr(z,w,h,c,r=26):
        box(z,X-w+r,y0+150-h,X+w-r,y0+150+h,c); box(z,X-w,y0+150-h+r,X+w,y0+150+h-r,c)
        for sx in(-1,1):
            for sy in(-1,1): circ(z,X+sx*(w-r),y0+150+sy*(h-r),r,c)
    rr(im,w+12,h+12,(20,24,26),34); rr(im,w,h,(238,238,230)); rr(im,w-8,h-8,gr,20)
    a=up(t,.1,.4); 
    im2=im
    T(im2,'LESSON '+n,X,y0+78,(238,240,232),a,'SemiBold',30,tr=10); fs=112 if len(nm)<15 else 100; T(im2,nm,X,y0+178,(248,248,240),up(t,.3,.5),'cg',fs)
    if dk: glow(im,X,y0+100,620,(70,80,70),.35,.4)
    cx=-200+t*620; car(im,cx,985,150,(186,52,44) if int(n)%2 else (64,96,116),1,.9 if dk or p=='dusk' else .25); return im,()
# ---------------- lesson 1
def paris(im,x0,x1,a=1):
    z=im[:,x0:x1]; s=sky('blue')[:,x0:x1]; z[:]=s; r=np.random.RandomState(6)
    cx=(x0+x1)/2-40; poly(im,[(cx-9,230),(cx+9,230),(cx+26,470),(cx+60,660),(cx+130,860),(cx+70,860),(cx,720),(cx-70,860),(cx-130,860),(cx-60,660),(cx-26,470)],(18,22,44)); box(im,cx-48,560,cx+48,576,(18,22,44)); box(im,cx-86,690,cx+86,708,(18,22,44)); line(im,[(cx,160),(cx,240)],(18,22,44),4)
    x=x0
    while x<x1: 
        w=r.randint(70,120); h=r.randint(150,250); box(im,x,900-h,min(x+w,x1),H,(12,16,34)); poly(im,[(x+4,900-h),(x+16,870-h),(min(x+w-16,x1),870-h),(min(x+w-4,x1),900-h)],(20,26,50)); box(im,x+w*.6,850-h,min(x+w*.6+14,x1),880-h,(12,16,34))
        for yy in range(900-h+24,1000,44):
            for xx in range(x+12,min(x+w-14,x1-14),26):
                if r.rand()<.5: box(im,xx,yy,xx+12,yy+22,(250,204,120))
        x+=w
def comma_(m,t,d):
    c=C(m); im=desert('noon',t*6,y=720); g=up(t,c[1]-.3,1); 
    X=1500; line(im,[(X-40,830),(X,430)],(74,54,48),6); line(im,[(X+40,830),(X,430)],(74,54,48),6); [line(im,[(X-34+j*8,770-j*90),(X+34-j*8,770-j*90)],(74,54,48),4) for j in range(4)]
    for k in range(12): a=t*.9+k*math.pi/6; poly(im,[(X,430),(X+86*math.cos(a),430+86*math.sin(a)),(X+86*math.cos(a+.3),430+86*math.sin(a+.3))],(92,66,56))
    paris(im,0,960); box(im,955,0,965,H,(20,16,18))
    k=up(t,c[3]+1.6,.8); a=1-.6*k
    T(im,'Paris',480,330 if 0 else 200,CR,up(t,.2,.8)*a,'cg',170); T(im,'Texas',1440,200,(60,34,30),up(t,c[0]+1,.8)*a,'cg',170)
    if t>c[3]: 
        s=ez((t-c[3]-1.2)/1.); im=mul(im,1-.45*s); 
        if s>0: comma(im,960,400,190*s*(1+.03*math.sin(t*2.4)),RED)
    return im,()
TX=[(-106.6,32),(-103.06,32),(-103.04,36.5),(-100,36.5),(-100,34.56),(-98,34.1),(-96.6,33.85),(-94.5,33.6),(-94.04,33.02),(-94.04,31.99),(-93.55,31.18),(-93.8,30.1),(-93.85,29.7),(-95,29.1),(-96.4,28.3),(-97.2,27.6),(-97.15,25.95),(-98.2,26.05),(-99.1,26.4),(-99.5,27.5),(-100.3,28.3),(-100.7,29.1),(-101.4,29.77),(-102.3,29.88),(-102.7,29.7),(-103.15,28.98),(-104.4,29.55),(-104.9,30.6),(-106.4,31.75)]
def tx(x,y,s): return [(x+(a+99.8)*s*.86,y-(b-31.2)*s) for a,b in TX]
def lotphoto(im,x,y,w,h,a,rot,house=0,t=0):
    if a<=0: return
    r=math.radians(rot); R=lambda px,py:(x+px*math.cos(r)-py*math.sin(r),y+px*math.sin(r)+py*math.cos(r)); Q=lambda l:[R(px*w,py*h) for px,py in l]
    def f(z):
        poly(z,[(p+16,q+20) for p,q in Q([(-1.08,-1.1),(1.08,-1.1),(1.08,1.1),(-1.08,1.1)])],(14,12,14)); poly(z,Q([(-1.08,-1.1),(1.08,-1.1),(1.08,1.1),(-1.08,1.1)]),(236,226,204)); poly(z,Q([(-1,-1),(1,-1),(1,.12),(-1,.12)]),(178,190,176)); poly(z,Q([(-1,.05),(-.4,-.02),(.3,.06),(1,0),(1,1),(-1,1)]),(176,132,92)); poly(z,Q([(-1,.5),(-.2,.36),(.5,.5),(1,.42),(1,1),(-1,1)]),(156,112,78))
        for u in(-.72,-.1,.6): line(z,[R(u*w,.12*h),R(u*w,-.32*h)],(90,74,62),4)
        poly(z,Q([(.22,-.1),(.56,-.14),(.57,.1),(.23,.14)]),(240,232,214)); line(z,[R(.3*w,.12*h),R(.3*w,.4*h)],(96,76,62),5); line(z,[R(.5*w,.1*h),R(.5*w,.38*h)],(96,76,62),5)
        r2=np.random.RandomState(2)
        for _ in range(60): u,v=r2.uniform(-1,1),r2.uniform(.2,1); circ(z,*R(u*w,v*h),1.5+2*r2.rand(),(134,96,68))
    lay(im,a,f)
    if house>0:
        pts=[(-.62,.62),(-.62,.12),(-.3,-.2),(.02,.12),(.02,.62)]; 
        for i in range(4): 
            for n in range(9):
                u=(n+.2)/9; v=(n+.75)/9; 
                if (i*9+n)/36<house: p,q=pts[i],pts[i+1]; line(im,[R((p[0]+(q[0]-p[0])*u)*w,(p[1]+(q[1]-p[1])*u)*h),R((p[0]+(q[0]-p[0])*v)*w,(p[1]+(q[1]-p[1])*v)*h)],RED,4)
def lot(m,t,d):
    c=C(m); im=sky('dawn'); im=mul(im,.55); a=up(t,.2,.9); s=62; ph=up(t,c[1]-.2,1); X=960-470*ph
    lay(im,a,lambda z:(poly(z,tx(X,420,s),(196,120,72)),line(z,tx(X,420,s),CR,2,True))); px,py=X+(-95.55+99.8)*s*.86,420-(33.66-31.2)*s
    b=up(t,c[0]+1.2,.6); circ(im,px,py,9*b,RED); circ(im,px,py,9+((t*26)%44),RED,2) if b>.9 and (t*26)%44<40 else 0; note(im,(px,py),(px-70,py-110),'Paris, Texas',up(t,c[0]+1.5,.7),CR,'rm',34)
    lotphoto(im,1390,420-40*(1-ph),360,250,ph,3.2,up(t,c[2],2.2),t); return im,()
def wpar(im,x,y,h,c1,hat=False,shade=1.,hair=(110,72,48)):
    backfig(im,x,y,h,coat=c1,hair=hair,long=True,shade=shade,pants=c1,legs=True); u=h/7.8; poly(im,[(x-.95*u,y-4.3*u),(x+.95*u,y-4.3*u),(x+1.5*u,y-1.7*u),(x-1.5*u,y-1.7*u)],sc(c1,shade*.95))
    if hat: ell(im,x+.1*u,y-7.55*u,1.35*u,.3*u,sc((40,44,84),shade),rot=-8); ell(im,x+.1*u,y-7.8*u,.62*u,.42*u,sc((40,44,84),shade),rot=-8)
def joke(m,t,d):
    c=C(m); im=sky('dusk'); im=mul(im,.62); e=1-up(t,c[3]-.6,.6)
    T(im,'“Paris …',W/2,400,CR,min(up(t,c[0]+1.6,.7),1-up(t,c[2]-.25,.15)),'cgi',170)
    if c[2]<=t<c[3]: k=1+.12*(1-ez((t-c[2])/.35)); im2=mul(im,1); T(im,'Texas.”',W/2,400,(255,196,120),e,'cgi',200)
    w=up(t,c[3]-.1,.8)
    if w>0:
        k=up(t,c[3]+2.4,3.5); g=up(t,c[4]-.2,1.8); z=sky('dawn'); z=mul(z,.8); box(z,0,850,W,H,(110,72,64)); im=cv2.addWeighted(im,1-w,z,w,0)
        lay(im,w*(1-g),lambda q:wpar(q,1150,880,620,(150,112,84))); pp=k*.88*w; X=1150+60*(1-k)
        glow(im,X,520,420,(70,90,150),pp*.8); lay(im,pp,lambda q:wpar(q,X,880,632,(84,108,188),True)); person(im,560,880,640,0,0,1,shade=.55,arms=((.05,.1),(.0,.1)),hat='fedora')
        dash(im,(640,330),(1080,330),(255,220,150),w*(1-0*g),t,3)
    return im,()
def gap(m,t,d):
    c=C(m); im=sky('red'); im=mul(im,.8); s=250; k=up(t,c[2]-.2,1.4); profile(im,500-60*k,430,s,1,(22,14,20)); profile(im,1420+60*k,430,s,-1,(22,14,20),'w')
    a=up(t,c[0]+1.6,1)*(1-k)
    def f(z): box(z,820,240,1100,600,CR); box(z,836,256,1084,560,(110,146,196)); profile(z,970,420,84,-1,(250,214,200),'w')
    lay(im,a,f); dash(im,(745,440),(815,430),CR,a,t)
    if k>0: comma(im,960,400,130*k*(1+.03*math.sin(t*2)),CR)
    return im,()
# ---------------- lesson 2
def desert_(m,t,d):
    c=C(m); z=ez((t-c[1]+1)/2.6); im=desert('noon',t*26,y=700); h=130+400*z; x=760+t*7+120*z; y=830+70*z
    if z<.6: glow(im,1500,170,260,(120,110,80),.8)
    ell(im,x+h*.32,y+2,h*.42,h*.035,(120,78,58)); hd,sh,hp=person(im,x,y,h,t*4.6,.95,1,hat='cap',coat=(66,56,54),tie=(214,186,84)); 
    q=1-up(t,c[2]-.3,.4); L=(m['caps'][1][1]-c[1]); s=lambda u:up(t,c[1]+L*u,.7)*q
    note(im,(hp[0]-24,hp[1]-60),(hp[0]-250,hp[1]-20),'a dusty suit',s(.42),(50,26,22),'rm',30); note(im,(sh[0]+38,sh[1]+60),(sh[0]+270,sh[1]+90),'a tie',s(.66),(50,26,22),'lm',30); note(im,(hd[0],hd[1]-52),(hd[0]+260,hd[1]-90),'a red cap',s(.84),(170,20,18),'lm',30)
    a1=win(t,c[2]-.1,c[2]+3.2); a2=up(t,(c[2]+m['caps'][2][1])/2,.6); T(im,'“I was somebody once.”',1390,430,(50,26,22),a1,'cgi',62); T(im,'“I have stopped choosing.”',1390,430,(150,20,18),a2*(t>c[2]+3.1),'cgi',62); return im,()
def bird(im,x,y,s,c,t):
    poly(im,[(x-.5*s,y),(x-.55*s,y-.5*s),(x-.3*s,y-.95*s),(x-.05*s,y-1.1*s),(x+.2*s,y-1.05*s),(x+.42*s,y-.9*s),(x+.2*s,y-.84*s),(x+.18*s,y-.5*s),(x+.02*s,y),(x-.3*s,y+.45*s)],c); circ(im,x+.08*s,y-.97*s,.035*s,(250,190,80))
def water(m,t,d):
    c=C(m); im=desert('gold',40+t*22,y=690); X=1180-t*24; person(im,X,900,360,t*4.6,.95,-1 if 0 else 1,hat='cap',coat=(66,56,54),shade=.75,tie=(214,186,84),arms=((.5-.5*up(t,3.2,.4),2.1-1.8*up(t,3.2,.4)),(-.2,.3)) if t<4.4 else None)
    td=c[0]+3.4
    if t<td: bx,by=X+66,620
    else: q=t-td; bx,by=1180-td*24+66-q*46,min(892,640+900*q*q)
    ell(im,bx,by,16,26,(206,220,216),rot=0 if t<td else min(90,(t-td)*300)); poly(im,[(-20,H),(-20,560),(120,470),(330,480),(420,560),(520,760),(640,H)],(52,28,30)); bird(im,250,470,170,(30,18,22),t); return im,()
def silent(m,t,d):
    c=C(m)
    if t<c[1]-.25:
        im=sky('teal'); box(im,0,760,W,H,(60,44,38)); box(im,1180,230,1560,760,(196,206,196)); box(im,1200,250,1540,740,(120,150,150)); rect(im,1200,250,1540,740,(230,236,226),4); box(im,240,200,700,620,(250,214,150)); line(im,[(470,200),(470,620)],(60,50,46),8); poly(im,[(240,620),(700,620),(900,1000),(300,1000)],(150,104,70))
        f=ez((t-c[0]-(m['caps'][0][1]-c[0])*.72)/.7); 
        if f<.02: person(im,1000,900,480,0,0,1,hat='cap',tie=(214,186,84),arms=((1.0,1.6),(.1,.2)))
        else:
            a=f*math.pi/2*.96; tmp=np.full((H,W,3),(255,0,255),np.uint8); person(tmp,1000,900,480,0,0,1,hat='cap',tie=(214,186,84),arms=((.6,.8),(.3,.2)))
            M=cv2.getRotationMatrix2D((1000,900),math.degrees(a),1); r=cv2.warpAffine(tmp,M,(W,H),borderValue=(255,0,255)); mk=~((r[...,0]>150)&(r[...,1]<90)&(r[...,2]>150)); im[mk]=r[mk]
        return im,()
    im=mul(sky('teal'),.9); box(im,0,800,W,H,(40,46,46)); box(im,1360,170,1700,560,(210,232,214)); [line(im,[(1360,170+k*36),(1700,170+k*36)],(150,180,166),5) for k in range(11)]
    b=up(t,c[2]-.2,.5); seated(im,800,900,560,1,hat='cap',phone=False,coat=(66,56,54),bow=.12)
    if b<1: lay(im,1-b,lambda z:person(z,1240,900,620,0,0,-1,coat=(226,228,220),pants=(90,96,100),hair=(190,186,180),arms=((.7,1.2),(.1,.2))))
    if b>0: lay(im,b,lambda z:person(z,1240,900,620,0,0,-1,coat=(92,112,140),pants=(84,78,72),arms=((.9+.2*math.sin(t*3),1.),(.1,.2))))
    # bubbles
    def bub(z,x,y,w,h,f): 
        ell(z,x,y,w,h,(244,238,222)); poly(z,[(x+f*w*.3,y+h*.7),(x+f*w*.75,y+h*1.5),(x+f*w*.62,y+h*.5)],(244,238,222))
    lay(im,up(t,c[1],.6),lambda z:bub(z,620,250,190,110,1))
    if t>c[2]: 
        lay(im,up(t,c[2]+2.6,.5),lambda z:(bub(z,1130,170,130,80,1),[line(z,[(1050,145+j*25),(1050+(150,110,60)[j]*ez((t-c[2]-2.8-j*.5)/.6),145+j*25)],(70,70,80),6) if t>c[2]+2.8+j*.5 else 0 for j in range(3)]))
    mn=26*ez((t-c[1])/(m['caps'][1][1]-c[1])); T(im,f'{int(mn):02d}:{int(mn*60)%60:02d}',620,250,(150,60,50),up(t,c[1]+.2,.5),'Light',60); return im,()
def why(m,t,d):
    c=C(m)
    if t<c[2]-.3:
        im=mul(sky('gold'),.62); profile(im,960,430,270,1,(24,17,20)); poly(im,[(700,360),(712,220),(830,112),(1000,96),(1120,150),(1150,300),(1420,350),(1410,382),(1130,360)],RED)
        for i,(w,x,y) in enumerate([('a war?',420,250),('a crime?',1500,240),('a wound?',360,520),('a love?',1560,560),('a lie?',470,730),('a child?',1440,740)]): 
            a=win(t,c[0]+1.6+i*.55,c[1]+1.2+i*.12,.6); T(im,w,x,y+6*math.sin(t+i),CR,a*.95,'cgi',74)
        L=m['caps'][1][1]-c[1]
        for i,(w,x,y,px,py) in enumerate([('hands',560,690,0,0),('shoes',560,770,0,0),('eyes',1490,440,1130,412)]): 
            a=up(t,c[1]+L*(.5+i*.18),.5); T(im,w,1500 if 0 else [430,430,1500][i],[330,430,440][i],GOLD,a,'cgi',84)
            if i==2: circ(im,1112,412,34*a,GOLD,3); line(im,[(1150,414),(1150+230*a,430)],GOLD,2)
        return im,()
    if t<c[3]-.6:
        im=mul(sky('gold'),.55); T(im,'“Paris.”',W/2,410,CR,win(t,m['caps'][2][1]-.7,c[3]-.6,.35),'cgi',230); return im,()
    im=desert('dusk',300,y=560); u=t-c[3]+.6
    for k in range(60):
        x=150+k*34; 
        if x<200+u*150: q=1; ell(im,x,900+(14 if k%2 else -8),13,6,(70,30,44))
    person(im,240+u*150,905,430,u*4.8,1,1,hat='cap',shade=.6,tie=(214,186,84)); return im,()
WSc=26.5
def ll(a,b): return 1030+(a+106.5)*WSc*1.75, 420-(b-31.6)*WSc*2.05
def map_(m,t,d):
    c=C(m); e=E(m); im=np.full((H,W,3),(222,204,168),np.uint8); im=cv2.multiply(im,VG,scale=1/255.); r=np.random.RandomState(4)
    for k in range(7): line(im,[(0,150*k+20),(W,150*k+20)],(206,188,152),1); line(im,[(300*k+60,0),(300*k+60,H)],(206,188,152),1)
    coast=[(-124.4,40.4),(-123.8,39.2),(-122.5,37.7),(-121.9,36.6),(-120.6,34.6),(-118.5,34.0),(-117.2,32.7),(-116.0,30.5)]; poly(im,[(-10,-10)]+[ll(*p) for p in coast]+[(-10,H)],(150,182,186)); line(im,[ll(*p) for p in coast],(96,110,116),3)
    gulf=[(-93.6,29.7),(-95,29.1),(-96.4,28.3),(-97.2,27.6),(-97.15,25.95),(-97.6,24.5)]; poly(im,[ll(*p) for p in gulf]+[(ll(-97.6,24.5)[0],H),(W+10,H),(W+10,ll(-93.6,29.7)[1])],(150,182,186)); poly(im,[ll(*p) for p in TX],(226,176,122)); line(im,[ll(*p) for p in TX],(130,86,62),3,True)
    D,L,Hn=ll(-103.4,29.4),ll(-118.2,34.05),ll(-95.4,29.76); 
    def arc(p,q,u,h,n=60): return [(p[0]+(q[0]-p[0])*v,p[1]+(q[1]-p[1])*v-h*4*v*(1-v)) for v in np.linspace(0,max(u,.001),n)]
    u1=ez((t-c[0]-(e[0]-c[0])*.45)/3.2); u2=ez((t-c[2]-2.6)/3.6); tr=(170,40,34)
    if u1>0: line(im,arc(D,L,u1,60),tr,6)
    if u2>0: line(im,arc(L,Hn,u2,-70),(44,84,130),6)
    pos=arc(D,L,u1,60)[-1] if u2<=0 else arc(L,Hn,u2,-70)[-1]
    for p,s,a,an,dx,dy in [(D,'the desert',up(t,c[0],.6),'mm',0,58),(L,'Los Angeles',up(t,c[0]+(e[0]-c[0])*.8,.6),'lm',30,-46),(Hn,'Houston',up(t,c[2]+2.4,.6),'mm',10,-52)]: circ(im,*p,13*a,INK); circ(im,*p,7*a,CR); T(im,s,p[0]+dx,p[1]+dy,INK,a,'cg',46,an)
    circ(im,*pos,17,RED); circ(im,*pos,17,CR,3)
    fade=1-up(t,c[4]-.4,.5)
    a=up(t,c[1],.6)*fade; lay(im,a,lambda z:backfig(z,L[0]+140,L[1]+330,230,coat=RED,kid=True,pants=(70,90,130))); T(im,'Hunter, 7',L[0]+140,L[1]+368,INK,a,'cg',36)
    a=up(t,c[2]+(e[2]-c[2])*.72,.6)*fade; lay(im,a,lambda z:wpar(z,Hn[0]+130,Hn[1]+290,270,PINK,hair=BLOND)); T(im,'Jane',Hn[0]+130,Hn[1]+326,INK,a,'cg',36)
    if t>c[4]-.3:
        im=mul(im,1-.6*up(t,c[4]-.3,.6)); 
        for i,s in enumerate(['A man comes out of nothing.','A man becomes a father.','A father lets go.']): T(im,s,W/2,300+i*130,CR,up(t,c[4]+(e[4]-c[4])*(.3+.24*i),.6),'cgi',88)
    return im,((4,) if 0 else ())
# ---------------- lesson 3
def crew(im,x,y,s=1.,sh=.32):
    backfig(im,x+330*s,y,300*s,shade=sh); person(im,x-150*s,y+6,310*s,0,0,1,shade=sh,arms=((1.3,.5),(.2,.2))); limb(im,(x,y-230*s),(x-70*s,y),10*s,7*s,(16,13,16)); limb(im,(x,y-230*s),(x+70*s,y),10*s,7*s,(16,13,16)); limb(im,(x,y-230*s),(x+6*s,y),10*s,7*s,(16,13,16))
    box(im,x-60*s,y-310*s,x+60*s,y-230*s,(16,13,16)); box(im,x+60*s,y-292*s,x+110*s,y-248*s,(16,13,16)); circ(im,x-30*s,y-342*s,36*s,(16,13,16)); circ(im,x+42*s,y-338*s,32*s,(16,13,16)); seated(im,x-330*s,y,300*s,1,shade=sh,phone=False); line(im,[(x+440*s,y),(x+400*s,y-330*s),(x+240*s,y-370*s)],(16,13,16),6*s); ell(im,x+230*s,y-370*s,34*s,12*s,(16,13,16))
def wenders(m,t,d):
    c=C(m); e=E(m); im=desert('gold',t*5,y=700); glow(im,1450,560,420,(130,90,40),.8); crew(im,820,900,1.05); person(im,1560+t*3,860,150,t*4.4,1,1,hat='cap',shade=.5)
    T(im,'1945',W/2,240,CR,win(t,c[0]+.4,c[1]-.2),'cg',230)
    a=win(t,c[1]+ (e[1]-c[1])*.5,c[2]-.1); 
    for i in(0,1):
        X=760+i*400; b=min(a,up(t,c[1]+(e[1]-c[1])*(.62+.2*i),.5))
        def f(z): box(z,X-170,120,X+170,330,(20,17,20)); [box(z,X-160+k*33,128,X-142+k*33,142,(230,210,170)) for k in range(10)]; [box(z,X-160+k*33,308,X-142+k*33,322,(230,210,170)) for k in range(10)]; box(z,X-150,152,X+150,298,(150,120,96)); person(z,X,290,120,0,0,1,shade=.3,hat='fedora')
        lay(im,b,f)
    L=e[2]-c[2]
    for i,s in enumerate(['a small crew','little money','in the order of the story']): T(im,s,W/2,170+i*84,CR,up(t,c[2]+L*(.42+.17*i),.6),'cgi',70)
    return im,()
US=[(-124.6,48.4),(-123,49),(-95.2,49),(-89.6,48),(-88.4,48.3),(-84.7,46.5),(-82.5,45.3),(-82.5,42.6),(-79,42.8),(-76.5,44),(-74.8,45),(-71.4,45.2),(-69.2,47.4),(-67.8,47),(-67,44.8),(-70,43.6),(-70,41.7),(-74,40.6),(-75.5,38),(-76,35.6),(-79,33.6),(-81.3,31.3),(-80.1,27),(-80.4,25.2),(-81.8,26.2),(-82.8,28.8),(-84.2,30),(-88,30.3),(-89.5,29.2),(-91.5,29.4),(-93.85,29.7),(-95,29.1),(-97.2,27.6),(-97.15,25.95),(-99.1,26.4),(-101.4,29.77),(-103.15,28.98),(-104.9,30.6),(-106.5,31.8),(-111,31.35),(-114.8,32.5),(-117.1,32.5),(-118.5,34),(-120.6,34.6),(-122.5,37.7),(-124.3,40.4),(-124,44)]
def shepard(m,t,d):
    c=C(m); im=mul(sky('dawn'),.5); f=lambda p:(960+(p[0]+96)*23,400-(p[1]-38.5)*28); k=up(t,c[1]-.5,1.2)
    lay(im,up(t,.1,.8)*(1-.65*k),lambda z:(poly(z,[f(p) for p in US],(84,66,92)),line(z,[f(p) for p in US],CR,2,True)))
    zz=[(-74,41),(-84,33),(-90,45),(-96,31),(-104,46),(-108,33),(-118,46),(-119,35)]; u=ez((t-c[0]-2)/4.2)*(len(zz)-1); pts=[f(p) for p in zz[:int(u)+1]]
    if int(u)<len(zz)-1 and u>0: a,b=f(zz[int(u)]),f(zz[int(u)+1]); pts.append((a[0]+(b[0]-a[0])*(u%1),a[1]+(b[1]-a[1])*(u%1)))
    lay(im,1-k,lambda z:line(z,pts,GOLD,5) if len(pts)>1 else 0)
    if k>0: lay(im,k,lambda z:poly(z,[f(p) for p in TX],(206,96,56))); 
    q2(im,['“You can find the whole of America','in the one state of Texas.”'],t,c[1]-.1,d-.2,'SAM SHEPARD TO WIM WENDERS',230,86); return im,(1,)
def half(m,t,d):
    c=C(m); e=E(m); im=mul(sky('teal'),.75); box(im,0,790,W,H,(74,52,42)); 
    def sheet(z,x,y,w,h,rot,n,bl=False,cc=(242,234,214)):
        r=math.radians(rot); R=lambda px,py:(x+px*math.cos(r)-py*math.sin(r),y+px*math.sin(r)+py*math.cos(r)); poly(z,[R(-w+8,-h+12),R(w+8,-h+12),R(w+8,h+12),R(-w+8,h+12)],(30,26,26)); poly(z,[R(-w,-h),R(w,-h),R(w,h),R(-w,h)],cc)
        rr=np.random.RandomState(n)
        if not bl:
            for k in range(13): L=rr.uniform(.4,.85) if k%3 else .35; line(z,[R(-w*.72,-h*.8+k*h*.125),R(-w*.72+w*1.5*L,-h*.8+k*h*.125)],(120,110,106),3)
    for k in range(4): sheet(im,620+k*5,420-k*5,200,270,-4+k*1.5,k)
    b=up(t,c[0]+1.5,.8); lay(im,b,lambda z:sheet(z,1160,420,200,270,3,9,True)); T(im,'?',1160,420,RED,win(t,c[0]+2.4,c[2]),'cgi',240)
    if c[1]-.4<t<c[2]: im=mul(im,1-.8*win(t,c[1]-.4,c[2],.4))
    q2(im,['“We thought it was good','that we didn’t know.”'],t,c[1]-.1,c[2]-.2,'WIM WENDERS',380,96) if t<c[2] else 0
    if t>c[3]-.2:
        a=up(t,c[3]-.1,.6); x=1160; u=cl((t-c[3]-1)/(e[3]-c[3]-.5)); 
        for k in range(13):
            v=cl(u*13-k); L=[.6,.8,.5,.7,.3,.8,.65,.75,.35,.8,.7,.5,.6][k]
            if v>0: line(im,[(1016,210+k*34),(1016+290*L*v,212+k*34+290*L*v*.05)],(120,60,56),3)
        phone(im,1640,470,1.2,a); line(im,[(1640-60+i*-6,520+40*math.sin(i*.25+t*3)*math.sin(i/45*3.14)) for i in range(46)],sc(CR,.8),3)
    return im,((1,) if c[1]-.1<t<c[2] else ())
def phone(im,x,y,s,a,rot=0,c=(24,22,26)):
    def f(z):
        limb(z,(x-8*s,y-120*s),(x-8*s,y+120*s),44*s,44*s,c); limb(z,(x-6*s,y-122*s),(x+40*s,y-122*s),58*s,62*s,c); limb(z,(x-6*s,y+122*s),(x+40*s,y+122*s),58*s,62*s,c)
    lay(im,a,f)
def phone_(m,t,d):
    c=C(m); im=mul(sky('dusk'),.75); k=up(t,c[1]-.2,1); 
    for s in(-1,1): 
        X=960+s*560; glow(im,X,430,260,(120,60,40),.6); profile(im,X,430,200,-s,(24,16,26),'m' if s<0 else 'w'); phone(im,X-s*40,460,.95,1) if 0 else limb(im,(X-s*30,400),(X-s*70,570),46,50,(70,60,66))
    pts=[(490+60+ (820)*u,570+120*math.sin(u*math.pi)+26*math.sin(u*40-t*9)*math.sin(u*math.pi)*(.4+.6*abs(math.sin(t*1.7)))) for u in np.linspace(0,1,160)]; line(im,pts,CR,3); 
    a=win(t,c[1],d-.2); T(im,'Not knowing',W/2,240,CR,a,'cgi',96); T(im,'became the meaning.',W/2,340,CR,min(a,up(t,c[1]+2.8,.7)),'cgi',96); return im,()
def palme(m,t,d):
    im=mul(sky('ink'),1); glow(im,960,420,420,(120,90,30),.8*up(t,.2,1)); u=ez(t/2.4)
    st=[(960+60*math.sin(v*2.2),660-470*v) for v in np.linspace(0,1,40)]; n=max(2,int(40*u)); line(im,st[:n],GOLD,7)
    for k in range(4,38,2):
        if k<n:
            x,y=st[k]; L=(1-abs(k/40-.42)*1.35)*210*ez((u*40-k)/7)
            for s in(-1,1): 
                a=.95-.5*k/40; q=(x+s*L*math.sin(a+.5),y-L*math.cos(a+.5)*.7); mm=((x+q[0])/2,(y+q[1])/2-14); poly(im,[(x,y),(mm[0],mm[1]-7),q,(mm[0],mm[1]+9)],mixc(GOLD,(255,240,190),.4*(k%4==0)))
    T(im,"PALME D’OR",560,390,CR,up(t,.8,.8),'cg',76,'mm'); T(im,'Cannes 1984',1390,390,CR,up(t,1.1,.8),'cg',76,'mm'); return im,()
S1=dict(open=open_,title=title,intro=intro,comma=comma_,lot=lot,joke=joke,gap=gap,desert=desert_,water=water,silent=silent,why=why,map=map_,wenders=wenders,shepard=shepard,half=half,phone=phone_,palme=palme)
