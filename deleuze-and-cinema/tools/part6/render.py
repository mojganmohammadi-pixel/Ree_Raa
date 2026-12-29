import sys; sys.path.insert(0,'/tmp/dc6')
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
    T(im,'Deleuze and Cinema',W/2,500,WH,min(up(t,.6,1.6),a),'serif',136); T(im,'PART SIX',W/2,668,GOLD,min(up(t,1.8,1.2),a),'Light',26,tr=12); T(im,'A reason to believe in this world',W/2,736,WH,min(up(t,2.4,1.2),a),'Light',42); return im
def man(im,x,y,h,t,a,c,run=1.,load=False):
    f=6*run; L=lambda p,w: line(im,p,c,w); hip=(x,y-h*.48); sh=(x+h*.05*run,y-h*.80); circ(im,x+h*.08*run,y-h*.92,h*.075,c,-1); L([hip,sh],int(h*.07))
    for o in (0,math.pi):
        s=math.sin(t*f+o); k=(hip[0]+h*.20*s+h*.05,y-h*.26); ft=(k[0]-h*.04-h*.14*max(0,-math.cos(t*f+o)),y-h*.02-h*.10*max(0,-math.cos(t*f+o))); L([hip,k],int(h*.05)); L([k,ft],int(h*.045))
        if load: L([(sh[0],sh[1]+h*.05),(x+h*.26,y-h*.58)],int(h*.035))
        else: el=(sh[0]-h*.15*s,y-h*.62); L([(sh[0],sh[1]+h*.03),el],int(h*.035)); L([el,(el[0]+h*.12,y-h*.60-h*.06*s)],int(h*.03))
    if load: rect(im,x+h*.2,y-h*.68,x+h*.42,y-h*.46,c,3)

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
    if o>.12:
        J=im.copy(); circ(J,x,y,s*.33,col(TEAL,a),-1); circ(J,x,y,s*.33,col(c,a),2); circ(J,x,y,s*.14,(6,6,6),-1); M=np.zeros((H,W),np.uint8)
        poly(M,sm([(x-s,y),(x-s*.5,y-s*.42*o),(x,y-s*.55*o),(x+s*.5,y-s*.42*o),(x+s,y)])+sm([(x-s,y),(x-s*.5,y+s*.36*o),(x,y+s*.46*o),(x+s*.5,y+s*.36*o),(x+s,y)])[::-1],255); im[:]=comp(im,J,M)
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

UP='/mnt/user-data/uploads/'
COL=UP+'5e8ae222-IMG_5882.jpeg'; COR=UP+'ac9d1d59-IMG_5875.jpeg'; MET=UP+'796d5b99-IMG_5883.jpeg'
def cup(im,x,y,s,a,t):
    line(im,sm([(x-s,y-s*.9),(x-s*.92,y-s*.2),(x-s*.5,y+s*.2),(x+s*.5,y+s*.2),(x+s*.92,y-s*.2),(x+s,y-s*.9)],8),col(WH,a),3); cv2.ellipse(im,P(x,y-s*.9),(int(s*16),int(s*.2*16)),0,0,360,col(WH,a),3,cv2.LINE_AA,4); line(im,sm([(x+s*.96,y-s*.7),(x+s*1.45,y-s*.7),(x+s*1.35,y-s*.12),(x+s*.82,y-s*.08)],8),col(WH,a),3); cv2.ellipse(im,P(x,y+s*.28),(int(s*1.5*16),int(s*.2*16)),0,0,360,col(DIM,a),2,cv2.LINE_AA,4)
    for k in range(3): line(im,[(x-s*.4+k*s*.4+s*.16*math.sin(u*5+t*1.6+k),y-s*1.2-s*1.5*u) for u in np.linspace(0,1,22)],col(GOLD,a*.6),2)
def open(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; L=en(m,1)-c[1]; e=1-up(t,d-1.2,1.2); a=up(t,.3,1.2)*e; f=a*(1-.75*up(t,c[2]-.3,1.2)); glow(620,430,240,(46,66,70),f,im,sy=1.2); line(im,[(160,760),(1760,760)],col(DIM,a),2)
    rect(im,470,120,770,740,col(WH,f),3); h=up(t,c[1]-.2,.6); sl=ez((t-c[1]-L*.45)/.7); 
    lay=np.zeros_like(im)
    if h>0:
        y=430-620*sl; q=ez((t-c[1]-.6)/1.4); w=col(WH,f*h)
        for k in range(5): th=q*(.5+.3*k)*(-1)**k; X=530+k*45; Y=y+90+q*20; hh=150*(1-.5*q*((k*37%5)/5)); line(lay,[(X,Y),(X+hh*math.sin(th*.5),Y-hh*math.cos(th*.5))],w,3)
        line(lay,[(505,y-60+95*q),(620+26*q,y-150+130*q),(735,y-60+110*q)],w,3)
        for k in range(12): line(lay,[(500+k*21,y+112),(512+k*21,y+100-10*(k%3)*q)],col(DIM,f*h),2)
        y2=430+620*(1-sl)
        if sl>0: face(lay,620,y2,150,f,open_=.35,brow=1,smile=-.8,tear=cl((t-c[1]-L*.55)/3),fill=False)
        im[124:736,474:766]=cv2.add(im[124:736,474:766],lay[124:736,474:766])
    k=up(t,c[2]-.5,1.2); glow(1270,620,130,(150,104,50),a*(.35+.65*k),im); cup(im,1270,690,115,a*(.45+.55*k),t); im=shade(im); caps(im,m,t); return im
def q1(m,t,d):
    def g(im,t,e): circ(im,960,470,330,col(TEAL,.35*up(t,.1,1.5)*e),1); glow(960,470,300,(36,50,54),up(t,.1,1.5)*e*(1-.6*up(t,2.5,4)),im)
    return quote(m,t,d,0,['“The modern fact is that','we no longer believe in this world.”'],'GILLES DELEUZE  ·  CINEMA 2: THE TIME-IMAGE',g)
def globe(im,x,y,r,a,t):
    circ(im,x,y,r,col(WH,a),2)
    for k in range(6): u=((k/6+t*.03)%1)*2-1; cv2.ellipse(im,P(x,y),(int(abs(r*math.sin(u*math.pi/2))*16),int(r*16)),0,(-90 if u>0 else 90),(90 if u>0 else 270),col(TEAL,a*.7),1,cv2.LINE_AA,4)
    for v in(-.6,-.2,.2,.6): w=r*math.sqrt(1-v*v); line(im,[(x-w,y+v*r),(x+w,y+v*r)],col(TEAL,a*.6),1)
def link(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; L=en(m,3)-c[3]; e=1-up(t,d-1.2,1.2); a=up(t,.3,1.2)*(1-up(t,c[3]-.6,.9))*e; br=c[2]+(en(m,2)-c[2])*.5
    if a>0:
        glow(1330,400,230,(44,70,72),a,im); globe(im,1330,400,210,a,t); stand(im,480,700,300,col(WH,a)); q=cl((t-br)/.9); n=up(t,c[0],2.); y0=540
        mk=lambda u:(495+(1120-495)*u,y0-90*u+60*math.sin(u*math.pi)*(1-0*q))
        if t<br: line(im,[mk(u) for u in np.linspace(0,n,40)],col(GOLD,a),3)
        else:
            for sg in(0,1):
                E=.5-.5*ez(q*.9) if sg==0 else .5+.5*ez(q*.9); us=np.linspace(0,.5,20) if sg==0 else np.linspace(.5,1,20); line(im,[((mk(u)[0]+(-1 if sg==0 else 1)*ez(q)*130*(1-abs(u-.5)*-0-abs((0 if sg==0 else 1)-u)*-0)*(1-(u/.5 if sg==0 else (1-u)/.5)*-0)*((u/.5) if sg==0 else (1-u)/.5)),mk(u)[1]+ez(q)*190*((u/.5) if sg==0 else (1-u)/.5)**2+6*math.sin(t*2+u*8)) for u in us],col(GOLD,a*(1-.55*q)),3)
        if n>.3:
            for k in range(16): th=k*.39+t*.1; b=up(t,c[1]+k*.2,.5)*a; X=1330+330*math.cos(th); Y=400+300*math.sin(th); rect(im,X-34,Y-22,X+34,Y+22,col(DIM,b),2) if Y<760 else 0
        im=shade(im)
    s=up(t,c[3]-.2,1)*e
    if s>0:
        off=(t-c[3])*120; strip(im,0,W,190,460,off,s,False); 
        for i in range(-1,8):
            X=i*460-off%460+230; n=(i+int(off//460))%3; C=col([GOLD,TEAL,WH][n],s*.9); Y=420
            if n==0: 
                for g in(-1,1): stand(im,X+g*46,Y+110,210,C)
            if n==1: line(im,[(X-130,Y+90),(X-130,Y-30)],C,3); line(im,[(X-130,Y+50),(X+140,Y+50),(X+140,Y+90)],C,3); circ(im,X-90,Y+18,20,C,3); line(im,sm([(X-60,Y+46),(X-10,Y+4),(X+70,Y+14),(X+136,Y+46)],8),C,3)
            if n==2: chair(im,X-20,Y+100,150,s*.9)
        sx=ez((t-c[3]-L*.45)/2); stand(im,960,800,170,(4,4,4)); im=shade(im)
    caps(im,m,t); return im
def cliche(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; L=en(m,0)-c[0]; L1=en(m,1)-c[1]; e=1-up(t,d-1,1); 
    for i,(w,cc,s) in enumerate([('War',(196,82,64),0),('Poverty',(150,146,134),.18),('Happiness',GOLD,.40)]):
        a=up(t,c[0]+L*s,.4)*e; x=390+i*570; st_=c[1]+L1*.60+i*.25; g=up(t,c[1]+L1*.30,2.2)
        if a<=0: continue
        C=col(cc,a*(1-.72*g)); rect(im,x-220,230,x+220,560,C,3); T(im,w,x,625,cc,a*(1-.6*g),'serif',52)
        if i==0: 
            for k in range(5): h=100+50*(k%3); X=x-160+k*76; line(im,[(X,540),(X,540-h),(X+24,540-h-24*(k%2)),(X+54,540-h+18),(X+54,540)],C,2)
            for k in range(3): line(im,sm([(x-100+k*110+14*math.sin(u*6+t+k),410-130*u) for u in np.linspace(0,1,8)],4),C,2)
        if i==1: line(im,sm([(x-110,440),(x-70,500),(x+70,500),(x+110,440)],8),C,3); cv2.ellipse(im,P(x,440),(110*16,24*16),0,0,360,C,3,cv2.LINE_AA,4)
        if i==2: circ(im,x,395,100,C,3); [circ(im,x+s_*36,372,8,C,-1) for s_ in(-1,1)]; line(im,sm([(x-56,416),(x,456),(x+56,416)],8),C,3)
        v=up(t,st_,.25)*e
        if v>0: k=1+1.*(1-v); T(im,'SEEN',x,395,WH,v,'Regular',78,tr=14); rect(im,x-170*k,340-10*(k-1),x+170*k,450+10*(k-1),col(WH,v),3)
    caps(im,m,t); return im
def recall(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; L1=en(m,1)-c[1]; L2=en(m,2)-c[2]; e=1-up(t,d-1,1); q=up(t,c[3]-.3,1.6); S=[c[1]+L1*.05,c[1]+L1*.40,c[1]+L1*.75,c[2],c[2]+L2*.55]
    line(im,[(120,430),(120+1680*up(t,.4,4),430)],col(DIM,e*(1-.6*q)),1)
    for i,s in enumerate(S):
        a=up(t,s,.8)*e*(1-.7*q); x=300+i*330; y=430; w,h=140,170
        if a<=0: continue
        cv2.rectangle(im,(x-w,y-h),(x+w,y+h),(10,10,10),-1)
        if i==0: glow(x,y,70,(214,170,90),a*(.8+.2*math.sin(t*3)),im); [line(im,[(x+42*math.cos(k*.785),y+42*math.sin(k*.785)),(x+70*math.cos(k*.785),y+70*math.sin(k*.785))],col(GOLD,a),2) for k in range(8)]
        if i==1: u=(t*.5)%1; X=x-90+180*u; line(im,[(X-70,y),(X,y)],col(TEAL,a*math.sin(u*math.pi)),3); poly(im,[(X,y-10),(X+22,y),(X,y+10)],col(TEAL,a*math.sin(u*math.pi)))
        if i==2: face(im,x,y,105,a,open_=blink(t),fill=False)
        if i>2:
            A=ph(PIAZZA,cy=.6) if i==3 else np.hstack([PAST()[:,:1056],NOWP()[:,1056:]]); v=cv2.resize(A[:, 570:1542],(2*w,2*h),interpolation=cv2.INTER_AREA) if i==3 else cv2.resize(A[:,566:1546],(2*w,2*h),interpolation=cv2.INTER_AREA); im[y-h:y+h,x-w:x+w]=mul(v,a)
        rect(im,x-w,y-h,x+w,y+h,col(WH,a),2); T(im,str(i+1),x,y+h+44,GOLD,a,'serif',40)
    T(im,'Why look at all?',W/2,440,WH,up(t,c[3]+1.2,1.2)*e,'serif',120); caps(im,m,t); return im
def bande(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; e=1-up(t,d-1.2,1.2); lab(im,m,t,.8,c[1]-.6,'Band of Outsiders','JEAN-LUC GODARD  ·  1964'); a=up(t,c[1]-.2,.8)*(1-up(t,c[2]-.4,.6)); L2=en(m,2)-c[2]; off=c[2]+L2*.93
    if a>0:
        v=(t-c[1])*620; line(im,[(0,730),(W,730)],col(WH,a),2); line(im,[(0,130),(W,130)],col(DIM,a),2)
        for k in range(12):
            r=np.random.RandomState(k); X=(k*330-v*.8)%3960-500; w=100+r.randint(90); h=120+r.randint(90); Y=360; C=col([GOLD,WH,TEAL][k%3],a*.6); rect(im,X-w,Y-h,X+w,Y+h,C,3); rect(im,X-w+16,Y-h+16,X+w-16,Y+h-16,col(DIM,a*.7),1)
            z=k%4; 
            if z==0: line(im,sm([(X-w*.7,Y+h*.5),(X-w*.2,Y-h*.1),(X+w*.2,Y+h*.3),(X+w*.7,Y-h*.3)],8),C,2)
            if z==1: circ(im,X,Y-h*.2,h*.25,C,2); line(im,sm([(X-w*.5,Y+h*.7),(X-w*.25,Y+h*.2),(X+w*.25,Y+h*.2),(X+w*.5,Y+h*.7)],8),C,2)
            if z==2: line(im,[(X-w*.6,Y+h*.6),(X,Y-h*.6),(X+w*.6,Y+h*.6)],C,2,True)
            if z==3: circ(im,X+w*.3,Y-h*.3,h*.18,C,2); line(im,[(X-w*.7,Y+h*.3),(X+w*.7,Y+h*.3)],C,2)
        for k in range(9): X=(k*260-v)%2340-200; line(im,[(X,730),(X-90,800)],col(DIM,a),1)
        for k,(x,h) in enumerate([(700,300),(960,280),(1230,310)]): man(im,x+22*math.sin(t*1.3+k*2),738,h,t+k*.31,a,col([WH,GOLD,WH][k],a),1.6)
        im=shade(im)
    b=up(t,c[2]-.1,.9)*(1-up(t,off,.12))*e
    if b>0:
        glow(960,400,360,(82,64,38),b,im,sy=.7); w=col(WH,b); cv2.ellipse(im,P(960,650),(420*16,60*16),0,0,360,w,3,cv2.LINE_AA,4); line(im,[(960,710),(960,800)],w,4)
        for x,s in((640,1),(960,1),(1280,1)): circ(im,x,350,46,w,3); line(im,sm([(x-90,610),(x-80,470),(x-34,416),(x+34,416),(x+80,470),(x+90,610)],8),w,3)
        for x in(760,960,1160): line(im,[(x-16,640),(x-12,600),(x+20,600),(x+22,640)],col(GOLD,b),2)
        am=1-up(t,c[2]+L2*.45,1.2)*.75; line(im,[(x,170+am*46*math.sin(x*.05+t*9)*math.sin(x*.013+t*2)) for x in range(360,1561,8)],col(TEAL,b),2); im=shade(im)
    if t>off+.1 and t<c[3]: line(im,[(360,170),(1560,170)],col(TEAL,.75*(1-up(t,c[3]-1.4,1.2))),2)
    r_=up(t,c[3]-.1,1.6)*e
    if r_>0:
        for k in range(5): q=((t*.13+k/5)%1); circ(im,960,430,60+620*q,col(GOLD,r_*(1-q)*.6),1)
        chair(im,935,600,190,r_)
    caps(im,m,t); return im
def and_(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; L=en(m,1)-c[1]; e=1-up(t,d-1.2,1.2); w,h=330,250; lx,rx,y=440,1480,400; S=[c[1]-.2,c[1]+L*.36,c[1]+L*.70]; RED_=(206,52,40); dr=up(t,c[3]-.4,1.4); big=up(t,c[2]-.2,1.2)
    a=up(t,.2,.8)*(1-dr)*e*(1-.7*big)
    if a>0:
        i=sum(t>=s for s in S)-1
        for side,x in((0,lx),(1,rx)):
            if i<0: rect(im,x-w,y-h,x+w,y+h,col(DIM,a),2); continue
            s=S[i]+side*.5; b=a*up(t,s,.3)
            if b<=0: rect(im,x-w,y-h,x+w,y+h,col(DIM,a),2); continue
            if (i,side)==(0,0): handf(im,x,y-4,168,b,t,tw=1)
            if (i,side)==(0,1):
                for k in range(8): line(im,[(x-w+u*2*w,y-60+k*k*4.2+k*8+(4+k)*math.sin(u*14+t*1.5+k)) for u in np.linspace(0,1,40)],col(TEAL,b),2)
            if (i,side)==(1,0): v=cv2.resize(ph(ARC,cy=.30),(2*w,int(2*w*9/16)),interpolation=cv2.INTER_AREA); hh=v.shape[0]; im[y-hh//2:y-hh//2+hh,x-w:x+w]=mul(v,b)
            if (i,side)==(1,1): face(im,x,y+4,190,b,open_=blink(t))
            if (i,side)==(2,0): T(im,'“stay”',x,y,WH,b*(1-big),'serif',96)
            rect(im,x-w,y-h,x+w,y+h,col(WH,b),2)
        T(im,'AND',W/2,y,RED_,a*up(t,c[1]+.3,.5)*(1-up(t,c[2]-.5,.4)),'Bold',104)
    if big>0 and dr<1: T(im,'AND',W/2,430,RED_,big*(1-dr)*e,'Bold',330)
    if dr>0:
        b=dr*e; q=ez((t-c[3])/3.2); x0,x1,y0,y1=810,1110,150,740; g=np.zeros_like(im); glow(960,470,300,(226,190,120),b*q,g,sy=1.2); xe=x0+300*q*.8; im=cv2.add(im,g); poly(im,[(x0,y0),(xe,y0),(xe,y1),(x0,y1)],tuple(int(12+(v-12)*b*q) for v in (250,226,172))); 
        poly(im,[(xe,y0+30*q),(x1,y0),(x1,y1),(xe,y1+46*q)],(20,20,19)); line(im,[(xe,y0+30*q),(x1,y0),(x1,y1),(xe,y1+46*q)],col(WH,b),3,True); rect(im,x0,y0,x1,y1,col(WH,b),3); circ(im,xe+22,455,7,col(GOLD,b),-1); poly(im,[(x0,y1),(xe,y1),(xe-120*q,860),(x0-260*q,860)],tuple(int(14+(v-14)*b*q*.45) for v in (240,210,150))); im=shade(im)
    caps(im,m,t); return im
def q2(m,t,d):
    def g(im,t,e): a=up(t,.1,1.4)*e; rect(im,360,200,1560,760,col(WH,.30*a),2); glow(960,470,320,(52,45,34),a,im,sy=.6)
    return quote(m,t,d,0,['“It is not a just image.','It is just an image.”'],'AFTER JEAN-LUC GODARD',g)
def belief(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; L=en(m,3)-c[3]; e=1-up(t,d-1.3,1.3); a=up(t,.3,1.2)*(1-up(t,c[3]-.7,1.))*e
    if a>0:
        q=up(t,c[1]-.2,1.2); r=c[2]-.3; far=1-up(t,r,1.6); hy=640; 
        for k,(x,y,s) in enumerate([(560,210,130),(1010,150,170),(1430,230,120)]):
            C=col(TEAL,a*q*far); 
            if q*far>0: yy_=y+8*math.sin(t+k); line(im,sm([(x-s,yy_),(x-s*.6,yy_-s*.35),(x-s*.1,yy_-s*.5),(x+s*.4,yy_-s*.32),(x+s,yy_)],8),C,2); line(im,sm([(x-s,yy_),(x-s*.4,yy_+s*.12),(x+s*.4,yy_+s*.12),(x+s,yy_)],8),C,2); [line(im,[(x-s*.4+j*s*.3,yy_-s*.38),(x-s*.4+j*s*.3,yy_-s*(.7+.1*j))],C,2) for j in range(3)]
        line(im,[(0,hy),(W,hy)],col(WH,a),2); stand(im,960,hy,190,col(WH,a)); g_=up(t,r,2); glow(960,hy,170,(200,150,74),a*g_*.8,im,sy=.4)
        for k in range(60): x=30+k*32; h=(10+22*abs(math.sin(k*2.3)))*g_; line(im,[(x,hy),(x+5*math.sin(t*1.4+k),hy-h)],col(GOLD,a*g_),2) if h>1 else 0
    b=up(t,c[3]-.2,1)*e
    if b>0:
        A=[b*up(t,c[3]+L*s,1.) for s in(.22,.42,.70)]
        if A[0]>0: br=6*math.sin(t*1.3); glow(420,430,150,(80,64,42),A[0],im,sy=1.2); C=col(WH,A[0]); circ(im,420,240,48,C,3); line(im,sm([(400,290),(330,330-br),(300,440),(320,620),(330,740)],8),C,3); line(im,sm([(440,290),(510,330-br),(540,440),(520,620),(510,740)],8),C,3); line(im,sm([(365,450),(372,600),(378,740)],8),col(DIM,A[0]),2); line(im,sm([(475,450),(468,600),(462,740)],8),col(DIM,A[0]),2); glow(438,430,16,(220,120,80),A[0]*(.6+.4*max(0,math.sin(t*6))),im)
        if A[1]>0:
            glow(960,500,150,(54,84,88),A[1],im); C=col(WH,A[1]); poly(im,[(868,450+5*math.sin(t*1.4)),(1052,450-5*math.sin(t*1.4)),(1032,700),(888,700)],col((62,96,100),A[1])); line(im,[(850,280),(888,704),(1032,704),(1070,280)],C,3); cv2.ellipse(im,P(960,280),(110*16,18*16),0,0,360,C,3,cv2.LINE_AA,4); cv2.ellipse(im,P(960,450),(92*16,13*16),1.5*math.sin(t*1.4),0,360,col((200,226,226),A[1]),2,cv2.LINE_AA,4); line(im,[(884,330),(906,640)],col(WH,A[1]*.5),2)
        if A[2]>0: glow(1500,460,190,(196,120,56),A[2]*(.7+.12*math.sin(t*2)),im); handf(im,1500,470,230,A[2],t,tw=1)
        im=shade(im)
    caps(im,m,t); return im
def shape(im,pts,c,f=(15,15,14),w=3): poly(im,pts,f); line(im,pts,c,w,True)
def donk(im,x,y,s,a,t,walk=1.,load=0.):
    C=col(WH,a); ff=(24,23,21); X=lambda p:[(x+s*u,y+s*v) for u,v in p]; bob=.012*math.sin(t*5)*walk
    for (hx,o) in((-.62,0),(-.50,math.pi),(.42,math.pi*.5),(.54,math.pi*1.5)):
        sw=.17*math.sin(t*2.6+o)*walk; lf=.07*max(0,math.cos(t*2.6+o))*walk; shape(im,X([(hx-.075,-.72+bob),(hx+.075,-.72+bob),(hx+.05+sw*.5,-.36),(hx+.045+sw,-lf),(hx-.045+sw,-lf),(hx-.045+sw*.5,-.36)]),C,ff,2)
    b=[(-.74,-.92),(-.60,-1.10),(-.20,-1.12),(.20,-1.08),(.50,-1.18),(.72,-1.48),(.86,-1.62),(1.02,-1.56),(1.22,-1.28),(1.28,-1.14),(1.20,-1.06),(1.04,-1.12),(.90,-1.22),(.78,-1.02),(.66,-.78),(.46,-.62),(.0,-.56),(-.44,-.60),(-.68,-.70)]
    shape(im,X([(u,v+bob+(.04*math.sin(t*1.3) if u>.6 else 0)) for u,v in sm(b,7,True)]),C,ff)
    h=.04*math.sin(t*1.3)+bob
    for dx in(0,.10): shape(im,X([(u+dx,v+h) for u,v in sm([(.80,-1.58),(.70,-1.84),(.70,-2.06),(.80,-1.94),(.90,-1.62)],6)]),C,ff,2)
    circ(im,x+s*1.0,y+s*(-1.42+h),s*.028,C,-1); line(im,X([(-.74,-.92),(-.84,-.70+.03*math.sin(t*2)),(-.86,-.46)]),C,3)
    if load>0:
        for u in(-.32,.06): shape(im,X([(u-.18,-1.08+bob),(u+.18,-1.08+bob),(u+.20,-.74+bob),(u-.20,-.74+bob)]),col(GOLD,a*load),(44,34,18),2)
def sheep(im,x,y,s,a,t,f=1,lie=0):
    C=col((222,218,206),a); 
    if not lie: [line(im,[(x+s*u,y-s*.3),(x+s*u,y)],C,3) for u in(-.35,-.18,.2,.36)]
    o=0 if not lie else s*.22; n=11; pts=[]
    for k in range(66): th=k*2*math.pi/66; r=1+.07*abs(math.sin(th*n/2)); pts.append((x+s*.58*r*math.cos(th),y+o-s*.55+s*.33*r*math.sin(th)))
    shape(im,pts,C,(46,45,42),2); hx=x+f*s*.62; hy=y+o-s*.58+3*math.sin(t*.9+x); shape(im,sm([(hx-f*s*.1,hy-s*.16),(hx+f*s*.12,hy-s*.10),(hx+f*s*.24,hy+s*.10),(hx+f*s*.12,hy+s*.18),(hx-f*s*.06,hy+s*.08)],6,True),C,(18,18,17),2); line(im,[(hx-f*s*.04,hy-s*.13),(hx-f*s*.18,hy-s*.05)],C,2)
def grass(im,y0,y1,n,a,t,g=0.):
    for k in range(n):
        x=(k*433)%(W+60)-30; y=y0+((k*71)%100)/100*(y1-y0); h=14+(y-y0)*.16; w=.35*math.sin(t*1.3+x*.008); line(im,[(x,y),(x+h*.3*w,y-h*.55),(x+h*w,y-h)],col(GOLD if (k*7%10)/10<g else (120,126,104),a*(.4+.5*g*((k*7%10)/10<g))),2)
def donkey(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; L1=en(m,1)-c[1]; e=1-up(t,d-1.5,1.5); lab(im,m,t,.8,c[1]-.6,'Au hasard Balthazar','ROBERT BRESSON  ·  1966'); a=up(t,c[1]-.2,1.2)*(1-up(t,c[2]-.5,1.))*e
    if a>0:
        v=(t-c[1])*70; glow(1000,430,420,(70,68,60),a,im,sy=.5)
        for k,(y,h) in enumerate(((560,120),(640,70))): pts=[(x,y-h*(.5+.5*math.sin((x+v*(.3+.4*k))/(260+k*90)+k*2))) for x in range(0,W+1,30)]; poly(im,pts+[(W,740),(0,740)],[(22,22,21),(16,16,15)][k]); line(im,pts,col(DIM,a),2)
        poly(im,[(0,720),(W,720),(W,H),(0,H)],(11,11,10)); line(im,[(0,740),(W,740)],col(WH,a*.7),2)
        for k in range(16): X=(k*150-v)%2400-200; line(im,[(X,760+(k%3)*14),(X+50,760+(k%3)*14)],col(DIM,a*.7),2)
        donk(im,900,742,215,a,t,1.,up(t,c[1]+L1*.62,.8))
        for i,(s0,s1) in enumerate([(0,.34),(.30,.62),(.60,1.2)]):
            b=min(up(t,c[1]+L1*s0,.7),1-up(t,c[1]+L1*s1,.6))*a; X=1360+20*math.sin(t+i); 
            if b>0: stand(im,X,742,330,col([WH,TEAL,GOLD][i],b),1); line(im,[(1172,742-215*1.18),(X-24,742-330*.52)],col(DIM,b),2)
        im=shade(im)
    b=up(t,c[2]-.1,1.6)*e; gl=up(t,c[3]+.6,5)
    if b>0:
        glow(960,420,460,(84,80,64),b*(.7+.4*gl),im,sy=.55); pts=[(x,420-60*math.sin(x/420+1)) for x in range(0,W+1,30)]; poly(im,pts+[(W,H),(0,H)],(17,18,15)); line(im,pts,col(DIM,b),2); grass(im,440,600,90,b,t,gl)
        for (x,y,s,f,de) in [(470,560,120,1,.2),(1500,570,125,-1,.5),(690,500,95,1,.35),(1290,510,98,-1,.6),(990,480,88,1,.5)]: q=up(t,c[2]+(en(m,2)-c[2])*de,2.); sheep(im,x-f*170*(1-q),y,s,b*q,t,f) if q>0 else 0
        s=230; x,y=930,700; X=lambda p:[(x+s*u,y+s*v) for u,v in p]; C=col(WH,b); ff=(24,23,21); br=.012*math.sin(t*1.2)
        shape(im,X(sm([(-.95,-.10),(-.92,-.42),(-.62,-.62-br),(-.15,-.60-br),(.30,-.56),(.55,-.72),(.74,-.94),(.90,-1.0),(1.08,-.86),(1.30,-.58),(1.30,-.46),(1.16,-.42),(.98,-.54),(.86,-.52),(.78,-.28),(.62,-.04),(.1,.02),(-.5,.02)],7,True)),C,ff)
        for dx in(0,.11): shape(im,X([(u+dx,v) for u,v in sm([(.80,-.96),(.66,-1.18),(.62,-1.40),(.74,-1.30),(.90,-1.0)],6)]),C,ff,2)
        line(im,X([(.98,-.76),(1.05,-.74)]),C,3); line(im,X(sm([(.50,-.10),(.80,-.02),(1.0,-.06),(1.02,.02),(.62,.05)],6)),C,3); line(im,X(sm([(-.55,-.25),(-.25,-.10),(-.10,.02)],6)),C,2); line(im,X([(-.95,-.10),(-1.06,.0)]),C,3)
        for (x_,y_,s_,f,de) in [(330,720,150,1,.45),(1560,730,155,-1,.7)]: q=up(t,c[2]+(en(m,2)-c[2])*de,2.); sheep(im,x_-f*200*(1-q),y_,s_,b*q,t,f,1) if q>0 else 0
        grass(im,700,830,150,b,t,gl); im=shade(im)
    caps(im,m,t); return im
def q3(m,t,d):
    im=base(); e=1-up(t,d-1,1); c=m['caps'][0]; glow(W/2,450,380,(74,60,36),up(t,.2,2)*e*(1+.05*math.sin(t*1.3)),im,sy=.6); L=c[1]-c[0]
    for j,(l,s) in enumerate((('“Restoring our belief in the world –',0),('this is the power of modern cinema',.36),('(when it stops being bad).”',.70))): T(im,l,W/2,360+j*96,WH if j<2 else GOLD,up(t,c[0]-.2+L*s,1)*e,'serif',74)
    T(im,'GILLES DELEUZE  ·  CINEMA 2: THE TIME-IMAGE',W/2,680,GOLD,up(t,c[0]+2.,1.2)*e,'Light',21,tr=4); caps(im,m,t,(0,)); return im
def slides(m,t,d,S,e0=1.4):
    i=max(k for k,s in enumerate(S) if t>=s[0]); s=S[i]; n=S[i+1][0] if i+1<len(S) else d; f=lambda j,p: kb(S[j][1],p,1.01,1.08,*(S[j][2] if len(S[j])>2 else (0,0))); A=f(i,(t-s[0])/(n-s[0])); x=ez((t-s[0])/.9)
    if i and x<1: A=mix(f(i-1,1),A,x)
    im=shade(mul(A,up(t,0,1)*(1-up(t,d-e0,e0)))); caps(im,m,t); return im
def power(m,t,d):
    c=[x[0]-.4 for x in m['caps']]; return slides(m,t,d,[(0,mul(ph('0147',cy=.55),.8)),(c[1],ph(COL,cy=.55,cx=.35,zoom=1.06,gain=.95)),(c[2],ph(MET,cy=.45,gain=.92),(-70,0)),(c[3],ph('0121',False,cy=.36,gain=1.15,sat=.95),(0,-20))])
def small(m,t,d):
    c=[x[0]-.4 for x in m['caps']]; L=en(m,1)-c[1]; return slides(m,t,d,[(0,ph('0160',cy=.4,gain=.9)),(c[1],NOWP()),(c[1]+L*.30,ph('0175',False,cy=.30,gain=1.08,sat=1.)),(c[1]+L*.58,ph(LAMP,cy=.72,cx=1.,zoom=1.75,gain=.92)),(c[2],ph(COR,cy=.5,gain=.85),(-40,0))])
def room(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; e=1-up(t,d-1.2,1.2); a=up(t,.3,1.4)*e; fl=1+.02*math.sin(t*29); x0,y0,x1,y1=410,70,1510,689; A=kb(mix(ph('0178',cy=.3),NOWP(),up(t,c[2]-.4,2.5)),t/d,1,1.06,vig=False); s=cv2.resize(A,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA); glow(W/2,390,520,(70,69,64),a*fl*.9,im,sy=.7); im[y0:y1,x0:x1]=mul(s,a*fl); g=up(t,c[1]+1,3)*e; q=up(t,c[2],2.)*e
    heads(im,(0,1,2),(4,4,4))
    for i,(x,y,s_,r) in enumerate(HEADS): b=g*(.55+.45*math.sin(t*1.25)); glow(x,y+s_*.9,12+5*r,(200,150,74),b*.8,im) if b>.02 else 0
    if q>0:
        for i in range(len(HEADS)-1):
            x,y,s_,r=HEADS[i]; X,Y,S_,R_=HEADS[i+1]
            if r==R_: line(im,[(x,y+s_*.9),((x+X)/2,y+s_*1.15),(X,Y+S_*.9)],col(GOLD,q*.55),1)
    im=shade(im); caps(im,m,t); return im
def answer(m,t,d):
    c=[x[0] for x in m['caps']]; e=1-up(t,d-1.2,1.2); im=base(); T(im,'Can cinema think?',W/2,440,WH,min(up(t,c[0]+.6,1),1-up(t,c[1]-.4,.6)),'serif',112); st_=c[1]+(en(m,1)-c[1])*.45; q=(t-st_)/3.
    if c[1]<t: glow(960,440,60,(230,186,100),up(t,c[1],1)*(1-cl(q)),im)
    if q>0: A=kb(ph('0177',False,cy=.2,gain=1.5,sat=1.),cl((t-st_)/(d-st_)),1,1.06); M=np.zeros((H,W),np.uint8); circ(M,960,440,30+1150*ez(q),255,-1); im=shade(comp(im,A,soft(M,3)))
    im=mul(im,e); caps(im,m,t); return im
def exercise(m,t,d):
    im=base(); c=[x[0] for x in m['caps']]; a=up(t,.3,1.2); dk=up(t,c[1]+.6,2.2); up_=up(t,c[2],1.4); lk=(1-up(t,en(m,3)+.6,2.2))
    b=a*(1-dk)
    if b>0: v=cv2.resize(kb(NOWP(),t/d,1,1.05),(1200,675),interpolation=cv2.INTER_AREA); im[90:765,360:1560]=mul(v,b); rect(im,360,90,1560,765,col(WH,b),2); im=shade(im)
    if up_>0: k=up_*lk; o=.08+.92*up(t,c[2]+.2,1.6); glow(960,410,320,(84,66,36),k*up(t,c[3],3),im,sy=.7); eye(im,960,410,300,k,o=o*(1 if (t%5)>.25 else .15))
    caps(im,m,t); return im
def end(m,t,d):
    im=base(); a=1-up(t,d-2.6,2.4); glow(W/2,330,260,(120,98,56),up(t,.2,2.5)*a*(1+.06*math.sin(t*1.2)),im); T(im,'Deleuze and Cinema',W/2,320,WH,up(t,.8,1.6)*a,'serif',104)
    for i,l in enumerate(['Can cinema think?','The image that moves','The face','When action breaks','The crystal of time','A reason to believe in this world']): T(im,l,W/2,440+i*40,WH if i==5 else (170,165,152),up(t,2+i*.35,1)*a,'Light',25)
    T(im,'A film and music by Reeraa',W/2,760,WH,up(t,4.8,1.4)*a,'Light',34); T(im,'PART SIX OF SIX',W/2,815,DIM,up(t,5.3,1.4)*a,'Light',19,tr=4); T(im,'Music: Erosion of Silence',W/2,853,DIM,up(t,5.6,1.4)*a,'Light',22); return im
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
            e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-threads','2','-crf','25','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-vf','scale=out_color_matrix=bt709',f'/tmp/dc6/seg_{key}.mp4'],stdin=subprocess.PIPE)
            for n in range(MK[key]['frames']): e.stdin.write(frame(key,n).tobytes())
            e.stdin.close(); assert e.wait()==0; print(key,flush=True)
