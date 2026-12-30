# New pictures for episode 2: iron and sparks, whetstone, a stone that becomes light, a pattern that closes, all the sheets against the window.
import sys; sys.path.insert(0,'/tmp/w/ep1'); sys.path.insert(0,'/tmp/w/ep6')
import vis1 as V1
from vis1 import *
def blows(S): return np.arange(1.3,S['D']-1.2,2.35)
def s_forge(u,S):                 # a bar of iron in the dark; every blow throws a few sparks
    B=blows(S); cold=S['p'].get('cold'); r0=memo('ir',lambda:fbm(23,((60,3,1),(14,2,.6),(4,1.5,.3)))); j=int(np.searchsorted(B,u))-1; dt=u-B[j] if j>=0 else 99; hit=np.exp(-dt*3.2) if not cold else 0; sh=3.0*np.exp(-dt*9)*np.sin(dt*70) if not cold else 0
    cx,cy=960,560+sh; d=sdf(470,46,5,cx,cy)+.05*(r0-.5); m=np.clip((1-d)*40+.5,0,1); heat=(.50+.10*np.sin(u*.7)) if not cold else .16+.03*np.sin(u*.5); hx=np.exp(-((XX-cx-60)/330)**2); edge=np.clip(1-np.abs(YY-cy)/52,0,1)**.5
    bar=(.035+heat*hx*(.45+.75*r0)*(.55+.45*edge)*(1+.75*hit)); top=np.exp(-((YY-cy+44)/7)**2)*.16*np.clip((1-np.abs(XX-cx)/480)*8,0,1); g=.014+.05*fog(91,u*9)*np.exp(-((YY-560)/420)**2)+(.16*heat+.20*hit)*np.exp(-np.hypot((XX-cx-60)/520,(YY-cy)/250)*1.5); an=np.clip((YY-612)/3,0,1)*np.clip((720-YY)/80+.0,0,1); g=g*(1-.5*an)+an*(.05+.16*heat*np.exp(-((XX-cx-60)/300)**2))*(.8+.4*r0); g=g*(1-m)+bar*m+top*(1-an)
    if not cold:
        S1=np.zeros((H,W),np.uint8); 
        for q in range(max(0,j-0),j+1):
            r=R(900+q); n=120; a=r.uniform(-np.pi*.97,-np.pi*.03,n); v=r.gamma(2.2,230,n); L=r.uniform(.5,1.9,n); t=u-B[q]; ox=cx+60+r.normal(0,70,n)
            for k in range(n):
                if t>=L[k]: continue
                f=lambda tt:(ox[k]+v[k]*np.cos(a[k])*tt*(1-.18*tt),cy-44+v[k]*np.sin(a[k])*tt+430*tt*tt); x0,y0=f(max(0,t-.022)); x1,y1=f(t); cv2.line(S1,(int(x0*8),int(y0*8)),(int(x1*8)+1,int(y1*8)+1),float(255*(1-t/L[k])**.8),3 if k%3==0 else 2,cv2.LINE_AA,3)
        q=S1.astype(np.float32)/255; g+=q*1.1+cv2.GaussianBlur(q,(0,0),8)*2.4
    return np.clip(g,0,1)
def s_whet(u,S):                  # wet stone, one edge of steel going slowly back and forth
    cl=S['p'].get('close'); z=1.35 if cl else 1.; T=memo('wst',lambda:fbm(27,((26,26,1),(7,7,.7),(1.6,1.6,.55)))); tl=memo('wtl',lambda:cv2.resize(floor_tex()[300:975,100:1300],(W,H),interpolation=cv2.INTER_CUBIC)); an=-.075; X=((XX-960)*np.cos(an)+(YY-575)*np.sin(an))/z; Y=(-(XX-960)*np.sin(an)+(YY-575)*np.cos(an))/z
    sun=np.exp(-(((XX-1250-60*u/S['D'])/760)**2+((YY-250)/560)**2)); g=.13*tl*(.35+1.5*sun); sh=np.clip((1-np.maximum(np.abs(X-14)/690,np.abs(Y-26)/178))*9+.3,0,1); g=g*(1-.75*sh); top=np.maximum(np.abs(X)/660,np.abs(Y)/140); m=np.clip((1-top)*150+.5,0,1); wet=.10+.20*T+.10*sun; sl=fog(93,300+u*3)
    gl=np.clip((.55-np.abs(T-.5-.10*np.sin(X/210+u*.35)*np.sin(Y/70)))*2-.62,0,1)*sun; st=wet*(.7+.5*sun)+.55*gl*sl**1.5; side=np.clip((np.abs(X)<660)*(Y>140)*(Y<176),0,1)*1.; g=g*(1-side)+side*(.055+.05*T)*(1+sun); g=g*(1-m)+st*m
    ph=np.sin(u*1.45); bx=150*ph; by=-14+9*np.cos(u*1.45); a2=1.18; X2=(X-bx)*np.cos(a2)+(Y-by)*np.sin(a2); Y2=-(X-bx)*np.sin(a2)+(Y-by)*np.cos(a2); w=np.clip((np.minimum(X2+250,300-X2-.0*Y2))/2+.5,0,1)*np.clip((66-np.abs(Y2))/1.6+.5,0,1); shb=np.clip((np.minimum(X2+262,316-X2))/22+.3,0,1)*np.clip((82-np.abs(Y2-10))/20,0,1); g=g*(1-.6*shb)
    be=Y2<-28; steel=np.where(be,.60+.32*np.exp(-((X2-120*ph)/110)**2),.26+.10*np.sin(Y2/9+T*2)*.25+.20*np.exp(-((X2+90*ph-40)/170)**2)); steel=steel*(.55+.65*sun)+.06*(T-.5); hd=np.clip((X2-215)/2,0,1); steel=steel*(1-hd)+hd*(.10+.16*sun*np.exp(-((Y2+22)/26)**2)); g=g*(1-w)+w*steel
    ln=np.exp(-((Y2+66)/2.2)**2)*(np.abs(X2)<230)*(.35+.5*np.exp(-((X2-160*ph)/90)**2)); g+=ln*.8
    return np.clip(g,0,1)
def s_lift(u,S):                  # a heavy stone; the water slowly carries it
    p=S['p']; k=u/S['D']; h=p['a']+(p['b']-p['a'])*ease(k*1.1); cy=695-300*h+7*h*np.sin(u*.8); a,b=205-40*h,142-30*h; T=memo('lsT',lambda:fbm(33,((40,28,1),(14,10,.5),(4,3,.25)))); lv=(700-360*ease(h*1.5)) if p['b']>.1 else 760; rays=.5+.5*np.sin(XX/130+YY/420+u*.25+1.3*np.sin(XX/310-u*.17)); g=.05+.20*np.exp(-((YY-200)/420)**2)*(.6+.7*rays*h)+.05*fog(95,u*8); fl=np.clip((YY-812)/90,0,1); g=g*(1-.65*fl)+fl*.05*(T+.5)
    sh=np.exp(-(((XX-960)/(a*(1.25+.8*h)))**2+((YY-835)/(26+22*h))**2)); g*=1-(.85-.55*h)*sh; X,Y=(XX-960)/a,(YY-cy)/b; t=.06*np.sin(u*.33)*h; X,Y=X*np.cos(t)+Y*np.sin(t),-X*np.sin(t)+Y*np.cos(t); d=(np.abs(X)**2.5+np.abs(Y)**2.3)**(1/2.4)+.06*(T-.5)+.03*np.sin(3*np.arctan2(Y,X)+1); m=np.clip((1-d)*a*.55+.5,0,1); nz=np.sqrt(np.clip(1-d**2,0,1)); s=np.clip(.30*nz-.55*Y*nz**.5+.16*X,0,1); st=.02+(.42+.20*h)*s*(.55+.9*T)+.05*np.clip(d-.75,0,1)*4*h*rays; g=g*(1-m)+st*m
    if p['b']>.1:
        r=R(4); 
        for i in range(26): bx=r.uniform(500,1420); s0=r.uniform(20,60); y=(1000-(u*s0+r.uniform(0,1000))%1000); q=np.hypot(XX[max(0,int(y)-12):int(y)+12,max(0,int(bx)-16):int(bx)+16]-bx-5*np.sin(u+i),YY[max(0,int(y)-12):int(y)+12,max(0,int(bx)-16):int(bx)+16]-y); g[max(0,int(y)-12):int(y)+12,max(0,int(bx)-16):int(bx)+16]+=.16*h*np.exp(-((q-r.uniform(2,5))/1.2)**2)*np.clip((y-90)/100,0,1)
    return np.clip(g,0,1)
def s_wall(u,S):                  # regular marks that come closer and closer, until there is no space; then a window
    D=S['D']; k=ease(u/(D*.72)); o=ease((u-D*.80)/(D*.17)); sp=150-112*k; w=7+17*k; x=(XX-960)%sp; x=np.minimum(x,sp-x); jit=cv2.resize(memo('wj',lambda:R(5).normal(size=(9,200)).astype(np.float32)),(W,H),interpolation=cv2.INTER_CUBIC)*2; m=np.clip((w-(x+jit))/1.6+.5,0,1); T=memo('ww',lambda:fbm(37,((3,120,1),(1.2,40,.6),(30,200,.8)))); back=(.62*(1-.4*k))*(.55+.6*fog(97,u*10))*np.exp(-((YY-480)/620)**2); g=back*(1-m)+m*(.035+.10*T*(1-.3*k))+.05*np.clip(1-np.abs(x-w)/3,0,1)*(1-k)
    if o>0: q=np.maximum(np.abs(XX-960)/(170*o+1),np.abs(YY-450)/(240*o+1)); mm=np.clip((1-q)*60+.5,0,1); sky=.50+.34*fog(99,u*12); g=g*(1-mm)+sky*mm; g+=.22*o*np.exp(-np.maximum(q-1,0)*2.0)*(1-mm)
    return np.clip(g,0,1)
def s_sheets(u,S):                # all the sheets of the film, one on the other, held against the light
    st=strokes(); ph=S['p']['phase']; D=S['D']
    if ph==0:                     # sheets spread on the floor
        def mk():
            r=R(61); c=memo('pgwood2',lambda:cv2.resize(floor_tex()[300:975,100:1300],(W,H),interpolation=cv2.INTER_CUBIC))*.20; c=np.pad(c,((60,60),(120,120)),mode='reflect').astype(np.float32); hh,ww=c.shape
            for i in range(23):
                s=cv2.resize(st[i].astype(np.float32),(480,270),interpolation=cv2.INTER_AREA); pg=np.pad(.80*(1-.93*np.clip(s*1.05,0,1)),0); a=r.normal(0,13); cx,cy=r.uniform(120,ww-120),r.uniform(90,hh-120); M=cv2.getRotationMatrix2D((240,135),a,1.05); M[:,2]+=(cx-240,cy-135); q=cv2.warpAffine(pg.astype(np.float32),M,(ww,hh),flags=cv2.INTER_LINEAR); al=cv2.warpAffine(np.ones_like(pg,np.float32),M,(ww,hh),flags=cv2.INTER_LINEAR); sh=cv2.GaussianBlur(np.roll(np.roll(al,12,0),9,1),(0,0),9); c=c*(1-.55*sh); c=c*(1-al)+q*al
            return c
        c=memo('spread',mk); k=u/D; M=np.array([[.97+.03*k,0,70+70*k],[0,.97+.03*k,60-14*k]],np.float32); g=cv2.warpAffine(c,M,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP); q=XX*.8+YY*.6-(150+520*k); return np.clip(g*(.22+.80*np.clip(.5+q/330,0,1)*np.clip(.5+(1150-q)/420,0,1)),0,1)
    acc=memo('shac',lambda:sum(cv2.warpAffine(x.astype(np.float32),np.array([[1.12,0,-115],[0,1.12,-62+0*i]],np.float32),(W,H)) for i,x in enumerate(st))); n=ease(u/(D*.6)); k=u/D; one=cv2.warpAffine(st[0].astype(np.float32),np.array([[1.12,0,-115],[0,1.12,-62]],np.float32),(W,H)); den=one*.95*(1-n)+acc*.30*n; den=cv2.GaussianBlur(den,(0,0),.6+5*n); back=(.90-.10*n)*np.exp(-(((XX-1000)/1150)**2+((YY-480)/760)**2))*(1+.02*np.sin(u*.9)); fr=1-.10*np.clip(np.abs(((XX+40*k)%640)-320)<6,0,1)-.08*(np.abs(YY-300)<5); return np.clip(back*cv2.GaussianBlur(fr.astype(np.float32),(0,0),9)*np.exp(-den*1.35),0,1)
V.SC.update(forge=s_forge,whet=s_whet,lift=s_lift,wall=s_wall,sheets=s_sheets)
V.TONE.update(sheets='wood',whet='cool')
SC,TONE=V.SC,V.TONE
