# New pictures for episode 8: curtain, sheet8, gust, long, signs, spot8, ball, juggle, race, drum, gates, treewind.
import sys; sys.path.insert(0,'/tmp/w/ep7')
import vis7 as V7
from vis7 import *
WL=lambda:nz('wl',21,((60,40,1),(9,9,.35),(1.6,1.6,.22)))
box=lambda x0,x1,y0,y1,s=2.:np.clip((hX-x0)/s+.5,0,1)*np.clip((x1-hX)/s+.5,0,1)*np.clip((hY-y0)/s+.5,0,1)*np.clip((y1-hY)/s+.5,0,1)
def breeze(u,p):                  # how far the curtain is filled
    b=.5+.5*np.sin(u*.62-1.5); b=b*b*(3-2*b); return (.16*b if p.get('calm') else b*(1. if p.get('big') else .72))+.05*np.sin(u*1.7)*(0 if p.get('calm') else .5)
def curtain(u,p):
    b=breeze(u,p); ev=p.get('eve'); day=.86 if not ev else .50-.12*p.get('dk',0); x0,x1,y0,y1=760.,1180.,150.,760.; wall=(.13 if not ev else .075)+.012*WL(); lt=np.exp(-np.hypot((hX-900)/900,(hY-520)/620)**2); g=wall*(.55+.9*lt)
    fl=np.clip((hY-880)/3+.5,0,1); pl=np.abs(((hX-960)/(hY-560)*3.2)%1-.5)>.485; fg=(.07 if not ev else .04)*(1-.4*pl)*(.6+lt); hx=960+(hY-880)*-.9; sp=np.clip((230+(hY-880)*.5-np.abs(hX-hx))/60+.5,0,1)*np.exp(-(hY-880)/170)*(hY>880); fg=fg+sp*day*.30*(1-.35*pl)*(.8+.2*np.sin(hX*.012+u)); g=g*(1-fl)+fl*fg
    sky=day*(.86+.18*cv2.resize(fog(161,u*10),(W//2,H//2))); w=box(x0,x1,y0,y1); fr=np.maximum(box(958,982,y0,y1),box(x0,x1,440,456)); fr=np.maximum(fr,np.maximum(box(x0-16,x1+16,y0-16,y1+16)-box(x0,x1,y0,y1),0)); g=g*(1-w)+w*sky; g=g*(1-fr)+fr*.16*(1 if not ev else .6)
    # the cloth hangs from a rod and is blown into the room, towards the left
    v=np.clip((hY-118)/(730-60*b),0,1.2); out=b*430*np.sin(np.clip(v,0,1)*1.9)**1.7*(1+.10*np.sin(u*1.3+v*3)); L=742-out*1.0+6*np.sin(v*7+u*1.1); Rr=1075-out*.42-60*v*(1-b)+8*np.sin(v*5-u*.9+1); s=(hX-L)/(Rr-L); inn=np.clip((hX-L)/2+.5,0,1)*np.clip((Rr-hX)/2+.5,0,1)*np.clip((hY-118)/2+.5,0,1); yb=850-150*b*(1-.35*s)+9*np.sin(s*26+u*1.4)*(1-.3*b); inn=inn*np.clip((yb-hY)/2.5+.5,0,1)
    ph=s*2*np.pi*(8.5)+1.3*np.sin(s*7+v*2.1-u*.8)+.9*np.sin(v*3.3-u*1.25)*b; f=.5+.5*np.sin(ph); f2=.5+.5*np.sin(ph*2.1+1+v*2); back=cv2.GaussianBlur(g.astype(np.float32),(0,0),9); c=(.34 if not ev else .17)+(.30*day)*f**1.3+.07*f2*day+.42*back*(.55+.35*f); c=c*(1-.25*b*np.clip(1-s*2.2,0,1)); g=g*(1-inn*.96)+inn*.96*c; rod=box(700,1240,108,118); g=g*(1-rod)+.05*rod
    return g
def s_curtain(u,S): return UP(np.clip(curtain(u,S['p']),0,1).astype(np.float32))
def s_sheet8(u,S):                # evening; the wind turns a sheet of paper round
    D=S['D']; t0=capt(S,'fallen from the table',7.)-2.2; tb=capt(S,'there was something written',D*.6); g=curtain(u,dict(eve=1,big=1 if u<t0+5 else 0,calm=u>1e9)); z=ease((u-t0-3.4)/6.); k=np.clip((u-t0)/2.6,0,1)
    if u>t0-.2:                   # falling, then lying on the floor; then we look at it from near
        cx=1380-420*k+60*np.sin(k*7)*(1-k); cy=620+330*k**1.6; a=(.5+2.2*(1-k)*np.sin(k*9))*(1-z)+.06*z; sx=(120+470*z); sy=(26+60*(1-k)*abs(np.sin(k*11)))*(1-z)+330*z; cx=cx*(1-z)+960*z; cy=cy*(1-z)+520*z; g=g*(1-.78*z)
        X=(hX-cx)*np.cos(a*.35)+(hY-cy)*np.sin(a*.35); Y=-(hX-cx)*np.sin(a*.35)+(hY-cy)*np.cos(a*.35); m=np.clip((sx-np.abs(X))/2+.5,0,1)*np.clip((sy-np.abs(Y))/2+.5,0,1); sh=np.clip((sx+14-np.abs(X-16*z-6))/30,0,1)*np.clip((sy+14-np.abs(Y-20*z-8))/30,0,1); g=g*(1-.5*sh*k); pg=.56+.10*np.clip(1-(X+sx)/(2*sx),0,1)+.012*WL()
        w=ease((u-tb+.6)/3.5)*z
        if w>0: q=memo('v8wr',lambda:_columns(4)); ink=cv2.remap(q,((X+sx)/(2*sx)*1120).astype(np.float32),((Y+sy)/(2*sy)*636).astype(np.float32),cv2.INTER_LINEAR); pg=pg*(1-.80*ink*w)
        g=g*(1-m)+pg*m
    return UP(np.clip(g,0,1).astype(np.float32))
def s_gust(u,S):                  # grass that lies down and stands up again
    hz=360; Z=260/np.maximum(hY-hz,1.2); Xw=(hX-960)*Z/620; T=memo('grass',lambda:_grass()); fold=lambda v:(2047-np.abs(np.mod(v,4094)-2047)).astype(np.float32); wv=fbm(171,((150,60,1),(60,26,.5)))[::2,::2]; ph=nat((wv-wv.mean())/wv.std(),(Xw*120-u*95),(Z*150+u*14)); lie=np.clip(.5+.42*ph,0,1); lie=lie*lie*(3-2*lie); gx=fold(Xw*300+900+lie*34); gy=fold(Z*420-lie*16)
    lod=np.clip((Z-1.3)/4,0,1); t=cv2.remap(T[0],gx,gy,cv2.INTER_LINEAR)*(1-lod)+cv2.remap(T[1],gx,gy,cv2.INTER_LINEAR)*lod; g=(.10+.26*t)*(.50+1.25*lie); fo=np.clip(1-np.exp(-(Z-1.2)*.20),0,1)**1.2; g=g*(1-fo)+.46*fo; sky=.46+.30*cv2.resize(fog(163,u*26),(W//2,H//2))-.10*np.clip((hz-hY)/hz,0,1); m=np.clip((hY-hz)/3+.5,0,1); return UP(np.clip(sky*(1-m)+g*m,0,1).astype(np.float32))
def s_long(u,S):                  # a line that keeps the world away, and becomes too long
    m=S['p']['m']; D=S['D']; k=ease((u-1.)/(D*.8)); g=.050+.035*cv2.resize(fog(165,u*6),(W//2,H//2)); x0=430.
    L={0:220+520*k,1:740+1100*k,2:1840}[m]; y=560+(8*np.sin(u*.8))*(1+k*(m==1)); dr=0 if m==0 else .00006*(k if m==1 else 1); yy=y+dr*np.maximum(0,hX-x0)**2; x1=x0+L; tp=np.clip((x1-hX)/60,.25,1); d=np.abs(hY-yy); on=(hX>x0-150)*np.clip((x1-hX)/3+.5,0,1); w=np.where(hX>x0,4.2*tp,7); ln_=np.clip((w-d)/1.6+.5,0,1)*on; hi=np.exp(-((hY-yy+1.5)/1.8)**2)*on*(hX>x0); gd=np.clip((5-np.abs(hX-x0))/2+.5,0,1)*np.clip((30-np.abs(hY-yy))/2+.5,0,1); g=np.maximum(g,ln_*np.where(hX>x0,.34,.13)); g=g+.55*hi*(.6+.4*np.exp(-((hX-x0-((u*140)%2600))/170)**2)); g=g*(1-gd)+.30*gd+.05*np.exp(-d/40)*on
    px={0:x1+190,1:x1+190-1500*ease((u-D*.62)/(D*.3)),2:x0+130+0*k}[m]; py=560+7*np.sin(u*1.1+2)+(120 if m==2 else 120*ease((u-D*.62)/(D*.3)) if m==1 else 0); q=np.hypot(hX-px,hY-py); g=g+.95*np.exp(-(q/12)**2)+.22*np.exp(-q/36)+.09*np.exp(-q/190); return UP(np.clip(g,0,1).astype(np.float32))
sm_=lambda y:np.clip((y-800)/90,0,1)
def s_signs(u,S):                 # a sheet that fills with signs until nothing can be read
    D=S['D']; Q=memo('v8sg',lambda:[_c8(i) for i in range(9)]); g=np.full((H,W),.80,np.float32)*PAPER()/.80; t=np.clip((u-1.)/(D-3.2),0,1)*9.
    for i in range(9):
        a=ease((t-i)*1.0); 
        if a>0: sh=np.clip((a*1.35-(1-XX/W)*1.0+.02)*7,0,1); g=g*(1-(.90 if i<3 else .72)*Q[i]*sh*(1-.93*sm_(YY)))
    return np.clip(g,0,1)
def _c8(i):
    q=_columns(6); r=R(300+i); z=r.uniform(1.25,1.9) if i else 1.62; q=np.roll(q,int(r.integers(0,900))*(i>0),1); q=np.roll(q,int(r.integers(0,500))*(i>0),0); return np.clip(cv2.warpAffine(q,np.array([[z,0,960-560*z+r.uniform(-90,90)*(i>0)],[0,z,520-318*z+r.uniform(-70,70)*(i>0)]],np.float32),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP if i else cv2.BORDER_CONSTANT),0,1)
def s_spot8(u,S):                 # the eye goes from the hand to the face to the foot, and sees nothing
    D=S['D']; F=figure(); sc=1.12; M=np.array([[sc,.01*np.sin(u*.4),960-260*sc],[0,sc,1000-846*sc]],np.float32); m=cv2.resize(soft(cv2.warpAffine(F,M,(W,H)),2.),(W//2,H//2)); g=.30+.02*WL(); g=g*(1-m*.72); P=[(830,560),(962,210),(1090,560),(900,960),(1030,960),(962,205)]; t=[.8]+[capt(S,w,2+2*i) for i,w in enumerate(('the hands','the face','the feet','confused'))]; i=max([j for j,a in enumerate(t) if u>=a],default=0); a=P[min(i,3)] if i<4 else P[int((u-t[4])*1.4+3)%6]; b=P[max(0,min(i,3)-1)] if i<4 else P[int((u-t[4])*1.4+2)%6]; e=ease((u-t[i])/.8) if i<4 else ease((((u-t[4])*1.4)%1)*1.6); x,y=b[0]+(a[0]-b[0])*e,b[1]+(a[1]-b[1])*e; q=np.hypot(hX-x,hY-y); lt=np.clip((125-q)/26+.5,0,1); g=g*(.13+1.55*lt)+.03*np.exp(-q/240); return UP(np.clip(g,0,1).astype(np.float32))
CIR=((520,.80),(845,.62),(1110,.64),(1420,.82))
def ball_xy(u):
    n=u/1.55; i=int(n); f=n-i; o=(0,2,1,3,0,1,3,2); a,b=CIR[o[i%8]],CIR[o[(i+1)%8]]; ya,yb=[905-(1-c[1])*330 for c in(a,b)]; h=430; return a[0]+(b[0]-a[0])*f+40*(1-f)-40*f*0, (ya+(yb-ya)*f)-30-h*4*f*(1-f),a[1]+(b[1]-a[1])*f
def s_ball(u,S):                  # an old game: the ball must not touch the ground
    g=.30+.34*np.exp(-np.hypot((hX-960)/900,(hY-420)/520)**2)+.05*cv2.resize(fog(167,u*8),(W//2,H//2)); gr=np.clip((hY-745)/40+.5,0,1); g=g*(1-gr)+gr*(.24+.20*np.exp(-np.hypot((hX-960)/760,(hY-860)/140)**2)); F=figure()
    for j,(x,sc) in enumerate(sorted(CIR,key=lambda c:c[1])): y=905-(1-sc)*330; z=sc*.62; M=np.array([[z,.02*np.sin(u*.9+j*2),x-260*z],[0,z,y-846*z]],np.float32); m=cv2.resize(cv2.warpAffine(F,M,(W,H),flags=cv2.INTER_AREA),(W//2,H//2),interpolation=cv2.INTER_AREA); g=g*(1-.42*np.exp(-((hX-x)/(95*z*1.6))**2-((hY-y-4)/(17*z*1.6))**2)); g=g*(1-m*(.80+.14*(sc>.7)))
    bx,by,bs=ball_xy(u); yg=905-(1-bs)*330; g=g*(1-.35*np.exp(-((hX-bx)/30)**2-((hY-yg)/7)**2)); r=17*bs/.7; q=np.hypot(hX-bx,hY-by)/r; m=np.clip((1-q)*r/2+.5,0,1); g=g*(1-m)+m*(.62+.32*np.clip(-(hX-bx)-(hY-by),-r,r)/r); return UP(np.clip(g,0,1).astype(np.float32))
def s_juggle(u,S):                # many things in the air, and one quiet point below
    g=.040+.035*cv2.resize(fog(168,u*6),(W//2,H//2)); hz=905; g=g+.10*np.exp(-np.hypot((hX-960)/420,(hY-880)/140)**2); T=2.35
    for i in range(5):
        for j in range(12):
            f=((u-j*.035)/T+i/5)%1; d=1 if (int(np.floor((u-j*.035)/T+i/5))+i)%2 else -1; x=960+d*(230*np.cos(np.pi*f)); y=840-(610-28*(i%3))*4*f*(1-f); q=np.hypot(hX-x,hY-y); g=g+(.95*np.exp(-(q/11)**2)+.12*np.exp(-q/42) if j==0 else .11*(1-j/12)*np.exp(-(q/8)**2))
    for x in(730,1190): g=g+.18*np.exp(-np.hypot((hX-x)/60,(hY-846)/12)**2)
    F=figure(); z=.50; m=cv2.resize(cv2.warpAffine(F,np.array([[z,0,960-260*z],[0,z,hz-846*z]],np.float32),(W,H),flags=cv2.INTER_AREA),(W//2,H//2),interpolation=cv2.INTER_AREA); g=g*(1-m)+m*.012; return UP(np.clip(g,0,1).astype(np.float32))
def race_x(u,S):
    D=S['D']; k=np.clip((u-4.)/(D-6.),0,1); a=1300*k; b=1300*min(.66,(1-np.exp(-k*3.4))*.70); return 310+a,310+b,k
def s_race(u,S):                  # one hurries and does not arrive, one walks
    a,b,k=race_x(u,S); g=.045+.03*cv2.resize(fog(169,u*5),(W//2,H//2))
    for j,(x,y) in enumerate(((b,430),(a,650))):
        g=g+.14*np.clip((1.6-np.abs(hY-y))/1.2+.5,0,1)*(hX>310)*(hX<1610)*(.5+.5*((hX//26)%2)); tr=(hX>310)*(hX<x)*np.exp(-np.abs(hY-y)/3)*.42; g=g+tr*(.4+.6*np.exp(-(x-hX)/300)); br=(1-.86*ease((k-.55)/.35)) if j==0 else 1.; w=y+(9*np.sin(u*15)*(1-ease((k-.45)/.3)) if j==0 else 3*np.sin(u*3.2)); q=np.hypot(hX-x,hY-w); g=g+br*(.98*np.exp(-(q/14)**2)+.24*np.exp(-q/40)+.08*np.exp(-q/170))
    q=np.abs(hX-1610); g=g+(.10+.45*ease((k-.96)/.04)*np.exp(-np.abs(hY-650)/160))*np.exp(-(q/3)**2)*(np.abs(hY-540)<230); return UP(np.clip(g,0,1).astype(np.float32))
def beats8(S):                    # slow piece, then quick piece
    D=S['D']; c=capt(S,'quick piece',D*.5); m=capt(S,'master looks',D*.8); return np.concatenate([np.arange(1.2,c-1.2,2.6),np.arange(c,m-1.,.78),np.arange(m,D-1.,1.6)])
def s_drum(u,S):                  # sand on the skin of a drum
    r0=nz('sd',91,((1.3,1.3,1),(3,3,.4))); X=(hX-960)/560; Y=(hY-560)/300; q=np.hypot(X,Y); a=0.
    ph=0.
    for t in beats8(S):
        if u>t: e=u-t; a+=np.exp(-e*2.0)*np.cos(e*30)*.9; ph+=np.exp(-e*1.7)
    md=np.cos(np.clip(q,0,1)*np.pi*3.5-.3*0)*np.exp(-q*.5); g=.055+.02*WL()*.4; skin=np.clip((1-q)*150+.5,0,1); lt=.40+.13*np.clip(-X*.8-Y*.6,-1,1)+a*.16*md; lines_=np.exp(-((np.mod(q*3.5+.15,1)-.5)/.13)**2)*min(1,ph); sand=np.clip(r0*1.2-.9+1.5*lines_*min(1,ph*1.2)-.5*min(1,ph)*(1-lines_),0,1.4)*(q<.97); g=g*(1-skin)+skin*(lt+.42*sand); rim=np.exp(-((q-1.02)/.022)**2); g=g*(1-rim*.8)+rim*(.20+.25*np.clip(-X-Y,0,1)); side=np.clip((np.hypot(X/1.04,(Y-.32)/1.06)<1)*(q>1.03),0,1)*(Y>0); g=g*(1-side)+side*(.12+.05*np.clip(-X,-1,1)+.012*WL()); return UP(np.clip(g,0,1).astype(np.float32))
def gate(z,cy=610.):              # two posts and two beams, z = size
    X=(hX-960)/z; Y=(hY-cy)/z; p=np.maximum(np.clip((16-np.abs(X+190-Y*.02))*z/2+.5,0,1),np.clip((16-np.abs(X-190+Y*.02))*z/2+.5,0,1))*np.clip((Y+262)*z/2+.5,0,1)*np.clip((250-Y)*z/2+.5,0,1); c=np.clip((15-np.abs(Y+262+X*X*-.00016))*z/2+.5,0,1)*np.clip((272-np.abs(X))*z/2+.5,0,1); d=np.clip((9-np.abs(Y+190))*z/2+.5,0,1)*np.clip((214-np.abs(X))*z/2+.5,0,1); return np.maximum(np.maximum(p,c),d)
def s_gates(u,S):                 # through the gate, into the mountains, deeper, and out at the same gate
    D=S['D']; k=np.clip((u-1.)/(D-4.),0,1); g=cv2.resize(s_mountain(u*1.2,dict(p=dict(light=.62-.30*np.sin(np.pi*k),pan=.8,seed=2),D=D*1.2,cap=[])),(W//2,H//2)); mz=1+1.5*np.sin(np.pi*min(1,k))**2; M=np.array([[mz,0,480*(1-mz)],[0,mz,250*(1-mz)]],np.float32); g=cv2.warpAffine(g.astype(np.float32),M,(W//2,H//2),flags=cv2.INTER_LINEAR); fg=cv2.resize(fog(175,u*22),(W//2,H//2)); f=np.sin(np.pi*k)**4; g=g*(1-.62*f)+f*.62*(.34+.36*fg)
    for a,b,far in((0.,.30,0),(.62,1.0,1)):
        if far: z=np.exp(np.log(.10)*(1-ease((k-a)/(b-a)))); al=ease((k-a)/.14)
        else: z=np.exp(np.log(9.)*ease((k-a)/(b-a))**1.3); al=1-ease((z-6)/3)
        if al>0:
            m=gate(z,610.); gr=np.clip((hY-(610+250*z))/3+.5,0,1); g=g*(1-gr*al)+gr*al*(.05+.05*np.exp(-np.abs(hX-960)/(120*z))); g=g*(1-m*al*.97)+m*al*.03
    return UP(np.clip(g,0,1).astype(np.float32))
def tree8():
    r=R(181); B=[]
    def go(par,l,a,w,d):
        i=len(B); B.append((par,l,a,w,d))
        if d>=8 or w<.7: return
        n=2 if d>0 else 3
        for j in range(n if r.uniform()>.12 else 1): go(i,l*r.uniform(.70,.88),r.uniform(.16,.55)*(1 if (j+d)%2 else -1)*(1 if n==2 else (j-1)*1.1 or .15),w*r.uniform(.60,.74),d+1)
    go(-1,190,0.,30.,0); return B,r.uniform(0,6.3,len(B))
def s_treewind(u,S):              # the wind goes through the tree, the tree does not go with it
    B,q=memo('v8tr',tree8); G=S['p']['g']; gu=G*(.55+.45*np.sin(u*.55)+.22*np.sin(u*1.37+1)); m=np.zeros((H,W),np.uint8); P=[]; lf=np.zeros((H,W),np.uint8); s=8
    for i,(par,l,a,w,d) in enumerate(B):
        if par<0: x,y,A=760.,985.,0.
        else: x,y,A=P[par]
        A=A+a+(gu*.030+.012*np.sin(u*2.1+q[i])*G)*d*.55; x1=x+l*np.sin(A); y1=y-l*np.cos(A); P.append((x1,y1,A)); cv2.line(m,(int(x*s),int(y*s)),(int(x1*s),int(y1*s)),255,max(1,int(w)),cv2.LINE_AA,3)
        if d>=6: 
            for j in range(2): e=q[i]+j*2+np.sin(u*3+q[i])*.5*G; cv2.ellipse(lf,(int((x1+9*np.cos(e))*s),int((y1+9*np.sin(e))*s)),(int(7*s),int(3.2*s)),np.degrees(e),0,360,255,-1,cv2.LINE_AA,3)
    sky=.44+.34*fog(177,u*42*G+20)-.10*np.clip((YY-300)/900,0,1); gl=np.clip((YY-(975+8*np.sin(XX/190)))/3+.5,0,1); g=sky*(1-.93*f1(m))*(1-.80*f1(lf)); g=g*(1-gl)+gl*(.09+.02*np.sin(XX*.6+np.sin(XX*.13)*4+u*2)*(YY<1000)); r=R(183)
    for i in range(70):           # pollen, seeds
        v=r.uniform(150,330)*G; x=(r.uniform(0,2200)+u*v)%2200-120; y=r.uniform(80,900)+34*np.sin(u*r.uniform(.6,1.5)+i); a=r.uniform(.2,.6); xi,yi=int(x),int(y)
        if 6<xi<W-7 and 6<yi<H-7: yy,xx=np.mgrid[yi-6:yi+7,xi-6:xi+7]; g[yi-6:yi+7,xi-6:xi+7]+=a*np.exp(-((xx-x)**2/9+(yy-y)**2/5))
    return np.clip(g,0,1).astype(np.float32)
import vis1 as _v1
_columns=_v1._columns; _grass=_v1._grass
V.SC.update(curtain=s_curtain,sheet8=s_sheet8,gust=s_gust,long=s_long,signs=s_signs,spot8=s_spot8,ball=s_ball,juggle=s_juggle,race=s_race,drum=s_drum,gates=s_gates,treewind=s_treewind)
V.TONE.update(signs='paper',drum='wood')
SC,TONE=V.SC,V.TONE
