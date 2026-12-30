# New pictures for episode 10: shop, things, moon, ground, two10, turncup, yard, copies, crowd (ten doors), hill.
import sys; sys.path.insert(0,'/tmp/w/ep9')
import vis9 as V9
from vis9 import *
from vis1 import _columns,_grass
def fig(sc,x,yb,u=0,ph=0,blur=0):
    F=figure(); m=cv2.warpAffine(F,np.array([[sc,.012*np.sin(u*.8+ph),x-260*sc],[0,sc,yb-846*sc]],np.float32),(W,H),flags=cv2.INTER_AREA); m=cv2.resize(m,(W//2,H//2),interpolation=cv2.INTER_AREA); return cv2.GaussianBlur(m,(0,0),blur) if blur else m
def s_shop(u,S):                  # a street in the morning; a shutter goes up
    p=S['p']; D=S['D']; o=p.get('o'); k=ease((u-(capt(S,'lifts the shutter',4.)-.2))/3.6) if o is None else o; WLL=WL(); g=.30+.011*WLL-.05*(hY/H)+.03*np.exp(-np.hypot((hX-960)/800,(hY-300)/500)**2); g=g*(1+.10*(np.abs(((hY-60)/34)%1-.5)>.47)*(hY<330)*-1)
    for x in(250,640,1280,1670): w=box(x-62,x+62,60,250); g=g*(1-w)+w*(.15+.10*sm((x+62-hX)/124)); fr=np.maximum(box(x-2,x+2,60,250),box(x-62,x+62,150,154)); g=g*(1-fr)+.34*fr
    aw=box(560,1360,330,392); st=((hX-560)//50)%2; g=g*(1-aw)+aw*(.44+.16*st-.10*(hY-330)/62)
    x0,x1,y0,y1=600.,1320.,392.,860.; ins=box(x0,x1,y0,y1); gl=.62+.26*np.exp(-np.hypot((hX-960)/330,(hY-560)/220)**2); sh=np.zeros_like(g)
    for y in(520,610,700): sh=np.maximum(sh,box(640,1280,y,y+9)); 
    lo=np.zeros_like(g); r=R(231)
    for y in(520,610,700):
        for i in range(8): x=680+i*80+r.uniform(-8,8); a=r.uniform(26,36); lo=np.maximum(lo,sm((1-np.hypot((hX-x)/a,(hY-y+15)/(16+3*np.sin(i*2.1))))*9))
    ct=box(600,1320,752,860); inn=gl*(1-.45*sh); inn=inn*(1-lo)+lo*(.40+.18*sm((((hX*.7+hY)/26)%1)*.6)); inn=inn*(1-ct)+ct*(.30-.05*((hX//60)%2)); g=g*(1-ins)+ins*inn
    yb=y1-(y1-y0-26)*k; s=box(x0,x1,y0,yb); sl=((hY-yb)/15)%1; g=g*(1-s)+s*(.27+.10*sl-.05*(sl<.12)+.02*WLL); g=g*(1-.5*box(x0,x1,yb,yb+5))
    pv=sm((hY-900)/2+.5); kb=sm((hY-868)/2+.5); g=g*(1-kb)+kb*(.36+.02*WLL); g=g*(1-pv)+pv*(.23+.03*WLL+k*.24*np.exp(-((hX-960-(hY-900)*.1)/(380+(hY-900)*1.2))**2)*np.exp(-(hY-900)/150))
    bus=p.get('bus')
    if bus=='t': bus=max(.2,capt(S,'bus goes by',3.)-1.9)
    if bus:
        bx=2500-(u-bus)*760; m=box(bx-560,bx+560,430,900); 
        if m.max()>0: g=g*(1-m*.97)+m*(.17+.03*(hY<560)); 
        for i in range(6): w=box(bx-530+i*178,bx-530+i*178+158,480,640); g=g*(1-w)+w*(.50+.12*np.sin(hX*.01+u*8))
        for xx in(-360,360): q=np.hypot(hX-bx-xx,hY-898); m=sm((58-q)/2+.5); g=g*(1-m)+m*(.05+.12*(q<20))
        g=cv2.GaussianBlur(g.astype(np.float32),(0,0),sigmaX=5,sigmaY=.6) if 0<bx+700 and bx-700<W else g
    for i,(x,sc) in enumerate(p.get('q',())): m=fig(sc,x,985,u,i*2,1.0); g=g*(1-.55*np.exp(-((hX-x)/(90*sc))**2-((hY-985)/14)**2)); g=g*(1-m)+m*(.055+.05*sm((hX-x)/60)*0)
    g=g+.05*np.exp(-np.hypot((hX-300)/900,(hY-60)/500)**2); return UP(sm(g).astype(np.float32))
def s_things(u,S):                # wood, brush, stone, paper, a figure half carved; morning light on the table
    b=memo('v10th',lambda:_things()); D=S['D']; X=XX*.62+YY*.0; k=.10*u; lt=memo('v10tl',lambda:None); g=b[0]; wx=(XX-1080-6*u+(YY-540)*.55)/470; wy=(YY-520+(XX-960)*.10)/430; w=cv2.GaussianBlur((sm((1-np.abs(wx))*9)*sm((1-np.abs(wy))*9)*(1-.75*np.exp(-(wx/.05)**2))*(1-.75*np.exp(-(wy/.05)**2))).astype(np.float32),(0,0),9); lf=sm(.5+.7*(fbm(233,((90,60,1),(30,22,.6)))-.5)*3+.12*np.sin(u*.7+XX/260)); g=g*(.62+.62*w*(.75+.25*lf)); z=1.03+.05*u/D; M=np.array([[z,0,960*(1-z)],[0,z,560*(1-z)]],np.float32); return sm(cv2.warpAffine(g.astype(np.float32),M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE))
def _obj(g,m,c,off=(16,20),sh=.62,bl=11):
    s=cv2.GaussianBlur(cv2.warpAffine(m.astype(np.float32),np.array([[1,0,off[0]],[0,1,off[1]]],np.float32),(W,H)),(0,0),bl); g=g*(1-sh*s); return g*(1-m)+m*c
def _poly(P): m=np.zeros((H*2,W*2),np.uint8); cv2.fillPoly(m,[np.round(np.array(P)*2*16).astype(np.int32)],255,cv2.LINE_AA,4); return cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def _things():
    wd=fbm(235,((260,2.6,1),(90,1.2,.6),(30,60,.5))); wd=(wd-wd.mean())/wd.std(); g=.27+.035*wd
    for y in(262,618,930): g=g*(1-.6*np.exp(-((YY-y)/2.4)**2))
    # paper with our branch and bird
    b=brpic(); src=np.float32([[1000,0],[1920,0],[1920,1080],[1000,1080]]); dst=np.float32([[720,150],[1178,118],[1216,692],[752,724]]); Mx=cv2.getPerspectiveTransform(src,dst); m=_poly(dst); im=cv2.warpPerspective(b.astype(np.float32),Mx,(W,H),flags=cv2.INTER_AREA); g=_obj(g,m,im*.93,(9,11),.5,8)
    # wooden sword, long curve
    t=np.linspace(0,1,90); cx=170+1560*t; cy=905+60*np.sin(np.pi*t*.92+.05)*-1+20*t; w=21-5*t; w=w*np.clip((1.012-t)*22,0,1)**.6; up=np.stack([cx,cy-w],1); dn=np.stack([cx,cy+w],1); m=_poly(np.vstack([up,dn[::-1]])); yc=np.interp(XX[0],cx,cy)[None]; ww=np.interp(XX[0],cx,w)[None]; q=(YY-yc)/np.maximum(ww,1); c=.43-.17*q+.035*wd+.18*np.exp(-((q+.45)/.13)**2); c=c-.13*np.exp(-((XX-520)/5)**2); g=_obj(g,m,c,(10,20),.7,9)
    # ink stone
    P=[(300,300),(560,284),(574,640),(312,654)]; m=_poly(P); g=_obj(g,m,.105+.02*sm((560-XX)/260),(14,18),.7,10); m2=_poly([(326,424),(546,411),(552,618),(334,630)]); g=g*(1-m2)+m2*(.070+.05*sm((YY-420)/200)); m3=_poly([(326,322),(541,310),(545,396),(330,408)]); g=g*(1-m3)+m3*(.022+.16*np.exp(-(((XX-470)+(YY-350)*.6)/26)**2))
    # brush
    a=np.array([1310.,190.]);e=np.array([1424.,650.]); d=(e-a)/np.linalg.norm(e-a); n=np.array([-d[1],d[0]]); s_=(XX-a[0])*d[0]+(YY-a[1])*d[1]; r=(XX-a[0])*n[0]+(YY-a[1])*n[1]; L=np.linalg.norm(e-a); hw=11.5; m=sm((hw-np.abs(r))/1.5+.5)*(s_>0)*(s_<L); c=.42-.18*r/hw+.2*np.exp(-((r+4)/2.6)**2)-.10*(np.abs((s_/118)%1-.5)>.487); g=_obj(g,m,c,(12,17),.65,8); u_=(s_-L)/92; bw=15*np.sqrt(sm(1-u_))*(1+.35*np.sin(np.pi*sm(u_*1.1))); m=sm((bw-np.abs(r))/1.5+.5)*(u_>=0)*(u_<1); g=_obj(g,m,.07+.09*np.exp(-((r+5)/3)**2)*(1-u_)+.02*np.sin(r*2.2),(12,17),.6,7)
    # a block of wood, a figure half out of it
    m=_poly([(1560,470),(1760,458),(1776,742),(1570,752)]); c=.38+.05*wd-.10*sm((XX-1690)/80); g=_obj(g,m,c,(18,24),.75,12); F=figure(); sc=.52; f=cv2.warpAffine(F,np.array([[sc,0,1664-260*sc],[0,sc,650-846*sc]],np.float32),(W,H),flags=cv2.INTER_AREA); f=f*(1-sm((YY-560)/70)); sd=cv2.GaussianBlur(f,(0,0),7); sh=(cv2.warpAffine(sd,np.array([[1,0,5],[0,1,6]],np.float32),(W,H))-cv2.warpAffine(sd,np.array([[1,0,-5],[0,1,-6]],np.float32),(W,H))); fc=fbm(237,((9,14,1),(4,4,.5))); fc=(fc-fc.mean())/fc.std(); g=_obj(g,sm(f*1.0),.47-.42*sh*1.5+.03*fc,(16,20),.6,10)
    r=R(239)
    for i in range(26):           # shavings
        x,y=r.normal(1500,60),r.normal(792,26); an=r.uniform(0,3.1); l=r.uniform(7,17); m=np.zeros((H,W),np.uint8); cv2.ellipse(m,(int(x*8),int(y*8)),(int(l*8),int(l*3.2)),np.degrees(an),0,250,255,3,cv2.LINE_AA,3); g=_obj(g,f1(m),.58,(3,4),.4,2)
    return (g*.92,)
def s_moon(u,S):                  # the cold stream carries the moon
    p=S['p']; hz=300.; Z=240/np.maximum(hY-hz,4); N=nz('mst',81,((44,6,1),(18,2.6,.65),(7,1.2,.35))); a=nat(N,(hX-960)*Z*.95+u*46,Z*420+3*np.sin(hX/170)); b=nat(N,(hX-960)*Z*.70+u*30+700,Z*300+900); r=(a+b)*.5; cx=1010.; cy=655.; am=sm((hY-hz)/520); X=(hX-cx+r*8*am)/1.; Y=(hY-cy+r*11*am)/.62; q=np.hypot(X,Y); g=.050+.028*r*np.exp(-Z*.5)+.05*np.exp(-q/420); br=sm((104-q)/9+.5); tx=.86+.07*np.sin(X/31+1)*np.sin(Y/27); g=g+br*tx*.86*(1-.35*sm(r*.9-.5)); gli=np.exp(-((hX-cx)/(70+.30*np.abs(hY-cy)))**2)*(hY>hz)*sm(r*1.3-.75)*.42*np.exp(-np.abs(hY-cy)/330); g=g+gli+.10*np.exp(-np.maximum(q-104,0)/52)*(1-br)
    bk=sm((hz+12*np.sin(hX/210)+7*np.sin(hX/67+1)-hY)/6+.5); rd=nz('rds',83,((3.,60,1),(1.4,24,.5))); g=g*(1-bk)+bk*(.018+.012*sm(nat(rd,hX,hY+3*np.sin(u*.6))))
    st=memo('v10st',lambda:[(170,905,150,46),(1660,860,190,60),(1420,1010,120,34),(420,1040,210,50)])
    for x,y,a_,b_ in st: e=el(hX-x,hY-y,a_,b_); w=sm((1-e)*b_/2+.5); g=g+.10*np.exp(-((e-1.05-.03*np.sin(u*2+hX/40))/.05)**2)*(hY>y); g=g*(1-w)+w*(.018+.07*sm(-(hY-y)/b_)*sm((cx-x)/abs(cx-x)*(hX-x)/a_*.5+.6))
    return UP(sm(g).astype(np.float32))
def s_ground(u,S):                # dark ground, almost no light, no ornament
    t=memo('v10gr',lambda:_gr()); D=S['D']; g=t*(.055+.20*np.exp(-np.hypot((hX-960-60*np.sin(u*.06))/560,(hY-700)/230)**2)*(1-.55*ease((u-D*.35)/(D*.6))*S['p'].get('down',0))); return UP(sm(g).astype(np.float32))
def _gr():
    hz=250.; Z=260/np.maximum(hY-hz,3); N=nz('grd',91,((30,30,1),(9,9,.8),(3,3,.6),(1.4,1.4,.45))); a=nat(N,(hX-960)*Z*.9+300,Z*430); b=nat(N,(hX-960)*Z*.9+302.5,Z*430-2.5); f=np.exp(-Z*.55); return sm(.55+(.75*(a-b)*2.0+.16*a)*f)*sm((hY-hz)/260)
def s_two10(u,S):                 # the same person twice; slowly they turn into one
    D=S['D']; k=ease((u-S['p'].get('t',.35)*D)/(D*.5)); g=.50+.16*np.exp(-np.hypot((hX-960)/620,(hY-430)/420)**2)+.05*cv2.resize(fog(241,u*7),(W//2,H//2)); fl=sm((hY-880)/3+.5); g=g*(1-fl)+fl*(.34+.14*np.exp(-np.hypot((hX-960)/520,(hY-930)/90)**2)); d=300*(1-k)
    a=fig(.98,960-d,985,u,0); b=fig(.98,960+d,985,u,2.2); 
    for x in(960-d,960+d): g=g*(1-.30*np.exp(-((hX-x)/110)**2-((hY-985)/17)**2))
    g=g*(1-a*.80); g=g*(1-b*(.80-.0*k)) if k<.999 else g*(1-b*0); g=np.where((a>0)&(b>0),np.maximum(g,.055),g); return UP(sm(g).astype(np.float32))
def s_turncup(u,S):               # from above: the handle is turned to the side of the guest
    t=memo('v10tc',lambda:_tab()); D=S['D']; tt=capt(S,S['p'].get('on','turns the handle'),D*.45); k=ease((u-tt+.4)/2.4); g=t*(.72+.42*np.exp(-np.hypot((hX-640)/900,(hY-300)/620)**2)); cx,cy=960.,520.; X=hX-cx;Y=hY-cy; r=np.hypot(X,Y); an=np.arctan2(Y,X); th=np.radians(205-245*k) if S['p'].get('turn',1) else np.radians(-40)
    sa=sm((1.02-np.hypot((X-30)/300,(Y-38)/300))*6); g=g*(1-.5*sa); sr=sm((276-r)/2+.5); sc=.60+.10*sm(-(X+Y)/420)+.06*np.exp(-((r-268)/5)**2)-.07*np.exp(-((r-172)/7)**2)+.03*np.exp(-((r-180)/5)**2); g=g*(1-sr)+sr*sc; sb=sm(1.1-np.hypot((X-20)/170,(Y-26)/170))*3; g=g*(1-.45*sm(sb)*sr)
    hx,hy=np.cos(th),np.sin(th); s_=X*hx+Y*hy; n=-X*hy+Y*hx; hm=sm((15-np.abs(n))/2+.5)*(s_>120)*sm((222-s_)/3+.5); hm=np.maximum(hm,sm((17-np.hypot(s_-212,n))/2+.5)); hs=cv2.GaussianBlur(np.roll(np.roll(hm,9,1),12,0).astype(np.float32),(0,0),5); g=g*(1-.4*hs*sm((r-150)/6)); g=g*(1-hm)+hm*(.68-.12*n/15*np.sign(hx+1e-6))
    cr=sm((148-r)/2+.5); g=g*(1-cr)+cr*(.72+.10*np.cos(an+2.4)); ir=sm((135-r)/2+.5); lq=sm((124-r)/3+.5); wl=.34-.20*np.cos(an+2.4); g=g*(1-ir)+ir*wl; tea=.115+.05*sm(-(X+Y)/200)+.62*winlight((X+34-3*np.sin(u*.9))/40,(Y+42)/48)*.9; g=g*(1-lq)+lq*tea; return UP(sm(g).astype(np.float32))
def _tab():
    wd=nat(nz('tab',93,((150,2.4,1),(60,1.1,.6),(22,30,.4))),hX,hY); g=.33+.035*wd
    for y in(170,470,790): g=g*(1-.5*np.exp(-((hY-y)/2)**2))
    return g
def leaf(g,x,y,s,a,c=.62,sh=.5):
    R_=int(s*1.7)+4; x0,x1,y0,y1=max(0,int(x)-R_),min(W,int(x)+R_),max(0,int(y)-R_),min(H,int(y)+R_)
    if x1-x0<4 or y1-y0<4: return
    X=XX[y0:y1,x0:x1]-x; Y=YY[y0:y1,x0:x1]-y
    def m(X,Y): p=(X*np.cos(a)+Y*np.sin(a))/s; q=(-X*np.sin(a)+Y*np.cos(a))/s; w=.43*np.sqrt(np.clip(1-p*p,0,1))*(1-.35*p); return sm((w-np.abs(q))*s/1.5+.5)*(np.abs(p)<1),p,q
    s0,_,_=m(X-s*.16,Y-s*.13); g[y0:y1,x0:x1]*=1-sh*s0*.8; mm,p,q=m(X,Y); cc=c*(1-.25*np.exp(-(q/.03)**2)+.12*np.sign(q)-.10*np.abs(np.sin((p+np.abs(q)*.7)*17))**8); g[y0:y1,x0:x1]=g[y0:y1,x0:x1]*(1-mm)+mm*cc
LV=((430,330,46,.4),(1210,250,42,2.2),(820,560,52,1.1),(1500,610,46,-.6),(1130,830,50,2.8))
def s_yard(u,S):                  # a swept yard, and five new leaves
    D=S['D']; g=memo('v10yd',lambda:_yard()).copy(); T=S['p'].get('t'); r=R(243); T=[capt(S,'five new leaves',D*.6)-6.+i*1.35 for i in range(5)] if T is None else [T+i*1.6 for i in range(5)]
    for (x,y,s,a),t in zip(LV,T):
        k=(u-t)/2.9
        if k<=0: continue
        e=min(k,1.); q=(1-e); xx=x+260*q*np.sin(3.6*e+x)*1.0+180*q; yy=y-(y+140)*q**1.15; an=a+q*3.4*np.sin(5*e+y); leaf(g,xx,yy,s*(1+.75*q),an,.30+.06*np.sin(x),.55*(1-q)+.05)
    z=1.05-.04*u/D; M=np.array([[z,0,960*(1-z)],[0,z,540*(1-z)]],np.float32); return sm(cv2.warpAffine(g.astype(np.float32),M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*(.86+.22*np.exp(-np.hypot((XX-700)/900,(YY-380)/620)**2)))
def _yard():
    n=fbm(245,((1.6,1.6,1),(5,5,.6),(90,60,.8))); n=(n-n.mean())/n.std(); g=.56+.035*n
    for i in range(9):            # arcs of a broom
        cx=-60+i*265; cy=1330-(i%2)*70; r=np.hypot(XX-cx,(YY-cy)*1.02); l=np.sin(r/4.1+2*fbm(246,((60,60,1),)))*.5+np.sin(r/2.3+i)*.3; a=np.arctan2(YY-cy,XX-cx); w=np.exp(-((a+1.75-.05*i*0)/.55)**2)*sm((r-300)/120)*sm((1420-r)/200); g=g*(1-.8*w)+w*.8*(.52+.085*l+.03*n)
    return g
def s_copies(u,S):                # a page is copied, and the copy is copied
    D=S['D']; q=memo('v8wr',lambda:_columns(4)); g=.115+.03*(1-np.hypot((hX-960)/1300,(hY-540)/800)); K=(u-1.)/(D-3.)*5; out=S['p'].get('gone',1)
    for i in range(5):
        a=ease((K-i)/.8) if i else 1.
        if a<=0: continue
        x0=150+i*330.; w=300.; y0=250.+(1-a)*60; h=520.; X=(hX-x0)/w; Y=(hY-y0)/h; m=box(x0,x0+w,y0,y0+h)*a; sh=box(x0+8,x0+w+10,y0+10,y0+h+12,14)*a; g=g*(1-.5*sh); go=(1-ease((K-1.1)/1.2)*.93*out) if i==0 else 1.; r=R(251+i); wx=.010*i*np.sin(Y*9+i*2); wy=.012*i*np.sin(X*7+i); wr=ease((K-i-.35)/.75) if i else 1; ink_=cv2.remap(q,((.44+.56*np.clip(X+wx,0,1))*1120).astype(np.float32),((Y+wy)*636).astype(np.float32),cv2.INTER_AREA); ink_=cv2.GaussianBlur(ink_,(0,0),.5+.12*i)*(sm((wr*1.3-(1-X)*1.0)*6) if i else 1.); pg=(.60-.03*i*0+.05*(1-Y))*(1-.80*ink_); g=g*(1-m*go)+m*go*pg; 
        if i==0 and go<1: ed=np.maximum(box(x0-1,x0+w+1,y0-1,y0+h+1)-box(x0+1,x0+w-1,y0+1,y0+h-1),0); g=g+ed*(1-go)*.10
    return UP(sm(g).astype(np.float32))
TEN=(('mountain',dict(light=.6,pan=1,seed=81),'began with a man',8.),('stroke',dict(rate=.4),'same line',9.),('aperture',dict(k='rainB'),'Then the eye',6.),('light',dict(d=(1,1)),'one lamp',8.),('field',dict(n=(1,2),cord=1),'Earth',9.),('water',dict(env='moon',swell='soft',drops=[1.5,6.0]),'Water',1.),('flame',dict(m='steady'),'Fire',5.),('curtain',{},'Wind',3.),('bowl',{},'the void',4.))
def s_ten(u,S):                   # one picture from every film before this one
    T=[capt(S,w,i*4.)-(.9 if i else 9) for i,(k,p,w,o) in enumerate(TEN)]; j=max(i for i,t in enumerate(T) if u>=t or i==0); f=lambda i:TONEOF(i,u-max(T[i],0)); a=ease((u-T[j])/1.2) if j else 1; return f(j) if a>=1 else f(j)*a+f(j-1)*(1-a)
def TONEOF(i,v): k,p,w,o=TEN[i]; return np.asarray(SC[k](v+o,dict(p=p,D=30.,cap=[(2.,4.,'x'),(6.,9.,'x'),(12.,14.,'x')],i=0,t0=0,kind=k)),np.float32)
def s_hill(u,S):                  # the hill of the first film in clear morning light; a faint path from top to bottom
    p=S['p']; D=S['D']; a,b=p.get('k',(0,0)); k=a+(b-a)*ease((u-1.5)/(D*.7)); T=memo('grass',lambda:_grass()); fold=lambda v:(2047-np.abs(np.mod(v,4094)-2047)).astype(np.float32); top=lambda x:300+210*((x-900)/1100)**2+9*np.sin(x/83)+5*np.sin(x/31+1); t_=top(hX); dy=hY-t_; Z=1/(.10+np.maximum(dy,0)/560); gx=fold((hX-960)*Z*1.05+900+3*np.sin(u*.9+hX/200)); gy=fold(Z*560+hX*.12); lod=np.clip((Z-1.6)/3.4,0,1); t=cv2.remap(T[0],gx,gy,cv2.INTER_LINEAR)*(1-lod)+cv2.remap(T[1],gx,gy,cv2.INTER_LINEAR)*lod; sun=np.exp(-np.hypot((hX-1500)/900,(hY-240)/420)**2); g=(.17+.30*t)*(.80+.55*sun)*(1-.10*np.exp(-dy/60)); v=sm(dy/(1000-300)); px=905+150*np.sin(v*4.4+.3)*(.25+v)+90*v; w=7+74*v**1.25; pm=np.exp(-((hX-px)/w)**2)*(dy>0); g=g+k*pm*(.20*(.6+.8*t)+.05)
    sky=.70+.16*sun-.16*(1-hY/560)*(1-sun)+.05*(cv2.resize(fog(255,u*8),(W//2,H//2))-.5); m=sm(dy/2+.5); g=sky*(1-m)+g*m
    if p.get('who'):               # somebody walks down
        s=sm((u-.5)/(D+1.)); q=p['who'][0]+(p['who'][1]-p['who'][0])*s; y=top(905)+700*q; x=905+150*np.sin(q*4.4+.3)*(.25+q)+90*q; z=(.10+q*700/560)*.40; f=fig(z,x+z*7*np.sin(u*4.4),y+z*5*abs(np.sin(u*4.4)),u,0,.6); g=g*(1-.4*np.exp(-((hX-x-20*z)/(150*z))**2-((hY-y)/(20*z+1))**2)); g=g*(1-f)+f*.05
    return UP(sm(g).astype(np.float32))
V.SC.update(shop=s_shop,things=s_things,moon=s_moon,ground=s_ground,two10=s_two10,turncup=s_turncup,yard=s_yard,copies=s_copies,ten=s_ten,hill=s_hill)
V.TONE.update(shop='wood',things='wood',turncup='wood',yard='wood',copies='wood',hill='cool')
SC,TONE=V.SC,V.TONE
