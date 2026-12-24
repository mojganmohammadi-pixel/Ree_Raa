import sys; sys.path.insert(0,'/tmp/dc2')
import lib; from lib import *
from lib import _c
def st(m,i): return m['caps'][i][0]
def en(m,i): return m['caps'][i][1]
def arrow_(im,x,y,c,L=150,w=2):
    line(im,[(x-L,y),(x,y)],c,w); poly(im,[(x+4,y),(x-22,y-8),(x-22,y+8)],c)
    for k in range(3): X=x-L+k*11; line(im,[(X,y),(X-12,y-10)],c,w); line(im,[(X,y),(X-12,y+10)],c,w)
def arrow(m,t,d):
    im=base(); y=500; e=1-up(t,d-.7,.7); f=st(m,1); X=lambda u:-100+2200*u
    big=min(up(t,st(m,0)-.1,.5),1-up(t,f-.7,.5)); T(im,'An arrow flies.',W/2,330,WH,big,'serif',104)
    if t<f: arrow_(im,X(.06+.36*(t/f)),y,WH,w=3)
    else:
        L=en(m,1)-f; h2=f+L*.52; n=X(.42)
        for k in range(9):
            a=up(t,f+.05 if k==3 else h2 if k==4 else h2+.8+abs(k-3.5)*.16,.4)*e
            if a>0: 
                x=n+(k-3)*200; arrow_(im,x,y,col(WH if k in(3,4) else DIM,a*(.9 if k in (3,4) else .6)),w=2); line(im,[(x,y+50),(x,y+80)],col(GOLD,a),2)
    caps(im,m,t,(0,)); return im
def title(m,t,d):
    im=base(); a=min(up(t,.3,1.4),1-up(t,d-1.1,1)); glow(W/2,470,300,(74,62,38),a*(1+.05*math.sin(t*1.1)),im); w=560*up(t,.4,2.6); line(im,[(W/2-w,610),(W/2+w,610)],col(GOLD,a),1)
    T(im,'Deleuze and Cinema',W/2,500,WH,min(up(t,.6,1.6),a),'serif',136); T(im,'PART TWO',W/2,668,GOLD,min(up(t,1.8,1.2),a),'Light',26,tr=12); T(im,'The image that moves',W/2,736,WH,min(up(t,2.4,1.2),a),'Light',42); return im
def zeno(m,t,d):
    im=base(); a=up(t,.2,1)*(1-up(t,d-.8,.8)); f=lambda u:(180+1560*u,560-300*math.sin(u*math.pi)**1.0)
    lab=min(up(t,.8,1),1-up(t,st(m,1)-.5,.6)); T(im,'Zeno of Elea',W/2,640,WH,lab,'serif',64); T(im,'5TH CENTURY BC',W/2,700,GOLD,lab,'Light',20,tr=5)
    flow=up(t,st(m,2)+.3,2.2); n=17
    for k in range(n):
        u=k/(n-1); on=up(t,.6+k*.16,.5)*a; x,y=f(u); circ(im,x,y,6,col(WH,on*(1-.55*flow)),-1); line(im,[(x,y+20),(x,y+36)],col(DIM,on*(1-flow)),1)
    k=int(t*2.2)%n; x,y=f(k/(n-1)); circ(im,x,y,15,col(WH,a*(1-flow)),2)
    if flow>0:
        line(im,[f(u) for u in np.linspace(0,flow,90)],col(GOLD,a),2); q=(t*.22)%1; 
        for j in range(24): 
            u=q-j*.006
            if 0<u<flow: circ(im,*f(u),9-j*.33,col(GOLD,a*(1-j/24)),-1)
        if q<flow: glow(*f(q),44,(220,176,92),a,im)
    caps(im,m,t); return im
def reel(im,x,y,r,th,a):
    circ(im,x,y,r,col(WH,a*.8),2); circ(im,x,y,r*.16,col(WH,a*.8),2)
    for k in range(5): circ(im,x+r*.58*math.cos(th+k*1.2566),y+r*.58*math.sin(th+k*1.2566),r*.21,col(DIM,a),2)
def berg(m,t,d):
    im=base(); a=up(t,.3,1)*(1-up(t,d-.8,.8)); s=st(m,2); off=t*95 if t<s else s*95+95*(1-math.exp(-(t-s)*1.5))/1.5
    k=1-up(t,st(m,3)-.4,1.4); sp=off*.009; reel(im,330,250,130,sp,a*k); reel(im,1590,250,130,sp,a*k)
    strip(im,120,1800,430,210,off,a)
    if t>st(m,3)-.4:
        q=up(t,st(m,3)-.2,1.8)*a; cv2.ellipse(im,P(960,460),(int(300*16),int(330*16)),0,0,360*q/max(a,.01),col(TEAL,a),2,cv2.LINE_AA,4); glow(960,460,90,(70,110,110),q*(.6+.2*math.sin(t*2)),im)
    caps(im,m,t); return im
def q1(m,t,d):
    def g(im,t,e): strip(im,0,W,730,120,t*60,.4*up(t,.2,1)*e)
    return quote(m,t,d,0,['“The mechanism of our ordinary knowledge','is of a cinematographical kind.”'],'HENRI BERGSON  ·  CREATIVE EVOLUTION  ·  1907',g)
SG=np.random.RandomState(9).rand(260,4)
def glass(im,x,p,t,a,s=1.):
    "p: 0 whole sugar cube, 1 dissolved"
    yb=740; hw=150*s; hh=460*s; yt=yb-hh; w0=yb-hh*.76
    F_=lambda y:hw*(.80+.20*(yb-y)/hh)
    L=np.zeros_like(im); poly(L,[(x-F_(w0),w0),(x+F_(w0),w0),(x+F_(yb),yb-8),(x-F_(yb),yb-8)],(int(20*a),int(32*a),int(34*a))); im[:]=cv2.add(im,L)
    if p>0: glow(x,yb-70*s-120*p*s,round(110*s),(96,82,50),a*p*.75,im)
    n=int(260*min(1,p*1.6))
    for i in range(n):
        u,v,sp,z=SG[i]; age=max(0,p*1.6-i/260); yy_=yb-26*s-(hh*.68)*((v*.9+age*.35*sp+t*.012*(sp-.4))%1)*min(1,age*2.2); xx_=x+math.sin(t*.35*(.5+sp)+u*6.28+yy_*.012)*F_(yy_)*.86*u**.5*min(1,.25+age*2.5)
        circ(im,xx_,yy_,1+1.6*z,tuple(int(v*a*(.72+.28*z)) for v in (236,214,164)),-1) if a>.5 and u+p<1.25 else 0
    c=1-p
    if c>.02:
        q=62*s*c**.45; r=.12+p*.5; pts=[(x+q*.72*math.cos(r+k*1.5708+.785)*1.2,yb-16-q*.62+q*.72*math.sin(r+k*1.5708+.785)) for k in range(4)]; poly(im,pts,col((238,232,216),a*(.35+.65*c**.5))); line(im,pts,col(WH,a*c),2,True)
    line(im,[(x-F_(yt),yt),(x-F_(yb),yb),(x+F_(yb),yb),(x+F_(yt),yt)],col((178,184,180),a),2); cv2.ellipse(im,P(x,yt),(int(F_(yt)*16),int(20*s*16)),0,0,360,col((178,184,180),a),2,cv2.LINE_AA,4); cv2.ellipse(im,P(x,w0),(int(F_(w0)*16),int(16*s*16)),0,0,360,col(TEAL,a),1,cv2.LINE_AA,4)
def sugar(m,t,d):
    im=base(); a=up(t,st(m,0),1.5)*(1-up(t,d-1,1)); sh=up(t,st(m,2)-.8,1.6)*(1-up(t,st(m,3)-1.2,1.8)); p=cl((t-st(m,1)-2.4)/(d-st(m,1)-3.4))**1.1
    glass(im,W/2-430*sh,p,t,a)
    for j,l in enumerate(['“If I want to mix a glass','of sugar and water, I must,','willy nilly, wait until','the sugar melts.”']): T(im,l,860,330+j*76,WH,min(up(t,st(m,2)-.1+j*1.1,.9),1-up(t,st(m,3)-1.3,.8)),'serif',62,an='lm')
    T(im,'HENRI BERGSON  ·  CREATIVE EVOLUTION  ·  1907',862,648,GOLD,min(up(t,st(m,2)+2,1),1-up(t,st(m,3)-1.3,.8)),'Light',19,an='lm',tr=3)
    caps(im,m,t,(2,)); return im
def answer(m,t,d):
    im=base(); e=1-up(t,d-1.2,1.2); src=ph('0178',cy=.32); g0=st(m,2)-.6; ms=st(m,3)-.2
    lab=min(up(t,.8,1),1-up(t,g0-.4,.6))
    if lab>0:
        for i,(x,yr,n) in enumerate([(600,'1907','Bergson'),(1320,'1983','Deleuze')]): T(im,n,x,440,WH,min(lab,up(t,.8+i*.6,1)),'serif',84); T(im,yr,x,520,GOLD,min(lab,up(t,.8+i*.6,1)),'Light',26,tr=6)
        q=up(t,1.2,2)*lab; line(im,[(780,440),(780+360*q,440)],col(DIM,lab),1)
    if t>g0:
        z=ez((t-ms)/2.4); ga=1-ez((t-ms)/.9)
        full=kb(src,cl((t-g0)/(d-g0)),1.0,1.14,30,-20)
        if z<1:
            for k in range(24):
                on=up(t,g0+k*.07,.4)*ga
                if on>0: x,y=100+k%8*216,230+k//8*150; im[y:y+112,x:x+200]=mul(cv2.resize(kb(src,k/24,1.0,1.5,300,0,False),(200,112),interpolation=cv2.INTER_AREA),on*.9)
            if z>0:
                w=int(200+(W-200)*z); h=int(w*9/16); x0,y0=(W-w)//2,int((436-56)*(1-z)); R_=im[y0:y0+h,x0:x0+w]; R_[:]=mix(R_,cv2.resize(full,(R_.shape[1],R_.shape[0]),interpolation=cv2.INTER_AREA),1-ga)
        else: im=full
        b=up(t,st(m,4)-.2,1); im=shade(mul(im,1-.35*b)) if z>0 else im
        T(im,'A movement-image.',W/2,470,WH,b,'serif',124); im=mul(im,e)
    caps(im,m,t,(4,)); return im
def gest(m,t,d):
    e=1-up(t,d-.9,.9); c=[x[0] for x in m['caps']]; A=kb(ph('0175',cy=.55,gain=.95),t/d,1,1.05); im=base(); w,h=620,349
    if t<c[3]-.4:
        q=up(t,c[1]-.2,1.2); mv=ez((t-c[2]-.3)/(c[3]-c[2]-.8)); x=300+940*mv; y=330-90*math.sin(mv*math.pi); al=up(t,.3,1.)*(1-up(t,c[3]-1.,.6))
        im=mul(A,al*(.75-.62*q)); X,Y=int(x),int(y); 
        if q>0: im[Y:Y+h,X:X+w]=mul(A[Y:Y+h,X:X+w],al*(.75+.3*q)); rect(im,x,y,x+w,y+h,tuple(int(v*q*al) for v in GOLD),3)
        im=shade(im); lb=['THE FRAME','THE SHOT']; i=0 if t<c[2]-.3 else 1
        if q>0: T(im,lb[i],W/2,120,GOLD,min(up(t,c[i+1],.8),1-up(t,c[i+2]-1.,.5)),'Light',24,tr=9)
    else:
        for k,(n,cy,z,cx) in enumerate([('0179',.4,1.3,.5),('0141',.6,1.8,.0),('0177',.1,1.2,.5)]):
            on=up(t,c[3]+.2+k*1.0,.7); x=110+k*580
            if on>0: S=cv2.resize(kb(ph(n,cy=cy,zoom=z,cx=cx),cl((t-c[3])/(d-c[3])),1,1.12,vig=False),(540,304),interpolation=cv2.INTER_AREA); im[300:604,x:x+540]=mul(S,on*.95)
        q=up(t,c[3]+4.2,2.4)
        if q>0: rect(im,960-890*q,452-200*q,960+890*q,452+200*q,col(GOLD,q),2); glow(960,452,420,(40,33,18),q,im)
        T(im,'MONTAGE',W/2,120,GOLD,up(t,c[3],.8),'Light',24,tr=9)
    im=mul(im,e) if e<1 else im; caps(im,m,t); return im
def schools(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]+[d]
    for i,(n,f) in enumerate([('D. W. Griffith','INTOLERANCE  ·  1916'),('Sergei Eisenstein','BATTLESHIP POTEMKIN  ·  1925'),('Abel Gance','LA ROUE  ·  1923'),('F. W. Murnau','NOSFERATU  ·  1922')]):
        s,e_=c[i+1]-.2,c[i+2]-.4; a=up(t,s,.7)*(1-up(t,e_-.4,.5)) if i<3 else up(t,s,.7)*(1-up(t,d-.9,.9))
        if a<=0 or t<s: continue
        u=cl((t-s)/(e_-s)); T(im,n,W/2,130,WH,a,'serif',58); T(im,f,W/2,190,GOLD,a,'Light',19,tr=5)
        if i==0:
            q=ez(u*1.15); 
            for y0,cc,sg in ((330,TEAL,1),(630,WH,-1)):
                pts=[(200+760*r,y0+sg*150*ez((r-.45)/.55)) for r in np.linspace(0,q,60)]; line(im,pts,col(cc,a),3); circ(im,*pts[-1],10,col(cc,a),-1)
            for k in range(9): # crosscut ticks, faster and faster
                r=1-(1-k/9)**1.0*1.0; xx_=200+760*(1-(1-k/9)**1.8); 
                if xx_<200+760*q: line(im,[(xx_,300 if k%2 else 600),(xx_,360 if k%2 else 660)],col(GOLD,a*.8),2)
            if q>.98: glow(960,480,110,(226,180,96),a,im)
            if u>.88: line(im,[(960,480),(960+760*cl((u-.87)/.13),480)],col(GOLD,a),4)
        if i==1:
            h=cl(u/.45)**2; b=cl((u-.45)/.55); x=960-700*(1-h); X=960+700*(1-h); f_=1-.65*ez(b*2)
            poly(im,[(x-250,340),(x,480),(x-250,620)],col(TEAL,a*f_)); poly(im,[(X,350),(X+240,350),(X+240,610),(X,610)] if h<1 else [(960,350),(1200,350),(1200,610),(960,610)],col(RED,a*f_))
            if b>0:
                glow(960,480,170,(250,200,110),a*(1-.35*b),im)
                for k in range(20): th=k*.314+.1; r0=70+230*ez(b*1.6); line(im,[(960+r0*math.cos(th),480+r0*math.sin(th)*.6),(960+(r0+70)*math.cos(th),480+(r0+70)*math.sin(th)*.6)],col(GOLD,a*(1-b*.5)),2)
        if i==2:
            n_=3+int(u*22); ph_=t*2+9*u*u*4
            for k in range(n_):
                fr=min(1,(u*22-(k-3))) if k>=3 else 1; y=480+(k-(n_-1)/2)*min(24,420/n_)
                line(im,[(x,y+(22+34*u)*math.sin(x/(210-90*u)+ph_+k*.42)) for x in range(120,1801,24)],col(TEAL if k%3 else WH,a*(.25+.55*u)*max(fr,0)),2)
        if i==3:
            sw=math.sin(t*.9)*.10+.05; g=np.zeros_like(im); glow(720+60*math.sin(t*.6),470,340,(188,184,168),a,g); 
            for k in range(5): x=760+k*190-260*u; poly(g,[(x+sw*400,220),(x+80+sw*400,220),(x+210,760),(x+60,760)],(3,3,3))
            poly(g,[(1000-300*u,220),(W,220),(W,760),(1160-300*u,760)],(4,4,4)); im[232:760]=np.maximum(im[232:760],g[232:760])
    caps(im,m,t); return im
DT=np.random.RandomState(12).rand(70,5)
def field(im,t,a,k=1.):
    for x,y,p,q,z in DT:
        X=(x*W+t*(20+60*p)*(1 if z>.5 else -1))%W; Y=90+680*((y+.03*math.sin(t*.7+q*6))%1); r=math.hypot(X-960,(Y-430)); f=ez((r-170)/110)
        if f>0: circ(im,X,Y,3+3*z,col(TEAL if q>.5 else DIM,a*f*k),-1); line(im,[(X,Y),(X-(26+40*p)*(1 if z>.5 else -1),Y)],col(DIM,a*f*k*.5),1)
def being(im,t,a,glo=0.):
    circ(im,960,430,120,col(WH,a),2)
    if glo>0: glow(960,430,80,(224,174,92),a*glo*(.8+.2*math.sin(t*2.2)),im)
def gap(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; a=up(t,.4,1.2)*(1-up(t,d-1,1)); calm=1-.7*up(t,c[3]-.4,1.5); field(im,t,a,calm)
    b=up(t,c[2]-.2,1.2)*a
    if b>0:
        hit=c[2]+2.6; out=c[3]+3.2; being(im,t,b,up(t,hit,1.2))
        u=cl((t-c[2]-.9)/(hit-c[2]-.9)); 
        if u>0: line(im,[(200,430),(200+640*u,430)],col(TEAL,b),3); circ(im,200+640*u,430,9,col(TEAL,b),-1)
        v=ez((t-out)/1.8)
        if v>0: line(im,[(1064,370),(1064+560*v,370-230*v)],col(GOLD,b),3); circ(im,1064+560*v,370-230*v,9,col(GOLD,b),-1)
        g=up(t,c[3],1.)*b
        if g>0: line(im,[(840,610),(1080,610)],col(GOLD,g),1); [line(im,[(x,600),(x,620)],col(GOLD,g),1) for x in (840,1080)]; T(im,'the gap',960,655,WH,g,'serif',44)
    caps(im,m,t); return im
def three(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; a=1-up(t,d-.8,.8); being(im,t,a*up(t,0,.5),.25+.9*up(t,c[2],1.4))
    p=up(t,c[0]-.2,1.2)*a; q=up(t,c[1]-.2,1.2)*a; r=up(t,c[2]-.1,1.2)*a
    for k in range(7): 
        th=(k-3)*.125; x1=840-10*abs(k-3); L=560*p; line(im,[(x1,430+36*(k-3)*.8),(x1-L*math.cos(th),430+36*(k-3)*.8+L*math.sin(th))],col(TEAL,p*(.9 if r<=0 else .5)),2); w=(t*.35+k*.17)%1; circ(im,x1-560*(1-w)*math.cos(th),430+36*(k-3)*.8+560*(1-w)*math.sin(th),4.5,col(WH,1),-1) if p>.95 and .06<w<.94 and r<.5 else 0
    v=(t*.5)%1
    line(im,[(1080,430),(1080+540*q,430)],col(WH,q),4)
    if q>.5: poly(im,[(1080+540*q+34,430),(1080+540*q-6,414),(1080+540*q-6,446)],col(WH,q))
    T(im,'perception-image',400,770,TEAL,p,'serif',48); T(im,'action-image',1500,770,WH,q,'serif',48); T(im,'affection-image',960,650,GOLD,r,'serif',58)
    caps(im,m,t); return im
def west(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; al=up(t,.2,.8)*(1-up(t,d-.8,.8)); s4=c[4]-.3
    x0,y0,x1,y1=310,110,1610,790
    def valley(I,ox,oy,k,a,tt):
        X=lambda x:ox+x*k; Y=lambda y:oy+y*k
        G=np.zeros_like(I); glow(X(930),Y(430),round(330*k),(190,120,52),a,G); G[int(Y(470)):]=0; ya,yb,xa,xb=int(Y(0)),int(Y(680)),int(X(0)),int(X(1300)); I[ya:yb,xa:xb]=cv2.add(I[ya:yb,xa:xb],G[ya:yb,xa:xb])
        for pts in ([(0,470),(150,470),(190,250),(230,236),(390,236),(425,300),(470,470)],[(980,470),(1010,330),(1040,310),(1140,310),(1165,350),(1200,470)],[(560,470),(585,400),(660,394),(690,470)]): poly(I,[(X(x),Y(y)) for x,y in pts],col((26,19,14),a))
        line(I,[(X(0),Y(470)),(X(1300),Y(470))],col((190,140,80),a),2); 
        for z in range(5): yy_=470+210*((z+1)/5)**1.6; line(I,[(X(0),Y(yy_)),(X(1300),Y(yy_))],col((74,56,38),a*.7),1)
        g=min(1,tt/9); rx,ry,h=760-60*g,476+26*g,16+22*g; circ(I,X(rx),Y(ry-h*1.55),h*.2*k,col(WH,a),-1); line(I,[(X(rx),Y(ry-h*1.4)),(X(rx),Y(ry-h*.6))],col(WH,a),max(2,int(h*.24*k))); poly(I,[(X(rx-h*.8),Y(ry-h*.72)),(X(rx+h*.8),Y(ry-h*.72)),(X(rx+h*.65),Y(ry-h*.35)),(X(rx-h*.65),Y(ry-h*.35))],col(WH,a)); [line(I,[(X(rx+o*h),Y(ry-h*.4)),(X(rx+o*h*1.1+math.sin(tt*5+o*9)*h*.16),Y(ry))],col(WH,a),2) for o in(-.55,-.35,.35,.55)]
    def face(I,ox,oy,k,a,tt):
        X=lambda x:ox+x*k; Y=lambda y:oy+y*k; br=1+.012*math.sin(tt*2); G=np.zeros_like(I); glow(X(650+20*math.sin(tt)),Y(380),round(200*k),(150,112,62),a*(.75+.2*math.sin(tt*1.7)),G); I[:]=cv2.add(I,G)
        cv2.ellipse(I,P(X(650),Y(370)),(int(170*k*br*16),int(230*k*br*16)),0,0,360,col(WH,a),2,cv2.LINE_AA,4)
        poly(I,[(X(x),Y(y)) for x,y in [(300,262),(480,240),(520,90),(620,110),(690,96),(780,92),(820,240),(1000,262),(820,300),(480,300)]],col((30,27,23),a)); line(I,[(X(x),Y(y)) for x,y in [(300,262),(480,240),(520,90),(620,110),(690,96),(780,92),(820,240),(1000,262),(820,300),(480,300)]],col(WH,a),2,True)
    def hand(I,ox,oy,k,a,tt):
        X=lambda x:ox+x*k; Y=lambda y:oy+y*k; u=ez(tt/2.6); tw=4*math.sin(tt*9)*(1-u)
        for y in(250,330): line(I,[(X(0),Y(y+0)),(X(1300),Y(y))],col((150,110,64),a),3)
        for x in range(60,1300,90): circ(I,X(x),Y(290),5*k,col(GOLD,a*.7),-1)
        poly(I,[(X(x),Y(y)) for x,y in [(610,330),(790,330),(760,620),(650,620)]],col((50,36,24),a)); line(I,[(X(x),Y(y)) for x,y in [(610,330),(790,330),(760,620),(650,620)]],col((150,110,64),a),2,True); line(I,[(X(690),Y(330)),(X(660),Y(215)),(X(720),Y(195)),(X(745),Y(330))],col(WH,a),3)
        hx,hy=1010-215*u,150+60*u
        cc=col((222,206,182),a); cv2.line(I,P(X(1320),Y(hy-130)),P(X(hx+80),Y(hy)),cc,int(74*k),cv2.LINE_AA,4); circ(I,X(hx+50),Y(hy+6),52*k,cc,-1)
        for j in range(4): a_=2.6-.17*j; cv2.line(I,P(X(hx+30),Y(hy+6+j*13)),P(X(hx+30+108*math.cos(a_)),Y(hy+j*22+tw*(j%2*2-1)+88*math.sin(a_))),cc,int(21*k),cv2.LINE_AA,4)
        cv2.line(I,P(X(hx+36),Y(hy-20)),P(X(hx-36),Y(hy-44)),cc,int(22*k),cv2.LINE_AA,4)
    if t<s4:
        big=1-up(t,c[1]-.5,.4); T(im,'a western',W/2,470,WH,up(t,.6,.7)*big,'serif',96)
        i=0 if t<c[2]-.35 else 1 if t<c[3]-.35 else 2
        if t>c[1]-.4:
            J=base(); [valley,face,hand][i](J,x0,y0,1.,al*(up(t,c[1]-.4,.7)),t-[c[1]-.4,c[2]-.35,c[3]-.35][i]); im[y0:y1,x0:x1]=J[y0:y1,x0:x1]; rect(im,x0,y0,x1,y1,col((140,136,126),al),2)
    else:
        L=en(m,4)-c[4]
        for i,(f_,n,cc) in enumerate([(valley,'perception',TEAL),(face,'affection',GOLD),(hand,'action',WH)]):
            ox=70+i*606; k=.436; J=base(); f_(J,ox,250,k,al,9 if i==0 else t if i==1 else 5); hh=int(680*k); im[250:250+hh,ox:ox+567]=J[250:250+hh,ox:ox+567]; rect(im,ox,250,ox+567,250+hh,col(cc,al),2); T(im,n,ox+283,620,cc,min(al,up(t,c[4]+L*.16*i,.5)),'serif',50)
    caps(im,m,t); return im
def rear(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; e=1-up(t,d-1.3,1.3); lab=min(up(t,c[0],1),1-up(t,c[1]-.6,.6)); T(im,'Rear Window',W/2,440,WH,lab,'serif',120); T(im,'ALFRED HITCHCOCK  ·  1954',W/2,550,GOLD,lab,'Light',24,tr=6)
    a=up(t,c[1]-.3,1.4)*e
    if a>0:
        dk=up(t,c[4]-.5,2.6); r=np.random.RandomState(5)
        for j in range(3):
            for i in range(8):
                x=130+i*212; y=110+j*225; warm=r.rand()<.55; ph_=r.rand()*6; b=a*(.75+.2*math.sin(t*.8+ph_)) if warm else a*.16
                keep=(i,j)==(5,1); b*=1 if keep else 1-.86*dk
                cv2.rectangle(im,P(x,y),P(x+128,y+168),col((196,146,78) if warm else (70,84,96),b*.8),-1,cv2.LINE_AA,4)
                if warm:
                    k=r.randint(0,4); q=x+64+30*math.sin(t*.5+ph_)
                    if k==0 or keep: circ(im,q,y+84,16,(14,13,12),-1); poly(im,[(q-26,y+168),(q-22,y+112),(q+22,y+112),(q+26,y+168)],(14,13,12))
                    elif k==1: line(im,[(x+64,y),(x+64,y+168)],(20,18,16),3)
                    elif k==2: poly(im,[(x,y),(x+44,y),(x+22,y+168),(x,y+168)],(60,42,28)); poly(im,[(x+128,y),(x+84,y),(x+106,y+168),(x+128,y+168)],(60,42,28))
                    else: line(im,[(x+30,y+168),(x+30,y+120),(x+90,y+120),(x+90,y+168)],(20,18,16),4)
                rect(im,x,y,x+128,y+168,col((112,108,100),a*(1 if keep else 1-.75*dk)),2)
        n=up(t,c[2]-.3,1.2)
        if n>0:
            w=cl((t-c[2])/(c[4]-c[2])); px=300+W*.0+(1254-300)*ez(w)+150*math.sin(w*9)*(1-w); py=420+170*math.sin(w*7)*(1-w); mk=np.full((H//4,W//4),int(255*(1-.72*n)),np.uint8); cv2.circle(mk,P(px/4,py/4),int(165/4*16),255,-1,cv2.LINE_AA,4); im=cv2.multiply(im,cv2.merge([cv2.resize(cv2.GaussianBlur(mk,(0,0),2),(W,H))]*3),scale=1/255.); circ(im,px,py,168,col((150,146,136),a*n),3); circ(im,px,py,176,col((70,68,62),a*n),2)
        im=shade(im)
    caps(im,m,t); return im
def whole(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; a=up(t,.3,1.2)*(1-up(t,d-1,1)); p=ez((t-c[0]-.2)/(c[2]-c[0]-.6)); ch=up(t,c[2]-.4,5)
    g=np.zeros_like(im); glow(1500-1000*ch,430-60*ch,390,tuple(int(x+(y-x)*ch) for x,y in zip((66,84,92),(186,128,62))) if False else (66,84,92),a*(1-ch),g); glow(620,400,390,(170,116,56),a*ch,g)
    x0,y0,x1,y1=250,110,1670,790; X0,Y0,X1,Y1=560,240,1360,600; im[y0:y1,x0:x1]=cv2.add(im[y0:y1,x0:x1],g[y0:y1,x0:x1])
    poly(im,[(x0,y1),(X0,Y1),(X1,Y1),(x1,y1)],col((44,40,34),a)); L=col((150,146,134),a); rect(im,x0,y0,x1,y1,L,2); rect(im,X0,Y0,X1,Y1,L,2)
    for A,B in (((x0,y0),(X0,Y0)),((x1,y0),(X1,Y0)),((x1,y1),(X1,Y1)),((x0,y1),(X0,Y1))): line(im,[A,B],L,2)
    rect(im,1120,320,1260,600,L,2); w=tuple(int(u+(v-u)*ch) for u,v in zip((90,120,132),(244,196,110))); cv2.rectangle(im,P(680,310),P(860,470),col(w,a*.85),-1,cv2.LINE_AA,4); line(im,[(770,310),(770,470)],L,2); line(im,[(680,390),(860,390)],L,2)
    sx=640+40*ch; poly(im,[(sx-60,790),(sx+230,790),(860,606),(690,606)],tuple(int(v*a*.32*ch+44*a*(1-ch)*.98) for v in w)) if ch>.02 else 0
    x=1190-760*p; y=596+110*p; h=150+70*p; bob=abs(math.sin(t*4))*5*(1 if 0<p<1 else 0); k=(9,9,9); y-=bob
    if a>.3: circ(im,x,y-h*.9,h*.1,k,-1); poly(im,[(x-h*.13,y-h*.78),(x+h*.13,y-h*.78),(x+h*.11,y-h*.35),(x-h*.11,y-h*.35)],k); s=math.sin(t*4)*h*.12*(1 if 0<p<1 else .3); line(im,[(x,y-h*.4),(x-s,y)],k,int(h*.08)); line(im,[(x,y-h*.4),(x+s,y)],k,int(h*.08))
    if p>0:
        for u in np.arange(0,p,.06): circ(im,1190-760*u,600+110*u,3,col(GOLD,a*(1-up(t,c[2],2))),-1)
    caps(im,m,t); return im
CIT=np.random.RandomState(8).rand(40,3)
def eye(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; a=up(t,.4,1.2)*(1-up(t,d-1.1,1.1)); lab=min(up(t,c[0]+.3,1),1-up(t,c[1]-.3,.6)); 
    T(im,'Dziga Vertov',W/2,720,WH,lab,'serif',50); T(im,'MAN WITH A MOVIE CAMERA  ·  1929',W/2,775,GOLD,lab,'Light',19,tr=5)
    op=up(t,.6,1.6); f=up(t,c[2]-.3,1.6); lk=60*math.sin(t*.9)*(1-f); cx,cy=960+lk,410; R=170+120*f
    pts=lambda s:[(960+480*u,410+s*250*op*(1-u*u)) for u in np.linspace(-1,1,50)]
    for s in(-1,1): line(im,pts(s),col(WH,a*(1-.75*f)),2)
    J=np.zeros_like(im); L=en(m,2)-c[2]; q=(t-c[2])/L; sh=0 if q<.40 else 1 if q<.66 else 2 if q<1.25 else 3
    if f>0:
        if sh==0:
            for k in range(14): z=((k/14+t*.9)%1)**2; y=410-R+2*R*z*.0+ (410-(410-R))*0; w_=30+R*2*z; Y=410-60+ (R+80)*z; cv2.rectangle(J,P(cx-w_,Y),P(cx+w_,Y+4+26*z),(int(60+90*z),)*3,-1,cv2.LINE_AA,4)
            for s in(-1,1): line(J,[(cx+s*18,350),(cx+s*330,410+R+40)],(200,196,184),5)
        elif sh==1:
            for (u,v,w_) in CIT: x=cx-R+((u*2*R+t*26)%(2*R)); y=410-R+2*R*v; s=22+34*w_; cv2.rectangle(J,P(x,y),P(x+s,y+s),(int(60+110*w_),int(58+100*w_),int(50+80*w_)),-1,cv2.LINE_AA,4)
        elif sh==2:
            for (x,y,r,n,s) in ((cx-80,cy-40,130,14,1),(cx+118,cy+72,90,10,-1.4),(cx+90,cy-140,62,8,-2)):
                th=t*s*1.1+(.2 if s<0 else 0); g_=[(x+(r+(14 if (k//2)%2 else -4))*math.cos(th+k*math.pi/(2*n)),y+(r+(14 if (k//2)%2 else -4))*math.sin(th+k*math.pi/(2*n))) for k in range(4*n)]; line(J,g_,(206,190,150),3,True); circ(J,x,y,r*.3,(150,140,112),3)
        else: J=kb(ph('0167',cy=.25,gain=1.),cl((t-c[2]-1.25*L)/5),1,1.15)
    mk=np.zeros((H,W),np.uint8); circ(mk,cx,cy,R*op,255,-1); im=cv2.add(cv2.multiply(im,cv2.merge([255-mk]*3),scale=1/255.),cv2.multiply(mul(J,a*f),cv2.merge([mk]*3),scale=1/255.))
    circ(im,cx,cy,R*op,col(GOLD,a),3); circ(im,cx,cy,R*op+12,col(DIM,a),1)
    if f<1:
        for k in range(24): th=k*.2618+t*.12; line(im,[(cx+R*.45*op*math.cos(th),cy+R*.45*op*math.sin(th)),(cx+R*.92*op*math.cos(th+.5),cy+R*.92*op*math.sin(th+.5))],col(TEAL,a*(1-f)),1)
        circ(im,cx,cy,R*.42*op,col(WH,a*(1-f)),2)
    caps(im,m,t); return im
def ball(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; a=up(t,.2,.9)*(1-up(t,d-1,1)); y=440
    if t<c[1]-.3:
        a*=1-up(t,c[1]-1.,.6); h=c[0]+1.3; v=430; x=min(960-52,960-52-(h-t)*v); X=960+52+max(0,(t-h))*v*.92; line(im,[(150,y+54),(1770,y+54)],col(DIM,a),1); circ(im,x,y,50,col(TEAL,a),3); circ(im,X,y,50,col(WH,a),3)
        if h<t<h+.5: [line(im,[(960+20*math.cos(q),y-70+20*math.sin(q)),(960+46*math.cos(q),y-70+46*math.sin(q))],col(GOLD,a*(1-(t-h)*2)),2) for q in(-2.3,-1.57,-.84)]
    else:
        s=c[1]; u=ez((t-s-.4)/1.8); r=up(t,s+2.,1.2); fin=up(t,c[3]-.2,2.2)
        circ(im,430,y,50,col(TEAL,a),3); circ(im,1190,y,50,col(WH,a),3)
        for k in range(3):
            q=cl((t-s-.3-k*.35)/1.7); 
            if 0<q<1: cv2.ellipse(im,P(480+650*q,y),(20*16,54*16),0,-70,70,col(TEAL,a),3,cv2.LINE_AA,4)
        glow(1190,y,62,(230,184,98),a*r*(.75+.25*math.sin(t*3)),im)
        for k in range(11):
            th=(k-5)*.2; L=430*fin*(.75+.25*math.sin(k*2.1+1)); 
            if fin>0: P0=(1190+66*math.cos(th),y+66*math.sin(th)); line(im,[P0,(P0[0]+L*math.cos(th),P0[1]+L*math.sin(th))],col(GOLD,a*(.45+.4*math.sin(t*1.5+k)**2)),2); circ(im,P0[0]+L*math.cos(th),P0[1]+L*math.sin(th),6,col(GOLD,a),-1)
    caps(im,m,t); return im
def back(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; a=up(t,.2,1.2)*(1-up(t,d-1,1)); q=up(t,c[1]+1.6,2.6)
    line(im,[(960-90-260*q,130),(960-90-260*q,770)],col(DIM,a),1); line(im,[(960+90+260*q,130),(960+90+260*q,770)],col(DIM,a),1)
    glow(960+30*math.sin(t*.7),440,round(210),(150,112,62),a*q*(.8+.2*math.sin(t*1.5)),im); cv2.ellipse(im,P(960,440),(190*16,262*16),0,-90,-90+360*q,col(WH,a),2,cv2.LINE_AA,4); caps(im,m,t); return im
def exercise(m,t,d):
    im=base(); a=up(t,.1,1.2)*(1-up(t,d-1.4,1.4)); b=up(t,st(m,2)-.2,1.2); p=cl((t-st(m,1))/(d-st(m,1)-1)); glass(im,W/2,p*.96,t,a*(1-.55*b)); T(im,'Now you are inside time.',W/2,450,WH,min(b,a),'serif',110); caps(im,m,t,(2,)); return im
def end(m,t,d):
    im=base(); a=1-up(t,d-2.4,2.2); glow(W/2,380,260,(120,98,56),up(t,.2,2.5)*a*(1+.06*math.sin(t*1.2)),im); T(im,'Next',W/2,350,GOLD,up(t,.8,1.2)*a,'Light',26,tr=8); T(im,'The face',W/2,430,WH,up(t,1.2,1.4)*a,'serif',96)
    T(im,'A film and music by Reeraa',W/2,690,WH,up(t,3.2,1.4)*a,'Light',34); T(im,'DELEUZE AND CINEMA  ·  PART TWO OF SIX',W/2,750,DIM,up(t,3.8,1.4)*a,'Light',19,tr=4); T(im,'Music: Erosion of Silence',W/2,790,DIM,up(t,4.2,1.4)*a,'Light',22); return im
G=globals(); lib.FN={k:G[k] for k in MK}; FN=lib.FN
if __name__=='__main__':
    if sys.argv[1]=='sheet':
        js=[a.split(':') for a in sys.argv[3:]]; R=(len(js)+2)//3; S=np.zeros((R*360,1920,3),np.uint8)
        for i,(k,x) in enumerate(js): S[i//3*360:i//3*360+360,i%3*640:i%3*640+640]=cv2.resize(frame(k,int(float(x)*FPS)),(640,360),interpolation=cv2.INTER_AREA)
        cv2.imwrite(sys.argv[2],S[...,::-1])
    else:
        for key in sys.argv[2:]:
            e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-threads','2','-crf','25','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-vf','scale=out_color_matrix=bt709',f'/tmp/dc2/seg_{key}.mp4'],stdin=subprocess.PIPE)
            for n in range(MK[key]['frames']): e.stdin.write(frame(key,n).tobytes())
            e.stdin.close(); assert e.wait()==0; print(key,flush=True)
