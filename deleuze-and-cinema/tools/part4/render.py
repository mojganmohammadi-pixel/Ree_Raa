import sys; sys.path.insert(0,'/tmp/dc4')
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
def clockf(im,x,y,R,t,a,sec=True):
    circ(im,x,y,R,col(WH,a),3); circ(im,x,y,R*1.05,col(DIM,a),1)
    for k in range(60):
        th=k*math.pi/30; r0=R*(.86 if k%5==0 else .93); line(im,[(x+r0*math.sin(th),y-r0*math.cos(th)),(x+R*.965*math.sin(th),y-R*.965*math.cos(th))],col(WH if k%5==0 else DIM,a),3 if k%5==0 else 1)
    tt=t+38; m_=(8+tt/60)*math.pi/30; h_=(22+8/60)*math.pi/6
    for th,l,w in ((h_,.5,6),(m_,.76,4)): line(im,[(x-R*.08*math.sin(th),y+R*.08*math.cos(th)),(x+R*l*math.sin(th),y-R*l*math.cos(th))],col(WH,a),w)
    if sec: s=math.floor(tt)+ez((tt%1)/.16); th=s*math.pi/30; line(im,[(x-R*.16*math.sin(th),y+R*.16*math.cos(th)),(x+R*.86*math.sin(th),y-R*.86*math.cos(th))],col(GOLD,a),2)
    circ(im,x,y,9,col(GOLD,a),-1)
def title(m,t,d):
    im=base(); a=min(up(t,.3,1.4),1-up(t,d-1.1,1)); glow(W/2,470,300,(74,62,38),a*(1+.05*math.sin(t*1.1)),im); w=560*up(t,.4,2.6); line(im,[(W/2-w,610),(W/2+w,610)],col(GOLD,a),1)
    T(im,'Deleuze and Cinema',W/2,500,WH,min(up(t,.6,1.6),a),'serif',136); T(im,'PART FOUR',W/2,668,GOLD,min(up(t,1.8,1.2),a),'Light',26,tr=12); T(im,'When action breaks',W/2,736,WH,min(up(t,2.4,1.2),a),'Light',42); return im
def man(im,x,y,h,t,a,c,run=1.,load=False):
    f=6*run; L=lambda p,w: line(im,p,c,w); hip=(x,y-h*.48); sh=(x+h*.05*run,y-h*.80); circ(im,x+h*.08*run,y-h*.92,h*.075,c,-1); L([hip,sh],int(h*.07))
    for o in (0,math.pi):
        s=math.sin(t*f+o); k=(hip[0]+h*.20*s+h*.05,y-h*.26); ft=(k[0]-h*.04-h*.14*max(0,-math.cos(t*f+o)),y-h*.02-h*.10*max(0,-math.cos(t*f+o))); L([hip,k],int(h*.05)); L([k,ft],int(h*.045))
        if load: L([(sh[0],sh[1]+h*.05),(x+h*.26,y-h*.58)],int(h*.035))
        else: el=(sh[0]-h*.15*s,y-h*.62); L([(sh[0],sh[1]+h*.03),el],int(h*.035)); L([el,(el[0]+h*.12,y-h*.60-h*.06*s)],int(h*.03))
    if load: rect(im,x+h*.2,y-h*.68,x+h*.42,y-h*.46,c,3)

PP='/mnt/project-files/instagram-antonioni/phone-posts/'
PIAZZA=PP+'71_IMG_5670_bw.jpg'; LAMP=PP+'67_IMG_5699_bw.jpg'
def open(m,t,d):
    im=shade(kb(ph(PIAZZA,cy=.60),t/d,1.0,1.06,0,-24)); im=mul(im,up(t,.1,1.6)*(1-up(t,d-1.2,1.2))); caps(im,m,t); return im
def eye(im,x,y,s,a,c=WH,o=1.):
    line(im,sm([(x-s,y),(x-s*.5,y-s*.42*o),(x,y-s*.55*o),(x+s*.5,y-s*.42*o),(x+s,y)]),col(c,a),2); line(im,sm([(x-s,y),(x-s*.5,y+s*.36*o),(x,y+s*.46*o),(x+s*.5,y+s*.36*o),(x+s,y)]),col(c,a),2)
    if o>.5: circ(im,x,y,s*.33,col(TEAL,a),-1); circ(im,x,y,s*.33,col(c,a),2); circ(im,x,y,s*.14,(6,6,6),-1)
def house(im,x,y,s,a,lit):
    line(im,[(x-s*.6,y+s*.6),(x-s*.6,y-s*.1),(x,y-s*.65),(x+s*.6,y-s*.1),(x+s*.6,y+s*.6)],col(WH,a),2,True)
    if lit>0: glow(x,y+s*.2,round(s*.6),(214,160,76),a*lit,im); poly(im,[(x-s*.17,y+s*.6),(x-s*.17,y+s*.1),(x+s*.17,y+s*.1),(x+s*.17,y+s*.6)],col(GOLD,a*lit))
    line(im,[(x-s*.17,y+s*.6),(x-s*.17,y+s*.1),(x+s*.17,y+s*.1),(x+s*.17,y+s*.6)],col(WH,a),2)
def action(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; L=en(m,1)-c[1]; e=1-up(t,d-.9,.9); S=[c[1]-.1,c[1]+L*.40,c[1]+L*.78,c[2]-.1]
    for i,x in enumerate((330,750,1170,1590)):
        f=up(t,.2+.35*i,1)*e; a=up(t,S[i],.7)*e; y=410; rect(im,x-180,y-150,x+180,y+150,col(DIM,f),2)
        if a>0:
            if i==0: eye(im,x,y,95,a)
            if i==1:
                glow(x,y,60,(214,164,80),a*(.8+.2*math.sin(t*5)),im); circ(im,x,y,34,col(GOLD,a),2)
                for k in range(10): th=k*math.pi/5; line(im,[(x+54*math.cos(th),y+54*math.sin(th)),(x+(84+8*math.sin(t*4+k))*math.cos(th),y+(84+8*math.sin(t*4+k))*math.sin(th))],col(GOLD,a),2)
            if i==2: man(im,x,y+120,220,t,a,col(WH,a),1.25)
            if i==3: house(im,x,y+10,130,a,up(t,S[3]+.5,1.2))
            T(im,['sees','understands','acts','the world changes'][i],x,615,[TEAL,GOLD,WH,GOLD][i],a,'serif',42)
        if i<3:
            b=up(t,S[i+1]-.4,.6)*e; line(im,[(x+186,y),(x+186+48*b,y)],col(GOLD,b),3) if b>0 else 0
            q=t-c[3]
            if q>0:
                u=(q*.55-i*.33)%1.; X=x+420*u; Y=y-150-110*math.sin(u*math.pi); line(im,[(x+420*w,y-150-110*math.sin(w*math.pi)) for w in np.linspace(0,1,30)],col(DIM,up(t,c[3],.8)*e),1); circ(im,X,Y,7,col(GOLD,up(t,c[3],.8)*e),-1)
    caps(im,m,t); return im
def blds(seed,n,x0,x1,hmax):
    r=np.random.RandomState(seed); o=[]; x=x0
    while x<x1:
        w=r.randint(110,230); h=hmax*(.45+.55*r.rand()); k=r.randint(4,7); top=[(x+w*j/k,-h*(1-.42*r.rand()*(j%2 if r.rand()<.7 else 1))) for j in range(k+1)]
        ws=[(x+w*(j+.5)/3,-h*.5*(q+.6)/1.6) for j in range(3) for q in range(int(h*.5//58)) if r.rand()<.8]; o.append((x,w,top,ws)); x+=w+r.randint(8,70)
    return o
FAR=blds(3,0,-200,3600,400); NEAR=blds(8,0,-200,4600,330)
def ruins(im,a,y=700,off=0.,b=None,par=.45):
    for B,k,q,f in ((FAR,par,.42,(20,21,21)),(NEAR,1.,.95,(9,9,9))):
        for x,w,top,ws in B:
            X=x-off*k
            if X>W+20 or X+w<-20: continue
            pts=[(X,y)]+[(px-off*k,y+py) for px,py in top]+[(X+w,y)]; poly(im,pts,tuple(int(BG[i]+(f[i]-BG[i])*a) for i in range(3))); line(im,pts,col((172,168,156),a*q),2 if k==1. else 1)
            for wx,wy in ws: rect(im,wx-off*k-13,y+wy-18,wx-off*k+13,y+wy+18,col((172,168,156),a*q*.7),1)
def stand(im,x,y,h,c,w=1.):
    circ(im,x,y-h*.92,h*.075,c,-1); line(im,[(x,y-h*.82),(x,y-h*.46)],c,max(2,int(h*.10*w)))
    for s in(-1,1): line(im,[(x+s*h*.012,y-h*.48),(x+s*h*.045,y)],c,max(2,int(h*.05*w))); line(im,[(x+s*h*.03,y-h*.79),(x+s*h*.085,y-h*.42)],c,max(2,int(h*.036*w)))
def war(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; e=1-up(t,d-1.2,1.2); a=up(t,c[0]+1.2,2.4)*e; glow(960,560,480,(70,68,62),a,im,sy=.5); ruins(im,a,off=120+t*9)
    line(im,[(0,700),(W,700)],col(DIM,a),1); p=up(t,c[1]+1,1.4)*e; dr=up(t,c[2]+(en(m,2)-c[2])*.5-.3,1.4)*e; x=1290
    if dr>0:
        poly(im,[(x-60,700),(x-60,440),(x+60,440),(x+60,700)],tuple(int(v*dr+9*(1-dr)) for v in (120,150,158))); glow(x,560,110,(120,146,150),dr*.8,im,sy=1.3)
        for k in range(3): X=x-40+((t*9+k*37)%90); cv2.ellipse(im,P(min(X,x+38),490+k*48),(16*16,5*16),0,0,360,tuple(int(9+(v-9)*dr) for v in (206,216,214)),-1,cv2.LINE_AA,4)
        line(im,[(x-60,700),(x-60,440),(x+60,440),(x+60,700)],col(WH,dr),3); line(im,[(x+60,440),(x+128,462),(x+128,722),(x+60,700)],col(WH,dr),2)
    if p>0: glow(760,610,90,(60,58,52),p,im); stand(im,760,702,170,col(WH,p))
    caps(im,m,t); return im
def q1(m,t,d):
    def g(im,t,e): ruins(im,.22*up(t,.1,1.5)*e,y=1075,off=300+t*6); glow(W/2,470,360,(46,42,34),e*up(t,.1,1.5),im,sy=.6)
    return quote(m,t,d,0,['“Situations which we no longer know','how to react to, in spaces which we','no longer know how to describe.”'],'GILLES DELEUZE  ·  CINEMA 2: THE TIME-IMAGE  ·  PREFACE',g)
def lab(im,m,t,a,b,A,B):
    q=min(up(t,a,.9),1-up(t,b,.6)); T(im,A,W/2,440,WH,q,'serif',116); T(im,B,W/2,552,GOLD,q,'Light',24,tr=6)
def edmund(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; e=1-up(t,d-1.3,1.3); lab(im,m,t,.8,c[1]-.7,'Germany Year Zero','ROBERTO ROSSELLINI  ·  1948'); a=up(t,c[1]-.3,1.4)*e
    if a>0:
        v=95; stop=0; off=v*(t-c[1]); glow(960,520,430,(66,64,58),a,im,sy=.55); ruins(im,a,y=690,off=off); line(im,[(0,712),(W,712)],col(DIM,a),2)
        L=en(m,2)-c[2]; k0=c[2]+.7; b0=c[2]+L*.38; b1=en(m,2)+.4; bal=up(t,b0,.6)*(1-up(t,b1,.6)); y=712-22*bal; x=900
        xk=x+36+430*(1-math.exp(-1.2*max(0,t-k0))) - max(0,t-k0)*v*1.0*(t>k0)
        if t>c[2]-1: 
            X=x+36+(k0-t)*v if t<k0 else xk; Y=704-70*abs(math.sin((t-k0)*4))*math.exp(-1.1*(t-k0)) if t>k0 else 704; stone=(X,Y)
        kx0=x+ (b0-t)*v+30; kx1=x+(b1-t)*v+40
        if kx1>-10 and kx0<W: rect(im,kx0,690,kx1,712,col((190,186,172),a),2)
        cc=col(WH,a)
        if t>c[2]-1 and stone[0]>-9: circ(im,stone[0],stone[1]+(2 if t<b0 else 0),8,col(GOLD,a),-1)
        if bal<.5: man(im,x,y,190,t*.9,a,cc,.72)
        else:
            w=.12*math.sin(t*3.2); h=190; hx=x+h*w*.5; sx=x+h*w; circ(im,sx+4,y-h*.92,h*.075,cc,-1); line(im,[(hx,y-h*.46),(sx,y-h*.80)],cc,14); s=math.sin(t*4)
            line(im,[(hx,y-h*.46),(x+h*.12*s,y)],cc,9); line(im,[(hx,y-h*.46),(x-h*.12*s,y-6*abs(s))],cc,9); line(im,[(sx-h*.40,y-h*(.74+w*1.2)),(sx,y-h*.76),(sx+h*.40,y-h*(.74-w*1.2))],cc,7)
    caps(im,m,t); return im
def maid(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; e=1-up(t,d-1.4,1.4); lab(im,m,t,.8,c[1]-.7,'Umberto D','VITTORIO DE SICA  ·  1952'); L=en(m,1)-c[1]; out=1-up(t,c[2]-.5,1.1)
    A=[up(t,c[1]-.2+L*k,.8)*out for k in (0,.33,.70)]
    if A[0]>0:
        a=A[0]; x=400; rect(im,x-150,420,x+150,690,col(WH,a),2); line(im,[(x-170,420),(x+170,420)],col(WH,a),4); rect(im,x-100,500,x+100,640,col(DIM,a),2); glow(x,385,70,(120,150,190),a,im,sy=.7)
        for k in range(7): X=x-66+k*22; h=30+9*math.sin(t*9+k*2); line(im,sm([(X-8,414),(X-5,414-h*.5),(X,414-h),(X+5,414-h*.5),(X+8,414)],6),col((150,184,220),a),2)
    if A[1]>0:
        a=A[1]; x=960; rect(im,x-170,250,x+170,690,col(DIM,a),1)
        for r in range(4): line(im,[(x-170,360+r*82),(x+170,360+r*82)],col((70,68,63),a),1)
        w=cl((t-c[1]-L*.45)/(L*.35))
        for k in range(26):
            u=(k/26+t*.035)%1; X=x-120+240*u+16*math.sin(u*14); Y=640-340*u; wy=280+430*w
            if Y>wy: [circ(im,X+j*6,Y-j*4,3.4,col(WH,a),-1) for j in range(3)]
        for k in range(9): X=x-150+k*37; Y=280+400*w*(.7+.3*math.sin(k*2.1)**2); line(im,[(X,255),(X,Y)],col(TEAL,a*.75),2) if w>0 else 0
    if A[2]>0:
        a=A[2]; x=1520; rect(im,x-85,520,x+85,690,col(WH,a),2); rect(im,x-22,600,x+22,630,col(GOLD,a),2); line(im,sm([(x-70,520),(x-62,460),(x-30,428),(x+30,428),(x+62,460),(x+70,520)]),col(WH,a),2); th=t*2.4; X,Y=x+105*math.cos(th),392+24*math.sin(th); line(im,[(x,428),(x,392),(X,Y)],col(WH,a),4); line(im,[(X,Y),(X,Y-34)],col(GOLD,a),7)
        for k in range(8): u=(t*.7+k/8)%1; circ(im,x-40+k*11,640+50*u,2.4,col(GOLD,a*(1-u)),-1)
    b=up(t,c[2]-.1,1.8)*e
    if b>0:
        n=up(t,c[2]+(en(m,2)-c[2])*.55,2.2); q=1+.012*math.sin(t*1.5); O=(940,430)
        F=lambda p:[(O[0]+(x)*q,O[1]+(y)*q) for x,y in p]; glow(1000,470,130,(220,160,78),b*n*(.75+.2*math.sin(t*1.5)),im)
        line(im,F(sm([(-10,-330),(26,-262),(38,-190),(30,-128),(66,-70),(140,0),(158,70),(118,140),(62,196),(48,330)],12)),col(WH,b),3); line(im,F(sm([(-150,-300),(-176,-200),(-158,-90),(-118,20),(-150,130),(-190,220),(-182,330)],12)),col(WH,b),3); line(im,F(sm([(-96,-230),(-112,-110),(-60,-6),(40,46),(116,62)],12)),col(WH,b*.8),2); circ(im,1000,470,5+2*math.sin(t*1.5),col(GOLD,b*n),-1); im=shade(im)
    caps(im,m,t); return im
def europe(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; e=1-up(t,d-1.1,1.1); L0=en(m,0)-c[0]; f0=c[0]+L0*.52; lab(im,m,t,.6,f0-.5,"Europe ’51",'ROBERTO ROSSELLINI  ·  1952'); a=up(t,f0,1.4)*e
    if a>0:
        dm=1-.45*up(t,c[2]-.3,1.2); A=a*dm; g=np.zeros_like(im); glow(960,470,430,(74,72,66),A,im,sy=.55); w=col((178,174,162),A)
        pts=[(300,690),(300,400)]
        for k in range(6): pts+=[(300+k*160,330),(460+k*160,400)]
        pts+=[(1260,690)]; poly(im,pts,(9,9,9)); line(im,pts,w,2)
        for j,x in enumerate((1330,1450,1570)):
            poly(im,[(x-26,690),(x-18,190+j*40),(x+18,190+j*40),(x+26,690)],(9,9,9)); line(im,[(x-26,690),(x-18,190+j*40),(x+18,190+j*40),(x+26,690)],w,2)
            for k in range(6): u=(t*.10+k/6)%1; circ(im,x+170*u+14*math.sin(u*7+j),180+j*40-140*u,10+40*u,col((110,108,100),A*.7*(1-u)),2)
        for k in range(10): rect(im,340+k*90,470,380+k*90,520,col((178,174,162),A*.6),1)
        rect(im,700,560,860,690,col(GOLD,A),2); poly(im,[(702,562),(858,562),(858,690),(702,690)],(4,4,4))
        line(im,[(0,712),(W,712)],col(DIM,A),1)
        for k in range(11):
            X=1900-(((t*42+k*105))%1155); fd=cl((X-770)/90); 
            if fd>0: stand(im,X,712+3*math.sin(t*5+k),150-0*k,col(WH,A*fd))
        b=up(t,c[2]-.2,1.6)
        if b>0:
            for k in range(15): X=100+k*123; line(im,[(X,0),(X,820*b)],col((205,200,186),a*.8),5)
        im=shade(im)
    T(im,'“I thought I was seeing convicts.”',W/2,440,WH,min(up(t,c[2],.9),1-up(t,c[3]-.4,.8))*e,'serif',84) if False else None
    caps(im,m,t); return im
def q2(m,t,d):
    def g(im,t,e): a=up(t,.1,1.6)*e; eye(im,960,470,720,.24*a,o=1-.96*(1-min(1,abs(((t+1.2)%5.2)-.15)/.15))); 
    return quote(m,t,d,0,['“This is a cinema of the seer','and no longer of the agent.”'],'GILLES DELEUZE  ·  CINEMA 2: THE TIME-IMAGE',g)
def chair(im,x,y,s,a,c=WH,br=0.,t=0.,w=3):
    S=[[(-.36,0),(-.36,-1.25)],[(-.36,-1.25),(.0,-1.32)],[(.0,-1.32),(.0,-.72)],[(-.36,-.62),(.0,-.72)],[(.0,-.72),(.52,-.62)],[(-.36,-.62),(.16,-.50)],[(.16,-.50),(.52,-.62)],[(.16,-.50),(.16,.10)],[(.52,-.62),(.52,-.04)],[(-.36,-1.0),(.0,-1.08)]]
    for k,(p,q) in enumerate(S):
        dx=br*math.cos(k*2.4)*1.3; dy=br*(math.sin(k*2.4)*.9-.1)+br*.04*math.sin(t+k); th=br*math.sin(k*1.7)*1.2; mx,my=(p[0]+q[0])/2,(p[1]+q[1])/2
        R=[(mx+dx+(u-mx)*math.cos(th)-(v-my)*math.sin(th),my+dy+(u-mx)*math.sin(th)+(v-my)*math.cos(th)) for u,v in (p,q)]; line(im,[(x+s*u,y+s*v) for u,v in R],col(c,a),w)
def seer(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; e=1-up(t,d-1.3,1.3); L1=en(m,1)-c[1]; L3=en(m,3)-c[3]
    a=up(t,.2,1)*(1-up(t,c[1]-.5,.7)); eye(im,960,400,200,a,o=1-.96*(1-min(1,abs(((t+.6)%4)-.15)/.15))) if a>0 else None
    h=up(t,c[1]+L1*.35,.9); r=up(t,c[1]+L1*.68,.9); br=1.1*ez((t-c[2]-.5)/3.); k=1-up(t,c[3]-.6,1.1)
    if h*k>0: chair(im,600,640,260,h*k,br=br,t=t)
    if r*k>0:
        a=r*k; hx,hy=1330,330; line(im,[(1010,330),(1680,330)],col(DIM,a),1)
        for q in(-1,1): line(im,[(hx+q*8+br*q*60,hy),(hx+q*250+br*q*160,680+br*30)],col(WH,a),3)
        for j in range(7): u=((j/7+t*.05)%1)**2; line(im,[(hx+br*90*math.sin(j*2),hy+350*u),(hx+br*90*math.sin(j*2+1),hy+350*min(1,u+.05+.05*u))],col(GOLD,a),2+int(3*u))
    if t>c[3]-.6:
        S=[(c[3]-.6,ph('0120',False,cy=.30,gain=1.15,sat=.95)),(c[3]+L3*.74,ph('0127',cy=.45,gain=.95))]
        i=max(j for j,s in enumerate(S) if t>=s[0]); s=S[i]; im=shade(mul(kb(s[1],cl((t-s[0])/(d-s[0])),1,1.07),up(t,c[3]-.6,1.3)*e))
    caps(im,m,t); return im
def places(m,t,d):
    c=[x[0]-.35 for x in m['caps']]
    S=[(0,ph('0140',cy=.45,gain=.95)),(c[1],ph('0163',cy=.55,gain=.92)),(c[2],ph('0167',cy=.86,gain=.95)),(c[3],ph('0147',cy=.62)),(c[4],ph('0168',cy=.42,gain=.92)),(c[5],ph('0123',cy=.55,cx=.3,zoom=1.5,gain=.9)),(c[6],ph('0141',cy=.45,gain=1.))]
    i=max(k for k,s in enumerate(S) if t>=s[0]); s=S[i]; n=S[i+1][0] if i+1<len(S) else d; A=kb(s[1],(t-s[0])/(n-s[0]),1,1.06)
    if i: 
        x=ez((t-s[0])/.5); A=mix(kb(S[i-1][1],1,1,1.06),A,x) if x<1 else A
    im=shade(mul(A,up(t,0,1)*(1-up(t,d-1.4,1.4)))); q=min(up(t,c[5]+.5,1),1-up(t,c[6]-.4,.7)); 
    if q>0: im=mul(im,1-.5*q); T(im,'any-space-whatever',W/2,430,WH,q,'serif',110)
    caps(im,m,t); return im
def sit(im,x,y,h,c,back=True):
    poly(im,sm([(x-h*.34,y),(x-h*.33,y-h*.30),(x-h*.22,y-h*.50),(x-h*.07,y-h*.56),(x+h*.07,y-h*.56),(x+h*.22,y-h*.50),(x+h*.33,y-h*.30),(x+h*.34,y)],8),(7,7,7)); line(im,sm([(x-h*.34,y),(x-h*.33,y-h*.30),(x-h*.22,y-h*.50),(x-h*.07,y-h*.56),(x-h*.06,y-h*.62)],8),c,2); line(im,sm([(x+h*.34,y),(x+h*.33,y-h*.30),(x+h*.22,y-h*.50),(x+h*.07,y-h*.56),(x+h*.06,y-h*.62)],8),c,2)
    cv2.ellipse(im,P(x,y-h*.76),(int(h*.115*16),int(h*.145*16)),0,0,360,(7,7,7),-1,cv2.LINE_AA,4); cv2.ellipse(im,P(x,y-h*.76),(int(h*.115*16),int(h*.145*16)),0,0,360,c,2,cv2.LINE_AA,4)
def walk(m,t,d):
    c=[x[0]-.35 for x in m['caps']]; L=en(m,1)-c[1]
    S=[(0,ph(PP+'51_IMG_5669_bw.jpg',cy=.30)),(c[1]+L*.45,ph(PIAZZA,cy=.80,cx=.0,zoom=1.5)),(c[2],ph('0182',cy=.4,gain=.95)),(c[3],ph('0161',cy=.45,gain=.85))]
    i=max(k for k,s in enumerate(S) if t>=s[0]); s=S[i]; n=S[i+1][0] if i+1<len(S) else d; f=lambda j,p: kb(S[j][1],p,1.02,1.13,(-60,50,-60,40)[j],-10)
    A=f(i,(t-s[0])/(n-s[0])); x=ez((t-s[0])/.6)
    if i and x<1: A=mix(f(i-1,1),A,x)
    im=shade(mul(A,up(t,0,1)*(1-up(t,d-1.4,1.4)))); caps(im,m,t); return im
def ozu(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; e=1-up(t,d-1.5,1.5); lab(im,m,t,.8,c[1]-.6,'Tokyo Story','YASUJIRO OZU  ·  1953'); a=up(t,c[1]-.2,1.5); z=up(t,c[3]+(en(m,3)-c[3])*.25,2.0)
    if a>0 and z<1:
        x0,y0,x1,y1=430,120,1490,640; g=np.full((y1-y0,x1-x0,3),0,np.uint8); yy_=np.linspace(0,1,y1-y0)[:,None,None]; g[:]=(np.array((60,70,72))*(1-yy_)+np.array((104,96,78))*yy_).astype(np.uint8); im[y0:y1,x0:x1]=mix(im[y0:y1,x0:x1],g,a); C=lambda v:col(v,a)
        for k,(yb,h,cc) in enumerate(((370,70,(48,56,57)),(390,40,(36,42,43)))): pts=[(x,yb-h*(.55+.45*math.sin(x/(170-k*50)+k*2))) for x in range(x0,x1+1,20)]; poly(im,pts+[(x1,400),(x0,400)],C(cc))
        poly(im,[(x0,400),(x1,400),(x1,y1),(x0,y1)],C((44,53,55)))
        for k in range(16): Y=412+k*k*.95; L=30+k*9; X=x0+60+(k*211+t*(8+k))%(x1-x0-160-L); line(im,[(X,Y),(X+L,Y)],C((120,126,120)),1)
        bt=(t-c[2]+1.4)/(c[3]+4-c[2]); X=x0-90+(x1-x0+180)*cl(bt)
        if 0<bt<1:
            M=im[y0:y1,x0:x1].copy(); Z=im.copy(); poly(Z,[(X-74,436),(X+82,432),(X+58,464),(X-62,464)],C((14,16,16))); poly(Z,[(X-34,436),(X-34,408),(X+16,408),(X+16,434)],C((206,198,178))); line(Z,[(X+34,434),(X+34,372)],C((14,16,16)),3)
            for k in range(6): line(Z,[(X-80-k*26,468+k*3),(X-60-k*26+20,468+k*3)],C((170,172,160)),1)
            for k in range(5): u=(t*.2+k/5)%1; circ(Z,X+34-90*u,366-34*u,4+12*u,C((120,124,120)),1)
            im[y0:y1,x0:x1]=Z[y0:y1,x0:x1]
        w=C((150,144,130)); rect(im,x0,y0,x1,y1,w,4); [line(im,[(X_,y0),(X_,y1)],w,3) for X_ in (x0+353,x0+706)]
        for k in range(3): Y=700+k*k*40; line(im,[(x0-160-k*90,Y),(x1+160+k*90,Y)],C((80,77,69)),1)
        sit(im,1240,770,330,C((190,186,172))); glow(1240,400,10,(0,0,0),0,im)
        im=shade(im)
    if z>0: im=mix(im,shade(kb(ph('0177',False,cy=.2,gain=1.45,sat=1.),cl((t-c[3])/(d-c[3])),1,1.06)),z)
    im=mul(im,e); caps(im,m,t); return im
def avventura(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; e=1-up(t,d-1.5,1.5); lab(im,m,t,.8,c[0]+(en(m,0)-c[0])*.62,'L’Avventura','MICHELANGELO ANTONIONI  ·  1960'); s0=c[0]+(en(m,0)-c[0])*.62+.5; a=up(t,s0,1.2)*e
    if a>0:
        C=lambda v,k=1.: col(v,a*k); glow(960,380,430,(70,76,78),a,im,sy=.5); line(im,[(0,470),(W,470)],C((130,134,130)),1)
        for k in range(26):
            Y=480+(k**1.55)*2.3; L=40+k*9; 
            for j in range(3): X=(k*337+j*700+t*(5+k*1.1))%(W+300)-200; line(im,sm([(X,Y),(X+L/2,Y-3-2*math.sin(t+k)),(X+L,Y)],5),C(TEAL,.7),1)
        I=[(470,560),(520,500),(610,470),(670,390),(740,372),(800,318),(880,300),(960,330),(1010,322),(1090,386),(1180,404),(1250,470),(1370,506),(1440,560)]; poly(im,I+[(1300,590),(960,602),(620,590)],C((24,24,22))); line(im,I,C(WH),2)
        for k in range(12): x=600+k*66; line(im,[(x,540-60*abs(math.sin(k*1.9))),(x+34,560-20*abs(math.cos(k)))],C(DIM),1)
        def gy(x): 
            for (p,q),(r,s) in zip(I,I[1:]):
                if p<=x<=r: return q+(s-q)*(x-p)/(r-p)
            return 560
        an=1-up(t,s0+1.5,3.0); 
        if an>0: 
            glow(925,250,40,(200,150,74),a*an*.6,im); stand(im,925,gy(925),92,tuple(int(BG[i]+(GOLD[i]-BG[i])*a*an) for i in range(3)))
        s=up(t,c[1]-.2,1.)*(1); go=cl((t-c[3]-1.5)/9)
        if s>0:
            P0=[(640,30),(1130,-26),(1300,20)]
            for k,(x,v) in enumerate(P0):
                X=x+v*math.sin((t-c[1])*.35+k)*(1-go); 
                if k<2: X=X+((1180+k*46)-X)*ez(go)
                fd=1. if k<2 else 1-ez(go); stand(im,X,gy(X),84,tuple(int(BG[i]+(WH[i]-BG[i])*a*s*fd) for i in range(3))) if fd>.05 else 0
                if t<c[3]:
                    for j in range(3):
                        u=((t-c[1])*.32+j/3+k*.21)%1; circ(im,X,gy(X)-78,18+150*u,C(GOLD,.45+.4*(1-u)),1) if u*1.15<1-up(t,c[2]-.2,2.4) else 0
        im=shade(im)
    caps(im,m,t); return im
def q3(m,t,d):
    def g(im,t,e):
        a=up(t,.1,1.6)*e; glow(W/2,470,360,(52,45,32),a,im,sy=.6); chair(im,960,690,430,.18*a,w=2)
    return quote(m,t,d,0,['“Tiredness and waiting, even despair','are the attitudes of the body.”'],'GILLES DELEUZE  ·  CINEMA 2: THE TIME-IMAGE',g)
def body(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; e=1-up(t,d-1.3,1.3); a=up(t,.2,1.2); L=en(m,1)-c[1]; z=up(t,c[3]-.5,1.8)
    if z<1:
        b=up(t,c[1]-.1,1.2); f=up(t,c[1]+L*.52,1.2); x,y=960,690
        for sg,q,cc in((-1,b,TEAL),(1,f,GOLD)):
            for k in range(6):
                if q>0: u=((k/6)+(-sg)*0+(t*.05 if sg<0 else -t*.05))%1; R=130+620*u; an=np.linspace(-1.05,1.05,40); line(im,[(x+sg*R*math.cos(v),430+R*.52*math.sin(v)) for v in an],col(cc,a*q*(1-u)*min(1,u*6)*.85),2)
        T(im,'before',430,430,TEAL,up(t,c[2]-.1,.8)*(1-z),'serif',58); T(im,'after',1490,430,GOLD,up(t,c[2]+.8,.8)*(1-z),'serif',58)
        glow(x+20,470,170,(84,72,50),a,im,sy=1.2); chair(im,x-40,y,250,a*.75,c=(160,156,145)); w=col(WH,a); br=3*math.sin(t*1.3)
        circ(im,x+26,300+br,38,w,3); line(im,sm([(x+4,338+br),(x-34,396+br),(x-38,470+br*.5),(x-24,528)],10),w,16); line(im,sm([(x-24,530),(x+60,516),(x+118,520)],8),w,17); line(im,[(x+118,520),(x+126,612),(x+118,694)],w,14); line(im,[(x+118,694),(x+158,696)],w,11); line(im,sm([(x-26,392+br),(x+18,462+br*.6),(x+88,500)],8),w,10)
    if z>0: im=mix(im,shade(kb(ph(LAMP,cy=.72,cx=1.,zoom=1.75,gain=.92),cl((t-c[3])/(d-c[3])),1.0,1.07,30,0)),z)
    im=mul(im,e); caps(im,m,t); return im
def today(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; e=1-up(t,d-1.3,1.3); z=up(t,c[2]-.5,1.8); a=up(t,.1,.6)
    if z<1:
        for k in range(46):
            s=.15+k*.17; q=t-s
            if q<0: continue
            x=130+(k*389)%1660; y=110+(k*233)%640; g=1+.25*math.exp(-q*6)*math.cos(q*18); r=k%5; cc=[(196,82,64),TEAL,GOLD,WH,(120,118,110)][r]; A=a*min(1,q*6)*(1-.35*cl(q/5)); C=col(cc,A); hw,hh=88*g,40*g
            poly(im,[(x-hw,y-hh),(x+hw,y-hh),(x+hw,y+hh),(x-hw,y+hh)],col((30,29,27),A)); rect(im,x-hw,y-hh,x+hw,y+hh,C,2)
            if r==0: line(im,sm([(x,y+20),(x-26,y-4),(x-20,y-20),(x-6,y-18),(x,y-8),(x+6,y-18),(x+20,y-20),(x+26,y-4),(x,y+20)],6),C,2)
            elif r==1: [circ(im,x+j*24,y,5+2*math.sin(t*7+j),C,-1) for j in(-1,0,1)]
            elif r==2: T(im,'?',x,y,cc,A,'serif',46)
            elif r==3: line(im,[(x-16,y),(x-4,y+12),(x+20,y-14)],C,3)
            else: [line(im,[(x-60,y-12+j*12),(x+50-j*26,y-12+j*12)],C,2) for j in range(3)]
    im=shade(im)
    if z>0: im=mix(im,shade(kb(ph('0179',False,cy=.30,gain=1.35,sat=1.),cl((t-c[2])/(d-c[2])),1,1.07)),z)
    im=mul(im,e); caps(im,m,t); return im
def exercise(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; e=1-up(t,d-1.6,1.6); a=up(t,.2,1.2); z=up(t,c[3]+(en(m,3)-c[3])*.55,3.2)
    if z<1:
        k=a*(1-z); glow(960,420,430,(54,50,42),k,im,sy=.5); line(im,[(0,700),(W,700)],col(DIM,k),1); clockf(im,960,230,84,t,k)
        for i in range(6): chair(im,330+i*250,690,170,k*(.85),c=GOLD if i==2 else WH,w=2)
        p=min(up(t,c[1],.6),1-up(t,c[1]+(en(m,1)-c[1])*.75,1.6)); 
        if p>0: rect(im,1620,330,1720,510,col(TEAL,p*k),3); glow(1670,420,60,(70,110,112),p*k,im); line(im,[(1655,494),(1685,494)],col(TEAL,p*k),3)
    if z>0: im=mix(im,shade(kb(ph('0175',False,cy=.30,gain=1.08,sat=1.),cl((t-c[3])/(d-c[3])),1.,1.09,0,-30)),z)
    im=mul(im,e); caps(im,m,t); return im
def end(m,t,d):
    im=base(); a=1-up(t,d-2.4,2.2); glow(W/2,380,260,(120,98,56),up(t,.2,2.5)*a*(1+.06*math.sin(t*1.2)),im); T(im,'Next',W/2,350,GOLD,up(t,.8,1.2)*a,'Light',26,tr=8); T(im,'The crystal of time',W/2,430,WH,up(t,1.2,1.4)*a,'serif',96)
    T(im,'A film and music by Reeraa',W/2,690,WH,up(t,3.2,1.4)*a,'Light',34); T(im,'DELEUZE AND CINEMA  ·  PART FOUR OF SIX',W/2,750,DIM,up(t,3.8,1.4)*a,'Light',19,tr=4); T(im,'Music: Erosion of Silence',W/2,790,DIM,up(t,4.2,1.4)*a,'Light',22); return im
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
            e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-threads','2','-crf','25','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-vf','scale=out_color_matrix=bt709',f'/tmp/dc4/seg_{key}.mp4'],stdin=subprocess.PIPE)
            for n in range(MK[key]['frames']): e.stdin.write(frame(key,n).tobytes())
            e.stdin.close(); assert e.wait()==0; print(key,flush=True)
