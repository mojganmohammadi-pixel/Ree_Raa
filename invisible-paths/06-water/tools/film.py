import sys,json,subprocess,os
from water import *
from PIL import Image,ImageDraw,ImageFont
FPS=24; ME=json.load(open('/tmp/w/meta.json')); B={m['key']:m for m in ME}; KEYS=[m['key'] for m in ME]; T=ME[-1]['start']+ME[-1]['frames']/24
st=lambda k:B[k]['start']; en=lambda k:st(k)+B[k]['frames']/24
ease=lambda x:(lambda x:x*x*x*(x*(6*x-15)+10))(min(1,max(0,x)))
SW=B['states']['caps']
# every falling drop, in film time: (x,y,time,strength,radius) per scene. Sound uses the same list.
DROPS=dict(
 drop=[(-.02,.95,.9,.05,.011),(.17,1.18,4.9,.03,.009),(-.02,.95,8.3,.05,.011),(-.24,.86,12.4,.022,.008),(-.02,.95,B['drop']['caps'][3][0]+.95,.06,.012)],
 title=[(0,1.05,3.0,.06,.012)],
 welcome=[(-.02,.95,B['welcome']['caps'][0][1]+.9,.06,.012)])
CLIPS={ # source, start, crop (x,y,w) in a 1280x720 picture, speed, gamma, gain
 'stream':('bb4d21ae',7.5,(110,140,1030),.6,1.35,.52),
 'river':('716dfd70',.4,(60,215,890),.7,1.35,.62),
 'lake':('122af79e',2,(120,60,1100),.7,1.15,.8),
 'question':('1d919900',9,(0,0,1280),.5,1.15,.72),
 'change':('7538ced9',2.5,(0,0,1280),.7,1.25,.72),
 'ask':('1d919900',35.5,(0,0,1280),.5,1.2,.7)}
LEN={'stream':B['stream']['frames'],'river':B['river']['frames']+B['four']['frames'],'lake':B['four']['frames'],'question':B['question']['frames'],'change':B['change']['frames'],'ask':B['ask']['frames']}
def extract(k):
    s,a,(x,y,w),sp,_,_=CLIPS[k]; h=w*9//16; n=LEN[k]+40
    vf=f'fps=30,setpts=N/24/TB,hqdn3d=3:2:6:6,crop={w}:{h}:{x}:{y},scale={W}:{H}:flags=lanczos,cas=.4,format=gray'
    subprocess.run(['ffmpeg','-v','error','-y','-threads','1','-ss',str(a),'-i',f'src/{s}.mp4','-vf',vf,'-r','24','-frames:v',str(n),'-f','rawvideo',f'raw/{k}.gray'],check=True); print(k,os.path.getsize(f'raw/{k}.gray')//(W*H),n)
_c={}
def clip(k,u):
    if k not in _c:
        v=np.memmap(f'raw/{k}.gray',np.uint8,'r').reshape(-1,H,W); lo,hi=np.percentile(v[::30,::4,::4],(1,99.5)); _,_,_,_,g,gain=CLIPS[k]
        _c[k]=v,((np.clip((np.arange(256)-lo)/(hi-lo),0,1)**g)*gain).astype(np.float32)
    v,l=_c[k]; return l[v[min(len(v)-1,max(0,int(u*FPS)))]].copy()
CAMS={}
def cam(*a,**k):
    q=(a,tuple(k.items()))
    if q not in CAMS: CAMS[q]=Cam(*a,**k)
    return CAMS[q]
def photo():
    if 'ph' not in _c:
        im=Image.open('/tmp/w/col_a').convert('L'); 
        im=np.asarray(im); a=np.where((im>25).mean(1)>.12)[0]; a=a[(a>250)&(a<im.shape[0]-250)]; im=im[a[0]+6:a[-1]-6]; print(im.shape); h,w=im.shape; im=im[:,24:w-10]; h,w=im.shape
        cw=w; ch=int(cw*9/16); y=int((h-ch)*.45); _c['ph']=cv2.resize(im[y:y+ch],(int(W*1.12),int(H*1.12)),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255
    return _c['ph']
YY,XX=np.mgrid[:H,:W].astype(np.float32)
TW={'lo':(1.2,.25)}
def simw(k,u,amp=.00007,lam=.25,**kw):
    ds=DROPS.get(k,[]); c=cam(**kw); g=surface(c,drops(rebound(ds),u)+swell(u+7,amp,lam),focus=.98); falling(g,c,ds,u); return g
def scene(k,u,t):
    if k=='drop': return simw(k,u,h=.42,pitch=24)
    if k in('stream','question','ask'): return clip(k,u)
    if k=='river': return clip('river',u)
    if k=='four':
        c=B[k]['caps']; t0=c[1][0]; ap=[t0+.0,t0+1.05,t0+2.3,t0+3.5]; g=clip('river',u+B['river']['frames']/24)*(1-ease((u-ap[0]+.9)/1.2)); w=W//4
        for i in range(4):
            a=ease((u-ap[i]+.25)/.9)
            if a<=0: continue
            if i==0: p=surface(cam(h=.42,pitch=24),drops(rebound([(0,.95,ap[0]+.35,.055,.011),(0,.95,ap[0]+4.6,.055,.011)]),u)+swell(u,.00007,.25)); falling(p,cam(h=.42,pitch=24),[(0,.95,ap[0]+.35,.055,.011),(0,.95,ap[0]+4.6,.055,.011)],u); p=p[:,W//2-w//2+20:W//2+w//2+20]
            if i==1: p=clip('stream',u)[:,620:620+w]
            if i==2: p=clip('river',.2+max(0,u-2)*.62)[:,760:760+w]
            if i==3: p=surface(cam(h=.9,pitch=11,fov=50),swell(u*.8,.010,.75,1.2,2)+swell(u,.0012,.16,.9,2),gain=1.5)[:,300:300+w]
            g[:,i*w+5:(i+1)*w-5]=p[:,5:w-5]*a
        return g
    if k=='vessel':
        c=B[k]['caps']; a1,a2,a3=c[1][0]-.6,c[2][0]-.7,c[3][0]-.6
        g=surface(cam(h=.62,pitch=30),swell(u,.00016+.0002*ease((u-a2)/2),.28)+drops(rebound([(0,.95,a1+1.6,.03,.01)]),u),gain=1.25)
        s=ease((u-a2)/2.2); o=ease((u-a3)/3.2)   # circle -> narrow path -> no edge
        rx=300*(1-s)+105*s; ry=300*(1-s)+760*s; bend=s*(1-o)*(95*np.sin(YY/H*5.2+u*.25)+40*np.sin(YY/H*11+1.3))
        rx+=o*1700; ry+=o*1500; e=2+3*s; d=(np.abs((XX-W/2-bend)/rx)**e+np.abs((YY-H/2)/ry)**e)**(1/e)
        m=np.clip((1-d)*min(rx,ry)/3+.5,0,1); rim=np.exp(-((d-1.0)*min(rx,ry)/2.2)**2)*.35*(1-o)
        return (g*m+rim)*ease((u-.5)/2.2)+.012*(1-m*ease((u-.5)/2.2))
    if k=='title': return simw(k,u,h=.55,pitch=27)*.62
    if k=='measure':
        p=photo(); z=1-.05*u/13; cw,ch=W*1.12*z,H*1.12*z; a=ease((u-B[k]['caps'][1][0]+.6)/5.5)
        mx=(W*1.12-cw)/2+XX*cw/W; my=(H*1.12-ch)/2+YY*ch/H
        if a>0:
            sx,sy=slopes(swell(u,.0013,.30,1.1,1)); sx,sy=(cv2.resize(q[:288],(W,H),interpolation=cv2.INTER_CUBIC) for q in(sx,sy)); low=np.clip((YY/H-1+1.35*a)/.45,0,1)
            mx=mx+sx*420*a*low; my=my+sy*560*a*low
        return cv2.remap(p,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)*.8
    if k=='change': return clip(k,u)
    if k=='ink':
        v=np.memmap('raw/ink.gray',np.uint8,'r').reshape(-1,720,1280); d=cv2.resize(np.asarray(v[min(len(v)-1,int(u*FPS))]),(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255
        return .80*(1-.965*np.clip(d,0,1)**.75)*VIG
    if k=='states':
        q=[c[0] for c in SW]; w=lambda i,r=1.1:ease((u-q[i]+.35)/r)
        calm=.00006; F=swell(u,calm,.25)
        F=F+swell(u,.0075*w(2)*(1-w(3)),.95,1.3,2)                    # heavy
        F=F+swell(u,.00055*w(3,.8)*(1-w(4,.9)),.085,.4,1)             # quick
        F=F+swell(u,.0062*w(5,1.4),.5,1.35,1)+swell(u,.0011*w(5,1.4),.11,1.0,1)  # strong
        return surface(cam(h=.62,pitch=20,fov=46),F,gain=1.1)
    if k=='welcome': return simw(k,u,h=.42,pitch=24)
VIG=1-.42*np.clip(np.sqrt(((XX-W/2)/(W/2))**2+((YY-H/2)/(H/2))**2)-.35,0,1)**1.6
_x=np.linspace(0,1,1024); _s=np.clip(_x,0,1)**(1/1.75)
LUT=np.stack([np.interp(_s,(0,.25,.6,1),v) for v in((8,48,140,236),(10,57,152,239),(13,67,163,238))],1).astype(np.float32)   # black, blue-grey, fog white
WARM=np.stack([np.interp(_s,(0,.25,.6,1),v) for v in((14,62,160,238),(12,54,150,232),(11,46,134,219))],1).astype(np.float32)
_g=np.random.default_rng(3); GR=[cv2.GaussianBlur(_g.normal(0,1,(H,W)).astype(np.float32),(0,0),.8)[...,None]*5.5 for _ in range(5)]
FI='fonts/CG-Italic.ttf'; 
def tx(key,draw):
    if key not in _c: m=Image.new('L',(W,H)); draw(ImageDraw.Draw(m)); _c[key]=np.asarray(m,np.float32)[...,None]/255
    return _c[key]
def spaced(d,y,s,f,tr):
    w=sum(d.textlength(c,font=f)+tr for c in s)-tr; x=(W-w)/2
    for c in s: d.text((x,y),c,font=f,fill=255,anchor='ls'); x+=d.textlength(c,font=f)+tr
IN=lambda s,w='Light':ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf',s)
SE=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf',s)
def wrap(d,s,f):
    if d.textlength(s,font=f)<1350: return [s]
    w=s.split(); i=min(range(1,len(w)),key=lambda i:abs(d.textlength(' '.join(w[:i]),font=f)-d.textlength(' '.join(w[i:]),font=f))-(60 if w[i-1][-1] in '.,?' else 0)); return [' '.join(w[:i]),' '.join(w[i:])]
def cap(s):
    def dr(d):
        f=IN(35,'Regular'); L=wrap(d,s,f)
        for i,l in enumerate(L): d.text((W/2,H-78-(len(L)-1-i)*50),l,font=f,fill=255,anchor='ms')
    return tx('c'+s,dr)
XF=.7
GRAD=(np.linspace(0,1,330)**1.1)[:,None,None]
def frame(t):
    i=max(j for j,m in enumerate(ME) if m['start']<=t+1e-6); k=KEYS[i]; u=t-ME[i]['start']; g=scene(k,u,t); warm=float(k=='ink')
    c=lambda g,wm:(WARM if wm else LUT)[(np.clip(g*VIG if not wm else g,0,1)*1023).astype(np.int16)]
    im=c(g,warm)
    e=ME[i]['start']+ME[i]['frames']/24-t                         # soft dissolve into the next picture
    if e<XF and i+1<len(ME): im=im*(e/XF)**1+c(scene(KEYS[i+1],0,t),KEYS[i+1]=='ink')*(1-e/XF)
    cream=np.array((238,236,228),np.float32)
    for m in ME[max(0,i-1):i+1]:
        for a,b,s in m['caps']:
            a+=m['start'];b+=m['start']+.35
            if a-.15<t<b and s!='After earth, water.' and 'Welcome' not in s:
                al=min(1,(t-a+.15)/.25,(b-t)/.25); x=cap(s)*al; y0=H-190
                if m['key']=='ink': im[y0:]=im[y0:]*(1-x[y0:]*.92)+np.array((30,28,27),np.float32)*x[y0:]*.92; continue
                sh=cv2.GaussianBlur(x[y0:,:,0],(0,0),9)[...,None]; im[H-330:]=im[H-330:]*(1-.55*al*GRAD); im[y0:]=im[y0:]*(1-np.clip(sh*1.5,0,.6)); im[y0:]=im[y0:]*(1-x[y0:]*.95)+cream*x[y0:]*.95
    if k=='title':
        a=ease((u-2.6)/1.5)*ease((en(k)-t-.1)/.8)
        x=tx('T',lambda d:(spaced(d,560,'WATER',ImageFont.truetype(CG,230),46),d.text((W/2,650),'The Intelligence of Change',font=ImageFont.truetype(CGI,58),fill=255,anchor='ms'),spaced(d,905,'THE INVISIBLE PATHS   ·   MIYAMOTO MUSASHI   ·   SIX',IN(23),7)))*a
        im=im*(1-.45*a); im=im*(1-x)+cream*x
    if k=='welcome':
        a=ease((u-B[k]['caps'][0][1]-1.4)/1.6); x=tx('W',lambda d:(d.text((W/2,535),'The Invisible Paths',font=ImageFont.truetype(CGI,124),fill=255,anchor='ms'),spaced(d,625,'REERAA',IN(22),9)))*a
        im=im*(1-.4*a); im=im*(1-x)+cream*x
    im=im+GR[int(t*FPS)*3%5]
    f=min(1,(t+.15)/.5,(T-t)/1.6); return np.clip(im*max(0,f),0,255).astype(np.uint8)
import glob
CG,CGI=(glob.glob('/tmp/w/fonts/'+n) or ['/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf'] for n in('CG-Regular.ttf','CG-Italic.ttf')); CG,CGI=CG[0],CGI[0]
if __name__=='__main__':
    m=sys.argv[1]
    if m=='extract': extract(sys.argv[2])
    if m=='at':
        for x in sys.argv[2:]: cv2.imwrite(f'st_{float(x):07.2f}.jpg',cv2.resize(frame(float(x))[...,::-1],(960,540),interpolation=cv2.INTER_AREA))
    if m=='part':
        a,b,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-threads','1','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p',o],stdin=subprocess.PIPE)
        for j in range(a,b): p.stdin.write(frame(j/FPS).tobytes())
        p.stdin.close(); p.wait()
