import sys; sys.path.insert(0,'/tmp/dc5')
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
    T(im,'Deleuze and Cinema',W/2,500,WH,min(up(t,.6,1.6),a),'serif',136); T(im,'PART FIVE',W/2,668,GOLD,min(up(t,1.8,1.2),a),'Light',26,tr=12); T(im,'The crystal of time',W/2,736,WH,min(up(t,2.4,1.2),a),'Light',42); return im
def man(im,x,y,h,t,a,c,run=1.,load=False):
    f=6*run; L=lambda p,w: line(im,p,c,w); hip=(x,y-h*.48); sh=(x+h*.05*run,y-h*.80); circ(im,x+h*.08*run,y-h*.92,h*.075,c,-1); L([hip,sh],int(h*.07))
    for o in (0,math.pi):
        s=math.sin(t*f+o); k=(hip[0]+h*.20*s+h*.05,y-h*.26); ft=(k[0]-h*.04-h*.14*max(0,-math.cos(t*f+o)),y-h*.02-h*.10*max(0,-math.cos(t*f+o))); L([hip,k],int(h*.05)); L([k,ft],int(h*.045))
        if load: L([(sh[0],sh[1]+h*.05),(x+h*.26,y-h*.58)],int(h*.035))
        else: el=(sh[0]-h*.15*s,y-h*.62); L([(sh[0],sh[1]+h*.03),el],int(h*.035)); L([el,(el[0]+h*.12,y-h*.60-h*.06*s)],int(h*.03))
    if load: rect(im,x+h*.2,y-h*.68,x+h*.42,y-h*.46,c,3)

PP='/mnt/project-files/instagram-antonioni/phone-posts/'
PIAZZA=PP+'71_IMG_5670_bw.jpg'; LAMP=PP+'67_IMG_5699_bw.jpg'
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
def eye(im,x,y,s,a,c=WH,o=1.):
    line(im,sm([(x-s,y),(x-s*.5,y-s*.42*o),(x,y-s*.55*o),(x+s*.5,y-s*.42*o),(x+s,y)]),col(c,a),2); line(im,sm([(x-s,y),(x-s*.5,y+s*.36*o),(x,y+s*.46*o),(x+s*.5,y+s*.36*o),(x+s,y)]),col(c,a),2)
    if o>.5: circ(im,x,y,s*.33,col(TEAL,a),-1); circ(im,x,y,s*.33,col(c,a),2); circ(im,x,y,s*.14,(6,6,6),-1)
def stand(im,x,y,h,c,w=1.):
    circ(im,x,y-h*.92,h*.075,c,-1); line(im,[(x,y-h*.82),(x,y-h*.46)],c,max(2,int(h*.10*w)))
    for s in(-1,1): line(im,[(x+s*h*.012,y-h*.48),(x+s*h*.045,y)],c,max(2,int(h*.05*w))); line(im,[(x+s*h*.03,y-h*.79),(x+s*h*.085,y-h*.42)],c,max(2,int(h*.036*w)))
def lab(im,m,t,a,b,A,B):
    q=min(up(t,a,.9),1-up(t,b,.6)); T(im,A,W/2,440,WH,q,'serif',116); T(im,B,W/2,552,GOLD,q,'Light',24,tr=6)
def chair(im,x,y,s,a,c=WH,br=0.,t=0.,w=3):
    S=[[(-.36,0),(-.36,-1.25)],[(-.36,-1.25),(.0,-1.32)],[(.0,-1.32),(.0,-.72)],[(-.36,-.62),(.0,-.72)],[(.0,-.72),(.52,-.62)],[(-.36,-.62),(.16,-.50)],[(.16,-.50),(.52,-.62)],[(.16,-.50),(.16,.10)],[(.52,-.62),(.52,-.04)],[(-.36,-1.0),(.0,-1.08)]]
    for k,(p,q) in enumerate(S):
        dx=br*math.cos(k*2.4)*1.3; dy=br*(math.sin(k*2.4)*.9-.1)+br*.04*math.sin(t+k); th=br*math.sin(k*1.7)*1.2; mx,my=(p[0]+q[0])/2,(p[1]+q[1])/2
        R=[(mx+dx+(u-mx)*math.cos(th)-(v-my)*math.sin(th),my+dy+(u-mx)*math.sin(th)+(v-my)*math.cos(th)) for u,v in (p,q)]; line(im,[(x+s*u,y+s*v) for u,v in R],col(c,a),w)

PP='/mnt/project-files/instagram-antonioni/phone-posts/'
PIAZZA=PP+'71_IMG_5670_bw.jpg'; ARC=PP+'51_IMG_5669_bw.jpg'
NOWP=lambda: ph('0179',False,cy=.30,gain=1.35,sat=1.); PAST=lambda: ph('0178',cy=.30,gain=1.)
def soft(M,k=2): return cv2.resize(cv2.GaussianBlur(cv2.resize(M,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),k),(W,H)) if k else M
def comp(im,A,M): 
    M=cv2.merge([M]*3); return cv2.add(cv2.multiply(im,255-M,scale=1/255.),cv2.multiply(A,M,scale=1/255.))
def crystal(im,cx,cy,R,t,a,A,B,lines=1.):
    "a turning gem: its facets show two photographs, seen from different angles"
    if a<=0: return im
    n=6; O=[(cx+R*math.cos(k*math.pi/3+t*.13)*(1+.0*k),cy+R*.98*math.sin(k*math.pi/3+t*.13)) for k in range(n)]; I=[(cx+R*.5*math.cos((k+.5)*math.pi/3+t*.13+.22*math.sin(t*.4)),cy+R*.5*math.sin((k+.5)*math.pi/3+t*.13+.22*math.sin(t*.4))) for k in range(n)]
    F=[I]+[[O[k],O[(k+1)%n],I[k]] for k in range(n)]+[[O[k],I[k-1],I[k]] for k in range(n)]
    X=int(max(0,cx-R-4)),int(max(0,cy-R-4)),int(min(W,cx+R+4)),int(min(H,cy+R+4)); x0,y0,x1,y1=X; roi=im[y0:y1,x0:x1]; out=np.zeros_like(roi); w,h=x1-x0,y1-y0
    for i,f in enumerate(F):
        fx=sum(p[0] for p in f)/len(f); fy=sum(p[1] for p in f)/len(f); S=A if i==0 or i%2 else B; z=(.62 if i==0 else .50+.05*math.sin(i*2)); th=0 if i==0 else .5*math.sin(i*1.7)+.05*math.sin(t*.5+i); sg=-1 if i%3==1 else 1
        u,v=(1056,560) if i==0 else (1056+520*math.cos(i*2.1+t*.06),560+180*math.sin(i*1.3)); c,s=math.cos(th)*z,math.sin(th)*z
        m=np.float32([[sg*c,-s,0],[sg*s,c,0]]); m[0,2]=fx-x0-(m[0,0]*u+m[0,1]*v); m[1,2]=fy-y0-(m[1,0]*u+m[1,1]*v)
        T_=cv2.warpAffine(S,m,(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); M=np.zeros((h,w),np.uint8); poly(M,[(p-x0,q-y0) for p,q in f],255); k_=1. if i==0 else .72+.25*math.sin(i*1.9+t*.7); out=cv2.add(out,cv2.bitwise_and(mul(T_,k_),cv2.merge([M]*3)))
    G=np.zeros((h,w),np.uint8); poly(G,[(p-x0,q-y0) for p,q in O],255); G=cv2.merge([mul(G,a)]*3); roi[:]=cv2.add(cv2.multiply(roi,255-G,scale=1/255.),cv2.multiply(out,G,scale=1/255.))
    c=col(WH,a*lines)
    for f in F: line(im,f,c,1,True)
    line(im,O,c,2,True); return im
def open(m,t,d):
    c=[x[0] for x in m['caps']]; p=t/d; A=kb(PAST(),p,1,1.06); B=kb(NOWP(),p,1,1.06); x=up(t,c[1]-.5,2.); im=mix(A,B,x); q=up(t,c[2]-.6,1.6)
    if q>0: # the lake divides: before on the left, now on the right
        X=W*(.5+.10*math.sin((t-c[2])*.7)); M=np.zeros((H,W),np.uint8); M[:,:int(X)]=255; im=comp(im,mix(B,A,q),M); line(im,[(X,0),(X,H)],tuple(int(v*q+(1-q)*60) for v in WH),1) if q>.3 else 0
    im=shade(mul(im,up(t,.1,1.6)*(1-up(t,d-1.2,1.2)))); caps(im,m,t); return im
def recall(m,t,d):
    c=[x[0] for x in m['caps']]; e=1-up(t,d-1,1); im=mul(kb(ph(PIAZZA,cy=.6),t/d,1,1.05),.75*up(t,.1,1)*(1-.65*up(t,c[1]+.5,2.5))); im=shade(im); q=up(t,c[1]+1.,2.6)
    im=crystal(im,W/2,410,300*(.6+.4*q),t,q,NOWP(),PAST()); im=mul(im,e); caps(im,m,t); return im
def line_(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; L=en(m,1)-c[1]; e=1-up(t,d-.9,.9); u=up(t,c[0]-.2,2.2); y=430
    if u>0: line(im,[(W/2-760*u,y),(W/2+760*u,y)],col(WH,.8*e),2)
    a=up(t,c[1]-.1,.8)*e; b=up(t,c[1]+L*.28,.8)*e; n=up(t,c[1]+L*.62,.8)*e
    T(im,'past',470,y-70,TEAL,a,'serif',64); T(im,'future',1450,y-70,GOLD,b,'serif',64)
    for k in range(14):
        X=960-60-k*50; circ(im,X,y,5,col(TEAL,a*(1-k/18)),-1); circ(im,1920-X,y,5,col(GOLD,b*(1-k/18)),2)
    pul=.8+.2*math.sin(t*3); q=up(t,c[2],1.2); glow(960,y,60,(230,222,200),n*pul*(1-.4*q),im); circ(im,960,y,11*(1-.75*q),col(WH,n),-1) if n>0 else 0; T(im,'now',960,y-90-20*q,WH,n,'serif',72)
    if q>0: T(im,'?',960,y+140,WH,up(t,c[2]+2.,1)*e,'serif',150)
    caps(im,m,t); return im
def split(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; L=en(m,2)-c[2]; e=1-up(t,d-1.2,1.2); a=up(t,.3,1.2)*e; q=up(t,c[1]-.2,1.4); ox,oy=960,400
    r=np.random.RandomState(5); fu=max(.25*q,up(t,c[2],1.2)); pa=max(.25*q,up(t,c[2]+L*.38,1.2))
    if q>0:
        for k in range(90):
            z=(r.rand()+t*(.20+.12*r.rand()))%1; sp=r.randn()*.30; X=ox+z*900; Y=oy-(z**1.35)*260+sp*z*300; b=a*fu*math.sin(math.pi*min(1,z*1.1))
            if b>.06: circ(im,X,Y,2+2.4*z,col(GOLD,b),-1)
        for k in range(90):
            z=(r.rand()+t*(.10+.05*r.rand()))%1; sp=r.randn()*.35; X=ox-(z**.8)*640+sp*z*260; Y=oy+z**1.8*330; b=a*pa*math.sin(math.pi*min(1,.12+z*.8)); 
            if b>.06: circ(im,X,Y,2.4,col(TEAL,b),-1)
        for k in range(6): line(im,[(150+k*22,752-k*17),(840-k*52,752-k*17)],col(TEAL,a*up(t,c[2]+L*.62+k*.35,.9)*(.9-.11*k)),2)
    n=.85+.15*math.sin(t*2.6); glow(ox,oy,56,(170,164,148),a*n,im); sh=(9*q); circ(im,ox+sh,oy-sh*.4,20,col(GOLD if q>.02 else WH,a),2); circ(im,ox-sh,oy+sh*.4,20,col(TEAL if q>.02 else WH,a),2); circ(im,ox,oy,8,col(WH,a),-1)
    T(im,'already past, and still here',960,190,WH,min(up(t,c[0]+(en(m,0)-c[0])*.55,1),1-up(t,c[1]-.4,.8)),'serif',64); im=shade(im); caps(im,m,t); return im
def q1(m,t,d):
    def g(im,t,e): crystal(im,W/2,470,430,t,.26*up(t,.1,1.6)*e,NOWP(),PAST(),.8)
    return quote(m,t,d,0,['“Time consists of this split, and it is this,','it is time, that we see in the crystal.”'],'GILLES DELEUZE  ·  CINEMA 2: THE TIME-IMAGE',g)
def glass(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; e=1-up(t,d-1.2,1.2); a=up(t,.2,1)*e; L3=en(m,3)-c[3]; z=up(t,c[4]-.5,1.6); f1=up(t,c[1]-.3,1.)*a*(1-z); s=up(t,c[2]-.1,1.2); 
    T(im,'What is a crystal?',W/2,430,WH,a*(1-up(t,c[1]-.7,.6)),'serif',104)
    if f1>0:
        side=1-s
        if side>0: # one body, one image
            A=f1*side; rect(im,1080,180,1400,700,col(WH,A),3); glow(1240,440,170,(52,74,76),A,im,sy=1.4); stand(im,760,690,400,col(WH,A)); b=up(t,c[1]+(en(m,1)-c[1])*.6,1)*A; stand(im,1240,660,340,col(TEAL,b))
            T(im,'actual',760,770,WH,up(t,c[1]+3,1)*A,'serif',44); T(im,'virtual',1240,770,TEAL,b,'serif',44)
        if s>0:
            n=1+int(up(t,c[3],L3*.7)*11); 
            for k in range(n,-1,-1):
                q=.80**(k+ (0)); X=960+70*math.sin(t*.35)*(1-q); Y=430; w_,h_=760*q,330*q; A=f1*s*(.35+.65*q); cc=[WH,TEAL,GOLD][k%3]; rect(im,X-w_,Y-h_,X+w_,Y+h_,col(cc,A),2)
            glow(960+70*math.sin(t*.35),430,90,(220,204,160),f1*s*up(t,c[3],4),im)
            for k in range(n,-1,-1):
                q=.80**k; X=960+70*math.sin(t*.35)*(1-q)+(-1)**k*330*q; stand(im,X,430+300*q,330*q,col([WH,TEAL][k%2],f1*s*(.35+.65*q)))
    if z>0: glow(960,410,420,(62,56,42),z*a,im,sy=.8); im=crystal(im,960,410,330,t,z*e,NOWP(),PAST())
    caps(im,m,t); return im
def kane(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; L=en(m,0)-c[0]; L2=en(m,2)-c[2]; e=1-up(t,d-1.4,1.4); lab(im,m,t,.8,c[0]+L*.42,'Citizen Kane','ORSON WELLES  ·  1941'); a=up(t,c[0]+L*.42+.4,1.2)*e; fall=c[1]+(en(m,1)-c[1])*.75; back=c[2]-.2
    if a>0:
        if t<fall: y=430; R=210; A=a
        elif t<back: q=(t-fall)/.9; y=430+700*q*q; R=210; A=a*(1-cl(q-.6)*2.2); A=max(A,0)
        else: y=410; R=230+380*ez((t-c[2]-L2*.42)/(L2*.55)); A=up(t,back,1.6)*e
        x=960
        if A>0.01:
            g=np.zeros_like(im); glow(x,y,round(R*.9/8)*8,(74,92,100),A,g); im=cv2.add(im,g); S=im.copy(); k=R/210; gy=y+70*k; C=lambda v,b=1.: tuple(int(BG[i]+(v[i]-BG[i])*min(1,A*b)) for i in range(3))
            poly(S,[(x-R,gy+10*k)]+[(x+u*R,gy-14*k*math.sin(u*3+1)) for u in np.linspace(-1,1,20)]+[(x+R,y+R),(x-R,y+R)],C((176,184,186)))
            hx=x-10*k; poly(S,[(hx-70*k,gy+4*k),(hx-70*k,gy-54*k),(hx,gy-104*k),(hx+70*k,gy-54*k),(hx+70*k,gy+4*k)],C((22,22,21))); line(S,[(hx-84*k,gy-46*k),(hx,gy-106*k),(hx+84*k,gy-46*k)],C((230,234,232)),max(3,int(6*k))); poly(S,[(hx-18*k,gy-36*k),(hx+16*k,gy-36*k),(hx+16*k,gy-8*k),(hx-18*k,gy-8*k)],C((224,172,88)))
            for j in(-1,1): line(S,[(x+j*130*k,gy),(x+j*130*k,gy-90*k)],C((60,58,54)),max(2,int(4*k))); [line(S,[(x+j*130*k,gy-(30+18*w)*k),(x+j*130*k+s_*(34-6*w)*k,gy-(54+18*w)*k)],C((60,58,54)),2) for w in range(3) for s_ in(-1,1)]
            r=np.random.RandomState(9)
            for j in range(110): u,v,sp,sz=r.rand(4); X=x-R+2*R*((u+.03*math.sin(t+j))%1); Y=y-R+2*R*((v+t*(.05+.07*sp))%1); circ(S,X,Y,(1.4+2.4*sz)*k**.5,C((236,240,240)),-1)
            M=np.zeros((H,W),np.uint8); circ(M,x,y,R,255,-1); im=comp(im,S,M); circ(im,x,y,R,C(WH),3); cv2.ellipse(im,P(x-R*.05,y-R*.05),(int(R*.86*16),int(R*.86*16)),0,200,250,C((210,218,220)),2,cv2.LINE_AA,4)
        if t<fall and a>0: # the open hand, only a line
            line(im,sm([(700,700),(770,640),(830,628),(900,650),(960,658),(1040,645),(1100,610),(1150,560),(1172,572),(1130,650),(1060,712),(960,740),(820,745),(700,790)],10),col(WH,a),3)
        im=shade(im)
    caps(im,m,t); return im
def welles(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; L=en(m,0)-c[0]; e=1-up(t,d-1.3,1.3); lab(im,m,t,.8,c[0]+L*.6,'The Lady from Shanghai','ORSON WELLES  ·  1947'); a=up(t,c[0]+L*.6+.4,1.2)*e; brk=c[2]+.6
    if a>0:
        N=11; 
        for k in range(N):
            x0=60+k*164; y0=130+26*abs(k-5); y1=770-26*abs(k-5); bt=brk+[4,9,1,7,2,99,8,3,6,0,5][k]*.42; q=t-bt; w_=150; A=a*(.55+.45*math.sin(t*.8+k)**2)
            if q<0:
                rect(im,x0,y0,x0+w_,y1,col(WH,a*.7),2); glow(x0+75,450,70,(44,60,62),a*.7,im,sy=1.25)
                for j in range(1+min(2,int(up(t,c[1],3)*2.9))): h=(y1-y0)*(.72-.17*j); X=x0+75+(-1)**(k+j)*(j*34)+10*math.sin(t*.9+k*(.7+j)); 
                for j in range(min(2,int(up(t,c[1],3)*2.9)),-1,-1): h=(y1-y0)*(.72-.17*j); X=x0+75+(-1)**(k+j)*(j*34)+8*math.sin(t*.9+k*(.7+j)); stand(im,X,y1-14-j*46,h,col([WH,GOLD][k%2] if j==0 else TEAL,A*(1-.28*j)))
            elif q<2.2: 
                r=np.random.RandomState(k); 
                if q<.12: rect(im,x0,y0,x0+w_,y1,col(WH,a),6)
                for j in range(22):
                    X=x0+r.rand()*w_; Y=y0+r.rand()*(y1-y0); vx,vy=r.randn()*70,r.randn()*60-40; X+=vx*q; Y+=vy*q+420*q*q; s=10+26*r.rand(); th=r.rand()*6+q*(r.rand()*6-3)
                    pts=[(X+s*math.cos(th+v),Y+s*(.5+.5*r.rand())*math.sin(th+v)) for v in (0,2.3,4.1)]; line(im,pts,col([WH,TEAL][j%2],a*(1-q/2.2)),2,True)
        im=shade(im)
    caps(im,m,t); return im
def statue(im,x,y,h,c):
    rect(im,x-h*.2,y-h*.22,x+h*.2,y,c,2); rect(im,x-h*.24,y-h*.26,x+h*.24,y-h*.22,c,2)
    line(im,sm([(x-h*.12,y-h*.26),(x-h*.15,y-h*.55),(x-h*.09,y-h*.78),(x-h*.02,y-h*.84)]),c,2); line(im,sm([(x+h*.13,y-h*.26),(x+h*.10,y-h*.55),(x+h*.08,y-h*.78),(x+h*.03,y-h*.84)]),c,2); circ(im,x,y-h*.90,h*.055,c,2); line(im,sm([(x+h*.08,y-h*.76),(x+h*.2,y-h*.82),(x+h*.27,y-h*.96)]),c,2); line(im,sm([(x-h*.03,y-h*.7),(x+h*.02,y-h*.5),(x-h*.02,y-h*.28)]),c,1)
def marienbad(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; e=1-up(t,d-1.4,1.4); lab(im,m,t,.8,c[1]-.6,'Last Year at Marienbad','ALAIN RESNAIS  ·  1961'); a=up(t,c[1]-.2,1.4)*e; L=en(m,1)-c[1]
    if a>0:
        C=lambda v,k=1.: col(v,a*k); hy=300; vx=960; g=np.zeros_like(im); glow(960,300,420,(74,76,72),a,g,sy=.5); im=cv2.add(im,g); poly(im,[(0,hy),(W,hy),(W,H),(0,H)],C((26,26,24))); line(im,[(0,hy),(W,hy)],C(DIM),1)
        poly(im,[(vx-34,hy),(vx+34,hy),(vx+760,820),(vx-760,820)],C((58,56,51)))
        for s in(-1,1): line(im,[(vx+s*34,hy),(vx+s*760,820)],C(WH,.7),2)
        rect(im,760,hy-74,1160,hy,C(WH,.8),2); [rect(im,776+k*38,hy-54,794+k*38,hy-16,C(DIM),1) for k in range(10)]
        tr=[(k,s) for k in range(5) for s in(-1,1)]
        for k,s in tr:
            q=(.16+.84*(k/4)**1.5); X=vx+s*(90+860*q*.98); Y=hy+430*q; h=330*q; poly(im,[(X-h*.24,Y),(X,Y-h),(X+h*.24,Y)],C((14,16,15))); line(im,[(X-h*.24,Y),(X,Y-h),(X+h*.24,Y)],C(WH,.8),2,True)
        st_=up(t,c[1]+L*.52,1.2); 
        if st_>0: statue(im,1355,640,300,col(WH,a*st_))
        P_=[(700,470,95),(840,560,135),(1070,500,105),(1010,680,190),(620,690,195)]; sh=up(t,c[2]-.2,2.2); tl=up(t,c[2]+(en(m,2)-c[2])*.55,.8)*(1-up(t,c[3]-.3,1)); gone=up(t,c[3]+.4,3.5)
        for i,(x,y,h) in enumerate(P_):
            k=1-gone*(0 if i==3 else 1)
            if sh>0 and k>0: M=np.zeros((H//2,W//2),np.uint8); poly(M,[((x-h*.05)/2,y/2),((x+h*.05)/2,y/2),((x+h*1.75*sh+h*.05)/2,(y+h*.30*sh)/2),((x+h*1.75*sh-h*.05)/2,(y+h*.36*sh)/2)],255); M=cv2.resize(cv2.GaussianBlur(M,(0,0),1.2),(W,H)); im=comp(im,np.full_like(im,4),mul(M,.92*k*a))
            if k>.04: stand(im,x,y,h,tuple(int(b*(1-k*a)+v*k*a) for v,b in zip(GOLD if i==3 else WH,(40,39,36))))
        if tl>0: T(im,'no shadow',300,655,GOLD,tl*e,'serif',46); T(im,'no shadow',1620,655,GOLD,tl*e,'serif',46)
        im=shade(im)
    caps(im,m,t); return im
def sheet3(im,A,cx,cy,s,a,ed=WH):
    "a photograph lying in space like a sheet of paper"
    if a<=0.01: return im
    w,h=620*s,250*s; D=np.float32([(cx-w*.80,cy-h/2),(cx+w*.98,cy-h/2+20*s),(cx+w*.74,cy+h/2+16*s),(cx-w*1.06,cy+h/2-6*s)]); M_=cv2.getPerspectiveTransform(np.float32([(0,0),(2112,0),(2112,1188),(0,1188)]),D); V=cv2.warpPerspective(A,M_,(W,H),flags=cv2.INTER_AREA); M=np.zeros((H,W),np.uint8); poly(M,D,255); im=comp(im,V,mul(M,a)); line(im,D,tuple(int(v*a+20*(1-a)) for v in ed),2,True); return im
def sheets(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; L=en(m,1)-c[1]; e=1-up(t,d-1.2,1.2); S=[ph('0141',cy=.45,gain=.9),ph('0177',False,cy=.2,gain=1.45,sat=1.),ph('0175',False,cy=.30,gain=1.08,sat=1.),ph('0147',cy=.55)]
    full=[c[1]-.3,c[1]+L*.38,c[1]+L*.74]; back=c[2]-.6; jump=c[3]+(en(m,3)-c[3])*.42
    if full[0]<t<back+.8:
        i=max(k for k,f in enumerate(full) if t>=f); A=kb(S[i],(t-full[i])/4,1,1.05); x=ez((t-full[i])/.6); im=mix(kb(S[i-1],1,1,1.05) if i else im,A,x)
    k=max(1-up(t,full[0],.6),up(t,back,1.2))
    if k>0:
        J=base(); z=ez((t-jump)/2.4); 
        for i in range(4)[::-1]:
            a=up(t,.3+.45*(3-i),1.1); yy_=170+i*165+8*math.sin(t*.8+i); s=1.; cx=960
            if z>0: s=1+(1.2 if i==1 else 0)*z; yy_=yy_+(yy_-335)*2.2*z if i!=1 else 335+100*z; a*=1-z*(.0 if i==1 else 1)
            J=sheet3(J,S[i],cx,yy_,s,a*(.92 if i else .96))
        im=mix(im,J,k); 
        if z>.45: im=mix(im,kb(S[1],cl((t-jump)/(d-jump)),1,1.08),ez((z-.45)/.5))
    im=mul(shade(im),e); caps(im,m,t); return im
def boat(im,x,y,s,c,l):
    poly(im,[(x-s,y-s*.22),(x+s,y-s*.22),(x+s*.72,y+s*.12),(x-s*.72,y+s*.12)],(6,7,8)); line(im,[(x-s,y-s*.22),(x-s*.72,y+s*.12),(x+s*.72,y+s*.12),(x+s,y-s*.22)],c,2)
    for k in(-1,0,1): circ(im,x+k*s*.42,y-s*.52,s*.11,c,-1); line(im,[(x+k*s*.42,y-s*.4),(x+k*s*.42,y-s*.2)],c,max(3,int(s*.13)))
    glow(x+s*.8,y-s*.4,max(8,round(s*.22)),(230,170,80),l,im)
def amarcord(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; L=en(m,0)-c[0]; L1=en(m,1)-c[1]; e=1-up(t,d-1.4,1.4); lab(im,m,t,.8,c[0]+L*.42,'Amarcord','FEDERICO FELLINI  ·  1973'); a=up(t,c[0]+L*.42+.4,1.3)*e
    if a>0:
        C=lambda v,k=1.: col(v,a*k); hy=470; r=np.random.RandomState(2)
        for k in range(70): X,Y=r.rand()*W,r.rand()*400; circ(im,X,Y,1.3,C(WH,.35+.5*math.sin(t*1.4+k)**2),-1)
        q=ez((t-c[1]+1.)/6.5); X=2300-1330*q-14*(t-c[1]); on=up(t,c[1]-1.2,1.5); pr=up(t,c[1]+L1*.62,1.2)
        if on>0:
            B=lambda v,k=1.: col(v,a*on*k); glow(X,360,330,(150,112,56),a*on*.75,im,sy=.55); poly(im,[(X-660,360),(X-600,hy+6),(X+560,hy+6),(X+620,330),(X+300,340),(X-300,350)],B((20,20,22))); line(im,[(X-600,hy+4),(X-660,360),(X-300,350),(X+300,340),(X+620,330),(X+560,hy+4)],B(WH),2)
            for j,(u,v,y0,y1) in enumerate([(-420,430,290,350),(-340,350,240,290)]): poly(im,[(X+u,y1),(X+u,y0),(X+v,y0),(X+v,y1)],B((26,26,27))); rect(im,X+u,y0,X+v,y1,B(WH),2)
            for f in(-170,130): poly(im,[(X+f,240),(X+f-22,110),(X+f+70,110),(X+f+92,240)],B((84,32,26))); line(im,[(X+f,240),(X+f-22,110),(X+f+70,110),(X+f+92,240)],B(WH),2)
            for j,(yy_,u,v) in enumerate([(385,-600,580),(418,-585,565),(320,-400,410),(266,-320,330)]):
                for n_,x_ in enumerate(np.arange(X+u,X+v,38)): circ(im,x_,yy_,5,B((255,214,130),.75+.25*math.sin(t*3+n_*2+j)),-1)
            if pr>0:
                for f in(-480,-120,260,480): line(im,[(X+f,355),(X+f+70,hy+60)],B(DIM,pr),2) # the props behind a painted set
                line(im,[(X-660,360),(X-600,hy+6),(X+560,hy+6),(X+620,330)],B(GOLD,pr),3)
        for k in range(15):
            y=hy+k*k*1.55+k*6; am=3+k*1.1; pts=[(x,y+am*math.sin(x/(60+k*13)+t*(1.1+.05*k)+k*1.7)+am*.4*abs(math.sin(x/(31+k*5)-t*.8))) for x in range(0,W+1,24)]; poly(im,pts+[(W,H),(0,H)],C((10+k,16+k,19+k))); line(im,pts,C((96,124,128),.35+.03*k),1 if k<8 else 2)
        for (x,y,s) in [(330,560,46),(620,600,58),(960,575,50),(1270,625,66),(1560,570,48),(460,690,84),(1100,715,92),(1640,700,86)]: boat(im,x+14*math.sin(t*.4+x),y+5*math.sin(t*1.2+x),s,C((200,196,182)),a)
        im=shade(im)
    caps(im,m,t); return im
def q2(m,t,d):
    def g(im,t,e):
        a=up(t,.1,1.6)*e
        for k in range(9): line(im,[(x,470+(k-4)*60+20*math.sin(x/180+t*(.8+.05*k)+k)) for x in range(0,W+1,24)],col(TEAL,.22*a),1)
        r=np.random.RandomState(3)
        for k in range(24): glow(r.rand()*W,120+r.rand()*640,14,(210,160,80),a*.45*(.5+.5*math.sin(t*1.5+k)),im)
    return quote(m,t,d,0,['“Memory is not exact. I discovered that the life','I’d told about has become more real for me','than the life I really lived.”'],'FEDERICO FELLINI',g)
def tark(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; L=en(m,1)-c[1]; e=1-up(t,d-1.5,1.5); lab(im,m,t,.8,c[0]+(en(m,0)-c[0])*.48,'Mirror','ANDREI TARKOVSKY  ·  1975'); a=up(t,c[0]+(en(m,0)-c[0])*.48+.4,1.3)*e; f=c[1]+L*.20; ta=c[1]+L*.60; fc=c[2]-.5; A=a*(1-up(t,ta-.5,.9))
    if A>0:
        C=lambda v,k=1.: col(v,A*k); g=np.zeros_like(im); glow(960,430,430,(70,74,70),A,g,sy=.5); im=cv2.add(im,g); X,Y=1240,520
        for s in(-1,1):
            for j in range(9): x=X+s*(250+j*62); h=230+60*math.sin(j*2.3); line(im,[(x,Y),(x+5*math.sin(t*.9+j),Y-h)],C(DIM,.8),3); [line(im,[(x,Y-h*(.45+.1*w)),(x+q_*(44-6*w),Y-h*(.34+.1*w))],C(DIM,.55),1) for w in range(5) for q_ in(-1,1)]
        poly(im,[(X-150,Y),(X-150,Y-110),(X-170,Y-110),(X-90,Y-200),(X+110,Y-200),(X+180,Y-110),(X+160,Y-110),(X+160,Y)],C((22,21,19))); line(im,[(X-150,Y),(X-150,Y-110),(X-170,Y-110),(X-90,Y-200),(X+110,Y-200),(X+180,Y-110),(X+160,Y-110),(X+160,Y)],C(WH),2); [rect(im,X+k,Y-80,X+k+44,Y-34,C(GOLD),2) for k in(-110,60)]; glow(X-88,Y-57,44,(196,140,64),A,im)
        b=up(t,f,1.2)*A
        if b>0:
            x=560; y=520; line(im,[(x-130,y),(x-130,y-120),(x,y-200),(x+130,y-120),(x+130,y)],col(WH,b),2); glow(x,y-110,150,(235,120,40),b*(.85+.12*math.sin(t*13)+.05*math.sin(t*23)),im,sy=1.2)
            for k in range(11): h=(130+70*math.sin(k*1.9))*(.8+.2*math.sin(t*7+k*2)); u=x-110+k*22; line(im,sm([(u-13,y),(u-10+5*math.sin(t*5+k),y-h*.5),(u+7*math.sin(t*6+k),y-h),(u+11,y-h*.45),(u+13,y)],6),col((240,150,60),b),2)
            r=np.random.RandomState(4)
            for k in range(120): u,v,w=r.rand(3); yy_=((v+t*(1.5+.5*w))%1)*820; line(im,[(u*W,yy_),(u*W-5,yy_+30)],col((150,166,170),b*.45),1)
        for k in range(230):
            r_=k/230; x=(k*433)%(W+80)-40; y=535+((k*71)%100)/100*250; h=26+(y-520)*.22; gust=math.exp(-((x-((t*520)%3200-600))/330)**2); w=.15*math.sin(t*1.5+x*.01)+1.1*gust; line(im,[(x,y),(x+h*.35*w,y-h*.6),(x+h*w,y-h*(1-.28*min(1,abs(w))))],C((170+40*gust,170+30*gust,140),.45+.5*gust),2)
        im=shade(im)
    B=up(t,ta,.9)*(1-up(t,fc-.1,.8))*e
    if B>0:
        glow(960,430,330,(96,80,52),B,im,sy=.8); w=col(WH,B); line(im,[(420,620),(1500,620)],w,3); line(im,[(520,620),(500,790)],w,2); line(im,[(1400,620),(1420,790)],w,2)
        line(im,sm([(850,620),(800,560),(806,470),(858,410),(852,350),(842,330)],8),w,3); line(im,sm([(990,620),(1040,560),(1034,470),(982,410),(986,350),(1012,322)],8),w,3); line(im,sm([(842,330),(900,344),(960,342),(1012,322)],8),w,3); line(im,sm([(1036,450),(1110,440),(1106,530),(1040,550)],8),w,3); poly(im,sm([(812,500),(870,508),(960,508),(1030,500),(1036,560),(988,616),(852,616),(804,560)],6),col((196,192,180),B*.8))
        for k in range(6): u=up(t,ta+.6+k*.42,1.1)*B; line(im,[(1170,430+k*26),(1170+(230-50*(k%3))*u,430+k*26)],col(GOLD,B*.9),2) if u>.02 else 0
        im=shade(im)
    F_=up(t,fc+.2,1.4)*e
    if F_>0:
        z=ez((t-c[2]-(en(m,2)-c[2])*.45)/2.6); D=330*(1-z); s=300+20*z
        for sg,cc in((-1,(196,222,226)),(1,(240,214,170))): face(im,960+sg*D,430,s,F_*(1-.35*z if D>2 or sg<0 else 0),open_=blink(t,5.2),gx=-.3*sg*(1-z),c=cc if z<.98 else WH,fill=z<.5 or sg<0)
        im=shade(im)
        p=up(t,c[3]+.3,2)*e
        if p>0: im=mix(im,kb(ph('0160',cy=.40,gain=.8),cl((t-c[3])/(d-c[3])),1,1.08),.45*p)
    caps(im,m,t); return im
def q3(m,t,d):
    def g(im,t,e): a=up(t,.1,1.6)*e; clockf(im,960,470,400,t,.18*a); glow(960,470,330,(56,48,34),a,im,sy=.7)
    return quote(m,t,d,0,['“What a person normally goes','to the cinema for is time.”'],'ANDREI TARKOVSKY  ·  SCULPTING IN TIME',g)
def photo(m,t,d):
    c=[x[0] for x in m['caps']]; e=1-up(t,d-1.3,1.3); im=base(); L=en(m,1)-c[1]; L2=en(m,2)-c[2]; a=up(t,.1,1)*e; q=up(t,c[1]+L*.5,2.4); sn=c[2]+L2*.24
    A=ph('0120',False,cy=.30,gain=1.15,sat=.95); B=ph('0120',cy=.30,gain=.55); z=ez((t-sn)/3.8); s=.52*(1-.35*z)
    if t<sn: V=mix(A,B,q)
    else: V=mix(A,ph('0120',cy=.30,gain=.9),ez((t-sn-.6)/2.6))
    w,h=int(1920*s),int(1080*s); y=int(400-h/2+40*z); x=960-w//2
    if sn-1.2<t<sn+.25: im=mul(kb(A,0),up(t,sn-1.2,.6)); 
    else:
        v=cv2.resize(V,(w,h),interpolation=cv2.INTER_AREA); im[y:y+h,x:x+w]=v; rect(im,x-22,y-22,x+w+22,y+h+22,col((226,220,206),1),3); glow(960,400,10,(0,0,0),0,im)
    fl=math.exp(-max(0,t-sn)*4) if t>=sn else 0
    if fl>.01: im=cv2.addWeighted(im,1-.9*fl,np.full_like(im,245),.9*fl,0)
    im=mul(im,a); im=shade(im) if sn-1.2<t<sn+.25 else im; T(im,'this is here',480,775,GOLD,min(up(t,c[1],1),1-up(t,c[2]-.4,.7)),'serif',50); T(im,'this is gone',1440,775,TEAL,min(up(t,c[1]+L*.6,1),1-up(t,c[2]-.4,.7)),'serif',50); caps(im,m,t); return im
def today(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; e=1-up(t,d-1.4,1.4); g=ez((t-c[2]+.6)/6.); a=up(t,.2,1)*(1-up(t,c[2]-.4,1.)); S=[ph('0163',cy=.55),ph('0178',cy=.3),ph('0141',cy=.45,gain=.9),ph('0147',cy=.55)]
    if a>0:
        rect(im,790,90,1130,790,col(WH,a),3); line(im,[(910,768),(1010,768)],col(DIM,a),4); T(im,'On this day',960,150,WH,a,'Light',30); n=(t-c[0])*.62; k=int(max(0,n))%4; o=ez((max(0,n)%1-.72)/.28)
        lay=np.zeros_like(im)
        for j,u in((k,-o),((k+1)%4,1-o)):
            v=cv2.resize(S[j][:, 660:1452],(300,450),interpolation=cv2.INTER_AREA); X0=int(810+u*320); l,r=max(810,X0),min(1110,X0+300)
            if r>l: lay[210:660,l:r]=v[:,l-X0:r-X0]
        im=cv2.add(im,mul(lay,a)); T(im,'3 years ago',960,710,GOLD,a,'Light',24); q=up(t,c[1]+.3,1); im=shade(im)
    if t>c[2]-.6:
        glow(960,410,420,(66,58,42),up(t,c[2]-.4,1.4)*e,im,sy=.8); im=crystal(im,960,410,70+290*g,t*1.6,up(t,c[2]-.6,1.2)*e,ph('0175',False,cy=.30,gain=1.15,sat=1.),ph('0141',cy=.45,gain=.95))
    caps(im,m,t); return im
def exercise(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; L=en(m,1)-c[1]; e=1-up(t,d-1.6,1.6); h=c[1]+L*.52; fin=up(t,c[2]+.6,2.4); a=up(t,.3,1); p=t/d
    B=kb(NOWP(),.5,1,1.0) ; b=up(t,h-1.4,1.6); im=mix(im,B,b); A=kb(PAST(),.5,1,1.0)
    z=1-.0*fin; q=up(t,c[1]-.4,1.); off=(1-up(t,h-.2,1.8)); sw=5*math.sin(t*.8); w_,h_=430,242; cx,cy=960+sw,430+300*off*0+3*math.sin(t*1.1); 
    if q>0:
        x0,y0,x1,y1=[int(v) for v in(cx-w_,cy-h_,cx+w_,cy+h_)]; v=A[y0:y1,x0:x1] if b>0 else A[y0:y1,x0:x1]; dx=int(26*off); v=np.roll(A,dx,1)[y0:y1,x0:x1]
        J=im.copy(); J[y0:y1,x0:x1]=v; bd=1-fin; k=16
        if bd>0: 
            K=J.copy(); poly(K,[(x0-k,y0-k),(x1+k,y0-k),(x1+k,y1+k),(x0-k,y1+k)],(214,208,194)); K[y0:y1,x0:x1]=v; J=mix(J,K,bd)
        if fin>0: M=np.zeros((H,W),np.uint8); M[y0:y1,x0:x1]=255; J=mix(J,comp(im,A,soft(M,14)),fin)
        im=mix(im,J,q)
    im=mul(shade(im),e*a); caps(im,m,t); return im
def end(m,t,d):
    im=base(); a=1-up(t,d-2.4,2.2); glow(W/2,380,260,(120,98,56),up(t,.2,2.5)*a*(1+.06*math.sin(t*1.2)),im); T(im,'Next',W/2,350,GOLD,up(t,.8,1.2)*a,'Light',26,tr=8); T(im,'A reason to believe in this world',W/2,430,WH,up(t,1.2,1.4)*a,'serif',84)
    T(im,'A film and music by Reeraa',W/2,690,WH,up(t,3.2,1.4)*a,'Light',34); T(im,'DELEUZE AND CINEMA  ·  PART FIVE OF SIX',W/2,750,DIM,up(t,3.8,1.4)*a,'Light',19,tr=4); T(im,'Music: Erosion of Silence',W/2,790,DIM,up(t,4.2,1.4)*a,'Light',22); return im
G=globals(); lib.FN={k:G['line_' if k=='line' else k] for k in MK}; FN=lib.FN
if __name__=='__main__':
    if sys.argv[1]=='sheet':
        js=[a.split(':') for a in sys.argv[3:]]; R=(len(js)+2)//3; S=np.zeros((R*360,1920,3),np.uint8)
        for i,(k,x) in enumerate(js):
            m=MK[k]; T0=float(x[1:])*m['frames']/FPS/100 if x[0]=='p' else (st(m,int(x[1]))+float(x[3:])) if x[0]=='c' else float(x)
            S[i//3*360:i//3*360+360,i%3*640:i%3*640+640]=cv2.resize(frame(k,int(T0*FPS)),(640,360),interpolation=cv2.INTER_AREA)
        cv2.imwrite(sys.argv[2],S[...,::-1])
    else:
        for key in sys.argv[2:]:
            e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-threads','2','-crf','25','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-vf','scale=out_color_matrix=bt709',f'/tmp/dc5/seg_{key}.mp4'],stdin=subprocess.PIPE)
            for n in range(MK[key]['frames']): e.stdin.write(frame(key,n).tobytes())
            e.stdin.close(); assert e.wait()==0; print(key,flush=True)
