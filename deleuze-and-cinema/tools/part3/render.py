import sys; sys.path.insert(0,'/tmp/dc3')
import lib; from lib import *
from lib import _c
def st(m,i): return m['caps'][i][0]
def en(m,i): return m['caps'][i][1]
def sm(pts,n=10,closed=False):
    P_=[np.array(p,float) for p in pts]; N=len(P_); out=[]
    for i in range(N if closed else N-1):
        g=lambda j: P_[j%N] if closed else P_[max(0,min(N-1,j))]
        a,b,c,d=g(i-1),g(i),g(i+1),g(i+2)
        for u in np.linspace(0,1,n,endpoint=False): out.append(tuple(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u**3)))
    return out if closed else out+[tuple(P_[-1])]
HAIR=[(-.60,.30),(-.70,-.05),(-.72,-.45),(-.58,-.86),(-.28,-1.10),(.06,-1.14),(.40,-1.04),(.64,-.76),(.73,-.38),(.70,.0),(.60,.32)]
def face(im,cx,cy,s,a,open_=1.,gx=0.,gy=0.,smile=0.,brow=0.,part=0.,tear=0.,c=WH,sx=1.,only=None,w=2,fill=True,half=0,turn=0.,hair=True):
    """line face; units: chin at y=1. half: -1 left, 1 right. only: set of parts"""
    if a<=.01: return
    def Q(p): return [(cx+sx*s*(x+turn*(1-x*x*1.6)*(.12 if abs(x)<.62 else .02)),cy+s*y) for x,y in p]
    cc=col(c,a); on=lambda n: only is None or n in only
    if fill and on('skin'): 
        G=np.zeros_like(im); glow(cx,cy+.05*s,max(20,round(s*.95/8)*8),(64,55,41),a,G,sy=1.25); im[:]=cv2.add(im,G)
    if on('hair') and hair: line(im,Q(sm(HAIR)),cc,w); line(im,Q(sm([(.06,-1.12),(-.10,-.86),(-.38,-.62),(-.57,-.30)])),cc,w); line(im,Q(sm([(.06,-1.12),(.26,-.84),(.46,-.60),(.57,-.28)])),cc,w)
    if on('jaw'): line(im,Q(sm([(-.57,-.34),(-.585,-.02),(-.54,.34),(-.40,.70),(-.17,.95),(0,1.0),(.17,.95),(.40,.70),(.54,.34),(.585,-.02),(.57,-.34)])),cc,w)
    for sg in (-1,1):
        if half and sg!=half: continue
        ex=.265*sg; hh=.075*open_
        up_=[(ex-.15,.0+.012*sg*-1),(ex-.08,-hh*.85),(ex,-hh*1.1),(ex+.08,-hh*.85),(ex+.15,.012*sg)]; lo=[(ex-.15,.012*-sg),(ex-.07,.035+hh*.35),(ex+.01,.045+hh*.4),(ex+.09,.03+hh*.3),(ex+.15,.012*sg)]
        if on('eyes'):
            if open_>.12:
                ix,iy=ex+gx*.055,-.005+gy*.03; r=.062
                M_=np.zeros((H,W),np.uint8); poly(M_,Q(sm(up_,6)+sm(lo,6)[::-1]),255); J=im.copy(); X,Y=Q([(ix,iy)])[0]; circ(J,X,Y,r*s,col(TEAL,a*.8),-1); circ(J,X,Y,r*s,cc,max(1,w-1)); circ(J,X,Y,r*s*.45,(6,6,6),-1); circ(J,X+r*s*.3*sx,Y-r*s*.35,r*s*.16,col((255,250,240),a),-1)
                x0,x1=int(max(0,X-.3*s)),int(min(W,X+.3*s)); y0,y1=int(max(0,Y-.25*s)),int(min(H,Y+.25*s))
                if x1>x0 and y1>y0: R_=im[y0:y1,x0:x1]; mk=M_[y0:y1,x0:x1]>127; R_[mk]=J[y0:y1,x0:x1][mk]
                line(im,Q(sm(up_)),cc,w+1)
            line(im,Q(sm(lo)),cc,w if open_<=.12 else max(1,w-1))
            if open_>.12: line(im,Q(sm([(ex-.13,-hh-.03),(ex,-hh*1.1-.052),(ex+.13,-hh-.03)])),col(c,a*.55),1)
        if on('brow'): b=brow*.05; line(im,Q(sm([(ex-.17*sg,-.215-b*1.4),(ex,-.262+b*.2),(ex+.19*sg,-.20+b*.6)])),cc,w+1)
    if on('nose'): line(im,Q(sm([(.075,-.10),(.055,.10),(.085,.27),(.045,.325),(-.02,.335),(-.065,.315)])),cc,w)
    if on('mouth'):
        k=smile*.05; d=part*.05; y=.565; L_=[(-.19,y-k),(-.09,y-.012+k*.4),(0,y+.004+k*.6),(.09,y-.012+k*.4),(.19,y-k)]
        line(im,Q(sm(L_)),cc,w); line(im,Q(sm([(-.19,y-k),(-.07,y-.05-d*.4),(0,y-.034-d*.4),(.07,y-.05-d*.4),(.19,y-k)])),col(c,a*.75),max(1,w-1)); line(im,Q(sm([(-.16,y-k+.004),(-.07,y+.062+d+k*.5),(.07,y+.062+d+k*.5),(.16,y-k+.004)])),col(c,a*.75),max(1,w-1))
    if tear>0 and on('tear'):
        p=sm([(.30,.075),(.335,.22),(.335,.40),(.29,.62),(.20,.82)],16); n=max(1,int(len(p)*tear)); line(im,Q(p[:n]),col((180,205,212),a*.55),1); X,Y=Q([p[n-1]])[0]; circ(im,X,Y,.018*s,col((225,238,240),a),-1)
def blink(t,per=4.7,o=0.): 
    u=(t+o)%per; return 1-ez(u/.10)*(1-ez((u-.10)/.16)) if u<.3 else 1.
def clockf(im,x,y,R,t,a,sec=True):
    circ(im,x,y,R,col(WH,a),3); circ(im,x,y,R*1.05,col(DIM,a),1)
    for k in range(60):
        th=k*math.pi/30; r0=R*(.86 if k%5==0 else .93); line(im,[(x+r0*math.sin(th),y-r0*math.cos(th)),(x+R*.965*math.sin(th),y-R*.965*math.cos(th))],col(WH if k%5==0 else DIM,a),3 if k%5==0 else 1)
    tt=t+38; m_=(8+tt/60)*math.pi/30; h_=(22+8/60)*math.pi/6
    for th,l,w in ((h_,.5,6),(m_,.76,4)): line(im,[(x-R*.08*math.sin(th),y+R*.08*math.cos(th)),(x+R*l*math.sin(th),y-R*l*math.cos(th))],col(WH,a),w)
    if sec: s=math.floor(tt)+ez((tt%1)/.16); th=s*math.pi/30; line(im,[(x-R*.16*math.sin(th),y+R*.16*math.cos(th)),(x+R*.86*math.sin(th),y-R*.86*math.cos(th))],col(GOLD,a),2)
    circ(im,x,y,9,col(GOLD,a),-1)
def clock(m,t,d):
    im=base(); a=up(t,.1,1)*(1-up(t,d-.8,.8)); z=ez((t-st(m,2))/5.5); R=210+140*z; y=430+10*z; f=up(t,st(m,2)+1.6,2.8)
    glow(960,y,round(300),(70,56,34),a*f,im,sy=1); clockf(im,960,y,R,t,a*(1-.62*f)); face(im,960,y+20,R*.72,a*f,open_=blink(t,4.1,1.),gx=.25*math.sin(t*.5),hair=False,only={'eyes','brow','nose','mouth'},w=3); caps(im,m,t); return im
def title(m,t,d):
    im=base(); a=min(up(t,.3,1.4),1-up(t,d-1.1,1)); glow(W/2,470,300,(74,62,38),a*(1+.05*math.sin(t*1.1)),im); w=560*up(t,.4,2.6); line(im,[(W/2-w,610),(W/2+w,610)],col(GOLD,a),1)
    T(im,'Deleuze and Cinema',W/2,500,WH,min(up(t,.6,1.6),a),'serif',136); T(im,'PART THREE',W/2,668,GOLD,min(up(t,1.8,1.2),a),'Light',26,tr=12); T(im,'The face',W/2,736,WH,min(up(t,2.4,1.2),a),'Light',42); return im
def recall(m,t,d):
    im=base(); a=up(t,.3,1)*(1-up(t,d-.9,.9)); z=ez((t-st(m,3)-.1)/3.6); R=110+170*z
    u=cl((t-st(m,1)-.1)/1.6); q=1-up(t,st(m,3),1.4)
    if u>0: line(im,[(200,430),(200+640*u,430)],col(TEAL,a*q),3); circ(im,200+640*u,430,9,col(TEAL,a*q),-1)
    glow(960,430,90,(224,174,92),a*up(t,st(m,1)+1.6,1.4)*(1-z)*(.8+.2*math.sin(t*2)),im); circ(im,960,430,R,col(WH,a*(1-z)),2); face(im,960,430,300*z+60,a*z,open_=blink(t),w=2,gx=-.2); caps(im,m,t); return im
def q1(m,t,d):
    def g(im,t,e): face(im,960,470,620,.17*up(t,.1,1.5)*e,open_=blink(t),fill=False,w=2)
    return quote(m,t,d,0,['“The affection-image is the close-up,','and the close-up is the face.”'],'GILLES DELEUZE  ·  LECTURE ON CINEMA, 26 JANUARY 1982',g)
def windowf(im,x,y,s,a,t):
    rect(im,x-s*.6,y-s*.8,x+s*.6,y+s*.8,col(WH,a),2); line(im,[(x,y-s*.8),(x,y+s*.8)],col(WH,a),1); line(im,[(x-s*.6,y),(x+s*.6,y)],col(WH,a),1); w=math.sin(t*.9)
    for sg in(-1,1):
        for k in range(4): X=x+sg*s*(.56-k*.09); line(im,sm([(X,y-s*.78),(X-sg*s*(.03+.05*w),y),(X+sg*s*.04*w,y+s*.78)],8),col(GOLD,a*.7),1)
def lakef(im,x,y,s,a,t):
    cv2.ellipse(im,P(x,y),(int(s*1.05*16),int(s*.62*16)),0,0,360,col(WH,a),2,cv2.LINE_AA,4)
    for k in range(7):
        v=(k-3)/3.6; L=s*.9*math.sqrt(max(0,1-v*v)); Y=y+v*s*.55; line(im,[(x+u*L,Y+4*math.sin(u*9+t*1.4+k)) for u in np.linspace(-.9,.9,36)],col(TEAL,a*.8),2)
def what(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; e=1-up(t,d-.8,.8)
    a=up(t,.3,1)*e*(1-up(t,c[1]-.2,1.)); 
    if a>0: T(im,'?',W/2,430,WH,a,'serif',260)
    A=up(t,c[2]-.2,1.4)*e; mv=up(t,c[4]-.4,1.6); cx=960-600*mv; R=250-40*mv
    if A>0:
        if t<c[4]: cv2.ellipse(im,P(cx,430),(int(R*.78*16),int(R*16)),0,0,360,col(WH,A*(1-mv)),2,cv2.LINE_AA,4); glow(cx,430,170,(74,62,42),A*(1-mv),im,sy=1.2)
        q=up(t,c[3]-.1,1.)*A*(1-mv)
        for k,(x,y,l) in enumerate([(-70,-60,40),(70,-60,40),(0,20,18),(-34,110,40),(34,110,40)]):
            if q>0: line(im,[(cx+x+l*u,430+y+(7*math.sin(t*3.1+k*1.7+u*3))) for u in np.linspace(-1,1,14)],col(GOLD,q),3)
        T(im,'a still surface',560,430,WH,min(up(t,c[2],1),1-mv)*e,'serif',44,an='rm'); T(im,'small movements',1360,430,GOLD,min(up(t,c[3],1),1-mv)*e,'serif',44,an='lm')
    if mv>0: B=mv*e; clockf(im,430,410,190,t,B); windowf(im,960,410,235,min(B,up(t,c[4]+1.4,1.2)),t); lakef(im,1490,410,215,min(B,up(t,c[4]+2.6,1.2)),t)
    caps(im,m,t); return im
def man(im,x,y,h,t,a,c,run=1.,load=False):
    f=6*run; L=lambda p,w: line(im,p,c,w); hip=(x,y-h*.48); sh=(x+h*.05*run,y-h*.80); circ(im,x+h*.08*run,y-h*.92,h*.075,c,-1); L([hip,sh],int(h*.07))
    for o in (0,math.pi):
        s=math.sin(t*f+o); k=(hip[0]+h*.20*s+h*.05,y-h*.26); ft=(k[0]-h*.04-h*.14*max(0,-math.cos(t*f+o)),y-h*.02-h*.10*max(0,-math.cos(t*f+o))); L([hip,k],int(h*.05)); L([k,ft],int(h*.045))
        if load: L([(sh[0],sh[1]+h*.05),(x+h*.26,y-h*.58)],int(h*.035))
        else: el=(sh[0]-h*.15*s,y-h*.62); L([(sh[0],sh[1]+h*.03),el],int(h*.035)); L([el,(el[0]+h*.12,y-h*.60-h*.06*s)],int(h*.03))
    if load: rect(im,x+h*.2,y-h*.68,x+h*.42,y-h*.46,c,3)
def body(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; e=1-up(t,d-.9,.9); a=up(t,.2,.8)*(1-up(t,c[1]-.5,.7))
    if a>0:
        line(im,[(160,700),(1760,700)],col(DIM,a),1)
        for i,(x,v,r,l) in enumerate([(380,40,.55,False),(960,34,.5,True),(1480,60,1.35,False)]):
            b=up(t,c[0]+[1.6,2.4,3.2][i]*.7,.5)*a
            if b>0: man(im,x+v*(t-2)*.9,700,360,t,b,col([TEAL,WH,GOLD][i],b),r,l)
    f=up(t,c[1]-.1,1.4)*e; tr=up(t,c[2]+2.6,1.6); j=1+0*tr
    if f>0:
        for k in range(16):
            u=((t*.22+k/16)%1); b=up(t,c[2]-.2,1.4)*math.sin(u*math.pi)*f; X=960+(k-7.5)*88*(1-u*.72); circ(im,X,800-300*u,4,col(GOLD,b),-1) if b>.08 else 0
        dx=2.2*math.sin(t*23)*tr*.5; face(im,960+dx,410,300,f,open_=blink(t)*(1-.2*tr),brow=.9*tr,part=.5*tr*(1+.5*math.sin(t*6)),gx=.1*math.sin(t*.8),smile=-.35*tr)
    caps(im,m,t); return im
def poles(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; e=1-up(t,d-1,1); q=up(t,c[2]-.7,1.4); a=up(t,.3,1)*e
    A=min(up(t,c[1]-.2,1.4),1-q)*e
    if A>0: L=kb(ph('0178',cy=.42,zoom=1.6,cx=.6,gain=.75),t/d,1,1.1); im=cv2.addWeighted(im,1-.62*A,L,.62*A,0); im=shade(im)
    st_=q; cx=960; tr=lambda k: st_*5*math.sin(t*(3.1+k*.7)+k*2)
    if st_<.02: face(im,cx,410,310,a,open_=blink(t,6),smile=.15)
    else:
        for k,p in enumerate(('hair','jaw','eyes','brow','nose','mouth')):
            off=up(t,c[2]+1.2+.35*k,3)*e; face(im,cx+tr(k)*off+(0 if p in('hair','jaw') else [0,0,-26,30,44,-34][k]*off*.9),410+tr(k+3)*off-(0 if p in('hair','jaw') else [0,0,30,58,8,-16][k]*off*.8),310,a*(1-.5*off if p in('hair','jaw') else 1),open_=blink(t)*(1+.2*off),brow=1.1*off,part=1.2*off*(.7+.3*math.sin(t*5)),smile=-.5*off,only={p} | ({'skin'} if p=='hair' else set()),c=GOLD if p not in('hair','jaw') else WH)
        g=up(t,c[3]-.1,2.6)*e
        if g>0: pts=[(960-430+int(k/2)*78+(0 if k%2==0 else 0),700-((k+1)//2)*62) for k in range(17)]; pts=pts[:max(2,int(17*g))]; line(im,[(x-60,y) for x,y in pts],col(TEAL,g*.75),2); circ(im,pts[-1][0]-60,pts[-1][1],7,col(TEAL,g),-1)
    T(im,'What are you thinking?',470,180,WH,min(up(t,c[1]-.1,1),1-q)*e,'serif',50); T(im,'What do you feel?',1450,180,GOLD,up(t,c[2]-.1,1)*e,'serif',50); caps(im,m,t); return im
def kule(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; L=en(m,1)-c[1]; e=1-up(t,d-.9,.9); lab=min(up(t,.5,1),1-up(t,c[1]-.7,.6)); T(im,'Lev Kuleshov',W/2,440,WH,lab,'serif',110); T(im,'MOSCOW  ·  AROUND 1920',W/2,545,GOLD,lab,'Light',22,tr=6)
    for i in range(3):
        a=up(t,c[1]-.2+L*(.10+.32*i),.6)*e; b=up(t,c[1]-.2+L*(.24+.32*i),.6)*e*(1-.75*up(t,c[3]-.3,1.2)); x=130+i*570; y=190
        if a<=0: continue
        rect(im,x,y,x+250,y+330,col(DIM,a),2); face(im,x+125,y+172,118,a,w=2,open_=.95)
        if b<=0: continue
        rect(im,x+270,y,x+520,y+330,col(DIM,b),2); X,Y=x+395,y+185; cc=[GOLD,WH,TEAL][i]; C=col(cc,b)
        if i==0:
            line(im,sm([(X-85,Y),(X-62,Y+52),(X-26,Y+76),(X+26,Y+76),(X+62,Y+52),(X+85,Y)]),C,3); cv2.ellipse(im,P(X,Y),(85*16,18*16),0,0,360,C,3,cv2.LINE_AA,4)
            for k in range(3): line(im,[(X-34+k*34+9*math.sin(u*6+t*2+k),Y-24-80*u) for u in np.linspace(0,1,18)],col(cc,b*.6),2)
        if i==1: line(im,[(X-34,Y-120),(X+34,Y-120),(X+62,Y-62),(X+36,Y+110),(X-36,Y+110),(X-62,Y-62)],C,3,True); line(im,[(X,Y-88),(X,Y+20)],C,2); line(im,[(X-24,Y-52),(X+24,Y-52)],C,2)
        if i==2:
            jy=6*abs(math.sin(t*3)); circ(im,X,Y-48-jy,34,C,3); line(im,[(X-30,Y+72-jy),(X-16,Y-12-jy),(X+16,Y-12-jy),(X+30,Y+72-jy)],C,3,True); [line(im,[(X+s*12,Y+72-jy),(X+s*12,Y+110)],C,3) for s in(-1,1)]; [line(im,[(X+s*16,Y-4-jy),(X+s*52,Y-30-jy)],C,3) for s in(-1,1)]
        w=['hunger','grief','tenderness'][i]; T(im,w,x+260,610,cc,min(up(t,c[2]-.1+(en(m,2)-c[2])*(.12+.33*i),.6),1-up(t,c[3]-.3,1))*e,'serif',54)
    T(im,'the same face',W/2,640,WH,up(t,c[3]+.3,1.2)*e,'serif',64); caps(im,m,t); return im
def lift(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; e=1-up(t,d-1,1); a=up(t,.3,1)*e; z=ez((t-c[1]-1.4)/5.2); r=1-up(t,c[2]-.4,3.); R=a*r
    if R>0:
        x0,y0,x1,y1,X0,Y0,X1,Y1=250,110,1670,790,560,240,1360,600; L=col((130,126,116),R); rect(im,x0,y0,x1,y1,L,2); rect(im,X0,Y0,X1,Y1,L,2)
        for A,B in (((x0,y0),(X0,Y0)),((x1,y0),(X1,Y0)),((x1,y1),(X1,Y1)),((x0,y1),(X0,Y1))): line(im,[A,B],L,2)
        clockf(im,1230,340,58,t,R*(1-up(t,c[2]+.8,1.6))); rect(im,640,300,800,470,L,2); line(im,[(720,300),(720,470)],L,2)
        line(im,[(870,700),(870,560),(1050,560),(1050,700)],L,3); b=col((60,58,53),R); poly(im,sm([(885,700),(890,590),(925,560),(995,560),(1030,590),(1035,700)],6),b); line(im,sm([(885,700),(890,590),(925,560),(995,560),(1030,590),(1035,700)],6),L,2)
    s=54+240*z; face(im,960,502-90*z,s,a,open_=blink(t),w=2,gy=-.3*z); 
    if z>.05:
        for k in range(20): u=(t*.12+k/20)%1; X=960+(k*97%600-300)*(.5+z); circ(im,X,860-560*u,2.2,col(GOLD,a*z*math.sin(u*math.pi)*.9),-1) if math.sin(u*math.pi)>.2 else 0
    caps(im,m,t); return im
def joan(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; e=1-up(t,d-1.4,1.4); lab=min(up(t,.8,1),1-up(t,c[1]-.6,.6)); T(im,'The Passion of Joan of Arc',W/2,440,WH,lab,'serif',104); T(im,'CARL THEODOR DREYER  ·  1928',W/2,545,GOLD,lab,'Light',24,tr=6)
    a=up(t,c[1]-.2,1.4)*(1-up(t,c[2]+1.2,3.2))*e
    if a>0:
        G=np.zeros_like(im); glow(960,330,430,(96,94,88),a,G,sy=.6); im=cv2.add(im,G)
        for k in range(5): x=340+k*310; line(im,sm([(x-95,700),(x-95,300),(x-60,210),(x,170),(x+60,210),(x+95,300),(x+95,700)],8),col((120,117,108),a),2)
        for k in range(9): x=250+k*178; h=1+.12*math.sin(k*2.4); poly(im,sm([(x-74,790),(x-62,640),(x-34,575-20*h),(x-26,520-26*h),(x,492-26*h),(x+26,520-26*h),(x+34,575-20*h),(x+62,640),(x+74,790)],6),(7,7,7)); line(im,sm([(x-74,790),(x-62,640),(x-34,575-20*h),(x-26,520-26*h),(x,492-26*h),(x+26,520-26*h),(x+34,575-20*h),(x+62,640),(x+74,790)],6),col((90,87,80),a),1)
    f=up(t,c[2]+2.2,2.6)*e
    if f>0:
        z=cl((t-c[2]-2.2)/(d-c[2]-2.2)); glow(960,430,470,(120,118,110),f*.68,im,sy=1); fe=up(t,c[4]-.6,2.4)
        s=330+70*z; cx,cy=960,440+18*z; hr=[(-.60,.22),(-.66,-.12),(-.65,-.50),(-.48,-.84),(-.20,-.98),(.05,-1.0),(.34,-.93),(.57,-.68),(.67,-.34),(.65,-.02),(.60,.22)]
        face(im,cx,cy,s,f,open_=blink(t,5.2)*(1.12+.1*fe),gx=.25*math.sin(t*.35),gy=-1.1,brow=.5+.7*fe,part=.35+.25*fe*math.sin(t*4),smile=-.3-.4*fe,tear=cl((t-c[4]-.6)/5.),hair=False,w=3,c=(244,240,232)); line(im,[(cx+s*x,cy+s*y) for x,y in sm(hr)],col(WH,f),3)
        for k in range(23): u=k/22; th=math.pi*(1.06-1.12*u); X,Y=cx+s*.60*math.cos(th),cy-s*(.36+.60*math.sin(th)); line(im,[(X,Y),(X+s*.035*math.sin(k*3)+s*.02,Y+s*.12)],col(WH,f*.8),2)
        im=shade(im)
    caps(im,m,t); return im
def handf(im,x,y,s,a,t,c=WH,cl_=0.,tw=0.):
    "open hand seen from the back, fingers up, drawn as an outline"
    def Q(p): return [(x+s*u,y+s*v) for u,v in p]
    f=[(-.36,-.12,-.17,.66),(-.13,-.24,-.05,.84),(.10,-.24,.05,.80),(.31,-.13,.16,.62)]
    M_=np.zeros((H//2,W//2),np.uint8); h=lambda p:[(u/2,v/2) for u,v in Q(p)]
    poly(M_,h(sm([(-.42,-.05),(-.45,.35),(-.30,.72),(-.27,1.35),(.27,1.35),(.30,.72),(.44,.35),(.41,-.05),(.0,-.26)],6,True)),255)
    for k,(fx,fy,an,L) in enumerate(f):
        b=tw*.05*math.sin(t*(2.3+k*.5)+k*1.9)+an*(1-.4*cl_); l1=L*.5; l2=L*.5*(1-.55*cl_); p1=(fx+l1*math.sin(b),fy-l1*math.cos(b)); b2=b*1.15+cl_*.15; p2=(p1[0]+l2*math.sin(b2),p1[1]-l2*math.cos(b2)); cv2.polylines(M_,[np.array([[P(*q)] for q in h([(fx,fy+.15),p1,p2])],np.int32)],False,255,int(s*.090),cv2.LINE_AA,4)
    b=.05*tw*math.sin(t*1.9); cv2.polylines(M_,[np.array([[P(*q)] for q in h([(.33,.42),(.60,.14+b),(.76,-.14+b)])],np.int32)],False,255,int(s*.098),cv2.LINE_AA,4)
    cs,_=cv2.findContours((M_>127).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    for q in cs:
        q=q[:,0].astype(float)*2; n=len(q); k=9; z=np.stack([np.convolve(np.r_[q[-k:,i],q[:,i],q[:k,i]],np.ones(2*k+1)/(2*k+1),'valid') for i in(0,1)],1); G=np.zeros_like(im); poly(G,z,tuple(int(v*a) for v in (52,43,31))); im[:]=cv2.add(im,G); line(im,z,col(c,a),2,True)
def hands(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; e=1-up(t,d-.9,.9); f=min(up(t,.1,.8),1-up(t,c[1]-.7,.8)); face(im,960,420,280,f*e,open_=blink(t)*(1-up(t,c[1]-1.2,.5)))
    a=up(t,c[1]-.2,1.4)*e; T(im,'Pickpocket',330,360,WH,min(a,1-up(t,c[2]-.4,.7)),'serif',70); T(im,'ROBERT BRESSON  ·  1959',330,425,GOLD,min(a,1-up(t,c[2]-.4,.7)),'Light',18,tr=4)
    if a>0:
        mv=30*math.sin(t*.6); glow(960,430,300,(80,64,40),a,im); handf(im,960+mv,440,250,a,t,cl_=.5+.5*math.sin(t*.9),tw=1+up(t,c[1]+3,1)*1.4)
    caps(im,m,t); return im
def pabst(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; e=1-up(t,d-1.1,1.1); lab=min(up(t,.7,1),1-up(t,c[1]-.3,.8)); T(im,"Pandora’s Box",W/2,120,WH,lab*e,'serif',60); T(im,'G. W. PABST  ·  1929',W/2,178,GOLD,lab*e,'Light',19,tr=5)
    a=up(t,.4,1.2)*e; dk=up(t,c[2]-.4,2); o=a*(1-.8*dk); fl=1+.05*math.sin(t*9)+.03*math.sin(t*17)
    glow(560,360,round(270),(190,138,66),a*fl*(.75-.35*dk),im); L=col((170,164,150),o); line(im,[(200,700),(1720,700)],L,2); line(im,[(500,700),(620,700),(585,655),(568,470),(552,470),(535,655)],L,2,True); line(im,sm([(530,470),(515,410),(540,340),(560,270),(580,340),(605,410),(590,470)],8),col(GOLD,a*(1-.4*dk)),2)
    B=[(900,684),(1330,684),(1420,672),(1450,650),(900,650)]; poly(im,B,col((62,62,58),a)); line(im,B,col((190,186,172),a*(1-.4*dk)),2,True); poly(im,[(690,648),(900,648),(900,690),(690,690)],col((40,28,20),a)); line(im,[(690,648),(900,648),(900,690),(690,690)],col((120,96,64),o+.0),2,True)
    if dk>0:
        L_=en(m,2)-c[2]; u=cl((t-c[2]-.2)/(L_*.55)); X=900+545*ez(u) if u<1 else 1445-545*ez((t-c[2]-.2-L_*.55)/6); glow(X,651,90,(255,250,232),e*dk,im); glow(X,651,26,(255,255,250),e*dk,im); line(im,[(max(902,X-210),651),(min(1446,X+210),651)],col((250,246,230),.7*e*dk),2)
        for i,(w,x,y,cc) in enumerate([('a brightness',1290,470,WH),('a fear',820,330,TEAL),('a last tenderness',1300,250,GOLD)]): T(im,w,x,y+6*math.sin(t*.7+i),cc,up(t,c[2]+L_*(.42+.2*i),1.)*e,'serif',56)
    caps(im,m,t); return im
def three(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; L=en(m,1)-c[1]; e=1-up(t,d-.7,.7); face(im,960,380,240,up(t,.1,.9)*e,open_=blink(t),smile=.4)
    for i,(w,x,y,cc) in enumerate([('who I am',430,300,WH),('my place',1490,300,TEAL),('I speak to you',960,730,GOLD)]):
        a=up(t,c[1]+L*[.05,.33,.72][i],.7)*e; T(im,w,x,y,cc,a,'serif',58); A,B=[((560,310),(790,350)),((1360,310),(1130,350)),((960,692),(960,640))][i]; line(im,[A,B],col(cc,a*.6),1)
    caps(im,m,t); return im
def persona(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; e=1-up(t,d-1.6,1.6); lab=min(up(t,.8,1),1-up(t,c[1]-.6,.6)); T(im,'Persona',W/2,440,WH,lab,'serif',130); T(im,'INGMAR BERGMAN  ·  1966',W/2,555,GOLD,lab,'Light',24,tr=6)
    a=up(t,c[1]-.3,1.4)*e
    if a>0:
        z=ez((t-c[2])/(c[3]+1.5-c[2])); nk=up(t,c[4]-.6,2.4); s=230+190*z; D=400*(1-z); sp=(1-z)*max(0,math.sin(t*7))*up(t,c[1]+2.4,.6)*(1-up(t,c[2]-.2,.6))
        glow(960-D,430,300,(50,64,66),a*(1-nk*.6),im); glow(960+D,430,300,(84,64,36),a*(1-nk*.6),im)
        if z<.97:
            k=a*(1-.35*z); face(im,960-D,430,s,k,open_=blink(t,5.3),w=2,fill=False,gx=.2*(1-z),c=(206,222,224)); face(im,960+D,430,s,k,open_=blink(t,4.1,1.3),w=2,fill=False,gx=-.5*(1-z),part=1.6*sp,smile=.2*(1-z),c=(238,216,178))
        else: face(im,960,430,s+40*cl((t-c[3])/(d-c[3])),a,open_=blink(t,6.1),w=3,fill=True,only=None if nk<.02 else {'skin','eyes','nose','jaw','mouth','brow'},c=tuple(int(WH[i]*(1-.12*nk)) for i in range(3))); 
        if .97<=z and nk<.02: line(im,[(960,430-s*.95),(960,430+s*.98)],col(GOLD,a*.5*(1-nk)),1)
        if nk>.02: SK=430+40*0; ss=s+40*cl((t-c[3])/(d-c[3])); line(im,sm([(960+ss*x,430+ss*y) for x,y in [(-.57,-.34),(-.52,-.62),(-.33,-.88),(0,-.98),(.33,-.88),(.52,-.62),(.57,-.34)]]),tuple(int(v*a*nk+110*(1-nk)) for v in (208,203,192)),3)
        im=shade(im) if z>.3 else im
    caps(im,m,t); return im
def q2(m,t,d):
    def g(im,t,e): face(im,960,470,620,.15*up(t,.1,1.5)*e,open_=blink(t),fill=False,w=2,gy=-.3)
    return quote(m,t,d,0,['“To me, the great gift of cinematography','is the human face.”'],'INGMAR BERGMAN',g)
def today(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; e=1-up(t,d-1.3,1.3); q=up(t,c[2]-.7,1.4); a=up(t,.2,1)*(1-q)
    if a>0:
        sc=t*150
        for i in range(9):
            for j in range(6):
                y=((j*190+i*67-sc*(1+.12*(i%3)))%1140)-120; x=70+i*200; r=(i*7+j*13+int((j*190+i*67-sc*(1+.12*(i%3)))//1140)*5)%4; cc=[WH,TEAL,GOLD,(196,120,100)][r]
                if -170<y<860:
                    rect(im,x,y,x+170,y+170,col(cc,a*.5),1); X,Y=x+85,y+85; circ(im,X,Y,48,col(cc,a),2); [circ(im,X+s*17,Y-10,4,col(cc,a),-1) for s in(-1,1)]; line(im,sm([(X-22,Y+12),(X,Y+27),(X+22,Y+12)],6),col(cc,a),2)
        im=shade(im)
    if q>0: face(im,960,420,320+45*cl((t-c[2])/(d-c[2])),q*e,open_=blink(t,5.6),gx=.35*math.sin(t*.45),smile=.05,w=2)
    caps(im,m,t); return im
def empty(m,t,d):
    c=[x[0] for x in m['caps']]; L=en(m,1)-c[1]; e=1-up(t,d-1.4,1.4); im=base()
    if t<c[1]-.4: face(im,960,420,330,(1-up(t,.8,3.4)),open_=blink(t,9,2.),w=2)
    else:
        S=[(c[1]-.4,ph('0141',cy=.62,cx=.55,zoom=2.2,gain=.95)),(c[1]+L*.33,ph('0147',cy=.55)),(c[1]+L*.68,ph('0177',cy=.2)),(c[2]-.7,ph('0175',cy=.62,cx=.42,zoom=2.0,gain=.95))]
        i=max(k for k,s in enumerate(S) if t>=s[0]); s=S[i]; n=S[i+1][0] if i<3 else d; im=shade(mul(kb(s[1],(t-s[0])/(n-s[0]),1,1.07),up(t,c[1]-.4,.8)*e))
    caps(im,m,t); return im
def exercise(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; a=up(t,.2,1.2)*(1-up(t,d-1.5,1.5)); q=ez((t-c[3]+.2)/3.4); cx,cy,s=960,400,300
    face(im,cx,cy,s,a*(1-q),open_=blink(t,5),gx=.3*math.sin(t*.4),smile=.12,w=2)
    if q>0:
        A=a*q; glow(1240,300,230,(190,132,66),A,im)
        for k,(y,h,f,o,cc) in enumerate([(430,95,1.3,.4,(92,112,114)),(520,80,1.9,1.7,(74,92,92)),(610,60,1.1,3.,(56,68,66)),(690,34,2.3,.8,(42,48,44))]): pts=[(x,y-h*(math.sin(x/960*f*2+o)*.6+.4*math.sin(x/330+o*2))) for x in range(0,1921,30)]; poly(im,pts+[(1920,1080),(0,1080)],tuple(int(v*.45*A+BG[i]*(1-A*.4)) for i,v in enumerate(cc))); line(im,pts,col((200,196,182),A*(.8-.15*k)),2)
        im=shade(im)
    T(im,'let their face be a landscape',W/2,170,WH,min(up(t,c[3]+1,1.2),a),'serif',76); caps(im,m,t); return im
def end(m,t,d):
    im=base(); a=1-up(t,d-2.4,2.2); glow(W/2,380,260,(120,98,56),up(t,.2,2.5)*a*(1+.06*math.sin(t*1.2)),im); T(im,'Next',W/2,350,GOLD,up(t,.8,1.2)*a,'Light',26,tr=8); T(im,'When action breaks',W/2,430,WH,up(t,1.2,1.4)*a,'serif',96)
    T(im,'A film and music by Reeraa',W/2,690,WH,up(t,3.2,1.4)*a,'Light',34); T(im,'DELEUZE AND CINEMA  ·  PART THREE OF SIX',W/2,750,DIM,up(t,3.8,1.4)*a,'Light',19,tr=4); T(im,'Music: Erosion of Silence',W/2,790,DIM,up(t,4.2,1.4)*a,'Light',22); return im
G=globals(); lib.FN={k:G[k] for k in MK}; FN=lib.FN
if __name__=='__main__':
    if sys.argv[1]=='sheet':
        js=[a.split(':') for a in sys.argv[3:]]; R=(len(js)+2)//3; S=np.zeros((R*360,1920,3),np.uint8)
        for i,(k,x) in enumerate(js):
            m=MK[k]; T0=float(x[1:])*m['frames']/FPS/100 if x[0]=='p' else (st(m,int(x[1]))+float(x[3:])) if x[0]=='c' else float(x)
            S[i//3*360:i//3*360+360,i%3*640:i%3*640+640]=cv2.resize(frame(k,int(T0*FPS)),(640,360),interpolation=cv2.INTER_AREA)
        cv2.imwrite(sys.argv[2],S[...,::-1])
    else:
        for key in sys.argv[2:]:
            e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-threads','2','-crf','25','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-vf','scale=out_color_matrix=bt709',f'/tmp/dc3/seg_{key}.mp4'],stdin=subprocess.PIPE)
            for n in range(MK[key]['frames']): e.stdin.write(frame(key,n).tobytes())
            e.stdin.close(); assert e.wait()==0; print(key,flush=True)
