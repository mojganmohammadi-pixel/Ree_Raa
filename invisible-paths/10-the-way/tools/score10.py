# nine pieces for Water, one for each part; every picture event (drop, step, string) has its own sound at the same moment
import sys,subprocess,json,numpy as np
from scipy.signal import butter,sosfiltfilt,sosfilt,fftconvolve
from scipy.io import wavfile
cid=sys.argv[1]; sys.argv=['x']
import film10 as F, vis10 as V
SR=48000; ci,title,SS=F.load(cid); T=SS[-1]['t0']+SS[-1]['D']; N=int(SR*(T+7)); rng=np.random.default_rng(1010+ci)
S={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11,'Bb':10,'Eb':3,'F#':6}; midi=lambda n:12*(int(n[-1])+1)+S[n[:-1]]; hz=lambda n:440*2**((midi(n)-69)/12)
have={12*(o+1)+v:f'{k}{o}v6.mp3' for o in range(9) for k,v in(('C',0),('D#',3),('F#',6),('A',9))}; ca={}
A_=lambda:np.zeros((N,2),np.float32)
P,Q,D,PAD,PC=A_(),A_(),A_(),A_(),A_()      # piano, plucks, drops, pads+cello, percussion
def add(B,t,x,g,p=0):
    i=int(t*SR)
    if i<0 or i>=N: return
    x=x[:N-i]; x=x if x.ndim==2 else x[:,None]; B[i:i+len(x)]+=(x*g*np.array([1-max(0,p),1+min(0,p)])).astype(np.float32)
def piano(n,t,g,p=0):
    if n not in ca:
        m=midi(n);b=min((k for k in have if 24<=k<=96),key=lambda k:abs(k-m));r=int(SR*2**((m-b)/12))
        x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','/tmp/w/pn/package/audio/'+have[b],'-af',f'aresample={SR},asetrate={r},aresample={SR}','-t','9','-ac','2','-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
        i=np.argmax(np.abs(x).max(1)>.01*np.abs(x).max());x=x[max(0,i-200):];ca[n]=x/np.sqrt((x[:SR]**2).mean())*.1
    add(P,t,ca[n],g,p)
def pluck(n,t,g,p=0):
    k=('pl',n)
    if k not in ca:
        f=hz(n);q=np.arange(int(4.5*SR))/SR;ca[k]=.16*sum(np.sin(2*np.pi*f*h*np.sqrt(1+.00025*h*h)*q+h)*abs(np.sin(np.pi*h*.19))/h**.75*np.exp(-q*(.75+.42*h)*(f/200)**.35) for h in range(1,15))*np.clip(q/.0012,0,1)
    add(Q,t,ca[k],g,p)
def bow(n,t0,t1,g,a=6,r=6,bright=900,B=None):
    i=int(max(0,t0)*SR);j=min(N,int((t1+r)*SR))
    if j<=i: return
    t=np.arange(j-i)/SR;e=np.clip(t/a,0,1)*np.clip((t1-t0+r-t)/r,0,1);e=e*e*(3-2*e);f=hz(n); o=np.zeros((j-i,2))
    for v in range(4):
        ph=2*np.pi*f*2**((v-1.5)*4/1200)*t+rng.uniform(0,6.3)+.25*np.sin(2*np.pi*(.11+.05*v)*t); sw=.8+.2*np.sin(2*np.pi*(.05+.013*v)*t+v); K=[k for k in range(1,9) if k*f<5000 and np.exp(-k*f/bright)>.004]
        x=sum(np.sin(k*ph)/k**1.3*np.exp(-k*f/bright) for k in K)*e*sw;p=.5+.42*(v-1.5)/1.5; o[:,0]+=x*np.sqrt(1-p);o[:,1]+=x*np.sqrt(p)
    PAD[i:j]+=(o*g*.05).astype(np.float32)
def cello(n,t0,t1,g,p=0):
    i=int(t0*SR);L=int((t1-t0+1.2)*SR);t=np.arange(L)/SR;e=np.clip(t/.55,0,1)**1.3*np.clip((t1-t0+1.2-t)/1.3,0,1);f=hz(n);ph=np.cumsum(2*np.pi*f*(1+.0035*np.sin(2*np.pi*5.1*t+1)*np.clip((t-.6)/1.2,0,1)))/SR
    form=lambda q:1/(1+(q/900)**2)+.5*np.exp(-((q-1500)/500)**2)
    x=sum(np.sin(k*ph+k*k)/k**.9*form(k*f) for k in range(1,18) if k*f<6000)*e; nz=sosfilt(butter(2,[300,2500],'band',fs=SR,output='sos'),rng.normal(size=L))*.05*e; add(PAD,t0,(x+nz)*.045,g,p)
def wood(t,g,p=0,f=410):
    q=np.arange(int(.35*SR))/SR;x=sum(a*np.sin(2*np.pi*f*r*q)*np.exp(-q*d) for a,r,d in((1,1,32),(.6,2.42,55),(.3,4.1,90)))+rng.normal(size=len(q))*np.exp(-q*400)*.25; add(PC,t,x*.22,g,p)
def deep(t,g,p=0,f=52):
    q=np.arange(int(1.6*SR))/SR;x=np.sin(2*np.pi*(f*q+9*(1-np.exp(-q*22))/22*3))*np.exp(-q*3.2)*np.clip(q/.004,0,1);add(PC,t,x*.5,g,p)
def breath(t,g,L=3.2):
    q=np.arange(int(L*SR))/SR;x=sosfilt(butter(2,[500,2600],'band',fs=SR,output='sos'),rng.normal(size=len(q)))*np.sin(np.pi*q/L)**2; add(PC,t,x*.10,g,0)
def drop(t,n,g,p=0):
    f=hz(n);q=np.arange(int(.5*SR))/SR;x=np.sin(2*np.pi*(f*q+f*.9*q*q))*np.exp(-q*17)*np.clip(q/.0015,0,1);x2=np.sin(2*np.pi*f*1.9*q)*np.exp(-q*60)*.35;c=rng.normal(size=len(q))*np.exp(-q*500)*.12
    add(D,t,c+x2,g,p);add(D,t+.045,x,g,p)
# ---- sounds that belong to the pictures
SCALE=['D3','A3','D4','E4','G4','A4','D5']
for s in SS:
    t0=s['t0'];k=s['kind']
    if k=='water':
        for i,d in enumerate(V.drops_of(s)): drop(t0+d[2],['D6','A5','E6','C6','D5'][i%5],.15 if d[3]>.04 else .10,d[0]*1.5)
    if k in('vessels',): drop(t0+1.5,'E6',.08);drop(t0+9,'A5',.07)
    if k=='centre': [drop(t0+.6+2.6*i,'D5' if i%2 else 'A5',.085*.93**i) for i in range(int((s['D']-1)/2.6))]
    if k=='scale':
        drop(t0+.9,'A5',.13,-.3);drop(t0+1.7,'E6',.13,.3);r=np.random.default_rng(9)
        for i in range(110):
            t=5+9*np.sqrt(i/110)
            if t<s['D']-2: drop(t0+t,rng.choice(['D5','E5','A5','D6','E6','G5']),.028*(1-.5*i/110),rng.uniform(-.9,.9))
    if k=='steps': [drop(t0+t,('D5','A4')[i%2],.10,(-.65,.65)[i%2]) for i,t in enumerate(x for x in V.step_times(s) if x<s['D']-.5)]
    if k=='rhythm': [(drop(t0+t,'A4' if a>.03 else 'E5',.16 if a>.03 else .07,0),deep(t0+t+.02,.35 if a>.03 else .1)) for t,a in V.beat_times(s)]
    if k=='strings':
        for t,j,g in V.plucks(s):
            if s['p']['mode']=='tension': j={0:0,1:6,2:2}[[x[0] for x in V.plucks(s)].index(t)]
            n={'tension':['D2','A3','A5'],}.get(s['p']['mode']); pluck(SCALE[j] if not n else {0:'C2',6:'E6',2:'A3'}[j],t0+t,g*(.42 if s['p']['mode'] in('piece','pluck') else .6),(j-3)*.18)
            if n and j==2: cello('A3',t0+t+.3,t0+t+3.5,.5)
    if k=='two': piano('D3',t0+3.4,.7);piano('A3',t0+3.4,.4);piano('E4',t0+4.2,.35)
    if k=='five': [pluck(n,t0+s['cap'][i+1][0]-.1,.42,p) for i,(n,p) in enumerate((('A4',0),('E4',0),('A3',0),('D4',.6),('G4',-.6)))]
    if k=='groove': [wood(t0+.4+1.25*i,.16 if t0+1.25*i<t0+s['cap'][2][0]-.6 else .08,rng.uniform(-.3,.3)) for i in range(int(s['D']/1.25))]
    if k=='pendulum': [deep(t0+(np.pi*i+.3)/1.72,.16) for i in range(int(s['D']*1.72/np.pi))]
import vis1,vis2
def bell(t,g,p=0,f=196):       # a small singing bowl
    q=np.arange(int(7*SR))/SR;x=sum(a*np.sin(2*np.pi*f*r*q+i)*np.exp(-q*d)*(1+.12*np.sin(2*np.pi*(1.1+.4*i)*q)) for i,(a,r,d) in enumerate(((1,1,.55),(.55,2.71,.9),(.28,5.1,1.7),(.1,8.2,3))))*np.clip(q/.006,0,1); add(P,t,x*.16,g,p)
def hiss(t,L,g,p=0,lo=900,hi=5200):    # brush on paper
    q=np.arange(int(L*SR))/SR;x=sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),rng.normal(size=len(q)))*np.sin(np.pi*np.clip(q/L,0,1))**.7*(.7+.3*np.sin(q*31+4*np.sin(q*7))); add(PC,t,x*.12,g,p)
def wind(t0,t1,g):
    a=max(0,t0);b=min(N/SR,t1);n=int((b-a)*SR)
    if n<=SR: return
    q=np.arange(n)/SR;z=rng.normal(size=(n,2));x=sosfilt(butter(1,[160,620],'band',fs=SR,output='sos'),z,axis=0)*(.6+.4*np.sin(q*.37+1)*np.sin(q*.13))[:,None];e=np.clip(q/4,0,1)*np.clip((b-a-q)/4,0,1);add(PC,a,x*e[:,None]*.13,g)
PENT=['D4','E4','G4','A4','C5','D5','E5','G5','A5']
for s in SS:
    t0=s['t0'];k=s['kind'];D_=s['D'];c=s['cap'];p=s['p']
    if k in('mountain','path','fog') and cid!='x': wind(t0-1,t0+D_+1,.55)
    if k=='cave': [drop(t0+2+i*4.7+rng.uniform(0,1),('A5','D6','E6')[i%3],.07,rng.uniform(-.6,.6)) for i in range(int((D_-3)/4.7))]
    if k=='marks':
        TM=vis1.marks_times(s);TM=TM[(TM>0)&(TM<D_-.5)]
        if len(TM)<100: [wood(t0+t,.10+.06*(i%4==0),rng.uniform(-.7,.7),(410,455,380,520)[i%4]) for i,t in enumerate(TM)]
        else: [pluck(PENT[rng.integers(0,9)],t0+t,.045,rng.uniform(-.9,.9)) for t in np.arange(1,D_-2,.42)]
    if k=='stroke':
        r=p['rate']; [hiss(t0+t,min(1.5,.8/r)+.15,.55 if r<1 else .28,-.2+.02*i) for i,t in enumerate(vis1.stroke_t(s)) if 0<t<D_-1]
    if k=='branch': z=max(1,13.0/(D_-.8)); hiss(t0+.3,9/z,.22);piano('E6',t0+10.6/z,.35,.2);piano('B5',t0+10.6/z+.5,.22,.3);piano('E6',t0+10.6/z+1.1,.16,.2)
    if k=='nine':
        n=p.get('n',9); [(wood(t0+(c[0][0]+1+i*.62 if n==9 else 1+i*.45)+.55,.16,(i%7-3)*.2,250+13*(i*5%7)),deep(t0+(c[0][0]+1+i*.62 if n==9 else 1+i*.45)+.55,.10)) for i in range(n)]
        if n==9: bell(t0+c[-1][0]-.6,.8,.3,293.7)
    if k=='still' and p.get('stone') and 1: bell(t0+1.2,.5,0,146.8)
    if k=='gap': cello('D3',t0+c[1][0]-.5,t0+c[1][0]+4,.45,.6);cello('Eb3',t0+c[2][0]-.3,t0+c[2][0]+4,.40,-.6)
    if k=='shadow' and p['n']>1:
        for i in range(p['n']): piano(('D4','A4','F4','E4','C5')[i],t0+2.5+i*2.1,.30*(1-.1*i),(i-2)*.3)
    if k=='page' and s is not SS[0]: hiss(t0+1.5,1.2,.10)
    if k=='point': tc=next((a for a,b,x in c if x.startswith('The brush')),.8)+2.2; hiss(t0+tc-.1,.5,.35); bell(t0+tc,1.0,0,146.8); deep(t0+tc,.5); piano('D2',t0+tc,.6)

def anvil(t,g,p=0,f=620):      # iron on iron, far away
    q=np.arange(int(3*SR))/SR;x=sum(a*np.sin(2*np.pi*f*r*q+i)*np.exp(-q*d) for i,(a,r,d) in enumerate(((1,1,2.6),(.7,2.32,3.6),(.5,3.87,5),(.3,5.6,8),(.2,7.9,12))))*np.clip(q/.001,0,1)+rng.normal(size=len(q))*np.exp(-q*260)*.5; add(P,t,x*.10,g,p); deep(t,g*.9,p,64)
for s in SS:
    t0=s['t0'];k=s['kind'];D_=s['D'];p=s['p'];c=s['cap']
    if k=='forge' and not p.get('cold'): [anvil(t0+t,.62 if i%2==0 else .5,(-.25,.2)[i%2],(620,655)[i%2]) for i,t in enumerate(vis2.blows(s))]
    if k=='whet':
        h=np.pi/1.45; [hiss(t0+(i-.5)*h+.12,h*.86,.30 if i%2 else .22,(-.2,.2)[i%2],1500,6800) for i in range(1,int((D_-.6)/h))]
    if k=='lift' and p['b']>.1: [drop(t0+t,rng.choice(['D5','A5','E5','F#5']),.05,rng.uniform(-.7,.7)) for t in np.arange(2,D_-2,2.3)]
    if k=='lift' and p['b']<=.1: deep(t0+1.0,.6,0,44)
    if k=='wall':
        t=1.0
        while t<D_*.78: wood(t0+t,.13,rng.uniform(-.5,.5),(300,330)[int(t*3)%2]); t+=.95-.62*min(1,t/(D_*.72))
        bell(t0+D_*.82,.7,.2,220)
    if k=='sheets': [hiss(t0+1.5+i*3.4,.7,.12,(-.5,.5)[i%2],1400,6000) for i in range(int((D_-3)/3.4))]

import vis3
def stone(t,g,p=0):            # the tip of a cane on stone
    q=np.arange(int(.5*SR))/SR;x=sum(a*np.sin(2*np.pi*f*q)*np.exp(-q*d) for a,f,d in((1,1180,70),(.7,1930,95),(.5,640,45),(.25,3120,140)))+rng.normal(size=len(q))*np.exp(-q*600)*.6; add(PC,t,x*.16,g,p); deep(t,g*.25,p,70)
for s in SS:
    t0=s['t0'];k=s['kind'];D_=s['D'];p=s['p'];c=s['cap']
    if k=='glass':
        r=np.random.default_rng(3+int(t0)); n=int(D_*(.35 if p.get('dry') else 2.1)); [drop(t0+r.uniform(0,D_),r.choice(['D6','E6','A6','G6','B5']),r.uniform(.008,.03)*(1.5 if p.get('dry') else 1),r.uniform(-.9,.9)) for _ in range(n)]
        if p.get('on'): bell(t0+next(a for a,b,x in c if p['on'] in x)-2.6,.5,0,392)
        if p.get('zoom'): bell(t0+D_*.55,.5,.2,293.7)
    if k=='blade':
        tt=next(a for a,b,x in c if 'shoulder' in x)-.4; bow('A5',t0+.5,t0+tt,.05,3,2,3000);bow('D6',t0+3,t0+tt,.025,4,2,4000); bow('D2',t0+tt,t0+D_,.40,5,4);bow('A2',t0+tt,t0+D_,.25,5,4);bow('E3',t0+tt+1,t0+D_,.12,5,4)
    if k=='tally': [wood(t0+t,.05*(1.6 if i%25==0 else 1),(i%25-12)*.05,(520,560,500)[i%3]) for i,t in enumerate(vis3.tally_t(s)) if t<D_-1 and i%2==0]
    if k=='patch': r=np.random.default_rng(5);[hiss(t0+t,r.uniform(.25,.6),r.uniform(.10,.22),r.uniform(-.6,.6),700,3600) for t in np.arange(.8,D_-1,.85)+r.uniform(0,.4,len(np.arange(.8,D_-1,.85)))]
    if k=='cane': [stone(t0+t,.75,.45*(-1)**i) for i,t in enumerate(vis3.taps(s))]
    if k=='feed' and p['v']:
        st=next((a for a,b,x in c if 'It was ken' in x),D_-4)-.3; t=.6
        while t<st: pluck(PENT[int(rng.integers(0,9))],t0+t,.10,rng.uniform(-.8,.8));t+=max(.075,.55*(1-t/st)**.8)
    if k=='dark' and p['o']: breath(t0+c[0][0]+2,.8,6)
    if k=='wide': drop(t0+3.2,'A5',.10,0);[bell(t0+next(a for a,b,x in c if w in x)+.8,.30,q,f) for w,q,f in(('left edge',-.8,220),('right edge',.8,293.7),('darkness',0,146.8),('wider',0,196))]

import vis4
def click(t,g,p=0): q=np.arange(int(.05*SR))/SR; add(PC,t,(np.sin(2*np.pi*2100*q)*np.exp(-q*260)+rng.normal(size=len(q))*np.exp(-q*500)*.5)*.20,g,p)
def cricket(t0,t1,g):          # a very quiet summer night
    t=t0+1
    while t<t1-1:
        p=rng.uniform(-.8,.8); f=rng.choice([4150,4380,3950])
        for j in range(3): q=np.arange(int(.05*SR))/SR; add(PC,t+j*.075,np.sin(2*np.pi*f*q)*np.sin(np.pi*q/.05)**2*.05,g*rng.uniform(.5,1),p)
        t+=rng.uniform(.7,2.4)
for s in SS:
    t0=s['t0'];k=s['kind'];D_=s['D'];p=s['p'];c=s['cap']
    if k=='light': cricket(t0,t0+D_,.55*(1-p['d'][1])); wind(t0-1,t0+D_+1,.40); bell(t0+1.6,.35,.2,440) if p['d'][0]==0 else None
    if k=='room':
        if p['w'][1]>p['w'][0]+.3 and p['w'][0]>=0: click(t0+1.6,.5,.4); bell(t0+1.7,.25,.4,392)
        if p.get('walk'): [deep(t0+t,.16,.3*np.sin(t),88) for t in np.arange(.8,D_-.5,1.35)]
        if p.get('guest')==1: deep(t0+c[0][0]+1.4,.6,-.2,41); t=.5
        if p.get('guest'):
            t=.6
            while t<D_-.4: wood(t0+t,.045,-.5,(690,640)[int(t)%2]); t+=1.0+rng.uniform(-.09,.13)
    if k=='lamps':
        for i,t in vis4.lamp_off(s).items(): click(t0+t,.35,(i%7-3)*.22); piano(['A5','G5','E5','D5','C5','A4','G4'][i%7],t0+t+.05,.26,(i%7-3)*.22)
        piano('D4',t0+D_-2.6,.45)
    if k=='threads':
        r=np.random.default_rng(71); ts=np.linspace(1.2,D_-2,26) if p['m']==0 else []
        for i,t in enumerate(ts): bow(['A5','E6','D6','B5','F#6' if 0 else 'G6'][i%5],t0+t,t0+min(D_,t+5),.012,1.5,2,6000)
        if p['m']: pluck('D3',t0+1.7,.8,0);hiss(t0+1.8,2.2,.10,.3,2400,8000)
    if k=='lean' and p['m']==0: tl=t0+vis4.lean_t(s); [(wood(t,.7,q,150),deep(t,.8,q,60)) for t,q in((tl+.92,.4),(tl+1.55,.3)) if t<t0+D_]
    if k=='station':
        [ (deep(t0+t,.20,x,75),deep(t0+t+.16,.16,x,70)) for t,x in zip(2.6+(D_-3)*np.linspace(0,1,9)**.72,np.linspace(-.6,.8,9))]; wind(t0+1,t0+D_+1,.9)
    if k=='turn': r=np.random.default_rng(4);[wood(t0+t,r.uniform(.015,.04),r.uniform(-.9,.9),r.uniform(260,420)) for t in np.arange(.5,D_-.5,.13)]
    if k=='door': 
        if p['o'][1]<.5: hiss(t0+1.8,2.6,.10,-.2,300,900)
        else: hiss(t0+1.6,3.2,.14,-.2,260,800); wind(t0+2,t0+D_+1,.5); piano('E6',t0+6.5,.14,.5); piano('B5',t0+7.0,.12,.5)
    if k=='tree': wind(t0,t0+4,.6); deep(t0+4,.5,0,48); bow('D2',t0+3.5,t0+D_+1,.4,4,3)

import vis5
def thud(t,g,p=0): deep(t,g,p,58);wood(t,g*.35,p,170);hiss(t+.01,.22,g*.25,p,300,1600)
for s in SS:
    t0=s['t0'];k=s['kind'];D_=s['D'];p=s['p'];c=s['cap']
    if k=='field':
        wind(t0-1,t0+D_+1,.6)
        if p['n'][1]==2: [thud(t0+vis5.capt(s,w,3)+d,.5,q) for w,d,q in(('puts a stone',.5,-.5),('another one',2.3,.5))]
        if p.get('cord')==1: [(hiss(t0+1.4+1.9*i,1.8,.10,(-.4,.4)[i%2],1800,6500),pluck(('D3','A3','D4','E4')[i],t0+3.4+1.9*i,.34,(-.3,.3)[i%2])) for i in range(4) if 3.4+1.9*i<D_]
        if p.get('rain'):
            r=np.random.default_rng(8)
            for i in range(150): t=2+(D_-2)*np.sqrt(i/150); drop(t0+t,r.choice(['A5','D6','E6','G5','B5']),r.uniform(.008,.028),r.uniform(-.9,.9))
    if k=='layers':
        for i,(w,n) in enumerate(zip(('called earth','second is water','third is fire','fourth is wind','fifth is the void'),(('D2','A2'),('F3','C4'),('A3','E4'),('D4','A4'),('E5','B5')))):
            t=t0+vis5.capt(s,w,2+i*8)-.2; bow(n[0],t,t0+D_,(.40,.17,.11,.07,.035)[i],3,3,1400);bow(n[1],t+.6,t0+D_,(.22,.10,.06,.04,.02)[i],3,3,1600);piano(n[1],t+.2,.38,(i-2)*.2)
        tw=t0+vis5.capt(s,'fourth is wind',20); wind(tw,tw+7,.9); tw=t0+vis5.capt(s,'second is water',9); drop(tw+1,'D5',.12);drop(tw+2.4,'A5',.09,.4)
    if k=='house': r=np.random.default_rng(7);[pluck(('D4','A4','E5','D5','G4','B4')[i%6],t0+t,.07,r.uniform(-.7,.7)) for i,t in enumerate(np.linspace(.9,D_-2,max(3,int(D_/.8))))] if p['a'][0]!=p['a'][1] else None
    if k=='boards': [(thud(t0+t+.35,.45,(i-2)*.3),wood(t0+t+.36,.30,(i-2)*.3,(330,300,420,240,360)[i])) for i,t in enumerate(vis5.board_t(s))]
    if k=='shelf': [wood(t0+t+.1,.22,(q%4-1.5)*.4,(520,340,260,610,300,700,450,560)[q]) for q,t in vis5.shelf_t(s)] if p['m']!=2 else None
    if k=='beams':
        r=np.random.default_rng(11)
        for t in np.arange(1.5,D_-1,4.1): q=np.arange(int(.9*SR))/SR; f=r.uniform(95,150); add(PC,t0+t+r.uniform(0,1.5),np.sin(2*np.pi*f*q+3*np.sin(2*np.pi*11*q)*np.exp(-q*4))*np.exp(-q*6)*np.clip(q/.05,0,1)*.10,.5,r.uniform(-.6,.6))
        wind(t0,t0+D_,.45)
    if k=='rules': [(thud(t0+t+.35,.55,(i%3-1)*.4),piano(('D2','A2','E3','G2','D3','B2','F#3','A2','D3')[i],t0+t+.4,.55,(i%3-1)*.3)) for i,t in enumerate(vis5.rule_t(s))]
    if k=='stone':
        T_,q_=vis5.spots(s); r=np.random.default_rng(12)
        for i,t in enumerate(T_):
            if 0<t<D_-.6: drop(t0+t,('A5' if i==0 else 'D6') if i<2 and not p['r'] else r.choice(['A5','D6','E6','G5','B5','F#5']),.20 if i<2 and not p['r'] else r.uniform(.010,.035),(q_[0,i]-.5)*1.6)
t_=lambda k:SS['abcdefghijkl'.index(k)]['t0']; end=T-3.2
def bed(ch,g=1,a=6,br=900):      # chords share the length of the piece
    n=len(ch);L=(end-1)/n
    for i,c in enumerate(ch):
        for z,x in enumerate(c.split()): bow(x,.8+i*L-(2 if i else 0),.8+(i+1)*L,g*(.44,.26,.10,.055)[z],a,6,br)
def scatter(f,notes,t0,t1,gap,g,wide=.4):
    t=t0;i=0
    while t<t1: f(notes[i%len(notes)],t+rng.uniform(0,.25),g*rng.uniform(.8,1.1),rng.uniform(-wide,wide));t+=gap*rng.uniform(.75,1.35);i+=1
def motif(notes,t,step,g,f=piano,wide=.3):
    for i,n in enumerate(notes): f(n,t+i*step+rng.uniform(0,.05),g*(1-.05*i),rng.uniform(-wide,wide))
def cl(*z): [cello(n,t,t+L,.36) for n,t,L in z]
X=lambda k:SS['abcdefghijkl'.index(k)]
def off(L,t0,t1,q): # beats that slow against another pulse
    return np.arange(t0,t1,q)
import vis7
def crackle(t0,t1,g,rate=3.):    # small dry sounds of a fire
    r=np.random.default_rng(int(t0*10)+3); t=t0
    while t<t1:
        q=np.arange(int(.03*SR))/SR; f=r.uniform(900,3600); add(PC,t,(np.sin(2*np.pi*f*q)*.4+r.normal(size=len(q)))*np.exp(-q*r.uniform(250,700))*.10,g*r.uniform(.2,1)**2,r.uniform(-.5,.5)); t+=r.exponential(1/rate)
def fire(t0,t1,g):
    a=max(0,t0);n=int((min(N/SR,t1)-a)*SR)
    if n<SR: return
    q=np.arange(n)/SR;x=sosfilt(butter(1,[60,380],'band',fs=SR,output='sos'),rng.normal(size=(n,2)),axis=0)*(.6+.25*np.sin(q*7.3)*np.sin(q*1.9)+.15*np.sin(q*11.3))[:,None];e=np.clip(q/2,0,1)*np.clip((n/SR-q)/2,0,1);add(PC,a,x*e[:,None]*.16,g)
def sea(t0,t1,g):
    a=max(0,t0);n=int((min(N/SR,t1)-a)*SR)
    if n<SR: return
    q=np.arange(n)/SR;x=sosfilt(butter(1,[110,900],'band',fs=SR,output='sos'),rng.normal(size=(n,2)),axis=0)*(.35+.65*(.5+.5*np.sin(q*2*np.pi/7.2-1.2))**2)[:,None];e=np.clip(q/3,0,1)*np.clip((n/SR-q)/3,0,1);add(PC,a,x*e[:,None]*.13,g)
for s in SS:
    t0=s['t0'];k=s['kind'];D_=s['D'];p=s['p'];c=s['cap']
    if k=='flame':
        if p['m']=='match': tm=t0+vis7.capt(s,'one short movement',9.)+1.0; hiss(tm-.28,.75,1.5,-.1,1400,7000);fire(tm,t0+D_+1,.7);crackle(tm+.3,t0+D_,.5,2.2);bell(tm+.2,.7,0,146.8);deep(tm+.05,.35)
        else: w=p['m']=='wild';fire(t0-.5,t0+D_+1,1.5 if w else .5);crackle(t0,t0+D_,1. if w else .35,7 if w else 1.6)
    if k=='embers': crackle(t0,t0+D_,.55,2.6);fire(t0-1,t0+D_+1,.35);breath(t0+vis7.capt(s,'one breath',9)-.2,2.2,3) if p.get('blow') else None
    if k=='place' and p['k'][0]==0 and p['k'][1]==0: bow('A5',t0+.5,t0+D_,.030,3,2,4000);bow('E6',t0+3,t0+D_,.014,4,2,5000)
    if k=='meet':
        for q in np.arange(1.6,D_-1.2,1.9): x=vis7.meet_x(q,s); x2=vis7.meet_x(q+.5,s); [pluck(n,t0+q,.24,pn) for n,pn,mv in(('D4',-.6,x2[0]-x[0]),('A4',.6,x[1]-x2[1])) if abs(mv)>9]
    if k=='cloth':
        T_=[t0+vis7.capt(s,w,3+3*i)+.05 for i,w in enumerate(('first letter','at the s','at the j'))] if p['m']==1 else [t0+vis7.capt(s,'lift his head',7.)+2.7] if p['m']==0 else []
        [(deep(t,.42*.85**i,0,50),hiss(t,.4,.20,0,200,900)) for i,t in enumerate(T_)]
        if p['m']==2: a_=t0+vis7.capt(s,'Something rises',5.);b_=t0+vis7.capt(s,'three people',D_-6); [bow(n,a_+i*(b_-a_)/6,b_+3,.05+.012*i,3,3) for i,n in enumerate(('D3','F3','A3','C4','E4','G4'))]
    if k=='push':
        r=np.random.default_rng(14); g_=t0+vis7.capt(s,'let go',5.) if p.get('go') else t0+D_
        for t in np.arange(t0+.8,g_,1.7): q=np.arange(int(1.1*SR))/SR; f=r.uniform(62,88); add(PC,t+r.uniform(0,.6),np.sin(2*np.pi*f*q+2.5*np.sin(2*np.pi*13*q))*np.sin(np.pi*q/1.1)**2*.14,.8,r.uniform(-.4,.4))
        if p.get('go'): deep(g_,.5,0,44);bell(g_+.6,.5,.2,293.7);wind(g_,t0+D_+1,.7)
    if k=='boat': sea(t0-1,t0+D_+1.5,1.15 if p.get('wind') else .85); [wood(t0+t,.05,-.2,190) for t in np.arange(2.2,D_-1,4.6)]
    if k=='house7': wind(t0-1,t0+D_+1,.5); cricket(t0,t0+D_,.35)
    if k=='weave': tw=t0+vis7.weave_k(0,s)[1]; bow('D3',tw,t0+D_,.16,5,4);bow('A3',tw+1.5,t0+D_,.10,5,4);bow('F#4',tw+3,t0+D_,.05,5,4);piano('D5',tw+4,.30,.2)

import vis8
def cloth(t0,t1,g):      # the curtain fills and falls
    for t in np.arange(t0+3.2,t1-2,10.13): hiss(t,2.6,g,-.35,250,1500)
for s in SS:
    t0=s['t0'];k=s['kind'];D_=s['D'];p=s['p'];c=s['cap']
    if k=='curtain': wind(t0-1,t0+D_+1,.30 if p.get('calm') else .75); cloth(t0,t0+D_,.05 if p.get('calm') else .16)
    if k=='gust': wind(t0-1,t0+D_+1,1.5)
    if k=='treewind': wind(t0-1,t0+D_+1,1.3*p['g']); hiss(t0+1,D_-1.5,.07*p['g'],.2,2200,7000)
    if k=='sheet8': f=t0+vis8.capt(s,'fallen from the table',7.); wind(t0-1,t0+D_+1,.7); [hiss(f-2.2+i*.55,.4,.16,.3-.15*i,900,5000) for i in range(5)]; hiss(t0+vis8.capt(s,'there was something written',D_*.6)-.5,2.2,.12,0,1400,6000)
    if k=='long': bow('A5',t0+1,t0+D_,.022*(1+p['m']*.5),4,3,4000)
    if k=='signs': r=np.random.default_rng(21); [hiss(t0+1+(D_-3.2)*i/60,.35,.05+.08*i/60,r.uniform(-.7,.7),1100,5600) for i in range(60)]
    if k=='spot8': [click(t0+x-.05,.14,q) for x,q in [(vis8.capt(s,w,2+2*i),(-.3,.3,0)[i]) for i,w in enumerate(('the hands','the face','the feet'))]]
    if k=='ball': [wood(t0+1.55*i+.02,.13,(vis8.CIR[(0,2,1,3,0,1,3,2)[i%8]][0]-960)/700,230) for i in range(1,int(D_/1.55))]
    if k=='juggle':
        for i in range(5): [pluck(('D4','A4','E4','G4','C5')[i],t0+t,.12,(-1)**int(round(t/2.35+i/5))*.5) for t in np.arange((1-i/5)%1*2.35,D_-.5,2.35)]
    if k=='race':
        t=1.
        while t<D_*.62: click(t0+t,.10,.4);t+=.21+.10*(t/(D_*.62))**3
        [deep(t0+t,.20,-.3,62) for t in np.arange(1.,D_-1,1.25)]; bell(t0+(D_-6)*.98+4,.6,.2,293.7)
    if k=='drum': [(deep(t0+t,.75,0,74),wood(t0+t,.10,0,128)) for t in vis8.beats8(s)]
    if k=='gates': wind(t0,t0+D_+1,.8); bell(t0+2.2,.5,0,196); bell(t0+D_-5,.5,0,196)
def spare(notes,k0,k1,gap,g): scatter(piano,notes,t_(k0)+3,(end-3 if k1 is None else t_(k1)-2),gap,g)

import vis9
def pour(t0,L,g):         # water runs into a bowl
    q=np.arange(int(L*SR))/SR; x=sosfilt(butter(2,[420,3800],'band',fs=SR,output='sos'),rng.normal(size=len(q)))*np.clip(q/.3,0,1)*np.clip((L-q)/.5,0,1)*(.7+.3*np.sin(q*23+3*np.sin(q*5.1))); add(PC,t0,x*.10,g,0); r=np.random.default_rng(int(t0))
    for t in np.arange(.2,L-.2,.085): f=(420+520*t/L)*r.uniform(.8,1.5); z=np.arange(int(.09*SR))/SR; add(D,t0+t+r.uniform(0,.05),np.sin(2*np.pi*(f*z+f*1.1*z*z))*np.exp(-z*46),g*r.uniform(.03,.10),r.uniform(-.3,.3))
for s in SS:
    t0=s['t0'];k=s['kind'];D_=s['D'];p=s['p'];c=s['cap']
    if k=='bowl' and p.get('fill') and p['fill'][0]!=p['fill'][1]: pour(t0+p.get('t0',2.)-.4,6.6,1.5); [drop(t0+p.get('t0',2.)+7+x,'A5',g) for x,g in((0,.10),(1.6,.05))]
    if k=='wheel':
        for t in np.arange(1.2,D_-1,3.1): q=np.arange(int(1.3*SR))/SR; add(PC,t0+t,np.sin(2*np.pi*104*q+3*np.sin(2*np.pi*10*q))*np.sin(np.pi*q/1.3)**2*.09,.6,.2)
    if k=='sign': [hiss(t0+p.get('t',1.2)+.55*i,.42,.34,(-.25,.2)[i%2],700,4200) for i in range(7)]
    if k=='clouds': wind(t0-1,t0+D_+1,.45)
    if k=='puddle': sea(t0-1,t0+D_+1,.22)
    if k=='polish': [hiss(t0+t,.9,.13,.4*np.sin(t*2),1600,6000) for t in np.arange(1,D_-3.4,1.05)]
    if k=='cutcard': [hiss(t0+2.2+x,.6,.42,q,2400,8000) for x,q in((0,-.4),(.9,.4),(1.8,-.4),(2.7,.4))]
    if k=='white': wind(t0+1,t0+D_+1,.55)
    if k=='quiet': wind(t0-1,t0+D_+1,.16); cricket(t0,t0+D_,.16) if p.get('b') and cid=='c08' else None
    if k=='drift': [pluck(n,t0+1+i*(D_-3)/8,.14,q) for i,(n,q) in enumerate((('D4',-.7),('E4',.6),('G4',-.4),('A4',.4),('C5',.8),('D5',-.8),('E5',.2),('G5',-.2)))]
def bowlnote(t,g,over=0): bell(t,g,0,220); (bell(t+.02,g*.55,.2,330),bell(t+.05,g*.35,-.2,440)) if over else None

import vis10
def birds(t0,t1,g):      # a few birds, early
    r=np.random.default_rng(int(t0*7)+1); t=t0+1.5
    while t<t1-1:
        f=r.uniform(2700,4300); p=r.uniform(-.8,.8)
        for j in range(r.integers(2,6)): L=r.uniform(.06,.14); q=np.arange(int(L*SR))/SR; add(PC,t+j*.16,np.sin(2*np.pi*(f*q+r.uniform(-4000,4000)*q*q))*np.sin(np.pi*q/L)**2*.05,g*r.uniform(.4,1),p)
        t+=r.uniform(1.8,4.6)
for s in SS:
    t0=s['t0'];k=s['kind'];D_=s['D'];p=s['p'];c=s['cap']
    if k=='hill': birds(t0,t0+D_,.5); wind(t0-1,t0+D_+1,.35)
    if k=='shop':
        birds(t0,t0+D_,.22)
        if p.get('bus'): b=max(.2,vis10.capt(s,'bus goes by',3.)-1.9)+2.0; q=np.arange(int(5*SR))/SR; x=sosfilt(butter(2,[45,420],'band',fs=SR,output='sos'),rng.normal(size=len(q)))*np.exp(-((q-2.5)/.95)**2); add(PC,t0+b-2.5,x*.5,.7,0)
        if p.get('o') is None: m=t0+vis10.capt(s,'lifts the shutter',4.)-.2; [(wood(m+.25+i*.17,.10*(1-.02*i),.1*(-1)**i,(620,560,700)[i%3]),hiss(m+.25+i*.17,.12,.12,0,1800,7000)) for i in range(18)]; deep(m+3.5,.35,0,70)
        if p.get('q'): [deep(t0+t,.05,.4*np.sin(t),90) for t in np.arange(.8,D_-1,1.7)]
    if k=='things': [wood(t0+t,.10,q,f) for t,q,f in((1.6,-.3,240),(5.2,.3,430),(9.4,.1,330)) if t<D_]
    if k=='moon': sea(t0-1,t0+D_+1,.40); [drop(t0+t,rng.choice(['A5','D6','E6']),.03,rng.uniform(-.8,.8)) for t in np.arange(1,D_-1,1.7)]
    if k=='ground': bow('D1',t0,t0+D_,.30,4,3,300)
    if k=='yard': f=t0+vis10.capt(s,'five new leaves',D_*.6)-6.; [hiss(t0+t,.8,.22,.4*(-1)**int(t),900,4800) for t in np.arange(.8,max(1,f-t0-.5),1.5)]; [(piano(n,f+i*1.35+2.8,.42,q),hiss(f+i*1.35+2.75,.15,.10,q,2000,7000)) for i,(n,q) in enumerate((('A4',-.5),('E5',.3),('D5',-.1),('G4',.4),('B4',.1)))]
    if k=='turncup': m=t0+vis10.capt(s,'turns the handle',D_*.45); hiss(m-.3,1.9,.16,.1,1500,5000); [drop(m+x,n,.05,.2) for x,n in((.1,'E6'),(1.8,'A6'))]
    if k=='copies': [(hiss(t0+1+(D_-3)*i/5+.2,1.4,.18,(i-2)*.25,900,4600)) for i in range(1,5)]
    if k=='ten':
        T9=[vis10.capt(s,w,i*4.) for i,(a,b,w,o) in enumerate(vis10.TEN)]
        [bell(t0+max(.4,t-.4),.35,0,146.8 if i%2 else 196) for i,t in enumerate(T9)]; drop(t0+T9[5]+.2,'D5',.12);fire(t0+T9[6]-.5,t0+T9[7],.8);crackle(t0+T9[6],t0+T9[7],.4);wind(t0+T9[7]-1,t0+T9[8]+1,1.);[hiss(t0+T9[1]+x,.7,.3,-.2+.2*x) for x in(.2,1.6)];cricket(t0+T9[3],t0+T9[4],.4)
TH=['D4','A4','B4','E5','D5']      # the small theme of the series
if cid=='c01':     # Down the Hill
    bow('D3',1,end,.18,8,8);bow('A3',6,end,.10);bow('F#4',t_('b'),end,.05);bow('D2',t_('c'),end,.20);motif(TH,3,1.5,.34);spare(['A4','D5','F#5','E5','B4'],'b','h',4.8,.27);cl(('D3',t_('c')+3,7),('F#3',t_('d')+2,6),('G3',t_('e')+2,6),('A3',t_('g')+2,6));e=X('h')['t0']+X('h')['cap'][-1][0];motif(TH,e+.3,1.4,.42);bell(e-.3,.6,0,146.8)
if cid=='c02':     # One Hand: wood and piano together
    [wood(t,.10 if i%4 else .15,.35*(-1)**i,(330,410,300,520)[i%4]) for i,t in enumerate(np.arange(5,end-4,2.4))];bed(['G2 D3 B3','D2 A2 F#3','E2 B2 G3','C2 G2 E3 B3','G2 D3 B3 A4'],.52);spare(['B4','D5','G4','A4','F#4'],'a',None,4.8,.27);cl(('G3',t_('b')+3,7),('F#3',t_('c')+3,6),('E3',t_('d')+3,6),('B3',t_('e')+3,7),('D3',t_('f')+4,8),('G3',t_('g')+2,6))
if cid=='c03':     # The Cold Stream: moving low notes, one still high note
    m0=X('d')['t0'];bow('D2',.5,end,.26,8,8);t=m0;i=0
    while t<end-3: pluck(('D3','A3','F3','C4','A3','E3','G3','A3')[i%8],t,.13,(-.4,.4)[i%2]);t+=.86;i+=1
    bow('A5',m0+1,end,.034,6,8,4000);bow('E5',m0+20,end,.020,6,8,4000);cl(('A2',t_('b')+3,7),('D3',m0+4,8),('F3',m0+18,8),('E3',t_('e')+4,8),('C3',t_('f')+4,8),('D3',t_('g')+4,8),('A3',t_('g')+17,8));spare(['D5','A4','F4','E5'],'d',None,6.6,.25)
if cid=='c04':     # The Shadow: a single dark tone
    bow('D2',.5,end,.40,9,9,500);bow('Eb3',t_('b'),t_('e'),.06,8,8);[deep(t,.22,0,46) for t in np.arange(6,t_('c'),9.)];cl(('D3',t_('c')+3,7),('F3',t_('d')+5,7),('E3',t_('e')+2,7),('A2',t_('f')+3,8),('D3',t_('g')+4,7),('F#3',t_('h')+4,8));bow('A2',t_('g'),end,.18);bow('F#3',t_('h'),end,.08);spare(['A4','D5'],'g',None,7.,.25)
if cid=='c05':     # Two People: two melodies that slowly find each other
    a=X('d')['t0']+X('d')['D']*.9;A1=('E4','G4','A4','B4','D5','B4','A4','G4');t=3.;i=0
    while t<end-4: 
        k=min(1,t/a); piano(A1[i%8],t,.25,-.6*(1-k)); piano({'E4':'C5','G4':'B4','A4':'C5','B4':'D5','D5':'F#5'}[A1[i%8]],t+1.35*(1-k),.20,.6*(1-k)); t+=2.75;i+=1
    bed(['A1 E2 C3','C2 G2 E3','E2 B2 G3','G2 D3 B3','C2 G2 E3 B3','G2 D3 B3 A4'],.52);cl(('E3',t_('b')+4,7),('G3',t_('c')+3,6),('A3',t_('d')+8,7),('B3',t_('d')+24,8),('G3',t_('e')+3,6),('E3',t_('g')+4,7))
if cid=='c06':     # Five Leaves
    bow('G2',.5,end,.24,8,8);bow('D3',4,end,.14);bow('B3',t_('d'),end,.06);spare(['G4','B4','D5'],'a','d',6.,.24);spare(['A4','E5','D5','G4','B4'],'e',None,5.2,.27);cl(('G3',t_('b')+3,7),('E3',t_('c')+2,6),('D3',t_('e')+3,7),('C3',t_('f')+3,7),('E3',t_('g')+3,7),('G3',t_('g')+16,7))
if cid=='c07':     # Copies: one line, passed on
    L_=('D4','F4','E4','A4','G4');q=X('b')['t0'];motif(L_,q-7,1.1,.30);dt=(X('b')['D']-6)/4
    [f(n,q+2+j*dt+i*1.1,g,(j-1.5)*.3) for j,(f,g,sh_) in enumerate(((pluck,.30,0),(lambda n,t,g,p:cello(n[:-1]+str(int(n[-1])-1),t,t+1.5,g,p),.42,0),(lambda n,t,g,p:bell(t,g,p,hz(n)),.26,0),(piano,.30,0))) for i,n in enumerate(L_)]
    bed(['D2 A2 F3','Bb1 F2 D3','F2 C3 A3','C2 G2 E3 C4','D2 A2 F#3'],.55);spare(['A4','D5','C5','F4'],'c',None,5.6,.26);cl(('F3',t_('c')+3,8),('A3',t_('c')+17,7),('G3',t_('d')+4,8),('D3',t_('e')+3,8))
if cid=='c08':     # Ten Doors
    bow('D2',.5,end,.30,8,8);bow('A2',6,end,.17);s=X('a');T9=[s['t0']+max(1.5,vis10.capt(s,w,i*4.)) for i,(a,b,w,o) in enumerate(vis10.TEN)];CC=('D3','A3','F#3','E3','G3','B3','A3','E3','F#3');[(piano(n,t+.3,.34,.2*(-1)**i),bow(CC[i],t,(T9[i+1] if i<8 else s['t0']+s['D']),.13,2,3)) for i,(n,t) in enumerate(zip(('D4','A4','B4','E5','D5','F#5','E5','B4','A4'),T9))];cl(('D3',t_('b')+4,8),('G3',t_('c')+3,7),('A3',t_('d')+3,7),('D3',t_('e')+3,7));bow('F#3',t_('b'),end,.10);spare(['D5','A4','F#5','E5'],'b',None,5.,.27);motif(TH,X('c')['t0']+3,1.5,.32)
if cid=='c09':     # The Path: the full theme, and then only air
    bed(['D2 A2 F#3','G2 D3 B3','E2 B2 G3 D4','A2 E3 B3','D2 A2 F#3 E4'],.62,7);motif(TH,X('b')['t0']+2,1.6,.36);spare(['D5','A4','F#5','E5','B4'],'b','e',4.6,.29);cl(('D3',5,7),('F#3',t_('b')+10,8),('B3',t_('b')+24,8),('A3',t_('c')+4,8),('G3',t_('d')+3,8),('F#3',t_('d')+14,8),('D3',t_('e')+3,8));e=SS[-1]['t0']+SS[-1]['cap'][-1][0];motif(TH+['A4','D5'],e+.3,1.5,.44);bell(e-.3,.7,0,146.8);wind(e-4,T,.7)
P=sosfilt(butter(1,2300,'low',fs=SR,output='sos'),P,axis=0);Q=sosfilt(butter(1,3000,'low',fs=SR,output='sos'),Q,axis=0)
L=int(5*SR);ir=rng.normal(size=(L,2))*np.exp(-np.arange(L)/SR*1.35)[:,None];ir=sosfilt(butter(2,[160,3800],'band',fs=SR,output='sos'),ir,axis=0);ir[:int(.022*SR)]=0;ir/=np.sqrt((ir**2).sum(0))
send=P+PAD*.6+D*1.5+Q*.9+PC*.7;wet=np.stack([fftconvolve(send[:,k],ir[:,k])[:N] for k in(0,1)],1)
mix=sosfiltfilt(butter(2,32,'high',fs=SR,output='sos'),P+PAD+Q+D+PC+wet*.34,axis=0)[:int(T*SR)];f=int(2.8*SR);mix[-f:]*=np.linspace(1,0,f)[:,None]**1.5
wavfile.write(cid+'_m.wav',SR,(mix/np.abs(mix).max()*.85).astype(np.float32))
subprocess.run(['ffmpeg','-v','error','-y','-i',cid+'.wav','-i',cid+'_m.wav','-filter_complex',f"[0:a]aresample=48000,highpass=f=70,aformat=channel_layouts=stereo,volume=1.7,apad,asplit[v][k];[1:a]loudnorm=I=-22:TP=-4:LRA=14,aresample=48000[m];[m][k]sidechaincompress=threshold=0.03:ratio=3.5:attack=150:release=900[d];[d][v]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.8:level=0,loudnorm=I=-16:TP=-1.5:LRA=14,aresample=48000[a]",'-map','[a]','-t',str(T),cid+'_x.wav'],check=True)
e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',cid+'_x.wav','-af','ebur128=peak=true:framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr
print(cid,round(T,1),[l.strip() for l in e.splitlines() if 'I:' in l or 'Peak:' in l or 'LRA:' in l],flush=True)
