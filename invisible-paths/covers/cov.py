# ten YouTube covers for The Invisible Paths: one strong picture, a few big words
import sys,os; sys.argv=['x']+sys.argv[1:]; A=sys.argv[1:]; sys.argv=['x']; sys.path.insert(0,'/tmp/w/ep10'); os.chdir('/tmp/w/ep10')
from vis10 import *
from PIL import Image,ImageDraw,ImageFont
import glob
FT=[f for f in glob.glob('/tmp/w/fnt2/package/**/*700Bold_Italic.ttf',recursive=True)][0]
def st(kind,p,u,D=16,cap=()): return np.asarray(SC[kind](u,dict(p=p,D=D,cap=list(cap),i=0,t0=0,kind=kind)),np.float32)
def ramp(g,cols,pts): g=np.clip(g,0,1); return np.stack([np.interp(g,pts,[c[i] for c in cols]) for i in range(3)],2).astype(np.float32)
hexc=lambda h:tuple(int(h[i:i+2],16) for i in(0,2,4))
R_=lambda g,s,pts=None:ramp(g,[hexc(c) for c in s.split()],pts or np.linspace(0,1,len(s.split())))
def lay(im,m,c): return im*(1-m[...,None])+m[...,None]*np.array(hexc(c),np.float32) if isinstance(c,str) else im*(1-m[...,None])+m[...,None]*c
def glow(im,x,y,r,c,a): return im+np.exp(-np.hypot(XX-x,YY-y)/r)[...,None]*np.array(hexc(c),np.float32)*a
def disc(x,y,r): return np.clip((r-np.hypot(XX-x,YY-y))/2+.5,0,1).astype(np.float32)
def zoom(g,z,cx,cy,ox=960,oy=540): return cv2.warpAffine(g.astype(np.float32),np.array([[z,0,ox-cx*z],[0,z,oy-cy*z]],np.float32),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def man(sc,x,yb): return cv2.warpAffine(cv2.resize(figure(),None,fx=1,fy=1),np.array([[sc,0,x-260*sc],[0,sc,yb-846*sc]],np.float32),(W,H),flags=cv2.INTER_CUBIC)
def ridge(seed,y,a,rough=1.):
    r=R(seed); x=XX[0]; q=sum(r.uniform(.5,1)*np.sin(x/w+r.uniform(0,6.3))*w for w in(610,280,130))/560+rough*sum(r.uniform(.4,1)*np.sin(x/w+r.uniform(0,6.3))*w for w in(61,33,17,8,4))/560; return y+a*q
def below(e,s=2.): return np.clip((YY-e[None])/s+.5,0,1).astype(np.float32)
def words(im,lines,x,y,size,col='F6EEDC',sh=.75,lead=.86):
    f=ImageFont.truetype(FT,size); m=Image.new('L',(W,H),0); d=ImageDraw.Draw(m)
    for i,l in enumerate(lines): d.text((x,y+i*size*lead),l,font=f,fill=255,anchor='ls')
    m=np.asarray(m,np.float32)/255; s=cv2.GaussianBlur(m,(0,0),26)*1.5+cv2.GaussianBlur(m,(0,0),7)*.7; im=im*(1-np.clip(s*sh,0,.86)[...,None]); return lay(im,m,col)
def save(n,im):
    r=np.random.default_rng(n); im=im*(1-.34*np.clip(np.hypot((XX-960)/1240,(YY-540)/760)-.55,0,1)[...,None]); im=im+r.normal(0,3.2,(H,W,1)); im=np.clip(im,0,255).astype(np.uint8); Image.fromarray(im).resize((1280,720),Image.LANCZOS).save(f'/tmp/w/cov/{n:02d}.jpg',quality=93)
def c1():   # one man, a huge sun
    im=R_(YY/H,'2A0E10 7A1F16 D9531E F2A03C F2A03C',[0,.25,.55,.8,1]); im=glow(im,1330,520,330,'FFB347',.55); im=lay(im,disc(1330,500,330),R_((YY-170)/660,'FFF0B8 FFD36A FF9A3C'))
    for s,y,a,c in((11,690,170,'8E2F1E'),(12,770,190,'5B1B18'),(13,860,200,'2F0F12')): e=ridge(s,y,a); m=below(e); im=lay(im,m*.96,c); im=im+(m*np.exp(-np.maximum(YY-e[None],0)/70))[...,None]*np.array([40,14,4],np.float32)
    e=960+60*((XX[0]-1330)/700)**2+4*np.sin(XX[0]/37); im=lay(im,below(e),'0B0506'); im=lay(im,man(.60,1330,972),'0B0506'); return words(im,['He won','every fight.'],70,330,218)
def c2():   # the glowing blade
    g=np.maximum(st('forge',{},4.),0); g=zoom(g,1.75,960,470,1230,560); im=R_(np.clip(g*1.25,0,1),'0D0708 4A1610 D9481A FFB850 FFF8E0',[0,.18,.42,.68,1]); im=glow(im,1230,560,330,'FF5A1E',.38); return words(im,['A thousand','days'],70,300,235)
def c3():   # a drop that holds the street
    g=st('glass',dict(f=(0,0),zoom=1),14.,18); g=zoom(g,1.0,960,540,1290,540); im=R_(g,'06090F 1B3242 5E8A98 D8E6DC FFFDF0'); return words(im,['Do you','see?'],70,480,270)
def c4():   # one lit window on a night mountain
    g=st('light',dict(d=(.10,.10)),6.); g=zoom(g,1.9,1132,747,1350,650); im=R_(np.clip(g*1.35,0,1),'060B18 16305A 4A74A8 A9C4E0 FFF0C0'); m=np.exp(-(np.hypot(XX-1350,YY-650)/26)**4); im=lay(im,m,'FFE9A8'); im=glow(im,1350,650,150,'FFB03A',.85); im=glow(im,1350,650,30,'FFD98A',.6); return words(im,['Alone,','not lonely'],70,300,235)
def c5():
    g=st('tree',{},9.5); g=zoom(g,1,960,540,960,400); im=R_(g,'120D0A 3B2618 B57A38 F2CE8A FFF3D6'); im=im*(1-.86*np.clip((YY-700)/170,0,1))[...,None]; return words(im,['What holds you?'],70,985,250)
def c6():   # a drop falls; rings of light
    im=R_(YY/H,'041A26 0B4656 0A3A4A 03141E'); cx,cy=1300,640; q=np.hypot((XX-cx)/1.,(YY-cy)/.36); rg=np.cos(q/19.)*np.exp(-q/330)*np.clip(q/40,0,1); im=im+(np.clip(rg,0,1)**1.6)[...,None]*np.array(hexc('BFF4EE'),np.float32)*1.05-(np.clip(-rg,0,1))[...,None]*26; im=glow(im,cx,cy-10,170,'8FE8E4',.40); d=np.maximum(np.hypot(XX-cx,(YY-300)),0); t=np.clip((300-YY)/170,0,1); rr=70*np.where(YY<300,(1-t)**.75*np.sqrt(np.clip(1-0*t,0,1)),1); body=np.where(YY<300,np.clip((rr-np.abs(XX-cx))/2+.5,0,1)*(YY>130),np.clip((70-d)/2+.5,0,1)).astype(np.float32); sh=np.clip(.35+.55*((XX-cx)/90+(YY-280)/110),0,1); im=lay(im,body,R_(sh,'E9FFFC 7FD3D4 1E7684 BFF4EE')); im=glow(im,cx-24,285,13,'FFFFFF',1.1); return words(im,['Become','water'],70,480,270)
def c7():
    g=st('flame',dict(m='wild'),6.); g=zoom(g,1.35,960,700,1370,690); im=R_(g,'0B0506 4A100A D23C12 FFA22E FFF4C8',[0,.2,.5,.76,1]); im=glow(im,1370,560,420,'FF4A16',.28); return words(im,['Before','you fight'],70,440,250)
def c8():   # the gate, and the sun in it
    g=st('gates',{},1.); X0=960; g=zoom(g,1.4,960,690,1340,690); im=R_(g,'160608 7A2018 E0703A FBC98A FFF0D0'); k=np.clip((g-.22)/.12,0,1)*np.clip((640-YY)/3,0,1); im=lay(im,disc(1340,520,200)*k,R_((YY-320)/400,'FFF3C4 FFDD80 FFB04A')); im=glow(im,1340,560,260,'FF9A40',.30); im=lay(im,man(.40,1340,960),'120506'); return words(im,['There is','no secret'],70,440,250)
def c9():
    g=st('bowl',dict(glow=1,z=(1.25,1.25),cy=540),9.); im=R_(np.clip(g*1.12,0,1),'0C0907 4A3020 A87440 F8D494 FFFBE8'); im=glow(im,960,520,360,'FFB860',.26); return words(im,['What is nothing?'],70,235,250)
def c10():
    g=st('hill',dict(k=(1,1),who=(.42,.42)),8.); g=zoom(g,1.42,980,560,1360,600); im=R_(g,'121A10 3A5230 B0A048 F9C964 FFF4C8'); im=glow(im,1680,200,420,'FFE08A',.35); return words(im,['It was','always here'],70,330,235)
if __name__=='__main__':
    for n in ([int(a) for a in A] or range(1,11)): save(n,globals()[f'c{n}']())
