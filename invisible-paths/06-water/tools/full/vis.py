# Picture library for The Invisible Paths. Every scene is a function of (u = seconds in scene, S = scene data) -> grey picture 0..1 and a tone.
import sys,os,json,glob,subprocess
sys.path.insert(0,'/tmp/w')
import numpy as np,cv2
import water as wt
from PIL import Image,ImageDraw,ImageFont,ImageOps
cv2.setNumThreads(1)
W,H,FPS=1920,1080,24; RW,RH=1280,720
wt.W,wt.H=RW,RH
UP=lambda g:cv2.resize(g,(W,H),interpolation=cv2.INTER_CUBIC)
def ease(x): x=min(1,max(0,x)); return x*x*x*(x*(6*x-15)+10)
YY,XX=np.mgrid[:H,:W].astype(np.float32)
_c={}
def memo(k,f):
    if k not in _c: _c[k]=f()
    return _c[k]
# ---------- water
def make_env(kind):
    w,h=1536,768; el=np.linspace(0,90,h,dtype=np.float32)[:,None]; az=np.linspace(-90,90,w,dtype=np.float32)[None]
    if kind=='window': return wt.ENV
    e=.03+.09*np.exp(-el/16)*(1+.5*np.exp(-((az+10)/45)**2)); m=np.ones((h,w),np.float32); r=np.random.default_rng(dict(moon=2,lantern=3,trees=8,fire=5)[kind])
    def br(x,y,a,l,wd,n):
        if n==0 or l<4: return
        x2,y2=x+l*np.cos(a),y+l*np.sin(a); cv2.line(m,(int(x*8),int(y*8)),(int(x2*8),int(y2*8)),.12,max(1,int(wd)),cv2.LINE_AA,3)
        for _ in range(2+(r.random()<.5)): br(x2,y2,a+r.normal(0,.42),l*r.uniform(.68,.86),wd*.66,n-1)
    if kind=='moon':
        q=np.sqrt((az-3)**2+(el-27)**2); e+=1.0/(1+np.exp((q-7.2)/.35))+.22*np.exp(-q/9); br(430,0,1.4,130,15,8); s=2.
    if kind=='lantern':
        for a,b,g,z in((-24,16,.8,2.6),(-9,22,.95,3.4),(12,18,.85,2.8),(27,29,.7,3.6),(41,14,.6,2.2),(-43,25,.6,3)):
            e+=g*np.exp(-(((az-a)/z)**4+((el-b)/(z*1.5))**4))+.12*g*np.exp(-np.sqrt((az-a)**2+(el-b)**2)/5)
        br(1200,0,1.7,110,12,7); s=2.
    if kind=='trees':
        e+=.55*np.exp(-((el-30)/26)**2)*np.exp(-((az-2)/42)**2)
        for x in(250,520,760,980,1260): br(x,0,np.pi/2+r.normal(0,.12),r.uniform(90,140),r.uniform(9,18),8)
        s=1.6
    if kind=='fire':
        n=cv2.resize(cv2.GaussianBlur(r.normal(size=(48,96)).astype(np.float32),(0,0),1.6),(w,h),interpolation=cv2.INTER_CUBIC); n/=n.std()
        e+=1.15*np.exp(-(((az-2-3*n)/(17-.2*el))**2))*np.exp(-np.clip(el-6,0,90)/20)*(1+.35*n); s=3
    return cv2.GaussianBlur((np.clip(e,0,1.3)*m).astype(np.float32),(0,0),s)
env=lambda k:memo('env'+k,lambda:make_env(k))
def cam(*a,**k): return memo(('cam',a,tuple(sorted(k.items()))),lambda:wt.Cam(*a,**k))
SW=dict(calm=[(.00007,.25,.6)],wake=[(.00085,.36,1.2),(.00022,.12,.5)],soft=[(.0036,.82,1.25),(.00030,.15,.7)],heavy=[(.0072,.95,1.3)],storm=[(.0078,.62,1.3),(.0014,.12,1.)])
def swell(name,u): return sum(wt.swell(u+7,a,l,g,2) for a,l,g in SW[name])
def water(u,F,e='window',ds=(),h=.42,pitch=24,fov=42,focus=None,gain=1.05,envmap=None):
    c=cam(h=h,pitch=pitch,fov=fov); live=[d for d in ds if u-14<d[2]<u+.4]
    g=wt.surface(c,(wt.drops(wt.rebound(live),u) if live else 0)+F,env=env(e) if envmap is None else envmap,focus=focus,gain=gain)
    if live: wt.falling(g,c,live,u)
    return g
SPOT=[(-.02,.95),(.20,1.16),(-.24,.86),(.05,1.05),(-.30,1.2)]
def drops_of(S): return [(*SPOT[i%5],t,(.052,.034)[i%2],.0115) for i,t in enumerate(S['p'].get('drops',[]))]
def s_water(u,S):
    p=S['p']; sw=p.get('swell','calm'); F=swell('calm',u)
    if sw!='calm': F=F+swell(sw,u)*(.35+.65*ease(u/6))
    i=S['i']; return UP(water(u,F,p['env'],drops_of(S),h=(.42,.50,.46)[i%3],pitch=(24,27,22)[i%3],focus=.98 if sw=='calm' else None))
# ---------- own video, own photos
CL={'pondA':('716dfd70',14,(120,250,840)),'pondC':('716dfd70',25,(150,235,860)),'pondD':('bb4d21ae',1,(60,260,816)),'lakeA':('122af79e',2,(120,60,1100)),'lakeB':('122af79e',11,(330,190,840)),
 'lakeC':('122af79e',2,(60,60,1160)),'lakeC2':('122af79e',8,(60,60,1160)),'rainB':('1d919900',20,(0,0,1280)),'rainD':('1d919900',2,(0,0,1280)),'rainC':('bde6a7cc',0,(120,60,1680)),'driveB':('7538ced9',39,(0,0,1280)),'driveC':('7538ced9',13,(0,0,1280))}
def extract(k,sec):
    s,a,(x,y,w)=CL[k]; h=w*9//16; n=int(sec*24)+30
    subprocess.run(['ffmpeg','-v','error','-y','-threads','1','-ss',str(a),'-i',f'/tmp/w/src/{s}.mp4','-vf',f'fps=30,setpts=N/24/TB,hqdn3d=3:2:6:6,crop={w}:{h}:{x}:{y},scale={W}:{H}:flags=lanczos,cas=.4,format=yuv420p','-r','24','-frames:v',str(n),'-an','-c:v','libx264','-preset','ultrafast','-g','1','-crf','13',f'clips/{k}.mp4'],check=True)
class Clip:
    def __init__(s,k):
        s.c=cv2.VideoCapture(f'clips/{k}.mp4'); s.n=int(s.c.get(7)); s.i=-1; q=[]
        for j in np.linspace(0,s.n-2,8).astype(int): s.c.set(1,int(j)); q.append(s.c.read()[1][::4,::4,0])
        lo,hi=np.percentile(np.stack(q),(1,99.5)); g=1.35 if k[:4] in('pond','lake') else 1.2; m=.62 if k[:4] in('pond','lake') else .70
        s.l=((np.clip((np.arange(256)-lo)/(hi-lo),0,1)**g)*m).astype(np.float32); s.f=None
    def at(s,u):
        j=min(s.n-2,max(0,int(round(u*FPS))))
        if j!=s.i:
            if j!=s.i+1: s.c.set(1,j)
            ok,f=s.c.read(); s.i=j
            if ok: s.f=f[...,0]
        return s.l[s.f]
clip=lambda k,u:memo('clip'+k,lambda:Clip(k)).at(u)
def s_clip(u,S): return clip(S['p']['k'],u)
BOX={'0175':(.5,.40,.96,.8),'0167':(.5,.40,1.,.85),'0178':(.5,.42,.94,.85),'0161':(.5,.45,.96,1.),'0127':(.5,.42,1.,1.1),'0147':(.5,.45,1.,.8),'0160':(.5,.36,1.,1.),'0177':(.5,.55,.96,.7),'0123':(.5,.42,1.,1.)}
def photo(k):
    def f():
        if k=='col':
            im=np.asarray(Image.open('/tmp/w/col_a').convert('L')); a=np.where((im>25).mean(1)>.12)[0]; a=a[(a>250)&(a<im.shape[0]-250)]; im=Image.fromarray(im[a[0]+6:a[-1]-6,24:-10]); cx,cy,fw,g=.5,.45,1.,1.
        else: im=ImageOps.exif_transpose(Image.open(f'/mnt/project-files/IMG_{k}.jpeg')).convert('L'); cx,cy,fw,g=BOX[k]
        w,h=im.size; cw=w*fw; ch=cw*9/16; x=min(max(0,cx*w-cw/2),w-cw); y=min(max(0,cy*h-ch/2),h-ch)
        a=np.asarray(im.resize((2304,1296),Image.LANCZOS,box=(x,y,x+cw,y+ch)),np.float32); lo,hi=np.percentile(a,(1,99.3)); return (np.clip((a-lo)/(hi-lo),0,1)**(1.25*g)*.74).astype(np.float32)
    return memo('ph'+k,f)
def zoomed(p,z,cx=.5,cy=.5):       # z>=1: how far in
    w,h=2304/z,1296/z; x=(2304-w)*cx; y=(1296-h)*cy; M=np.array([[w/W,0,x],[0,h/H,y]],np.float32); return cv2.warpAffine(p,M,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT)
def s_photo(u,S):
    p=S['p']; k=u/S['D']; mv=p.get('move',.05); z=1.03+abs(mv)*(k if mv>0 else 1-k); g=zoomed(photo(p['k']),z,.5+.25*(k-.5),.5)
    if p.get('refl'):
        hz=int(H*.60); sx,sy=wt.slopes(swell('wake',u)*1.0+swell('calm',u)); sx=cv2.resize(sx[:220],(W,H-hz),interpolation=cv2.INTER_CUBIC); sy=cv2.resize(sy[:220],(W,H-hz),interpolation=cv2.INTER_CUBIC)
        d=np.arange(H-hz,dtype=np.float32)[:,None]; k2=.25+d/(H-hz); mx=XX[hz:]+sx*330*k2; my=np.clip(hz-d*1.45+sy*420*k2,0,hz-1)
        r=cv2.remap(g[:hz],mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); g=g.copy(); g[hz:]=r*(.78-.3*d/(H-hz)); g[hz-1:hz+2]*=.6
    return g
def s_frame(u,S):
    k=ease((u-S['cap'][1][0]+1.2)/6.5); return zoomed(photo(S['p']['k']),2.7-1.66*k,.62-.12*k,.60-.1*k)
# ---------- shapes that hold water
def sdf(rx,ry,e,cx=W/2,cy=H/2): return (np.abs((XX-cx)/rx)**e+np.abs((YY-cy)/ry)**e)**(1/e)
def hold(g,d,r,rim=.35):
    m=np.clip((1-d)*r/3+.5,0,1); return g*m+np.exp(-np.clip((d-1)*r/2.2,-6,6)**2)*rim+.012*(1-m)
def s_vessels(u,S):
    g=UP(water(u,swell('calm',u)*2.4,'window',[(0,.95,1.5,.03,.01),(0,.95,9,.03,.01)],h=.62,pitch=30,gain=1.2)); c=S['cap']
    a=ease((u-c[1][0]+.5)/2.5); b=ease((u-c[2][0]+.8)/3.5)     # square, round, then very small
    e=9-7*a; r=300-200*b; d=sdf(r,r,e); return hold(g,d,r)*ease((u+.2)/1.6)+.012*(1-ease((u+.2)/1.6))
def s_two(u,S):
    k=ease((u-S['cap'][0][0]-.4)/5.2); x=330*(1-k); r=270; a=clip('pondC',u); b=UP(water(u,swell('calm',u)*2,'moon',[(0,.95,2.5,.03,.01)],h=.62,pitch=30,gain=1.2))
    d1,d2=sdf(r,r,2,W/2-x),sdf(r,r,2,W/2+x); m1,m2=np.clip((1-d1)*r/3+.5,0,1),np.clip((1-d2)*r/3+.5,0,1); both=m1*m2
    ax=np.roll(a,int(-x),1); bx=np.roll(b,int(x),1); g=ax*m1*(1-m2)+bx*m2*(1-m1)+(ax*.55+bx*.75)*both
    return g+.3*np.exp(-np.clip((d1-1)*r/2.2,-6,6)**2)+.3*np.exp(-np.clip((d2-1)*r/2.2,-6,6)**2)+.012
def s_press(u,S):
    g=UP(water(u,swell('calm',u)*2,'window',[(0,.95,1.2,.03,.01)],h=.62,pitch=30,gain=1.2)); c=S['cap']; t0=c[1][0]; t1=t0+(c[1][1]-t0)*.55; t2=c[2][0]
    f=.30*ease(u/3)+.52*ease((u-t0)/1.2)*(1-ease((u-t1)/1.0))-.30*ease((u-t1)/1.0)+.30*ease((u-t2)/2.4); rx,ry=280*(1+f*1.5),280*(1-f*.95); d=sdf(rx,max(24,ry),2+f)
    o=hold(g,d,min(rx,max(24,ry))); y=max(24,ry)
    for s in(-1,1): o+=.30*np.exp(-((YY-H/2-s*(y+16+90*(1-min(1,max(0,f)/.3))))/1.6)**2)*np.clip((330-np.abs(XX-W/2))/60,0,1)
    return o
def iris(cx,cy,r,rot,n=8):
    a=np.arctan2(YY-cy,XX-cx)+rot; q=2*np.pi/n; return np.sqrt((XX-cx)**2+(YY-cy)**2)*np.cos(np.mod(a,q)-q/2)/r
def s_aperture(u,S):
    p=S['p']; g=clip(p['k'],u); o=p.get('open')
    if o is None: r=1300-1090*ease((u-1.0)/3.4)+1200*ease((u-S['D']+1.9)/1.7)
    elif o==0: r=1300-1120*ease((u-6)/9)
    else: r=180+1200*ease((u-S['cap'][0][0]-1.2)/8)
    d=iris(W*.5,H*.47,r,r*.0011); m=np.clip((1-d)*r/8+.5,0,1); s=cv2.GaussianBlur(cv2.resize(g,(480,270),interpolation=cv2.INTER_AREA),(0,0),9); return g*m*1.12+(cv2.resize(s,(W,H))*.17+.05*np.exp(-np.clip((d-1)*r/5,-6,6)**2))*(1-m)
def s_spot(u,S):
    g=zoomed(photo('col'),1.04+.04*u/S['D']); c=S['cap']; a=ease((u-c[1][0])/1.5); b=ease((u-c[2][0])/2); x=W*.41+W*.17*ease((u-c[1][0]-2)/2)-W*.30*ease((u-c[1][0]-4.4)/2); y=H*.55
    d=np.sqrt((XX-x)**2+(YY-y)**2)/(150+20*a); m=1/(1+np.exp((d-1)*5)); far=np.exp(-(((XX-W*.505)/90)**2+((YY-H*.5)/90)**2)); return g*((.10+1.1*m)*(1-b)+b*(.12+1.2*far))
def s_scale(u,S):
    r=memo('sc',lambda:np.random.default_rng(9)); D=memo('scd',lambda:[(-.13,.98,.9,.04,.011),(.14,1.0,1.7,.04,.011)]+[(r.uniform(-1.1,1.1),r.uniform(.7,2.9),5+9*np.sqrt(i/110)+r.uniform(0,.3),.03,.012) for i in range(110)]); live=[d for d in D if u-4.2<d[2]<u+.3][-44:]
    c=cam(h=.62,pitch=21,fov=46); F=wt.drops(live,u)+swell('calm',u); g=wt.surface(c,F,env=env('window'),gain=1.05); wt.falling(g,c,[(x,y,t,.02,q) for x,y,t,a,q in live],u); return UP(g)
def s_sea(u,S): return UP(water(u,wt.swell(u*.8,.010,.75,1.2,2)+wt.swell(u,.0012,.16,.9,2),'window',h=.9,pitch=11,fov=50,gain=1.4))
def s_centre(u,S): return UP(water(u,swell('calm',u),'moon',[(.02,1.0,.6+2.6*i,.045,.0115) for i in range(12)],h=.55,pitch=30,focus=1.0))
def s_freeze(u,S):
    c=S['cap']; T0=c[0][0]+.6; T1=c[1][0]-.3; tt=min(u,T0)+max(0,u-T1); g=water(tt,swell('wake',tt)*(1-.2*ease((u-T1)/2))+swell('storm',tt)*1.15*ease((u-T1)/2.2)*(1-.9*ease((u-c[2][0]-3)/3)),'moon',h=.5,pitch=25); g=UP(g); f=ease((u-T0+.2)/.8)*(1-ease((u-T1)/.6))
    if f>0: b=cv2.GaussianBlur(g,(0,0),3); g=np.clip(g+f*1.3*(g-b)+.035*f,0,1)
    return g
def s_ice(u,S):
    c=S['cap']; T0=c[0][0]+.5; T1=c[1][0]+(c[1][1]-c[1][0])*.62; tt=min(u,T0)+max(0,u-T1); g=UP(water(tt,swell('wake',tt)*1.2,'window',h=.5,pitch=25)); f=ease((u-T0+.2)/.8)*(1-ease((u-T1)/1.2))
    if f>0: b=cv2.GaussianBlur(g,(0,0),3); g=np.clip(g+f*1.3*(g-b)+.035*f,0,1)
    return g
# ---------- steps and rhythm (their times are also used by the music)
def step_times(S):
    if S['p'].get('alt'): return [.8+1.05*i for i in range(int(S['D']/1.05))]
    c=S['cap'][1][0]; return [.6+1.25*i for i in range(int((c-.4)/1.25))]+list(np.cumsum([c+.5]+[1.6,1.6,.62,.62,.62,.62,1.05,1.05,1.05,1.05,1.05]))
def s_steps(u,S):
    ts=[t for t in step_times(S) if t<S['D']-.5]; far=S['p'].get('far'); ds=[((-.10,.10)[i%2],.62+(i%9)*(.17 if far else .13),t,.034,.0115) for i,t in enumerate(ts)]
    return UP(water(u,swell('calm',u),'lantern' if not far else 'moon',ds,h=.55,pitch=25,fov=44))
def beat_times(S):
    t=S['p']['t']; D=S['D']; c=S['cap']
    if t=='one': return [(5.2+3.2*i,.05) for i in range(int((D-5.5)/3.2))]
    if t=='two': m=c[1][0]; return [(1.2+2.4*i,.055) for i in range(int((m-1.4)/2.4))]+[q for i in range(4) for q in((m+.3+2.7*i,.024),(m+1.0+2.7*i,.055)) if q[0]<D-1]
    return []
def s_rhythm(u,S):
    if S['p']['t']=='flow':
        k=ease((u-S['cap'][1][0]-.5)/5); return UP(water(u*.8,swell('calm',u)+swell('heavy',u*.8)*(.12+.95*k),'lantern',h=.6,pitch=21,fov=46))
    ds=[(.02 if a>.03 else -.16,1.0 if a>.03 else .9,t,a,.0115) for t,a in beat_times(S)]; return UP(water(u,swell('calm',u),'lantern',ds,h=.45,pitch=24,focus=1.0))
# ---------- lines of light
def lines(P,alpha,th=2,glow=5,scale=1.0):
    g=np.zeros((H,W),np.float32)
    for (x,y),a in zip(P,alpha):
        if a<=.004: continue
        l=np.zeros((H,W),np.uint8); cv2.polylines(l,[np.stack([x*8,y*8],1).astype(np.int32)],False,255,th,cv2.LINE_AA,3); g=np.maximum(g,l.astype(np.float32)*(a/255))
    q=cv2.GaussianBlur(cv2.resize(g,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),glow); return np.clip(g+cv2.resize(q,(W,H))*1.1,0,1)
NS=7; X8=np.linspace(0,W,241)
def plucks(S):       # (time, string 0..6 low..high, strength)
    m=S['p']['mode']; D=S['D']; r=np.random.default_rng(S['i']+17); c=S['cap']
    if m=='pluck': return [(.5+.62*i,[1,3,4,6,5,3,2,4,5,1,3,6][i%12],.9-.03*i) for i in range(int((D-1)/.62))]
    if m=='piece': return [(.4+.46*i,int([0,2,4,5,4,2,1,3,5,6,5,3][i%12]),.75) for i in range(int((c[1][0]-.6)/.46))]+[(c[1][0]+.2,1,.8),(c[1][0]+3.6,4,.7),(c[1][0]+7.2,6,.6),(c[1][0]+9.4,2,.6)]
    if m=='tune': return [(5.4+2.3*i,i%7,.6) for i in range(int((D-6)/2.3))]
    if m=='slow': return [(1.0,1,.8),(4.6,4,.7),(8.4,3,.7),(12.9,5,.7),(D-2.6,0,.9)]
    if m=='tension': return [(c[0][1]+.35,3,.35),(c[1][1]+.3,3,.5),(c[2][1]+.15,3,1.)]
def s_strings(u,S):
    m=S['p']['mode']; P=[];A=[]; pl=plucks(S); c=S['cap']; k=X8/W
    for j in range(NS):
        if m in('tension',) and j!=3: continue
        y0=H*(.20+.095*j) if m!='tension' else H*.47; sag=0
        if m=='tune': sag=(1-ease((u-1.2-.75*j)/5))*(70+22*((j*3)%4))
        if m=='tension': sag=190*(1-ease((u-c[1][0]+.2)/1.6));
        base=y0+sag*4*k*(1-k); amp=0
        for t,s,g in pl:
            d=u-t
            if s!=j or d<0: continue
            q=.75 if m!='tension' else [1.6,1.6,9,.42][sum(u>c[z][1] for z in range(3))]; amp+=g*np.exp(-d*q)*min(1,d/.02+.2)
        n=1+j%3 if m!='tension' else 2; shp=(np.sin(np.pi*n*k)+.35*np.sin(np.pi*(n+1)*k)); br=.32+.5*min(1,amp)
        if m=='tension' and c[1][1]<u<c[2][0]: shp=np.sin(np.pi*7*k)*.25; br=.75
        if amp<.02: P.append((X8,base)); A.append(br)
        else:
            for z in range(5): P.append((X8,base+shp*amp*30*np.cos(2*np.pi*(7+j)*(u+z/5/7/2)))); A.append(br*(.75 if z==0 else .4))
    return lines(P,A)+.012+.03*np.exp(-((YY-H*.45)/330)**2)
def s_return(u,S):
    c=S['cap']; t0,t1=.5,c[2][0]; q=np.linspace(max(0,u-9),u,260)
    def pos(t):
        a=np.clip((t-t0)/4,0,1); w=a*np.where(t<t1,1,np.exp(-np.maximum(0,t-t1)*.62)); return W/2+470*w*np.sin(1.15*t+.4),H*.45+190*w*np.sin(1.83*t)
    x,y=pos(q); g=np.zeros((H,W),np.float32)
    for i in range(0,250,10): cv2.polylines(g,[np.stack([x[i:i+11]*8,y[i:i+11]*8],1).astype(np.int32)],False,float(.02+.34*(i/250)**2),2,cv2.LINE_AA,3)
    px,py=pos(np.array([u])); d=np.sqrt((XX-px[0])**2+(YY-py[0])**2); c0=np.sqrt((XX-W/2)**2+(YY-H*.45)**2)
    return g+.95/(1+np.exp((d-9)/1.4))+.22*np.exp(-d/46)+.13*np.exp(-((c0-26)/1.6)**2)+.012
def s_pendulum(u,S):
    g=np.zeros((H,W),np.float32); L=760; x0,y0=W/2,-90
    f=lambda t:.42*np.sin(1.72*t-.3)
    for z in range(16,-1,-1):
        a=f(u-z*.05); x,y=x0+L*np.sin(a),y0+L*np.cos(a); al=.10*(1-z/17) if z else .6; l=np.zeros((H,W),np.uint8); cv2.line(l,(int(x0*8),int(y0*8)),(int(x*8),int(y*8)),255,1 if z else 2,cv2.LINE_AA,3); cv2.circle(l,(int(x*8),int(y*8)),30*8,255,-1,cv2.LINE_AA,3); g=np.maximum(g,l.astype(np.float32)/255*al*(1.25 if z==0 else 1))
    return g+.012+.05*np.exp(-(((XX-W/2)/620)**2+((YY-H*.72)/60)**2))
def s_groove(u,S):
    c=S['cap']; P=[];A=[]; k=np.linspace(0,1,200); x=260+1400*k; T=1.25; r=np.random.default_rng(3)
    base=lambda:H*.45-110*np.sin(k*np.pi*2)*np.exp(-((k-.5)/.42)**2); n1=int((c[2][0]-.6)/T); q=[]
    for i in range(int(S['D']/T)+1):
        t0=.4+i*T; f=np.clip((u-t0)/T,0,1); d=r.normal(size=3)
        if f<=0: continue
        y=base();
        if i>=n1: y=y+(70*d[0]*np.sin(np.pi*k)+60*d[1]*np.sin(2*np.pi*k)+38*d[2]*np.sin(3*np.pi*k))
        else: y=y+1.2*d[0]
        m=max(2,int(200*f)); P.append((x[:m],y[:m])); A.append(.9*np.exp(-max(0,u-t0-T)*.10)*(.55 if i>=n1 else .75))
    dim=1-.75*ease((u-c[2][0])/3)
    A=[a*(dim if j<n1 else 1) for j,a in enumerate(A)]; return lines(P,A,2,6)+.012
def s_rings(u,S):
    g=np.zeros((H,W),np.float32); cx=lambda t:W/2+190*np.sin(.42*t)*ease(t/4); cy=lambda t:H*.44+60*np.sin(.63*t)*ease(t/4)
    for i in range(5):
        lag=0 if i==0 else .7+.12*i; X,Y=cx(u-lag),cy(u-lag)
        if i: a=np.pi/2*i+np.pi/4+.10*u; X+=360*np.cos(a); Y+=235*np.sin(a)
        d=np.sqrt((XX-X)**2+(YY-Y)**2); R=92 if i==0 else 50; k=ease((u-.6*i-(1.5 if i else 0))/1.6); g+=k*((.62 if i==0 else .34)*np.exp(-((d-R)/2.0)**2)+(.34 if i==0 else .08)/(1+np.exp((d-R)/6)))
    return g+.012
def s_cage(u,S):
    g=clip('pondA',u+2); c=S['cap']; k=ease((u-c[2][0]-.5)/5); o=ease((u-c[1][0]+.5)/3); b=np.zeros((H,W),np.float32)
    for i in range(-6,7):
        x=W/2+i*(330-165*k); w=2+11*k; b=np.maximum(b,np.clip((w-np.abs(XX[:1]-x))/2+.5,0,1)*np.ones((H,1),np.float32))
    return g*(1-b*o)*(1-.35*k)+.02*b*o+.18*(1-k)*b*o
# ---------- paper: shadow of one line; ink
PAPER=lambda:memo('paper',lambda:.80*np.clip(1-.42*np.clip(np.sqrt(((XX-W/2)/(W/2))**2+((YY-H/2)/(H/2))**2)-.35,0,1)**1.6,0,1).astype(np.float32))
POS=[(-68,0),(-6,0),(38,0),(-42,300),(-138,-300)]       # angle, shift of the hand
def shadow(st,al,blur):
    l=np.zeros((H//2,W//2),np.uint8); a=np.radians(st[0]); x,y=W/4-60*np.cos(a)+st[1]/2,H*.27+40; L=330
    cv2.line(l,(int((x-70*np.cos(a))*8),int((y-70*np.sin(a))*8)),(int((x+L*np.cos(a))*8),int((y+L*np.sin(a))*8)),255,5,cv2.LINE_AA,3); return cv2.resize(cv2.GaussianBlur(l,(0,0),blur),(W,H)).astype(np.float32)*(al/255)
def s_five(u,S):
    c=S['cap']; t=[c[i+1][0]-.35 for i in range(5)]; st=np.array(POS[0],float)
    for i in range(1,5): st=st+(np.array(POS[i],float)-np.array(POS[i-1],float))*ease((u-t[i])/1.3)
    g=PAPER().copy(); s=np.zeros((H,W),np.float32)
    for i in range(5):
        if u>t[i]+1.2: s=np.maximum(s,shadow(POS[i],.20,4.))
    s=np.maximum(s,shadow(st,1.35*ease((u-t[0]+.8)/1.4),1.7)); return g*(1-.88*np.clip(s,0,1))
def s_morph(u,S):
    f=lambda t:(-30+46*np.sin(.55*t)+14*np.sin(1.3*t),150*np.sin(.37*t)); s=np.zeros((H,W),np.float32)
    for z in range(9,-1,-1): s=np.maximum(s,shadow(f(u-z*.42),1.3 if z==0 else .30*(1-z/10),1.7+z*1.1))
    return PAPER()*(1-.88*np.clip(s,0,1))
INKS=('columns','circle','dance','hold','write','threefeet')
def ink_sim(k,sec):
    w,h=1280,720; r=np.random.default_rng(INKS.index(k)+21); n=int(sec*24)+30; D=np.zeros((h,w),np.float32); ys,xs=np.mgrid[:h,:w].astype(np.float32)
    def noise(s): q=cv2.GaussianBlur(r.normal(size=(h//8,w//8)).astype(np.float32),(0,0),s/8); return cv2.GaussianBlur(cv2.resize(q/q.std(),(w,h),interpolation=cv2.INTER_CUBIC),(0,0),7)
    N=[(noise(s),noise(s),a) for s,a in((130,60),(62,26),(30,9))]; tex=cv2.blur(r.normal(size=(h,w)).astype(np.float32),(31,1)); tex/=tex.std(); p=np.linspace(0,1,1200); ST=[]
    taper=lambda a,b:np.clip(p*a,0,1)**.5*np.clip((1-p)*b,0,1)**.8
    if k=='circle': th=-2.2+p*5.75; ST=[(640+205*np.cos(th),322+200*np.sin(th),(23+8*np.sin(p*7+1))*taper(16,2.0)+1.2,.5,3.4)]
    if k=='columns':
        for i in range(6):
            x=990-i*140; y0=95
            for j in range(4): L=r.uniform(55,95); ST.append((x+r.normal(0,5)+10*np.sin(p*3+j),y0+L*p,(9+4*np.sin(p*5+j))*taper(9,2.5)+1,.4+.42*(i*4+j)*.62,.42)); y0+=L+r.uniform(22,42)
    if k=='dance': ST=[(260+760*p+130*np.sin(p*7),330+190*np.sin(p*5.2+.4)*(1-.35*p),(15+12*np.sin(p*11+1))*taper(14,2.)+1.5,.5,3.8)]
    if k=='hold': ST=[(250+780*p,350-60*np.sin(p*2.6),(17+5*np.sin(p*6))*taper(18,1.8)+1.3,.5,2.6)]
    if k=='write':
        for i in range(5): ST.append((190+900*p,130+82*i+11*np.sin(p*(34+6*i)+i)*np.sin(p*9+i)**2,(5+2.4*np.sin(p*40+i))*taper(20,5)+.8,.4+1.5*i,1.5))
    if k=='threefeet':
        for x in(200,):
            for j in range(4): ST.append((x+230*p*0+75*j+34*p,330-95*np.sin(np.pi*j/3)*1.0+8*p,10*taper(9,3)+1,.5+.3*j,.25))
        ST.append((560+210*p,330+14*np.sin(p*9),3.2+2.2*np.sin(p*8)**2,2.4,1.6)); ST.append((950+90*p,330+6*p,40*np.sin(np.pi*np.clip(p*1.02,0,1))**.5+4,4.6,.8))
    end=max(s[3]+s[4] for s in ST)+dict(columns=.6,threefeet=1.5).get(k,.7); o=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','gray','-s',f'{w}x{h}','-r','24','-i','-','-pix_fmt','yuv420p','-threads','1','-c:v','libx264','-preset','ultrafast','-g','1','-crf','10',f'clips/ink_{k}.mp4'],stdin=subprocess.PIPE)
    for i in range(n):
        t=i/24
        for X,Y,wd,t0,du in ST:
            a,b=(int(1200*min(1,max(0,(q-t0)/du))**.85) for q in(t,t+1/24))
            if b>a:
                q=np.zeros((h,w),np.float32)
                for z in range(a,min(b,1200)): cv2.circle(q,(int(X[z]*8),int(Y[z]*8)),int(max(1,wd[z])*8),1,-1,cv2.LINE_AA,3)
                D=np.maximum(D,cv2.GaussianBlur(q,(0,0),1.1)*np.clip(.93+.10*tex,0,1).astype(np.float32))
        g=min(1,max(0,(t-end)/5))**1.3*1.1; th=t*.22
        if g>0:
            psi=sum(A*(np.cos(th+z)*a_+np.sin(th+z)*b_) for z,(a_,b_,A) in enumerate(N)); vy,vx=np.gradient(psi); D=cv2.remap(D,(xs-vy*g).astype(np.float32),(ys+vx*g).astype(np.float32),cv2.INTER_CUBIC); D=np.clip(D,0,1.2)*(1-.0012*g)
            if i%3==0: D=cv2.GaussianBlur(D,(0,0),.42+.25*g)
        o.stdin.write((np.clip(D,0,1)*255).astype(np.uint8).tobytes())
    o.stdin.close(); o.wait()
class Ink:
    def __init__(s,k): s.c=cv2.VideoCapture(f'clips/ink_{k}.mp4'); s.n=int(s.c.get(7)); s.i=-9; s.f=None
    def at(s,u):
        j=min(s.n-2,max(0,int(round(u*FPS))))
        if j!=s.i:
            if j!=s.i+1: s.c.set(1,j)
            ok,f=s.c.read(); s.i=j
            if ok: s.f=np.clip((f[...,0].astype(np.float32)-2)/250,0,1)
        return s.f
def s_ink(u,S): d=np.clip(UP(memo('ink'+S['p']['k'],lambda:Ink(S['p']['k'])).at(u)),0,1); return PAPER()*(1-.965*d**.75)
# ---------- wooden floor, window light
def floor_tex():
    r=np.random.default_rng(12); w,h=1400,2200; t=np.zeros((h,w),np.float32); pw=100
    n1=cv2.resize(cv2.GaussianBlur(r.normal(size=(h//40,w//2)).astype(np.float32),(0,0),1),(w,h),interpolation=cv2.INTER_CUBIC); n2=cv2.resize(r.normal(size=(h//14,w)).astype(np.float32),(w,h),interpolation=cv2.INTER_LINEAR)
    wob=cv2.resize(cv2.GaussianBlur(r.normal(size=(h//60,w//60)).astype(np.float32),(0,0),1.5),(w,h),interpolation=cv2.INTER_CUBIC); x=np.arange(w)[None]
    for i in range(w//pw): t[:,i*pw:(i+1)*pw]=r.uniform(.72,1.0);
    t+=.10*np.sin((x+90*wob)/5.5)*.5+.09*n1+.04*n2; e=np.mod(x,pw); t*=1-.75*np.exp(-(np.minimum(e,pw-e)/1.6)**2)
    for i in range(w//pw):
        for y in r.integers(0,h,2): t[y:y+3,i*pw:(i+1)*pw]*=.35
    return t
def leaf():
    m=np.ones((700,700),np.float32); r=np.random.default_rng(6)
    def br(x,y,a,l,wd,n):
        if n==0: return
        x2,y2=x+l*np.cos(a),y+l*np.sin(a); cv2.line(m,(int(x),int(y)),(int(x2),int(y2)),.1,max(1,int(wd)),cv2.LINE_AA)
        if n<4:
            for _ in range(3): cv2.ellipse(m,(int(x2+r.normal(0,10)),int(y2+r.normal(0,10))),(int(r.uniform(5,12)),4),r.uniform(0,180),0,360,.15,-1,cv2.LINE_AA)
        for _ in range(3): br(x2,y2,a+r.normal(0,.5),l*r.uniform(.6,.85),wd*.6,n-1)
    br(-10,520,-.35,170,10,6); return cv2.GaussianBlur(m,(0,0),4)
def s_floor(u,S):
    c=cam(h=1.15,pitch=27,fov=48); T=memo('ft',floor_tex); L=memo('lf',leaf); D=S['D']
    def geo(): return np.clip(cv2.resize(c.X,(W,H)),-6,6),np.clip(cv2.resize(c.Y,(W,H)),0,12)
    X,Y=memo('fg',geo); base=memo('fb',lambda:cv2.remap(T,((X+3.5)*200).astype(np.float32),(Y*170).astype(np.float32),cv2.INTER_AREA if 0 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT))
    s=(.0 if S['p'].get('drift') is None else .35)*u/D+.012*u; a=.42; x=X*np.cos(a)+(Y-2.6)*np.sin(a)-.1+s; y=-X*np.sin(a)+(Y-2.6)*np.cos(a)+.1
    sg=lambda v,k:1/(1+np.exp(-np.clip(v*k,-30,30))); pane=sg(.75-np.abs(x),38)*sg(1.15-np.abs(y),30); bar=1-.85*(np.exp(-(x/.028)**2)+np.exp(-((y-.05)/.035)**2)+np.exp(-((y-.62)/.03)**2)+np.exp(-((y+.55)/.03)**2)).clip(0,1)
    sw=.05*np.sin(.7*u)+.025*np.sin(1.6*u+1); lf=cv2.remap(L,((x+1.0+sw*(1+y))*330).astype(np.float32),((y+1.2+.4*sw*x)*280).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=1.)
    light=pane*bar*(.25+.75*lf); g=base*(.055+.80*light)+.045*np.exp(-((Y-5)/2.5)**2)*np.exp(-(X/1.3)**2)
    if S['p'].get('line'):
        t=.9-.75*ease((u-1)/D*1.2); q=np.abs((X-.1)*np.sin(t)-(Y-2.55)*np.cos(t)); g*=1-.85*np.clip((.030-q)/.012+.5,0,1)*(np.abs((X-.1)*np.cos(t)+(Y-2.55)*np.sin(t))<1.05)
    return g
# ---------- the end: fire on water, and the memory of the film
def s_recap(u,S):
    c=S['cap']; t=[c[0][0]+3.2,c[1][0],c[1][0]+2.2,c[2][0],c[2][0]+3.0,c[3][0]]; g=UP(water(u,swell('calm',u),'window',h=.46,pitch=22))*.55*(1-.9*ease((u-t[2])/3)); n=6; w=W//n; F=dict(D=60,i=0,cap=[[0,1,'']]*8)
    for i in range(n):
        a=ease((u-t[i]+.3)/1.1)
        if a<=0: continue
        if i==0: p=s_centre(u,F)[:,820:820+w]
        if i==1: p=s_floor(u,dict(F,p={}))[:,900:900+w]
        if i==2: q=clip('lakeB',u); d=iris(W/2,H*.47,120+70*a,.3); p=(q*np.clip((1-d)*30+.5,0,1)*1.15+q*.15)[:,W//2-w//2:W//2-w//2+w]
        if i==3: p=s_strings(u,dict(F,p=dict(mode='slow'),D=99))[:,700:700+w]
        if i==4: p=s_steps(u,dict(F,p=dict(alt=1)))[:,W//2-w//2:W//2-w//2+w]
        if i==5: p=.62*s_morph(u,dict(F,p={}))[:,W//2-w//2+60:W//2-w//2+w+60]
        g[:,i*w+5:(i+1)*w-5]=p[:,5:w-5]*a
    return g
def s_fire(u,S):
    c=S['cap']; k=ease((u-c[4][0]+1)/9); a=ease((u-c[1][0])/9); r=ease((u-c[-1][0]+1.5)/6); fl=.86+.14*np.sin(u*7.3)*np.sin(u*3.1+1)+.05*np.sin(u*17)
    if k>0: rl=np.roll(env('fire'),int(9*np.sin(u*2.3)+6*np.sin(u*5.1)),1); em=env('window')*(1-k)+rl*fl*k
    else: em=env('window')
    F=swell('calm',u)+swell('storm',u)*(.10*ease(u/3)+.85*a)*(1-.72*r); return UP(water(u,F,envmap=em.astype(np.float32),h=.52,pitch=22,fov=46,gain=1.1))
SC=dict(water=s_water,vessels=s_vessels,floor=s_floor,ink=s_ink,strings=s_strings,clip=s_clip,aperture=s_aperture,photo=s_photo,scale=s_scale,centre=s_centre,freeze=s_freeze,two=s_two,groove=s_groove,parallax=s_spot,field=s_sea,frame=s_frame,ice=s_ice,press=s_press,steps=s_steps,pendulum=s_pendulum,five=s_five,rings=s_rings,cage=s_cage,morph=s_morph,rhythm=s_rhythm,recap=s_recap,fire=s_fire)
SC['return']=s_return
TONE=dict(ink='paper',five='paper',morph='paper',floor='wood',fire='fire')
