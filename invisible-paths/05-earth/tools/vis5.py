# New pictures for episode 5: a field with stones and a cord, five layers, a house drawn in light, five boards, a knot, a small model that becomes a mountain, a tool shelf, beams at night, nine rules as nine stones, the first rain on a stone.
import sys; sys.path.insert(0,'/tmp/w/ep4')
import vis4 as V4
from vis4 import *
PT=lambda *a:[(int(x*8),int(y*8)) for x,y in a]
def ln(m,a,b,v=255,w=1): cv2.line(m,PT(a)[0],PT(b)[0],v,w,cv2.LINE_AA,3)
STX=lambda:memo('v5st',lambda:(lambda q:q/q.std())(cv2.GaussianBlur(R(3).normal(size=(H,W)).astype(np.float32),(0,0),2.5)+1.6*cv2.GaussianBlur(R(4).normal(size=(H,W)).astype(np.float32),(0,0),9)*3))
def stone(g,x,y,a,b,t,al=1.,lx=-.45,ly=-.62,br=1.,sq=2.3):      # one stone lying on the ground, light from the side
    if al<=0: return
    q=int(max(a,b)*2.0)+30; x0,x1,y0,y1=int(max(0,x-q)),int(min(W,x+q)),int(max(0,y-q)),int(min(H,y+q))
    if x1<=x0 or y1<=y0: return
    X,Y=XX[y0:y1,x0:x1]-x,YY[y0:y1,x0:x1]-y; f=lambda dx,dy,s:(np.abs(((X-dx)*np.cos(t)+(Y-dy)*np.sin(t))/(a*s))**sq+np.abs((-(X-dx)*np.sin(t)+(Y-dy)*np.cos(t))/(b*s))**sq)**(1/sq); z=g[y0:y1,x0:x1]; z=z*(1-.72*al*np.clip((1.22-f(a*.22,b*.42,1.0))*2.4,0,1)); d=f(0,0,1); m=np.clip((1-d)*min(a,b)*.8+.5,0,1)*al; nz=np.sqrt(np.clip(1-d**2,0,1)); sh=np.clip(.40*nz+lx*X/a+ly*Y/b,0,1.2); lit=(.05+.62*sh)*(1+.085*STX()[y0:y1,x0:x1])*br; g[y0:y1,x0:x1]=z*(1-m)+lit*m
HZ,FC=330.,1500.
scr=lambda X,z:(960+1000*X/z,HZ+FC/z)
GRID=[(X,z) for z in(5.4,3.9,2.75) for X in(-1.55,0.,1.55)]; ORD=[6,8,0,2,3,5,1,7,4]
def field_bg(eve):
    r=R(101); n=fbm(103,((260,9,1),(120,5,.7),(30,3,.5))); z=FC/np.clip(YY-HZ,3,None); X=(XX-960)*z/1000; T=memo('v5gr',lambda:(lambda q:q/q.std())(cv2.GaussianBlur(R(104).normal(size=(1400,2000)).astype(np.float32),(0,0),1.3,sigmaY=3.2)+cv2.GaussianBlur(R(105).normal(size=(1400,2000)).astype(np.float32),(0,0),14)*7)); g=cv2.remap(T,((X*230+1000)%1990).astype(np.float32),((z*210)%1390).astype(np.float32),cv2.INTER_LINEAR); fade=np.clip((YY-HZ)/150,0,1); q=(.27+.045*g*fade+.05*(n-.5))*(1-.25*fade)+.24*np.exp(-(YY-HZ)/70)*(1-.35*eve); q*=1-.32*np.clip(np.abs(XX-960)/1100,0,1)**2; return q.astype(np.float32)
def s_field(u,S):
    p=S['p']; D=S['D']; k=u/D; eve=p.get('eve',0); G=memo(('fld',eve),lambda:field_bg(eve)); sky=(.62-.22*eve)-.22*np.clip((HZ-YY)/HZ,0,1)+.10*fog(106,u*7)+.14*np.exp(-(((XX-1300)/520)**2+((YY-HZ)/130)**2)); m=np.clip(YY-HZ+3*np.sin(XX/140)+.5,0,1); tr=HZ-16-memo('v5tr',lambda:np.abs(n1(131,W,((210,13),(60,7),(17,4),(6,2)))).astype(np.float32))[None]; g=sky*(1-m)+G*(1-.38*eve)*m; g=np.where((YY>tr)&(YY<HZ+4),g*.62+.10,g); mist=np.exp(-((YY-HZ-26)/46)**2)*fog(107,300+u*11); g=g*(1-.55*mist)+.62*(1-.3*eve)*.55*mist
    a,b=p['n']; cd=p.get('cord',0); L=np.zeros((H,W),np.uint8); pts=[scr(X,z) for X,z in GRID]
    if cd:                    # the cord, a hand above the ground
        E=[(6,8),(8,2),(2,0),(0,6)]+([(3,5),(7,1)] if cd==2 else []); q=1.0 if cd==2 else None
        for i,(s,t) in enumerate(E):
            e=1. if cd==2 else ease((u-1.4-i*1.9)/2.2)
            if e<=0: continue
            (x0,y0),(x1,y1)=pts[s],pts[t]; h0,h1=FC/GRID[s][1]*.17,FC/GRID[t][1]*.17; tt=np.linspace(0,e,30); xs=x0+(x1-x0)*tt; ys=y0-h0+(y1-h1-y0+h0)*tt+5*np.sin(np.pi*tt/max(e,.01))*(1+.25*np.sin(u*1.3+i)); cv2.polylines(L,[(np.stack([xs,ys],1)*8).astype(np.int32)],False,255,2,cv2.LINE_AA,3)
    P=[]
    for j,i in enumerate(ORD):
        if cd==1 and i in(6,8,0,2): al=1.
        elif j<a: al=1.
        elif j<b: al=ease((u-(capt(S,('puts a stone','another one')[j],3+4*j)-(-.4 if j==0 else -2.2) if b==2 else 3.2+(j-a)*(D-7)/max(1,b-a)))/.8)
        else: continue
        P.append((i,al))
    for i,al in sorted(P):
        x,y=pts[i]; s=FC/GRID[i][1]/545*.95; r=R(200+i); stone(g,x,y-14*s,(74+r.uniform(-8,8))*s,(44+r.uniform(-5,5))*s,r.uniform(-.12,.12),al,br=1.05-.35*eve)
        if cd: ln(L,(x,y-26*s),(x,y-FC/GRID[i][1]*.19),200,2)
    a_=f1(L); g=g*(1-.9*a_)+a_*(.86-.28*eve)
    if p.get('rain'):
        r=memo('v5rn',lambda:R(8).uniform(size=(5,340))); 
        for i in range(340):
            T0=2+(D-2)*np.sqrt(r[0,i]); dt=u-T0
            if 0<dt<.55: z=2.3+5*r[1,i]**1.6; x=960+(r[2,i]-.5)*3600/z*1.2; y=HZ+FC/z; e=dt/.55; cv2.ellipse(L,PT((x,y))[0],(int((4+46*e)/z*2*8),int((1.4+13*e)/z*2*8)),0,0,360,0,1,cv2.LINE_AA,3); c=np.zeros((1,1)); x0,x1,y0,y1=int(max(0,x-60)),int(min(W,x+60)),int(max(0,y-24)),int(min(H,y+24)); 
            if 0<dt<.55 and x1>x0 and y1>y0: q=np.hypot((XX[y0:y1,x0:x1]-x),(YY[y0:y1,x0:x1]-y)*3.3)/(1/z*2); g[y0:y1,x0:x1]+=.42*(1-e)*np.exp(-((q-4-46*e)/4)**2)
            if -.22<dt<0: z=2.3+5*r[1,i]**1.6; x=960+(r[2,i]-.5)*3600/z*1.2; y=HZ+FC/z+dt*2600/z; Z=g[max(0,int(y-70/z)):max(0,int(y)),min(W-1,max(0,int(x)))]; Z+=.22
        g*=1-.10*ease(k)
    return np.clip(g,0,1)
# ---- five scrolls, five layers
def s_layers(u,S):
    c=S['cap']; key=('earth','water','fire','wind','void'); T=[capt(S,w,2+i*8)-.3 for i,w in enumerate(('called earth','second is water','third is fire','fourth is wind','fifth is the void'))]; g=np.full((H,W),.035,np.float32)+.02*fog(108,u*5); x0,x1=560,1360; hh=128; inx=np.clip((XX-x0)/2+.5,0,1)*np.clip((x1-XX)/2+.5,0,1)
    for i in range(5):
        a=ease((u-T[i])/1.8)
        if a<=0: continue
        yb=850-i*(hh+14); yt=yb-hh; m=inx*np.clip((YY-yt)/2+.5,0,1)*np.clip((yb-YY)/2+.5,0,1); act=.62+.38*(1 if i==4 or u<T[i+1] else 1-.75*ease((u-T[i+1])/2)); t=(YY-yt)/hh
        if i==0: q=.34+.16*memo('v5e',lambda:fbm(110,((60,6,1),(14,4,.6),(3,3,.5))))+.10*((YY-yt+3*np.sin(XX/90))%32<1.8)
        elif i==1: q=.30+.22*np.sin(YY/6.5+5*np.sin(XX/210+u*.5)+2*np.sin(XX/83-u*.8))*np.exp(-((XX-960)/330)**2)+.10*np.sin(XX/160+u*.6)
        elif i==2: f=cv2.warpAffine(memo('v5f',lambda:fbm(111,((26,60,1),(9,22,.5)))),np.array([[1,0,0],[0,1,-(u*70)%1]],np.float32),(W,H)); nn=memo('v5f',lambda:0); f=nn[(np.arange(H)+int(u*90))%H][:, :]; fr=(u*90)%1; f=f*(1-fr)+nn[(np.arange(H)+int(u*90)+1)%H]*fr; q=np.clip((f-.42)*3.2,0,1)*(.25+.75*t)*.85+.05
        elif i==3: q=.13+.30*np.clip(np.sin(YY/7+1.4*np.sin(XX/260-u*1.1)+.8*np.sin(XX/97-u*1.7))**5,0,1)*(.4+.6*fog(112,900-u*80))
        else: q=.10*(1-t)*0+.06+.34*np.exp(-((1-t)*2.6))*(.8+.2*np.sin(u*.8)); m=inx*np.clip((yb-YY)/2+.5,0,1)*np.clip((YY-yt+260)/200,0,1)*np.exp(-np.clip(yt+40-YY,0,999)/120)
        g=g*(1-m*a)+m*a*q*act*1.15
    return np.clip(g,0,1)
# ---- the drawing of a house, in light
def house0():
    P=lambda x,y,z:(960+(x-y)*.866*1.0,700-z+(x+y)*.40); L=[]; a,b=330,230; z0,z1,z2=0,250,345
    for x in(-a,-a/3,a/3,a):
        for y in(-b,b): L.append((P(x,y,z0),P(x,y,z1),3))
    for y in(0,): [L.append((P(x,y,z0),P(x,y,z1),2)) for x in(-a,a)]
    base=[(P(-a,-b,0),P(a,-b,0),3),(P(a,-b,0),P(a,b,0),3),(P(a,b,0),P(-a,b,0),3),(P(-a,b,0),P(-a,-b,0),3)]; L=base+L
    for z,w in((z1,3),): L+=[(P(-a,-b,z),P(a,-b,z),w),(P(a,-b,z),P(a,b,z),w),(P(a,b,z),P(-a,b,z),w),(P(-a,b,z),P(-a,-b,z),w)]
    L+=[(P(x,-b,z1),P(x,b,z1),2) for x in(-a/3,a/3)]; L+=[(P(x,s*b*1.25,z1-24),P(x,0,z2),2) for x in(-a*1.12,-a*.56,0,a*.56,a*1.12) for s in(-1,1)]; L+=[(P(-a*1.18,0,z2),P(a*1.18,0,z2),3)]+[(P(-a*1.18,s*b*.62,z1+36),P(a*1.18,s*b*.62,z1+36),1) for s in(-1,1)]; return L
def s_house(u,S):
    a,b=S['p']['a']; k=a+(b-a)*sm(min(1,max(0,(u-.6)/(S['D']-2.6)))); L=house0(); n=len(L); g=.05+.05*np.exp(-np.hypot((XX-960)/800,(YY-560)/420)**2)+.02*fog(113,u*5); m=np.zeros((H,W),np.uint8); gr=np.zeros((H,W),np.uint8)
    for i in range(-7,8): P=lambda x,y:(960+(x-y)*.866,700+(x+y)*.40); ln(gr,P(i*100,-700),P(i*100,700),60,1); ln(gr,P(-700,i*100),P(700,i*100),60,1)
    tip=[]
    for i,(p,q,w) in enumerate(L):
        e=min(1,max(0,k*n-i))
        if e<=0: break
        x,y=p[0]+(q[0]-p[0])*e,p[1]+(q[1]-p[1])*e; ln(m,p,(x,y),235 if w>1 else 150,w); 
        if e<1: tip=[(x,y)]
    a_=f1(m); g=g+.55*f1(gr)*np.exp(-np.hypot((XX-960)/620,(YY-700)/260)**2)+a_*.60*(.95+.05*np.sin(u))+soft(a_,12)*.45
    for x,y in tip: g+=.5*np.exp(-np.hypot(XX-x,YY-y)/7)
    return np.clip(g,0,1)
# ---- five pieces of wood
def bark(seed,knots,w=300,h=900,bend=0,rough=0):
    def f():
        r=R(seed); y,x=np.mgrid[:h,:w].astype(np.float32); n=cv2.resize(cv2.GaussianBlur(r.normal(size=(h//30,w//30)).astype(np.float32),(0,0),1.4),(w,h),interpolation=cv2.INTER_CUBIC); f_=x+n*16+(8+rough*14)*np.sin(y/240+seed); kn=np.zeros((h,w),np.float32)
        for kx,ky,kr in knots: d=np.hypot((x-kx),(y-ky)*.62); s=np.exp(-(d/(kr*2.4))**2); f_=f_+np.sign(x-kx+.01)*0+s*kr*1.5*np.tanh((x-kx)/(kr*.8)); kn=np.maximum(kn,np.clip((kr-d)/3+.5,0,1)*(.75+.25*np.sin(d*1.3)))
        gr=.5+.5*np.sin(f_*.42+1.2*np.sin(f_*.09)); fi=cv2.GaussianBlur(r.normal(size=(h,w)).astype(np.float32),(0,0),.8,sigmaY=14); fi/=fi.std(); q=.52+.13*gr+.035*fi+.05*n; q=q*(1-.72*kn); e=np.minimum(x,w-1-x)/w; q*=np.clip(.72+e*2.2,0,1); return q.astype(np.float32)
    return memo(('bark',seed),f)
BD=[(301,[],150,640,0,'STRAIGHT'),(302,[(80,240,9),(170,560,8),(110,760,7)],140,640,0,''),(303,[],104,560,0,''),(304,[(120,180,20),(90,430,26),(180,700,18)],170,620,34,''),(305,[(60,150,17),(150,330,22),(95,520,24),(170,680,20)],112,520,-46,'')]
def board_t(S): return [capt(S,w,2+i*7)-.35 for i,w in enumerate(('Straight wood','a few small knots','a little weak','knotted and crooked','full of knots'))]
def s_boards(u,S):
    T=board_t(S); fl=memo('v5fl',lambda:cv2.GaussianBlur(cv2.resize(floor_tex()[300:975,100:1300],(W,H),interpolation=cv2.INTER_CUBIC),(0,0),1.5)*.16); lx=.45+.75*np.exp(-(((XX-700-300*u/S['D'])/760)**2+((YY-380)/560)**2)); g=fl*lx; xs=(390,690,960,1240,1520); last=T[4]
    for i,(sd,kn,w,h,bd,_) in enumerate(BD):
        a=ease((u-T[i])/1.3)
        if a<=0: continue
        B=bark(sd,kn,rough=i>2); x=xs[i]; y=490+(1-a)*26; act=1 if i==4 or u<T[i+1] else 1-.42*ease((u-T[i+1])/1.6); Y=(YY-y)/h+.5; cx=x+bd*np.sin(np.pi*np.clip(Y,0,1)*(1 if i==3 else 2)); X=(XX-cx)/w+.5; m=np.clip((.5-np.abs(X-.5))*w+.5,0,1)*np.clip((.5-np.abs(Y-.5))*h+.5,0,1); sh=np.clip((.5-np.abs(X-.5-.10))*w/16+.6,0,1)*np.clip((.5-np.abs(Y-.5-.018))*h/16+.6,0,1); q=cv2.remap(B,(X*299).astype(np.float32),(Y*899).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); g=g*(1-.7*a*sh)*(1-m*a)+m*a*q*lx*(1.0*act)
    return np.clip(g,0,1)
def s_knot(u,S):                  # the camera stays on one knot
    def mk():
        r=R(321); n=fbm(322,((220,300,1),(70,120,.35))); y=(YY-520); x=(XX-1010); d=np.hypot(x,y*.72)+26*(fbm(323,((60,60,1),(20,20,.3)))-.5); f_=XX+(n-.5)*330; s=np.exp(-(d/300)**2); f_=f_+s*250*np.tanh(x/120); rg=.5+.5*np.sin(f_*.105+1.6*np.sin(f_*.021)); fi=cv2.GaussianBlur(r.normal(size=(H,W)).astype(np.float32),(0,0),1.,sigmaY=26); fi/=fi.std(); q=.50+.15*rg**1.6+.032*fi; k=np.clip((128-d)/9+.5,0,1); core=.20+.10*np.sin(d*.30)+.10*np.clip(d/128,0,1); cr=np.exp(-(np.abs(y*.9+x*.32+9*np.sin(x/23))/3.2)**2)*(d<96); core*=1-.75*cr; q=q*(1-k)+core*k; q*=1-.45*np.exp(-((d-132)/13)**2); return q.astype(np.float32)
    A=memo('v5kn',mk); D=S['D']; z=(1.0+.10*u/D) if not S['p']['z'] else 1.9-.85*ease(u/D); M=np.array([[z,0,960-1010*z+50*(z-1)],[0,z,520-520*z]],np.float32); g=cv2.warpAffine(A,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); sx=1550-620*u/D; return np.clip(g*(.36+.85*np.exp(-(((XX-sx)/720)**2+((YY-330)/560)**2))),0,1)
# ---- one foot high, and then as high as a mountain
def model0():
    m=np.zeros((900,900),np.uint8); P=np.array([(450,120),(492,132),(512,176),(500,226),(520,262),(600,300),(640,380),(650,470),(700,560),(782,640),(800,700),(740,736),(450,744),(160,736),(100,700),(118,640),(200,560),(250,470),(260,380),(300,300),(380,262),(400,226),(388,176),(408,132)],np.float64); t=np.arange(len(P)+1); q=CS(t,np.concatenate([P,P[:1]]),bc_type='periodic')(np.linspace(0,len(P),700)); poly(m,q); return f1(m)
def s_model(u,S):
    a,b=S['p']['k']; k=a+(b-a)*ease((u-.8)/(S['D']*.78)); F=memo('v5md',model0); lg=np.exp(np.log(.30)+np.log(1.36/.30)*k); cx=960; by=770+90*k; day=.34+.22*k; g=(.20+.36*k)+.13*fog(114,u*7)*(.4+k)-.10*np.clip((400-YY)/600,0,1)+.20*(1-k)*np.exp(-np.hypot((XX-1250)/620,(YY-300)/420)**2); M=np.array([[lg,0,cx-450*lg],[0,lg,by-744*lg]],np.float32); m=cv2.warpAffine(F,M,(W,H),flags=cv2.INTER_AREA if lg<.5 else cv2.INTER_LINEAR); m=soft(m,.8+1.6*k); tx=STX(); fx=.10+.24*k; dp=np.clip((YY-(by-744*lg+100*lg))/(640*lg),0,1); body=fx*(1-.45*dp)+.17*(1-k)*np.clip((XX-cx)/(260*lg),-.6,1)+.012*tx*(1-k)
    if k>.02: fl=sm(np.clip((dp-.35)/.6,0,1))*np.clip(fog(115,400+u*9)*2.2-.35,0,1)*k; body=body*(1-fl)+(.62*day+.22)*fl
    ta=1-ease((k-.12)/.5); tb=np.clip((YY-by+6)/2+.5,0,1); wood=memo('v5tb',lambda:cv2.resize(floor_tex()[300:975,100:1300].T[::-1],(W,H),interpolation=cv2.INTER_CUBIC)); top=(.13+.24*wood*np.exp(-((XX-1100)/760)**2))*(1-.7*np.exp(-(((XX-cx+60*lg)/(420*lg))**2+((YY-by-10)/(42*lg+8))**2))); 
    g=g*(1-m)+body*m; far=np.zeros_like(g); L=ridges(2); 
    y5=np.interp(np.arange(W)+300,np.arange(len(L[5][0])),L[5][0])-20; y4=np.interp(np.arange(W)+900,np.arange(len(L[4][0])),L[4][0])+10; g2=g*(1-np.clip(YY-y4[None]-120*(1-k),0,1)*.86*ease(k*2.2-.6))+np.clip(YY-y4[None]-120*(1-k),0,1)*.86*ease(k*2.2-.6)*(.13+.18*np.clip(fog(116,u*12)*2-.7,0,1)); q=np.clip(YY-y5[None]-160*(1-k),0,1)*ease(k*2.2-.7); g2=g2*(1-q)+.035*q; g=g2*(1-tb*ta)+top*tb*ta; return np.clip(g,0,1)
# ---- a shelf where every tool has its place
def tools0():
    A=[]; 
    for j in range(8):
        m=np.zeros((300,300),np.uint8); e=lambda c,ax,an=0,a0=0,a1=360,t=-1:cv2.ellipse(m,c,ax,an,a0,a1,255,t,cv2.LINE_AA)
        if j==0: poly(m,[(138,40),(162,40),(166,140),(134,140)]); poly(m,[(142,138),(158,138),(162,262),(138,250)])          # chisel
        if j==1: poly(m,[(60,120),(240,120),(248,190),(52,190)]); poly(m,[(140,70),(176,78),(160,124),(128,124)]); poly(m,[(72,92),(98,92),(104,122),(66,122)])     # plane
        if j==2: poly(m,[(141,90),(159,90),(162,262),(138,262)]); poly(m,[(84,52),(206,52),(214,74),(206,96),(84,96)])      # hammer
        if j==3: poly(m,[(70,206),(230,86),(242,104),(84,236)]); [poly(m,[(92+i*15,232-i*11),(104+i*15,224-i*11),(101+i*15,238-i*11)]) for i in range(9)]; poly(m,[(44,214),(78,196),(92,232),(58,252)])       # saw
        if j==4: e((150,150),(66,66),0,0,360,15); [e((150,150),(66-7*i,66-7*i),0,20*i,330,3) for i in range(1,6)]; cv2.line(m,(212,170),(238,262),255,3,cv2.LINE_AA)     # cord
        if j==5: cv2.line(m,(150,36),(150,190),255,3,cv2.LINE_AA); poly(m,[(128,188),(172,188),(166,226),(150,262),(134,226)])        # plumb line
        if j==6: poly(m,[(86,48),(112,48),(112,232),(236,232),(236,256),(86,256)]); [cv2.line(m,(112,70+i*20),(122,70+i*20),0,2) for i in range(8)]        # square
        if j==7: poly(m,[(143,36),(157,36),(158,176),(142,176)]); poly(m,[(140,174),(160,174),(166,212),(150,262),(134,212)])            # brush
        A.append(f1(m))
    return A
def shelf_t(S): m=S['p']['m']; D=S['D']; return [(j,.8+(D-2.2)*i/8) for i,j in enumerate((0,1,2,3,4,5,6,7))] if m!=1 else [(2,.5)]
def s_shelf(u,S):
    A=memo('v5tl',tools0); m1=S['p']['m']; D=S['D']; wd=memo('v5wd',lambda:cv2.resize(floor_tex()[300:975,100:1300],(W,H),interpolation=cv2.INTER_CUBIC)); g=.05+.17*wd; T=shelf_t(S); X0,Y0,cw,ch=360,110,300,330; al=.95 if m1==2 else 0
    for j in range(8):
        x,y=X0+(j%4)*cw,Y0+(j//4)*ch; X,Y=XX-x,YY-y; ins=np.clip(np.minimum(np.minimum(X-10,cw-10-X),np.minimum(Y-10,ch-10-Y))/2+.5,0,1); L=al
        if m1!=2:
            for q,t in T:
                if q==j: L=max(L,ease((u-t)/.7)*(1-(.72*ease((u-t-(D-2.2)/8-.3)/1.2) if m1==0 else 0))*(1 if m1==0 else 1))
        q=L*(.25+.75*np.exp(-np.hypot((X-150)/170,(Y-120)/190)**2)); y0,y1,x0,x1=y,y+ch,x,x+cw; s=slice(y0,y1),slice(x0,x1); cell=(.028+.34*q*(.72+.5*wd))[s]; tm=np.zeros((ch,cw),np.float32); tm[12:312,:300]=A[j]; sd=soft(np.roll(np.roll(tm,14,0),12,1),7); cell=cell*(1-.65*sd); tone=.02+.70*q[s]*np.clip(.75+.004*(150-X[s]),.4,1.1); cell=cell*(1-tm)+tone*tm; g[s]=g[s]*(1-ins[s])*(.45+.9*L*.6+.25)+cell*ins[s]
    return np.clip(g,0,1)
# ---- the beams of a house at night
def s_beams(u,S):
    g=np.full((H,W),.05,np.float32)+.03*fog(118,u*4); wd=memo('v5bw',lambda:cv2.resize(floor_tex()[300:975,100:1300].T,(W,H),interpolation=cv2.INTER_CUBIC)); mo=np.exp(-(((XX-1240+20*np.sin(u*.05))/520)**2+((YY-250)/380)**2)); V_=lambda i:2.6*np.sin(u*.52+i*1.7)+1.4*np.sin(u*.31+i)
    vx,vy=960,430
    for i in range(9):          # rafters running to one point
        x=-520+i*370+V_(i); y=-40; L=[(x-44,y),(x+44,y),(vx+(i-4)*22+7,vy),(vx+(i-4)*22-7,vy)]; m=np.zeros((H,W),np.uint8); poly(m,L); a=f1(m); d=np.clip((vy-YY)/vy,0,1); g=g*(1-a)+a*(.05+(.12+.40*mo)*(.5+.5*d)*(.6+.55*wd)*(1 if i%2 else .82))
    for i,(y,h) in enumerate(((452,22),(575,44),(760,86))):
        yy=y+V_(i+20)*(1+i*.5); m=np.clip((h/2-np.abs(YY-yy-.012*(XX-960)*V_(i+30)/6))+.5,0,1); sh=np.exp(-np.clip(YY-yy-h/2,0,999)/(16+i*12))*(YY>yy); g*=1-.55*sh; ed=np.clip((YY-yy+h/2)/h,0,1); g=g*(1-m)+m*(.05+(.16+.46*mo)*(1-.6*ed)*(.55+.6*wd))
    for i,x in enumerate((250,1670)): xx=x+V_(i+40); m=np.clip((58-np.abs(XX-xx))+.5,0,1)*(YY>700); g=g*(1-m)+m*(.04+(.10+.30*mo)*(1-.5*np.clip((XX-xx+58)/116,0,1))*(.6+.5*wd))
    return np.clip(g,0,1)
# ---- nine rules, nine stones
def rule_t(S): return [capt(S,w,3+i*4)-.2 for i,w in enumerate(('Think without','way is in training','every art','all professions','gain from loss','Learn to judge','eye cannot see','small things','no use'))]
def s_rules(u,S):
    D=S['D']; g=memo('v5sd',lambda:(.115+.05*cv2.GaussianBlur(R(1).normal(size=(H,W)).astype(np.float32),(0,0),1.1)+cv2.GaussianBlur(R(2).normal(size=(H,W)).astype(np.float32),(0,0),70)*2.2)); lx=np.exp(-(((XX-640-520*u/D)/900)**2+((YY-330)/620)**2)); g=g*(.45+2.3*lx); r=R(6); T=rule_t(S)
    for i in range(9): x=960+(i%3-1)*330+r.normal(0,14); y=215+(i//3)*225+r.normal(0,10); a,b,t=86+r.normal(0,10),60+r.normal(0,5),r.uniform(-.35,.35); on=ease((u-T[i])/.8); act=1 if i==8 or u<T[i+1] else 1-.25*ease((u-T[i+1])/1.5); stone(g,x,y,a,b,t,on,br=(.55+.6*float(lx[int(y),int(x)]))*act)
    return np.clip(g,0,1)
# ---- the first rain
def spots(S): r=R(17); n=150; D=S['D']; t=np.sort(4.2+(D-4.5)*np.sqrt(np.linspace(0,1,n))) if not S['p']['r'] else np.sort(-30+(D+28)*r.uniform(size=260)); n=len(t); t[:2]=(capt(S,'dark spot',3.),capt(S,'another one',5.)+.4) if not S['p']['r'] else t[:2]; q=r.uniform(size=(3,n)); q[:,0]=(.46,.40,.6); return t,q
def s_stone(u,S):
    D=S['D']; rr=S['p']['r']; g=memo('v5sg',lambda:.10+.05*fbm(121,((90,30,1),(18,8,.6),(3,2,.4))))*1.; g=g*(.55+.9*np.exp(-(((XX-700)/900)**2+((YY-300)/600)**2)))
    stone(g,960,560,610,330,-.05,1.,lx=-.30,ly=-.50,br=.86,sq=2.5); T,q=memo(('sp',rr,S['t0']),lambda:spots(S)); wet=np.zeros((H,W),np.float32); hl=np.zeros((H,W),np.float32); m=(np.abs((XX-960)/610)**2.5+np.abs((YY-560)/330)**2.5)**.4
    for i,t in enumerate(T):
        dt=u-t
        if dt<-.12: continue
        x=960+(q[0,i]-.5)*1120; y=560+(q[1,i]-.5)*600; R0=(16+20*q[2,i]); 
        if dt<0: Z=slice(max(0,int(y+dt*3200)-46),max(0,int(y+dt*3200))); hl[Z,min(W-1,max(0,int(x)))]+=.35; continue
        e=1-np.exp(-dt*7); d=60; x0,x1,y0,y1=int(max(0,x-d)),int(min(W,x+d)),int(max(0,y-d)),int(min(H,y+d))
        if x1<=x0 or y1<=y0: continue
        X,Y=XX[y0:y1,x0:x1]-x,(YY[y0:y1,x0:x1]-y)*1.35; th=np.arctan2(Y,X); rd=np.hypot(X,Y)/(R0*(.35+.65*e)*(1+.06*np.sin(3*th+i)+.05*np.sin(5*th+2*i))); wet[y0:y1,x0:x1]=np.maximum(wet[y0:y1,x0:x1],np.clip((1-rd)*R0/2.5+.5,0,1)); 
        if dt<.5: hl[y0:y1,x0:x1]+=.5*(1-dt/.5)*np.exp(-((np.hypot(X,Y)-R0-60*dt)/3)**2)
    sm_=soft(np.maximum(wet,ease(u/D*1.1-.05)*.75 if rr else 0),1.2); g=g*(1-.50*sm_)+hl*.8
    if rr: g+=.16*ease(u/D)*sm_*np.clip(STX()*.5+.1,0,1)*np.exp(-(((XX-800)/420)**2+((YY-400)/170)**2))*(m<1)
    return np.clip(g,0,1)
V.SC.update(field=s_field,layers=s_layers,house=s_house,boards=s_boards,knot=s_knot,model=s_model,shelf=s_shelf,beams=s_beams,rules=s_rules,stone=s_stone)
V.TONE.update(boards='wood',knot='wood',shelf='wood',beams='wood')
SC,TONE=V.SC,V.TONE
