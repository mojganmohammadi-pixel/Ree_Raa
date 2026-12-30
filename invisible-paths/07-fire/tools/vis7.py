# New pictures for episode 7: flame, place, meet, cloth, house7, push, weave, boat, embers.
import sys; sys.path.insert(0,'/tmp/w/ep5')
import vis5 as V5
from vis5 import *
capt=lambda S,w,d=2.: next((a+(b-a)*x.index(w)/len(x) for a,b,x in S['cap'] if w in x),d)      # the moment inside the sentence
hX,hY=np.meshgrid(np.arange(W//2,dtype=np.float32)*2+.5,np.arange(H//2,dtype=np.float32)*2+.5)
def wblur(x,a,b): p=int(3*max(a,b))+2; return cv2.GaussianBlur(np.pad(x,p,mode='wrap'),(0,0),sigmaX=a,sigmaY=b)[p:-p,p:-p]
def nz(key,seed,sc):              # noise that tiles
    def f():
        o=0
        for i,(a,b,w) in enumerate(sc): z=wblur(R(seed+i).normal(size=(H//2,W//2)).astype(np.float32),a,b); o=o+w*z/z.std()
        return (o-o.mean())/o.std()
    return memo(('v7',key),f)
def nat(t,x,y): return cv2.remap(t,np.mod(x,W//2-1).astype(np.float32),np.mod(y,H//2-1).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def flame(u,x0,y0,s,wild=0.):          # one flame, half size; s = height in pixels
    v=(y0-hY)/s; r=nz('fl',11,((16,30,1),(7,14,.5))); up=np.clip(v,0,1.4)
    d=(nat(r,hX*.5*260/s+40,hY*.5*260/s+u*150)*.050+.030*np.sin(u*1.9-v*3)+.018*np.sin(u*4.3-v*6))*up**1.2*(1+1.6*wild)*s
    top=1+.05*np.sin(u*3.1)+.035*np.sin(u*7.7)+wild*.16*np.sin(u*5.3); q=np.clip(v/top,0,1); w=.21*s*(np.sin(np.pi*q**.62)**.9*(1-.25*q)+.02)*(v>0)*(v<top)
    X=np.abs(hX-x0-d); body=np.clip((w-X)/(3+.045*s)+.5,0,1)*(v>-.02)*(v<top); core=np.exp(-(X/(w*.62+1))**2)*body
    lum=body*(.42+.50*core)*(1-.35*np.clip((q-.7)/.3,0,1)); blue=np.exp(-(((hX-x0)/(.10*s))**2+((hY-y0+.05*s)/(.055*s))**2)); lum=lum*(1-.55*blue)
    fl=1+.05*np.sin(u*7.3)+.04*np.sin(u*3.1+1)+.10*wild*np.sin(u*11); Rr=np.hypot(hX-x0,(hY-y0+.45*s)); glow=(.20*np.exp(-Rr/(.38*s))+.060*np.exp(-Rr/(1.9*s)))*fl; return lum,glow,fl
def s_flame(u,S):
    p=S['p']; m=p['m']; D=S['D']; x0=960.; wall=nz('wl',21,((60,40,1),(9,9,.35),(1.6,1.6,.22)))
    if m=='match':
        t0=capt(S,'one short movement',9.)+1.0; k=ease((u-t0)/.55); s=60+250*k+70*np.exp(-((u-t0-.45)/.25)**2); y0=600.; g=.012+0*hX
        dim=.05+.03*ease(u/3); st=np.clip((5.5-np.abs(hX-x0+(hY-y0)*.10))/2+.5,0,1)*(hY>y0)*(hY<y0+330); hd=np.clip((1-np.hypot((hX-x0)/11,(hY-y0-4)/19))*8+.5,0,1); burn=ease((u-t0-1)/12)
        lit=np.exp(-(hY-y0)/190)*.62; g=g+st*(dim*np.exp(-((hY-y0-60)/210)**2)*(1-k)+k*lit*(1-.75*np.clip((y0+20+95*burn-hY)/50,0,1))); g=np.maximum(g,hd*(.10*(1-k)*ease(u/3)+.02*k)+0*g)
        if k>0:
            y1=y0+14; L,G,f=flame(u,x0,y1,s); G2=np.exp(-np.hypot(hX-x0,(hY-y1+80)*1.1)/420)*.05*k*(1+.16*wall)*f; g=np.maximum(g,0)+G*k*.8+G2; g=g*(1-np.clip(L*1.2,0,1))+L*k
            r=R(5); 
            for i in range(26):
                a=r.uniform(-2.9,-.2); sp=r.uniform(150,520); dt=u-t0-r.uniform(0,.25); l=r.uniform(.3,.8)
                if 0<dt<l: px=x0+np.cos(a)*sp*dt; py=y0+np.sin(a)*sp*dt+420*dt*dt; g+=.9*(1-dt/l)*np.exp(-((hX-px)**2+(hY-py)**2)/7)
        return UP(np.clip(g,0,1).astype(np.float32))
    wild=1. if m=='wild' else 0.; s={'steady':330.,'low':210.,'wild':520.}[m]; y0={'steady':690.,'low':720.,'wild':900.}[m]
    if p.get('title'): y0,s=905.,190.
    if m=='steady': s*=1-.10*u/D
    if m=='wild': s*=.8+.35*ease(u/(D*.7))
    L,G,f=flame(u,x0,y0,s,wild); g=.008+G+.035*f*np.exp(-np.hypot((hX-x0)/900,(hY-y0+200)/600)**1.5)*(1+.18*wall)
    if wild:
        for j,(dx,q,sh) in enumerate(((-150,.62,3.1),(140,.7,7.7),(-60,.86,5.2),(70,.8,1.2))): a,b,_=flame(u*1.07+sh,x0+dx,y0+10,s*q,1.); L=1-(1-L)*(1-a*.8); g+=b*.35
        g=g*(1-np.clip((hY-y0)/12+.5,0,1)*.85)
    else:         # a small clay lamp
        cy=y0+34; bowl=np.clip((1-np.hypot((hX-x0)/170,(hY-cy)/46))*30+.5,0,1)*(hY>cy-6); bowl=np.maximum(bowl,np.clip((1-np.hypot((hX-x0)/170,(hY-cy+6)/15))*20+.5,0,1)); sh=.05+.34*np.exp(-np.hypot((hX-x0)/110,(hY-cy+12)/16)); tb=np.clip((hY-cy-40)/3+.5,0,1); g=g*(1-tb)+tb*(.008+.085*f*np.exp(-np.hypot((hX-x0)/520,(hY-cy-40)/120))*(1+.2*wall))*(1-.75*np.exp(-np.hypot((hX-x0)/170,(hY-cy-46)/22)**2)); g=g*(1-bowl)+bowl*sh; wk=np.clip((3.2-np.abs(hX-x0))/1.5,0,1)*(hY>y0-6)*(hY<y0+26); g=g*(1-wk)+.02*wk
    g=g*(1-np.clip(L*1.25,0,1))+L; return UP(np.clip(g,0,1).astype(np.float32))
def s_place(u,S):                 # two people, one light: first in the eyes of one, then beside both
    a,b=S['p']['k']; D=S['D']; k=a+(b-a)*ease((u-.8)/(D*.75)); F=memo('v7fg',lambda:cv2.resize(figure(),(W//2,H//2),interpolation=cv2.INTER_AREA)); sun=(1330-370*k,560-330*k); r0=74-10*k; fl=1+.02*np.sin(u*1.3)
    q=np.hypot(hX-sun[0],hY-sun[1]); g=.055+.10*np.clip(1-(hY-150)/900,0,1)+(.30*np.exp(-q/330)+(.42-.16*k)*np.exp(-q/110))*fl; g=g*(.92+.16*cv2.resize(fog(121,u*8),(W//2,H//2))); disc=np.clip((r0-q)/3+.5,0,1); g=g*(1-disc)+.93*disc
    gr=np.clip((hY-905)/3+.5,0,1); g=g*(1-gr)+gr*(.03+.16*np.exp(-((hX-sun[0])/420)**2)*np.exp(-(hY-905)/130))
    for i,x in enumerate((640,1280)):      # rim light grows on the side of the light
        sc=.86; M=np.array([[sc,.012*np.sin(u*.4+i*2),x-260*sc*1],[0,sc,930-846*sc]],np.float32); m=cv2.warpAffine(figure(),M,(W,H),flags=cv2.INTER_LINEAR); m=cv2.resize(soft(m,1.6),(W//2,H//2),interpolation=cv2.INTER_AREA); dx=np.sign(sun[0]-x); rim=np.clip(m-np.roll(np.roll(m,int(-dx*3),1),3,0),0,1)*np.exp(-np.maximum(0,hY-430)/420); g=g*(1-m*.97)+rim*(.18+.75*k)*.9
    if k<.5: g=g+(1-2*k)*.16*np.exp(-np.abs(hY-sun[1])/9)*np.exp(-np.abs(hX-sun[0])/500)      # glare
    return UP(np.clip(g,0,1).astype(np.float32))
def meet_x(u,S):
    m=S['p']['m']; D=S['D']; z=min(1,max(0,(u-1.4)/(D-3.2))); e=lambda x:ease(x)
    f={0:(e(z*1.3)*.80,.10*e((z-.3)*2)),1:(.10*np.sin(z*3)*z,e(z*1.15)*.78),2:(.44*e(z*1.1),.44*e(z*1.1)),3:(.5*e((z-.12)*5)*(1-e((z-.32)*7)),0)}[m]
    if m==3: f=(.42*e((z-.08)*5)*(1-e((z-.30)*7))+.36*e((z-.70)*4.2),.42*e((z-.36)*5)*(1-e((z-.58)*7))+.36*e((z-.70)*4.2))
    return 420+1080*f[0],1500-1080*f[1]
def s_meet(u,S):                  # two lights in the dark
    g=.022+.03*cv2.resize(fog(131,u*6),(W//2,H//2)); hz=640; y=560.
    for i in range(14):
        t=u-i*.09
        for j,x in enumerate(meet_x(max(0,t),S)):
            a=(.72 if i==0 else .10*(1-i/14)); yy=y+7*np.sin(t*.9+j*2.1); q=np.hypot(hX-x,hY-yy); g=g+(a*np.exp(-(q/8)**2)*1.4 if i else 1.3*np.exp(-(q/12)**2)+.34*np.exp(-q/30)+.13*np.exp(-q/190))
            if i==0: d=np.maximum(hY-hz,.1); g=g+(hY>hz)*.42*np.exp(-((hX-x-9*np.sin(hY*.09+u*1.6+j)*np.clip(d/90,0,1))/(11+d*.07))**2)*np.exp(-d/190)*(.65+.35*np.sin(hY*.23-u*2.1+j))
    x=meet_x(u,S); near=np.exp(-(abs(x[1]-x[0])/170)**2); g=g+.18*near*np.exp(-np.hypot(hX-(x[0]+x[1])/2,hY-y)/320); return UP(np.clip(g,0,1).astype(np.float32))
def rise(u,S):                    # what wants to rise, and how early it is stopped
    m=S['p']['m']; D=S['D']
    if m==0: t=capt(S,'lift his head',7.); a=ease((u-t+.6)/2.6); return .30*a*(1-ease((u-t-2.6)/1.6)),ease((u-t-2.0)/1.2)*(1-ease((u-t-6)/3))
    if m==1: tt=[capt(S,'first letter',3.),capt(S,'at the s',6.),capt(S,'at the j',9.)]; h=0.; pr=0.; [None for _ in ()]
    if m==1:
        for t,z in zip(tt,(.42,.24,.12)): w=u-t; h+=z*ease((w+1.2)/1.2)*(1-ease(w/.55)); pr+=ease((w+.25)/.4)*(1-ease((w-1.0)/1.2))
        return h,min(1,pr)
    if m==2: t=capt(S,'Something rises',5.); e=capt(S,'three people',D-6); return .10*ease((u-t)/3)+.55*ease((u-t-3)/(e-t)),0.
    return .50-.10*ease(u/6)+.02*np.sin(u*1.1),0.
def s_cloth(u,S):                 # a pillow, something in it that wants to rise, and a stone that holds it down
    h,pr=rise(u,S)
    if S['p']['m']==3: h,pr=.16+.05*np.sin(u*1.2),1.
    x=(hX[0]-960)/470; ins=np.clip(1-np.abs(x)**3.4,0,1); q=np.exp(-(x/.36)**2); br=1+.012*np.sin(u*1.1); top=720-150*br*ins**.55-h*330*np.exp(-(x/.30)**2)*(1+.03*np.sin(u*2.3))+pr*58*(1-h)*np.exp(-(x/.24)**4); bot=722+62*ins**.6; yy=hY; Y=(yy-top[None])/np.maximum(8,(bot-top)[None]); m=np.clip((yy-top[None])/2+.5,0,1)*np.clip((bot[None]-yy)/2+.5,0,1)*(np.abs(x)[None]<1.0)
    sl=np.gradient(cv2.GaussianBlur(top.astype(np.float32)[None],(0,0),9)[0],2.); r=nz('pf',33,((46,7,1),(20,4,.35))); fold=nat(r,hX*.42+60*np.sin(hY*.01),(hY-top[None])*.42+30)*np.clip(Y*(1-Y)*4,0,1); g0=nz('wl',21,((60,40,1),(9,9,.35),(1.6,1.6,.22)))
    bg=.075+.10*np.exp(-np.hypot((hX-520)/760,(hY-320)/520)**2)+.006*g0; tb=np.clip((hY-772)/3+.5,0,1); bg=bg*(1-tb)+tb*(.055+.05*np.exp(-np.hypot((hX-760)/900,(hY-780)/160)))*(1-.62*np.exp(-np.hypot((hX-1000)/520,(hY-786)/30)**2))
    pil=(.74-.52*np.clip(Y,0,1)**1.25-.20*np.clip(sl,-1,1.6)[None]*(1-.6*Y)+.030*fold)*(.80+.20*np.exp(-((hX-760)/420)**2)); 
    d=q[None]*(pr*np.exp(-np.maximum(0,yy-top[None])/46))*np.exp(-((x[None])/.27)**4); pil=pil*(1-.62*d); g=bg*(1-m)+np.clip(pil,.05,.95)*m
    if pr>0.001:
        yc=top[W//4]-60-330*(1-pr)*1.0; a=np.clip(pr*3,0,1); X=(hX-960)/138; Z=(hY-yc)/74; rr=(np.abs(X)**2.3+np.abs(Z)**2.3)**(1/2.3); sm_=np.clip((1-rr)*42+.5,0,1); nzv=np.sqrt(np.clip(1-rr**2,0,1)); lt=np.clip(-.45*X-.62*Z+.55*nzv,0,1.2); st=.035+.30*lt+.022*STX()[::2,::2]*nzv; g=g*(1-sm_*a)+st*sm_*a
    return UP(np.clip(g,0,1).astype(np.float32))
def s_house7(u,S):                # the house of the thief: from far away, then nearer; the lights around it, then only one
    a,b=S['p']['k']; k=a+(b-a)*ease(u/S['D']); g=cv2.resize(s_mountain(u*.5,dict(p=dict(light=.10+.05*k,pan=0,seed=8),D=S['D'],cap=[])),(W//2,H//2)); z=.75+.75*k; cx,cy=1000.,760.; m=np.zeros((H//2,W//2),np.uint8); P=lambda *q:[((cx+x*z)/2,(cy+y*z)/2) for x,y in q]
    gnd=np.clip((hY-cy-10-12*np.sin(hX*.004))/3+.5,0,1); g=g*(1-gnd)+.018*gnd; poly(m,P((-170,14),(-170,-110),(-215,-110),(-120,-205),(150,-205),(245,-110),(200,-110),(200,14))); g=g*(1-f1(m))+.010*f1(m)
    w=np.zeros((H//2,W//2),np.uint8); poly(w,P((40,-86),(110,-86),(110,-38),(40,-38))); bar=np.zeros_like(w); poly(bar,P((73,-88),(77,-88),(77,-36),(73,-36))); li=(.10+.75*k)*(1+.04*np.sin(u*5)); g=g+f1(w)*(1-f1(bar))*li+li*.20*np.exp(-np.hypot(hX-cx-75*z,hY-cy+62*z)/(90*z))
    r=R(9)
    for i in range(13):           # torches of the others
        an=r.uniform(0,6.3); x=cx+(np.cos(an)*r.uniform(330,860)+u*3*np.sin(i))*z**.6; y=cy+(40+r.uniform(0,170))*z**.6+3*np.sin(u*1.7+i); al=(1-ease((k-.35)/.5))*(1+.2*np.sin(u*(6+i%5)+i))
        if al>.01: q=np.hypot(hX-x,hY-y); g=g+al*(.85*np.exp(-(q/5)**2)+.12*np.exp(-q/30))
    return UP(np.clip(g,0,1).astype(np.float32))
def s_push(u,S):                  # two heavy planes that push against each other
    p=S['p']; D=S['D']; go=p.get('go'); t=capt(S,'let go',5.) if go else 1e9; o=ease((u-t)/3.2); j=(3.2*np.sin(u*9.1)*np.sin(u*2.3)+1.6*np.sin(u*17))*(1-o); x=960+j+26*np.sin(u*.41)*(1-o); w=2.5+1.5*np.sin(u*3.3)*(1-o)+300*o; tex=STX()[::2,::2]; l=np.clip((x-w/2-hX)/1.6+.5,0,1); rr=np.clip((hX-x-w/2)/1.6+.5,0,1)
    st=np.exp(-np.abs(hX-x)/90)*(1-o); wr=np.sin(hX*.05+np.sin(hY*.013)*2+j*.4)*st; L=.24+.035*np.roll(tex,int(j/2),1)-.10*np.clip((960-hX)/960,0,1)+.05*wr; Q=.19+.035*np.roll(tex,200+int(-j/2),1)-.08*np.clip((hX-960)/960,0,1)-.05*wr; sky=np.clip(.55+.4*cv2.resize(fog(141,u*9),(W//2,H//2))-.2,0,1); g=l*L+rr*Q+(1-l)*(1-rr)*(sky*o+(1-o)*.92); g=g+(.18+.22*o)*np.exp(-np.maximum(0,np.abs(hX-x)-w/2)/(26+120*o))*(l+rr); return UP(np.clip(g,0,1).astype(np.float32))
def weave_k(u,S): t=capt(S,'suddenly become large',9.); return .12*min(1,u/max(1,t))+.88*ease((u-t+.4)/(9.5)),t
def s_weave(u,S):                 # a towel, very near; then the room in which it hangs
    k,t=weave_k(u,S); z=np.exp(np.log(26.)*(1-k)); cx,cy=960+0*k,540-30*k; X=(hX-cx)/z; Y=(hY-cy)/z; tw,th=165.,250.; ins=lambda e:np.clip((tw-np.abs(X))*z/2+.5,0,1)*np.clip((th-np.abs(Y-60))*z/2+.5,0,1)
    fold=np.sin(X*.075+.5*np.sin(X*.021+1)+.004*Y)*.5+.3*np.sin(X*.16+2); a=X*2*np.pi/3.6; b=Y*2*np.pi/3.6; vis=np.clip((z-1.6)/3,0,1); ov=np.sin(a/2)*np.sin(b/2)>0; th1=np.abs(np.sin(a/2))**.7; th2=np.abs(np.sin(b/2))**.7; tz=np.where(ov,th1*(.75+.25*np.sin(b*3+a)),th2*(.62+.25*np.sin(a*3-b))); fz=nat(nz('fz',41,((2,2,1),(6,6,.6))),X*9,Y*9); cl=(.52+.20*fold)*(1-vis*.75*(1-tz))+.05*fz*vis; stripe=np.exp(-((np.abs(Y-250)-0)/9)**2)+np.exp(-((Y-225)/4)**2); cl=cl*(1-.45*stripe)
    wall=.26+.05*nz('wl',21,((60,40,1),(9,9,.35),(1.6,1.6,.22)))*.5; lt=np.clip(1-((hX-300)*.6+(hY-200)*.8-500)/900,0,1); room=wall*(.35+.75*lt); fy=np.clip((hY-(cy+430*z)) /2+.5,0,1); room=room*(1-fy)+fy*(.07+.06*lt); 
    wx=np.clip((130-np.abs((hX-cx)/z+560))*z/2+.5,0,1)*np.clip((170-np.abs((hY-cy)/z+30))*z/2+.5,0,1); br=(np.abs((hX-cx)/z+560)<3)|(np.abs((hY-cy)/z+30)<3); room=np.maximum(room,wx*(.85-.65*br)); sh=np.clip((tw+10-np.abs(X-16))*z/14+.5,0,1)*np.clip((th+6-np.abs(Y-72))*z/14+.5,0,1); g=room*(1-.45*sh); i=ins(0); pg=np.exp(-np.hypot(X,(Y+196))/5)*.0; g=g*(1-i)+i*cl*(.45+.75*lt if k>.5 else .45+.75*(lt*k*2+.6*(1-k*2))); peg=np.clip((9-np.hypot(X,Y+198))*z/2+.5,0,1); g=g*(1-peg)+.10*peg
    return UP(np.clip(g,0,1).astype(np.float32))
def s_boat(u,S):                  # a dark sea and one small boat
    p=S['p']; D=S['D']; a,b=p['k']; k=a+(b-a)*u/D; hz=470.; dawn=ease(u/(D*.8)) if p.get('dawn') else 0.; wd=1. if p.get('wind') else .45; f=cv2.resize(fog(151,u*7),(W//2,H//2)); sky=(.10+.16*dawn+.05*k)+(.12+.30*dawn)*np.exp(-np.maximum(0,hz-hY)/170)*(.6+.6*np.exp(-((hX-1250)/620)**2)); sky=sky*(.72+.55*f)
    d=np.maximum(hY-hz,.6); Z=220/d; T=nz('se',51,((9,2.2,1),(4,1.1,.5),(26,5,.8))); s1=nat(T,(hX-960)*Z*.42+u*9+300,Z*260+u*13*wd); s2=nat(T,(hX-960)*Z*.95-u*11+90,Z*560+u*21*wd); w=(s1*.6+s2*.4)*np.clip(d/60,.10,1)*(.75+.6*wd); sea=(.045+.05*dawn)+.105*np.clip(w,-1,3)*(.55+.9*dawn)*np.exp(-d/900); glit=np.exp(-((hX-1250)/(110+d*.55))**2)*np.clip(w*1.5-.8,0,2)*(.18+.42*dawn)*np.exp(-d/420); sea=sea+glit+(.10+.25*dawn)*np.exp(-d/14); m=np.clip((hY-hz)/2+.5,0,1); g=sky*(1-m)+sea*m
    bx=560+700*k; by=hz+58+3.5*np.sin(u*1.15)*wd; rot=.045*np.sin(u*.9+.5)*wd; z=1.05; B=np.zeros((H//2,W//2),np.uint8); c_,s_=np.cos(rot),np.sin(rot); P=lambda *q:[((bx+(x*c_-y*s_)*z)/2,(by+(x*s_+y*c_)*z)/2) for x,y in q]
    poly(B,P((-52,-10),(-38,8),(34,8),(58,-15),(30,-9),(-20,-8))); poly(B,P((-1,-8),(1.6,-8),(1.6,-86),(-1,-86))); sl=np.zeros_like(B); fu=1 if p.get('wind') else .25; poly(sl,P((4,-84),(4,-18),(4+38*fu,-22),(4+30*fu,-50),(4+12*fu,-74))) if fu>.5 else None; poly(B,P((-26,-8),(-20,-8),(-19,-25),(-23,-30),(-27,-25)))
    g=g*(1-.95*f1(B)); g=g*(1-.8*f1(sl))+f1(sl)*(.24+.3*dawn); rf=np.exp(-((hX-bx)/48)**2)*np.exp(-np.maximum(0,hY-by-8)/26)*(hY>by+6); g=g*(1-.6*rf); q=np.hypot(hX-bx+34,hY-by+22); g=g+(1-dawn*.8)*(.9*np.exp(-(q/4)**2)+.16*np.exp(-q/26))+(1-dawn)*.18*np.exp(-((hX-bx+34)/7)**2)*np.exp(-np.maximum(0,hY-by)/40)*(hY>by+4)*np.clip(1+w,0,2)
    return UP(np.clip(g,0,1).astype(np.float32))
def coal():                       # pieces of coal: height, distance to the nearest gap, number
    r=R(61); w,h=W//2,H//2; pts=[]; 
    for y in range(-1,12):
        for x in range(-1,19): pts.append((x*56+28*(y%2)+r.uniform(-20,20),y*48+r.uniform(-17,17)))
    P=np.array(pts,np.float32); rq=r.uniform(size=len(P)); gx,gy=np.meshgrid(np.arange(w),np.arange(h)); n=nz('cd',71,((22,18,1),(7,6,.6),(2.5,2.5,.25))); gx=gx+n*7; gy=gy+np.roll(n,99,1)*7; d1=np.full((h,w),1e9,np.float32); d2=d1.copy(); idx=np.zeros((h,w),np.int32)
    for i,(a,b) in enumerate(P): d=np.hypot((gx-a)/(1.0+.5*rq[i]),(gy-b)*(1+.35*rq[-i])).astype(np.float32); c=d<d1; d2=np.where(c,d1,np.minimum(d2,d)); idx=np.where(c,i,idx); d1=np.where(c,d,d1)
    return (d2-d1),idx,R(62).uniform(size=len(P)),n
def s_embers(u,S):
    e,idx,rv,n=memo('v7co',coal); p=S['p']; D=S['D']; a,b=p['k']; heat=1-(a+(b-a)*ease((u-1)/(D*.62)) if not p.get('blow') else (a+(b-a)*ease((u-1.5)/(D*.45)))*(1-.72*ease((u-capt(S,'one breath',D-4))/1.6))); br=.5+.5*np.sin(u*1.05); ph=rv[idx]*6.3; m=np.exp(-np.hypot((hX-960)/640,(hY-600)/330)**2.6); loc=(.35+.65*rv[idx])*(.72+.28*np.sin(u*.8+ph)); gap=np.exp(-e/5.5); face=np.clip(1-e/46,0,1)
    glow=m*(gap*(.55+.45*br)*.75*np.clip(n*.5+.7,.1,1.2)+.50*loc*np.clip(n*.45+.45,0,1)*(.4+.6*br)*face**.5)*heat; gy,gx=np.gradient(cv2.GaussianBlur(np.minimum(e,26),(0,0),1.6)+n*1.6); body=np.clip(.030-.022*gx-.034*gy,0,.16)*(.35+.65*np.exp(-np.hypot((hX-960)/900,(hY-560)/520)**2)); ash=(1-heat)*np.clip(n*.35+.62,0,1)*np.exp(-np.hypot((hX-960)/800,(hY-600)/430)**2.6); g=body*(1-.6*ash)+ash*(.17+.05*np.clip(-gx-gy,-2,2)*.5)+glow*(1-.35*ash)
    G=cv2.GaussianBlur(cv2.resize(glow.astype(np.float32),(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),11); g=g+.35*cv2.resize(G,(W//2,H//2),interpolation=cv2.INTER_CUBIC)
    r=R(63)
    for i in range(9):            # a spark now and then
        t=(u+r.uniform(0,30))%r.uniform(9,17); x=r.uniform(600,1320)
        if t<2.6: X=x+26*np.sin(t*3+i)+9*t; Y=620-150*t; g=g+heat*.8*(1-t/2.6)*np.exp(-((hX-X)**2+(hY-Y)**2)/6)
    return UP(np.clip(g,0,1).astype(np.float32))
V.SC.update(flame=s_flame,place=s_place,meet=s_meet,cloth=s_cloth,house7=s_house7,push=s_push,weave=s_weave,boat=s_boat,embers=s_embers)
V.TONE.update(flame='coal',embers='coal',place='night',meet='night',house7='night',boat='cool')
SC,TONE=V.SC,V.TONE
