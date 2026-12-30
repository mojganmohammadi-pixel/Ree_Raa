# New pictures for episode 9: bowl, wheel, sign, clouds, puddle, edge, atwin, polish, cutcard, white, quiet, drift.
import sys; sys.path.insert(0,'/tmp/w/ep8')
import vis8 as V8
from vis8 import *
sm=lambda x:np.clip(x,0,1)
el=lambda X,Y,a,b:np.hypot(X/a,Y/b)
def winlight(X,Y,w=1.,h=1.):      # window with four panes, X,Y in -1..1
    p=sm((w-np.abs(X))*40)*sm((h-np.abs(Y))*40); return p*(1-sm((.045-np.abs(X))*40))*(1-sm((.05-np.abs(Y))*40))
def bowl(u,S,z=1.,cx=960.,cy=470.):
    p=S['p']; D=S['D']; ev=p.get('eve',0); f0,f1_=p.get('fill',(0,0)); lt=1.-.45*ev; g=np.zeros((H//2,W//2),np.float32); X=(hX-cx)/z; Y=(hY-cy)/z; A,B=340.,92.; hz=-75.
    wl=(.13+.02*WL())*lt*(.55+.75*np.exp(-np.hypot((hX-520)/760,(hY-160)/520)**2)); gy=nz('grain',31,((2.2,90,1),(1.1,34,.5),(26,160,.5))); Zt=330/np.maximum(Y-hz+60,8); gr=nat(gy,(Y-hz)*1.5+17*np.sin(X/700+.4),X*.5+300); tb=(.27+.035*gr)*lt*(.55+.65*np.exp(-np.hypot((hX-700)/900,(hY-620)/420)**2)); pk=np.minimum(np.abs(Y-148),np.abs(Y-395)); tb=tb*(1-.55*np.exp(-(pk/2.2)**2)); fl=sm((Y-hz)*z/2+.5); g=wl*(1-fl)+tb*fl
    sh=sm(1.08-el(X-150,Y-262,330,62))**.8; g=g*(1-.62*sh*fl)
    # the body, turned by hand
    H_=262.; t=sm(Y/H_); w=A*np.sqrt(np.clip(1-(t*.96)**2.6,0,1))*(1-.0*t); w=np.maximum(w,122*(t>.90)); yf=Y-B*.99*np.sqrt(np.clip(1-(X/A)**2,0,1))*0; foot=22*np.sqrt(np.clip(1-(X/122)**2,0,1)); body=sm((w-np.abs(X))*z/2+.5)*(Y>0)*sm((H_-16+foot-Y)*z/2+.5); nx=np.clip(X/np.maximum(w,1),-1,1); di=np.clip(-.62*nx+.58*np.sqrt(1-nx*nx)-.42*(t-.35),0,1); tr=nz('clay',33,((40,2.,1),(9,1.2,.7),(3,3,.5))); tx=nat(tr,X*.8+500,Y*2.1+np.abs(X)*.02); c=(.075+.47*di*lt)*(1+.075*tx); c=c+.05*lt*sm(nx-.75)*2; g=g*(1-body)+body*c
    # rim and inside
    e=el(X,Y,A,B); an=np.arctan2(Y/B,X/A); ch=np.exp(-((an-.92)/.045)**2)*.030; rimo=sm((1-ch-e)*150+.5); ei=el(X,Y+1,A-13,B-5); inn=sm((1-ei)*150+.5); g=g*(1-rimo)+rimo*(.40*lt+.20*lt*np.cos(an+2.4)+.09*lt); d=sm(1-ei); ins=(.10+.30*sm(.5+.62*X/A+.35*Y/B)*sm(1.25-d*.55))*lt*(1+.05*tx); 
    if p.get('glow'): k=ease((u-1.5)/5)*p['glow']; g=g*(1-.55*k); ins=ins*(1-k)+k*(.62+.36*np.exp(-(el(X,Y,A*.6,B*.6))**2)+.04*np.sin(u*.7)); g=g+k*.20*np.exp(-np.hypot(X/330,(Y+40)/170)**2)*(Y<B)*(1-inn)
    g=g*(1-inn)+inn*ins; f=f0 if f0==f1_ else f0+(f1_-f0)*ease((u-p.get('t0',2.))/6.5)
    if f>.02:
        a=(A-13)*(.62+.33*f); b=a*(B-5)/(A-13); y0=(1-f)*62+6; q=el(X,Y-y0,a,b); m=sm((1-q)*120+.5)*inn; dst=u-p.get('t0',2.)-6.5 if f0!=f1_ else 99; am=.055*np.exp(-max(dst,0)/3.2) if u>p.get('t0',2.) or f0==f1_ else 0; rp=am*np.sin(q*26-u*7)*np.exp(-q*1.2)+.004*np.sin(q*9-u*1.3); wx=(X-30)/(a*.36)+rp*9+.05*np.sin(Y*.11+u*.8)*am*8; wy=(Y-y0+2)/(b*.46)+rp*14; wa=.075*lt+.10*lt*sm(-X/A*.6+.4)+.10*np.abs(rp)*8*lt; wa=wa+winlight(wx-.10*wy,wy)*(.92 if not ev else .80)*(1-.0*f); g=g*(1-m)+m*wa+m*.35*lt*np.exp(-((1-q)*a/2.2)**2)
        if f0!=f1_:
            on=ease((u-p.get('t0',2.)+.9)/.6)*(1-ease((dst+.6)/.5))
            if on>0: tp=hY<cy+(y0+8)*z; wd=(7+2.4*np.sin(hY*.021-u*9)+1.2*np.sin(hY*.05-u*15))*z; dx=hX-(cx-62*z+3*np.sin(hY*.012-u*5)); st=np.exp(-(dx/wd)**2)*tp*on; g=g*(1-.55*st)+st*(.34+.42*np.exp(-((dx+3)/3.2)**2))*lt
    return g
def s_bowl(u,S): z=S['p'].get('z',(1.06,1.16)); return UP(sm(bowl(u,S,z[0]+(z[1]-z[0])*sm(u/S['D']),960,S['p'].get('cy',478))).astype(np.float32))
def s_wheel(u,S):                 # thirty spokes and the hole in the middle
    X=hX-960;Y=hY-545;r=np.hypot(X,Y);a=np.arctan2(Y,X)+u*.13; bg=.56+.30*cv2.resize(fog(191,u*8),(W//2,H//2))-.10*(hY/H); ring=lambda r0,w,s=1.6:sm((w-np.abs(r-r0))/s+.5); sp=np.abs((a*30/(2*np.pi))%1-.5)*2*np.pi*r/30; m=np.maximum(ring(436,25),ring(118,30)); m=np.maximum(m,sm((6.5+4*sm((230-r)/110)-(np.pi*r/30-sp))/1.6+.5)*(r>100)*(r<430)); c=.055+.05*sm(-(X+Y)/600)+.10*np.exp(-((r-458)/3)**2)*sm(-(X+Y)/500)+.10*np.exp(-((r-146)/3)**2)*sm(-(X+Y)/160); k=ease((u-3)/4); g=bg*(1-.38*k*(r>88)); g=g+k*.22*np.exp(-(r/86)**4)+k*.07*np.exp(-np.maximum(r-88,0)/60); return UP(sm(g*(1-m)+m*c).astype(np.float32))
def ink(ch,size=640,dy=20):
    from PIL import Image,ImageDraw,ImageFont
    im=Image.new('L',(W,H),0); f=ImageFont.truetype('/tmp/w/fnt/package/400Regular/YujiBoku_400Regular.ttf',size); d=ImageDraw.Draw(im); n=len(ch); st=size*1.0; y0=H/2-(n-1)*st/2-dy
    for i,c in enumerate(ch): b=d.textbbox((0,0),c,font=f); d.text((W/2-(b[0]+b[2])/2,y0+i*st-(b[1]+b[3])/2),c,font=f,fill=255)
    m=np.asarray(im,np.float32)/255; r=fbm(201,((3,26,1),(1.2,8,.7),(40,40,.5))); r=(r-r.mean())/r.std(); return sm(soft(m,1.0)*(1.02+.035*np.clip(r-.9,-3,.0)))
def s_sign(u,S):
    p=S['p']; m=memo('ink'+p['ch'],lambda:ink(p['ch'],p.get('size',640),p.get('dy',20))); D=S['D']; n=np.where(m.max(1)>.2)[0]; ya,yb=n[0]-40,n[-1]+60; k=(ya+(yb-ya)*ease((u-p.get('t',1.2))/3.6)*1.12); w=sm((k-YY+26*np.sin(XX/60)-.12*np.abs(XX-960))/46); o=1-p.get('out',0)*ease((u-D+4.2)/3.4); bl=m*w*o; z=1+.05*u/D; g=PAPER()*1.; g=g*(1-.90*bl); M=np.array([[z,0,960*(1-z)],[0,z,520*(1-z)]],np.float32); return cv2.warpAffine(sm(g).astype(np.float32),M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def clouds(u,k,dark=0.,seed=0):   # k = how open the sky is
    hz=1130.; Z=330/np.maximum(hz-hY,20); Xw=(hX-960)*Z/420; N=nz('cld',41,((130,95,1),(52,40,.62),(21,17,.34),(8,7,.17),(3,3,.07))); q=lambda ox,oy:nat(N,Xw*430+900+u*9+ox+seed*317,Z*560+u*3.5+oy+seed*131); d=q(0,0); thr=-1.35+3.1*k; c=sm((d-thr)/1.15); lx=np.exp(-np.hypot((hX-1230)/640,(hY-330)/420)**2); e=q((1230-960)*.05,-22); s=np.clip((e-d)*.55,-.35,.35); sky=.60-.24*(1-hY/H)+.34*lx; body=.50-.22*sm((d-thr-.6)/1.8)+.20*s+.18*lx; rim=np.exp(-((c-.34)/.20)**2)*(.10+.34*lx)*(.3+.7*k); g=sky*(1-c)+c*body*(1-.55*dark)+rim; return g*(1-.25*dark)
def s_clouds(u,S): p=S['p']; a,b=p['k']; k=a+(b-a)*ease(u/S['D']); return UP(sm(clouds(u+p.get('s',0),k,p.get('dark',0),p.get('seed',0))).astype(np.float32))
def s_puddle(u,S):                # in the fog a puddle and an ocean look the same
    hz=430.; Z=260/np.maximum(hY-hz,3); N=nz('pud',51,((60,7,1),(26,3.4,.6),(9,1.6,.3))); r=nat(N,(hX-960)*Z*.9+600+u*14,Z*330-u*10); r2=nat(N,(hX-960)*Z*.7+200-u*9,Z*250+u*6+40); f=1-np.exp(-np.clip(Z-.38,0,9)*1.15); g=.40+.055*(r+r2)*np.exp(-Z*.35)-.10*sm((hY-700)/400); fg=.60+.16*cv2.resize(fog(193,u*16),(W//2,H//2)); w=sm((hY-hz)/50); f=np.where(hY>hz,sm(f),1.); g=g*(1-f)+fg*f; dr=.22*sm(cv2.resize(fog(195,-u*24+300),(W//2,H//2))*1.6-.55); return UP(sm(g*(1-dr)+.68*dr).astype(np.float32))
def s_edge(u,S):                  # what we know, and its edge
    D=S['D']; r=R(211); n=240; q=np.sqrt(r.uniform(0,1,n))*470; a=r.uniform(0,6.283,n); x=960+q*np.cos(a)*1.22; y=520+q*np.sin(a)*.98; Rr=20+430*ease(u/(D*.72)); g=.022+.02*cv2.resize(fog(197,u*5),(W//2,H//2)); e=np.hypot((hX-960)/1.22,(hY-520)/.98); g=g+.15*sm((Rr-e)/90)*(1-.4*sm(e/500)); wob=8*np.sin(np.arctan2(hY-520,hX-960)*5+u*.5); g=g+.26*np.exp(-((e-Rr-24-wob)/5)**2)*ease((u-D*.35)/4)+.07*np.exp(-np.maximum(e-Rr-24-wob,0)/26)*(e>Rr+24+wob)*ease((u-D*.35)/4); g=np.ascontiguousarray(g).astype(np.float32)
    for i in range(n):
        o=sm((Rr-q[i])/40)
        if o<=0: continue
        xi,yi=int(x[i]/2),int(y[i]/2); R_=9
        if R_<xi<W//2-R_-1 and R_<yi<H//2-R_-1: yy,xx=np.mgrid[-R_:R_+1,-R_:R_+1]; g[yi-R_:yi+R_+1,xi-R_:xi+R_+1]+=o*(.5+.3*np.sin(u*.9+i))*np.exp(-(xx*xx+yy*yy)/(2.+3*(i%5==0)))
    return UP(sm(g))
def s_atwin(u,S):                 # somebody you know, at the window
    D=S['D']; t=capt(S,'something in him',D*.62); k=ease((u-t+.5)/5); g=.075+.012*WL(); fl=sm((hY-905)/2+.5); g=g*(1-fl)+.055*fl; sky=.44+.30*cv2.resize(fog(199,u*9),(W//2,H//2)); w=box(640,1280,150,740); fr=np.maximum(box(952,968,150,740),box(640,1280,420,434)); g=g*(1-w)+w*sky; g=g*(1-fr)+.05*fr; g=g+(1-w)*.10*np.exp(-np.hypot((hX-960)/560,(hY-450)/430)**2); g=g+fl*.16*np.exp(-np.hypot((hX-960)/300,(hY-1010)/90)**2)
    sc=.95; F=figure(); m=cv2.resize(cv2.warpAffine(F,np.array([[sc,.006*np.sin(u*.5),1085-260*sc],[0,sc,1010-846*sc]],np.float32),(W,H),flags=cv2.INTER_AREA),(W//2,H//2),interpolation=cv2.INTER_AREA)
    ins=.030; g=g*(1-m)+m*ins
    if k>0: st=memo('ast',lambda:_stars()); g=g+m*k*(st*(.55+.25*np.sin(u*1.1+hX*.02))+.10*cv2.resize(fog(203,u*12),(W//2,H//2)))
    return UP(sm(g).astype(np.float32))
def _stars():
    r=R(217); g=np.zeros((H//2,W//2),np.float32)
    for i in range(900): g[r.integers(0,H//2),r.integers(0,W//2)]=r.uniform(.3,1)**2*6
    return cv2.GaussianBlur(g,(0,0),1.0)
def s_polish(u,S):                # a dull round of metal, until it shows the sky
    D=S['D']; X=hX-960;Y=hY-530;r=np.hypot(X,Y); pr=S['p'].get('k',(0,1)); a,b=pr; g=.060+.02*WL()+.03*np.exp(-r/700); ds=sm((372-r)/1.6+.5); sh=sm(1.12-np.hypot(X-26,Y-34)/372)*3; g=g*(1-.55*sm(sh))
    k=a+(b-a)*sm((u-1)/(D-4)); T=np.linspace(0,1,200); K=memo(f'pol{a}{b}',lambda:_wipe()); w=sm((k*1.12-K)*12); sky=clouds(u*.8+20,.46)[::1]; sky=cv2.flip(cv2.resize(sky.astype(np.float32),(W//2,H//2)),1); dull=.20+.045*nat(nz('dul',61,((30,30,1),(8,8,.7),(2,2,.4))),hX*.8,hY*.8)+.07*sm(.5-(X+Y)/900); c=dull*(1-w)+w*(sky*.95+.04); ph=30*np.sqrt(k*2.6); rr=330*k**.62; px,py=rr*np.cos(ph),rr*np.sin(ph)*.92; cl=np.exp(-(np.hypot(X-px,Y-py)/86)**4)*sm((u-.5)/1.)*(1-ease((u-D+3)/1.5)); c=c*(1-.62*cl)+.02*cl; g=g*(1-ds)+ds*c; g=g+(.30+.35*sm(-(X+Y)/500))*np.exp(-((r-376)/5)**2); return UP(sm(g).astype(np.float32))
def _wipe():
    K=np.full((H//2,W//2),2.,np.float32)
    for k in np.linspace(0,1,1100): ph=30*np.sqrt(k*2.6); rr=330*k**.62; px,py=rr*np.cos(ph),rr*np.sin(ph)*.92; d=np.hypot(hX-960-px,hY-530-py); K=np.where((d<92)&(K>1.5),k,K)
    K=np.minimum(K,1.); return cv2.GaussianBlur(K,(0,0),7)
def brpic(): return memo('v9br',lambda:np.asarray(SC['branch'](60.,dict(p={},D=20.,cap=[])),np.float32))
def s_cutcard(u,S):               # cut away the empty paper and everything is gone
    D=S['D']; b=brpic(); k=ease((u-2.2)/(D*.55)); x0=1170*k; x1=W-(W-1665)*k; y0=0+36*k; y1=H-36*k; m=sm((XX-x0)/2+.5)*sm((x1-XX)/2+.5)*sm((YY-y0)/2+.5)*sm((y1-YY)/2+.5); dx=-455*k; bg=PAPER()*.0+.10+.03*(1-np.hypot((XX-960)/1300,(YY-540)/800)); im=b*m; sh=soft(m.astype(np.float32),16); M=np.array([[1,0,dx],[0,1,0]],np.float32); mm=cv2.warpAffine(m.astype(np.float32),M,(W,H),borderMode=cv2.BORDER_REPLICATE if k==0 else cv2.BORDER_CONSTANT); ii=cv2.warpAffine(im.astype(np.float32),M,(W,H)); ss=cv2.warpAffine(sh,np.array([[1,0,dx+12],[0,1,14]],np.float32),(W,H)); return sm(bg*(1-.7*ss)*(1-mm)+ii)
def s_white(u,S):                 # the white of the paper is morning air
    D=S['D']; b=brpic(); k=ease((u-1)/(D*.6)); f=fog(205,u*20); rd=memo('v9rd',lambda:_ridge()); a=k*(.16*(f-.5)-.10*rd[0]*(1-.7*f)-.055*rd[1]); ln=0; base=PAPER(); return sm(b+a*sm(b/base*1.4-.4))
def _ridge():
    x=XX[0]; o=[]
    for s,y,a in((221,800,150),(223,690,210)):
        r=R(s); q=sum(r.uniform(.4,1)*np.sin(x/w+r.uniform(0,6))*w for w in(420,190,83,37,15))/480; e=y+a*q; m=sm((YY-e[None])/3+.5)*np.exp(-np.maximum(YY-e[None],0)/170); o.append(soft(m.astype(np.float32),2))
    return o
def s_quiet(u,S):                 # nearly nothing: a little light on a wall
    b=S['p'].get('b',0); D=S['D']; lv=.115+.02*np.sin(u*.21); X=hX-980-u*1.6; Y=hY-470-.20*X; wn=memo('v9qw',lambda:0); w=winlight(X/235,Y/270); w=cv2.GaussianBlur(w.astype(np.float32),(0,0),7); lf=sm(.5+.8*nat(nz('lvs',71,((34,20,1),(12,9,.6))),hX*.9+22*np.sin(u*.45)+12*np.sin(u*.9+1),hY*.9+9*np.sin(u*.6))); g=.030+.008*WL()+.02*np.exp(-np.hypot((hX-960)/800,(hY-500)/500)**2); g=g+w*lv*(1-(.55*b)*lf); return UP(sm(g).astype(np.float32))
def s_drift(u,S):                 # everybody walks a little to one side; the middle stays empty
    D=S['D']; g=.045+.03*cv2.resize(fog(207,u*6),(W//2,H//2)); k=sm((u-.8)/(D-3)); P=[(-1.0,.9),(.8,1.),(-.55,.8),(.5,.92),(1.3,.86),(-1.5,.95),(.27,.75),(-.28,.88)]; v=np.linspace(0,1,120); im=np.zeros((H//2,W//2),np.float32); s=8
    c=np.exp(-((hX-960)/2.2)**2)*(hY>90)*(hY<985)*(.5+.5*((hY//22)%2)); g=g+c*(.10+.34*ease((u-D*.62)/4))
    for j,(d,sp) in enumerate(P):
        n=max(2,int(120*k*sp)); y=970-880*v; x=960+d*430*v**2.1; pts=np.stack([x/2,y/2],1)[:n]; cv2.polylines(im,[np.round(pts*s).astype(np.int32)],False,.26,1,cv2.LINE_AA,3); q=np.hypot(hX-x[n-1],hY-y[n-1]); g=g+.9*np.exp(-(q/11)**2)+.15*np.exp(-q/40)
    return UP(sm(g+im).astype(np.float32))
V.SC.update(bowl=s_bowl,wheel=s_wheel,sign=s_sign,clouds=s_clouds,puddle=s_puddle,edge=s_edge,atwin=s_atwin,polish=s_polish,cutcard=s_cutcard,white=s_white,quiet=s_quiet,drift=s_drift)
V.TONE.update(bowl='wood',sign='paper',cutcard='wood',white='paper')
SC,TONE=V.SC,V.TONE
