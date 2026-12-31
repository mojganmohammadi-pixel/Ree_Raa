from lib import *
from sc1 import C,E,eyes,wpar,lotphoto,phone,paris,crew,tx,page
def camera(im,x,y,s,c,f=1):
    for q in(-70,6,70): limb(im,(x,y-230*s),(x+q*s,y),10*s,7*s,c)
    box(im,min(x-60*s*f,x+60*s*f),y-310*s,max(x-60*s*f,x+60*s*f),y-230*s,c); box(im,min(x+60*s*f,x+110*s*f),y-292*s,max(x+60*s*f,x+110*s*f),y-248*s,c); circ(im,x-30*s*f,y-342*s,36*s,c); circ(im,x+42*s*f,y-338*s,32*s,c)
def bob(im,x,y,s,shade=1.,sweater=PINK):
    "Jane from behind: bob, bare back, pink sweater"
    k=lambda l:[(x+a*s,y+b*s) for a,b in l]; hr=sc(BLOND,shade); sk=sc((236,184,150),shade)
    spoly(im,k([(-1.9,7),(-1.9,3.6),(-1.75,1.9),(-1.2,1.42),(-.35,1.2),(.35,1.2),(1.2,1.42),(1.75,1.9),(1.9,3.6),(1.9,7)]),sc(sweater,shade)); poly(im,k([(-.34,.6),(.34,.6),(.42,1.26),(.75,1.5),(.0,3.2),(-.75,1.5),(-.42,1.26)]),sk)
    spoly(im,k([(-.98,.98),(-1.08,.2),(-.98,-.6),(-.6,-1.12),(0,-1.3),(.6,-1.12),(.98,-.6),(1.08,.2),(.98,.98),(.5,1.08),(0,1.02),(-.5,1.08)]),hr)
    for i in range(-3,4): line(im,k([(i*.12,-1.2),(i*.27,-.3),(i*.29,.9)]),sc(hr,.86),max(1,.03*s))
def muller(m,t,d):
    c=C(m); im=sky('ink'); im=mul(im,1.3); u=t/d; sl=-140+320*u; g=np.zeros_like(im)
    L=[(1180,150),(1500,150),(1500,520),(1180,520)]; box(im,1180,150,1500,520,(255,226,164)); 
    poly(g,[(1180,520),(1500,520),(1040+sl,900),(420+sl,900)],(150,112,62)); poly(g,[(1180,150),(1180,520),(420+sl,900),(420+sl,700)],(40,30,18)); g=cv2.GaussianBlur(cv2.resize(g,(480,270)),(0,0),3); im=cv2.add(im,cv2.resize(g,(W,H)))
    line(im,[(1340,150),(1340,520)],(40,32,34),9); line(im,[(1180,335),(1500,335)],(40,32,34),9); glow(im,1340,340,430,(110,80,40),.8); camera(im,640,900,1.25,(12,11,14)); person(im,430,905,400,0,0,1,shade=.3,arms=((1.2,.5),(.2,.2)))
    T(im,'“Respect the light',800,250 if 0 else 230,CR,0); a=up(t,c[2]+1.2,.8); T(im,'Respect the light',520,230,CR,a,'cgi',92); T(im,'that is already there.',520,330,CR,min(a,up(t,c[2]+2.2,.8)),'cgi',92); 
    b=win(t,c[1],c[2]); 
    for i,s in enumerate(['no film','no picture','no painting']): T(im,s,520,190+i*96,CR,min(b,up(t,c[1]+2+i*.6,.4)),'cgi',84)
    return im,()
def postcard(m,t,d):
    c=C(m)
    if t<c[2]-.4:
        im=mul(sky('dusk'),.5); w,h=500,330; X,Y=960,400
        z=desert('gold',30,y=690); glow(z,960,650,420,(255,150,60),1.); circ(z,960,600,100,(255,226,150)); hills(z,5,720,160,(120,54,50),0,mesa=True); z=cv2.resize(z,(w*2,h*2),interpolation=cv2.INTER_AREA); a=up(t,.1,.7); q=im.copy(); box(q,X-w-24,Y-h-24,X+w+24,Y+h+24,(242,234,214)); q[Y-h:Y+h,X-w:X+w]=z; im=cv2.addWeighted(im,1-a,q,a,0)
        k=up(t,c[1]-.3,.5); im=mul(im,1-.62*k)
        q2(im,['“What I hate in images is when people','find a nice location and they','celebrate it too much.”'],t,c[1]-.1,c[2]-.5,'ROBBY MÜLLER, 1985',380,84); return im,(1,)
    if t<c[3]-.2:
        im=desert('noon',t*4,y=860); im=mul(im,.96); person(im,300,940,120,t*4.4,1,1,hat='cap'); a=up(t,c[2]+3,.7); note(im,(312,810),(470,640),'he is here',a,(60,30,26),'lm',34); return im,()
    im=desert('gold',0,y=690); glow(im,480,640,380,(80,50,20),1.); circ(im,480,630,80,(255,232,160)); b=desert('noon',900,y=700); im[:,960:]=b[:,960:]; box(im,954,0,966,H,(20,16,18))
    # rider
    x,y=520,860; c_=(34,20,24); ell(im,x,y-84,66,23,c_); limb(im,(x+44,y-88),(x+84,y-142),30,18,c_); limb(im,(x+82,y-142),(x+118,y-124),20,11,c_); poly(im,[(x+78,y-150),(x+84,y-164),(x+90,y-148)],c_); line(im,[(x-62,y-90),(x-84,y-70),(x-88,y-34)],c_,9)
    for i,dx in enumerate((-48,-36,38,48)): a=.35*math.sin(t*6+i*1.7); K=(x+dx+34*math.sin(a),y-70+36*math.cos(a)); limb(im,(x+dx,y-74),K,15,9,c_); limb(im,K,(K[0]+34*math.sin(a-.25),K[1]+34),9,6,c_)
    limb(im,(x-2,y-100),(x+4,y-164),26,24,c_); limb(im,(x+2,y-98),(x+16,y-56),15,10,c_); circ(im,x+7,y-184,12,c_); ell(im,x+7,y-194,27,5,c_); box(im,x-5,y-210,x+19,y-194,c_)
    person(im,1420+t*2,870,190,t*4.4,.95,1,hat='cap'); T(im,'a promise',480,220,(70,34,34),up(t,c[3]+1.6,.6),'cgi',92); T(im,'only far',1440,220,(60,34,32),up(t,c[3]+(E(m)[3]-c[3])*.75,.6),'cgi',92); return im,()
def door(m,t,d):
    c=C(m); z=desert('noon',30,y=640); u=t/d; walk=t>c[1]+4.5; q=max(0,t-c[1]-4.5)
    person(z,960+q*10,800-q*6,430-q*14,t*4 if walk else 0,1 if walk else 0,1,hat='fedora',shade=.5,arms=None if walk else ((.3,1.9),(.1,.3)))
    k=1.06-.06*u; s=np.full((H,W,3),(9,7,8),np.uint8); w=300*k; s[90:930,int(960-w):int(960+w)]=z[90:930,int(960-w):int(960+w)]; box(s,960-w-14,76,960-w,930,(44,30,24)); box(s,960+w,76,960+w+14,930,(44,30,24)); box(s,960-w-14,76,960+w+14,90,(44,30,24))
    T(s,'The Searchers',330,360,CR,up(t,c[0]+1.6,.8),'cgi',76); T(s,'John Ford, 1956',330,430,GOLD,up(t,c[0]+2.4,.8),'Regular',24,tr=3); T(s,'Outside',1590,360,CR,up(t,c[1]+5.4,.8),'cgi',76); T(s,'the door.',1590,440,CR,up(t,c[1]+5.8,.8),'cgi',76); return s,()
def eyeart(w,h):
    z=np.full((h,w,3),(196,120,96),np.uint8); k=w/1000; q=lambda l:[(a*k,b*k) for a,b in l]
    for i in range(6): ell(z,500*k,470*k,(620-60*i)*k,(420-40*i)*k,(200+6*i,126+9*i,100+9*i))
    top=[(120+760*u,300-150*math.sin(math.pi*u)) for u in np.linspace(0,1,40)]; bot=[(880-760*u,300+110*math.sin(math.pi*u)) for u in np.linspace(0,1,40)]; poly(z,q(top+bot),(246,240,230)); ell(z,510*k,290*k,132*k,136*k,(52,104,140)); ell(z,510*k,290*k,128*k,132*k,(76,146,176),int(14*k)+1); ell(z,510*k,290*k,62*k,64*k,(12,14,20)); circ(z,552*k,250*k,24*k,(255,255,255)); line(z,q(top),(40,20,24),16*k)
    for i in range(12): u=.06+i*.08; x,y=120+760*u,300-150*math.sin(math.pi*u); line(z,q([(x,y),(x+(u-.5)*150,y-74)]),(40,20,24),9*k)
    line(z,q([(110+780*u,90-110*math.sin(math.pi*(u*.8+.1))) for u in np.linspace(0,1,20)]),(110,70,40),26*k); return z
EYE=eyeart(1000,520)
def plane(im,x,y,s,c,f=-1):
    poly(im,[(x+f*p*s,y+q*s) for p,q in [(1,0),(.8,-.09),(-.7,-.08),(-1,-.34),(-1.08,-.34),(-.96,.02),(-.7,.07),(.8,.07)]],c); poly(im,[(x+f*p*s,y+q*s) for p,q in [(.2,.02),(-.2,.3),(-.36,.3),(-.12,.02)]],c)
def la(m,t,d):
    c=C(m); im=sky('dawn'); city(im,3,760,260,(74,58,84),la=.8); hills(im,31,830,60,(70,48,58),0); box(im,0,850,W,H,(52,38,48))
    for k in range(9): x=(k*260+t*170)%2300-200; car(im,x,905,62,[(176,60,50),(80,110,130),(200,170,110),(90,84,90)][k%4],1,.5); x=2100-((k*280+t*210)%2300); car(im,x,980,80,[(70,90,120),(190,120,70),(150,50,60),(210,200,180)][k%4],-1,.5)
    plane(im,2100-t*130,150+t*4,130,(60,50,70)); plane(im,2900-t*130,250,90,(80,66,86))
    a=up(t,c[1]-.4,.5)
    if a>0:
        L=E(m)[1]-c[1]; x0,y0,w,h=460,120,1000,520; 
        def f(z): [box(z,x,y0+h,x+22,860,(48,38,44)) for x in(600,950,1300)]; box(z,x0-16,y0-16,x0+w+16,y0+h+16,(54,46,50)); box(z,x0,y0,x0+w,y0+h,(150,146,138))
        lay(im,a,f)
        for i in range(8):
            v=ez((t-c[1]-.2-i*L*.1)/.5); cx,cy=[(0,0),(3,1),(1,0),(2,1),(3,0),(0,1),(1,1),(2,0)][i]
            if v>0: X,Y=x0+cx*250,y0+cy*260; hh=max(1,int(260*v)); im[Y:Y+hh,X:X+250]=EYE[cy*260:cy*260+hh,cx*250:(cx+1)*250]; rect(im,X,Y,X+250,Y+260,(120,90,80),1)
        person(im,1180 if t<c[1]+4 else 1180,860,130,0,0,-1,shade=.4,arms=((2.6,.2),(.2,.2)))
    b=up(t,c[2]-.2,.6)
    if b>0:
        z=desert('noon',t*8,y=700); person(z,480,900,190,t*4.4,1,1,hat='cap'); q=sky('dusk'); city(q,8,900,620,(48,36,66),n=60,x0=940,sp=1000); box(q,960,900,W,H,(36,26,42)); person(q,1440,980,190,t*4.4,1,1,hat='cap',shade=.8)
        z[:,960:]=q[:,960:]; box(z,954,0,966,H,(20,16,18)); T(z,'empty',480,210,(70,40,34),up(t,c[2]+.8,.6),'cgi',92); T(z,'full',1440,130,CR,up(t,c[2]+4,.6),'cgi',92); im=cv2.addWeighted(im,1-b,z,b,0)
    return im,()
def between(m,t,d):
    c=C(m); im=mul(sky('blue'),.45); fin=up(t,c[5]-.3,.8)
    for i in range(4):
        a=up(t,c[1+i]-.15,.5); x0=120+i*430; 
        if a<=0: continue
        def f(z):
            box(z,x0,190,x0+390,800,[(110,64,52),(60,86,110),(150,116,92),(64,44,70)][i]); y=780
            person(z,x0+75,y,400,0,0,1,shade=.5,arms=((.1,.2),(.0,.2)) if i<3 else ((.6,2.2),(0,.2)),hat='cap'); backfig(z,x0+318,y,330 if i==2 else 385,coat=PINK if i!=2 else RED,hair=BLOND if i!=2 else (110,80,56),long=i!=2,kid=i==2,shade=.75)
            X=x0+196
            if i==0: box(z,X-9,190,X+9,800,(214,226,220)); [line(z,[(X-9,y),(X+9,y)],(90,70,60),4) for y in range(230,800,90)]
            if i==1: line(z,[(X-70,800),(X+20,330),(X+120,230)],(214,232,236),8); glow(z,X+10,480,120,(120,140,150),.7)
            if i==2: poly(z,[(X-30,190),(X+30,190),(X+58,800),(X-58,800)],(50,46,54)); [box(z,X-5,y,X+5,y+40,(230,190,90)) for y in range(210,790,84)]
            if i==3: line(z,[(x0+110+u*170,400+110*math.sin(u*math.pi)) for u in np.linspace(0,1,20)],CR,4)
        lay(im,a,f); im[190:800,x0:x0+390]=mul(im[190:800,x0:x0+390],1-.6*fin)
        T(im,['a window','the glass of a car','a street','a telephone'][i],x0+195,145,CR,a*(1-fin),'cgi',44)
    if fin>0: k=fin; box(im,960-7*k,60,960+7*k,900,(220,240,242)); glow(im,960,470,260,(110,140,150),k,2.4); T(im,'the mirror',W/2+40,110,CR,up(t,c[5]+2.4,.7),'cgi',84,'lm')
    return im,()
def bridge(m,t,d):
    c=C(m); im=sky('dusk'); im=mul(im,.85); 
    for k in range(34): 
        z=((k/17+t*.35)%1)**2; s=1 if k%2 else -1; x=960+s*(24+760*z); y=600+500*z; col=(255,240,200) if s<0 else (255,50,36)
        circ(im,x,y,3+13*z,col); glow(im,x,y,12+34*z,sc(col,.25),.6)
    box(im,0,690,W,752,(40,32,44)); [box(im,x,560,x+7,690,(48,38,50)) for x in range(0,W,70)]; box(im,0,556,W,568,(58,46,58))
    mx=1250; ar=2.4+.35*math.sin(t*6); 
    for k in range(4): r=(t*150+k*130)%520; a=(1-r/520)*(1-up(t,c[1]+3.5,2)*.0); ell(im,mx+30,330,r,r*.8,mixc((90,50,70),(255,210,150),a*.6),2) if r>60 else 0
    person(im,mx,692,420,0,0,1,coat=(150,150,140),pants=(92,88,96),hair=(150,140,130),arms=((ar,.3),(2.2-.3*math.sin(t*6),.4)),shade=.8)
    x=-80+(mx-90+80)*min(1,t/(c[1]+2.6)); st=c[1]+2.6; go=c[2]-.6
    if t>go: x=mx-90+0*(t-go); 
    w=1 if t<st else 0; person(im,x if t<st else mx-92,694,400,t*4.8,w,1,hat='cap',shade=.75,arms=None if w else ((1.0*ez((t-st)/.6),.35),(.1,.2))); return im,()
def time_(m,t,d):
    u=t/d; im=sky('gold',H,'dusk',ez(u*1.2)); sy=330+520*u; glow(im,1400,sy,460,(150,90,40),.9); circ(im,1400,sy,88,mixc((255,240,190),(255,130,80),u)); hills(im,5,700,170,mixc((150,92,76),(70,34,58),u),0,mesa=True); box(im,0,695,W,H,mixc((150,102,78),(66,34,54),u)); box(im,0,770,W,812,mixc((82,68,70),(38,24,40),u)); [box(im,x,789,x+60,794,(220,180,96)) for x in range(20,W,150)]; car(im,140+u*1500,800,78,(186,52,44),1,.3+.7*u); shrubs(im,4,860,18,mixc((90,56,50),(40,18,36),u),0,s=1.1); return im,()
# ---------------- colour
def red(m,t,d):
    c=C(m); e=E(m); L=e[1]-c[1]; im=np.full((H,W,3),(18,16,20),np.uint8); st=[c[1]+L*q for q in(.07,.29,.48,.74)]; k=up(t,c[2]-.4,.8)
    w=[ (120,60,940,420),(980,60,1800,420),(120,450,940,810),(980,450,1800,810)]
    for i,(x0,y0,x1,y1) in enumerate(w):
        a=up(t,st[i]-.1,.45); 
        if a<=0: continue
        def f(z):
            box(z,x0,y0,x1,y1,[(196,184,160),(60,44,46),(120,130,140),(150,150,142)][i]); cx,cy=(x0+x1)/2,(y0+y1)/2
            if i==0: s=100; poly(z,[(cx+p*s,cy+30+q*s) for p,q in [(-1.3,.5),(-1.2,-.4),(-.7,-1.05),(.1,-1.15),(.8,-.6),(1.0,.2),(2.1,.42),(2.05,.62),(.9,.5)]],RED); line(z,[(cx-120,cy+66),(cx+94,cy+56)],sc(RED,.6),5)
            if i==1: poly(z,[(x0+120,y1-40),(x0+210,cy+10),(x1-210,cy+10),(x1-120,y1-40)],RED); box(z,x0+215,cy-70,x1-215,cy+12,(110,74,58)); [poly(z,[(cx+s*190-90,cy+24),(cx+s*190+90,cy+24),(cx+s*190+104,cy+66),(cx+s*190-104,cy+66)],(236,226,206)) for s in(-1,1)]; line(z,[(cx,cy+66),(cx,y1-40)],sc(RED,.7),4)
            if i==2: backfig(z,cx-90,y1+230,520,coat=RED); backfig(z,cx+120,y1+130,330,coat=RED,kid=True,hair=(120,84,58))
            if i==3: car(z,cx,cy+100,230,RED,1,0)
        q=im.copy(); f(q); q=cv2.addWeighted(q,a*(1-.8*k),im,1-a*(1-.8*k),0); im[y0:y1,x0:x1]=q[y0:y1,x0:x1]
    if k>0: q2(im,['Red “stood for Travis’s','unconscious longing','or for his desire.”'],t,c[2]-.1,d-.2,'WIM WENDERS',390,104,(255,96,80)); return im,(2,)
    return im,()
def thread(m,t,d):
    c=C(m); im=mul(sky('ink'),1.4); z=np.full((H,W,3),(238,214,206),np.uint8); a=up(t,c[1]-.6,1.2); im=cv2.addWeighted(im,1-a,z,a,0)
    if a>0: lay(im,a,lambda q:bob(q,1300,330,215))
    u=ez(t/(c[1]+1.2)); n=int(240*u)+2; 
    pts=[(x,470+150*math.sin(x/170)*math.exp(-x/1500)+50*math.sin(x/61+1)*(1-x/1300)+ (0)) for x in np.linspace(-20,1130,240)]; line(im,pts[:n],RED,7); circ(im,*pts[:n][-1],9,RED)
    ee=E(m)[2]; T(im,'planned?',450,220,(120,60,66),win(t,c[2]+.4,ee-3.2,.4),'cgi',110); T(im,'“Sheer luck.”',480,220,(180,40,44),win(t,ee-2.8,c[3]-.2),'cgi',110)
    b=up(t,c[3],.8)
    if b>0:
        for i in range(9): v=i/8; circ(im,180+i*86,760 if 0 else 790,34*ez((t-c[3]-i*.12)/.5),mixc(RED,(250,190,200),v))
        T(im,'red, with light inside',470,220,(180,60,76),up(t,c[3]+.8,.7),'cgi',88)
    return im,()
def gas(im,t,cy=0,fl=1.):
    stars(im,.5,t); box(im,0,800,W,H,(10,30,28)); g=(120,240,180); 
    box(im,300,330,1340,392,(210,250,226)); box(im,300,392,1340,410,(70,130,104)); [box(im,x,410,x+26,804,(60,110,90)) for x in(420,1190)]; glow(im,820,420,760,(40,130,90),fl); poly(im,[(330,410),(1310,410),(1500,1000),(140,1000)],(30,86,66)) if 0 else 0
    for x in(640,900): box(im,x,600,x+110,804,(170,60,54)); box(im,x+14,622,x+96,690,(220,246,226)); circ(im,x+55,656,22,(60,90,80),3); box(im,x-10,796,x+120,812,(90,130,112))
    for k in range(6): v=np.exp(-k*.5); box(im,340+k*20,830+k*34,1300-k*20,842+k*34,(int(26+30*v),int(80+80*v),int(62+60*v)))
    box(im,1560,360,1574,804,(60,100,84)); box(im,1470,200,1664,360,(236,250,236)); T(im,'GAS',1567,280,(200,50,44),1,'Bold',70); glow(im,1567,280,300,(60,120,90),fl)
def green(m,t,d):
    c=C(m); fl=1-.25*(math.sin(t*37)>.93); 
    if t<c[1]-.2 or t>c[3]-.3:
        im=sky('green'); gas(im,t,fl=fl)
        if t>c[3]-.3: x=-200+(t-c[3]+.3)*150; car(im,min(x,2200),900,170,(150,54,50),1,1.); T(im,'only passing through',820,200,(200,250,224),up(t,c[3]+2.6,.8),'cgi',84)
        else: car(im,1080,850,150,(120,50,48),1,.0); person(im,1330,862,250,0,0,-1,hat='cap',shade=.5)
        return im,()
    im=sky('green'); x=560
    a=up(t,c[1]-.1,.5); 
    for s,cc,lab,sub in [(0,(236,240,232),'the eye','corrects'),(1,(130,240,180),'the film','does not')]:
        X=480+s*960; b=up(t,c[1]+.4,.5) if s==0 else up(t,c[1]+(E(m)[1]-c[1])*.62,.5); box(im,X-440,90,X+440,840,(14,24,24)); glow(im,X,260,520,sc(cc,.5),b*fl); limb(im,(X-280,240),(X+280,240),30,30,mixc((40,54,50),cc,b)); backfig(im,X,840,470,hat='cap',shade=.5*b+.15,coat=mixc(SUIT,cc,.25)); T(im,lab,X,150,CR,b,'cgi',66); 
    if t>c[2]: v=up(t,c[2]-.1,.5); im=mul(im,1-.45*v); T(im,'no filters',W/2,430,(190,250,216),v,'cgi',170)
    return im,()
def blue(m,t,d):
    c=C(m); e=E(m); im=sky('blue',H); im[:640]=grad(PAL['blue'],640); box(im,0,640,W,H,(18,22,44)); hills(im,5,642,120,(34,40,76),t*3,mesa=True); road(im,t*1.8,640,1.6,(24,26,44),(200,160,90),edge=(110,116,140)); poles(im,t,640,1.,(12,14,32)); 
    for k in range(3): z=((k/3+t*.09)%1); q=.04+z**2; [ (circ(im,960-140*q*3+s*60*q*2,640+440*q,2+22*q,(255,244,210)),glow(im,960-140*q*3+s*60*q*2,640+440*q,14+90*q,(110,100,80),.8)) for s in(-1,1)]
    for s in(-1,1): circ(im,1040+s*24,706,7,(255,50,40)); glow(im,1040+s*24,706,26,(130,20,16),1)
    k=up(t,c[1]-.5,.6); g=up(t,c[4]-.2,.8)
    if k>0:
        z=im.copy()
        for i,(cc,s) in enumerate([(RED,'what I want'),((44,150,104),'where I am'),((44,86,160),'how far it is')]):
            b=ez((t-c[1+i]+.1)/.6); y0=i*360; box(z,0,y0,W*b,y0+361,cc); T(z,s,W/2,y0+(180 if i<2 else 130),CR,up(t,c[1+i]+.5,.5),'cgi',150)
        im=cv2.addWeighted(im,1-k,z,k,0)
    return im,()
# ---------------- sound
AMP=None
def amp(t):
    global AMP
    if AMP is None:
        try: AMP=np.load('gtr_env.npy')
        except Exception: AMP=np.zeros(1)
    i=int(t*24); return float(AMP[i]) if i<len(AMP) else 0.
def strg(im,y,a,t,c,A,w=4,x0=0,x1=W,sl=None):
    pts=[(x,y+A*math.sin(math.pi*(x-x0)/(x1-x0))*(math.sin(t*61)+.35*math.sin(3*math.pi*(x-x0)/(x1-x0))*math.sin(t*83))) for x in np.linspace(x0,x1,90)]; lay(im,a,lambda z:line(z,pts,c,w))
    if A>3: q=[(x,2*y-v) for x,v in pts]; lay(im,a*.35,lambda z:line(z,q,c,w))
def string(m,t,d):
    c=C(m); im=mul(sky('ink'),1); T0=m['start']+t; A=amp(T0); a=up(t,2,1.5)
    for k in range(9): X=960+(k-4)*230; lay(im,.5*up(t,c[2],1)*(1-up(t,c[2]+3,1)),lambda z:box(z,X-3,360,X+3,620,(120,100,70)))
    glow(im,960,490,620,(110,66,30),.25+.75*A); strg(im,490,a,t,(244,214,150),4+46*A,5)
    s=up(t,c[1]+1.2,.6); x=960+520*math.sin(t*.55-1); 
    def f(z): ell(z,x,490,30,96,(150,190,196)); ell(z,x-7,480,9,74,(226,244,244)); ell(z,x,490,30,96,(60,90,96),3)
    lay(im,s*.92,f)
    if c[2]<t<c[2]+4: T(im,'steps',W/2,250,CR,win(t,c[2]+1,c[2]+3.4),'cgi',90)
    T(im,'everything between',W/2,250,CR,win(t,c[2]+4.6,c[3]-.2),'cgi',90); return im,()
def cooder(m,t,d):
    c=C(m); e=E(m); im=mul(sky('night'),.8); T0=m['start']+t; A=amp(T0)
    if t<c[2]-.3:
        stars(im,.6*up(t,c[1],2),t); X,Y=960,440; k=up(t,c[1]+2,1); 
        circ(im,X,Y,330,(20,18,22)); [circ(im,X,Y,r,(38,34,40),2) for r in range(130,326,14)]; circ(im,X,Y,112,(176,60,46)); circ(im,X,Y,8,(240,230,210)); an=t*2.2; [circ(im,X+70*math.cos(an+q),Y+70*math.sin(an+q),5,(240,210,170)) for q in(0,2.1,4.2)]
        poly(im,[(X+r*math.cos(an*1+o),Y+r*math.sin(an+o)) for r,o in [(130,-.09),(325,-.09),(325,.09),(130,.09)]],(56,50,56)); limb(im,(1420,120),(1190,430),16,10,(190,180,170)); circ(im,1420,120,34,(120,112,108)); T(im,'three days',400,420,CR,win(t,c[0]+2.4,c[1]),'cgi',90); T(im,'1927',360,420,CR,up(t,c[1]+(e[1]-c[1])*.45,.7),'cg',150)
    else:
        z=desert('night',t*20,y=720); stars(z,.9,t); circ(z,1480,220,70,(236,232,214)); glow(z,1480,220,360,(70,80,90),.9); person(z,760+(t-c[2])*12,880,330,t*4.6,1,1,hat='cap',shade=.6); 
        for k in range(5): pts=[(x,300+k*18+(12+16*A)*math.sin(x/120+t*2+k*.6)*math.sin(math.pi*(x-300)/1000)) for x in range(300,1301,20)]; lay(z,.55,lambda q:line(q,pts,CR,2))
        T(z,'a song without words',790,190,CR,up(t,c[3]+2.4,.8),'cgi',80); im=z
    return im,()
def eflat(m,t,d):
    c=C(m); im=desert('gold',t*10,y=720); A=amp(m['start']+t); k=up(t,c[2]-.2,3)
    for j in range(16):
        y0=150+j*34; yt=450; y=y0+(yt-y0)*k; h=(1-k)*26+k*(3+34*A); pts=[(x,y+h*math.sin(x/(150+j*9)*(1-k)+k*math.pi*x/W+t*(1.4 if k<.5 else 0)+j)*(1 if k<.5 else math.sin(t*61))) for x in range(0,W+1,32)]; lay(im,.5+.5*k,lambda z:line(z,pts,(255,244,214),2+int(2*k)))
    T(im,'E♭' if 0 else 'E flat',W/2,240,(120,40,36),win(t,c[0]+4,c[2]),'cg',170); return im,()
def mixteca(m,t,d):
    im=desert('night',t*6,y=700); stars(im,1,t); r=np.random.RandomState(5)
    for i in range(26): x=1380+r.randn()*120; y=672+r.rand()*34; circ(im,x,y,2.6,(255,206,120)); glow(im,x,y,30,(60,38,14),.6+.3*math.sin(t*2+i))
    seated(im,520,930,430,1,hat='cap',phone=False,shade=.62,bow=.08); A=amp(m['start']+t); pts=[(700+u*640,640-90*math.sin(u*3.1)+18*math.sin(u*30-t*4)*math.sin(u*3.1)) for u in np.linspace(0,1,80)]; lay(im,.7,lambda z:line(z,pts,(250,214,150),3)); T(im,'far from home',W/2,230,CR,up(t,2.6,1),'cgi',96); return im,()
def nomusic(m,t,d):
    c=C(m); im=np.full((H,W,3),(6,6,9),np.uint8); booth(im,.25,.8,t,turn=1); im=mul(im,.9); im=zoom(im,1.02+.06*t/d,960,430); return im,()
# ---------------- acting
def stanton(m,t,d):
    c=C(m); k=up(t,c[1],2.6); im=mul(sky('ink'),1.2); x0,y0,x1,y1=360,90,1560,810; z=desert('gold',0,y=690); 
    for i,x in enumerate((760,960,1150)): lay(z,1-k,lambda q:person(q,x,850,520,0,0,(1,-1,-1)[i],coat=[(90,110,140),(150,70,60),(110,120,90)][i],shade=.7,arms=((.5+.2*math.sin(t*2+i),1),(.1,.2)),hat=[None,'fedora',None][i]))
    x=1580-(1580-960)*k; h=520+230*k; person(z,x,850+130*k,h,0,0,-1,shade=.75,arms=((.05,.15),(0,.15)),hat='cap' if k>.0 else None,tie=(214,186,84))
    z=mul(z,1-.3*up(t,c[2]+2,.6)); im[y0:y1,x0:x1]=z[y0:y1,x0:x1]; rect(im,x0,y0,x1,y1,(230,220,200),4); 
    q2(im,['“… has kept the child','that’s dead in most adults.”'],t,c[2]+2,d-.2,None,600,84); return im,()
def little(m,t,d):
    c=C(m); e=E(m); im=sky('teal'); box(im,0,850,W,H,(38,44,44)); k=up(t,c[1]-.2,.8); X=960
    hd,sh,hp=person(im,X,900,740,0,0,1,shade=.85,arms=((.35,1.25),(.3,1.2)),tie=(214,186,84)); u=740/7.8; ell(im,sh[0]+190,sh[1]+215,95,26,(96,84,74)); poly(im,[(sh[0]+130,sh[1]+212),(sh[0]+145,sh[1]+140),(sh[0]+235,sh[1]+140),(sh[0]+250,sh[1]+212)],(96,84,74))
    L=e[0]-c[0]; f=1-k; note(im,(X-6,sh[1]+190),(X-260,sh[1]+150),'too straight',up(t,c[0]+L*.44,.6)*f,CR,'rm',38); dash(im,(hd[0]+60,hd[1]),(W-40,hd[1]-20),(255,230,170),up(t,c[0]+L*.58,.6)*f,t); T(im,'too long',1500,hd[1]-60,CR,up(t,c[0]+L*.6,.6)*f,'Regular',38); note(im,(sh[0]+240,sh[1]+215),(sh[0]+400,sh[1]+300),'someone else’s hat',up(t,c[0]+L*.8,.6)*f,CR,'lm',38)
    if k>0: im=mul(im,1-.55*k); q2(im,['“Just. Say. The. Words.','It’s all there.”'],t,c[2]-.1,c[3]-.2,'SAM SHEPARD TO HARRY DEAN STANTON',400,120)
    return im,((2,) if t<c[3]-.2 else ())
def shoes(m,t,d):
    c=C(m); e=E(m); im=sky('night',H,'dawn',ez(t/d*1.1)); stars(im,.9*(1-ez(t/7)),t); city(im,14,640,90,(34,34,60),la=1-.6*t/d); box(im,0,640,W,H,mixc((30,30,44),(120,92,92),t/d)); box(im,0,632,W,644,(60,54,62)); plane(im,1900-t*90,170+t*3,110,(30,28,46)); circ(im,1900-t*90-60,176+t*3,5,(255,80,60)) if int(t*3)%2 else 0
    CO=[(46,34,30),(150,60,50),(90,80,120),(200,180,150),(60,90,80),(180,120,70)]; n=6
    for i in range(n):
        a=ez((t-1.4-i*.75)/.5); X=300+i*250; kid=i in(1,4); s=.75 if kid else 1.
        if a<=0: continue
        def f(z):
            for o in(0,70*s): x,y=X+o,850-14*(o>0); poly(z,[(x-58*s,y),(x-60*s,y-70*s),(x-14*s,y-74*s),(x+10*s,y-40*s),(x+62*s,y-26*s),(x+70*s,y)],CO[i] if o else sc(CO[i],.75)); box(z,x-60*s,y,x+72*s,y+9*s,(24,20,22)); line(z,[(x-4*s,y-56*s),(x+20*s,y-34*s)],(230,220,200),3)
        lay(im,a,f); glow(im,X+20,800,60,(120,110,90),max(0,1-abs(t-1.9-i*.75)*2))
    L=e[1]-c[1]
    for i,s in enumerate(['thank you','sorry']): a=win(t,c[1]+L*(.22+.38*i),c[1]+L*(.8)+.3,.5); T(im,s,560+i*800,360,CR,a,'cgi',100); lay(im,min(a,up(t,c[1]+L*(.3+.38*i),.4)),lambda z:line(z,[(560+i*800-190,372),(560+i*800+190,352)],RED,6))
    return im,()
def dress(m,t,d):
    c=C(m); e=E(m); im=mul(sky('gold'),.8); box(im,0,860,W,H,(80,52,46)); L=e[0]-c[0]; X=1180; box(im,X-230,110,X+230,860,(66,46,40)); box(im,X-206,134,X+206,836,(196,206,200)); glow(im,X,420,300,(70,70,60),.8)
    st=2 if t>c[0]+L*.86 else 1 if t>c[0]+L*.72 else 0; ang=((.1,.2),(.05,.2)); s=1.0
    for x,f,sd in((X,-1,.86),(700,1,.95)):
        z=im if x==700 else im; coat=(120,124,132) if st>=1 else (150,110,84); person(z,x,(900 if x==700 else 832),(700 if x==700 else 600),0,0,f,coat=coat,pants=(104,108,116) if st>=1 else (80,90,120),hat='fedora' if t>c[0]+L*.82 else None,shade=sd,arms=ang,tie=(170,50,46) if st>=1 else None)
    def mag(z):
        for i in range(3): x,y=190+i*70,250+i*150; poly(z,[(x-90,y-60),(x+90,y-74),(x+100,y+60),(x-84,y+72)],[(230,220,200),(214,200,180),(236,228,210)][i]); backfig(z,x+4,y+60,120,coat=[(70,80,110),(120,60,50),(70,90,80)][i],hat='fedora')
    lay(im,win(t,c[0]+L*.3,c[1]-.2),mag); T(im,'first the role,',300,300,CR,up(t,c[1]+3.4,.7),'cgi',84); T(im,'then the father',300,400,CR,up(t,c[1]+5,.7),'cgi',84); return im,()
def walk(m,t,d):
    c=C(m); im=sky('dawn'); im=mul(im,.98); r=np.random.RandomState(3); o=0
    v=150.; stop=(c[1]-.2,c[2]-.1); go=c[2]-.1; funny=(c[2]+.2,c[3]+0.2)
    def pos(t): return v*(min(t,stop[0])+max(0,t-stop[1])*.8)
    X=pos(t); off=X*.9
    for k in range(-1,9): x=k*420-(off*.45)%420; h=150+40*((k+int(off*.45//420))*7%3); cc=[(196,140,120),(170,150,140),(206,170,130)][(k+int(off*.45//420))%3]; box(im,x,470-h,x+300,480,cc); poly(im,[(x-20,470-h),(x+150,400-h),(x+320,470-h)],sc(cc,.65)); box(im,x+60,470-h+50,x+120,470-h+110,(250,220,160)); box(im,x+180,470-h+50,x+230,480,sc(cc,.5)); limb(im,(x+370,480),(x+370,300),14,10,(80,56,54)); ell(im,x+370,270,30,80,(70,90,76))
    box(im,0,470,W,520,(190,170,156)); box(im,0,520,W,532,(140,122,116)); box(im,0,532,W,760,(84,76,84)); [box(im,(k*240-off*.75%240),640,(k*240-off*.75%240)+120,648,(226,190,110)) for k in range(-1,10)]; box(im,0,760,W,776,(150,132,124)); box(im,0,776,W,H,(200,180,164)); [line(im,[(k*330-off%330,776),(k*330-off%330-90,H)],(170,150,138),3) for k in range(0,8)]
    mv=1 if (t<stop[0] or t>stop[1]) else 0; mv2=1 if (t<stop[0]+.9 or t>stop[1]+.7) else 0; ph=pos(t)/150*4.9; 
    f1=1 if funny[0]<t<funny[1]+3 else 0; f2=1 if funny[0]+1.7<t<funny[1]+3 else 0
    def fu(on,ph): return dict(lift=max(0,math.sin(ph))**.7,arms=((1.9*max(0,math.sin(ph))+.2,.5),(1.5*max(0,-math.sin(ph))+.2,.5))) if on else {}
    dl=.9 if mv2!=mv else 0
    person(im,1090,508,250,ph,mv,1,coat=RED,pants=(70,92,140),hair=(150,108,70),kid=True,**fu(f1,ph)); box(im,1090-34,372,1090-8,430,(70,100,90)) if not f1 else 0
    x2=690+90*(ez((t-stop[0])/.9)-ez((t-stop[1])/1.2)); person(im,x2,960,520,ph-1.2 if mv2 else 0,mv2,1,coat=(120,124,132),pants=(104,108,116),hat='fedora',tie=(170,50,46),**fu(f2,ph-1.2)); 
    a=up(t,c[3]+3,.8)*(1-up(t,c[4]-.3,.4)); dash(im,(960,520),(930,540),CR,0,t); lay(im,a,lambda z:line(z,[(800+250*(1-u)+18*math.sin(u*20+t*6)*math.sin(u*3.14),515-70*0+(620-515)*u) for u in np.linspace(0,1,40)],(255,236,180),4)); 
    T(im,'“I am your father.”',W/2,120,(110,50,50),win(t,c[4]+1,d-.2)*(1-.75*up(t,c[4]+3.4,.6)),'cgi',90); return im,()
def hunter(m,t,d):
    c=C(m); e=E(m); k=up(t,c[1]-.3,.5); im=sky('blue'); im[:600]=grad(PAL['blue'],600)
    if k<1:
        z=mul(sky('dusk'),.8); box(z,0,850,W,H,(60,36,50)); person(z,700,880,560,0,0,1,coat=RED,pants=(70,92,140),kid=True,hair=(150,108,70),arms=((1.0+.2*math.sin(t*3),.8),(.2,.2))); seated(z,1330,880,560,-1,hat='cap',phone=False,coat=RED,bow=.2); im=z
        if k<=0: return im,()
    q=sky('blue'); q[:600]=grad(PAL['blue'],600); box(q,0,600,W,H,(30,34,60)); hills(q,8,604,90,(40,46,84),0); u=ez((t-e[1]+.2)/2.2); poly(q,[(955,640),(965,640),(1180,H),(740,H)],(26,26,40)); poly(q,[(0,640),(880,690),(880,760),(0,780)],(26,26,40)); poly(q,[(W,640),(1040,690),(1040,760),(W,780)],(26,26,40)); box(q,870,684,1050,770,(26,26,40))
    a=up(t,e[1]-.6,.4); lay(q,a,lambda z:(limb(z,(900,430),(520,430),46,46,(240,236,220)),poly(z,[(540,340),(540,520),(390,430)],(240,236,220)))); T(q,'“Left, Dad.”',W/2,250,CR,up(t,e[1]-1.1,.4),'cgi',130)
    X=960-620*u; Y=960-240*min(1,u*1.8); s=150-70*u; box(q,X-s,Y-s*.5,X+s,Y,(150,120,90)); box(q,X-s*.7,Y-s*.95,X+s*.7,Y-s*.5,(120,96,76)); box(q,X-s*.6,Y-s*.88,X+s*.6,Y-s*.54,(30,34,50)); [(circ(q,X+z*s*.8,Y-s*.24,s*.09,(255,60,40)),glow(q,X+z*s*.8,Y-s*.24,s*.8,(90,12,10),1)) for z in(-1,1)]; im=cv2.addWeighted(im,1-k,q,k,0); return im,()
def super8(m,t,d):
    c=C(m); e=E(m); im=np.full((H,W,3),(12,10,14),np.uint8); T8=int(t*14)/14; x0,y0,x1,y1=500,90,1420,680; z=np.zeros((H,W,3),np.uint8); r=np.random.RandomState(int(T8*14)); jx,jy=r.uniform(-3,3),r.uniform(-3,3)
    box(z,0,0,W,380,(150,190,196)); box(z,0,380,W,520,(80,140,156)); [line(z,[(x,420+k*34+6*math.sin(x/60+T8*3+k)) for x in range(480,1440,30)],(200,226,224),4) for k in range(3)]; box(z,0,510,W,H,(224,190,140)); X=960+130*math.sin(T8*.9); 
    wpar(z,X+jx,650,330,(230,110,110),hair=BLOND); person(z,X-220,655,350,T8*5,.6,1,coat=(90,120,150),shade=.9); backfig(z,X+150,655,170,coat=(240,220,120),kid=True,hair=(190,150,90)); z=cv2.addWeighted(z,.8,np.full_like(z,(230,150,70)),.24,0); fl=.86+.14*r.rand(); z=mul(z,fl)
    mask=np.zeros((H,W),np.uint8); box3=[(x0+30,y0),(x1-30,y0),(x1,y0+30),(x1,y1-30),(x1-30,y1),(x0+30,y1),(x0,y1-30),(x0,y0+30)]; cv2.fillPoly(mask,[np.array(box3,np.int32)],255); im[mask>0]=z[mask>0]; glow(im,960,400,700,(90,60,40),.5*fl); [line(im,[(int(r.randint(x0,x1)),y0),(int(r.randint(x0,x1)),y1)],(220,200,170),1) for _ in range(1) if r.rand()<.5]
    s=(8,7,10); backfig(im,560,1130,640,coat=s,hair=s,skin=s,legs=False); turn=up(t,c[1]+1.4,.8); K=1330
    if turn<.5: backfig(im,K,1120,460,coat=s,hair=s,skin=s,kid=True,legs=False)
    else: backfig(im,K,1120,460,coat=s,hair=s,skin=s,kid=True,legs=False); u=460/6.3; profile(im,K,1120-3.2*u-2.45*u-.2*u-.6*u,.72*u,-1,s)
    if turn>.5: dash(im,(K-60,735),(650,660),(255,214,150),win(t,c[1]+1.9,c[2]-.2),t)
    if t>c[2]-.2: 
        im=mul(im,1-.5*win(t,c[2]-.2,d,.5)); q2(im,['“That’s not really her.','That’s only a movie of her.”'],t,c[2]+.6,c[3]-.2,None,390,108); T(im,'The image is not the person.',W/2,390,CR,up(t,c[3]+(e[3]-c[3])*.45,.7),'cgi',100)
    return im,()
def fline(im,x,y,s,a,o=0.,man=False,c=(120,60,66),blink=0.,sad=0.):
    "few-line face"
    L=lambda l,w=3:lay(im,a,lambda z:line(z,[(x+p*s,y+q*s) for p,q in l],c,w))
    for f in(-1,1):
        L([(f*(.16+.32*u),-.02+.05*sad*u-.05*math.sin(u*math.pi)*(1-blink)+.045*math.sin(u*math.pi)*blink) for u in np.linspace(0,1,12)],4); L([(f*(.13+.38*u),-.2-.07*math.sin(u*math.pi*.8)+(.05*u-.03)*sad) for u in np.linspace(0,1,12)],3 if not man else 6)
        if blink<.6: lay(im,a*(1-blink),lambda z:circ(z,x+f*.31*s,y+(-.015)*s,.055*s,c))
    L([(.07,.14),(.1,.27),(.07,.33),(.0,.35),(-.06,.33)],3); w=.17
    lay(im,a*(.35 if man else .8),lambda z:spoly(z,[(x+p*s,y+q*s) for p,q in [(-w,.565+.02*sad),(-.07,.515),(0,.53),(.07,.515),(w,.565+.02*sad),(.08,.625),(-.08,.625)]],mixc(c,(226,96,96),.6))); L([(-w+2*w*u,.565+.03*sad*(2*u-1)**2) for u in np.linspace(0,1,14)],3)
def janeface(im,x,y,s,sh=1.):
    k=lambda l:[(x+a*s,y+b*s) for a,b in l]; hr=sc(BLOND,sh); sk=sc((240,196,166),sh)
    spoly(im,k([(-.98,.9),(-1.08,.2),(-1.0,-.62),(-.6,-1.12),(0,-1.26),(.6,-1.12),(1.0,-.62),(1.08,.2),(.98,.9),(.8,1.08),(0,1.0),(-.8,1.08)]),hr); poly(im,k([(-.24,.7),(.24,.7),(.3,1.5),(-.3,1.5)]),sc(sk,.86)); poly(im,k([(-1.9,3),(-1.6,1.7),(-.5,1.3),(.5,1.3),(1.6,1.7),(1.9,3)]),sc(PINK,sh)); ell(im,x,y+.12*s,.66*s,.84*s,sk)
    spoly(im,k([(-.8,.1),(-.8,-.5),(-.3,-.98),(.3,-.98),(.8,-.5),(.8,.1),(.62,-.2),(.3,-.34),(0,-.36),(-.3,-.34),(-.62,-.2)]),hr); [spoly(im,k([(f*1.0,.9),(f*1.04,.1),(f*.9,-.4),(f*.6,-.28),(f*.62,.2),(f*.56,.7),(f*.66,1.04),(f*.88,1.06)]),hr) for f in(-1,1)]; [line(im,k([(f*(.05+.12*i),-1.2+.05*i),(f*(.5+.13*i),-.5+.1*i),(f*(.62+.11*i),.85)]) if i else k([(0,-1.24),(f*.2,-.9),(f*.62,-.4)]),sc(hr,.88),2) for f in(-1,1) for i in range(1,4)]
def kinski(m,t,d):
    c=C(m); k=up(t,c[2]-.2,3); im=mul(sky('ink'),1.2); box(im,430,70,1490,850,(150,84,92)); glow(im,960,380,620,(90,52,50),.7); s=236+36*up(t,c[1],6); bl=max(0,1-abs((t%4.3)-2.)/.12); janeface(im,960,400,s); fline(im,960,420,s*.98,1,blink=bl,sad=k); 
    tr=up(t,c[2]+4,3); 
    if tr>0: x,y=960-.33*s,420+.06*s+tr*.45*s; circ(im,x,y,6,(236,246,250)); lay(im,.6,lambda z:line(z,[(x,420+.06*s),(x,y)],(236,240,244),2))
    for i in range(6): lay(im,.12,lambda z:poly(z,[(500+i*150+t*6,70),(560+i*150+t*6,70),(400+i*150+t*6,850),(340+i*150+t*6,850)],(255,255,255))) if i%2 else 0
    im[:68]=(10,9,13); im[852:]=(10,9,13); im[:,:430]=(10,9,13); im[:,1490:]=(10,9,13); rect(im,430,70,1490,850,(214,226,228),5); T(im,'eight minutes,',215,400,CR,up(t,c[3]+1.4,.7),'cgi',56); T(im,'one take',215,464,CR,up(t,c[3]+1.8,.7),'cgi',56); return im,()
# ---------------- mirror
def recap(m,t,d):
    c=C(m); im=mul(sky('ink'),1.2); k=up(t,c[7]-.3,1.2); xs=[260+i*280 for i in range(6)]
    for i,x0 in enumerate(xs):
        a=up(t,c[1+i]-.1,.5)*(1-.0*k); x=x0+(960-x0)*k; y=430; s=1-.75*k
        if a<=0: continue
        def f(z):
            circ(z,x,y,118*s,[(238,226,200),(120,164,186),(238,176,110),(60,20,24),(24,24,34),(190,150,130)][i]); 
            if k>.5: return
            if i==0: comma(z,x,y-24,64,RED)
            if i==1: person(z,x,y+90,180,t*4.6,1,1,hat='cap')
            if i==2: hills(z,5,y+2000,0,(0,0,0)) if 0 else (box(z,x-104,y+20,x+104,y+24,(120,60,50)),person(z,x+50,y+26,30,0,0,1,hat='cap'))
            if i==3: line(z,[(x-104+u*208,y+34*math.sin(u*9+t)) for u in np.linspace(0,1,40)],RED,6)
            if i==4: strg(z,y,1,t,(244,214,150),4+12*abs(math.sin(t*2)),4,x-112,x+112)
            if i==5: person(z,x-34,y+70,130,t*4.6,1,1,hat='fedora',lift=max(0,math.sin(t*4.6))); person(z,x+44,y+70,84,t*4.6,1,1,coat=RED,kid=True,lift=max(0,math.sin(t*4.6)))
        lay(im,a*(1-up(t,c[7]+1.2,.4)),f)
    if k>0: w=ez((t-c[7]-.6)/1.6); box(im,960-330*w,430-200*w,960+330*w,430+200*w,(150,90,84)); box(im,960-3,430-200*w,960+3,430+200*w,(230,244,246)); box(im,960-330*w,430-200*w,957,430+200*w,(26,24,32)); rect(im,960-330*w,430-200*w,960+330*w,430+200*w,CR,3)
    return im,()
def club(m,t,d):
    c=C(m); im=sky('night'); city(im,21,560,420,(16,24,50),grn=.6); box(im,300,330,1620,880,(34,60,110)); box(im,0,880,W,H,(14,16,30)); fl=1 if math.sin(t*23)<.95 else .4; 
    rect(im,360,390,1100,740,(255,90,130),7); glow(im,730,560,560,(70,14,34),fl); 
    poly(im,[(1180,800),(1180,520),(1330,520),(1330,800)],(250,180,120)); box(im,1180,520,1330,880,(236,150,96)); glow(im,1255,720,300,(70,36,14),1); 
    for k in range(5): ell(im,820,560,(150-k*26),(120-k*20),mixc((40,60,110),(90,230,200),fl*(1 if (k+int(t*3))%2 else .3)),5)
    poly(im,[(640,440),(1000,440),(1000,690),(640,690)],(40,60,110)) if 0 else 0; limb(im,(900,460),(1080,520),12,12,(255,220,120)); poly(im,[(1070,480),(1140,545),(1050,556)],(255,220,120)); glow(im,1080,520,120,(50,42,16),fl)
    X=1480-t*0; person(im,1480-min(t,6)*34,900,300,t*4.6 if t<6 else 0,1 if t<6 else 0,-1,hat='fedora',shade=.55,coat=RED)
    b=up(t,c[2]-.2,.6)
    if b>0: z=mul(sky('ink'),1.2); X=960; box(z,X-9,110,X+9,850,(214,240,244)); glow(z,X,470,200,(110,140,150),1,2.6); glow(z,1400,470,500,(170,110,90),1); T(z,'real glass',560,430,CR,up(t,c[2]+.6,.6),'cgi',120); camera(z,1500,850,1.2,(26,18,20),-1); im=cv2.addWeighted(im,1-b,z,b,0)
    return im,()
def glass(m,t,d):
    c=C(m); e=E(m); im=np.full((H,W,3),(6,6,9),np.uint8); sw=0; booth(im,.17,1,t); f=1-up(t,c[3]-.3,.5)*0
    a1=win(t,c[1],c[2]-.1); a2=win(t,c[2],c[3]-.1); dash(im,(1185,452),(974,412),(190,40,60),a1,t,6); dash(im,(974,412),(1200,376),(190,40,60),a1*up(t,c[1]+1,.5),t,6); T(im,'a mirror',1130,270,(120,30,44),up(t,c[1]+1.6,.5)*a1,'cgi',84)
    dash(im,(722,432),(1175,450),(255,226,150),a2,t,6); T(im,'a window',600,250,CR,up(t,c[2]+1.6,.5)*a2,'cgi',84)
    a3=up(t,c[3],.6); T(im,'looks',600,250,CR,min(a3,up(t,c[3]+2.6,.5)),'cgi',84); T(im,'is looked at',1118,262,(120,30,44),min(a3,up(t,c[3]+4,.5)),'cgi',62,'mm')
    a0=1-up(t,c[1]-.3,.4); T(im,'dark',600,250,CR,up(t,c[0]+4,.5)*a0,'cgi',84); T(im,'bright',1130,270,(120,30,44),up(t,c[0]+4.4,.5)*a0,'cgi',84); return im,()
def cinema(m,t,d):
    c=C(m); im=np.full((H,W,3),(7,7,10),np.uint8); box(im,440,90,1480,650,(190,116,112)); glow(im,960,370,820,(110,66,62),.8+.04*math.sin(t*17)); bob_=0; janeface(im,960,330,170); fline(im,960,344,166,1,blink=max(0,1-abs((t%3.7)-2.)/.12)); im[650:,440:1480]=np.minimum(im[650:,440:1480],np.array((46,28,30),np.uint8)); im[:90]=(7,7,10); glow(im,960,660,900,(50,30,30),.6,.4)
    r=np.random.RandomState(2)
    for row,(y,s,n) in enumerate([(800,46,12),(900,64,10),(1030,88,8)]):
        for i in range(n): x=W/2+(i-(n-1)/2)*s*3.1+(row%2)*30+r.randint(-8,8); k=(5,5,7); ell(im,x,y,s*.62,s*.8,k); ell(im,x,y+s*1.8,s*1.3,s*1.1,k)
    q2(im,['“the object of his imagination”'],t,c[1]+3.2,d-.2,None,150 if 0 else 720,72,(255,226,200)); return im,()
def visit1(m,t,d):
    c=C(m); e=E(m); im=np.full((H,W,3),(6,6,9),np.uint8); L=e[0]-c[0]; an=up(t,c[0]+L*.62,1.5); lv=c[1]+(e[1]-c[1])*.6; gone=up(t,lv,.8); booth(im,.18+.05*an,1,t,he=gone<.5,phoneoff=False,hebow=.16*an); 
    if gone>=.5: seated  # empty chair
    if gone>=.5:
        y=826; ch=(40,34,34); line(im,[(646,y),(646,650),(770,650),(770,y)],ch,9); line(im,[(646,650),(632,480)],ch,9); u=t-lv; x=880+18*math.sin(u*4)*math.exp(-u*.4); line(im,[(900,560),(x,720)],(60,56,60),4); limb(im,(x,720),(x+8*math.sin(u*4),790),20,24,(30,26,30))
    for i in range(7): 
        s=c[0]+.6+i*L*.12; q=(t-s)/1.0
        if 0<q<1 and gone<.5: cc=mixc((255,230,170),(255,50,36),an); X=800+q*330; sz=7+9*an; (poly if an>.4 else (lambda *a:0))(im,[(X-26,360-sz),(X+22,360),(X-26,360+sz)],cc); circ(im,X,360,sz*(an<=.4),cc)
    im=cv2.add(im,np.full_like(im,(int(34*an*(1-gone)),0,0))); return im,()
def visit2(m,t,d):
    c=C(m); im=np.full((H,W,3),(6,6,9),np.uint8); tr=c[0]+ (E(m)[0]-c[0])*.62; k=0. if t<tr else 1.; booth(im,.2,1,t,turn=k); 
    if abs(t-tr)<.35: im=mul(im,.25+.75*abs(t-tr)/.35)
    b=up(t,c[2],1.2); 
    if b>0:
        for i in range(8): X=1000+i*92; lay(im,.8*b*(1-up(t,c[2]+4.6,1.)),lambda z:box(z,X,170,X+10,826,(40,18,24)))
    z=1+.12*ez(t/d); im=zoom(im,z,760,480); T(im,'Why?',560,250,CR,win(t,c[1]-.05,c[2]-.2,.4),'cgi',110); return im,()
def trailer(im,x,y,s,lit=1.,c=(206,196,176)):
    r=lambda l:[(x+a*s,y+b*s) for a,b in l]; poly(im,r([(-1.5,-.1),(-1.5,-.95),(-1.38,-1.1),(1.38,-1.1),(1.5,-.95),(1.5,-.1)]),c); poly(im,r([(-1.5,-.42),(1.5,-.42),(1.5,-.3),(-1.5,-.3)]),(150,70,58)); w=mixc((40,44,60),(255,214,130),lit)
    for a in(-1.15,-.35,.75): poly(im,r([(a,-.88),(a+.42,-.88),(a+.42,-.55),(a,-.55)]),w)
    poly(im,r([(.22,-.9),(.52,-.9),(.52,-.1),(.22,-.1)]),(110,90,84)); circ(im,x-.8*s,y,.13*s,(20,18,20)); circ(im,x+.9*s,y,.13*s,(20,18,20)); [glow(im,x+(a+.21)*s,y-.7*s,.22*s,(70,46,18),lit) for a in(-1.15,-.35,.75)]
def flames(im,x,y,w,h,t,a):
    r=np.random.RandomState(8); L=[]
    for i in range(64):
        u=r.rand(); L.append(((t*(.8+.7*r.rand())+r.rand())%1,x+(u-.5)*w+14*math.sin(t*5+i),.7+r.rand()*.7,(1-abs(2*u-1))*.6+.4,i))
    for p,X,k,q,i in sorted(L):
        Y=y-p*h*q; z=k*a*(1-p)**.8; b=62*z; hh=170*z*(.75+.25*math.sin(t*11+i)); lean=18*math.sin(t*6+i*1.7)
        cc=mixc((214,60,24),(255,214,96),min(1,p*1.0+.0)) if i%3 else mixc((255,190,70),(240,90,30),p)
        spoly(im,[(X-b*.55,Y+b*.3),(X-b*.6,Y-hh*.22),(X-b*.22+lean*.4,Y-hh*.6),(X+lean,Y-hh),(X+b*.3+lean*.3,Y-hh*.55),(X+b*.6,Y-hh*.18),(X+b*.5,Y+b*.3),(X,Y+b*.5)],cc)
def story(m,t,d):
    c=C(m); e=E(m)
    if t<c[2]-.3:
        im=np.full((H,W,3),(6,6,9),np.uint8); booth(im,.22,.7,t,turn=1); im=zoom(im,1.5+.1*t/c[2],640,520); T(im,'“I knew these people.”',W/2,140,CR,win(t,c[0]+.8,c[1]-.1),'cgi',110)
        a=win(t,c[1],c[2]-.3); T(im,'I',560,150,CR,min(a,up(t,c[1]+1,.4)),'cgi',130); T(im,'you',960,150,CR,min(a,up(t,c[1]+2.6,.4)),'cgi',130); lay(im,min(a,up(t,c[1]+1.5,.3)),lambda z:line(z,[(510,160),(610,140)],RED,7)); lay(im,min(a,up(t,c[1]+3.1,.3)),lambda z:line(z,[(860,162),(1060,142)],RED,7)); T(im,'they',1360,150,CR,min(a,up(t,c[1]+4.6,.4)),'cgi',130); return im,()
    L=e[2]-c[2]; j=ez((t-c[2]-L*.42)/3); fire=up(t,c[4]+.9,1.4)
    if t<c[3]-.2 or t>c[4]-.2:
        im=sky('dawn',H,'night',j if t<c[3] else 1); stars(im,.8*(j if t<c[3] else 1),t); hills(im,8,740,90,mixc((120,84,96),(20,22,40),j if t<c[3] else 1),0); box(im,0,735,W,H,mixc((150,110,90),(26,26,40),j if t<c[3] else 1)); trailer(im,960,840,270,1 if t<c[3] else .3)
        if t<c[3]: g=60+300*j; person(im,1500-g*.0,900,250,0,0,1 if j<.5 else -1,shade=.8-.3*j,arms=((.8*(1-j),.6),(.1,.3))); wpar(im,1500+90+g*.55,900,232,(236,130,130),shade=.9-.35*j,hair=BLOND)
        if t>c[4]-.2 and fire>0:
            flames(im,960,585,740,150,t,fire); [flames(im,960+(a+.21)*270,680,80,40,t+a,fire*.45) for a in(-1.15,-.35,.75)]; glow(im,960,560,380,(70,24,8),fire*(.9+.1*math.sin(t*14))); 
            if t>e[4]-2.2: person(im,1560,900,260,0,0,-1,shade=.35,arms=((.2,.3),(.1,.3)))
        return im,()
    im=mul(sky('night'),.7); box(im,0,850,W,H,(20,18,30)); x,y=960,560; limb(im,(x-20,40),(x,y),150,110,(200,150,124)); limb(im,(x,y),(x+10,y+190),110,92,(200,150,124)); poly(im,[(x-60,y+160),(x+60,y+150),(x+120,y+250),(x+290,y+286),(x+284,y+312),(x-64,y+312)],(200,150,124)); q=.35*math.sin(t*7)*math.exp(-((t-c[3])%1.6)*1.4); line(im,[(x-58,y+120),(x+62,y+110)],(120,40,34),12); bx,by=x+70,y+124; R=lambda a,b:(bx+a*math.cos(q)-b*math.sin(q),by+a*math.sin(q)+b*math.cos(q)); poly(im,[R(-14,0),R(14,0),R(24,56),R(38,72),R(-38,72),R(-24,56)],GOLD); circ(im,*R(0,80),9,(120,86,40)); glow(im,bx,by+40,200,(110,80,30),.8)
    for k in range(3): r=((t*140+k*90)%270); lay(im,.6*(1-r/270),lambda z:ell(z,bx,by+40,r+30,r+30,GOLD,2,0,-50,50))
    return im,()
def ran(m,t,d):
    c=C(m); k=up(t,c[1]-.3,1); u=cl(t/c[1]); sy=760-200*u; im=sky('night',H,'dawn',ez(u*1.3)); glow(im,1300,sy,520,(160,100,50),u); circ(im,1300,sy,90,mixc((180,70,60),(255,230,160),u)); hills(im,5,730,120,mixc((26,24,44),(120,80,92),u),t*60,mesa=True); box(im,0,725,W,H,mixc((20,18,34),(126,86,84),u)); shrubs(im,4,820,16,(50,30,42),t*330,s=1.1)
    if k<1:
        sl=1-up(t,c[1]-3.2,2.4)*.75; person(im,820,900,400,t*9.5 if sl>.5 else t*7,1*sl+.1,1,shade=.4,run=sl)
        q2(im,['“He ran until the sun came up','and he couldn’t run any further.”'],t,c[0]-.1,c[1]-.5,None,230,92)
    if k>0: z=desert('noon',t*26,y=700); person(z,860+(t-c[1])*7,860,260,t*4.6,.95,1,hat='cap',tie=(214,186,84)); T(z,'The beginning was the end.',W/2,210,(70,34,30),up(t,c[1]+5.5,.8),'cgi',100); im=cv2.addWeighted(im,1-k,z,k,0)
    return im,((0,) if t<c[1]-.4 else ())
def turn(m,t,d):
    c=C(m); e=E(m); im=np.full((H,W,3),(6,6,9),np.uint8); near=up(t,c[0]+2.4,1.4); off=up(t,c[1]+2.,.9); on=up(t,c[2]+.4,1.2); tr=t>c[2]-.6; booth(im,.2+.8*on,1-.9*off,t,turn=0 if tr else 1,she=False,lampface=on)
    if abs(t-(c[2]-.6))<.3: im[170:860,250:955]=mul(im[170:860,250:955],.2+.8*abs(t-c[2]+.6)/.3)
    X=1235-175*near; hd=seated(im,X,826,490,-1,coat=PINK,pants=(196,110,128),hair=BLOND,long=True,shade=max(.3,1.05-.8*off),skin=(236,184,150),skirt=True,bow=.1*near,chair=(120,80,84),phone=True)
    if near>.5: limb(im,(X-10,560),(972,500),26,16,sc(PINK,max(.3,1.05-.8*off))); circ(im,972,498,11,sc((236,184,150),max(.4,1.05-.7*off)))
    a=up(t,c[3]+3,.7); dash(im,(970,450),(728,436),(255,200,210),a,t,6); T(im,'she sees him',1315,250,(255,200,206),a,'cgi',84); b=up(t,e[3]-1.2,.6); dash(im,(722,416),(948,372),(255,226,150),b,t,6); dash(im,(948,372),(712,352),(255,226,150),b,t,6); T(im,'he sees himself',600,225,(80,34,24),b,'cgi',72); return im,()
def faces(m,t,d):
    c=C(m); im=mul(sky('ink'),1); s=300; x,y=960,390; k=.5+.5*math.sin(t*.55-1.2); glow(im,x,y,700,(110,64,60),.7); janeface(im,x,y,s,.95); 
    lay(im,.2+.55*k,lambda z:ell(z,x,y+.12*s,.66*s,.84*s,(166,116,88))); lay(im,.35*k,lambda z:spoly(z,[(x+p*s,y+q*s) for p,q in [(-.6,.3),(-.36,.42),(-.2,.44),(0,.4),(.2,.44),(.36,.42),(.6,.3),(.5,.68),(.26,.9),(0,.96),(-.26,.9),(-.5,.68)]],(96,70,60)))
    fline(im,x,y+16,s*.98,1-k*.85,sad=1,c=(130,64,70)); fline(im,x,y+16,s*1.02,.15+.85*k,man=True,sad=.8,c=(60,34,34))
    for i in(-1,1): lay(im,.10,lambda z:poly(z,[(x+i*330-40,0),(x+i*330+60,0),(x+i*330-220,H),(x+i*330-320,H)],(255,255,255)))
    return im,()
def voice(m,t,d):
    c=C(m); im=mul(sky('ink'),1.3); r=[(300,300),(560,330),(300,620),(560,650),(180,460),(690,490)]
    for i,(x,y) in enumerate(r): a=.35+.4*abs(math.sin(t*1.3+i)); lay(im,a*up(t,i*.35,.6),lambda z:profile(z,x,y,120,1,(120,104,110)))
    bob(im,1480,420,150,.95); 
    for k in range(5): pts=[(760+u*560,440+(k-2)*16+22*math.sin(u*18-t*7+k)*math.sin(u*3.14)) for u in np.linspace(0,1,60)]; lay(im,.6,lambda z:line(z,pts,(255,190,196),2))
    q2(im,['“Every man has your voice.”'],t,c[0]+4,d-.1,None,130,96); return im,()
def levinas(m,t,d):
    c=C(m); im=np.full((H,W,3),(8,7,10),np.uint8); a=up(t,.6,3); s=290; x,y=960,390; op=up(t,c[1]+4,2.5); glow(im,x+140,y-60,760,(150,96,74),a); z=im.copy(); ell(z,x,y+.1*s,.7*s,.9*s,(236,196,168)); fline(z,x,y+16,s,1,c=(110,60,60),blink=max(0,1-abs((t%4.1)-2.5)/.12),sad=.4); im=cv2.addWeighted(im,1-a,z,a,0)
    g=np.clip(np.linspace(-.6,1.5,W),0,1); im=(im*np.maximum(g,op*.8)[None,:,None]).astype(np.uint8)
    T(im,'let her be',W/2,800,CR,up(t,E(m)[1]-1.2,.8),'cgi',96); return im,()
# ---------------- against
def against(m,t,d):
    c=C(m); e=E(m); k=up(t,c[1]-.3,.5); im=desert('noon',t*6,y=700); X=960; [box(im,X+s*300-10,380,X+s*300+10,900,(80,74,70)) for s in(-1,1)]; box(im,X-520,170,X+520,470,(150,150,146)); [line(im,[(X-520,y),(X+520,y)],(118,118,116),8) for y in(240,400)]; [box(im,X+s*300-14,170,X+s*300+14,470,(104,102,100)) for s in(-1,1)]; T(im,'the other side',X,320,(60,54,54),up(t,c[0]+3.6,.7)*(1-k),'cgi',96)
    if k>0:
        z=desert('gold',0,y=690); person(z,960,900,430,0,0,1,hat='cap',tie=(214,186,84)); w=mul(sky('ink'),1.3); p=cv2.resize(z,(1240,698),interpolation=cv2.INTER_AREA); q=w; box(q,316,56,1604,802,(240,232,214)); q[80:778,340:1580]=p; T(q,'lifeless',1240,250,RED,up(t,c[1]+(e[1]-c[1])*.35,.4),'cgi',130); T(q,'too slow',640,240,RED,up(t,c[1]+(e[1]-c[1])*.6,.4),'cgi',100)
        v=up(t,c[1]+(e[1]-c[1])*.75,1.2); line(q,[(960+190*math.cos(u*6.6*v-1),560+270*math.sin(u*6.6*v-1)) for u in np.linspace(0,1,50)],RED,6) if v>0 else 0; T(q,'in love with its sadness?',960,745,RED,up(t,e[1]-1.6,.5),'cgi',64); im=cv2.addWeighted(im,1-k,q,k,0)
    return im,()
def head_(im,n,s,t): T(im,f'OBJECTION {n}',W/2,120,(255,120,100),up(t,.3,.5),'SemiBold',24,tr=8); T(im,s,W/2,190,CR,up(t,.6,.6),'cg',84)
def ob1(m,t,d):
    c=C(m); e=E(m); im=mul(sky('red'),.42); f=1-up(t,c[3]-.4,.5)
    if t<c[3]-.1:
        for i,(x,y) in enumerate([(960,560)]): lay(im,f,lambda z:(profile(z,640,540,170,1,(20,10,14)),profile(z,1290,560,150,1,(20,10,14),'w')))
        for i in range(7): X=1090+i*66; lay(im,f*up(t,c[1]+1+i*.12,.4),lambda z:box(z,X,330,X+9,790,(150,40,34)))
        q2(im,['“deadbeat alcoholic','kidnapper”'],t,c[2]+1.8,c[3]-.5,'NICKY SMITH, SPLICE TODAY',500,120)
    head_(im,'1','The violence',t) if t<c[3]-.1 else 0
    if t>c[3]-.4:
        a=up(t,c[3]-.3,.6); q=.16*math.sin((t-c[3])*1.1)*math.exp(-(t-c[3])*.12)
        def g(z):
            limb(z,(960,240),(960,800),16,22,GOLD); poly(z,[(840,820),(1080,820),(1040,790),(880,790)],GOLD); A=lambda s:(960+s*420*math.cos(q),250+s*420*math.sin(q)); line(z,[A(-1),A(1)],GOLD,12); circ(z,960,250,20,GOLD)
            for s in(-1,1): x,y=A(s); line(z,[(x,y),(x-130,y+280)],GOLD,3); line(z,[(x,y),(x+130,y+280)],GOLD,3); ell(z,x,y+284,150,34,GOLD,-1,0,0,180); ell(z,x,y+284,150,10,sc(GOLD,.7))
        lay(im,a,g); T(im,'a beautiful confession',540,640 if 0 else 700,CR,a,'cgi',62); T(im,'justice',1380,700,CR,a,'cgi',62)
    return im,()
def ob2(m,t,d):
    c=C(m); e=E(m); im=mul(sky('ink'),1.4); L=e[1]-c[1]; st=[c[1]+L*q for q in(.36,.5,.65)]; off=up(t,c[2]-.4,.8); 
    for i in range(3):
        x=330+i*630; a=up(t,st[i],.5)*(1-.75*off); 
        if a<=0: continue
        def f(z):
            box(z,x-230,290,x+230,800,[(236,226,204),(30,26,26),(200,224,228)][i]); box(z,x-206,314,x+206,(720 if i==0 else 776),[(170,150,130),(226,170,110),(176,104,104)][i]); y1=720 if i==0 else 776
            y=y1; h=370; wpar(z,x,y,h,[(150,120,110),(230,110,110),PINK][i],hair=(74,54,46) if i==0 else BLOND); 
            if i==1: [box(z,x-222,310+k*48,x-210,334+k*48,(220,200,170)) for k in range(10)]
            if i==2: line(z,[(x-206,430),(x-60,314)],(236,244,246),6)
        lay(im,a,f); T(im,['a photograph','a home movie','a booth'][i],x,842,CR,a,'cgi',44)
    head_(im,'2','Jane',t) if t<c[2] else 0
    if c[2]-.3<t<c[3]-.2: a=win(t,c[2]+2.6,c[3]-.2); T(im,'the mother',560,480,CR,min(a,up(t,e[2]-2.1,.4)),'cgi',120); T(im,'the whore',1360,480,CR,min(a,up(t,e[2]-1.1,.4)),'cgi',120); lay(im,a,lambda z:(rect(z,260,360,860,600,CR,4),rect(z,1060,360,1660,600,CR,4)))
    q2(im,['“a man insisting on a certain','image of a woman”'],t,c[3]+2.2,c[4]-.2,'WIM WENDERS',420,104)
    k=up(t,c[4]-.1,.6)
    if k>0:
        im=mul(im,1-.8*k); z=im; glow(z,960,480,560,(130,80,80),k); lay(z,k,lambda q:wpar(q,960,830,600,PINK,shade=.9,hair=BLOND))
        for i in range(11): X=560+i*80; b=ez((t-c[4]-.8-i*.08)/.5); box(z,X-6,110,X+6,110+730*b,(210,200,180)) if b>0 else 0
        b=up(t,c[4]+.6,.5); lay(z,b,lambda q:(box(q,540,96,1380,116,(210,200,180)),box(q,540,836,1380,856,(210,200,180))))
    return im,()
def ob3(m,t,d):
    c=C(m); im=mul(sky('night'),1.1); box(im,0,760,W,H,(26,26,44)); box(im,220,150,620,560,(30,54,96)); [circ(im,240+ (k*97)%360,170+(k*61)%370,2.4,CR) for k in range(22)]; circ(im,520,250,38,(236,232,214)); line(im,[(420,150),(420,560)],(20,22,38),9); poly(im,[(260,760),(620,760),(1000,980),(420,980)],(44,60,96))
    box(im,820,610,1420,700,(110,64,58)); poly(im,[(830,600),(1410,600),(1440,650),(800,650)],(190,60,54)); box(im,800,650,1440,740,(160,48,44)); poly(im,[(1230,560),(1400,560),(1420,606),(1220,606)],(226,220,206)); box(im,1430,470,1450,800,(90,60,50)); box(im,792,560,810,800,(90,60,50)); 
    # toy rocket + door light
    poly(im,[(700,760),(700,700),(716,664),(732,700),(732,760)],(214,206,190)); poly(im,[(690,764),(700,730),(700,764)],RED); poly(im,[(742,764),(732,730),(732,764)],RED); g=up(t,c[1]+2.6,1.6); box(im,1600,200,1840,790,mixc((22,24,40),(236,180,110),g)); glow(im,1720,480,560,(120,76,30),g); poly(im,[(1600,790),(1840,790),(1700,1000),(1250,1000)],mixc((26,26,44),(120,86,70),g*.8)); lay(im,g,lambda z:(backfig(z,1682,794,430,coat=(70,86,110),shade=.5),backfig(z,1772,794,400,coat=(150,110,90),hair=(100,70,46),long=True,shade=.5)))
    head_(im,'3','Anne and Walt',t) if t<c[2] else 0; return im,()
def fairy(m,t,d):
    c=C(m); e=E(m); k=up(t,c[2]-.4,1.2); im=sky('noon'); city(im,5,620,460,(110,120,140),lit=(220,236,240),n=60); box(im,0,620,W,H,(120,116,122)); box(im,120,420,560,700,(214,206,190)); T(im,'BANK',340,470,(80,60,60),1,'SemiBold',44,tr=10); [box(im,150+i*100,520,190+i*100,700,(150,146,140)) for i in range(4)]
    CO=[(120,126,140),(150,150,156),(96,104,120),(170,166,160)]; L=e[1]-c[1]; tx0=c[1]+L*.62
    for r_ in range(3):
        for i in range(8): x=(i*300+r_*130+t*(120+30*r_))%2400-200; car(im,x,730+r_*84,84+r_*14,CO[(i+r_)%4],1,0)
    if t>tx0-.5: car(im,-160+(t-tx0+.5)*330,860,118,RED,1,.3)
    person(im,250,1000,300,0,0,1,hat='cap',coat=RED,arms=((1.0,1.9),(.1,.2))); person(im,390,1000,190,0,0,1,coat=RED,kid=True,pants=(70,92,140),arms=((1.2,1.7),(.1,.2)))
    if k>0:
        z=sky('blue'); stars(z,.9,t); circ(z,1460,220,90,(250,240,206)); glow(z,1460,220,420,(100,100,90),1); hills(z,5,800,120,(24,34,72),0); 
        for i,(x,h) in enumerate([(820,330),(900,430),(990,520),(1080,400),(1160,300)]): box(z,x-34,800-h,x+34,840,(34,48,96)); poly(z,[(x-42,800-h),(x,700-h),(x+42,800-h)],(150,50,60)); box(z,x-8,830-h,x+8,860-h,(255,220,140))
        poly(z,[(940,830),(1040,830),(1700,H),(500,H)],(30,32,56)); [poly(z,[(988-q*4,840+q*q*3),(992+q*4,840+q*q*3),(993+q*5,850+q*q*3.6),(987-q*5,850+q*q*3.6)],(230,190,100)) for q in range(1,9)]; car(z,1010,980,90,RED,1,1); T(z,'Once upon a time …',W/2 -300,170,CR,up(t,c[2]+3,.8),'cgi',100); im=cv2.addWeighted(im,1-k,z,k,0)
    head_(im,'4','The story itself',t) if t<c[1]-.2 else 0; return im,()
def ob4(m,t,d):
    c=C(m); e=E(m); im=desert('dusk',t*8,y=760); k=up(t,c[1]+2.6,1.4); X=960; [box(im,X+s*430-10,300,X+s*430+10,920,(40,24,40)) for s in(-1,1)]; box(im,X-600,250,X+600,740,(30,22,40)); z=np.zeros_like(im); z[:]=sky('blue'); z[250:740,360:1560]=desert('noon',0,y=600)[250:740,360:1560]; 
    q=z.copy(); paris(q,360,1560); 
    p=im[256:734,366:1554]; b=cv2.addWeighted(z,1-k,q,k,0); p[:]=b[256:734,366:1554]; 
    if k<1: lay(im,1-k,lambda w:(box(w,1240,360,1500,470,(150,34,40)),box(w,1360,470,1380,734,(60,40,50)))); T(im,'MOTEL',1370,415,(255,220,190),1-k,'Bold',58)
    rect(im,360,250,1560,740,CR,6); [glow(im,x,270,44,(70,56,34),1) for x in(420,600,780,1140,1320,1500)]; [(box(im,x-14,226,x+14,242,CR)) for x in(420,600,780,1140,1320,1500)]; head_(im,'5','America',t); return im,()
def answer(m,t,d):
    c=C(m); im=desert('gold',t*5,y=700); glow(im,1300,600,300,(50,26,10),.6); person(im,700+t*3,880,300,t*4.4,.95,1,hat='cap',shade=.6); im=mul(im,.85); r=np.random.RandomState(12); g=up(t,c[0]+1.8,3); gl=.6+.4*up(t,c[0]+5,2)
    B=[[(1180,0)],[(1180,330)],[(1180,330)],[(900,560)],[(1420,520)]]; D=[(0,1),(-.8,.7),(.8,.6),(-.3,1),(.5,1)]; N=[7,8,8,10,10]
    P_=[]
    for b,dv,n in zip(B,D,N):
        pts=list(b); 
        for i in range(n): pts.append((pts[-1][0]+dv[0]*60+r.randint(-34,34),pts[-1][1]+dv[1]*52+r.randint(-14,14)))
        P_.append(pts)
    for i,pts in enumerate(P_):
        v=cl(g*2.4-i*.3); n=int(len(pts)*v)
        if n>1: 
            for p in pts[:n:2]: glow(im,*p,26,(46,30,12),gl*.6)
            line(im,pts[:n],(255,214,120),6); line(im,pts[:n],(255,248,220),2)
    a=up(t,c[2]+3,.8); T(im,'Even the faults',560,200,CR,a,'cgi',100); T(im,'make us think.',560,310,CR,a,'cgi',100); return im,()
# ---------------- ending
def facade(im,t,lit=1.,x0=760,emb=1.,room=(4,3)):
    box(im,x0,0,W,900,(24,40,52)); r=np.random.RandomState(6)
    for i in range(7):
        for j in range(6):
            X,Y=x0+40+i*165,30+j*146; on=(i,j)==room; cc=(255,204,130) if on else mixc((16,28,40),(80,110,110),.5*(r.rand()<.18)); box(im,X,Y,X+130,Y+104,cc)
            if on: glow(im,X+65,Y+52,300,(60,38,16),lit); wpar(im,X+58,Y+104,92,(30,60,50),shade=.7,hair=BLOND); backfig(im,X+74,Y+104,62,coat=RED,kid=True,shade=.8)
def hotel(m,t,d):
    c=C(m); e=E(m); im=mul(sky('blue'),.9); box(im,0,0,W,H,(58,44,56)); box(im,260,110,1660,700,(10,20,50)); z=sky('blue'); city(z,9,720,430,(20,28,60),grn=.7); im[110:700,260:1660]=z[110:700,260:1660]; [box(im,x-5,110,x+5,700,(40,30,42)) for x in(260,726,1193,1660)]; box(im,0,840,W,H,(84,56,60)); glow(im,300,700,460,(120,76,40),.7)
    L=e[0]-c[0]; op=up(t,e[0]-.5,.7); g=up(t,c[1]+(e[1]-c[1])*.42,2.2); box(im,1700,180,1860,840,(236,190,130) if op>0 else (46,34,44)); glow(im,1780,500,420,(130,90,40),op); 
    jx=1700-(1700-1130)*up(t,e[0]+.4,3.4)-90*g; bx=700+235*g; 
    if op>0: 
        w=0<(t-e[0]-.4)<3.4
        if g<.97: person(im,jx,900,520,t*4.6,1 if w else .0,-1,coat=(40,84,66),pants=(36,76,60),hair=BLOND,long=True,skin=(236,184,150),arms=None if w else ((.9*g,.6),(.8*g,.6)))
    if g<.97: person(im,bx,900,320,t*5,1 if .05<g<.9 else 0,1,coat=RED,pants=(70,92,140),kid=True,hair=(170,124,76),arms=None if .05<g<.9 else ((.1,.2),(.1,.2)))
    else:
        sw=6*math.sin(t*1.1); x=990+sw; [limb(im,(x+q*50,640),(x+q*92,742),40,28,(70,92,140)) for q in(-1,1)]; [limb(im,(x+q*92,742),(x+q*100,776),26,24,(40,30,28)) for q in(-1,1)]
        backfig(im,x-36,560,20,legs=False) if 0 else 0; ell(im,x+44,400,34,40,(170,124,76)); wpar(im,x,900,520,(40,84,66),hair=BLOND); [limb(im,(x+q*62,452),(x-q*10,474+14*q),30,24,RED) for q in(-1,1)]; [circ(im,x-q*16,475+14*q,13,(196,142,104)) for q in(-1,1)]
    return im,()
def roof(m,t,d):
    c=C(m); im=sky('green'); im=mul(im,.9); facade(im,t); box(im,0,900,W,H,(26,84,62)); poly(im,[(0,900),(W,900),(W,H),(0,H)],(28,92,68)); [poly(im,[(120+i*330,900),(136+i*330,900),(60+i*400,H),(30+i*400,H)],(150,220,180)) for i in range(6)]; box(im,90,300,106,900,(40,70,60)); box(im,60,280,260,300,(214,255,230)); glow(im,170,310,620,(50,150,100),1+.06*math.sin(t*31)); X=430; car(im,240,985,140,(120,60,56),1,0); hx,hy,u=backfig(im,X+130,1010,430,hat='fedora',shade=.5,coat=(90,60,60)); a=up(t,2.6,1); dash(im,(X+170,hy-10),(1440,530),(255,226,150),a*.8,t,3); return im,()
def tape(m,t,d):
    c=C(m); e=E(m); im=mul(sky('dawn'),.55); k=up(t,c[1]-.3,.6); x,y=960,430; an=t*2
    def f(z):
        box(z,x-330,y-200,x+330,y+200,(34,30,34)); box(z,x-300,y-170,x+300,y+70,(236,222,190)); box(z,x-300,y-60,x+300,y-30,RED); box(z,x-190,y-20,x+190,y+60,(50,44,50)); poly(z,[(x-200,y+200),(x-170,y+110),(x+170,y+110),(x+200,y+200)],(56,50,54))
        for s in(-1,1): circ(z,x+s*120,y+20,34,(230,226,214)); [box(z,x+s*120+22*math.cos(an+q)-5,y+20+22*math.sin(an+q)-5,x+s*120+22*math.cos(an+q)+5,y+20+22*math.sin(an+q)+5,(50,44,50)) for q in np.arange(6)*1.047]
        T(z,'for Hunter',x,y-112,(60,50,80),1,'cgi',60)
    lay(im,1-.8*k,f); q2(im,['“I was hoping to show you','that I was your father.','You showed me I was.”'],t,c[1]-.1,d-.2,None,400,108); return im,(1,)
def fox(m,t,d):
    c=C(m); e=E(m); im=np.zeros((H,W,3),np.uint8); im[:600]=grad(PAL['night'],600); im[600:]=(10,10,20); city(im,33,600,110,(12,18,36),la=.9,grn=.3); road(im,t*2,600,1.9,(20,20,30),(170,140,80),edge=(80,84,100)); 
    for k in range(4): z=((k/4+t*.22)%1)**2; [(circ(im,960-300*z-30+s*50*z,600+440*z,2+16*z,(255,246,220)),glow(im,960-300*z-30+s*50*z,600+440*z,12+44*z,(80,74,60),.7)) for s in(-1,1)]
    s=150; X,Y=1070+10*math.sin(t*.4),880; box(im,X-s,Y-s*.52,X+s,Y,(70,34,34)); poly(im,[(X-s*.82,Y-s*.5),(X-s*.62,Y-s*.98),(X+s*.62,Y-s*.98),(X+s*.82,Y-s*.5)],(54,28,30)); poly(im,[(X-s*.68,Y-s*.54),(X-s*.54,Y-s*.9),(X+s*.54,Y-s*.9),(X+s*.68,Y-s*.54)],(20,24,36)); ell(im,X-52,Y-s*.66,20,26,(8,8,12)); [(box(im,X+z*s*.8-18,Y-s*.36,X+z*s*.8+18,Y-s*.2,(255,54,40)),glow(im,X+z*s*.8,Y-s*.28,52,(96,14,10),1)) for z in(-1,1)]
    k=win(t,c[1]-.2,c[3]+0,.6)
    if k>0:
        im=mul(im,1-.6*k)
        def f(z): box(z,560,130,1360,620,(236,226,204)); box(z,580,150,1340,600,(20,28,48)); profile(z,960,370,170,-1,(190,140,110)); poly(z,[(800,300),(812,236),(900,186),(1030,180),(1110,240),(1124,300)],RED); u=(t*.5)%1; ell(z,864,352,13,5,(30,20,24)); ell(z,862-6*u,366+u*90,8,12,(200,230,250)); ell(z,862-6*((u+.5)%1),366+((u+.5)%1)*90,7,10,(200,230,250))
        lay(im,k*up(t,c[1]+1.6,.5),f); x=up(t,c[2]+.1,.4); lay(im,min(k,x),lambda z:(line(z,[(580,150),(580+760*x,150+450*x)],RED,14),line(z,[(1340,150),(1340-760*x,150+450*x)],RED,14)))
    T(im,'we have to decide',W/2,300,CR,up(t,e[3]-1.5,.7),'cgi',110); return im,()
def decide(m,t,d):
    c=C(m); e=E(m); im=np.full((H,W,3),(40,30,42),np.uint8); box(im,860,0,1060,H,(58,54,62)); y=(t*160)%120; [box(im,955,k*120+y-120,965,k*120+y-60,(226,186,100)) for k in range(11)]; box(im,866,0,870,H,(190,184,176)); box(im,1050,0,1054,H,(190,184,176)); im[:, :860]=cv2.add(im[:, :860],np.full_like(im[:, :860],(16,8,4)))
    X,Y=1010,640; a=up(t,c[0]+.4,.6); lay(im,a,lambda z:_ds(z,[(X-14,Y-90-i*12) for i in range(50)],(120,200,250),t)); b=up(t,c[0]+2.6,.6); lay(im,b,lambda z:_ds(z,[(X+14,Y-90-i*12) for i in range(50)],(255,120,90),t)); T(im,'a sacrifice?',540,330,(160,214,250),a,'cgi',100); T(im,'running away?',1420,330,(255,150,120),b,'cgi',100)
    g=up(t,c[1]+2.6,.8); lay(im,g,lambda z:_ds(z,[(X-45+45*math.cos(u),Y-90-120*math.sin(u)) for u in np.linspace(0,math.pi,24)]+[(X-90,Y-90+i*14) for i in range(1,36)],(250,244,226),t))
    box(im,X-34,Y-70,X+34,Y+70,(176,60,52)); box(im,X-28,Y-34,X+28,Y-8,(30,34,48)); box(im,X-28,Y+34,X+28,Y+50,(30,34,48)); poly(im,[(X-30,Y-72),(X+30,Y-72),(X+110,Y-330),(X-110,Y-330)],(84,78,76)) if 0 else 0; glow(im,X,Y-190,110,(66,60,42),1); [glow(im,X+s*26,Y+80,30,(130,20,14),1) for s in(-1,1)]
    k=win(t,c[1]-.2,c[2]-.2); im=mul(im,1-.55*k); q2(im,['“I should have','turned around.”'],t,c[1]+3,c[2]-.2,'HARRY DEAN STANTON TO WIM WENDERS',400,130); return im,()
def _ds(im,pts,c,t):
    o=int(t*12)%4
    for i in range(len(pts)-1):
        if (i+4-o)%4<2: line(im,[pts[i],pts[i+1]],c,7)
def comma2(m,t,d):
    c=C(m); im=desert('blue',t*5,y=720); stars(im,.7,t); e=E(m); near=up(t,c[1]+(e[1]-c[1])*.55,1.4)*(1-up(t,c[2]+1.4,3)); g=430-250*near+0*t; person(im,960-g,900,480,0,0,1,hat='cap',shade=.6,arms=((.1+1.1*near,.1),(.1,.2))); person(im,960+g,900,440,0,0,-1,long=True,coat=PINK,pants=(190,110,126),hair=BLOND,skin=(236,184,150),shade=.75,arms=((.1,.1),(.1,.2))); k=1-.45*near; comma(im,960,300+100*0,150*k*up(t,c[0]+.5,.8)*(1+.03*math.sin(t*2)),mixc(CR,RED,near) if near>.02 else RED if t<c[1] else CR); return im,()
def home(m,t,d):
    c=C(m); e=E(m)
    if t<c[3]-.4:
        im=mul(desert('dawn',t*6),.55); page(im,t-.2,c[3]-.4,'HOMEWORK',[],1.3,430); L=lambda s,y,a:T(im,s,W/2+40,y,(44,40,52),up(t,a,.6)*(1-up(t,c[3]-.8,.3)),'cgi',60); L('When does he look?',290,c[1]+3); L('When does he turn away?',370,c[1]+4.8); L('Who do I believe I know?',490,c[2]+.6); L('What is the image?',570,c[2]+3.4); L('Who is behind the glass?',650,c[2]+5.4); return im,()
    im=np.zeros((H,W,3),np.uint8); im[:560]=grad(PAL['blue'],560); im[560:]=(14,18,38); hills(im,5,562,90,(30,36,70),t*4,mesa=True); road(im,t*2,560,1.8,(20,22,38),(210,170,96),edge=(110,116,140)); 
    poly(im,[(0,0),(W,0),(W,60),(0,60)],(8,8,12)); poly(im,[(0,760),(500,720),(1420,720),(W,760),(W,H),(0,H)],(10,10,15)); rx,ry=960,1010; circ(im,rx,ry,330,(24,22,28),34); limb(im,(rx-310,ry-60),(rx+310,ry-60),40,40,(24,22,28)); circ(im,rx,ry-30,70,(30,28,34)); [limb(im,(rx+s*250,ry-216),(rx+s*330,ry+40),70,90,(150,106,80)) for s in(-1,1)]; box(im,700,30,1220,170,(16,16,22)); z=sky('dusk'); im[44:156,716:1204]=z[700:812,716:1204]; circ(im,960,110,34,(255,190,110))
    a=up(t,c[3]+3,.6); T(im,'turn around',470,380,(255,170,140),a,'cgi',100); T(im,'drive on',1470,380,(170,214,250),up(t,e[3]-1.,.6),'cgi',100); return im,()
SRC=['Sources: Wim Wenders at the Harvard Film Archive and the Lumière Festival','American Cinematographer, February 1985 · Criterion · Cinephilia & Beyond · Deep Focus Review (B. Eggert)','Splice Today (N. Smith) · Metrograph · Roger Ebert · Uncut','All pictures and music were made for this course. No image or sound is taken from the film.']
def end(m,t,d):
    im=desert('dusk',300+t*8,y=800); im=mul(im,.9); a=1-up(t,d-1.6,1.4); T(im,'HOW TO SEE',W/2,170,CR,up(t,.4,1),'Regular',28,tr=14); T(im,'Paris',800,340,CR,up(t,.8,1),'cg',190,'rm'); T(im,'Texas',920,340,CR,up(t,.8,1),'cg',190,'lm'); lay(im,up(t,.8,1),lambda z:comma(z,846,392,36,RED)); T(im,'A film course by Reeraa',W/2,500,CR,up(t,2.4,1),'cgi',64)
    for i,s in enumerate(SRC): T(im,s,W/2,892+i*40,(250,238,226),up(t,3.6,1),'Regular',26)
    x=1180+t*46; h=150-t*3; person(im,x,835,h,t*4.8,1,1,hat='cap',shade=.4); return mul(im,a),()
S2=dict(muller=muller,postcard=postcard,door=door,la=la,between=between,bridge=bridge,time=time_,red=red,thread=thread,green=green,blue=blue,string=string,cooder=cooder,eflat=eflat,mixteca=mixteca,nomusic=nomusic,stanton=stanton,little=little,shoes=shoes,dress=dress,walk=walk,hunter=hunter,super8=super8,kinski=kinski,recap=recap,club=club,glass=glass,cinema=cinema,visit1=visit1,visit2=visit2,story=story,ran=ran,turn=turn,faces=faces,voice=voice,levinas=levinas,against=against,ob1=ob1,ob2=ob2,ob3=ob3,fairy=fairy,ob4=ob4,answer=answer,hotel=hotel,roof=roof,tape=tape,fox=fox,decide=decide,comma2=comma2,home=home,end=end)
