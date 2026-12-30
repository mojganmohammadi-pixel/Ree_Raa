# New pictures for episode 1: mountain in fog, cave, page, path across a field, shadows, marks of light, still water, gap, repeated ink line, branch, stones, brush point.
import sys; sys.path.insert(0,'/tmp/w/ep6')
import vis as V
from vis import *
R=lambda s:np.random.default_rng(s)
sm=lambda x:x*x*(3-2*x)
def n1(seed,n,scales):           # smooth 1-d noise
    r=R(seed); x=np.arange(n); o=np.zeros(n)
    for s,a in scales: k=int(n/s)+4; o+=a*np.interp(x/s,np.arange(k),r.normal(size=k)) if s<14 else a*__import__('scipy.interpolate',fromlist=['x']).CubicSpline(np.arange(k),r.normal(size=k))(x/s)
    return o
def fogtex(seed,w=2880,h=1080):  # wide soft cloud, tiles sideways
    def f():
        r=R(seed); o=np.zeros((h//6,w//6),np.float32)
        for s,a in((60,1),(28,.55),(13,.28),(6,.12)): q=cv2.GaussianBlur(np.tile(r.normal(size=(h//6,w//6)).astype(np.float32),(1,3)),(0,0),s*1.6,sigmaY=s*.7)[:,w//6:w//3]; o+=a*q/q.std()
        o=(o-o.min())/(o.max()-o.min()); return cv2.resize(o,(w,h),interpolation=cv2.INTER_CUBIC)
    return memo(('fog',seed,w,h),f)
def fog(seed,x): 
    t=fogtex(seed); w=t.shape[1]; x=x%w; i=int(x); f=x-i; ix=(np.arange(W+1)+i)%w; q=t[:,ix]; return q[:,:-1]*(1-f)+q[:,1:]*f
def ridges(seed):
    def f():
        L=[]
        for k in range(6):
            n=2700; z=k/5; y=n1(seed*10+k,n,((620,95-30*z),(210,38),(70,13),(22,5),(7,2.2 if k>2 else 1.0))); base=430+118*k
            if k>=3:          # trees on the near slopes
                r=R(seed*10+k+500); sc=(0,0,0,.45,.9,1.7)[k]; 
                for _ in range(int(520/(1+k-3)/1.1)):
                    c=r.integers(0,n); hh=r.uniform(14,44)*sc; hw=hh*r.uniform(.13,.2); a=np.arange(max(0,int(c-hw)),min(n,int(c+hw)+1)); y[a]=np.minimum(y[a],y[min(n-1,c)]*.25+.75*y[a]-hh*(1-np.abs(a-c)/hw)*(.86+.14*np.sin(a*1.9)))
            L.append((y+base,cv2.GaussianBlur((y+base).astype(np.float32)[None],(0,0),70)[0]))
        return L
    return memo(('rd',seed),f)
def s_mountain(u,S):
    p=S['p']; D=S['D']; k=u/D; sd=p.get('seed',2); L=ridges(sd); li=p.get('light',None); day=(.10+.55*ease(k*.9)) if li is None else li*(.8+.3*k); pan=p.get('pan',.6)
    sky=.10+.72*day*np.exp(-((YY-470)/430)**2)*(.75+.35*np.exp(-((XX-1250)/800)**2)); g=sky*(.86+.28*fog(sd+40,200+u*5)); 
    for i,(y,ys) in enumerate(L):
        z=i/5; off=260+pan*(u-D/2)*(1.0+i*1.7); xs=np.arange(W)+np.clip(off,0,760); yy=np.interp(xs,np.arange(len(y)),y)-(8*i)*k; m=np.clip(YY-yy.astype(np.float32)[None],0,1)
        tone=(.62*day+.03)*(1-z)**1.35+.012; y2=(np.interp(xs,np.arange(len(y)),ys)-(8*i)*k).astype(np.float32)[None]; dep=np.clip((YY-y2+20)/(190+50*i),0,1); f=fog(sd+50+i,900*i+u*(7+4*i)); fl=np.clip(sm(dep)*1.5*(f*2.1-.55),0,1)*(1-.45*z)*(.78*day+.05)
        g=g*(1-m)+m*(tone*(1-.25*dep)+fl)
        if p.get('walk') and i==4:
            qx=520+430*k+0*u; h=np.interp(qx+np.clip(off,0,760),np.arange(len(y)),cv2.GaussianBlur(y.astype(np.float32)[None],(0,0),30)[0])-8*i*k; b=1.5*abs(np.sin(u*1.7)); wx,wy=qx,h-26-b
            fig=np.maximum(sdf(6.5,15,2.4,wx,wy+2),sdf(5,5.5,2,wx+2.2,wy-17)*0) ; body=np.clip((1-sdf(6.5,15,2.4,wx,wy+2))*6+.5,0,1); hd=np.clip((1-sdf(4.6,5.2,2,wx+2.0,wy-18))*4+.5,0,1); hat=np.clip((1-np.maximum(np.abs(XX-wx-2)/(12-0),np.abs(YY-(wy-22+np.abs(XX-wx-2)*.33))/2.6))*4+.5,0,1)
            a=np.maximum(np.maximum(body,hd),hat); g=g*(1-a)+.008*a; g+=.10*day*np.exp(-(((XX-wx-10)/70)**2+((YY-wy)/55)**2))
    return np.clip(g,0,1)
def fbm(seed,sc):
    o=np.zeros((H,W),np.float32)
    for i,(a,b,w) in enumerate(sc): q=cv2.GaussianBlur(R(seed*100+i).normal(size=(H,W)).astype(np.float32),(0,0),sigmaX=a,sigmaY=b); o+=w*q/q.std()
    return (o-o.min())/(o.max()-o.min())
def mouth(seed=3):
    def f():
        th=np.arctan2(YY-560,XX-1010); r=np.hypot((XX-1010)/1.25,(YY-560)*1.05); n=n1(seed,4000,((900,38),(260,24),(80,12),(22,5),(8,2))); n[-400:]=n[-400:]*np.linspace(1,0,400)+n[:400][::-1]*0+np.linspace(0,1,400)*n[0]
        R0=395+np.interp((th+np.pi)/(2*np.pi)*3999,np.arange(4000),n).astype(np.float32); d=r-R0; d=np.where(YY>835+18*np.sin(XX/170)+7*np.sin(XX/47),np.maximum(d,(YY-835)*.8),d); ry=fbm(9,((90,40,1),(44,18,.5),(20,9,.22),(8,4,.07),(3,2,.02))); ry=np.abs(ry-.5)*2; gy,gx=np.gradient(ry); return d,np.clip(.42+gx*26-gy*34+.25*(ry-.4),0,1.3),th
    return memo(('mo',seed),f)
def s_cave(u,S):
    d,rock,th=mouth(); ng=S['p'].get('night'); D=S['D']; k=u/D; out=s_mountain(u+4,dict(p=dict(light=.16+.2*k if ng else .62+.12*k,pan=.5,seed=4),D=D+8,cap=[])); z=1.02+.09*k
    M=np.array([[1/z,0,1010*(1-1/z)],[0,1/z,560*(1-1/z)]],np.float32); w=lambda a:cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT)
    d,rk=w(d),w(rock); m=np.clip(.5-d/3,0,1); L=.30 if ng else .8; rim=np.exp(-np.maximum(d,0)/46)*.42*L+np.exp(-np.maximum(d,0)/210)*.10*L; g=out*m*1.12+(1-m)*rk*rim*(.55+.6*(YY<560))
    if ng: lx,ly=560,905; fl=1+.05*np.sin(u*9)+.05*np.sin(u*5.3+1); q=np.hypot((XX-lx)/1.5,(YY-ly)); g+=(1-m)*(.03+.42*rk)*np.exp(-q/(230*fl))*fl*.75; q2=np.hypot((XX-lx)/.55,(YY-ly+12)); g+=.95*np.exp(-(q2/11)**2)+.20*np.exp(-q/42)
    else: b=np.clip((YY-835)/245,0,1); g+=(1-m)*(YY>835)*.13*np.exp(-((XX-1010)/(420+380*b))**2)*rk*(1-b*.6)
    return np.clip(g,0,1)
def paper(): return V.PAPER()
def s_page(u,S):                  # an empty sheet on dark wood, light from a window moves over it
    k=u/S['D']; n=S['p'].get('lines'); a=.055; cx,cy=960,560; X=(XX-cx)*np.cos(a)+(YY-cy)*np.sin(a); Y=-(XX-cx)*np.sin(a)+(YY-cy)*np.cos(a); persp=1+.00022*(YY-cy); X=X/persp; Y=Y/persp
    e=lambda v,l:np.clip((l-np.abs(v))/1.6+.5,0,1); sheet=e(X,560)*e(Y,318); sh=np.clip((620-np.abs(X-14))/60,0,1)*np.clip((375-np.abs(Y-20))/60,0,1)
    T=memo('pgwood',lambda:cv2.resize(floor_tex()[300:975,100:1300],(W,H),interpolation=cv2.INTER_CUBIC)); fib=memo('pgf',lambda:cv2.GaussianBlur(R(4).normal(size=(H,W)).astype(np.float32),(0,0),1.3)*.03+cv2.GaussianBlur(R(5).normal(size=(H,W)).astype(np.float32),(0,0),40)*1.2)
    q=(XX*.80+YY*.6-(250+330*k)); light=.30+.70*np.clip(.5+q/260,0,1)*np.clip(.5+(1350-q)/420,0,1); lf=cv2.remap(memo('lf',leaf),((XX*.33+20*np.sin(u*.6)+12*np.sin(u*1.3))%690).astype(np.float32),((YY*.42+8*np.sin(u*.8))%690).astype(np.float32),cv2.INTER_LINEAR); light=light*(.62+.38*cv2.GaussianBlur(lf,(0,0),6))
    g=T*.17*light*(1-.55*sh); pg=(.80+fib)*light
    if n:
        r=R(31); ink=memo(('pgl',n),lambda:_columns(n)); show=np.clip((ease(k*1.15)*1.25-(1-(X+520)/1040)*1.05-0*Y)*9,0,1); pg=pg*(1-.93*cv2.remap(ink,(X+560).astype(np.float32),(Y+318).astype(np.float32),cv2.INTER_LINEAR)*show)
    return np.clip(g*(1-sheet)+pg*sheet,0,1)
def _columns(n):                  # marks that look like brush writing from far away, no real characters
    m=np.zeros((636,1120),np.float32); r=R(77)
    for c in range(n):
        x=1120-190-c*172; y=66
        end=560-(150 if c==n-1 else 0)
        while y<end:                   # one 'sign': a running vertical line with a few short crossing strokes
            hh=r.uniform(30,62); q=np.linspace(0,1,70); xx=x+r.normal(0,5)+13*np.sin(q*r.uniform(4,9)+r.uniform(0,6))*(1-.4*q); yy=y+hh*q; w=4.6*(.45+.75*np.abs(np.sin(q*r.uniform(3,6)+r.uniform(0,3))))*np.clip((1-q)*5,.35,1)
            for a_,b_,z in zip(xx,yy,w): cv2.circle(m,(int(a_*8),int(b_*8)),int(z*8*.8),1,-1,cv2.LINE_AA,3)
            for _ in range(r.integers(1,4)):
                l=r.uniform(13,27); px,py=x+r.normal(0,4),y+hh*r.uniform(.05,.85); t=np.linspace(-1,1,40); sl=r.normal(-.16,.12); w=3.7*(.55+.45*np.sin((t+1.1)*2.2)).clip(.3,1.2)
                for a_,z in zip(t,w): cv2.circle(m,(int((px+l*a_)*8),int((py+l*sl*a_+3*a_*a_)*8)),int(z*8*.85),1,-1,cv2.LINE_AA,3)
            y+=hh+r.uniform(5,13)
    return cv2.GaussianBlur(m,(0,0),.9)
def s_path(u,S):                  # a field of grass; a path appears where someone keeps walking
    p=S['p']; D=S['D']; k=u/D; hz=390
    def geo():
        d=np.maximum(YY-hz,1.2); Z=260/d; Xw=(XX-960)*Z/620; return Z,Xw
    Z,Xw=memo('pathgeo',geo); fz=u*.035; Zs=Z+fz; T=memo('grass',lambda:_grass()); fold=lambda v:(2047-np.abs(np.mod(v,4094)-2047)).astype(np.float32); gx=fold(Xw*300+900); gy=fold(Zs*420)
    lod=np.clip((Z-1.3)/4,0,1); t=cv2.remap(T[0],gx,gy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)*(1-lod)*.75+cv2.remap(T[2],gx,gy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)*(1-lod)*.25+cv2.remap(T[1],gx,gy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)*lod; wind=.5+.5*np.sin(Xw*2.2+Z*1.7-u*.9+1.2*np.sin(Z*.8+u*.21)); g=(.13+.30*t)*(.72+.42*wind*np.clip(1.6-Z*.2,0,1))
    c=.42*np.sin(Zs*.55+.5)*np.clip(Z*.28,0,1.4)+.10*np.sin(Zs*1.7); w=.13+.02*np.sin(Zs*5); q=np.abs(Xw-c)/w; r=ease(k*1.25)*p['grow'] if not p.get('full') else 1.
    a=np.exp(-q**4*.9)*r*(.8+.35*t); g=g*(1-.45*a)+a*.50*(.7+.5*t)*(1-.15*lod); fo=np.clip(1-np.exp(-(Z-1.2)*.20),0,1)**1.2; L=.50 if not p.get('lamp') else .10
    if p.get('lamp'): zz=1.0; ld=np.hypot((Xw-c),(np.log(Z)-np.log(.72))*.9); g=g*(.05+1.5*np.exp(-(ld/.62)**2))
    f=fog(61,u*9); g=g*(1-fo)+fo*(L*(.72+.5*f)); sky=L*(.72+.5*f)*(1.05-.35*np.clip((hz-YY)/hz,0,1)); m=np.clip((YY-hz)/14,0,1); g=g*m+sky*(1-m)
    tl=memo('tl',lambda:hz-6-np.abs(n1(71,W,((300,16),(90,9),(30,6),(9,3)))).astype(np.float32)); b=np.clip(YY-tl[None],0,1)*(1-np.clip((YY-hz-3)/20,0,1)); return np.clip(g*(1-.45*b)+b*.45*L*.55,0,1)
def _grass():
    r=R(14); m=np.zeros((2048,2048),np.float32)
    for _ in range(60000):
        x,y=r.uniform(0,2048,2); l=r.uniform(10,30); a=-1.57+r.normal(0,.22); cv2.line(m,(int(x*4),int(y*4)),(int((x+l*np.cos(a))*4),int((y+l*np.sin(a))*4)),float(r.uniform(.25,1)),1,cv2.LINE_AA,2)
    m=m*.8+.15; q=cv2.GaussianBlur(np.tile(r.normal(size=(2048,2048)).astype(np.float32),(1,1)),(0,0),60,borderType=cv2.BORDER_REFLECT); m=np.clip(m*(1+.35*q/q.std()*.5),0,1.2); return cv2.GaussianBlur(m,(0,0),.9),cv2.GaussianBlur(m,(0,0),7),cv2.GaussianBlur(m,(0,0),4)
def figure():                     # a standing person as a soft shadow, long coat, no features
    def f():
        m=np.zeros((900,520),np.uint8); P=np.array([(260,82),(285,91),(298,120),(293,150),(283,168),(292,184),(334,204),(352,262),(366,380),(372,470),(356,474),(346,560),(352,700),(360,846),(170,846),(178,700),(180,560),(166,474),(150,470),(156,380),(168,262),(188,204),(230,184),(239,168),(229,150),(224,120),(237,91)],np.float32)
        q=np.concatenate([P,P[:1]]); t=np.arange(len(q)); from scipy.interpolate import CubicSpline as CS; s=np.linspace(0,len(P),600); c=np.stack([CS(t,q[:,i],bc_type='periodic')(s) for i in(0,1)],1); cv2.fillPoly(m,[(c*8).astype(np.int32)],255,cv2.LINE_AA,3); return m.astype(np.float32)/255
    return memo('fig',f)
def s_shadow(u,S):                # one shadow on a wall that slowly becomes several
    p=S['p']; n=p['n']; D=S['D']; k=u/D; e=ease((u-1.2)/min(14,D*.6)) if n>1 else 0; e=1-e if p.get('back') else e; F=figure()
    wall=memo('wall',lambda:.60+cv2.GaussianBlur(R(6).normal(size=(H,W)).astype(np.float32),(0,0),50)*3.2+cv2.GaussianBlur(R(7).normal(size=(H,W)).astype(np.float32),(0,0),2.2)*.05); fl=1+.018*np.sin(u*1.1)+.012*np.sin(u*2.7)
    light=np.exp(-(((XX-900-60*np.sin(u*.13))/900)**2+((YY-470)/620)**2))*fl; g=wall*light*1.06; r=R(5)
    for i in range(n):
        o=(i-(n-1)/2); sc=(1.02+.05*np.sin(i*2.1)*e+.02*k)*1.02; dx=o*250*e*(1+.05*np.sin(i*3)); lean=(o*.05*e+.012*np.sin(u*.5+i)); bl=5+9*abs(o)*e+4; al=(.93 if n==1 else .93*(1-e)/max(1,n)*1.0+(.86-.16*abs(o))*e if False else .86-.17*abs(o)*e)
        M=np.array([[sc,lean,900+dx-260*sc],[0,sc,1000-846*sc]],np.float32); q=cv2.warpAffine(F,M,(W,H),flags=cv2.INTER_LINEAR); q=cv2.resize(cv2.GaussianBlur(cv2.resize(q,(W//3,H//3),interpolation=cv2.INTER_AREA),(0,0),bl/3),(W,H)); g=g*(1-al*(1 if i==n//2 else min(1,e*1.4))*q)
    fy=np.clip((YY-985)/10,0,1); g=g*(1-.72*fy)
    if p.get('water'):
        hz=700; sx,sy=wt.slopes(swell('calm',u)*1.6+swell('wake',u)*.6); sx=cv2.resize(sx[:220],(W,H-hz),interpolation=cv2.INTER_CUBIC); sy=cv2.resize(sy[:220],(W,H-hz),interpolation=cv2.INTER_CUBIC); d=np.arange(H-hz,dtype=np.float32)[:,None]; q=g.copy(); G=np.zeros_like(g); up=cv2.warpAffine(g,np.array([[.72,0,250],[0,.72,-20]],np.float32),(W,H),borderMode=cv2.BORDER_REPLICATE); G[:hz]=up[:hz]
        G[hz:]=cv2.remap(up[:hz],(XX[hz:]+sx*420).astype(np.float32),np.clip(hz-d*1.5+sy*520,0,hz-1).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)*(.80-.35*d/(H-hz)); g=G
    return np.clip(g,0,1)
def s_fog(u,S):                   # nearly nothing: shapes that never become clear
    k=u/S['D']; a,b,c=fog(81,u*16),fog(82,900-u*11),fog(83,u*24); g=.16+.42*a*b*2; 
    for i in range(5): x=(330+330*i+26*np.sin(i*4)+u*(3+i))%2200-140; vis=np.clip(c[540,min(W-1,max(0,int(x)))]*2.2-.75,0,1)*(.5+.5*np.sin(u*.21+i*2.2))**1; g-=.17*vis*np.exp(-((XX-x-14*np.sin(YY/190+i))/(17+4*i))**2)*np.clip((900-YY)/500,0,1)*np.clip((YY-60)/240,0,1)
    return np.clip(g*(1.0-.25*np.clip((YY-600)/480,0,1)),0,1)
def marks_times(S):
    p=S['p']; n=p['n']; D=S['D']; c=S['cap']
    if p.get('step'): T=np.full(n,1e9); T[0]=c[0][0]+1.6; T[1]=c[1][0]+.4 if len(c)>1 else 5; T[2]=(c[-1][0]+.3) if len(c)>2 else 9; return T
    if p.get('fade'): return np.full(n,-9.)
    if p['run']==1 and n==60: return np.concatenate([[-9,-9,-9],np.linspace(1.2,D*.62,n-3)])
    if p['run']==2: t=[c[0][0]]; T=c[0][0]+4.6*np.linspace(0,1,n)**.55; return T
    return 1+(D-5)*(np.arange(n)/n)**.6
def s_marks(u,S):                 # points of light, one for each
    p=S['p']; n=p['n']; T=marks_times(S); g=np.zeros((H,W),np.float32); k=u/S['D']
    if n<=100:
        r=R(3); cols=12
        for i in range(n):
            a=ease((u-T[i])/.7)
            if a<=0: continue
            x=960+(i%cols-5.5)*118+r.normal(0,5); y=470+(i//cols-2)*118+r.normal(0,5); fl=1.8*np.exp(-max(0,u-T[i])*1.7)
            if p.get('fade'): a*=1-.93*ease((u-2-(i*7%n)*.16*S['D']/14)/3.5)
            x0,x1,y0,y1=int(x-90),int(x+90),int(y-90),int(y+90); q=(XX[y0:y1,x0:x1]-x)**2+(YY[y0:y1,x0:x1]-y)**2; g[y0:y1,x0:x1]+=a*(.80*np.exp(-q/(2*5.6**2))+(.13+.16*fl)*np.exp(-np.sqrt(q)/(17+8*fl)))
        return np.clip(.028+.02*fog(90,u*6)+g,0,1)
    cols={1000:50,10000:172}.get(n,146); m=int(np.searchsorted(T,u)); i=np.arange(m); z=1; dx,dy=1660/cols,810/-(-n//cols); x=130+(i%cols)*dx+dx/2; y=80+(i//cols)*dy+dy/2; r=memo(('mj',n),lambda:R(8).normal(size=(3,n))); x+=r[0,:m]*4.2; y+=r[1,:m]*5.5; b=(.50+.16*r[2,:m]).clip(.15,.95)*(1+1.2*np.exp(-(u-T[:m])*1.5)); sea=.80+.35*np.sin(i/365*2*np.pi)   # the years, as light and dark
    np.add.at(g,(y.astype(int),x.astype(int)),b*sea); q=cv2.GaussianBlur(g,(0,0),1.5)*13; q+=cv2.resize(cv2.GaussianBlur(cv2.resize(g,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),5),(W,H))*6; return np.clip(.022+q,0,1)
def s_still(u,S):                 # very still water, fog, sometimes one stone
    F=swell('calm',u)*.35; g=UP(water(u,F,'moon' if not S['p'].get('stone') else 'window',h=.5,pitch=20,gain=1.0)); f=fog(66,u*7); m=np.clip((430-YY)/430,0,1); g=g*(1-.55*m)+m*.42*(.5+.8*f)*.8
    if S['p'].get('stone'):
        cx,cy=960,560; T=memo('stn',lambda:cv2.GaussianBlur(R(2).normal(size=(H,W)).astype(np.float32),(0,0),3)/.09*.10+cv2.GaussianBlur(R(12).normal(size=(H,W)).astype(np.float32),(0,0),16)/.017*.10); d=sdf(150,58,2.3,cx,cy)+.03*np.sin(XX/23); up=np.clip((1-d)*46+.5,0,1)*(YY<cy+26); ref=np.clip((1-sdf(146,64,2.2,cx+1.2*np.sin(YY/5+u*1.4),cy+44))*9+.5,0,1)*(YY>=cy+20); g=g*(1-.74*ref); nz=np.clip((cy+30-YY)/92,0,1); s=(.05+.46*nz**1.5)*(1+T)*(1-.35*np.abs((XX-cx-30)/150)); g=g*(1-up)+np.clip(s,0,1)*up
        for i in range(3): q=np.hypot((XX-cx)/1.0,(YY-cy-26)/.30)-(165+((u*22+i*95)%285)); g+=.05*np.exp(-(q/5)**2)*np.clip(1-((u*22+i*95)%285)/285,0,1)*(YY>cy+18)*(1-up)
    return np.clip(g,0,1)
def s_gap(u,S):                   # two bright planes and the dark between them
    c=S['cap']; e=ease((u-c[0][0]-1)/7); w=6+120*e+60*ease((u-c[-1][0]+1)/7); T=memo('gpT',lambda:cv2.GaussianBlur(R(21).normal(size=(H,W)).astype(np.float32),(3,0),0) if 0 else cv2.GaussianBlur(R(21).normal(size=(H,W)).astype(np.float32),(0,0),sigmaX=2.5,sigmaY=90)*1.5); cx=960+10*np.sin(u*.2); d=np.abs(XX-cx); L=XX<cx; b1=.62+.2*ease((u-c[1][0])/1.5)-.12*ease((u-c[2][0])/2) if len(c)>2 else .6; b2=.40+.3*ease((u-c[2][0])/1.5) if len(c)>2 else .5
    pl=np.where(L,b1,b2)*(.74+.26*np.exp(-(d-w)/500))*(1+T); m=np.clip((d-w)/2+.5,0,1); deep=.012+.09*np.exp(-((XX-cx)/(w*.7+1))**2)*fog(84,u*10)*e; edge=np.exp(-np.maximum(d-w,0)/5)*.10; return np.clip(pl*m*(.6+.4*np.exp(-((YY-500)/650)**2))+edge*m+deep*(1-m),0,1)
# ---------- ink on paper
def brush(r,pts,wd):              # one brush stroke with dry hair, drawn once into a mask
    m=np.zeros((H,W),np.float32); hair=r.uniform(.55,1.25,26); off=np.linspace(-1,1,26)
    P=np.stack(pts,1); d=np.gradient(P,axis=0); nrm=np.stack([-d[:,1],d[:,0]],1)/(np.hypot(*d.T)[:,None]+1e-6); L=np.linspace(0,1,len(P)); dry=np.interp(L,[0,.45,1],[0,.12,.85])
    for h,o in zip(hair,off):
        Q=P+nrm*(o*wd)[:,None]*.96; nz=np.interp(np.arange(len(P)),np.linspace(0,len(P),40),r.uniform(0,1,40)); on=(nz>dry*h*.9)
        s=0
        for i in range(1,len(P)):
            if on[i]: cv2.line(m,(int(Q[i-1,0]*8),int(Q[i-1,1]*8)),(int(Q[i,0]*8),int(Q[i,1]*8)),float(min(1,.62+.3*h)),max(1,int(wd[i]/9)+1),cv2.LINE_AA,3)
    return cv2.GaussianBlur(m,(0,0),1.0)
def strokes():
    def f():
        o=[]; r=R(41)
        for i in range(26):
            x=np.linspace(330+r.normal(0,14),1590+r.normal(0,16),260); q=np.linspace(0,1,260); y=505+(-20 if i==0 else r.normal(0,72))+(q-.5)*r.normal(0,26)+r.normal(0,8)*np.sin(q*5+r.uniform(0,6))+ (2.4*np.sin(q*55) if i==0 else 0); w=(13+r.normal(0,3))*np.sqrt(np.clip(1-(1-np.clip(q/.03,0,1))**2,.02,1))*(1+.12*np.exp(-((q-.03)/.035)**2))*np.clip((1-q)*7,.12,1)**.5*(1+.13*np.sin(q*7+i)); o.append(brush(r,(x,y),w).astype(np.float16))
        return o
    return memo('strk',f)
def stroke_t(S): r=S['p']['rate']; n0=S['p'].get('start',0); return [(-9 if i<n0 else 1.0+(i-n0)/r) for i in range(26)]
def s_stroke(u,S):                # the same line, again and again
    T=stroke_t(S); r=S['p']['rate']; du=min(1.5,.8/r); st=strokes(); D=np.zeros((H,W),np.float32); done=[i for i in range(26) if u>=T[i]+du]; key=('acc',len(done)); 
    def acc():
        a=np.zeros((H,W),np.float32)
        for i in done: a=1-(1-a*(.95 if len(done)>1 else 1))*(1-.90*st[i].astype(np.float32))
        return a
    if V._c.get('acck')!=key: V._c['acck']=key; V._c['accv']=acc()
    D=V._c['accv']
    for i in range(26):
        if T[i]<=u<T[i]+du: x=300+1330*ease((u-T[i])/du)**.9; D=1-(1-D)*(1-.88*st[i].astype(np.float32)*np.clip((x-XX)/26+.10*np.sin(YY*.9),0,1))
    return paper()*(1-.95*np.clip(D,0,1))
def s_branch(u,S):                # one long branch, a small bird; our own drawing
    def mk():
        r=R(52); q=np.linspace(0,1,900); x=1610-190*q+34*np.sin(q*4.2)-60*q**3; y=1090-880*q; A=brush(r,(x,y),11*(1-q)**.75+1.6+1.4*np.sin(q*21)**2); B=np.zeros((H,W),np.float32); tw=[]
        for t0,a,l in((.30,-2.55,150),(.52,-.75,120),(.70,-2.35,95),(.83,-.95,60)):
            i=int(t0*899); p=np.linspace(0,1,120); tw.append((t0,brush(r,(x[i]+l*p*np.cos(a)+10*np.sin(p*5),y[i]+l*p*np.sin(a)+12*p*p),4.2*(1-p)**.8+.8)))
        i=int(.985*899); bx,by=x[i]+2,y[i]-34; E=lambda cx,cy,a,b,t:cv2.ellipse(B,(int(cx*8),int(cy*8)),(int(a*8),int(b*8)),t,0,360,1,-1,cv2.LINE_AA,3)
        E(bx,by,34,21,-62); E(bx+17,by-31,15,13.5,0); cv2.fillPoly(B,[np.array([(bx+30,by-35),(bx+45,by-29),(bx+30,by-26)],np.float32).__mul__(8).astype(np.int32)],1,cv2.LINE_AA,3); cv2.fillPoly(B,[(np.array([(bx-20,by+16),(bx-34,by+74),(bx-24,by+76),(bx-6,by+22)],np.float32)*8).astype(np.int32)],1,cv2.LINE_AA,3)
        t=cv2.GaussianBlur(r.normal(size=(H,W)).astype(np.float32),(0,0),2.2); B=cv2.GaussianBlur(B,(0,0),1.3)*np.clip(.80+t/t.std()*.13,0,1); B*=1-.55*np.exp(-(((XX-bx-8)/13)**2+((YY-by-6)/17)**2)); return A,tw,B
    A,tw,B=memo('brn',mk); k=ease(u/9.5)*1.02; yy=1090-880*k; m=np.clip((YY-yy)/14,0,1); D=A*m
    for t0,b in tw: a=ease((u-9.5*t0**.6-1.2)/2.2); D=np.maximum(D,b*np.clip(a*1.5-np.abs(YY-(1090-880*t0))/160+.2,0,1)*(a>0))
    D=np.maximum(D,B*ease((u-9.8)/2.5)); return paper()*(1-.95*np.clip(D,0,1))
def s_nine(u,S):                  # stones laid down one after another
    n=S['p'].get('n',9); D=S['D']; g=memo('sand',lambda:.115+.05*cv2.GaussianBlur(R(1).normal(size=(H,W)).astype(np.float32),(0,0),1.1)+cv2.GaussianBlur(R(2).normal(size=(H,W)).astype(np.float32),(0,0),70)*2.2).copy(); lx=np.exp(-(((XX-640-260*u/D)/900)**2+((YY-330)/620)**2)); g=g*(.45+2.3*lx); r=R(6); tx=memo('stT',lambda:cv2.GaussianBlur(R(3).normal(size=(H,W)).astype(np.float32),(0,0),2.5)/.11*.10); c=S['cap']
    for i in range(n):
        if n==9: x=330+158*i; y=520+34*np.sin(i*1.9); a,b=56+r.normal(0,8),40+r.normal(0,4); T=c[0][0]+1+i*.62
        else: x=960+(i%7-3)*205+r.normal(0,13); y=300+(i//7)*205+r.normal(0,13); a,b=42+r.normal(0,8),31+r.normal(0,5); T=1+i*.45
        e=ease((u-T)/.9)
        if e<=0: continue
        rs=(1-e)*0; x0,x1,y0,y1=int(max(0,x-130)),int(min(W,x+150)),int(max(0,y-110)),int(min(H,y+140)); X,Y=XX[y0:y1,x0:x1],YY[y0:y1,x0:x1]; t=r.uniform(-.4,.4); q=lambda dx,dy,s:(np.abs(((X-x-dx)*np.cos(t)+(Y-y-dy)*np.sin(t))/(a*s))**2.3+np.abs((-(X-x-dx)*np.sin(t)+(Y-y-dy)*np.cos(t))/(b*s))**2.3)**(1/2.3)
        z=g[y0:y1,x0:x1]; z=z*(1-.78*e*np.clip((1.28-q(12,15,1.0))*2.4,0,1)); d=q(0,0,1); m=np.clip((1-d)*a*.8+.5,0,1)*e; nz=np.sqrt(np.clip(1-d**2,0,1)); nx=-(X-x)/a; ny=-(Y-y)/b; sh=np.clip(.42*nz+.42*nx+.62*ny,0,1); lit=(.045+.62*sh)*(1+tx[y0:y1,x0:x1])
        if n==9 and i==S['p'].get('hi',6): w=ease((u-c[-1][0]+2.5)/2); lit=lit*(1-.0*w)+w*.30*nz; 
        elif n==9: lit=lit*(1-.55*ease((u-c[-1][0]+2.5)/2))
        z=z*(1-m)+lit*(.5+.7*lx[y0:y1,x0:x1])*m; g[y0:y1,x0:x1]=z
    return np.clip(g,0,1)
def s_point(u,S):                 # the brush comes down and leaves one black point
    c=S['cap']; tc=next((a for a,b,s in c if s.startswith('The brush')),3); t=tc+2.2; h=170*(1-ease((u-tc+2.6)/4.6))+150*ease((u-t-1.8)/3); up=ease((u-t-1.8)/3); r0=26*ease((u-t)/1.5)+22*(1-np.exp(-max(0,u-t)*.12)); g=paper().copy(); cx,cy=900,585
    if r0>.5: e=memo('ptn',lambda:n1(19,3600,((900,.07),(260,.035),(60,.012),(12,.006)))); th=(np.arctan2(YY-cy,XX-cx)+np.pi)/(2*np.pi)*3599; d=np.hypot(XX-cx,(YY-cy)*1.05)/(1+np.interp(th,np.arange(3600),e).astype(np.float32)); a=np.clip((r0-d)/2.4+.5,0,1); hal=np.exp(-np.maximum(d-r0,0)/(5+.22*max(0,u-t)))*.42; g=g*(1-.97*np.maximum(a,hal))
    # brush: bamboo stem and dark hair, leaning, its shadow meets it on the paper
    if u>tc-3.2 and up<.999:
        an=.42; ox,oy=cx+h*.55,cy-h*1.6-up*420; X=(XX-ox)*np.cos(an)+(YY-oy)*np.sin(an); Y=(XX-ox)*np.sin(an)*-1*-1-(YY-oy)*np.cos(an) if 0 else (XX-ox)*np.sin(an)-(YY-oy)*np.cos(an)
        sx,sy=cx+h*1.5+12+up*300,cy+h*.35-up*100; an2=1.02; X2=(XX-sx)*np.cos(an2)+(YY-sy)*np.sin(an2); Y2=(XX-sx)*np.sin(an2)-(YY-sy)*np.cos(an2); ws=np.where(Y2<120,30*np.clip(Y2/120,0,1)**.7*np.clip(1.25-Y2/420,0,1),17.); bl=5+h*.10; sh=np.clip((ws-np.abs(X2))/bl+.5,0,1)*(Y2>-4)*np.clip((900-Y2)/300,0,1); g=g*(1-.34*sh*(1-up))
        wd=np.where(Y<150,33*np.clip(Y/105,0,1)**.62*np.where(Y>105,1-.28*(Y-105)/45,1),21.); m=np.clip((wd-np.abs(X))/1.5+.5,0,1)*(Y>-1); q=X/np.maximum(wd,1); hair=.035+.07*np.exp(-((q+.35)/.28)**2)*(.7+.3*np.sin(X*1.9)); st=(.30+.42*np.sqrt(np.clip(1-(q+.25)**2,0,1)))*(1-.5*np.exp(-((Y-155)/4)**2)-.35*np.exp(-((Y%300-20)/3)**2)*(Y>200)); g=g*(1-m)+m*np.where(Y<150,hair,st)
    return np.clip(g,0,1)
V.SC.update(mountain=s_mountain,cave=s_cave,page=s_page,path=s_path,shadow=s_shadow,fog=s_fog,marks=s_marks,still=s_still,gap=s_gap,stroke=s_stroke,branch=s_branch,nine=s_nine,point=s_point)
V.TONE.update(page='wood',stroke='paper',branch='paper',point='paper')
SC,TONE=V.SC,V.TONE
