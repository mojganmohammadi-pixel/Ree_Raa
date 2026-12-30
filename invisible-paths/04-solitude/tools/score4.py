# nine pieces for Water, one for each part; every picture event (drop, step, string) has its own sound at the same moment
import sys,subprocess,json,numpy as np
from scipy.signal import butter,sosfiltfilt,sosfilt,fftconvolve
from scipy.io import wavfile
cid=sys.argv[1]; sys.argv=['x']
import film4 as F, vis4 as V
SR=48000; ci,title,SS=F.load(cid); T=SS[-1]['t0']+SS[-1]['D']; N=int(SR*(T+7)); rng=np.random.default_rng(440+ci)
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
if cid=='c01':     # One Light
    bow('E3',.4,end,.26,9,8);bow('B3',t_('b'),end,.12);bow('A2',t_('b')+6,t_('c')+3,.22);bow('E2',t_('c'),end,.26);bow('G3',t_('c'),end,.10);piano('E4',5.5,.36);piano('E4',17,.30);scatter(piano,['B4','G4','E5','A4','D5'],t_('b')+3,t_('d')-2,6.2,.24,.6);cl(('E3',t_('b')+8,7),('G3',t_('c')+5,7));motif(['E4','B4','A4','D5','E5'],X('d')['t0']+X('d')['cap'][-1][0]+.3,1.4,.40);bell(X('d')['t0']+X('d')['cap'][-1][0]-.3,.6,0,164.8)
if cid=='c02':     # Twenty-One Stones: twenty-one notes, each one alone
    bow('D2',.5,t_('d'),.24,9,8);bow('A2',t_('b'),t_('e'),.16);bow('G2',t_('d'),end,.24);bow('D3',t_('d')+3,end,.12);Z=['D4','A4','F4','G4','D5','C5','A4','E4','F4','A4','D4','G4','Bb4','A4','F4','D5','E5','A4','G4','F4','D4'];h=(t_('e')-6)/21
    for i,n in enumerate(Z): piano(n,4.5+i*h,.40,(-.25,.25)[i%2])
    cl(('D3',t_('b')+5,7),('F3',t_('d')+4,7),('A2',t_('d')+14,7))
if cid=='c03':     # Threads
    bed(['G2 D3 A3','E2 B2 G3 D4','C2 G2 E3 B3','D2 A2 F#3 E4'],.66);cl(('B2',5,7),('G3',t_('c')+4,6),('E3',t_('d')+6,8),('D3',t_('d')+18,7),('G2',t_('e')+5,8),('B2',t_('g')+4,6));scatter(piano,['D5','B4','G4','A4','F#4','E5'],3.5,t_('d'),5.8,.27);scatter(piano,['D5','B4','G4','A4'],t_('e'),end-3,6.4,.25)
if cid=='c04':     # Without Leaning: two voices, neither carries the other
    bow('D2',.5,t_('d'),.28,9,8);bow('A2',t_('d'),end,.22);bow('E3',t_('e'),end,.09);A_1=['D4','F4','G4','A4','C5','A4'];B_1=['A5','G5','E5','D5','F5','E5'];t=4.;i=0
    while t<t_('f')-1: piano(A_1[i%6],t,.30,-.5);t+=4.7;i+=1
    t=6.1;i=0
    while t<t_('f')-1: piano(B_1[i%6],t,.17,.55);t+=6.1;i+=1
    cl(('D3',t_('b')+4,8),('F3',t_('c')+7,8),('A3',t_('d')+5,7),('G3',t_('e')+4,7),('D3',t_('g')+4,8),('A2',t_('h')+4,8));motif(['D4','A4','D5'],t_('h')+6,1.6,.28)
if cid=='c05':     # Two Rooms: one chord, first cold, later warm
    bow('A2',.5,t_('e'),.20,10,8,450);bow('C3',4,t_('c'),.09,8,8,500);bow('E3',t_('b'),t_('e'),.07,8,8,600);piano('E5',7,.16,.6);piano('C5',19,.14,-.6);piano('B4',31,.14,.4);bow('F2',t_('e')+1.5,end,.34,6,8,1100);bow('C3',t_('e')+1.5,end,.24,6,8,1100);bow('A3',t_('e')+2,end,.13,6,8,1100);bow('E4',t_('e')+4,end,.06);scatter(piano,['A4','C5','E5','G4','F4','E4'],t_('e')+3,end-3,4.6,.30);cl(('A2',t_('c')+4,8),('C3',t_('d')+5,7),('F3',t_('e')+5,8),('A3',t_('g')+3,6),('G3',t_('h')+4,8))
if cid=='c06':     # At the Station: one cello
    bow('D2',.5,t_('c'),.16,10,9,500);bow('F2',t_('d'),t_('f'),.20,9,9);bow('C3',t_('d')+4,t_('f'),.10);bow('D2',t_('f'),end,.26);bow('A2',t_('g'),end,.18);bow('F3',t_('g'),end,.10)
    L=[('A2',3.5),('D3',3),('F3',4.5),('E3',3),('C3',5),('D3',3),('A3',4.5),('G3',3),('F3',3.5),('D3',6)];t=4.;i=0
    while t<end-7: n,d=L[i%10]; cello(n,t,t+d,.46,0); t+=d+.25+(3.8 if i%5==4 else 0); i+=1
    scatter(piano,['D5','A4','F5'],t_('d'),end-3,10.5,.18,.6)
if cid=='c07':     # Own Words: the small melody that leaves the pattern
    bed(['C2 G2 E3','A2 E3 C4','F2 C3 A3','G2 D3 B3','C2 G2 E3 D4'],.62);t=t_('b');i=0;M=['C5','G4','E4','G4'];go=t_('f')+X('f')['D']*.42
    while t<go: pluck(M[i%4],t,.26,(-.3,.3)[i%2]);t+=1.25;i+=1
    i=0
    while t<end-4: n=['D5','E5','G5','A5','F#5','E5','B4','D5'][i%8];piano(n,t,.32,.1);pluck(M[i%4],t+.7,.10,-.6) if t<go+12 else None;t+=(1.25,1.9,1.25,2.6)[i%4];i+=1
    cl(('G2',4.5,7),('E3',t_('b')+5,7),('C3',t_('c')+5,7),('A2',t_('d')+7,7),('G3',t_('f')+5,8),('E3',t_('f')+20,8))
if cid=='c08':     # Between Three and Four
    bow('C#2' if 0 else 'D2',.5,t_('d'),.34,10,8,420);bow('Eb3',t_('b')+3,t_('c'),.07,8,6,500);bow('A2',t_('c'),end,.20);bow('F#3',t_('d')+2,end,.12);bow('D2',t_('d'),end,.26);bow('E4',t_('f'),end,.05);piano('D3',6,.30);piano('A3',t_('b')+9,.18);piano('Eb4',t_('b')+16,.15);cl(('D3',t_('c')+3,7),('F#3',t_('d')+5,8),('A3',t_('f')+3,7),('E3',t_('g')+3,8));scatter(piano,['A4','D5','F#4','E5'],t_('d')+3,end-3,5.8,.26)
if cid=='c09':     # The Door: the first note, and somebody answers
    bow('E3',.4,end,.20,9,8);bow('C3',t_('b'),t_('d'),.22);bow('G3',t_('c'),end,.12);bow('A2',t_('d'),t_('f'),.24);bow('E2',t_('f'),end,.34);bow('B3',t_('f')+3,end,.11)
    for t in np.arange(5,t_('f')-3,9.5): piano('E4',t,.34,-.4);piano(('B4','G4','D5')[int(t/9.5)%3],t+2.6,.24,.5)
    cl(('E3',t_('b')+5,7),('G3',t_('c')+5,8),('B2',t_('d')+3,6),('E3',t_('e')+4,7),('G3',t_('f')+4,8));motif(['E4','B4','A4','D5','E5'],SS[-1]['t0']+SS[-1]['cap'][-1][0]+.3,1.4,.42);bell(SS[-1]['t0']+SS[-1]['cap'][-1][0]-.3,.6,0,164.8)
P=sosfilt(butter(1,2300,'low',fs=SR,output='sos'),P,axis=0);Q=sosfilt(butter(1,3000,'low',fs=SR,output='sos'),Q,axis=0)
L=int(5*SR);ir=rng.normal(size=(L,2))*np.exp(-np.arange(L)/SR*1.35)[:,None];ir=sosfilt(butter(2,[160,3800],'band',fs=SR,output='sos'),ir,axis=0);ir[:int(.022*SR)]=0;ir/=np.sqrt((ir**2).sum(0))
send=P+PAD*.6+D*1.5+Q*.9+PC*.7;wet=np.stack([fftconvolve(send[:,k],ir[:,k])[:N] for k in(0,1)],1)
mix=sosfiltfilt(butter(2,32,'high',fs=SR,output='sos'),P+PAD+Q+D+PC+wet*.34,axis=0)[:int(T*SR)];f=int(2.8*SR);mix[-f:]*=np.linspace(1,0,f)[:,None]**1.5
wavfile.write(cid+'_m.wav',SR,(mix/np.abs(mix).max()*.85).astype(np.float32))
subprocess.run(['ffmpeg','-v','error','-y','-i',cid+'.wav','-i',cid+'_m.wav','-filter_complex',f"[0:a]aresample=48000,highpass=f=70,aformat=channel_layouts=stereo,volume=1.7,apad,asplit[v][k];[1:a]loudnorm=I=-22:TP=-4:LRA=14,aresample=48000[m];[m][k]sidechaincompress=threshold=0.03:ratio=3.5:attack=150:release=900[d];[d][v]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.8:level=0,loudnorm=I=-16:TP=-1.5:LRA=14,aresample=48000[a]",'-map','[a]','-t',str(T),cid+'_x.wav'],check=True)
e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',cid+'_x.wav','-af','ebur128=peak=true:framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr
print(cid,round(T,1),[l.strip() for l in e.splitlines() if 'I:' in l or 'Peak:' in l or 'LRA:' in l],flush=True)
