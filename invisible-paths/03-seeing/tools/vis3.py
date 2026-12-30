# New pictures for episode 3: rain on a window with a focus that moves, a line that holds the eye, near cup and far window, patches that become a mountain, the dark room behind the eyes, stairs, a cane on stones, a bench, a stream of pictures, a snail, and the gaze that opens.
import sys; sys.path.insert(0,'/tmp/w/ep2')
import vis2 as V2
from vis2 import *
def soft(a,s):                    # fast wide blur
    k=max(1,int(s/2.5)); q=cv2.resize(a,(a.shape[1]//k,a.shape[0]//k),interpolation=cv2.INTER_AREA) if k>1 else a; q=cv2.GaussianBlur(q,(0,0),s/k) if s>.3 else q; return cv2.resize(q,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_LINEAR) if k>1 else q
capt=lambda S,w,d=2.: next((a for a,b,x in S['cap'] if w in x),d)
def poly(m,P,v=255): cv2.fillPoly(m,[(np.asarray(P,np.float64)*8).astype(np.int32)],v,cv2.LINE_AA,3)
# ---- the street behind the glass
def street0():
    r=R(8); m=np.zeros((H,W),np.float32); m[:]=np.linspace(.66,.50,H)[:,None]; m+=.10*(fogtex(71)[:H,:W]-.5)
    x=-40
    for w,h,v in((330,560,.23),(250,470,.30),(360,620,.20),(290,430,.33),(400,540,.25),(420,600,.21)):
        y0=760-h; m[y0:760,max(0,x):x+w]=v; m[y0:y0+9,max(0,x):x+w]=v+.10
        nx=int(w/72); 
        for a in range(nx):
            for b in range(int((h-150)/118)):
                wx=int(x+(a+.5)*w/nx-17); wy=y0+48+b*118
                if wx>0: m[wy:wy+66,wx:wx+34]=(.10,.78,.12,.62,.09,.14)[r.integers(0,6)]; m[wy+31:wy+34,wx:wx+34]*=.6
        if x>0: m[640:760,x+w//2-26:x+w//2+26]=.08; m[655:735,x+24:x+w//2-46]=.70 if w>300 else .13
        x+=w
    m[760:]=np.linspace(.36,.20,H-760)[:,None]; m[760:812]+=.13; m[812:817]=.10
    q=soft(m[:760][::-1],14)[:H-817]; m[817:]=m[817:]*.62+.42*q[:,:]*np.linspace(1,.25,H-817)[:,None]      # wet road
    M=np.zeros((H,W),np.uint8); cv2.line(M,(420,800),(420,300),255,10,cv2.LINE_AA)
    def br(x,y,a,l,w,n):
        x2,y2=x+l*np.cos(a),y+l*np.sin(a); cv2.line(M,(int(x),int(y)),(int(x2),int(y2)),255,max(1,int(w)),cv2.LINE_AA)
        if n: [br(x2,y2,a+r.normal(0,.5),l*r.uniform(.66,.86),w*.68,n-1) for _ in range(3 if n>4 else 2)]
    br(1330,802,-1.55,170,24,7); cv2.line(M,(420,304),(470,292),255,8,cv2.LINE_AA); a=M.astype(np.float32)/255; m=m*(1-a)+.055*a; m+=.75*np.exp(-np.hypot(XX-478,YY-304)**2/14**2)+.20*np.exp(-np.hypot(XX-478,YY-304)/90); return np.clip(m,0,1)
def street(u):
    g=memo('street',street0).copy(); M=np.zeros((H,W),np.uint8); x=1500-46*u; b=5*abs(np.sin(u*2.6)); s=np.sin(u*2.6)*22       # somebody with a bag
    if x>-60:
        poly(M,[(x-17,640-b),(x+17,640-b),(x+27,730-b),(x+23,790),(x-23,790),(x-27,730-b)]); cv2.circle(M,(int(x*8),int((618-b)*8)),14*8,255,-1,cv2.LINE_AA,3); cv2.line(M,(int(x),786),(int(x-s),836),255,11,cv2.LINE_AA); cv2.line(M,(int(x),786),(int(x+s),836),255,11,cv2.LINE_AA); poly(M,[(x+20,735),(x+48,735),(x+52,780),(x+16,780)])
    for i,(t0,v,y) in enumerate(((3,250,905),(15,-210,960),(27,240,905),(39,-230,960),(51,250,905))):          # a car now and then
        cx=(-260+v*(u-t0)) if v>0 else (2180+v*(u-t0))
        if u>t0 and -300<cx<2220: poly(M,[(cx-190,y),(cx-186,y-48),(cx-110,y-60),(cx-66,y-104),(cx+62,y-104),(cx+112,y-58),(cx+186,y-44),(cx+192,y)]); [cv2.circle(M,(int(cx+q),y),30,255,-1,cv2.LINE_AA) for q in(-112,112)]; hx=cx+(188 if v>0 else -188); y0,y1=max(0,y-190),min(H,y+130); x0,x1=max(0,int(hx-260)),min(W,int(hx+260)); g[y0:y1,x0:x1]+=.8*np.exp(-np.hypot(XX[y0:y1,x0:x1]-hx,YY[y0:y1,x0:x1]-y+34)/26) if x1>x0 else 0
    a=M.astype(np.float32)/255; h=.055*a; return np.clip(g*(1-a)+h+.35*a*np.clip(g-.8,0,1),0,1)
BIG=(1190.,455.,74.)
def drops0(dry):
    r=R(12); mx=np.zeros((H,W),np.float32); my=mx.copy(); al=mx.copy(); sh=mx.copy(); L=[BIG]+([] if dry else [])
    n=150 if dry else 620; k=0
    while len(L)<n and k<20000:
        k+=1; rr=min(46,5+r.gamma(1.4,6.5)); x,y=r.uniform(0,W),r.uniform(0,H)
        if all((x-a)**2+(y-b)**2>(1.12*(rr+c))**2 for a,b,c in L): L.append((x,y,rr))
    for x,y,rr in L:
        R2=int(rr*1.5)+3; x0,x1,y0,y1=max(0,int(x)-R2),min(W,int(x)+R2),max(0,int(y)-R2),min(H,int(y)+R2); X=(XX[y0:y1,x0:x1]-x)/rr; Y=(YY[y0:y1,x0:x1]-y)/rr; th=np.arctan2(Y,X); ph=r.uniform(0,6); wob=1+(.06*np.sin(2*th+ph)+.04*np.sin(3*th+2*ph))*(rr<60); d=np.hypot(X,Y*(.93 if Y.size else 1))/wob
        a=np.clip((1-d)*rr/1.3+.5,0,1); p=a>0; b=np.clip(d,0,1); f=.62+.55*b**3; u_=X*f; v_=Y*f
        mx[y0:y1,x0:x1][p]=(960-u_*860)[p]; my[y0:y1,x0:x1][p]=(560-v_*470)[p]; al[y0:y1,x0:x1]=np.maximum(al[y0:y1,x0:x1],a)
        s=1.02-.62*b**5+.10*Y; hi=.85*np.exp(-((X+.38)**2+(Y+.44)**2)/.012)+.28*np.exp(-((X-.30)**2+(Y-.55)**2)/.05); sh[y0:y1,x0:x1][p]=(s+1j*hi)[p].real; hiM=memo(('hi',dry),lambda:np.zeros((H,W),np.float32)); hiM[y0:y1,x0:x1][p]=hi[p]
    return mx,my,al,sh,hiM
def s_glass(u,S):
    p=S['p']; D=S['D']; f0,f1=p['f']; t0=capt(S,p['on'],3)-3.2 if p.get('on') else 2.0 if f0==f1 else (S['cap'][0][0]+1.0); f=f0+(f1-f0)*ease((u-t0)/2.6); dry=p.get('dry',0); mx,my,al,sh,hi=memo(('dr',dry),lambda:drops0(dry)); st=street(u+{0:0,1:30}[1 if S['p'].get('title') or S['p'].get('end') else 0]+(12 if p.get('on') else 0)); z=1+.03*u/D
    if p.get('zoom'): z=1.03+5.2*ease((u-1.0)/(D*.62))
    cx,cy=BIG[0],BIG[1]; q=(z-1)/5.2; ox=cx+(960-cx)*min(1,q*1.0) if z>1.1 else cx; oy=cy+(520-cy)*min(1,q) if z>1.1 else cy; M=np.array([[1/z,0,cx-ox/z],[0,1/z,cy-oy/z]],np.float32); wa=lambda a,b=cv2.BORDER_REFLECT:cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=b)
    bl=(1-f)*20*(z**.5)+.01; bg=soft(cv2.warpAffine(st,np.array([[1/z**.3,0,960-960/z**.3],[0,1/z**.3,540-540/z**.3]],np.float32),(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP),bl) if bl>.4 else st
    a=wa(al); im=cv2.remap(st,wa(mx),wa(my),cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT); im=im*wa(sh)*1.12+wa(hi); pr=im*a
    if f>.02: b2=f*13; pr=soft(pr,b2); a=soft(a,b2)*(1-.55*f); pr=pr*(1-.55*f)
    g=bg*.80*(1-a)+pr; return np.clip(g*(1.0-.12*f),0,1)
# ---- a bright line that holds the eye; later the room around it
def s_blade(u,S):
    D=S['D']; t=capt(S,'shoulder',D*.6)-.4; o=ease((u-t)/6.0); F=figure(); k=u/D
    room=.10+.34*np.exp(-(((XX-900)/820)**2+((YY-430)/520)**2)); dr=np.clip((112-np.abs(XX-1560))/3+.5,0,1)*np.clip((YY-330)/3,0,1)*np.clip((860-YY)/3,0,1); room=room*(1-dr)+.72*dr; fl=np.clip((YY-860)/4,0,1); room=room*(1-fl)+fl*(.16+.10*np.exp(-((XX-1560+(YY-860)*.9)/150)**2)*3.4); gr=np.abs(((XX-960)/(YY-700.5)*3)%1-.5)<.02; room=room*(1-.35*fl*gr)
    def man(sc,x,y,bl,al,g): q=cv2.warpAffine(F,np.array([[sc,.01*np.sin(u*.8+x),x-260*sc],[0,sc,y-846*sc]],np.float32),(W,H)); return g*(1-al*soft(q,bl))
    room=man(.60,1560,868,2.5,.95,room); room=man(1.12,900,1010+3*np.sin(u*1.3),3.5,.93,room); g=room*(.05+.95*o)
    a=-1.02+.012*np.sin(u*.6); X=(XX-1000)*np.cos(a)+(YY-560)*np.sin(a); Y=-(XX-1000)*np.sin(a)+(YY-560)*np.cos(a)+(X/900)**2*30; w=np.clip((440-np.abs(X))/60,0,1); gl=.75+.25*np.exp(-((X-420*np.sin(u*.5))/120)**2)*1.6; l=np.exp(-(Y/3.4)**2)*w*gl; h=np.exp(-np.abs(Y)/26)*w**1.5*.30*gl; return np.clip(g*(1-.8*l)+l*(1-.25*o)+h*(1-.55*o),0,1)
# ---- one near thing that covers the room
def s_cup(u,S):
    p=S['p']; D=S['D']; e=p['a']+(p['b']-p['a'])*ease((u-1)/(D*.75)); 
    def bg():
        g=.13+.05*(fogtex(72)[:H,:W]); 
        for i in range(2):
            for j in range(3): x0,y0=1080+i*190,120+j*160; g[y0:y0+148,x0:x0+178]=.80-.06*j
        g=np.maximum(g,soft(g,80)*.95); t=np.clip((YY-770)/3,0,1); g=g*(1-t)+t*(.26+.30*np.exp(-((XX-1180+(YY-770)*.55)/(230+.3*(YY-770)))**2)); M=np.zeros((H,W),np.uint8); poly(M,[(420,470),(434,470),(430,770),(416,770)]); poly(M,[(620,470),(634,470),(640,770),(626,770)]); [poly(M,[(424,y),(630,y),(630,y+20),(424,y+20)]) for y in(480,545,610)]; a=M.astype(np.float32)/255; return g*(1-.8*a)+.03*a
    b=memo('cupbg',bg); lf=memo('lf',V.leaf) if hasattr(V,'leaf') else None; g=soft(b,34*(1-e)+.5); sc=5.2*(1-e)+1.0*e; cx=960-250*e; cy=560+(195)*e; bl=30*(1-e)**1.2+1.0
    def cup():
        m=np.zeros((400,520),np.uint8); poly(m,[(130,90),(350,90),(338,200),(306,268),(270,290),(210,290),(174,268),(142,200)]); cv2.ellipse(m,(352,165),(46,52),0,-80,95,255,14,cv2.LINE_AA); s=np.zeros((400,520),np.float32); yy,xx=np.mgrid[:400,:520].astype(np.float32); s=.10+.50*np.clip((xx-200)/170,0,1)**1.5; el=((xx-240)/110)**2+((yy-92)/17)**2; s=np.where(el<1,.045+.25*np.clip((xx-240)/110,0,1)*(el>.8),s); cv2.ellipse(m,(240,92),(110,17),0,0,360,255,-1,cv2.LINE_AA); return m.astype(np.float32)/255,s
    m,s=memo('cup',cup); M=np.array([[sc,0,cx-240*sc],[0,sc,cy-190*sc]],np.float32); a=cv2.warpAffine(m,M,(W,H)); q=cv2.warpAffine(s,M,(W,H),borderMode=cv2.BORDER_REPLICATE)*a; shd=np.exp(-(((XX-cx+90*sc)/(170*sc))**2+((YY-cy-104*sc)/(16*sc))**2)); g=g*(1-.6*shd*e); a,q=soft(a,bl),soft(q,bl); g=g*(1-a)+q
    if e>.6:
        for i in range(3): yy=np.clip((cy-105-YY)/230,0,1); g+=.055*(e-.6)/.4*np.exp(-((XX-cx+20*i-20-26*np.sin(YY/46+u*1.1+i*2)*yy)/(9+22*yy))**2)*np.clip((cy-100-YY)/40,0,1)*(1-yy)
    return np.clip(g*.95,0,1)
# ---- patches of colour that almost become a thing
def target(t):
    if t=='mt':
        g=.62+.10*np.clip((500-YY)/500,0,1); a=lambda xs,ys:np.interp(XX[0],xs,ys)[None]; m=a([0,420,700,930,1010,1180,1420,1920],[610,560,420,250,236,330,520,600]); k=YY>m; g=np.where(k,.40+.20*np.clip((XX-960)/420,-1,1)*np.exp(-((YY-450)/260)**2)+.10*np.sin(XX/70+YY/50)*.4,g); m2=a([0,300,800,1300,1920],[640,610,680,630,660]); g=np.where(YY>m2,.70+.10*np.sin(XX/120)*np.sin(YY/60),g); m3=a([0,500,1000,1500,1920],[830,790,850,800,840]); g=np.where(YY>m3,.24+.10*np.sin(XX/90+1),g); g[600:840,1290:1400]=.86; g[590:640,1270:1420]=.60; return g.astype(np.float32)
    g=np.where(YY<520,.27+.08*np.sin(XX/210),.72-.10*np.clip((YY-520)/500,0,1)+.05*np.sin(XX/60+YY/40)).astype(np.float32); g=np.where((np.abs(XX-960)<560)&(YY>690)&(YY<960+60*np.sin(XX/130)),.93-.12*np.abs(np.sin(XX/95+YY/160)),g)
    for x,y,r in((560,650,150),(1330,640,158),(860,600,150),(1090,730,172)):
        d=np.hypot((XX-x)/r,(YY-y)/(r*.92)); sh=np.hypot((XX-x+50)/(r*1.3),(YY-y-r*.8)/(r*.35)); g=np.where((sh<1)&(d>=1),g*.55,g); v=.56+.50*np.clip(((XX-x)*.6-(YY-y)*.7)/r,-1,1); g=np.where(d<1,v*.95,g); g=np.where((d>.95)&(d<1.07),.10,g)
    return g.astype(np.float32)
def s_patch(u,S):
    p=S['p']; D=S['D']; c0,c1=p['c']; e=c0+(c1-c0)*sm(min(1,max(0,(u-.5)/(D-3)))); T=memo(('tg',p['t']),lambda:target(p['t']))
    def dabs():
        r=R(77); L=[]
        for n,w,h in((420,190,84),(900,112,48),(1500,66,28))+(((3600,40,19),) if p['t']=='ap' else ()): L+=[(r.uniform(-40,W+40),r.uniform(-40,H+40),w*r.uniform(.7,1.3),h*r.uniform(.7,1.3),r.normal(-.35,.42),r.uniform(),r.uniform(0,6.3),r.normal(0,.055),r.uniform(-1,1),r.uniform(-1,1)) for _ in range(n)]
        B=soft(T,4 if p['t']=='ap' else 7); return [(*q,float(B[int(np.clip(q[1],0,H-1)),int(np.clip(q[0],0,W-1))])) for q in L]
    im=np.full((H//2,W//2),.70*255,np.uint8); 
    for i,(x,y,w,h,a,o,ph,j,dx,dy,v) in enumerate(memo(('db',p['t']),dabs)):
        lay=0 if i<420 else 1 if i<1320 else 2 if i<2820 else 3; vis=min(1,max(0,(e*1.25-o*(.35,.75,1.0,.55)[lay]-(.0,.12,.30,.62)[lay])*9+(.9 if lay==0 else 0)))
        if vis<=0: continue
        q=(1-e)**1.3; x+=dx*230*q+5*np.sin(u*.5+ph); y+=dy*150*q+4*np.cos(u*.43+ph); a+=ph*.25*q; w*=vis; col=np.clip(v*(.55+.45*e)+.62*.45*(1-e)+j*(1.3-.5*e)*(.45 if lay==3 else 1),.05,.97); cs,sn=np.cos(a),np.sin(a); P=[((x+X*cs-Y*sn)/2,(y+X*sn+Y*cs)/2) for X,Y in((-w/2,-h*.36),(-w*.3,-h/2),(w*.42,-h*.46),(w/2,h*.2),(w*.36,h/2),(-w*.44,h*.42))]; poly(im,P,float(col*255))
    g=cv2.resize(im.astype(np.float32)/255,(W,H),interpolation=cv2.INTER_CUBIC); cv_=memo('canvas',lambda:cv2.GaussianBlur(R(3).normal(size=(H,W)).astype(np.float32),(0,0),1.4,sigmaY=5)*.10+cv2.GaussianBlur(R(4).normal(size=(H,W)).astype(np.float32),(0,0),6,sigmaY=1.2)*.10); return np.clip(cv2.GaussianBlur(g,(0,0),1.1)*(.93+cv_),0,1)
# ---- a hundred and fifty sittings: small brush marks on paper
def tally_t(S): return 1.2+(S['D']-5.5)*(np.arange(150)/150)**.62
def s_tally(u,S):
    T=tally_t(S); m=np.zeros((H,W),np.uint8); r=memo('tally',lambda:R(21).normal(size=(6,150)))
    for i in range(150):
        a=min(1,max(0,(u-T[i])/.28))
        if a<=0: break
        c,l=i%25,i//25; x=300+c*55+r[0,i]*4; y=165+l*112+r[1,i]*3; h=(66+r[2,i]*6)*a; w=5.2+r[3,i]*1.1; k=r[4,i]*3; poly(m,[(x-w*.7,y),(x+w,y-3),(x+w*1.1+k,y+h*.5),(x+w*.3+k*2,y+h),(x-w*.8+k,y+h*.55)],235)
    return PAPER()*(1-.86*cv2.GaussianBlur(m,(0,0),1.).astype(np.float32)/255)
# ---- a small person in a dark room behind the eyes
def s_dark(u,S):
    o=ease((u-S['cap'][0][0]-1.2)/6.0) if S['p']['o'] else 0; v=clip('lakeA',u+(0 if not S['p']['o'] else 4)); k=u/S['D']; r=330+30*k+1500*o; d=np.hypot(XX-960,YY-430)/r; m=np.clip((1-d)*r/(6+60*o)+.5,0,1); fl=np.clip((YY-840)/3,0,1); room=.028+.16*np.exp(-np.clip(d-1,0,9)*1.6)*(1-m); room=room*(1-fl)+fl*(.03+.34*np.exp(-((XX-960)/(330+.9*(YY-840)))**2)*np.exp(-(YY-840)/150)); sc=.0 if False else 1
    q=v if o>.98 else cv2.remap(v,((XX-960)*(1.55-.55*o)+960),((YY-430)*(1.55-.55*o)+430+110*(1-o)),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); g=room*(1-m)*(1-o)+q*m*1.12
    def seat():
        s=np.zeros((H,W),np.uint8); poly(s,[(905,742),(930,722),(990,722),(1015,742),(1026,830),(1030,900),(890,900),(894,830)]); cv2.ellipse(s,(960,690),(27,34),0,0,360,255,-1,cv2.LINE_AA); poly(s,[(884,850),(1036,850),(1036,872),(884,872)]); [poly(s,[(x,860),(x+10,860),(x+10,980),(x,980)]) for x in(892,1018)]; return cv2.GaussianBlur(s.astype(np.float32)/255,(0,0),1.6)
    return np.clip(g*(1-.97*(1-ease(o*1.6))*memo('seat',seat)),0,1)
# ---- steep stairs
def s_stairs(u,S):
    def mk():
        g=np.full((1300,W),.05,np.float32); n=17; y=1300.; T=cv2.GaussianBlur(R(9).normal(size=(1300,W)).astype(np.float32),(0,0),2.5,sigmaY=1.2)*.10
        for i in range(n):
            f=.915**i; ri=88*f; tr=40*f*(1-.035*i); w=760*f*1.0; a,b=int(960-w),int(960+w); y1=int(y-ri); lt=.16+.55*(i/n)**1.3; g[max(0,y1):int(y),a:b]=lt*.42; y2=int(y1-tr); g[max(0,y2):y1,a:b]=lt*1.05; g[max(0,y1-2):y1+2,a:b]=lt*1.5; y=y2
        y=int(y); g[max(0,y-230):y,int(960-760*.915**n):int(960+760*.915**n)]=.92; xx=np.arange(W)[None]; g=np.maximum(g,.0); return np.clip(cv2.GaussianBlur(g*(1+T*1.2),(0,0),1.1)+soft((g>.9).astype(np.float32),70)*.35,0,1)
    A=memo('stairs',mk); k=u/S['D']; z=1.10-.10*ease(k); M=np.array([[z,0,960-960*z],[0,z,130*(1-ease(k))+0]],np.float32); g=cv2.warpAffine(A,M,(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE); return np.clip(g*(1+.02*np.sin(u*.9)),0,1)
# ---- a cane that finds the street
def taps(S): return np.arange(1.4,S['D']-1.0,1.55)
def s_cane(u,S):
    c=cam(h=1.25,pitch=30,fov=50); X,Y=memo('cg',lambda:(np.clip(cv2.resize(c.X,(W,H)),-8,8),np.clip(cv2.resize(c.Y,(W,H)),0,14)))
    def tex():
        r=R(31); t=np.zeros((1400,1600),np.float32); y=0
        while y<1400:
            h=int(r.uniform(70,105)); x=-int(r.uniform(0,90))
            while x<1600: w=int(r.uniform(90,190)); v=r.uniform(.45,.95); cv2.rectangle(t,(x+4,y+4),(x+w-5,y+h-5),float(v),-1); x+=w
            y+=h
        n=fbm(41,((40,30,.6),(8,6,.6),(2,2,.5))); n=cv2.resize(n,(1600,1400)); t=cv2.GaussianBlur(t,(0,0),2.2); return np.clip(t*(.55+.8*n),0,1.2)
    T=memo('cgt',lambda:cv2.remap(memo('ptex',tex),((X+4)*200).astype(np.float32),(Y*190).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)); B=taps(S); px=lambda i:.62*(-1)**i+.05*np.sin(i*2.7); py=lambda i:1.75+.16*np.sin(i*1.9)+.02*i; lit=np.full((H,W),.018,np.float32)
    for i,t in enumerate(B):
        if t>u or u-t>9: continue
        dt=u-t; q=np.hypot(X-px(i),(Y-py(i))); rr=1.7*(1-np.exp(-dt*1.1)); lit+=np.exp(-dt*.36)*.62*np.exp(-(q/(rr*.72+.05))**2)+.75*np.exp(-dt*1.6)*np.exp(-((q-rr)/.05)**2)
    g=T*lit; i=int(np.searchsorted(B,u)); i0=max(0,i-1); t1=B[i] if i<len(B) else B[-1]+9; e=ease((u-(t1-.95))/.85) if i<len(B) else 0; a=np.array([px(i0),py(i0)]); b=np.array([px(i),py(i)]) if i else a; p=a+(b-a)*e; d=np.hypot((X-p[0]),(Y-p[1])*1.0); j=np.unravel_index(np.argmin(d),d.shape); tx,ty=j[1],j[0]-46*np.sin(np.pi*e); hx,hy=980+.12*(tx-960),1130-0*ty
    m=np.zeros((H,W),np.uint8); hx,hy=1010+.25*(tx-960),-60; poly(m,[(tx-5,ty),(tx+5,ty),(hx+11,hy),(hx-11,hy)]); a=cv2.GaussianBlur(m,(0,0),1.).astype(np.float32)/255; near=np.exp(-np.clip(ty-YY,0,2000)/420); sh=.10+.70*near*np.exp(-(u-B[i0] if u>B[i0] else 9)*.5); return np.clip(g*(1-a)+a*sh+.02,0,1)
# ---- a bench, two people, and what lies between them
def s_bench(u,S):
    a,b=S['p']['g']; e=a+(b-a)*ease((u-1)/(S['D']*.7)); g=.36+.26*fog(84,u*9)-.10*np.clip((YY-500)/500,0,1); lake=np.clip((YY-560)/3,0,1)*np.clip((800-YY)/3,0,1); g=g+lake*(.10+.05*np.sin(YY*.9+3*np.sin(XX/160+u*.4))*np.clip((YY-560)/200,0,1)); g-=.13*np.exp(-((YY-548-10*np.sin(XX/130)-5*np.sin(XX/41))/14)**2); gr=np.clip((YY-800)/4,0,1); g=g*(1-gr)+.10*gr
    def mk():
        m=np.zeros((H,W),np.uint8)
        for y in(690,730,770): poly(m,[(560,y),(1360,y),(1360,y+24),(560,y+24)])
        [poly(m,[(x,676),(x+20,676),(x+26,930),(x-4,930)]) for x in(596,1306)]; poly(m,[(548,812),(1372,812),(1378,832),(542,832)])
        for x,s,l in((735,1.,.0),(1190,1.05,-.0)):
            Q=[(-24,-78),(24,-78),(74,-46),(92,40),(96,150),(88,225),(-88,225),(-96,150),(-92,40),(-74,-46)]; Q=np.array(Q,float)*s; t=np.arange(len(Q)+1); from scipy.interpolate import CubicSpline as CS; q=CS(t,np.concatenate([Q,Q[:1]]),bc_type='periodic')(np.linspace(0,len(Q),200)); poly(m,q+[x,590]); cv2.ellipse(m,(int(x),int(590-128*s)),(int(41*s),int(52*s)),0,0,360,255,-1,cv2.LINE_AA); poly(m,[(x-17,500),(x+17,500),(x+22,540),(x-22,540)])
        return cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),1.8)
    m=memo('bench',mk); g=g*(1-.93*m); gl=np.exp(-(((XX-962)/(60+75*e))**4+((YY-600)/(190))**2))*(.9+.1*np.sin(u*.8)); return np.clip(g+.50*e*gl*(1-.55*m),0,1)
# ---- pictures that go by
FK=['0175','0167','0178','0161','0127','0147','0160','0177','0123']
def s_feed(u,S):
    D=S['D']; fast=S['p']['v']; hh=560; A=memo('feed',lambda:np.concatenate([np.pad(cv2.resize(photo(k),(900,506),interpolation=cv2.INTER_AREA),((27,27),(0,0))) for k in FK],0)); N=A.shape[0]
    if fast:
        st=capt(S,'It was ken',D-4)-.3; f=lambda t:250*t+(2600/3.2)*(max(0,min(t,st)/st))**3*st*.9; y=f(min(u,st)); v=(f(min(u,st))-f(min(u,st)-1/24))*(u<st)
    else: y=60*u+hh*.9*ease((u-3)/1.2)+hh*ease((u-7)/1.2)+hh*ease((u-11)/1.1); v=0
    ix=((np.arange(H)+y)%N); i0=ix.astype(int); fr=(ix-i0)[:,None]; q=A[i0]*(1-fr)+A[(i0+1)%N]*fr
    if v>3: q=cv2.blur(q.astype(np.float32),(1,int(v)|1))
    g=np.full((H,W),.02,np.float32); g[:,510:1410]=q; g+=soft(g,120)*.22*(np.abs(XX-960)>450); return np.clip(g*(.35+.65*np.exp(-((YY-500)/430)**4))*1.05,0,1)
# ---- it is only a snail
def s_snail(u,S):
    x0=640+13*u; y0=690; br=1+.02*np.sin(u*.9); m=np.zeros((H,W),np.uint8); m2=np.zeros((H,W),np.uint8); g=PAPER().copy()
    gy=lambda x:772+10*np.sin(x/210)+3*np.sin(x/47); X=np.linspace(170,1750,300); cv2.polylines(m2,[(np.stack([X,gy(X)],1)*8).astype(np.int32)],False,255,3,cv2.LINE_AA,3)
    r=R(15)
    for i in range(46): x=r.uniform(190,1730); h=r.uniform(14,64); l=r.normal(0,14)+4*np.sin(u*.8+x/90); cv2.line(m2,(int(x*8),int(gy(x)*8)),(int((x+l)*8),int((gy(x)-h)*8)),170,2,cv2.LINE_AA,3)
    t=np.linspace(0,1,120); L=430*br; bx=x0-150+t*L; th=26*np.sin(np.pi*np.clip(t,0,1))**.5*(1-.15*t)+4; up=gy(bx)-th*1.7-90*np.clip((t-.80)/.2,0,1)**1.4; poly(m,np.concatenate([np.stack([bx,up],1),np.stack([bx,gy(bx)-1-70*np.clip((t-.88)/.12,0,1)**1.3],1)[::-1]])); hx,hy=bx[-1]-6,up[-1]+16; cv2.circle(m,(int(hx*8),int(hy*8)),25*8,255,-1,cv2.LINE_AA,3)
    for q,l in((-.5,74),(-.95,66)): ex,ey=hx+l*np.cos(q+.07*np.sin(u*1.3+l)),hy+l*np.sin(q+.07*np.sin(u*1.3+l)); cv2.line(m,(int(hx),int(hy)),(int(ex),int(ey)),255,5,cv2.LINE_AA); cv2.circle(m,(int(ex),int(ey)),7,255,-1,cv2.LINE_AA)
    cx,cy=x0+58,gy(x0+58)-150; g=g*(1-.62*cv2.GaussianBlur(m,(0,0),1.3).astype(np.float32)/255)*(1-.7*m2.astype(np.float32)/255); sh=np.zeros((H,W),np.uint8); cv2.ellipse(sh,(int(cx*8),int(cy*8)),(128*8,118*8),-12,0,360,255,-1,cv2.LINE_AA,3); a=cv2.GaussianBlur(sh,(0,0),1.2).astype(np.float32)/255; X_,Y_=XX-cx,YY-cy; rr=np.hypot(X_,Y_*1.08); th=np.arctan2(Y_,X_); sp=(np.log(np.clip(rr,3,400)/128)/np.log(1.75)*2*np.pi/ (2*np.pi)-th/(2*np.pi))%1; ln=np.exp(-((np.minimum(sp,1-sp))/.045)**2); body=.40+.30*np.clip((X_*.4-Y_*.7)/120,-1,1)+.12*np.sin(sp*np.pi); return np.clip(g*(1-a)+a*np.clip(body*(1-.75*ln),.06,1),0,1)
# ---- the gaze opens: one point, the left edge, the right edge, the dark, then all of it
def s_wide(u,S):
    P=memo('wd',lambda:zoomed(photo('0178'),1.02)); D=S['D']; c=lambda w:capt(S,w); a,b,d,e,f=[ease((u-c(w)-.6)/3.2) for w in('left edge','right edge','darkness','wider','sitting')]
    g=P*(1+.01*np.sin(u*.7)); q=np.hypot(XX-960,YY-520); m=np.exp(-(q/(120+30*e))**2)*1.0; m=np.maximum(m,a*np.exp(-((XX-60)/300)**2)*.85); m=np.maximum(m,b*np.exp(-((XX-1860)/300)**2)*.85); m=np.maximum(m,d*.42*(1-np.exp(-(q/520)**2))); m=np.maximum(m,e*.92); m=np.clip(m,0,1)
    pt=np.exp(-(q/(5+.8*np.sin(u*1.05)))**2)+.22*np.exp(-q/34)*(1+.25*np.sin(u*1.05)); w=ease((u-c('any more')-.5)/6) if any('any more' in x for _,_,x in S['cap']) else 0; o=np.clip(g*m*(1-.5*w)+pt*(1-.75*e),0,1)
    if w>0: z=1-.44*w; M=np.array([[z,0,960-960*z],[0,z,480-480*z]],np.float32); o=cv2.warpAffine(o*(1+.9*w),M,(W,H),flags=cv2.INTER_AREA); o=np.clip(o+w*(.030+.10*soft(o,110)),0,1)
    return o
def s_frame3(u,S):
    k=ease((u-S['cap'][1][0]+1.2)/6.5); return zoomed(photo(S['p']['k']),1.75-.71*k,.60-.1*k,.56-.06*k)
s_br0=V.SC['branch']
def s_branch3(u,S): return s_br0(u*max(1,13.0/(S['D']-.8)),S)
V.SC.update(branch=s_branch3,tally=s_tally,frame=s_frame3,glass=s_glass,blade=s_blade,cup=s_cup,patch=s_patch,dark=s_dark,stairs=s_stairs,cane=s_cane,bench=s_bench,feed=s_feed,snail=s_snail,wide=s_wide)
V.TONE.update(patch='ochre',snail='paper',tally='paper',cup='wood')
SC,TONE=V.SC,V.TONE
