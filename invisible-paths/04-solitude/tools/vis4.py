# New pictures for episode 4: one light on a mountain, a room cold and warm, twenty-one lamps, threads, two planks, a tree and its roots, a station, people who turn, a wooden door.
import sys; sys.path.insert(0,'/tmp/w/ep3')
import vis3 as V3
from vis3 import *
from scipy.interpolate import CubicSpline as CS
f1=lambda m:m.astype(np.float32)/255
def s_light(u,S):
    a,b=S['p']['d']; D=S['D']; d=a+(b-a)*ease((u-1)/(D*.8)); sd=4; g=s_mountain(u*.6,dict(p=dict(light=.085+.60*d,pan=0,seed=sd),D=D,cap=[])); y=ridges(sd)[3][1]; x0=1130; fl=1+.05*np.sin(u*7.3)+.04*np.sin(u*4.1+1); hy=float(y[260+x0])+34
    if d>.02:                 # the path that leads down
        t=np.linspace(0,1,260); px=x0+20-330*t+(70+150*t)*np.sin(t*11)*t**.4; py=hy+14+(1010-hy)*t**1.15; m=np.zeros((H,W),np.uint8)
        for i in range(259): cv2.line(m,(int(px[i]*8),int(py[i]*8)),(int(px[i+1]*8),int(py[i+1]*8)),255,max(1,int(2+13*t[i]**1.3)),cv2.LINE_AA,3)
        g+=.30*ease((d-.25)/.6)*soft(f1(m),1.6)*(.8+.4*fog(93,u*3))
    m=np.zeros((H,W),np.uint8); poly(m,[(x0-34,hy+16),(x0-34,hy-10),(x0-44,hy-10),(x0,hy-36),(x0+44,hy-10),(x0+34,hy-10),(x0+34,hy+16)]); g=g*(1-.93*f1(m)); st=np.clip(1-d*2.2,0,1)
    r=memo('stars',lambda:R(44).uniform(size=(4,90))); 
    if st>0:
        for i in range(90): x,yy,b_,ph=r[0,i]*W,r[1,i]*330,r[2,i],r[3,i]*6; xi,yi=int(x),int(yy); g[max(0,yi-1):yi+2,max(0,xi-1):xi+2]+=st*(.10+.30*b_**3)*(.8+.2*np.sin(u*1.3+ph))
    w=(1-.55*d)*fl; q=np.hypot(XX-x0-3,(YY-hy+1)); win=np.clip((8-np.abs(XX-x0-3))+.5,0,1)*np.clip((8-np.abs(YY-hy+1))+.5,0,1); return np.clip(g*(1-win)+win*1.0*w+w*(.42*np.exp(-q/16)+.13*np.exp(-q/90)*(1-d)+.05*np.exp(-q/300)*(1-d)),0,1)
def room_parts():
    n=fbm(61,((70,50,1),(16,12,.4),(3,3,.15))); wall=(.42+.16*n)*np.clip((800-YY)/2+.5,0,1); fl=np.clip((YY-800)/2+.5,0,1); X=(XX-960)/(YY-520+1e-3)*1.4; pl=np.abs((X*2.2)%1-.5); alb=wall+fl*(.34+.14*n)*(1-.55*(pl>.485)); alb[792:801]*=.55
    door=np.clip((120-np.abs(XX-300))+.5,0,1)*np.clip((YY-250)+.5,0,1)*np.clip((800-YY)+.5,0,1); alb=alb*(1-.38*door*(1-.5*(np.abs(np.abs(XX-300)-70)<3)*(YY>300)*(YY<760))); alb*=1-.7*np.exp(-((np.abs(XX-300)-122)/3)**2)*(YY>248)*(YY<800)
    O=np.zeros((H,W),np.uint8)      # table, chair, lamp foot
    poly(O,[(1060,690),(1560,690),(1560,708),(1060,708)]); [poly(O,[(x,706),(x+14,706),(x+12,930),(x+2,930)]) for x in(1078,1524)]
    poly(O,[(812,560),(826,560),(836,930),(822,930)]); poly(O,[(820,740),(1000,740),(1000,756),(820,756)]); poly(O,[(984,750),(998,750),(1000,930),(988,930)]); [poly(O,[(816,yy),(980 if 0 else 830,yy),(830,yy+10),(816,yy+10)]) for yy in(600,)]
    poly(O,[(1440,650),(1449,650),(1449,688),(1440,688)]); poly(O,[(1412,684),(1477,684),(1477,692),(1412,692)]); poly(O,[(1190,662),(1228,662),(1222,690),(1196,690)]); cv2.ellipse(O,(1230,674),(10,9),0,-90,90,255,4,cv2.LINE_AA)
    for x in(214,268): cv2.ellipse(O,(x,838),(23,8),4,0,360,255,-1,cv2.LINE_AA); cv2.ellipse(O,(x-8,831),(13,8),0,180,360,255,-1,cv2.LINE_AA)
    sh=np.zeros((H,W),np.uint8); poly(sh,[(1406,652),(1428,580),(1461,580),(1483,652)]); return alb.astype(np.float32),cv2.GaussianBlur(f1(O),(0,0),.8),f1(sh)
def s_room(u,S):
    p=S['p']; D=S['D']; a,b=p['w']; w=a+(b-a)*ease((u-1.2)/(D*.6)); lw=max(0,w); alb,O,sh=memo('room',room_parts); fl=1+.012*np.sin(u*6.1)+.010*np.sin(u*3.7); x,y=1444,618
    win=np.clip((130-np.abs(XX-760))+.5,0,1)*np.clip((YY-230)+.5,0,1)*np.clip((560-YY)+.5,0,1); bar=np.clip((4-np.abs(XX-760)),0,1)+np.clip((4-np.abs(YY-395)),0,1); sky=.085+.04*fog(95,u*8)
    mx=(XX-760-(YY-800)*.55); moon=np.exp(-((mx-60)/170)**4)*np.clip((YY-815)/40,0,1)*np.clip((1060-YY)/60,0,1)*(1-.8*np.exp(-((mx-60)/9)**2)); am=.13+.27*moon+.09*np.exp(-np.hypot(XX-760,YY-420)/420); q=np.hypot(XX-x,(YY-y)*1.05); lamp=lw*fl*(1.45*np.exp(-q/330)+.42*np.exp(-q/900)); up=np.clip(1-np.exp(-((np.abs(XX-x)-(np.abs(YY-y)*.75+30))/60).clip(0,9)),0,1); L=am*(1-.35*lw)+lamp*(1-.35*up)
    if p.get('walk') or p.get('guest'):
        F=figure(); 
        if p.get('walk'): fx=930+250*np.sin(u*.55); al=.55*ease(u/2); lean=.02*np.cos(u*.55)
        else: fx=1130; al=(.62*ease((u-S['cap'][0][0]-1)/6) if p['guest']==1 else .62*(1-.55*ease((u-3)/9))); lean=.006*np.sin(u*.6)
        sc=.74; M=np.array([[sc,lean,fx-260*sc],[0,sc,905-846*sc]],np.float32); L=L*(1-al*soft(cv2.warpAffine(F,M,(W,H)),7))
    g=alb*L; g=g*(1-win)+win*(sky*(1-.4*lw)*(1-.8*bar)+.02); ob=O*(1-win*0); rimL=.02+.10*lw*np.exp(-q/260); g=g*(1-ob)+ob*rimL; g=g*(1-sh)+sh*(.05+.95*lw*fl*(.75+.25*np.exp(-((XX-x)/22)**2))); g+=lw*.10*np.exp(-q/110)
    z=1.0+.10*max(0,w)+.015*u/D; M=np.array([[z,0,1000*(1-z)],[0,z,560*(1-z)]],np.float32); return np.clip(cv2.warpAffine(g,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),0,1)
LAST=10
def lamp_off(S): r=R(66); o=[i for i in r.permutation(21) if i!=LAST]; T=np.linspace(1.6,S['D']-4.2,20); return {int(i):float(t) for i,t in zip(o,T)}
def s_lamps(u,S):
    T=lamp_off(S); g=np.full((H,W),.022,np.float32)+.012*fog(96,u*5)
    for i in range(21):
        x=960+(i%7-3)*218; y=420+(i//7-1)*236; on=1-ease((u-T[i])/.9) if i in T else 1.; on*=1+.03*np.sin(u*(5+i*.3)+i); x0,x1,y0,y1=max(0,x-190),min(W,x+190),max(0,y-190),min(H,y+190); X,Y=XX[y0:y1,x0:x1]-x,YY[y0:y1,x0:x1]-y; m=np.clip(52-np.abs(X)+.5,0,1)*np.clip(74-np.abs(Y)+.5,0,1); b=1-.75*np.clip(np.clip(3-np.abs(X),0,1)+np.clip(3-np.abs(Y+10),0,1),0,1); q=np.hypot(X,Y-26); g[y0:y1,x0:x1]=g[y0:y1,x0:x1]*(1-m)+m*b*(.045+on*(.42+.55*np.exp(-q/42)))+on*.10*np.exp(-np.hypot(X,Y)/60)*(1-m)*np.clip((190-np.maximum(np.abs(X),np.abs(Y)))/60,0,1)
    return np.clip(g,0,1)
def s_threads(u,S):
    m1=S['p']['m']; D=S['D']; r=memo('th',lambda:R(71).uniform(size=(6,130))); F=figure(); n=130 if m1 else min(130,int(130*min(1,max(0,(u-1)/(D*.72)))**1.6)+(1 if u>1 else 0)); g=.10+.10*np.exp(-np.hypot((XX-960)/760,(YY-470)/430)**2)+.03*fog(97,u*6); m=np.zeros((H,W),np.uint8); hot=np.zeros((H,W),np.uint8); cut=ease((u-1.6)/3.8) if m1 else 0
    for i in range(n):
        a=r[0,i]*2*np.pi; ex,ey=960+1250*np.cos(a),500+820*np.sin(a); bx,by=960+(r[1,i]-.5)*70,330+r[2,i]*330; sag=(20+60*r[3,i])*(1-.5*np.sin(a)); t=np.linspace(0,1,24)
        if i==3 and m1: sag+=520*cut; bx+=130*cut; by+=300*cut**1.5
        x=bx+(ex-bx)*t; y=by+(ey-by)*t+sag*4*t*(1-t)+2.5*np.sin(u*.9+i+t*6); P=(np.stack([x,y],1)*8).astype(np.int32); v=int(70+70*r[4,i]); cv2.polylines(m,[P],False,v if not(i==3 and m1) else 255,1 if not(i==3 and m1) else 2,cv2.LINE_AA,3);
        if i%4==0:
            q=((u*.07+r[5,i])%1.25); tt=np.array([q-.022,q]).clip(0,1); hx=bx+(ex-bx)*tt; hy=by+(ey-by)*tt+sag*4*tt*(1-tt)+2.5*np.sin(u*.9+i+tt*6); cv2.line(hot,(int(hx[0]*8),int(hy[0]*8)),(int(hx[1]*8),int(hy[1]*8)),190,1,cv2.LINE_AA,3)
    h=f1(hot); g=g+.46*f1(m)+.40*soft(h,1.2)+soft(h,7)*.8; M=np.array([[.62,0,960-260*.62],[0,.62,850-846*.62]],np.float32); q=soft(cv2.warpAffine(F,M,(W,H)),1.2); g=g*(1-.95*q)+.02*q; return np.clip(g,0,1)
def plank(m,x,y,a,l=560,w=34): c,s=np.cos(a),np.sin(a); poly(m,[(x-w/2*c,y-w/2*s),(x+w/2*c,y+w/2*s),(x+w/2*c+l*s,y+w/2*s-l*c),(x-w/2*c+l*s,y-w/2*s-l*c)])
def lean_t(S): return capt(S,'If they move',S['D']*.6)+.5
def s_lean(u,S):
    k=u/S['D']; g=.56-.20*np.clip(np.hypot((XX-960)/1100,(YY-480)/620),0,1)**1.5+.05*fog(98,u*5); fl=np.clip((YY-820)/2+.5,0,1); g=g*(1-fl)+fl*(.30+.16*np.exp(-((XX-960)/620)**2)); m=np.zeros((H,W),np.uint8); sh=np.zeros((H,W),np.uint8); th=.30
    if S['p']['m']: A=[(890,.0),(1030,.0)]
    else: t=u-lean_t(S); f=lambda t,s:min(np.pi/2,s+1.9*max(0,t)**2.4+.02*max(0,t)); A=[(960-166,f(t-.55,th)),(960+166,-th+ (0)) if t<0 else (960+166+0,f(t,-th) if f(t,-th)<np.pi/2 else np.pi/2)]
    for x,a in A: y=820+20-15*abs(np.sin(a))+(34*max(0,np.sin(a)) if x>960 else 0); plank(m,x,y,a); poly(sh,[(x-20,838),(x+20,838),(x+20+260*np.cos(a)*.55+560*np.sin(a),838+70*np.cos(a)+6),(x-20+260*np.cos(a)*.55+560*np.sin(a),838+70*np.cos(a)+6)])
    g*=1-.45*soft(f1(sh),7); a=cv2.GaussianBlur(f1(m),(0,0),.9); tx=memo('plt',lambda:cv2.GaussianBlur(R(73).normal(size=(H,W)).astype(np.float32),(0,0),1.5,sigmaY=30)); tx=memo('plt2',lambda:tx/tx.std()); g=g*(1-a)+a*(.13+.022*tx+.10*np.clip((XX-960)/600,-.6,1))
    if S['p']['m']: g+=(.20+.10*ease(k))*np.exp(-((XX-960)/34)**2)*np.clip((840-YY)/60,0,1)*np.clip((YY-240)/120,0,1)
    return np.clip(g,0,1)
def tree0():
    r=R(83); h=2300; T=np.zeros((h,W),np.uint8); Rt=np.zeros((h,W),np.uint8); gy=1010
    def br(M,x,y,a,l,w,n,sp,dn):
        x1,y1=x,y
        for j in range(4): a+=r.normal(0,.10); x2,y2=x1+l/4*np.cos(a),y1+l/4*np.sin(a); cv2.line(M,(int(x1*8),int(y1*8)),(int(x2*8),int(y2*8)),255,max(1,int(w*(1-.09*j))),cv2.LINE_AA,3); x1,y1=x2,y2
        if n: [br(M,x1,y1,a+q*sp*r.uniform(.6,1.3)+(.10*np.sin(np.pi/2-a) if dn else 0),l*r.uniform(.68,.90),w*.66,n-1,sp,dn) for q in((-1,1) if r.random()<.62 else (-1,.1,1))]
    br(T,960,gy+12,-np.pi/2,250,46,8,.42,0)
    for a,l,w in((.35,240,26),(.8,230,30),(1.25,240,34),(1.62,260,38),(1.98,240,33),(2.4,230,29),(2.8,240,25)): br(Rt,960+90*np.cos(a),gy+6,a,l,w,7,.40,1)
    return f1(T),f1(Rt),gy
def s_tree(u,S):
    T,Rt,gy=memo('tree',tree0); D=S['D']; k=ease((u-2.0)/(D*.66)); oy=60+1010*k; y=YY+oy; ya=int(oy); M=np.array([[1,0,0],[0,1,oy]],np.float32); w=lambda a:cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP); sky=.56+.20*fog(99,u*8)-.12*np.abs(XX-960)/960; gl=gy+6*np.sin(XX/170)+3*np.sin(XX/43); e=np.clip((y-gl)/2+.5,0,1); d=np.clip((y-gy)/1100,0,1); earth=(.13-.07*d)*(.75+.5*memo('ert',lambda:fbm(85,((30,18,1),(9,6,.7),(2,2,.4)))))
    g=sky*(1-.94*w(T))*(1-e)+e*earth; lit=ease((u-3.2)/(D*.5)); rt=w(Rt)*e; g=g*(1-rt)+rt*(.10+.62*lit*(1-.45*d)*(.86+.14*np.sin(u*1.3-y/130))); g+=soft(rt,16)*.16*lit*e; return np.clip(g,0,1)
def s_station(u,S):
    D=S['D']; t0=2.2; t=max(0,u-t0); x=60+26*t**2.25; v=26*2.25*t**1.25/24; g=.095+.055*fog(94,u*7)-.03*np.clip((YY-400)/500,0,1); g=g*np.clip(1.15-YY/1500,0,1); hz=YY>842; tr=np.zeros((H,W),np.float32); X=XX[0]-x; cr=np.floor(X/980); xc=X-cr*980; on=(cr>=-3)*(cr<=1)*(xc>14)*(xc<966); body=np.outer(np.clip((np.arange(H)-430)/2,0,1)*np.clip((800-np.arange(H))/2,0,1),on); wx=((xc-60)%150); wn=np.outer(((np.arange(H)>505)&(np.arange(H)<620)).astype(float),on*(xc>60)*(xc<930)*(wx<108)); g=g*(1-body)+body*(.10+.05*(YY<470)); L=(body*wn*.88).astype(np.float32)
    if v>2: L=cv2.blur(L,(int(min(300,v))|1,1))
    g=g*(1-(L>0.02)*.4)+L; g+=soft(L,40)*.30; p=np.clip((YY-840)/2+.5,0,1); ref=cv2.warpAffine(L,np.array([[1,0,0],[0,-1.0,840+610]],np.float32),(W,H)); g=g*(1-p)+p*(.085+.50*soft(ref,16)*np.exp(-(YY-840)/150)+.02*(np.abs(YY-872)<5)*10)
    F=figure(); sc=.60; M=np.array([[sc,0,560-260*sc],[0,sc,985-846*sc]],np.float32); q=soft(cv2.warpAffine(F,M,(W,H)),1.3); return np.clip(g*(1-.96*q)+.012*q,0,1)
def s_turn(u,S):
    m1=S['p']['m']; D=S['D']; r=memo('tn',lambda:R(91).uniform(size=(5,260))); g=memo('tng',lambda:.50+.10*fbm(92,((120,80,1),(30,22,.4),(3,3,.18)))-.16*np.clip(np.hypot((XX-960)/1150,(YY-520)/700),0,1)**2)*1.; sg=lambda v:1/(1+np.exp(-np.clip(v/26,-30,30))); tr=np.maximum(np.exp(-((XX-960)/150)**4)*sg(YY-440),np.exp(-((YY-440)/150)**4)*sg(1010-XX)); g=g+.09*np.clip(tr,0,1); opp=ease((u-capt(S,'opposite',99)+.5)/2.) if not m1 else 0
    if not m1: g+=.09*opp*np.exp(-((YY-440)/150)**4)*sg(XX-1070)
    A=[]; tg=capt(S,'goes on',D*.55) if m1 else 1e9; x1=960+34; one=None
    if m1: y=440+(tg-u)*86; one=(x1,y)
    for i in range(260):
        sp=74+22*r[0,i]; lat=(r[1,i]-.5)*230; s=(r[2,i]*2600+u*sp)%2600; R0=170-lat; yT=440+170; s1=1180-yT; right=(not m1) and i%2==0 and opp>0 and s<900+u*0
        if s<s1: x,y=960+lat,1180-s
        else:
            sg=-1; q=s-s1; L=R0*np.pi/2; 
            if q<L: a=q/R0; x,y=960-170+R0*np.cos(a),yT-R0*np.sin(a)
            else: x,y=960-170-(q-L),yT-R0
        if (not m1) and i%2==0 and opp>.5 and s>=s1: x=1920-x
        if one and np.hypot(x-one[0],y-one[1])<44: continue
        A.append((x,y,i))
    m=np.zeros((H,W),np.uint8); sh=np.zeros((H,W),np.uint8)
    for x,y,i in A: b=3*np.sin(u*6+i); poly(sh,[(x-9,y+4),(x+9,y+4),(x+46,y+40),(x+30,y+46)]); cv2.ellipse(m,(int((x)*8),int((y)*8)),(15*8,int((10+b*.2)*8)),0,0,360,205,-1,cv2.LINE_AA,3); cv2.circle(m,(int(x*8),int((y-2)*8)),7*8,255,-1,cv2.LINE_AA,3)
    g=g*(1-.34*soft(f1(sh),2.2)); a=f1(m); g=g*(1-a)+a*.10
    if one:
        x,y=one; tp=np.exp(-((XX-x-14*np.sin((YY-440)/90)*np.clip((440-YY)/200,0,1))/26)**2)*(YY>y)*(YY<470)*.16; g+=soft(tp.astype(np.float32),5); xx=x+14*np.sin((y-440)/90)*np.clip((440-y)/200,0,1); m=np.zeros((H,W),np.uint8); cv2.ellipse(m,(int(xx*8),int(y*8)),(16*8,11*8),0,0,360,255,-1,cv2.LINE_AA,3); g*=1-.34*soft(f1((lambda z:(poly(z,[(xx-9,y+4),(xx+9,y+4),(xx+46,y+40),(xx+30,y+46)]),z)[1])(np.zeros((H,W),np.uint8))),2.2); g=g*(1-f1(m))+f1(m)*.94
    return np.clip(g,0,1)
def s_door(u,S):
    a,b=S['p']['o']; D=S['D']; o=a+(b-a)*ease((u-1)/(D*(.85 if b<.5 else .60))); x0,x1,y0,y1=700.,1220.,150.,900.; g=.045+.03*memo('dwl',lambda:fbm(87,((60,40,1),(9,9,.4),(2,2,.2)))); fl=np.clip((YY-900)/2+.5,0,1); pl=memo('dpl',lambda:np.abs(((XX-960)/(YY-560)*3.0)%1-.5)>.485); g=g*(1-fl)+fl*(.05*(1-.5*pl)); wd=(x1-x0)*np.cos(o*1.28); xr=x0+wd; op=np.clip((XX-xr)/1.5+.5,0,1)*np.clip((x1-XX)/1.5+.5,0,1)*np.clip((YY-y0)/1.5+.5,0,1)*np.clip((y1-YY)/1.5+.5,0,1)
    out=.80 if o<.12 else np.clip(s_mountain(u+3,dict(p=dict(light=.95,pan=.25,seed=2,walk=0),D=D+6,cap=[]))*.95+.22,0,1); g=g*(1-op)+op*out; X=(XX-x0)/max(1,wd); ins=np.clip((XX-x0)/1.5+.5,0,1)*np.clip((xr-XX)/1.5+.5,0,1); tilt=(YY-525)*(1-.10*np.sin(o*1.28)*X); dm=ins*np.clip((375-np.abs(tilt))/1.5+.5,0,1)
    gr=memo('dgr',lambda:cv2.resize(cv2.GaussianBlur(R(88).normal(size=(H,W)).astype(np.float32),(0,0),2.2,sigmaY=60),(W,H))); gr=memo('dgr2',lambda:gr/gr.std()); tex=cv2.remap(gr,np.clip(X*900+200,0,W-1).astype(np.float32),YY,cv2.INTER_LINEAR); bd=np.abs((X*5)%1-.5)>.488; dl=(.20+.035*tex)*(1-.6*bd)*(.75+.6*np.clip(X,0,1)**6*np.sin(o*1.28+.12)); hd=np.exp(-(((XX-(x0+wd*.90))/(9*np.cos(o)+2))**2+((YY-545)/34)**2)**2); g=g*(1-dm)+dm*(dl*(1-.8*hd)+.02)
    seam=.95*(np.exp(-((YY-902)/2.4)**2)*(XX>x0)*(XX<x1)+np.exp(-((XX-xr-1)/2.0)**2)*(YY>y0)*(YY<y1)*(o<.10)); g=np.maximum(g,seam*(.93+.07*np.sin(u*1.1))); w=(x1-xr)+26; cx=(xr+x1)/2-10; dy=np.clip(YY-900,0,999); sp=np.clip((w/2+dy*.55-np.abs(XX-cx-dy*.30))/(10+dy*.35)+.5,0,1)*np.exp(-dy/(70+330*o))*fl; g+=sp*(.30+.55*o)*(1-.35*pl)*(.8 if 1 else 1); g+=(.05+.20*o)*np.exp(-np.hypot((XX-cx)/(500),(YY-600)/600))*(1-op)*(1-dm*.6); return np.clip(g,0,1)
def s_slow(u,S):           # the same water, a little slower than it was
    x=u*.72*24; i=int(x); f=x-i; A,B=[memo(('slow',S['p']['k'],q),lambda:V.Clip(S['p']['k'])) for q in(0,1)]; return A.at(i/24)*(1-f)+B.at((i+1)/24)*f
V.SC.update(slow=s_slow,light=s_light,room=s_room,lamps=s_lamps,threads=s_threads,lean=s_lean,tree=s_tree,station=s_station,turn=s_turn,door=s_door)
V.TONE.update(light='night',room='night',lamps='night',station='night',door='wood')
SC,TONE=V.SC,V.TONE
